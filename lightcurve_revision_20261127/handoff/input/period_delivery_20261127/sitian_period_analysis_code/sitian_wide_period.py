"""Extend the original TMTS search without replacing its Fourier fits."""
import inspect

import numpy as np
import pandas as pd

MIN_PERIOD_H = 1.0


def search_bounds(time):
    """Return the initial search bounds in hours from the sampled light curve."""
    unique = np.unique(np.asarray(time, dtype=float))
    baseline = (unique[-1] - unique[0]) * 24 if len(unique) else 0.0
    return MIN_PERIOD_H, baseline


def pdm_grid(lower, upper, baseline):
    """Oversample the frequency resolution where practical and densify long periods."""
    low_freq, high_freq = 24 / upper, 24 / lower
    target = int(np.ceil((high_freq - low_freq) * baseline / 24 * 5)) + 1
    frequencies = np.linspace(low_freq, high_freq, np.clip(target, 80, 1200))
    long_periods = np.geomspace(max(lower, 10), upper, 240) if upper > 10 else []
    return np.unique(np.r_[24 / frequencies, long_periods]) / 24


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Unexpected TMTS source near {old!r}")
    return source.replace(old, new, 1)


def configure_wide_search(module):
    def install(function, replacements):
        source = inspect.getsource(function)
        for old, new in replacements:
            source = replace_once(source, old, new)
        exec(compile(source, function.__code__.co_filename, "exec"), vars(module))

    class TrialPeriods:
        mode = "period"

        def __init__(self, values):
            self.values = values

        def __iter__(self):
            return iter(self.values)

    def wide_pdm(time, mag):
        lower, upper = search_bounds(time)
        if lower >= upper:
            return np.array([]), np.array([]), None, None
        grid = pdm_grid(lower, upper, upper)
        pdm = module.pyPDM.PyPDM(np.asarray(time), np.asarray(mag))
        periods, theta = pdm.pdmEquiBinCover(10, 3, TrialPeriods(grid))
        best = periods[np.nanargmin(theta)] * 24 if np.isfinite(theta).any() else None
        return periods, theta, best, 2 * best if best is not None else None

    def save_candidates(result_folder, time, candidates, date, mode):
        lower, upper = search_bounds(time)
        directory = result_folder / "period_analysis" / "wide_spectral_candidates"
        directory.mkdir(parents=True, exist_ok=True)
        table = pd.DataFrame(candidates)
        if table.empty:
            table = pd.DataFrame(columns=["candidate_period", "source"])
        table["search_min_h"] = lower
        table["search_max_h"] = upper
        table["date"] = date
        table["mode"] = mode
        best = candidates[:3]
        if not any(item["candidate_period"] > 10 for item in best):
            long_candidate = next((item for item in candidates[3:]
                                   if item["candidate_period"] > 10), None)
            if long_candidate is not None:
                best.append(long_candidate)
        ranks = {item["candidate_period"]: rank for rank, item in enumerate(best, 1)}
        table["fit_candidate_rank"] = table["candidate_period"].map(ranks)
        table.to_csv(directory / f"{date}_{mode}.csv", index=False)
        with (directory / "search_bounds.tsv").open("a", encoding="utf-8") as stream:
            if stream.tell() == 0:
                stream.write("date\tmode\tsearch_min_h\tsearch_max_h\n")
            stream.write(f"{date}\t{mode}\t{lower}\t{upper}\n")
        return best

    module.search_bounds = search_bounds
    module.sitian_min_period_h = MIN_PERIOD_H
    module.save_wide_candidates = save_candidates
    install(module.phase_fold_and_plot_P_only, [
        ("P_min = best_period * (1 - current_frac)",
         "P_min = max(sitian_min_period_h, best_period * (1 - current_frac))"),
    ])
    bounds = ("min_period, max_period = search_bounds(relative_epoch)\n"
              "    if min_period >= max_period:\n"
              "        return np.array([]), np.array([]), None, None")
    install(module.Period_analysis_LS_2, [
        ("min_period = 1\n    max_period = 10", bounds),
        ("samples_per_peak=25", "samples_per_peak=10"),
    ])
    install(module.Period_analysis_FFT_2, [
        ("min_period = 1\n    max_period = 10", bounds),
        ("if len(period_hours) == 0:\n        return None, None, None, None",
         "if len(period_hours) == 0:\n        return period_hours, fft_power, None, None"),
        ("return None, None, None, None", "return np.array([]), np.array([]), None, None"),
    ])
    module.Period_analysis_PDM = wide_pdm
    install(module.period_analysis_main_2_valid_new_modified, [
        ("def select_local_fourier_candidates(relative_epoch, H, ls_result, pdm_result):",
         "def select_local_fourier_candidates(relative_epoch, H, ls_result, pdm_result, date, mode):"),
        ("        extrema = []", "        lower, upper = search_bounds(relative_epoch)\n        extrema = []"),
        ("(periods >= 1.0) & (periods <= 10.0)\n            periods, power",
         "(periods >= lower * (1 - 1e-12)) & (periods <= upper * (1 + 1e-12))\n            periods, power"),
        ("(periods >= 1.0) & (periods <= 10.0)\n            periods, theta",
         "(periods >= lower * (1 - 1e-12)) & (periods <= upper * (1 + 1e-12))\n            periods, theta"),
        ("find_peaks(power[5:-5], prominence=0.05)", "find_peaks(power, prominence=0.05)"),
        ("zip(peaks + 5, properties", "zip(peaks, properties"),
        ("        if not extrema:\n            return []",
         "        if not extrema:\n            return save_wide_candidates(result_folder, relative_epoch, [], date, mode)"),
        ("        return merged[:3]",
         "        return save_wide_candidates(result_folder, relative_epoch, merged, date, mode)"),
        ("relative_epoch, H, ls_result, pdm_result\n", "relative_epoch, H, ls_result, pdm_result, date, mode\n"),
        ('    valid_nights = df_total[\n        pd.to_numeric(\n            df_total["P_refined"], errors="coerce"\n        ).notna()\n    ].copy()',
         '    valid_nights = df_total.copy()'),
        ("                    pdm_multi\n", '                    pdm_multi, "multinight", "cleaned"\n'),
    ])


