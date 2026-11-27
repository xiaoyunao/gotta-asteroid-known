"""Publish a validated SiTian rerun into the existing asteroid-first layout."""
import argparse
import csv
import json
from pathlib import Path
import re
import shutil

import pandas as pd

METHODS = ("apr", "kron", "psf")
TABLES = ("nightly.tsv", "multinight.tsv", "input_nights.tsv", "long_period_candidates.tsv")


def validate(stage):
    completion = json.loads((stage / "finished.json").read_text())
    if completion != {"jobs": 381, "errors": 0}:
        raise ValueError(f"Incomplete rerun: {completion}")
    statuses = pd.read_csv(stage / "status.tsv", sep="\t")
    if len(statuses) != 381 or statuses.duplicated(["number", "method"]).any():
        raise ValueError("Incorrect object/method denominator")
    if statuses.pipeline_error_messages.sum():
        raise ValueError("Original pipeline reported errors")
    counts = {}
    for method in METHODS:
        folder = stage / method
        for filename in TABLES:
            if not (folder / filename).is_file():
                raise ValueError(f"Missing {method}/{filename}")
        tables = list(folder.glob("*/period_analysis/**/*.csv"))
        tables += [folder / name for name in ("nightly.tsv", "multinight.tsv")]
        tables.append(folder / "long_period_candidates.tsv")
        for path in tables:
            if path.name.endswith("_recommended_periods.csv") and path.stat().st_size <= 2:
                continue
            data = pd.read_csv(path, sep="\t" if path.suffix == ".tsv" else ",")
            for col in ("P_refined", "P_refined_multi", "recommended_period",
                        "initial_period", "candidate_period", "search_min_h"):
                if col in data and pd.to_numeric(data[col], errors="coerce").lt(1.0 - 1e-12).any():
                    raise ValueError(f"Sub-hour entry in {path}: {col}")
        multi = pd.read_csv(folder / "multinight.tsv", sep="\t")["P_refined_multi"]
        nightly = pd.read_csv(folder / "nightly.tsv", sep="\t")["P_refined"].dropna()
        counts[method] = {
            "nightly": len(nightly), "multinight": len(multi),
            "multinight_over_10h": int(multi.gt(10).sum()), "maximum_multinight_h": float(multi.max()),
            "minimum_recommended_h": float(min(nightly.min(), multi.min())),
        }
    return counts


def publish(root, stage):
    counts = validate(stage)
    summary = root / "_summary"
    with (summary / "asteroid_names.tsv").open() as stream:
        asteroids = list(csv.DictReader(stream, delimiter="\t"))
    backup = root / ".replaced_period_analysis"
    prepared = stage / "_publish"
    if backup.exists() or prepared.exists():
        raise FileExistsError("Publication backup or staging directory already exists")
    prepared.mkdir()
    swaps = []
    paths = {}
    for asteroid in asteroids:
        name, number = asteroid["name"], asteroid["number"]
        if not number.isdigit() or (name and (Path(name).name != name or name in {".", ".."})):
            raise ValueError(f"Invalid asteroid directory: {name}/{number}")
        for method in METHODS:
            old = stage / method / number
            log = stage / "logs" / method / number
            if not old.is_dir() or not log.is_dir():
                raise FileNotFoundError(f"{method}/{number}")
            if asteroid["status"] == "missing_input":
                target = prepared / "missing_input_logs" / method / number
                target.parent.mkdir(parents=True, exist_ok=True)
                log.rename(target)
                continue
            relative = Path(name) / method / "period analysis"
            dest = root / relative
            new = prepared / relative
            new.parent.mkdir(parents=True)
            products = old / "period_analysis"
            if products.is_dir():
                products.rename(new)
            else:
                new.mkdir()
            for entry in old.iterdir():
                entry.rename(new / entry.name)
            log.rename(new / "logs")
            paths[f"{products}/"] = f"{dest}/"
            paths[f"{old}/"] = f"{dest}/"
            swaps.append((new, dest, backup / relative))
    swaps.append((prepared / "missing_input_logs", summary / "missing_input_logs",
                  backup / "_summary" / "missing_input_logs"))
    (prepared / "_summary").mkdir()
    for method in METHODS:
        swapped = prepared / "_summary" / method
        (stage / method).rename(swapped)
        for entry in swapped.iterdir():
            if entry.is_dir() and entry.name.isdigit():
                entry.rmdir()
        swaps.append((swapped, summary / method, backup / "_summary" / method))

    matcher = re.compile("|".join(map(re.escape, paths)))
    for path in prepared.rglob("*"):
        if path.is_file() and path.suffix in {".csv", ".tsv", ".txt", ".log"}:
            text = path.read_text(encoding="utf-8")
            updated = matcher.sub(lambda match: paths[match[0]], text)
            if updated != text:
                path.write_text(updated, encoding="utf-8")
    for name in ("finished.json", "run.json", "status.tsv"):
        swaps.append((stage / name, root / name, backup / name))
    logfile = root.with_suffix(".log")
    swaps.append((root / ".rerun_1h.log", logfile, backup / logfile.name))
    for new, target, saved in swaps:
        if not new.exists() or not target.exists() or saved.exists():
            raise ValueError(f"Cannot replace {target}")
        saved.parent.mkdir(parents=True, exist_ok=True)

    applied = []
    try:
        for new, target, saved in swaps:
            target.rename(saved)
            applied.append((new, target, saved))
            new.rename(target)
        for method in METHODS:
            with (summary / method / "long_period_candidates.tsv").open() as stream:
                fits = [Path(row["plot_path"]) for row in csv.DictReader(stream, delimiter="\t")
                        if row["status"] == "success"]
            if not fits or not all(fit.is_file() for fit in fits):
                raise ValueError(f"Broken plot path for {method}")
    except BaseException:
        for new, target, saved in reversed(applied):
            if target.exists():
                target.rename(new)
            saved.rename(target)
        raise
    shutil.rmtree(backup)
    shutil.rmtree(stage)
    for name in ("wide_products.json", "wide_products.log"):
        (root / name).unlink(missing_ok=True)
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    stage = root / ".rerun_1h"
    if args.validate_only:
        print(json.dumps(validate(stage), indent=2))
    else:
        publish(root, stage)
