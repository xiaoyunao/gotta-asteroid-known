"""Reproduce saved SiTian folds and compare specified half-period and alias hypotheses."""
import argparse
import ast
from collections import Counter
import csv
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

BASE = Path("/mnt/nfs2/TMTS-asteroids")
ROOT = BASE / "sitian_period_analysis_wide_20261124"
UPSTREAM = BASE / "data_process_pipeline/peroid_ana_update.py"
TARGETS = {4479, 2175, 7531, 25745, 19376, 46082, 5424}


def original_fit():
    tree = ast.parse(UPSTREAM.read_text())
    parent, = [node for node in tree.body if isinstance(node, ast.FunctionDef)
               and node.name == "phase_fold_and_plot_P_only"]
    helpers = [node for node in parent.body if isinstance(node, ast.FunctionDef)
               and node.name in {"fourier_fit", "fourier_curve"}]
    assert len(helpers) == 2
    scope = {"np": np}
    exec(compile(ast.Module(body=helpers, type_ignores=[]), str(UPSTREAM), "exec"), scope)
    return scope["fourier_fit"], scope["fourier_curve"]


def photometry(row):
    folder = Path(row["plot_path"])
    folder = next(p for p in folder.parents if p.name == "period analysis")
    blocks = []
    for date in row["observation_dates"].split("|"):
        path = folder / f"{date.replace('-', '')}_{row['number']}_flux_cleaned.dat"
        blocks.append(pd.read_csv(path, sep="\t").assign(observation_date=date))
    frame = pd.concat(blocks, ignore_index=True)
    multi = row["selection_scope"] == "multi"
    jd = frame.JD_emit.to_numpy()
    time = jd - jd.min() if multi else frame.relative_jd_emit.to_numpy()
    mag, errors = frame.mag.to_numpy(), frame.mag_err.to_numpy()
    good_errors = np.isfinite(errors) & (errors > 0)
    weights_available = not multi or good_errors.all()
    return frame, time, mag, errors if weights_available else None


def replay(row, frame, time, mag, err, fit, curve):
    period = float(row["P_refined"])
    days = period / 24
    phase = (time % days) / days
    order = int(float(row["fit_order"]))
    valid = np.isfinite(time) & np.isfinite(mag)
    if err is not None:
        valid &= np.isfinite(err) & (err > 0)
    coeff, rms, _, _, _, _, mask = fit(phase, mag, err, order=order, max_iter=5)
    keep = np.zeros(len(frame), dtype=bool)
    keep[np.flatnonzero(valid)] = mask
    model = curve(coeff, phase)
    expected = float(row["fit_rms"])
    if keep.sum() != int(float(row["n_points"])) or not np.isclose(rms, expected, rtol=1e-5, atol=1e-7):
        raise ValueError(f"Saved fit mismatch {row['number']}: {keep.sum()} and {rms} vs {row['n_points']} and {expected}")
    grid = np.linspace(0, 1, 500)
    grid_model = curve(coeff, grid)
    if not np.isclose(np.ptp(grid_model), float(row["fit_amplitude"]), rtol=1e-5, atol=1e-7):
        raise ValueError(f"Saved amplitude mismatch {row['number']}")
    points = frame[["observation_date", "JD_emit", "mag", "mag_err"]].assign(
        number=row["number"], name=row["name"], photometry=row["photometry"], period_h=period,
        relative_time_days=time, phase=phase, cycle=np.floor(time / days).astype(int),
        in_fit=keep, model_mag=model, residual_mag=mag-model,
    )
    grid_frame = pd.DataFrame({"phase": grid, "model_mag": grid_model})
    return points, grid_frame


def design(time, period, order):
    angle = 2 * np.pi * (time * 24 / period % 1)
    return np.column_stack([np.ones(len(time))] + [
        term for k in range(1, order + 1) for term in (np.cos(k * angle), np.sin(k * angle))
    ])


