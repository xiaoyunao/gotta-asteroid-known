"""Export the live SiTian verification decisions and replay their final folds."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import pandas as pd

from config import load_config
from core import sitian_review as review, sitian_summary as summary
from core.data_loader import numeric
from audit_sitian_physical_periods import original_fit, photometry
from ui.sitian_verification_page import _choices, _identity, _matches, _ratio


def run(output):
    output.mkdir(parents=True, exist_ok=False)
    root = review.ROOT
    config = load_config()
    database = config.database.with_name("sitian_reviews.sqlite3")
    batch = review.batch_id(root)
    decisions = summary.final_decisions(database, batch, config.reviewer)
    choices = _choices(database, batch, config.reviewer)
    base = root / "_summary"
    source_csv = base / "sitian_final_periods.csv"
    index_path = base / "period_verification/index.json"
    index = {obj["number"]: obj for obj in json.loads(index_path.read_text())}
    with source_csv.open(encoding="utf-8-sig") as stream:
        originals = list(csv.DictReader(stream))
    fit, curve = original_fit()
    results = []
    point_count = 0
    with ZipFile(output / "sitian_verified_folded_points.zip", "w", ZIP_DEFLATED) as z:
        for row in originals:
            number = row["number"]
            obj = index[number]
            decision = decisions[number]
            if not _matches(obj, decision):
                raise ValueError(f"验证索引与当前选择不一致：{number}")
            saved = choices.get(number)
            if saved is None or saved[0] != _identity(obj):
                raise ValueError(f"缺少当前有效验证选择：{number}")
            _, slot, period, note = saved
            ref = numeric(obj["MPC_period"])
            row["grade"] = decision[0] or row["original_grade"]
            row["manual_grade"] = decision[0]
            detail = dict(
                verification_status="selected" if slot else "uncertain",
                verified_period_h=period, verification_slot=slot, verification_reason=note,
                reference_ratio=period/ref if period and ref else None,
                reference_match=_ratio(period, ref) if period else "",
                reference_source="JPL SBDB" if ref else "",
            )
            if not slot:
                results.append(dict(row, **detail))
                continue
            candidate, = [candidate for group in obj["groups"] for candidate in group["candidates"]
                          if candidate["slot"] == slot and candidate["period"] == period]
            frame, time, mag, err = photometry(row)
            valid = np.isfinite(time) & np.isfinite(mag)
            if err is not None:
                valid &= np.isfinite(err) & (err > 0)
            phase = (time * 24 / period) % 1
            order = obj["order"]
            coeff, rms, *_, keep = fit(phase[valid], mag[valid], err[valid] if err is not None else None,
                                       order=order, max_iter=5)
            accepted = np.zeros(len(frame), dtype=bool)
            accepted[np.flatnonzero(valid)] = keep
            model = curve(coeff, phase)
            residual = mag - model
            phase_grid = np.linspace(0, 1, 500)
            grid_model = curve(coeff, phase_grid)
            dates = frame.observation_date.to_numpy()
            summed = sum(np.ptp(time[valid & (dates == date)]) for date in np.unique(dates[valid])) * 24
            p_sorted = np.sort(phase[accepted])
            max_gap = np.diff(np.r_[p_sorted, p_sorted[0]+1]).max()
            if not np.isclose(rms, candidate["rms"], atol=1e-7, rtol=1e-6):
                raise ValueError(f"验证拟合与保存 RMS 不一致：{number}")
            if not np.isclose(max_gap, candidate["max_gap"], atol=1e-9):
                raise ValueError(f"相位间隔不一致：{number}")
            points = frame[["observation_date", "JD_emit", "mag", "mag_err"]].assign(
                number=number, name=row["name"], photometry=row["photometry"], verified_period_h=period,
                relative_time_days=time, phase=phase, half_cycle=np.where(phase < .5, 1, 2),
                phase_within_half=phase % .5, cycle=np.floor(time * 24 / period).astype(int),
                valid_for_fit=valid, in_fit=accepted, model_mag=model, residual_mag=residual,
            )
            z.writestr(f"points/{number}.csv", points.to_csv(index=False))
            z.writestr(f"curves/{number}.csv", pd.DataFrame({"phase":phase_grid,"model_mag":grid_model}).to_csv(index=False))
            point_count += len(points)
            spectra = candidate["spectra"]
            dof = int(accepted.sum()) - (2 * order + 1)
            chi = float(np.sum((residual[accepted] / err[accepted])**2)) if err is not None else None
            detail.update(
                verification_group="near_P0" if slot < 4 else "near_2P0",
                verified_seed_h=candidate["seed"],
                verified_spectrum_sources="+".join(k for k,v in spectra.items() if v),
                verified_LS_power=spectra["LS"]["value"] if spectra.get("LS") else None,
                verified_PDM_theta=spectra["PDM"]["value"] if spectra.get("PDM") else None,
                verified_fit_order=order, verified_fit_rms=float(rms),
                verified_amplitude=float(np.ptp(grid_model)), verified_n_points=int(accepted.sum()),
                verified_fit_chi2=chi, verified_fit_chi2_red=chi/dof if chi is not None and dof>0 else None,
                verified_baseline_hr=np.ptp(time[valid])*24,
                verified_sum_night_spans_hr=summed, verified_observed_span_over_period=summed/period,
                verified_max_phase_gap=max_gap, verified_fixed_period_holdout_rms=candidate["holdout_rms"],
                verified_plot_path=str(index_path.parent / candidate["image"]),
            )
            if candidate["halves"]:
                for key,value in candidate["halves"].items():
                    for metric,val in value.items():
                        detail[f"verified_{key}_half_{metric}"]=val
            results.append(dict(row, **detail))
    expected = {n for n,d in decisions.items() if d[1] in {"single","multi"}}
    assert len(results)==len({row["number"] for row in results}) and {row["number"] for row in results}==expected
    columns = list(dict.fromkeys(k for row in results for k in row))
    with (output / "sitian_verified_full_results.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=columns)
        writer.writeheader()
        writer.writerows(results)
    selected = [row for row in results if row["verification_status"]=="selected"]
    with ZipFile(output / "sitian_verified_folded_points.zip") as z:
        assert z.testzip() is None and len(z.namelist())==2*len(selected)
    for x in selected:
        if x["number"] in {"4479","2175","7531","25745","19376","46082","5424"}:
            print(x["number"],x["P_refined"],x["verified_period_h"],x["MPC_period"],x["grade"],x["verification_slot"])
    print("rows",len(results),"selected",len(selected),"points",point_count,
          "grades",dict(Counter(row["grade"] for row in selected)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)