def publish_wide_products(output, methods, plots):
    """Index long-period peaks and include the extra fit in candidate summaries."""
    for method in methods:
        tables = []
        for asteroid in sorted((output / method).glob("[0-9]*")):
            period_dir = asteroid / "period_analysis"
            for path in sorted((period_dir / "wide_spectral_candidates").glob("*.csv")):
                spectrum = pd.read_csv(path, dtype={"date": str})
                long = spectrum.loc[spectrum.candidate_period.gt(10)].copy()
                if long.empty:
                    continue
                date, mode = path.stem.split("_")
                if date == "multinight":
                    folder = period_dir / "multinight"
                    fits = folder / f"{asteroid.name}_multinight_candidates.csv"
                    summary = folder / f"{asteroid.name}_multinight_candidates_summary.png"
                    image_stem = f"{asteroid.name}_multinight_candidate_{{rank}}"
                    title = "Multinight"
                else:
                    folder = period_dir / "local_fourier_candidates" / mode
                    fits = folder / f"{asteroid.name}_{mode}_three_candidates.csv"
                    summary = folder / f"{asteroid.name}_{date}_{mode}_candidates_summary.png"
                    image_stem = f"{asteroid.name}_{date}_{mode}_candidate_{{rank}}_phase"
                    title = f"{date} | {mode.title()}"
                if fits.is_file():
                    fitted = pd.read_csv(fits, dtype={"date": str})
                    columns = ["rank", "P_refined", "coverage_ratio", "local_rank", "status", "plot_path"]
                    fitted = fitted.loc[fitted.date.eq(date)].reindex(columns=columns)
                    long = long.merge(fitted, left_on="fit_candidate_rank", right_on="rank",
                                      how="left", validate="many_to_one").drop(columns="rank")
                long.insert(0, "number", asteroid.name)
                tables.append(long)
                if mode == "cleaned" and long.fit_candidate_rank.eq(4).any():
                    _draw_extra_summary(plots, asteroid.name, folder, image_stem, title, summary,
                                        date == "multinight")
        if tables:
            pd.concat(tables, ignore_index=True).to_csv(
                output / method / "long_period_candidates.tsv", sep="\t", index=False
            )


def _draw_extra_summary(plots, number, folder, image_stem, title, summary, multinight):
    panels = {}
    for rank in range(1, 5):
        directory = folder if multinight else folder / f"candidate_{rank}"
        stem = image_stem.format(rank=rank)
        paths = {"phase": directory / f"{stem}.png",
                 "scan": directory / f"{stem}_P_period_error_scan.png"}
        panels[rank] = {kind: path for kind, path in paths.items() if path.is_file()}
    if not panels[4]:
        return
    original = plots.CANDIDATES
    try:
        plots.CANDIDATES = [1, 2, 3, 4]
        temporary = summary.with_name(f".{summary.name}")
        if plots.create_summary(number, title, panels, temporary):
            temporary.replace(summary)
    finally:
        plots.CANDIDATES = original
