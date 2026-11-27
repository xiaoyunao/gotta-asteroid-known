"""Run the original TMTS period analysis on corrected SiTian light curves."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
from functools import lru_cache
import hashlib
import inspect
import json
import os
from pathlib import Path
import sys
import traceback

os.environ.setdefault("MPLBACKEND", "Agg")
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import pandas as pd

BASE = Path("/mnt/nfs2/TMTS-asteroids")
PIPELINE = BASE / "data_process_pipeline"
SOURCE = BASE / "sitian/results_final_corrected"
METHODS = {
    "apr": ("Aper", "H_aperture", "best_mag_err"),
    "psf": ("PSF", "H_PSF", "MagErr_PSF"),
    "kron": ("Kron", "H_Kron", "MagErr_Kron"),
}
sys.path.insert(0, str(PIPELINE))


@lru_cache(maxsize=2)
def original_modules(wide=False):
    import peroid_ana_update as periods
    import plot_all_candidates_summary as plots

    periods.query_period_by_number_H = lru_cache(maxsize=8)(
        periods.query_period_by_number_H
    )
    if wide:
        from sitian_wide_period import configure_wide_search
        configure_wide_search(periods)
    return periods, plots


def stage_lightcurves(source, destination, number, method):
    tag, magnitude, error = METHODS[method]
    rows = []
    for mode, suffix, separator in (
        ("cleaned", "_cleaned", "\t"), ("recovered", "", ",")
    ):
        path = source / f"{source.name}_correction_result_{tag}{suffix}.csv"
        if not path.is_file():
            rows.append(dict(mode=mode, date="", source=str(path), status="missing"))
            continue
        frame = pd.read_csv(path, sep=separator)
        columns = ["epoch", "corrected_epoch", magnitude, error]
        numeric = frame[columns].apply(pd.to_numeric, errors="coerce")
        numeric = numeric.loc[np.isfinite(numeric[columns[:3]]).all(axis=1)]
        dates = pd.to_datetime(numeric["epoch"], unit="D", origin="1858-11-17")
        if numeric.empty:
            rows.append(dict(mode=mode, date="", source=str(path), status="no_valid_points"))
        for date, night in numeric.groupby(dates.dt.strftime("%Y%m%d")):
            night = night.sort_values("corrected_epoch")
            time = night["corrected_epoch"]
            target = destination / f"{date}_{number}_flux_{mode}.dat"
            points = len(night)
            span = float((time.max() - time.min()) * 24)
            pd.DataFrame({
                "JD_emit": time + 2400000.5,
                "relative_jd_emit": time - time.min(),
                "mag": night[magnitude],
                "mag_err": night[error].where(np.isfinite(night[error]) & (night[error] > 0)),
            }).to_csv(target, sep="\t", index=False)
            rows.append(dict(mode=mode, date=date, source=str(path), npts=points,
                             span_hr=span, status="eligible" if points >= 60 else "under_60"))
    return rows


def run_object(job):
    source, output, wide = job
    number = str(int(source.name.split(".")[0]))
    periods, plots = original_modules(wide)
    results = []
    for method in METHODS:
        dest = output / method / number
        dest.mkdir(parents=True)
        log_dir = output / "logs" / method / number
        log_dir.mkdir(parents=True)
        status = dict(number=number, method=method, status="error")
        log_path = log_dir / "run.log"
        with log_path.open("w", encoding="utf-8", buffering=1) as log:
            with redirect_stdout(log), redirect_stderr(log):
                try:
                    rows = stage_lightcurves(source, dest, number, method)
                    pd.DataFrame(rows).to_csv(log_dir / "input_nights.tsv", sep="\t", index=False)
                    status["eligible_nights"] = sum(row["status"] == "eligible" for row in rows)
                    status["status"] = "insufficient_input"
                    if status["eligible_nights"]:
                        periods.LOG_FOLDER = log_dir
                        periods.period_analysis_main_2_valid_new_modified(number, base_folder=dest.parent)
                        single, multi = plots.process_one_asteroid(dest)
                        candidates = dest / "period_analysis" / "local_fourier_candidates"
                        cleaned = candidates / "cleaned" / f"{number}_cleaned_three_candidates.csv"
                        status.update(
                            status="processed" if cleaned.is_file() else "no_cleaned_candidates",
                            single_images=single, multi_images=multi,
                        )
                except Exception:
                    status["status"] = "error"
                    traceback.print_exc()
        with log_path.open(encoding="utf-8") as log:
            status["pipeline_error_messages"] = sum(line.startswith("❌") for line in log)
        results.append(status)
    return results


def summarize(output, results, wide=False):
    pd.DataFrame(results).to_csv(output / "status.tsv", sep="\t", index=False)
    periods, plots = original_modules()
    if wide:
        from sitian_wide_period import publish_wide_products
        publish_wide_products(output, METHODS, plots)
    for method in METHODS:
        logs = output / "logs" / method
        input_tables = []
        for path in sorted(logs.glob("*/input_nights.tsv")):
            table = pd.read_csv(path, sep="\t", dtype={"date": str})
            table.insert(0, "number", path.parent.name)
            input_tables.append(table)
        if input_tables:
            pd.concat(input_tables).to_csv(output / method / "input_nights.tsv", sep="\t", index=False)
        for key, pattern in (
            ("nightly", "period_*_2_2P_ONLY_NEW_2_P_only_v2.txt"),
            ("multinight", "period_*_multinight_P_only.txt"),
        ):
            tables = [pd.read_csv(path, sep="\t", dtype={"number": str, "date": str})
                      for path in sorted(logs.glob(f"*/{pattern}"))]
            if not tables:
                continue
            table = pd.concat(tables, ignore_index=True)
            if key == "nightly":
                eligible = pd.concat(input_tables, ignore_index=True)
                cleaned = eligible.loc[eligible["mode"].eq("cleaned") & eligible["date"].notna()]
                table = table.merge(cleaned[["number", "date", "span_hr", "npts"]],
                                    on=["number", "date"], how="left", validate="one_to_one")
                table["span_period_ratio"] = table["span_hr"] / table["P_refined"]
                table["source_folder"] = method
            table.to_csv(output / method / f"{key}.tsv", sep="\t", index=False)
        nightly = output / method / "nightly.tsv"
        if nightly.is_file():
            original = '"/mnt/nfs2/TMTS-asteroids/sfft_test"'
            grade = periods.filter_all_asteroid_periods
            grade_source = inspect.getsource(grade)
            if grade_source.count(original) != 1:
                raise ValueError("Original grading image root has changed")
            namespace = dict(vars(periods), SITIAN_OUTPUT=output)
            exec(compile(grade_source.replace(original, "SITIAN_OUTPUT"), grade.__code__.co_filename,
                         "exec"), namespace)
            limits = {"min_period": 1.0, "max_period": np.inf} if wide else {}
            namespace[grade.__name__](nightly, output / method / "period_quality", **limits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--wide", action="store_true", help="Search from 1 hour to the observation baseline")
    parser.add_argument("--number", action="append", help="Limit to these numbered objects")
    args = parser.parse_args()
    output = args.output.resolve()
    folders = sorted(path for path in SOURCE.iterdir() if path.is_dir())
    if args.number:
        folders = [path for path in folders if path.name.split(".")[0] in args.number]
    numbers = [path.name.split(".")[0] for path in folders]
    if not folders or len(set(numbers)) != len(numbers) or not all(n.isdigit() for n in numbers):
        raise ValueError("Input directory selection must contain unique numeric asteroid IDs")
    output.mkdir(parents=False, exist_ok=False)
    files = [Path(__file__), *(PIPELINE / name for name in (
        "peroid_ana_update.py", "plot_all_candidates_summary.py", "search_for_peroid_by_MPC.py"
    ))]
    if args.wide:
        files.append(Path(__file__).with_name("sitian_wide_period.py"))
    (output / "run.json").write_text(json.dumps({
        "started": datetime.now().astimezone().isoformat(),
        "source": str(SOURCE),
        "objects": numbers,
        "workers": args.workers,
        "wide_search": args.wide,
        "sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in files},
    }, indent=2), encoding="utf-8")
    results = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = [pool.submit(run_object, (folder, output, args.wide)) for folder in folders]
        for index, job in enumerate(as_completed(jobs), 1):
            statuses = job.result()
            results.extend(statuses)
            print(f"{index}/{len(folders)} {statuses}", flush=True)
    summarize(output, results, args.wide)
    errors = sum(result["status"] == "error" for result in results)
    (output / "finished.json").write_text(json.dumps({"jobs": len(results), "errors": errors}))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
