"""Prepare spectrum-based candidates for the SiTian verification page."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.timeseries import LombScargle
from PyAstronomy.pyTiming import pyPDM
from scipy.optimize import minimize_scalar
from scipy.signal import find_peaks

from audit_sitian_physical_periods import ROOT, design, evaluate, original_fit, photometry

TOLERANCE = 0.05
THRESHOLDS = {"LS": 0.05, "PDM": 0.01}


class PeriodGrid:
    mode = "period"

    def __init__(self, periods):
        self.periods = periods

    def __iter__(self):
        return iter(self.periods)


def spectrum(time, mag, center):
    low, high = max(1., center * (1 - TOLERANCE)), center * (1 + TOLERANCE)
    if low >= high:
        return (low, high), []
    baseline = np.ptp(time)
    fmin, fmax = 24 / high, 24 / low
    margin = max((fmax - fmin) * 0.35, 1 / baseline)
    grid = np.linspace(max(fmin * .75, fmin - margin), min(24, fmax + margin),
                       max(401, int(np.ceil((fmax - fmin + 2 * margin) * baseline * 25))))
    ls = LombScargle(time, mag).power(grid)
    periods, theta = pyPDM.PyPDM(time, mag).pdmEquiBinCover(10, 3, PeriodGrid(1 / grid))
    features = []
    for source, axis, values, sign in (("LS", 24 / grid, ls, 1), ("PDM", 24 * periods, theta, -1)):
        peaks, properties = find_peaks(sign * values, prominence=THRESHOLDS[source])
        for i, prominence in zip(peaks, properties["prominences"]):
            period = float(axis[i])
            if low <= period <= high:
                features.append(dict(source=source, period=period, value=float(values[i]),
                                     prominence=float(prominence),
                                     relative=float(prominence / THRESHOLDS[source])))
    merged = []
    resolution = 0.5 / baseline
    for item in sorted(features, key=lambda x: 24 / x["period"]):
        frequency = 24 / item["period"]
        if not merged or frequency - 24 / merged[-1][0]["period"] > resolution:
            merged.append([])
        merged[-1].append(item)
    candidates = []
    for group in merged:
        best = {source: max((x for x in group if x["source"] == source),
                            key=lambda x: x["relative"], default=None) for source in THRESHOLDS}
        selected = best["LS"] or best["PDM"]
        candidates.append(dict(seed=selected["period"], relative=selected["relative"],
                               support=sum(x is not None for x in best.values()), spectra=best))
    candidates.sort(key=lambda item: (-item["support"], -item["relative"], item["seed"]))
    return (low, high), candidates


def refine(seed, bounds, seeds, time, mag, error, order):
    lower, upper = 24 / bounds[1], 24 / bounds[0]
    freq = 24 / seed
    half_width = 0.45 / np.ptp(time)
    lower, upper = max(lower, freq - half_width), min(upper, freq + half_width)
    for alternative in seeds:
        other = 24 / alternative
        if other < freq:
            lower = max(lower, (other + freq) / 2)
        elif other > freq:
            upper = min(upper, (other + freq) / 2)
    weights = 1 / error if error is not None else np.ones(len(time))

    def loss(frequency):
        x = design(time, 24 / frequency, order)
        coeff = np.linalg.lstsq(x * weights[:, None], mag * weights, rcond=None)[0]
        return float(np.sum(((mag - x @ coeff) * weights)**2))

    if upper <= lower:
        return seed
    grid = np.linspace(lower, upper, 21)
    i = min(range(len(grid)), key=lambda j: loss(grid[j]))
    result = minimize_scalar(loss, method="bounded",
                             bounds=(grid[max(0, i-1)], grid[min(i+1, len(grid)-1)]),
                             options={"xatol": 1e-9})
    return float(24 / min((freq, grid[i], result.x), key=loss))


def max_gap(phase):
    phase = np.sort(phase)
    return float(np.diff(np.r_[phase, phase[0] + 1]).max()) if len(phase) else None


def draw(path, row, period, time, mag, err, nights, order, doubled, fit, curve):
    phase = (time * 24 / period) % 1
    coeff, rms, *_, keep = fit(phase, mag, err, order=order, max_iter=5)
    grid = np.linspace(0, 1, 500)
    fig, axs = plt.subplots(1, 2 if doubled else 1, figsize=(11 if doubled else 7.5, 4),
                            squeeze=False, constrained_layout=True)
    ax = axs[0, 0]
    for j, date in enumerate(np.unique(nights)):
        visible = nights == date
        ax.scatter(phase[visible], mag[visible], s=8, alpha=.72, color=plt.cm.tab20(j % 20), label=date)
    ax.plot(grid, curve(coeff, grid), color="black", lw=1.3)
    ax.set(title=f"{row['number']} | {period:.5f} h", xlabel="Phase", ylabel="H (mag)", xlim=(0, 1))
    if len(np.unique(nights)) < 12:
        ax.legend(fontsize=6, ncol=2)
    bright, faint = np.min(mag), np.max(mag)
    pad = max(.01, (faint - bright) * .035)
    ax.set_ylim(faint + pad, bright - pad)
    extra = {}
    if doubled:
        half = axs[0, 1]
        for part, mask, color in (("first", phase < .5, "tab:blue"),
                                   ("second", phase >= .5, "tab:orange")):
            shifted = phase[mask] - (0 if part == "first" else .5)
            gap = max_gap(2 * shifted)
            half.scatter(shifted, mag[mask], s=9, alpha=.65, color=color,
                         label=f"{part}: {mask.sum()} points")
            extra[part] = dict(points=int(mask.sum()), gap=gap,
                               nights=int(len(np.unique(nights[mask]))))
        half.set(title="Half-cycle comparison", xlabel="Shifted phase", xlim=(0, .5))
        half.set_ylim(ax.get_ylim())
        half.legend(fontsize=8)
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return float(rms), max_gap(phase[keep]), extra


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    fit, curve = original_fit()
    with (ROOT / "_summary/sitian_final_periods.csv").open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    index = []
    for row in rows:
        number = row["number"]
        frame, time, mag, err = photometry(row)
        nights = frame.observation_date.to_numpy()
        valid = np.isfinite(time) & np.isfinite(mag)
        if err is not None:
            valid &= np.isfinite(err) & (err > 0)
            err = err[valid]
        time, mag, nights = time[valid], mag[valid], nights[valid]
        p0 = float(row["P_refined"])
        order = int(float(row["fit_order"]))
        obj = {key: row[key] for key in ("number","name","grade","date","photometry","selection_scope",
                                         "observation_dates","rank","MPC_period","MPC_U","candidate_csv")}
        obj.update(p0=p0, order=order, groups=[])
        for group in (1, 2):
            bounds, seeds = spectrum(time, mag, group*p0)
            candidates = []
            for slot, candidate in enumerate(seeds[:3], 1 + 3 * (group - 1)):
                period = refine(candidate["seed"], bounds, [c["seed"] for c in seeds],
                                time, mag, err, order)
                filename = f"{number}_{slot}.png"
                rms, gap, halves = draw(output / filename, row, period, time, mag, err, nights,
                                        order, group == 2, fit, curve)
                cv = None
                if len(np.unique(nights)) >= 3:
                    score = evaluate(time, mag, err if err is not None else np.ones(len(mag)),
                                     nights, period, order, True)
                    cv = float(score) if np.isfinite(score) else None
                candidates.append(dict(candidate, slot=slot, period=period, image=filename,
                                       rms=rms, max_gap=gap, halves=halves, holdout_rms=cv))
            obj["groups"].append(dict(center=group*p0, bounds=bounds, candidates=candidates))
        index.append(obj)
    temporary = output / "index.json.tmp"
    temporary.write_text(json.dumps(index, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    temporary.replace(output / "index.json")
    print("objects", len(index), "plots", sum(len(g["candidates"]) for obj in index for g in obj["groups"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)
