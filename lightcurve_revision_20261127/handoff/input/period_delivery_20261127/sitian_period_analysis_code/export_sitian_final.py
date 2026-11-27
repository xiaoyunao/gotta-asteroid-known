"""Export only explicitly finalized SiTian periods with their source fit metrics."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from math import isclose
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from config import load_config
from core import sitian_review as review, sitian_summary as summary
from core.candidate_loader import FIELDS

FIT_FIELDS = [field for field in FIELDS
              if field not in {"number", "date", "rank", "P_refined", "plot_path"}]


def iso(day):
    return datetime.strptime(day, "%Y%m%d").date().isoformat()


def export(output):
    config = load_config()
    root = review.ROOT
    batch = review.batch_id(root)
    database = config.database.with_name("sitian_reviews.sqlite3")
    asteroids = review.asteroids(root)
    labels = review.reviews(database, batch, config.reviewer)
    items = summary.make_summaries(root, asteroids, labels)
    decisions = summary.final_decisions(database, batch, config.reviewer)
    reference = {}
    for method in review.METHODS:
        for file in ("nightly.tsv", "multinight.tsv"):
            for row in review.read_table(root / "_summary" / method / file, "\t"):
                reference[method, row["number"], row["date"]] = row
    records = []
    for item in summary.grading_order(items, decisions):
        if item.number not in decisions:
            continue
        override, scope, method, date, rank, period = decisions[item.number]
        if scope not in {"single", "multi"} or period is None:
            continue
        folder = root / item.name / method / "period analysis"
        multi = scope == "multi"
        path = (folder / "multinight" / f"{item.number}_multinight_candidates.csv" if multi else
                folder / "local_fourier_candidates/cleaned" / f"{item.number}_cleaned_three_candidates.csv")
        source_row, = [row for row in review.read_table(path)
                       if (row["number"], row["date"], row["rank"], row["mode"]) ==
                       (item.number, date, str(rank), "cleaned")]
        if not isclose(float(source_row["P_refined"]), period, rel_tol=1e-12):
            raise ValueError(f"最终周期与原候选不符：{item.number} {method} {date} {rank}")
        dates = re.findall(r"^✅ (\d{8}): \d+ points$", (folder / "logs/run.log").read_text(
            encoding="utf-8"), re.MULTILINE) if multi else [date]
        if not dates or (multi and len(dates) < 2):
            raise ValueError(f"没有找到参与拟合的日期：{item.number} {method}")
        dates = sorted(set(map(iso, dates)))
        ref = reference.get((method, item.number, date), {})
        if not ref and multi:
            # The multi-night table contains only pipeline-recommended fits.
            # Reference information is object-level and also appears in that method's nightly rows.
            ref = reference.get((method, item.number, dates[0].replace("-", "")), {})
        single_cluster = next((c for c in item.single
                               if any(f.key == (method, date, rank, period) for f in c.members)), None)
        record = {
            "number": item.number, "name": item.name,
            "date": "multinight" if multi else dates[0], "observation_dates": "|".join(dates),
            "first_observation_date": dates[0], "last_observation_date": dates[-1],
            "observation_nights": len(dates), "photometry": method, "selection_scope": scope,
            "grade": summary.grade_for(item, decisions), "original_grade": item.grade,
            "manual_grade": override, "rank": rank, "P_refined": source_row["P_refined"],
            "single_period_group_count": single_cluster.count if single_cluster else None,
            "single_period_group_nights": single_cluster.nights if single_cluster else None,
            "single_valid_selections": item.single_total,
            "single_period_group_fraction": single_cluster.count / item.single_total if single_cluster else None,
            "MPC_period": ref.get("MPC_period"), "MPC_U": ref.get("MPC_U"), "MPC_H": ref.get("MPC_H"),
            "candidate_csv": str(path), "plot_path": source_row["plot_path"],
        }
        record.update({field: source_row.get(field) for field in FIT_FIELDS})
        if not Path(record["plot_path"]).is_file():
            raise FileNotFoundError(record["plot_path"])
        records.append(record)
    expected = sum(scope in {"single", "multi"} and period is not None
                   for _, scope, _, _, _, period in decisions.values())
    if not records or len(records) != expected or len({r["number"] for r in records}) != len(records):
        raise ValueError("导出数和有效最终选择数不一致")
    with NamedTemporaryFile(mode="w", encoding="utf-8-sig", newline="", dir=output.parent,
                            delete=False) as stream:
        temporary = Path(stream.name)
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    temporary.replace(output)
    print("rows", len(records), "scope", dict(Counter(r["selection_scope"] for r in records)),
          "grade", dict(Counter(r["grade"] for r in records)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