def center_by_night(values, night, weights):
    centered = values.copy()
    for value in np.unique(night):
        select = night == value
        centered[select] -= np.average(values[select], axis=0, weights=weights[select])
    return centered


def evaluate(time, mag, err, nights, period, order, center):
    weights = 1 / err**2
    x = design(time, period, order)
    if center:
        x = center_by_night(x[:, 1:], nights, weights)
        mag = center_by_night(mag, nights, weights)
    ws = np.sqrt(weights)
    residuals = []
    for night in np.unique(nights):
        test = nights == night
        train = ~test
        coeff, _, rank, _ = np.linalg.lstsq(x[train] * ws[train, None], mag[train] * ws[train], rcond=None)
        if rank != x.shape[1]:
            return np.nan
        residuals.append(float(np.sqrt(np.mean((mag[test] - x[test] @ coeff)**2))))
    return float(np.mean(residuals))


def compare(row, frame, time, mag, error, old):
    p = float(row["P_refined"])
    prior = float(old["Prot"])
    hypotheses = {"current": p, "double_current": 2*p, "previous": prior, "half_previous": prior/2}
    ref = float(row["MPC_period"] or "nan")
    if np.isfinite(ref):
        hypotheses["reference"] = ref
    if int(row["number"]) in {25745, 19376, 46082, 5424}:
        f = 24/p
        hypotheses.update({"daily_minus": 24/(f-1), "daily_plus": 24/(f+1)})
    nights = frame.observation_date.to_numpy()
    err = frame.mag_err.to_numpy()
    valid = np.isfinite(err) & (err > 0)
    if not valid.all():
        err = np.ones_like(mag)
    result = []
    for candidate, period in hypotheses.items():
        rec = {
            "number": row["number"], "name": row["name"], "photometry": row["photometry"],
            "hypothesis": candidate, "period_h": period, "observing_nights": len(np.unique(nights)),
            "frequency_per_day": 24/period, "delta_frequency_from_current": 24/period-24/p,
            "spectral_window_at_delta_frequency": abs(np.exp(2j*np.pi*time*(24/period-24/p)).mean())**2,
        }
        # Compare identical data, with the same harmonic orders at every candidate period.
        for order in (2, 3, 4):
            for centered in (False, True):
                key = f"holdout_rms_k{order}_" + ("night_centered" if centered else "shared_zero")
                rec[key] = evaluate(time, mag, err, nights, period, order, centered)
        result.append(rec)
    return result


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    fit, curve = original_fit()
    path = ROOT / "_summary/sitian_final_periods.csv"
    with path.open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    old = pd.read_csv(BASE/"sitian/final_period_table_merged_updated.tsv", sep="\t").set_index("Object ID")
    contenders = []
    points_total = 0
    archive = output / "sitian_final_folded_points.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for row in rows:
            frame, time, mag, err = photometry(row)
            points, grid = replay(row, frame, time, mag, err, fit, curve)
            number = int(row["number"])
            bundle.writestr(f"points/{number}.csv", points.to_csv(index=False))
            bundle.writestr(f"curves/{number}.csv", grid.to_csv(index=False))
            points_total += len(points)
            if number in TARGETS:
                contenders.extend(compare(row, frame, time, mag, err, old.loc[number]))
    table = pd.DataFrame(contenders)
    table.to_csv(output/"sitian_period_audit_7.csv", index=False)
    assert len(rows) == 97 and set(table.number.astype(int)) == TARGETS
    with zipfile.ZipFile(archive) as handle:
        assert handle.testzip() is None and len(handle.namelist()) == 194
    print("folded sources",len(rows),"points",points_total)
    print(table[["number","hypothesis","period_h","delta_frequency_from_current","spectral_window_at_delta_frequency",
                 "holdout_rms_k2_shared_zero","holdout_rms_k2_night_centered",
                 "holdout_rms_k4_shared_zero","holdout_rms_k4_night_centered"]].round(5).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)
