from math import log
from turtle import up
import sys
import numpy as np
import shutil
from astropy.timeseries import LombScargle
from scipy.fft import fft, fftfreq
from scipy.interpolate import interp1d
from PyAstronomy.pyTiming import pyPDM
from pathlib import Path
import pandas as pd
from datetime import datetime
from search_for_peroid_by_MPC import query_period_by_number_H, query_period_by_number
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from sklearn.cluster import KMeans

LOG_FOLDER = Path("/mnt/nfs2/TMTS-asteroids/logs")
LOG_FOLDER.mkdir(exist_ok=True)

log_period = LOG_FOLDER / "period_dr4.txt"

log_file = LOG_FOLDER / f"period_run_dr_2_2_log.log"

class Logger:
    def __init__(self, log_file):
        import sys
        self.terminal = sys.__stdout__   # ⭐ 用原始 stdout（关键）
        self.log = open(log_file, "w", encoding="utf-8")

        from datetime import datetime
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.log.write(f"===== START {now} =====\n")
        self.log.flush()

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.log.flush()   # ⭐ 强制写入

    def flush(self):
        self.terminal.flush()
        self.log.flush()

def count_lines(file):
    """统计文件行数"""
    with open(file, "r") as f:
        return sum(1 for _ in f)

def save_period_analysis_sci_ori(ls_result=None, pdm_result=None, fft_result=None,
                             prefix="PeriodAnalysis",save_path = None,name=None):
    """
    分别保存 LS、PDM、FFT 的周期分析图，符合SCI论文标准。
    
    参数:
        ls_result : tuple
            (period_hours, power, best_period, best_period_double)
        pdm_result : tuple
            (period_days, theta, best_period_double)
        fft_result : tuple
            (period_hours, fft_power, best_period_double)
        prefix : str
            文件名前缀
    """
    save_dir = save_path / "period_analysis"
    save_dir.mkdir(parents=True, exist_ok=True)

    # Lomb-Scargle
    if ls_result is not None:
        period_hours, power, ls_best_period, ls_best_period_double = ls_result
        plt.figure(figsize=(6,4))
        plt.plot(period_hours, power, color='black', lw=1)
        plt.axvline(ls_best_period, color='red', linestyle='--', lw=1,
                    label=f'Best: {ls_best_period:.2f} h')
        plt.axvline(ls_best_period_double, color='blue', linestyle=':', lw=1,
                    label=f'Double: {ls_best_period_double:.2f} h')
        plt.xlabel("Period [hours]", fontsize=12)
        plt.ylabel("Power", fontsize=12)
        plt.title(f"({name}) Lomb-Scargle Periodogram", fontsize=12)
        plt.legend(fontsize=10, frameon=False)
        plt.grid(True, linestyle=':', linewidth=0.5, alpha=0.7)
        plt.tight_layout()
        if save_path:
            plt.savefig(save_dir/ f"{name}_{prefix}_LS.png", dpi=300)
        plt.close()

    # PDM
    if pdm_result is not None:
        f1, t1, pdm_best_period_hour, pdm_best_period_double = pdm_result
        periods_hr = f1 * 24  # 原周期是天 → 小时

        plt.figure(figsize=(6,4))
        plt.plot(periods_hr, t1, color='black', lw=1)

        # 标记最佳双周期
        plt.axvline(pdm_best_period_double, color='red', linestyle='--', lw=1,
                    label=f'Best Double: {pdm_best_period_double:.2f} h')
        plt.axvline(pdm_best_period_hour, color='red', linestyle=':', lw=1,
                    label=f'Best Hour: {pdm_best_period_hour:.2f} h')

        # ★ 避免 matplotlib 渲染错误，正确写法如下
        plt.ylabel(r"$\theta$", fontsize=12)

        plt.xlabel("Period [hours]", fontsize=12)
        plt.title(f"({name}) Phase Dispersion Minimization (PDM)", fontsize=12)
        plt.legend(fontsize=10, frameon=False)
        plt.grid(True, linestyle=':', linewidth=0.5, alpha=0.7)
        plt.tight_layout()

    # 保存
    if save_path:
        plt.savefig(save_dir / f"{name}_{prefix}_PDM.png", dpi=300)

    plt.close()

    # FFT
    if fft_result is not None:
        period_hours, fft_power, fft_best_period, fft_best_period_double = fft_result
        plt.figure(figsize=(6,4))
        plt.plot(period_hours, fft_power, color='black', lw=1)
        plt.axvline(fft_best_period, color='blue', linestyle=':', lw=1,
                    label=f'Best: {fft_best_period:.2f} h')
        plt.axvline(fft_best_period_double, color='red', linestyle='--', lw=1,
                    label=f'Best Double: {fft_best_period_double:.2f} h')
        plt.xlabel("Period [hours]", fontsize=12)
        plt.ylabel("FFT Power", fontsize=12)
        plt.title(f"({name}) FFT Period Analysis", fontsize=12)
        plt.legend(fontsize=10, frameon=False)
        plt.grid(True, linestyle=':', linewidth=0.5, alpha=0.7)
        plt.tight_layout()
        if save_path:
            plt.savefig(save_dir/ f"{name}_{prefix}_FFT.png", dpi=300)
        plt.close()

    df = pd.DataFrame([{
    "LS_period_hours": ls_best_period if ls_result is not None else None,
    "LS_double_period_hours": ls_best_period_double if ls_result is not None else None,

    "PDM_best_period_hours": pdm_best_period_hour if pdm_result is not None else None,
    "PDM_double_period_hours": pdm_best_period_double if pdm_result is not None else None,
    "FFT_best_period_hours": fft_best_period if fft_result is not None else None,
    "FFT_double_period_hours": fft_best_period_double if fft_result is not None else None,

    "number": name,
    "date": prefix.split('_')[0]}])

    return df

def save_period_analysis_sci(ls_result=None, pdm_result=None, fft_result=None,
                             prefix="PeriodAnalysis",save_path = None,name=None):
    """
    分别保存 LS、PDM、FFT 的周期分析图，符合SCI论文标准。
    
    参数:
        ls_result : tuple
            (period_hours, power, best_period, best_period_double)
        pdm_result : tuple
            (period_days, theta, best_period_double)
        fft_result : tuple
            (period_hours, fft_power, best_period_double)
        prefix : str
            文件名前缀
    """
    save_dir = save_path / "period_analysis"
    save_dir.mkdir(parents=True, exist_ok=True)

    # 先初始化变量，防止 None 未定义
    ls_best_period = None
    ls_best_period_double = None
    pdm_best_period_hour = None
    pdm_best_period_double = None
    fft_best_period = None
    fft_best_period_double = None

    # Lomb-Scargle
    if ls_result is not None:
        period_hours, power, ls_best_period, ls_best_period_double = ls_result
        plt.figure(figsize=(6,4))
        plt.plot(period_hours, power, color='black', lw=1)

        if ls_best_period is not None:
            plt.axvline(ls_best_period, color='red', linestyle='--', lw=1,
                        label=f'Best: {ls_best_period:.2f} h')

        if ls_best_period_double is not None:
            plt.axvline(ls_best_period_double, color='blue', linestyle=':', lw=1,
                        label=f'Double: {ls_best_period_double:.2f} h')

        plt.xlabel("Period [hours]", fontsize=12)
        plt.ylabel("Power", fontsize=12)
        plt.title(f"({name}) Lomb-Scargle Periodogram", fontsize=12)
        plt.legend(fontsize=10, frameon=False)
        plt.grid(True, linestyle=':', linewidth=0.5, alpha=0.7)
        plt.tight_layout()
        if save_path:
            plt.savefig(save_dir/ f"{name}_{prefix}_LS.png", dpi=300)
        plt.close()

    # PDM
    if pdm_result is not None:
        f1, t1, pdm_best_period_hour, pdm_best_period_double = pdm_result
        periods_hr = f1 * 24

        plt.figure(figsize=(6,4))
        plt.plot(periods_hr, t1, color='black', lw=1)

        if pdm_best_period_double is not None:
            plt.axvline(pdm_best_period_double, color='red', linestyle='--', lw=1,
                        label=f'Best Double: {pdm_best_period_double:.2f} h')

        if pdm_best_period_hour is not None:
            plt.axvline(pdm_best_period_hour, color='red', linestyle=':', lw=1,
                        label=f'Best Hour: {pdm_best_period_hour:.2f} h')

        plt.ylabel(r"$\theta$", fontsize=12)
        plt.xlabel("Period [hours]", fontsize=12)
        plt.title(f"({name}) Phase Dispersion Minimization (PDM)", fontsize=12)
        plt.legend(fontsize=10, frameon=False)
        plt.grid(True, linestyle=':', linewidth=0.5, alpha=0.7)
        plt.tight_layout()

        if save_path:
            plt.savefig(save_dir / f"{name}_{prefix}_PDM.png", dpi=300)

        plt.close()

    # FFT
    if fft_result is not None:
        period_hours, fft_power, fft_best_period, fft_best_period_double = fft_result
        plt.figure(figsize=(6,4))
        plt.plot(period_hours, fft_power, color='black', lw=1)

        if fft_best_period is not None:
            plt.axvline(fft_best_period, color='blue', linestyle=':', lw=1,
                        label=f'Best: {fft_best_period:.2f} h')

        if fft_best_period_double is not None:
            plt.axvline(fft_best_period_double, color='red', linestyle='--', lw=1,
                        label=f'Best Double: {fft_best_period_double:.2f} h')

        plt.xlabel("Period [hours]", fontsize=12)
        plt.ylabel("FFT Power", fontsize=12)
        plt.title(f"({name}) FFT Period Analysis", fontsize=12)
        plt.legend(fontsize=10, frameon=False)
        plt.grid(True, linestyle=':', linewidth=0.5, alpha=0.7)
        plt.tight_layout()
        if save_path:
            plt.savefig(save_dir/ f"{name}_{prefix}_FFT.png", dpi=300)
        plt.close()

    df = pd.DataFrame([{
    "LS_period_hours": ls_best_period,
    "LS_double_period_hours": ls_best_period_double,

    "PDM_best_period_hours": pdm_best_period_hour,
    "PDM_double_period_hours": pdm_best_period_double,

    "FFT_best_period_hours": fft_best_period,
    "FFT_double_period_hours": fft_best_period_double,

    "number": name,
    "date": prefix.split('_')[0]}])

    return df

def Period_analysis_LS_ori(relative_epoch, H):
    relative_epoch = np.array(relative_epoch)
    H = np.array(H)

    # ---- 清洗非法数据 ----
    mask = np.isfinite(relative_epoch) & np.isfinite(H)
    relative_epoch = relative_epoch[mask]
    H = H[mask]

    # ---- 基本保护 ----
    if len(relative_epoch) < 3:
        print("数据点过少，无法进行LS周期分析")
        return None, None, None, None

    if np.ptp(relative_epoch) == 0:
        print("时间没有变化，无法进行LS周期分析")
        return None, None, None, None

    ls = LombScargle(relative_epoch, H)

    # 显式指定频率范围，避免 NaN
    min_freq = 1 / (24 * 1e3)   # 对应最大周期 ~1000小时
    max_freq = 1 / (1 / 24)     # 对应最小周期 1小时

    frequency, power = ls.autopower(minimum_frequency=min_freq,
                                     maximum_frequency=max_freq)

    period_hours = 1 / frequency * 24

    # 设置周期下限
    min_period = 1
    valid = period_hours >= min_period
    valid_periods = period_hours[valid]
    valid_power = power[valid]

    if len(valid_power) == 0:
        print("没有合法周期点")
        return None, None, None, None

    best_period_index = np.argmax(valid_power)
    best_period = valid_periods[best_period_index]
    best_period_double = best_period * 2

    return valid_periods, valid_power, best_period, best_period_double

def Period_analysis_LS(relative_epoch, H):

    relative_epoch = np.asarray(relative_epoch, dtype=float)
    H = np.asarray(H, dtype=float)

    mask = np.isfinite(relative_epoch) & np.isfinite(H)
    relative_epoch = relative_epoch[mask]
    H = H[mask]

    if len(relative_epoch) < 5:
        return None, None, None, None

    ls = LombScargle(relative_epoch, H)

    # -------- 周期范围 (hours) --------
    min_period = 1
    max_period = 10

    min_freq = 1 / (max_period / 24)
    max_freq = 1 / (min_period / 24)

    frequency, power = ls.autopower(
        minimum_frequency=min_freq,
        maximum_frequency=max_freq,
        samples_per_peak=25
    )

    period_hours = 24 / frequency

    best_idx = np.argmax(power)
    best_period = period_hours[best_idx]
    best_double = best_period * 2

    return period_hours, power, best_period, best_double

def Period_analysis_LS_2(relative_epoch, H):

    relative_epoch = np.asarray(relative_epoch, dtype=float)
    H = np.asarray(H, dtype=float)

    mask = np.isfinite(relative_epoch) & np.isfinite(H)
    relative_epoch = relative_epoch[mask]
    H = H[mask]

    if len(relative_epoch) < 5:
        return None, None, None, None

    ls = LombScargle(relative_epoch, H)

    # -------- 周期范围 (hours) --------
    min_period = 1
    max_period = 10

    min_freq = 1 / (max_period / 24)
    max_freq = 1 / (min_period / 24)

    frequency, power = ls.autopower(
        minimum_frequency=min_freq,
        maximum_frequency=max_freq,
        samples_per_peak=25
    )

    period_hours = 24 / frequency

    # -------- 去掉边界点 --------
    edge = 5
    power_cut = power[edge:-edge]
    period_cut = period_hours[edge:-edge]

    # -------- 找局部峰 --------
    peaks, _ = find_peaks(power_cut, prominence=0.05)

    if len(peaks) == 0:
        return period_hours, power, None, None

    # 在局部峰里选最高
    best_peak = peaks[np.argmax(power_cut[peaks])]
    best_period = period_cut[best_peak]

    best_double = best_period * 2

    return period_hours, power, best_period, best_double

# Period_analysis_PDM: 使用PDM方法进行周期分析
def Period_analysis_PDM(relative_epoch, H):
    # 清理数据，去除NaN和无效值
    valid_data = ~np.isnan(relative_epoch) & ~np.isnan(H)
    relative_epoch_cleaned = relative_epoch[valid_data].values
    H_cleaned = H[valid_data].values

    # period模式：周期范围 0.05天 ~ 10天，步长0.001天
    S = pyPDM.Scanner(minVal=0.05, maxVal=0.5, dVal=0.001, mode="period")
    P = pyPDM.PyPDM(relative_epoch_cleaned, H_cleaned)

    # PDM分析
    f1, t1 = P.pdmEquiBinCover(10, 3, S)  # f1是周期（天），t1是theta值
    # 可选：f2, t2 = P.pdmEquiBin(10, S)  # 如只用一种方法，可省略

    # 找到最小theta的周期（t1越小越好）
    min_idx = np.argmin(t1)
    best_period_day = f1[min_idx]      # 单位：天
    best_period_hour = best_period_day * 24  # 单位：小时
    best_period_double = best_period_hour * 2

    return f1, t1, best_period_hour, best_period_double


# Period_analysis_FFT: 使用FFT方法进行周期分析
def Period_analysis_FFT_ori(relative_epoch, H):
    # 去除NaN
    valid = ~np.isnan(relative_epoch) & ~np.isnan(H)
    x = relative_epoch[valid].values
    y = H[valid].values

    # 构建等间隔网格插值
    N = 2048  # 你可以适当调整点数
    x_uniform = np.linspace(x.min(), x.max(), N)
    f_interp = interp1d(x, y, kind='linear', fill_value="extrapolate")
    y_uniform = f_interp(x_uniform)
    
    # 去均值
    y_uniform = y_uniform - np.mean(y_uniform)
    
    # 采样间隔和采样率
    dt = (x_uniform[1] - x_uniform[0])
    fs = 1 / dt  # 每天多少点
    
    # 做FFT
    fft_vals = fft(y_uniform)
    freqs = fftfreq(N, dt)  # 单位是 1/天
    
    # 只保留正频率分量
    pos_mask = freqs > 0
    freqs = freqs[pos_mask]
    fft_power = np.abs(fft_vals[pos_mask])

    # 转化为周期（天）和（小时）
    period_days = 1 / freqs
    period_hours = period_days * 24

    # 排除过短和过长周期
    min_period = 1    # 小于1小时不要
    max_period = 500  # 大于xx小时不要
    valid_idx = (period_hours >= min_period) & (period_hours <= max_period)
    period_hours = period_hours[valid_idx]
    fft_power = fft_power[valid_idx]

    # 找最大幅值
    best_idx = np.argmax(fft_power)
    best_period = period_hours[best_idx]
    best_period_double = best_period * 2

    return period_hours, fft_power, best_period, best_period_double

def Period_analysis_FFT(relative_epoch, H):

    relative_epoch = np.asarray(relative_epoch, dtype=float)
    H = np.asarray(H, dtype=float)

    # 去除非法数据
    mask = np.isfinite(relative_epoch) & np.isfinite(H)
    x = relative_epoch[mask]
    y = H[mask]

    if len(x) < 5:
        return None, None, None, None

    # ---- 插值到均匀网格 ----
    N = max(512, len(x) * 4)

    x_uniform = np.linspace(x.min(), x.max(), N)

    f_interp = interp1d(x, y, kind='linear', fill_value="extrapolate")
    y_uniform = f_interp(x_uniform)

    # 去均值
    y_uniform = y_uniform - np.mean(y_uniform)

    # ---- FFT ----
    dt = x_uniform[1] - x_uniform[0]

    fft_vals = fft(y_uniform)
    freqs = fftfreq(N, dt)

    # 只保留正频率
    mask = freqs > 0
    freqs = freqs[mask]
    power = np.abs(fft_vals[mask])

    # ---- 转周期 ----
    period_hours = 24 / freqs

    # 限制周期范围
    min_period = 1
    max_period = 10

    valid = (period_hours >= min_period) & (period_hours <= max_period)

    period_hours = period_hours[valid]
    power = power[valid]

    if len(power) == 0:
        return None, None, None, None

    best_idx = np.argmax(power)

    best_period = period_hours[best_idx]
    best_double = best_period * 2

    return period_hours, power, best_period, best_double

# Period_analysis_FFT: 使用FFT方法进行周期分析
def Period_analysis_FFT_2(relative_epoch, H):

    # 去除NaN
    valid = ~np.isnan(relative_epoch) & ~np.isnan(H)
    x = relative_epoch[valid].values
    y = H[valid].values

    if len(x) < 5:
        return None, None, None, None

    # 构建等间隔网格插值
    N = 2048
    x_uniform = np.linspace(x.min(), x.max(), N)

    f_interp = interp1d(x, y, kind='linear', fill_value="extrapolate")
    y_uniform = f_interp(x_uniform)

    # 去均值
    y_uniform = y_uniform - np.mean(y_uniform)

    # 采样间隔
    dt = (x_uniform[1] - x_uniform[0])

    # FFT
    fft_vals = fft(y_uniform)
    freqs = fftfreq(N, dt)

    # 只保留正频率
    pos_mask = freqs > 0
    freqs = freqs[pos_mask]
    fft_power = np.abs(fft_vals[pos_mask])

    # 转为周期
    period_hours = 24 / freqs

    # 周期范围
    min_period = 1
    max_period = 10

    valid_idx = (period_hours >= min_period) & (period_hours <= max_period)
    period_hours = period_hours[valid_idx]
    fft_power = fft_power[valid_idx]

    if len(period_hours) == 0:
        return None, None, None, None

    # ---------- 找局部最大值 ----------
    peaks, _ = find_peaks(fft_power)

    if len(peaks) == 0:
        return period_hours, fft_power, None, None

    best_peak = peaks[np.argmax(fft_power[peaks])]
    best_period = period_hours[best_peak]

    best_period_double = best_period * 2

    return period_hours, fft_power, best_period, best_period_double

def choose_best_period_ori(row, tol=0.1):
    """
    根据 cleaned 六个周期 + MPC 周期选择最佳周期
    """

    def to_float_hours(x):
        if x is None or pd.isna(x):
            return np.nan
        if hasattr(x, "value"):  # Astropy Quantity
            return float(x.value)
        return float(x)

    periods = [
        row.get("LS_period_hours_cleaned"),
        row.get("LS_double_period_hours_cleaned"),
        row.get("PDM_best_period_hours_cleaned"),
        row.get("PDM_double_period_hours_cleaned")
    ]

    periods = [to_float_hours(p) for p in periods]
    periods = [p for p in periods if not np.isnan(p)]

    if len(periods) == 0:
        return np.nan

    mpc_period = to_float_hours(row.get("MPC_period"))

    # =========================
    # 情况1：MPC存在
    # =========================

    if not np.isnan(mpc_period) and mpc_period > 0:

        close = []

        for p in periods:
            if abs(p - mpc_period) / mpc_period < tol:
                close.append(p)

        if len(close) >= 2:
            return float(np.median(close))

        if len(close) == 1:
            return float(close[0])

    # =========================
    # 情况2：cleaned内部一致性
    # =========================

    clusters = []

    for p in periods:

        placed = False

        for cluster in clusters:

            if abs(p - np.median(cluster)) / np.median(cluster) < tol:
                cluster.append(p)
                placed = True
                break

        if not placed:
            clusters.append([p])

    clusters = sorted(clusters, key=len, reverse=True)

    best_cluster = clusters[0]

    return float(np.median(best_cluster))

def choose_best_period(row, tol=0.1):
    """
    根据 cleaned 六个周期内部一致性选择最佳周期
    不参考 MPC
    """

    def to_float_hours(x):
        if x is None or pd.isna(x):
            return np.nan
        if hasattr(x, "value"):  # Astropy Quantity
            return float(x.value)
        return float(x)

    periods = [
        row.get("LS_period_hours_cleaned"),
        row.get("LS_double_period_hours_cleaned"),
        row.get("PDM_best_period_hours_cleaned"),
        row.get("PDM_double_period_hours_cleaned"),
        row.get("FFT_best_period_hours_cleaned"),
        row.get("FFT_double_period_hours_cleaned"),
    ]

    # 转成 float
    periods = [to_float_hours(p) for p in periods]
    periods = [p for p in periods if not np.isnan(p)]

    if len(periods) == 0:
        return np.nan

    # =========================
    # 周期聚类
    # =========================

    clusters = []

    for p in periods:

        placed = False

        for cluster in clusters:

            center = np.median(cluster)

            if abs(p - center) / center < tol:
                cluster.append(p)
                placed = True
                break

        if not placed:
            clusters.append([p])

    # 按 cluster 大小排序
    clusters = sorted(clusters, key=len, reverse=True)

    best_cluster = clusters[0]

    # 如果 cluster 只有一个点且周期很多，说明不一致
    if len(best_cluster) == 1 and len(periods) >= 3:

        scores = []

        for i, p in enumerate(periods):

            score = 0

            for j, q in enumerate(periods):

                if i == j:
                    continue

                r = q / p

                if abs(r - 1) < tol:
                    score += 3

                elif abs(r - 2) < tol:
                    score += 2

                elif abs(r - 0.5) < tol:
                    score += 2

            scores.append(score)

        best = np.argmax(scores)

        if scores[best] == 0:
            # 完全没有支持，返回中位数作为最后选择
            return float(np.median(periods))

        return float(periods[best])

    return float(np.median(best_cluster))

def phase_fold_and_plot(time, mag, period, MPC_period, MPC_U, MPC_H, save_path, title, mag_err=None):

    time = np.array(time)
    mag = np.array(mag)

    if mag_err is not None:
        mag_err = np.array(mag_err)

    # ---------------------------------
    # 自动分夜
    # ---------------------------------

    night_id = np.floor(time)
    unique_nights = np.unique(night_id)

    colors = plt.cm.tab10(np.linspace(0,1,len(unique_nights)))
    night_map = {n:c for n,c in zip(unique_nights, colors)}

    # ---------------------------------
    # 计算周期
    # ---------------------------------

    P = period / 24
    P2 = (2 * period) / 24
    P_half = (0.5 * period) / 24

    phase_P = (time % P) / P
    phase_2P = (time % P2) / P2
    phase_half = (time % P_half) / P_half

    # ---------------------------------
    # Weighted Fourier 拟合
    # ---------------------------------

    def fourier_fit(phase, mag, mag_err=None, order=4, max_iter=5, sigma=2):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        for _ in range(max_iter):

            if mag_err is not None:
                w = 1.0 / (mag_err**2)
            else:
                w = np.ones_like(mag)

            X = [np.ones_like(phase)]

            for k in range(1, order+1):
                X.append(np.cos(2*np.pi*k*phase))
                X.append(np.sin(2*np.pi*k*phase))

            X = np.vstack(X).T

            W = np.sqrt(w)

            Xw = X * W[:, None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff

            residual = mag - model

            std = np.std(residual)

            keep = np.abs(residual) < sigma * std

            if keep.sum() == len(mag):
                break

            phase = phase[keep]
            mag = mag[keep]

            if mag_err is not None:
                mag_err = mag_err[keep]

        # 重新计算 model（非常关键）
        X = [np.ones_like(phase)]

        for k in range(1, order+1):
            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        model = X @ coeff

        residual = np.sqrt(np.mean((mag - model)**2))

        return coeff, residual, phase_orig, mag_orig, phase, mag

    def auto_fourier_fit(phase, mag, mag_err=None, k_min=2, k_max=6):

        best_k = None
        best_coeff = None
        best_res = np.inf

        best_phase_orig = None
        best_mag_orig = None
        best_phase_clean = None
        best_mag_clean = None

        for k in range(k_min, k_max+1):

            coeff, res, p0, m0, p1, m1 = fourier_fit(phase, mag, mag_err, order=k)

            if res < best_res:

                best_res = res
                best_k = k
                best_coeff = coeff

                best_phase_orig = p0
                best_mag_orig = m0
                best_phase_clean = p1
                best_mag_clean = m1

        return best_k, best_coeff, best_res, best_phase_orig, best_mag_orig, best_phase_clean, best_mag_clean

    # ---------------------------------
    # Fourier 曲线生成
    # ---------------------------------

    def fourier_curve(coeff, phase_grid, order=4):

        X = [np.ones_like(phase_grid)]

        for k in range(1, order+1):
            X.append(np.cos(2*np.pi*k*phase_grid))
            X.append(np.sin(2*np.pi*k*phase_grid))

        X = np.vstack(X).T

        return X @ coeff

    def harmonic_power(coeff, order):

        A = []

        for k in range(1, order+1):

            a = coeff[2*k-1]
            b = coeff[2*k]

            Ak = np.sqrt(a*a + b*b)

            A.append(Ak)

        A = np.array(A)

        if len(A) < 2:
            return 0

        return A[1] / (A[0] + 1e-8)

    def count_peaks(coeff, order):

        grid = np.linspace(0,1,1000)

        model = fourier_curve(coeff, grid, order)

        peaks, _ = find_peaks(-model, prominence=0.02)

        return len(peaks)

    def peak_asymmetry(coeff, order):

        grid = np.linspace(0,1,1000)

        model = fourier_curve(coeff, grid, order)

        peaks, _ = find_peaks(-model, prominence=0.02)

        if len(peaks) < 2:
            return 0

        peak_vals = model[peaks]

        peak_vals = np.sort(peak_vals)

        return abs(peak_vals[-1] - peak_vals[-2])

    # ---------------------------------
    # Fourier residual 判断最佳周期
    # ---------------------------------

    def phase_overlap_score(phase, time, period, bins=20):

        P_day = period / 24

        cycle_id = np.floor(time / P_day)

        edges = np.linspace(0,1,bins+1)

        score = 0

        for i in range(bins):

            mask = (phase >= edges[i]) & (phase < edges[i+1])

            if np.sum(mask) >= 2:

                cycles = np.unique(cycle_id[mask])

                if len(cycles) >= 2:
                    score += 1

        return score

    k_half, coeff_half, res_half, phase_half0, mag_half0, phase_half1, mag_half1 = auto_fourier_fit(phase_half, mag, mag_err)
    k_P, coeff_P, res_P, phase_P0, mag_P0, phase_P1, mag_P1 = auto_fourier_fit(phase_P, mag, mag_err)
    k_2P, coeff_2P, res_2P, phase_2P0, mag_2P0, phase_2P1, mag_2P1 = auto_fourier_fit(phase_2P, mag, mag_err)
    
    score_half = phase_overlap_score(phase_half, time, 0.5*period)
    score_P = phase_overlap_score(phase_P, time, period)
    score_2P = phase_overlap_score(phase_2P, time, 2*period)

    def calc_amp(phase):

        k_best, coeff, _, *_ = auto_fourier_fit(phase, mag, mag_err)

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid, k_best)

        return np.percentile(model,95) - np.percentile(model,5)

    amp_half = calc_amp(phase_half)
    amp_P = calc_amp(phase_P)
    amp_2P = calc_amp(phase_2P)

    res_all = np.array([res_half, res_P, res_2P])
    res_norm = res_all / (res_all.max() + 1e-8)

    peaks_half = count_peaks(coeff_half, k_half)
    peaks_P = count_peaks(coeff_P, k_P)
    peaks_2P = count_peaks(coeff_2P, k_2P)

    harm_half = harmonic_power(coeff_half, k_half)
    harm_P = harmonic_power(coeff_P, k_P)
    harm_2P = harmonic_power(coeff_2P, k_2P)

    asym_half = peak_asymmetry(coeff_half, k_half)
    asym_P = peak_asymmetry(coeff_P, k_P)
    asym_2P = peak_asymmetry(coeff_2P, k_2P)

    overlap_all = np.array([score_half, score_P, score_2P])
    overlap_norm = overlap_all / (overlap_all.max() + 1e-8)

    amp_all = np.array([amp_half, amp_P, amp_2P])
    amp_norm = amp_all / (amp_all.max() + 1e-8)

    # ---------------------------------
    # Step1 residual 初筛
    # ---------------------------------

    res_dict = {
        "0.5P": res_half,
        "P": res_P,
        "2P": res_2P
    }

    best_type = min(res_dict, key=res_dict.get)


    # ---------------------------------
    # Step2 Fourier shape 修正
    # ---------------------------------

    # 单峰情况
    if peaks_P <= 1:

        if peaks_2P >= 2:
            best_type = "2P"


    # 双峰情况
    elif peaks_P >= 2:

        # 如果2P明显更好
        if res_2P < res_P * 0.9:
            best_type = "2P"

        # harmonic power 强 → 双峰结构
        elif harm_2P > 0.4:
            best_type = "2P"

        # 0.5P 过折叠
        elif peaks_half >= 3:
            best_type = "P"

        else:
            best_type = "P"

    factor_map = {
        "0.5P": 0.5,
        "P": 1.0,
        "2P": 2.0
    }

    best_period = factor_map[best_type] * period

    amp_map = {
        "0.5P": amp_half,
        "P": amp_P,
        "2P": amp_2P
    }

    amp = amp_map.get(best_type, amp_P)

    # ---------------------------------
    # 作图函数
    # ---------------------------------

    def draw_panel(ax, phase, per):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        # -------- Fourier 拟合 (得到剔除信息) --------

        k_best, coeff, _, phase0, mag0, phase_clean, mag_clean = auto_fourier_fit(
            phase, mag, mag_err
        )

        # 计算 residual 判断剔除点
        model0 = fourier_curve(coeff, phase0, k_best)

        residual = np.abs(mag0 - model0)

        sigma = 3 * np.std(residual)

        removed_mask = residual > sigma

        phase_removed = phase0[removed_mask]
        mag_removed = mag0[removed_mask]

        # ---------------------------------
        # 原始绘图逻辑
        # ---------------------------------

        for c in cycles:

            mask = cycle_id == c

            # 去掉被剔除点
            mask = mask & (~removed_mask)

            color = cycle_map[c]

            if mag_err is not None:

                ax.errorbar(
                    phase[mask],
                    mag[mask],
                    yerr=mag_err[mask],
                    fmt=".",
                    ms=4,
                    color=color,
                    alpha=0.8
                )

            else:

                ax.scatter(
                    phase[mask],
                    mag[mask],
                    s=10,
                    color=color
                )

        # ---------------------------------
        # 被剔除的点
        # ---------------------------------

        ax.scatter(
            phase_removed,
            mag_removed,
            s=40,
            marker="x",
            color="gray",
            alpha=0.7,
            label="removed"
        )

        # ---------------------------------
        # Fourier 曲线
        # ---------------------------------

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid, k_best)

        ax.plot(grid, model, color="black", lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_title(f"{per:.3f} h")


    # ---------------------------------
    # 三联图
    # ---------------------------------

    fig, axes = plt.subplots(1,3, figsize=(14,4))

    panels = [
        ("0.5P", phase_half, 0.5*period),
        ("P", phase_P, period),
        ("2P", phase_2P, 2*period)
    ]

    for ax, (_, phase, per) in zip(axes, panels):

        draw_panel(ax, phase, per)

    axes[0].set_ylabel("Magnitude")

    # ---------------------------------
    # 周期误差
    # ---------------------------------

    time_span_day = time.max() - time.min()

    period_error = best_period**2 / (2 * time_span_day * 24)

    fig.suptitle(
        f"{title} | Best={best_type} | P={best_period:.3f}±{period_error:.4f} h | Δmag={amp:.3f} | MPC_period={MPC_period} h | MPC_U={MPC_U} | MPC_H={MPC_H}",
        fontsize=12
    )

    plt.tight_layout()

    plt.savefig(save_path, dpi=300)

    plt.close()


    # ---------------------------------
    # 单独图
    # ---------------------------------

    save_path = Path(save_path)

    base = save_path.stem

    folder = save_path.parent

    for label, phase, per in panels:

        fig, ax = plt.subplots(figsize=(6,4))

        draw_panel(ax, phase, per)

        ax.set_ylabel("Magnitude")

        plt.title(f"{title} | {label}={per:.3f} h")

        plt.tight_layout()

        plt.savefig(folder / f"{base}_{label}.png", dpi=300)

        plt.close()

    return best_period

def phase_fold_and_plot_ori(time, mag, period, MPC_period, MPC_U, MPC_H, save_path, title, mag_err=None):

    time = np.array(time)
    mag = np.array(mag)

    if mag_err is not None:
        mag_err = np.array(mag_err)

    # ---------------------------------
    # 自动分夜
    # ---------------------------------

    night_id = np.floor(time)
    unique_nights = np.unique(night_id)

    colors = plt.cm.tab10(np.linspace(0,1,len(unique_nights)))
    night_map = {n:c for n,c in zip(unique_nights, colors)}

    # ---------------------------------
    # 计算周期
    # ---------------------------------

    P = period / 24
    P2 = (2 * period) / 24
    P_half = (0.5 * period) / 24

    phase_P = (time % P) / P
    phase_2P = (time % P2) / P2
    phase_half = (time % P_half) / P_half

    # ---------------------------------
    # Weighted Fourier 拟合
    # ---------------------------------

    def fourier_fit(phase, mag, mag_err=None, order=4):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)
            w = 1.0 / (mag_err**2)
        else:
            w = np.ones_like(mag)

        # 设计矩阵

        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        # 加权最小二乘

        W = np.sqrt(w)

        Xw = X * W[:, None]
        yw = mag * W

        coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

        model = X @ coeff

        # weighted residual

        residual = np.sqrt(np.mean(((mag - model)/np.sqrt(w))**2))

        return coeff, residual

    # ---------------------------------
    # Fourier 曲线生成
    # ---------------------------------

    def fourier_curve(coeff, phase_grid, order=4):

        X = [np.ones_like(phase_grid)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase_grid))
            X.append(np.sin(2*np.pi*k*phase_grid))

        X = np.vstack(X).T

        return X @ coeff

    # ---------------------------------
    # Fourier residual 判断最佳周期
    # ---------------------------------

    def phase_overlap_score(phase, time, period, bins=20):

        P_day = period / 24

        cycle_id = np.floor(time / P_day)

        edges = np.linspace(0,1,bins+1)

        score = 0

        for i in range(bins):

            mask = (phase >= edges[i]) & (phase < edges[i+1])

            if np.sum(mask) >= 2:

                # 检查是否来自不同 cycle
                cycles = np.unique(cycle_id[mask])

                if len(cycles) >= 2:
                    score += 1

        return score

    _, res_half = fourier_fit(phase_half, mag, mag_err)
    _, res_P = fourier_fit(phase_P, mag, mag_err)
    _, res_2P = fourier_fit(phase_2P, mag, mag_err)

    score_half = phase_overlap_score(phase_half, time, 0.5*period)
    score_P = phase_overlap_score(phase_P, time, period)
    score_2P = phase_overlap_score(phase_2P, time, 2*period)

    # amplitude from Fourier model
    def calc_amp(phase):

        coeff, _ = fourier_fit(phase, mag, mag_err)

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid)

        return np.percentile(model,95) - np.percentile(model,5)

    amp_half = calc_amp(phase_half)
    amp_P = calc_amp(phase_P)
    amp_2P = calc_amp(phase_2P)

    # 归一化
    res_all = np.array([res_half, res_P, res_2P])
    res_norm = res_all / (res_all.max() + 1e-8)

    overlap_all = np.array([score_half, score_P, score_2P])
    overlap_norm = overlap_all / (overlap_all.max() + 1e-8)

    amp_all = np.array([amp_half, amp_P, amp_2P])
    amp_norm = amp_all / (amp_all.max() + 1e-8)

    # 综合评分
    w1 = 0.5
    w2 = 0.3
    w3 = 0.2

    scores = {}

    types = ["0.5P","P","2P"]

    for i,t in enumerate(types):

        scores[t] = (
            w1 * overlap_norm[i]
            - w2 * res_norm[i]
            + w3 * amp_norm[i]
        )

    best_type = max(scores, key=scores.get)

    factor_map = {
        "0.5P": 0.5,
        "P": 1.0,
        "2P": 2.0
    }

    best_period = factor_map[best_type] * period

    amp_map = {
        "0.5P": amp_half,
        "P": amp_P,
        "2P": amp_2P
    }

    amp = amp_map[best_type]

    # ---------------------------------
    # 作图函数
    # ---------------------------------

    def draw_panel(ax, phase, per):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        for c in cycles:

            mask = cycle_id == c
            color = cycle_map[c]

            if mag_err is not None:

                ax.errorbar(
                    phase[mask],
                    mag[mask],
                    yerr=mag_err[mask],
                    fmt=".",
                    ms=4,
                    color=color,
                    alpha=0.8
                )

            else:

                ax.scatter(
                    phase[mask],
                    mag[mask],
                    s=10,
                    color=color
                )

        # Fourier 拟合曲线

        coeff, _ = fourier_fit(phase, mag, mag_err)

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid)

        ax.plot(grid, model, color="black", lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_title(f"{per:.3f} h")

    # ---------------------------------
    # 三联图
    # ---------------------------------

    fig, axes = plt.subplots(1,3, figsize=(14,4))

    panels = [
        ("0.5P", phase_half, 0.5*period),
        ("P", phase_P, period),
        ("2P", phase_2P, 2*period)
    ]

    for ax, (_, phase, per) in zip(axes, panels):

        draw_panel(ax, phase, per)

    axes[0].set_ylabel("Magnitude")

    fig.suptitle(
        f"{title} | Best={best_type} | Δmag={amp:.3f} | MPC_period={MPC_period} h | MPC_U={MPC_U} | MPC_H={MPC_H}",
        fontsize=12
    )

    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()

    # ---------------------------------
    # 单独图
    # ---------------------------------

    save_path = Path(save_path)
    base = save_path.stem
    folder = save_path.parent

    for label, phase, per in panels:

        fig, ax = plt.subplots(figsize=(6,4))

        draw_panel(ax, phase, per)

        ax.set_ylabel("Magnitude")

        plt.title(f"{title} | {label}={per:.3f} h")

        plt.tight_layout()

        plt.savefig(folder / f"{base}_{label}.png", dpi=300)

        plt.close()

    # ---------------------------------
    # MPC period phase plot (额外)
    # ---------------------------------

    if MPC_period is not None and not pd.isna(MPC_period) and MPC_period < 10:

        Pm = MPC_period / 24
        Pm2 = (2 * MPC_period) / 24
        Pm_half = (0.5 * MPC_period) / 24

        phase_mpc = (time % Pm) / Pm
        phase_mpc2 = (time % Pm2) / Pm2
        phase_mpc_half = (time % Pm_half) / Pm_half

        mpc_panels = [
            ("MPC_0.5P", phase_mpc_half, 0.5 * MPC_period),
            ("MPC_P", phase_mpc, MPC_period),
            ("MPC_2P", phase_mpc2, 2 * MPC_period)
        ]

        # ---------------------------------
        # MPC 三联图
        # ---------------------------------

        fig, axes = plt.subplots(1,3, figsize=(14,4))

        for ax, (label, phase, per) in zip(axes, mpc_panels):

            draw_panel(ax, phase, per)

        axes[0].set_ylabel("Magnitude")

        fig.suptitle(
            f"{title} | MPC_period={MPC_period:.3f} h | MPC_U={MPC_U} | MPC_H={MPC_H}",
            fontsize=12
        )

        plt.tight_layout()

        plt.savefig(folder / f"{base}_MPC_triplet.png", dpi=300)

        plt.close()

        # ---------------------------------
        # MPC 单独图
        # ---------------------------------

        for label, phase, per in mpc_panels:

            fig, ax = plt.subplots(figsize=(6,4))

            draw_panel(ax, phase, per)

            ax.set_ylabel("Magnitude")

            plt.title(f"{title} | {label}={per:.3f} h")

            plt.tight_layout()

            plt.savefig(folder / f"{base}_{label}.png", dpi=300)

            plt.close()


    return best_period

def phase_fold_and_plot(time, mag, period, MPC_period, MPC_U, MPC_H, save_path, title, mag_err=None):

    time = np.array(time)
    mag = np.array(mag)

    if mag_err is not None:
        mag_err = np.array(mag_err)

    # ---------------------------------
    # 自动分夜
    # ---------------------------------

    night_id = np.floor(time)
    unique_nights = np.unique(night_id)

    colors = plt.cm.tab10(np.linspace(0,1,len(unique_nights)))
    night_map = {n:c for n,c in zip(unique_nights, colors)}

    # ---------------------------------
    # 周期
    # ---------------------------------

    P = period / 24
    P2 = (2 * period) / 24
    P_half = (0.5 * period) / 24

    phase_P = (time % P) / P
    phase_2P = (time % P2) / P2
    phase_half = (time % P_half) / P_half


    # =================================
    # Fourier 拟合 (带 sigma clipping)
    # =================================

    def fourier_fit(phase, mag, mag_err=None, order=4, max_iter=5, sigma=3):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        keep_mask = np.ones(len(phase_orig), dtype=bool)

        for _ in range(max_iter):

            if mag_err is not None:
                w = 1/(mag_err**2)
            else:
                w = np.ones_like(mag)

            X = [np.ones_like(phase)]

            for k in range(1, order+1):

                X.append(np.cos(2*np.pi*k*phase))
                X.append(np.sin(2*np.pi*k*phase))

            X = np.vstack(X).T

            W = np.sqrt(w)

            Xw = X * W[:,None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff

            residual = mag - model

            # ============================
            # 修改部分：考虑 mag_err 的 sigma clipping
            # ============================

            if mag_err is not None:

                norm_res = residual / (mag_err + 1e-8)
                keep = np.abs(norm_res) < sigma

            else:

                std = np.std(residual)
                keep = np.abs(residual) < sigma*std

            if keep.sum() == len(mag):
                break

            phase = phase[keep]
            mag = mag[keep]

            if mag_err is not None:
                mag_err = mag_err[keep]

        # 重新计算 model
        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        model = X @ coeff

        res = np.sqrt(np.mean((mag-model)**2))

        # 构造 keep mask
        keep_mask = np.zeros(len(phase_orig), dtype=bool)

        for i,(p,m) in enumerate(zip(phase_orig,mag_orig)):
            if np.any(np.isclose(p,phase) & np.isclose(m,mag)):
                keep_mask[i] = True

        return coeff,res,phase_orig,mag_orig,phase,mag,keep_mask

    def fourier_fit_huber(phase, mag, mag_err=None, order=4, max_iter=20, delta=1.5):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        # 设计矩阵
        X = [np.ones_like(phase)]

        for k in range(1, order+1):
            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        # 初始权重
        if mag_err is not None:
            w = 1/(mag_err**2)
        else:
            w = np.ones_like(mag)

        for _ in range(max_iter):

            W = np.sqrt(w)

            Xw = X * W[:,None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff
            residual = mag - model

            if mag_err is not None:
                r = residual/(mag_err + 1e-8)
            else:
                r = residual/(np.std(residual)+1e-8)

            abs_r = np.abs(r)

            huber_w = np.ones_like(r)

            mask_large = abs_r > delta
            huber_w[mask_large] = delta/abs_r[mask_large]

            if mag_err is not None:
                w = huber_w/(mag_err**2)
            else:
                w = huber_w

        model = X @ coeff
        res = np.sqrt(np.mean((mag-model)**2))

        keep_mask = np.ones(len(phase_orig), dtype=bool)

        return coeff, res, phase_orig, mag_orig, phase, mag, keep_mask

    # =================================
    # 自动选择 Fourier 阶数
    # =================================

    def auto_fourier_fit(phase, mag, mag_err=None, k_min=2, k_max=6):

        k_max = min(3, int(len(phase)/30))

        best_res = np.inf

        for k in range(k_min,k_max+1):

            coeff,res,p0,m0,p1,m1,mask = fourier_fit(
                phase,mag,mag_err,order=k
            )

            if res < best_res:

                best_res = res
                best_coeff = coeff
                best_k = k

                best_p0 = p0
                best_m0 = m0
                best_p1 = p1
                best_m1 = m1
                best_mask = mask

        return best_coeff,best_res,best_k,best_p0,best_m0,best_p1,best_m1,best_mask


    # =================================
    # Fourier 曲线
    # =================================

    def fourier_curve(coeff, phase_grid):

        order = (len(coeff)-1)//2

        X = [np.ones_like(phase_grid)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase_grid))
            X.append(np.sin(2*np.pi*k*phase_grid))

        X = np.vstack(X).T

        return X @ coeff


    # =================================
    # harmonic power
    # =================================

    def harmonic_power(coeff):

        order = (len(coeff)-1)//2

        A = []

        for k in range(1, order+1):

            a = coeff[2*k-1]
            b = coeff[2*k]

            A.append(np.sqrt(a*a + b*b))

        A = np.array(A)

        if len(A) < 2:
            return 0

        return A[1] / (A[0] + 1e-8)


    # =================================
    # peak 判断
    # =================================

    def count_peaks(coeff):

        grid = np.linspace(0,1,1000)

        model = fourier_curve(coeff, grid)

        # 振幅
        amp = np.percentile(model,95) - np.percentile(model,5)

        # 用振幅定义 prominence
        prom = amp * 0.1

        peaks,_ = find_peaks(-model, prominence=prom)

        return len(peaks)

    def count_peaks_data(phase, mag, bins=20):

        edges = np.linspace(0,1,bins+1)
        bin_center = 0.5*(edges[:-1] + edges[1:])
        bin_mag = []

        for i in range(bins):
            mask = (phase>=edges[i]) & (phase<edges[i+1])
            if np.sum(mask) > 0:
                bin_mag.append(np.median(mag[mask]))
            else:
                bin_mag.append(np.nan)

        bin_mag = np.array(bin_mag)

        valid = np.isfinite(bin_mag)

        peaks,_ = find_peaks(-bin_mag[valid])

        return len(peaks)


    # =================================
    # overlap score
    # =================================

    def phase_overlap_score(phase, time, period, bins=20):

        P_day = period / 24

        cycle_id = np.floor(time / P_day)

        edges = np.linspace(0,1,bins+1)

        score = 0

        for i in range(bins):

            mask = (phase >= edges[i]) & (phase < edges[i+1])

            if np.sum(mask) >= 2:

                cycles = np.unique(cycle_id[mask])

                if len(cycles) >= 2:
                    score += 1

        return score

    # =================================
    # phase coverage
    # =================================

    def phase_coverage(phase, bins=20):

        phase = np.array(phase)

        hist, _ = np.histogram(phase, bins=bins, range=(0,1))

        filled = np.sum(hist > 0)

        return filled / bins


    # =================================
    # 峰不对称度 (双峰判断)
    # =================================

    def peak_asymmetry(coeff):

        grid = np.linspace(0,1,1000)

        model = fourier_curve(coeff, grid)

        amp = np.percentile(model,95) - np.percentile(model,5)
        prom = amp * 0.08

        peaks,_ = find_peaks(-model, prominence=prom, distance=150)

        if len(peaks) < 2:
            return 0

        # 找两个最深的 valley
        vals = model[peaks]

        idx = np.argsort(vals)[-2:]

        return abs(vals[idx[0]] - vals[idx[1]])

    # =================================
    # χ² period scan + plot
    # =================================

    def plot_chi2_period_scan(time, mag, mag_err, best_period,
                            order_fixed,
                            scan_frac=0.2, ngrid=1000,
                            save_path=None):

        # ---------------------------------
        # 固定数据（不做 clipping）
        # ---------------------------------
        time = np.array(time)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(time) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        time = time[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        # ---------------------------------
        # period grid
        # ---------------------------------
        P_min = best_period * (1 - scan_frac)
        P_max = best_period * (1 + scan_frac)

        P_grid = np.linspace(P_min, P_max, ngrid)

        chi2 = []

        # ---------------------------------
        # χ² scan（固定模型）
        # ---------------------------------
        for P in P_grid:

            phase = (time / (P/24.0)) % 1

            coeff, _, _, _, _, _, _ = fourier_fit(
                phase,
                mag,
                mag_err,
                order=order_fixed,
                max_iter=1   # 不做 clipping
            )

            model = fourier_curve(coeff, phase)

            if mag_err is not None:
                chi = np.sum(((mag - model)/mag_err)**2)
            else:
                chi = np.sum((mag - model)**2)

            chi2.append(chi)

        chi2 = np.array(chi2)

        # ---------------------------------
        # χ² 最优周期
        # ---------------------------------
        idx_min = np.argmin(chi2)
        P_best = P_grid[idx_min]
        chi2_min = chi2[idx_min]

        # ---------------------------------
        # Δχ² = 1（非对称误差 + 插值）
        # ---------------------------------
        target = chi2_min + 1

        # ---- 左侧 ----
        err_low = np.nan
        P_low = np.nan

        for i in range(idx_min-1, -1, -1):
            if chi2[i] > target:
                x1, x2 = P_grid[i], P_grid[i+1]
                y1, y2 = chi2[i], chi2[i+1]

                P_low = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_low = P_best - P_low
                break

        # ---- 右侧 ----
        err_high = np.nan
        P_high = np.nan

        for i in range(idx_min+1, len(P_grid)):
            if chi2[i] > target:
                x1, x2 = P_grid[i-1], P_grid[i]
                y1, y2 = chi2[i-1], chi2[i]

                P_high = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_high = P_high - P_best
                break

        # ---------------------------------
        # 画图
        # ---------------------------------
        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(P_grid, chi2)

        # 用 χ² 最优
        ax.axvline(P_best, linestyle="--", label="best period")

        if not np.isnan(err_low):
            ax.axvline(P_low, linestyle=":", label="error range")

        if not np.isnan(err_high):
            ax.axvline(P_high, linestyle=":")

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        ax.set_title(
            f"Period scan: {P_best:.5f} -{err_low:.5f} +{err_high:.5f} h"
        )

        ax.legend()

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2


    # =================================
    # Fourier 拟合
    # =================================

    coeff_half, res_half, k_half, p_half0, m_half0, p_half1, m_half1, mask_half = auto_fourier_fit(phase_half, mag, mag_err)

    coeff_P, res_P, k_P, p_P0, m_P0, p_P1, m_P1, mask_P = auto_fourier_fit(phase_P, mag, mag_err)

    coeff_2P, res_2P, k_2P, p_2P0, m_2P0, p_2P1, m_2P1, mask_2P = auto_fourier_fit(phase_2P, mag, mag_err)


    # =================================
    # amplitude
    # =================================

    def calc_amp(coeff):

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid)

        return np.percentile(model,95) - np.percentile(model,5)


    amp_half = calc_amp(coeff_half)
    amp_P = calc_amp(coeff_P)
    amp_2P = calc_amp(coeff_2P)

    print(f"Amplitudes: 0.5P={amp_half:.3f}, P={amp_P:.3f}, 2P={amp_2P:.3f}")


    # =================================
    # harmonic / peak
    # =================================

    harm_half = harmonic_power(coeff_half)
    harm_P = harmonic_power(coeff_P)
    harm_2P = harmonic_power(coeff_2P)
    print(f"Harmonic power: 0.5P={harm_half:.3f}, P={harm_P:.3f}, 2P={harm_2P:.3f}")

    peaks_half = count_peaks(coeff_half)
    peaks_P = count_peaks(coeff_P)
    peaks_2P = count_peaks(coeff_2P)
    print(f"Peak counts: 0.5P={peaks_half}, P={peaks_P}, 2P={peaks_2P}")

    peaks_half_data = count_peaks_data(phase_half, mag)
    peaks_P_data = count_peaks_data(phase_P, mag)
    peaks_2P_data = count_peaks_data(phase_2P, mag)
    print(f"Peak counts (data): 0.5P={peaks_half_data}, P={peaks_P_data}, 2P={peaks_2P_data}")

    asym_half = peak_asymmetry(coeff_half)
    asym_P = peak_asymmetry(coeff_P)
    asym_2P = peak_asymmetry(coeff_2P)
    print(f"Peak asymmetry: 0.5P={asym_half:.3f}, P={asym_P:.3f}, 2P={asym_2P:.3f}")


    # =================================
    # overlap
    # =================================

    score_half = phase_overlap_score(phase_half, time, 0.5*period)
    score_P = phase_overlap_score(phase_P, time, period)
    score_2P = phase_overlap_score(phase_2P, time, 2*period)
    print(f"Overlap Scores: 0.5P={score_half}, P={score_P}, 2P={score_2P}")


    # =================================
    # phase coverage
    # =================================

    cov_half = phase_coverage(phase_half)
    cov_P = phase_coverage(phase_P)
    cov_2P = phase_coverage(phase_2P)
    print(f"Phase coverage: 0.5P={cov_half:.3f}, P={cov_P:.3f}, 2P={cov_2P:.3f}")

    cov_all = np.array([cov_half, cov_P, cov_2P])
    cov_norm = cov_all / (cov_all.max() + 1e-8)


    # =================================
    # 归一化
    # =================================

    res_all = np.array([res_half, res_P, res_2P])
    res_norm = res_all / (res_all.max() + 1e-8)

    overlap_all = np.array([score_half, score_P, score_2P])
    overlap_norm = overlap_all / (overlap_all.max() + 1e-8)

    amp_all = np.array([amp_half, amp_P, amp_2P])
    amp_norm = amp_all / (amp_all.max() + 1e-8)

    harm_all = np.array([harm_half, harm_P, harm_2P])
    harm_norm = harm_all / (harm_all.max() + 1e-8)

    factor_map = {
        "0.5P": 0.5,
        "P": 1.0,
        "2P": 2.0
    }

    # =================================
    # 综合评分
    # =================================

    w1 = 0.4
    w2 = 0.3
    w3 = 0.2
    w4 = 0.1

    scores = {}

    types = ["0.5P","P","2P"]

    for i,t in enumerate(types):

        scores[t] = (
            w1 * overlap_norm[i]
            - w2 * res_norm[i]
            + w3 * amp_norm[i]
            + w4 * harm_norm[i]
            + 0.2 * cov_norm[i]
        )

    best_type = max(scores, key=scores.get)

    best_period = factor_map[best_type] * period

    print(f"Best period: {best_period:.3f} h")


    # =================================
    # 双峰周期判断（稳定版，无评分）
    # =================================

    asym_th = 0.05   # 稍微提高一点（抗噪）

    # ----------- 防过拟合保护 -----------
    # 如果所有周期都是“很多峰”，直接认为不可信
    if (peaks_half >= 4) and (peaks_P >= 4) and (peaks_2P >= 4):
        print("Too many peaks (likely overfitting), fallback to P")
        best_type = "P"

    else:

        # =================================
        # 情况1：P 单峰，2P 双峰 → 真实周期 2P
        # =================================
        if (
            peaks_P <= 1
            and 2 <= peaks_2P <= 3   # 限制峰数
            and cov_2P > 0.6
            and res_2P < res_P * 1.2   # ⭐关键：不能明显更差
        ):
            best_type = "2P"


        # =================================
        # 情况2：P 双峰，0.5P 单峰 → 真实周期 P
        # =================================
        elif (
            2 <= peaks_P <= 3
            and peaks_half <= 1
            and cov_P > 0.6
            and res_P <= res_2P * 1.2
        ):
            best_type = "P"


        # =================================
        # 情况3：0.5P 双峰
        # =================================
        elif 2 <= peaks_half <= 3:

            # 如果 P 也是双峰 → 比较拟合质量
            if peaks_P >= 2:

                if res_P < res_half * 0.9:
                    best_type = "P"
                else:
                    best_type = "0.5P"

            # 如果 P 单峰
            else:
                if cov_half > 0.6:
                    best_type = "0.5P"


        # =================================
        # fallback
        # =================================
        else:
            best_type = "P"

    # =================================
    # BIC 模型选择（替代原 if-else）
    # =================================

    def compute_bic(res, n, k):
        return n * np.log(res**2 + 1e-12) + k * np.log(n)

    n = len(mag)

    # 参数个数（Fourier）
    k_half = len(coeff_half)
    k_P    = len(coeff_P)
    k_2P   = len(coeff_2P)

    # ----------- BIC -----------
    bic_half = compute_bic(res_half, n, k_half)
    bic_P    = compute_bic(res_P,    n, k_P)
    bic_2P   = compute_bic(res_2P,   n, k_2P)

    bic_map = {
        "0.5P": bic_half,
        "P": bic_P,
        "2P": bic_2P
    }

    # ----------- 排序 -----------
    sorted_models = sorted(bic_map.items(), key=lambda x: x[1])

    best_type, best_bic = sorted_models[0]
    second_type, second_bic = sorted_models[1]

    # ----------- ΔBIC -----------
    delta_bic = second_bic - best_bic

    # =================================
    # 物理 sanity check（防假双峰）
    # =================================

    # 峰数映射
    peak_map = {
        "0.5P": peaks_half,
        "P": peaks_P,
        "2P": peaks_2P
    }

    # coverage 映射
    cov_map = {
        "0.5P": cov_half,
        "P": cov_P,
        "2P": cov_2P
    }

    # residual 映射
    res_map = {
        "0.5P": res_half,
        "P": res_P,
        "2P": res_2P
    }

    # ----------- 防过拟合（关键）-----------
    if (peaks_half >= 4) and (peaks_P >= 4) and (peaks_2P >= 4):
        print("Too many peaks (likely overfitting), fallback to P")
        best_type = "P"

    else:

        # ----------- 防假 2P -----------
        if best_type == "2P":

            if (
                peak_map["2P"] < 2          # 没有双峰
                or cov_map["2P"] < 0.5      # coverage 太差
                or res_map["2P"] > res_map["P"] * 1.2   # 没明显更好
            ):
                best_type = "P"

        # ----------- 防假 0.5P -----------
        if best_type == "0.5P":

            if (
                peak_map["0.5P"] < 1
                or cov_map["0.5P"] < 0.5
            ):
                best_type = "P"

    # =================================
    # 最终结果
    # =================================

    best_period = factor_map[best_type] * period

    print(f"Final Best period: {best_period:.4f} h")
    print(f"Model: {best_type}, ΔBIC={delta_bic:.2f}")

    # 是否双峰
    is_double = peak_map[best_type] >= 2

    print(f"Double peak: {is_double}")

    amp_map = {
        "0.5P": amp_half,
        "P": amp_P,
        "2P": amp_2P
    }

    amp = amp_map[best_type]


    # =================================
    # 作图函数
    # =================================

    def draw_panel(ax, phase, per, coeff, p0, m0, mask, suffix="",err=""):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        phase_removed = p0[~mask]
        mag_removed = m0[~mask]

        for c in cycles:

            mask_cycle = cycle_id == c
            color = cycle_map[c]

            # ⭐ 正常点
            good = mask_cycle & mask

            # ⭐ outlier
            bad = mask_cycle & (~mask)

            if mag_err is not None:

                # 正常数据
                ax.errorbar(
                    phase[good],
                    mag[good],
                    yerr=mag_err[good],
                    fmt=".",
                    ms=4,
                    color=color,
                    alpha=0.8
                )

                # ⭐ outlier 误差棒（灰色）
                ax.errorbar(
                    phase[bad],
                    mag[bad],
                    yerr=mag_err[bad],
                    fmt=".",
                    ms=4,
                    color="gray",
                    alpha=0.4
                )

            else:

                ax.scatter(
                    phase[good],
                    mag[good],
                    s=10,
                    color=color
                )

                ax.scatter(
                    phase[bad],
                    mag[bad],
                    s=10,
                    color="gray",
                    alpha=0.4
                )

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff,grid)

        ax.plot(grid,model,color="black",lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_title(f"{suffix} {per:.3f} {err}")


    # =================================
    # 清理后的作图函数
    # =================================

    def draw_panel_clean(ax, phase, per, coeff, p0, m0, mask, suffix="",err=""):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        for c in cycles:

            mask_cycle = cycle_id == c
            color = cycle_map[c]

            # 只保留非 outlier 点（mask=False）
            mask_cycle = mask_cycle & (mask)

            if mag_err is not None:

                ax.errorbar(
                    phase[mask_cycle],
                    mag[mask_cycle],
                    yerr=mag_err[mask_cycle],
                    fmt=".",
                    ms=4,
                    color=color,
                    alpha=0.8
                )

            else:

                ax.scatter(
                    phase[mask_cycle],
                    mag[mask_cycle],
                    s=10,
                    color=color
                )

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff,grid)

        ax.plot(grid,model,color="black",lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_title(f"{suffix} {per:.3f} {err} h")


    # =================================
    # 三联图
    # =================================

    fig, axes = plt.subplots(1,3, figsize=(14,4))


    draw_panel(axes[0], phase_half, 0.5*period, coeff_half, p_half0, m_half0, mask_half)
    draw_panel(axes[1], phase_P, period, coeff_P, p_P0, m_P0, mask_P)
    draw_panel(axes[2], phase_2P, 2*period, coeff_2P, p_2P0, m_2P0, mask_2P)

    axes[0].set_ylabel("Magnitude")

    order_map = {
        "0.5P": k_half,
        "P": k_P,
        "2P": k_2P
    }

    order_fixed = order_map[best_type]

    best_period_refined, err_low, err_high, *_ = plot_chi2_period_scan(
        time,
        mag,
        mag_err,
        best_period,
        order_fixed=order_fixed,
        save_path=save_path.parent / f"{save_path.stem}_period_error_scan.png"
    )

    fig.suptitle(
        f"{title} | Best={best_type} | Δmag={amp:.3f} | Period={best_period:.3f} h | MPC_period={MPC_period} | MPC_U={MPC_U} | MPC_H={MPC_H}",
        fontsize=12
    )

    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()

    # =========================
    # ⭐ 用 best_period_refined 重新拟合（必须有）
    # =========================

    P_best_day = best_period_refined / 24.0
    phase_best_refined = (time % P_best_day) / P_best_day

    coeff_best_refined, _, p0_best_refined, m0_best_refined, p1_best_refined, m1_best_refined, mask_best_refined = fourier_fit(
        phase_best_refined,
        mag,
        mag_err,
        order=order_fixed,
        max_iter=5
    )

    fig, ax = plt.subplots(figsize=(5,4))

    draw_panel(
        ax,
        phase_best_refined,
        best_period_refined,
        coeff_best_refined,
        p0_best_refined,
        m0_best_refined,
        mask_best_refined,
        suffix="Refined"
    )

    ax.set_ylabel("Magnitude")

    ax.set_title(
        f"{title}\n Best_refined_period: {best_period_refined:.4f} - {err_low:.3f} + {err_high:.3f} h"
    )

    save_i = save_path.parent / f"{save_path.stem}_refined_{save_path.suffix}"

    plt.tight_layout()

    plt.savefig(save_i, dpi=300)

    plt.close()

    #================================
    # 清理后refined单独图
    #================================

    fig, ax = plt.subplots(figsize=(5,4))

    draw_panel_clean(
        ax,
        phase_best_refined,
        best_period_refined,
        coeff_best_refined,
        p0_best_refined,
        m0_best_refined,
        mask_best_refined
    )

    ax.set_ylabel("Magnitude")

    ax.set_title(
        f"{title}\n Best_refined_period: {best_period_refined:.4f} - {err_low:.3f} + {err_high:.3f} h"
    )

    save_i = save_path.parent / f"{save_path.stem}_refined_cleaned_{save_path.suffix}"

    plt.tight_layout()

    plt.savefig(save_i, dpi=300)

    plt.close()


    # =================================
    # 单独输出所有周期图
    # =================================

    period_map = {
        "0.5P": (phase_half, 0.5*period, coeff_half, p_half0, m_half0, mask_half),
        "P": (phase_P, period, coeff_P, p_P0, m_P0, mask_P),
        "2P": (phase_2P, 2*period, coeff_2P, p_2P0, m_2P0, mask_2P)
    }

    for label, (phase_i, per_i, coeff_i, p0_i, m0_i, mask_i) in period_map.items():

        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel(
            ax,
            phase_i,
            per_i,
            coeff_i,
            p0_i,
            m0_i,
            mask_i
        )

        ax.set_ylabel("Magnitude")

        ax.set_title(
            f"{title}\n{label} = {per_i:.4f} ±{err_low:.3f}/{err_high:.3f} h"
        )

        save_i = save_path.parent / f"{save_path.stem}_{label}{save_path.suffix}"

        plt.tight_layout()

        plt.savefig(save_i, dpi=300)

        plt.close()

        #================================
        # 清理后单独图
        #================================

        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel_clean(
            ax,
            phase_i,
            per_i,
            coeff_i,
            p0_i,
            m0_i,
            mask_i
        )

        ax.set_ylabel("Magnitude")

        ax.set_title(
            f"{title}\n{label} = {per_i:.4f} h"
        )

        save_i = save_path.parent / f"{save_path.stem}_{label}{save_path.suffix}".replace(".png", "_clean.png")

        plt.tight_layout()

        plt.savefig(save_i, dpi=300)

        plt.close()


        # =================================
        # best周期图
        # =================================

        best_phase_map = {
            "0.5P": phase_half,
            "P": phase_P,
            "2P": phase_2P
        }

        best_coeff_map = {
            "0.5P": (coeff_half, p_half0, m_half0, mask_half),
            "P": (coeff_P, p_P0, m_P0, mask_P),
            "2P": (coeff_2P, p_2P0, m_2P0, mask_2P)
        }

        best_phase = best_phase_map[best_type]

        coeff_best, p0_best, m0_best, mask_best = best_coeff_map[best_type]


        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel(
            ax,
            best_phase,
            best_period,
            coeff_best,
            p0_best,
            m0_best,
            mask_best
        )

        ax.set_ylabel("Magnitude")

        ax.set_title(
            f"{title}\nBEST = {best_period:.4f} ±{err_low:.3f}/{err_high:.3f} h"
        )

        best_path = save_path.parent / f"{save_path.stem}_best{save_path.suffix}"

        plt.tight_layout()

        plt.savefig(best_path, dpi=300)

        plt.close()

    # =================================
    # 返回最佳周期和误差
    # =================================

    return best_period_refined, err_low, err_high


def phase_fold_and_plot_P_only(time, mag, period, MPC_period, MPC_U, MPC_H, save_path, title, mag_err=None):

    time = np.array(time)
    mag = np.array(mag)

    if mag_err is not None:
        mag_err = np.array(mag_err)

    # ---------------------------------
    # 自动分夜
    # ---------------------------------

    night_id = np.floor(time)
    unique_nights = np.unique(night_id)

    colors = plt.cm.tab10(np.linspace(0,1,len(unique_nights)))
    night_map = {n:c for n,c in zip(unique_nights, colors)}

    # ---------------------------------
    # 周期
    # ---------------------------------

    P = period / 24

    phase_P = (time % P) / P


    # =================================
    # Fourier 拟合 (带 sigma clipping)
    # =================================

    def fourier_fit(phase, mag, mag_err=None, order=2, max_iter=5, sigma=3):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err) & (mag_err > 0)
            
        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        keep_mask = np.ones(len(phase_orig), dtype=bool)

        for _ in range(max_iter):

            if mag_err is not None:
                w = 1/(mag_err**2)
            else:
                w = np.ones_like(mag)

            X = [np.ones_like(phase)]

            for k in range(1, order+1):

                X.append(np.cos(2*np.pi*k*phase))
                X.append(np.sin(2*np.pi*k*phase))

            X = np.vstack(X).T

            W = np.sqrt(w)

            Xw = X * W[:,None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff

            residual = mag - model

            # ============================
            # 修改部分：考虑 mag_err 的 sigma clipping
            # ============================

            if mag_err is not None:

                # 1. 按测光误差标准化残差
                z = residual / mag_err

                # 2. 标准化残差的中心
                z_median = np.median(z)

                # 3. 标准化残差的稳健散布
                z_mad = 1.4826 * np.median(
                    np.abs(z - z_median)
                )

                # 4. 防止低估测光误差导致过度剔除
                z_scale = max(1.0, z_mad)

                # 5. 标准化后的 clipping 指标
                norm_res = np.abs(z - z_median) / z_scale

                # 6. 3 sigma clipping
                keep = norm_res < sigma

                # 至少保留一半数据
                if keep.sum() < len(keep) // 2:

                    n_keep = len(keep) // 2

                    idx_keep = np.argsort(norm_res)[:n_keep]

                    keep = np.zeros_like(
                        norm_res,
                        dtype=bool
                    )

                    keep[idx_keep] = True
                    
            else:

                std = np.std(residual)

                keep = np.abs(residual) < sigma*std

                # 至少保留一半数据
                if keep.sum() < len(keep)//1.5:

                    n_keep = len(keep)//1.5

                    idx_keep = np.argsort(
                        np.abs(residual)
                    )[:n_keep]

                    keep = np.zeros_like(
                        residual,
                        dtype=bool
                    )

                    keep[idx_keep] = True

            if keep.sum() == len(mag):
                break

            # 更新原始数据对应的保留状态
            keep_mask[np.flatnonzero(keep_mask)] = keep

            phase = phase[keep]
            mag = mag[keep]

            if mag_err is not None:
                mag_err = mag_err[keep]

        # 重新计算 model
        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        # 最终保留样本重新拟合 Fourier 系数
        if mag_err is not None:
            w = 1.0 / (mag_err**2)
        else:
            w = np.ones_like(mag)

        W = np.sqrt(w)

        Xw = X * W[:, None]
        yw = mag * W

        coeff, *_ = np.linalg.lstsq(
            Xw, yw, rcond=None
        )

        model = X @ coeff

        res = np.sqrt(np.mean((mag - model)**2))

        return coeff,res,phase_orig,mag_orig,phase,mag,keep_mask

    def fourier_fit_huber(phase, mag, mag_err=None, order=4, max_iter=20, delta=1.5):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        # 设计矩阵
        X = [np.ones_like(phase)]

        for k in range(1, order+1):
            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        # 初始权重
        if mag_err is not None:
            w = 1/(mag_err**2)
        else:
            w = np.ones_like(mag)

        for _ in range(max_iter):

            W = np.sqrt(w)

            Xw = X * W[:,None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff
            residual = mag - model

            if mag_err is not None:
                r = residual/(mag_err + 1e-8)
            else:
                r = residual/(np.std(residual)+1e-8)

            abs_r = np.abs(r)

            huber_w = np.ones_like(r)

            mask_large = abs_r > delta
            huber_w[mask_large] = delta/abs_r[mask_large]

            if mag_err is not None:
                w = huber_w/(mag_err**2)
            else:
                w = huber_w

        model = X @ coeff
        res = np.sqrt(np.mean((mag-model)**2))

        keep_mask = np.ones(len(phase_orig), dtype=bool)

        return coeff, res, phase_orig, mag_orig, phase, mag, keep_mask

    def fourier_fit_fixed(
            phase,
            mag,
            mag_err=None,
            order=2):

        phase = np.asarray(phase)
        mag = np.asarray(mag)

        if mag_err is not None:
            mag_err = np.asarray(mag_err)

        if mag_err is not None:

            w = 1.0 / (mag_err**2)

        else:

            w = np.ones_like(mag)

        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(
                np.cos(
                    2*np.pi*k*phase
                )
            )

            X.append(
                np.sin(
                    2*np.pi*k*phase
                )
            )

        X = np.vstack(X).T

        W = np.sqrt(w)

        Xw = X * W[:, None]

        yw = mag * W

        coeff, *_ = np.linalg.lstsq(
            Xw,
            yw,
            rcond=None
        )

        model = X @ coeff

        rms = np.sqrt(
            np.mean(
                (mag-model)**2
            )
        )

        return coeff, rms

    # =================================
    # 自动选择 Fourier 阶数
    # =================================

    def compute_bic(rms, n, order):

        p = 2*order + 1

        return (
            n*np.log(rms**2 + 1e-12)
            + p*np.log(n)
        )

    def auto_fourier_fit_ori(phase, mag, mag_err=None, k_min=2, k_max=8):

        best_bic = np.inf

        for k in range(k_min,k_max+1):

            coeff,res,p0,m0,p1,m1,mask = fourier_fit(
                phase,mag,mag_err,order=k
            )

            bic = compute_bic(
                res,
                len(mag),
                k
            )

            if bic < best_bic:

                best_res = res
                best_coeff = coeff
                best_k = k

                best_p0 = p0
                best_m0 = m0
                best_p1 = p1
                best_m1 = m1
                best_mask = mask

        return best_coeff,best_res,best_k,best_p0,best_m0,best_p1,best_m1,best_mask


    def auto_fourier_fit(
            phase,
            mag,
            mag_err=None,
            k_min=2,
            k_max=8):

        # =================================
        # Step 1
        # order=2 做 sigma clipping
        # =================================

        (
            coeff0,
            res0,
            phase_orig,
            mag_orig,
            phase_keep,
            mag_keep,
            keep_mask
        ) = fourier_fit(
            phase,
            mag,
            mag_err,
            order=2
        )

        if mag_err is not None:

            mag_err_keep = np.asarray(
                mag_err
            )[keep_mask]

        else:

            mag_err_keep = None

        n = len(phase_keep)

        print(
            f"Fixed sample size = {n}"
        )

        # =================================
        # Step 2
        # 固定样本上比较 Fourier 阶数
        # =================================

        best_bic = np.inf

        for k in range(
                k_min,
                k_max+1):

            coeff, rms = fourier_fit_fixed(
                phase_keep,
                mag_keep,
                mag_err_keep,
                order=k
            )

            bic = compute_bic(
                rms,
                n,
                k
            )

            print(
                f"k={k} "
                f"RMS={rms:.5f} "
                f"BIC={bic:.3f}"
            )

            if bic < best_bic:

                best_bic = bic

                best_k = k

        print(
            f"Selected Fourier order = {best_k}"
        )

        # =================================
        # Step 3
        # best_k 对原始数据重新 clipping
        # =================================

        (
            best_coeff,
            best_res,
            phase_orig,
            mag_orig,
            phase_best,
            mag_best,
            best_keep_mask
        ) = fourier_fit(
            phase,
            mag,
            mag_err,
            order=best_k
        )

        print(
            f"Best-k clipped sample size = "
            f"{len(phase_best)}"
        )

        # =================================
        # 返回 best_k 的结果
        # =================================

        return (
            best_coeff,
            best_res,
            best_k,
            phase_orig,
            mag_orig,
            phase_best,
            mag_best,
            best_keep_mask
        )


    # =================================
    # Fourier 曲线
    # =================================

    def fourier_curve(coeff, phase_grid):

        order = (len(coeff)-1)//2

        X = [np.ones_like(phase_grid)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase_grid))
            X.append(np.sin(2*np.pi*k*phase_grid))

        X = np.vstack(X).T

        return X @ coeff



    # =================================
    # harmonic power
    # =================================

    def harmonic_power(coeff):

        order = (len(coeff)-1)//2

        A = []

        for k in range(1, order+1):

            a = coeff[2*k-1]
            b = coeff[2*k]

            A.append(np.sqrt(a*a + b*b))

        A = np.array(A)

        if len(A) < 2:
            return 0

        return A[1] / (A[0] + 1e-8)


    # =================================
    # peak 判断
    # =================================

    def count_peaks_ori(coeff):

        grid = np.linspace(0,1,1000)

        model = fourier_curve(coeff, grid)

        # 振幅
        amp = np.percentile(model,95) - np.percentile(model,5)

        # 用振幅定义 prominence
        prom = amp * 0.1

        peaks,_ = find_peaks(-model, prominence=prom)

        return len(peaks)


    def count_peaks(coeff):

        # =========================
        # 1️⃣ 用低分辨率 grid（关键！）
        # =========================
        grid = np.linspace(0, 1, 120)

        model = fourier_curve(coeff, grid)

        # =========================
        # 2️⃣ 平滑（去掉高频拟合噪声）
        # =========================
        from scipy.ndimage import gaussian_filter1d
        model_smooth = gaussian_filter1d(model, sigma=2)

        # =========================
        # 3️⃣ 振幅（稳一点）
        # =========================
        amp = np.percentile(model_smooth, 95) - np.percentile(model_smooth, 5)

        # =========================
        # 4️⃣ prominence（更严格）
        # =========================
        prom = amp * 0.2   # ❗从 0.1 提高到 0.2

        # =========================
        # 5️⃣ distance（防止多峰）
        # =========================
        peaks, _ = find_peaks(
            -model_smooth,
            prominence=prom,
            distance=len(grid)//4   # ❗至少隔 1/4 相位
        )

        return len(peaks)

    def count_peaks_data(phase, mag, bins=20):

        edges = np.linspace(0,1,bins+1)
        bin_center = 0.5*(edges[:-1] + edges[1:])
        bin_mag = []

        for i in range(bins):
            mask = (phase>=edges[i]) & (phase<edges[i+1])
            if np.sum(mask) > 0:
                bin_mag.append(np.median(mag[mask]))
            else:
                bin_mag.append(np.nan)

        bin_mag = np.array(bin_mag)

        valid = np.isfinite(bin_mag)

        peaks,_ = find_peaks(-bin_mag[valid])

        return len(peaks)


    # =================================
    # overlap score
    # =================================

    def phase_overlap_score(phase, time, period, bins=20):

        P_day = period / 24

        cycle_id = np.floor(time / P_day)

        edges = np.linspace(0,1,bins+1)

        score = 0

        for i in range(bins):

            mask = (phase >= edges[i]) & (phase < edges[i+1])

            if np.sum(mask) >= 2:

                cycles = np.unique(cycle_id[mask])

                if len(cycles) >= 2:
                    score += 1

        return score

    # =================================
    # phase coverage
    # =================================

    def phase_coverage(phase, bins=20):

        phase = np.array(phase)

        hist, _ = np.histogram(phase, bins=bins, range=(0,1))

        filled = np.sum(hist > 0)

        return filled / bins


    # =================================
    # 峰不对称度 (双峰判断)
    # =================================

    def peak_asymmetry(coeff):

        grid = np.linspace(0,1,1000)
        model = fourier_curve(coeff, grid)

        amp = np.percentile(model,95) - np.percentile(model,5)
        prom = amp * 0.1

        peaks, _ = find_peaks(-model, prominence=prom, distance=150)

        if len(peaks) < 2:
            return 0

        # ⭐ valley 深度（越小越深）
        vals = model[peaks]

        # ⭐ 找两个最深 valley（最小值）
        idx = np.argsort(vals)[:2]

        v1, v2 = vals[idx[0]], vals[idx[1]]

        return abs(v1 - v2)

    # =================================
    # χ² period scan + plot
    # =================================

    def plot_chi2_period_scan_ori(time, mag, mag_err, best_period,
                            order_fixed,
                            scan_frac=0.2, ngrid=1000,
                            save_path=None):

        # ---------------------------------
        # 固定数据（不做 clipping）
        # ---------------------------------
        time = np.array(time)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(time) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        time = time[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        # ---------------------------------
        # period grid
        # ---------------------------------
        P_min = best_period * (1 - scan_frac)
        P_max = best_period * (1 + scan_frac)

        P_grid = np.linspace(P_min, P_max, ngrid)

        chi2 = []

        # ---------------------------------
        # χ² scan（固定模型）
        # ---------------------------------
        for P in P_grid:

            phase = (time / (P/24.0)) % 1

            coeff, _, _, _, _, _, _ = fourier_fit(
                phase,
                mag,
                mag_err,
                order=order_fixed,
                max_iter=1   # 不做 clipping
            )

            model = fourier_curve(coeff, phase)

            if mag_err is not None:
                chi = np.sum(((mag - model)/mag_err)**2)
            else:
                chi = np.sum((mag - model)**2)

            chi2.append(chi)

        chi2 = np.array(chi2)

        # ---------------------------------
        # χ² 最优周期
        # ---------------------------------
        idx_min = np.argmin(chi2)
        P_best = P_grid[idx_min]
        chi2_min = chi2[idx_min]

        # ---------------------------------
        # Δχ² = 1（非对称误差 + 插值）
        # ---------------------------------
        target = chi2_min + 1

        # ---- 左侧 ----
        err_low = np.nan
        P_low = np.nan

        for i in range(idx_min-1, -1, -1):
            if chi2[i] > target:
                x1, x2 = P_grid[i], P_grid[i+1]
                y1, y2 = chi2[i], chi2[i+1]

                P_low = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_low = P_best - P_low
                break

        # ---- 右侧 ----
        err_high = np.nan
        P_high = np.nan

        for i in range(idx_min+1, len(P_grid)):
            if chi2[i] > target:
                x1, x2 = P_grid[i-1], P_grid[i]
                y1, y2 = chi2[i-1], chi2[i]

                P_high = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_high = P_high - P_best
                break

        # ---------------------------------
        # 画图
        # ---------------------------------
        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(P_grid, chi2)

        # 用 χ² 最优
        ax.axvline(P_best, linestyle="--", label="best period")

        if not np.isnan(err_low):
            ax.axvline(P_low, linestyle=":", label="error range")

        if not np.isnan(err_high):
            ax.axvline(P_high, linestyle=":")

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        ax.set_title(
            f"Period scan: {P_best:.5f} -{err_low:.5f} +{err_high:.5f} h"
        )

        ax.legend()

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2


    def plot_chi2_period_scan(
            time, mag, mag_err, best_period, order_fixed,
            scan_frac=0.05, ngrid=1001, max_expand=5, save_path=None):

        from scipy.signal import find_peaks

        time = np.asarray(time, dtype=float)
        mag = np.asarray(mag, dtype=float)

        if mag_err is not None:
            mag_err = np.asarray(mag_err, dtype=float)

        mask = np.isfinite(time) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err) & (mag_err > 0)

        time, mag = time[mask], mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        if len(time) < 2 * order_fixed + 2:
            raise ValueError(
                "Not enough valid points for Fourier period scan"
            )

        if not np.isfinite(best_period) or best_period <= 0:
            raise ValueError("Invalid initial period")

        if scan_frac <= 0 or max_expand < 1 or ngrid < 3:
            raise ValueError("Invalid scan parameters")

        # ==========================================
        # 逐步扩大周期搜索范围
        # ==========================================

        P_best = np.nan
        err_low = np.nan
        err_high = np.nan

        found_minimum = False

        for expand_idx in range(1, max_expand + 1):

            current_frac = scan_frac * expand_idx

            P_min = best_period * (1 - current_frac)
            P_max = best_period * (1 + current_frac)

            if P_min <= 0:
                P_min = max(best_period * 0.01, 1e-6)

            P_grid = np.linspace(
                P_min,
                P_max,
                ngrid
            )

            chi2 = np.empty(ngrid, dtype=float)

            # ======================================
            # 固定阶数，计算每个周期的 chi-square
            # ======================================

            for i, trial_period in enumerate(P_grid):

                phase = (
                    time / (trial_period / 24.0)
                ) % 1

                # 固定样本，不进行额外 sigma clipping
                coeff, _ = fourier_fit_fixed(
                    phase,
                    mag,
                    mag_err,
                    order=order_fixed
                )

                model = fourier_curve(coeff, phase)

                if mag_err is not None:

                    chi2[i] = np.sum(
                        ((mag - model) / mag_err) ** 2
                    )

                else:

                    chi2[i] = np.sum(
                        (mag - model) ** 2
                    )

            # ======================================
            # 寻找内部局部极小值
            # ======================================

            minima, _ = find_peaks(-chi2)

            print(
                f"Scan {expand_idx}/{max_expand}: "
                f"range=[{P_min:.4f}, {P_max:.4f}] h, "
                f"local minima={len(minima)}"
            )

            if len(minima) == 0:

                print(
                    "No local minimum, expanding search..."
                )

                continue

            # ======================================
            # 找到局部极小值
            # 优先选择最接近原始周期的谷值
            # ======================================

            idx_min = int(
                minima[
                    np.argmin(
                        np.abs(
                            P_grid[minima] - best_period
                        )
                    )
                ]
            )

            P_best = float(P_grid[idx_min])

            found_minimum = True

            print(
                f"Local minimum found: "
                f"P={P_best:.6f} h, "
                f"search ±{current_frac * 100:.1f}%"
            )

            # ======================================
            # Delta chi-square = 1
            # ======================================

            target = float(chi2[idx_min] + 1.0)

            err_low = np.nan
            err_high = np.nan

            # 左侧误差
            for j in range(idx_min - 1, -1, -1):

                if chi2[j] >= target:

                    x1, x2 = P_grid[j], P_grid[j + 1]
                    y1, y2 = chi2[j], chi2[j + 1]

                    if y2 != y1:

                        p_low = (
                            x1
                            + (target - y1)
                            * (x2 - x1)
                            / (y2 - y1)
                        )

                        err_low = P_best - p_low

                    break

            # 右侧误差
            for j in range(idx_min + 1, len(P_grid)):

                if chi2[j] >= target:

                    x1, x2 = P_grid[j - 1], P_grid[j]
                    y1, y2 = chi2[j - 1], chi2[j]

                    if y2 != y1:

                        p_high = (
                            x1
                            + (target - y1)
                            * (x2 - x1)
                            / (y2 - y1)
                        )

                        err_high = p_high - P_best

                    break

            # 找到局部极小值，停止扩大
            break

        # ==========================================
        # 最大搜索范围内仍然没有局部极小值
        # ==========================================

        if not found_minimum:

            print(
                f"⚠️ No local chi-square minimum found "
                f"near {best_period:.5f} h "
                f"after {max_expand} scans"
            )

            P_best = np.nan
            err_low = np.nan
            err_high = np.nan

        # ==========================================
        # 绘图
        # ==========================================

        fig, ax = plt.subplots(figsize=(7, 4.5))

        ax.plot(P_grid, chi2, lw=2)

        ax.axvline(
            best_period,
            color="gray",
            ls=":",
            label=f"Initial P = {best_period:.4f} h"
        )

        if np.isfinite(P_best):

            ax.axvline(
                P_best,
                color="tab:red",
                ls="--",
                label=f"Refined P = {P_best:.4f} h"
            )

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        if np.isfinite(P_best):

            ax.set_title(
                f"Local period scan: "
                f"P = {P_best:.5f} h "
                f"(±{current_frac * 100:.0f}% search)"
            )

        else:

            ax.set_title(
                f"Local period scan: "
                f"no minimum near {best_period:.4f} h"
            )

        ax.legend(fontsize=9)

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2


    # =================================
    # P-only: 选阶 -> 一次 χ² 周期优化 -> 一次最终绘图
    # =================================
    from pathlib import Path
    import re

    save_path = Path(save_path)
    save_path.parent.mkdir(parents=True, exist_ok=True)

    # 原始候选周期只用于选择 Fourier 阶数；不在此阶段保存相位图。
    coeff_P, res_P, k_P, p_P0, m_P0, p_P1, m_P1, mask_P = auto_fourier_fit(
        phase_P, mag, mag_err
    )

    # 只进行一次 χ² 周期精细搜索（函数内部的范围扩展属于同一次搜索）。
    print(f"\nRefining P with order={k_P} ...")
    P_refined, P_err_low, P_err_high, *_ = plot_chi2_period_scan(
        time, mag, mag_err, period, order_fixed=k_P,
        save_path=save_path.parent / f"{save_path.stem}_P_period_error_scan.png"
    )
    print(f"P refined: {P_refined:.4f} -{P_err_low:.4f} +{P_err_high:.4f} h")

    # 在优化后的 P 上做一次最终 Fourier 拟合。
    plot_period = P_refined if np.isfinite(P_refined) else float(period)
    P_day = plot_period / 24.0
    phase_refined = (time % P_day) / P_day
    (
        coeff_refined, _, p0_refined, m0_refined,
        p1_refined, m1_refined, mask_refined
    ) = fourier_fit(phase_refined, mag, mag_err, order=k_P, max_iter=5)

    grid = np.linspace(0, 1, 500)
    model = fourier_curve(coeff_refined, grid)
    amp_P = np.max(model) - np.min(model)


    # ==========================================
    # 保存最终 Fourier 拟合评价指标
    # 不再重新拟合
    # ==========================================

    fit_order = k_P

    # 使用最终 sigma clipping 保留的数据
    model_keep = fourier_curve(
        coeff_refined,
        p1_refined
    )

    residual = m1_refined - model_keep

    fit_rms = np.sqrt(np.mean(residual**2))

    n_points = len(m1_refined)

    dof = n_points - (2 * fit_order + 1)

    fit_chi2 = np.nan
    fit_chi2_red = np.nan

    if mag_err is not None and dof > 0:
        err_valid = np.asarray(mag_err, dtype=float)

        # 与 fourier_fit 的有限值筛选保持一致
        input_valid = (
            np.isfinite(phase_refined)
            & np.isfinite(mag)
            & np.isfinite(err_valid)
            & (err_valid > 0)
        )

        err_keep = err_valid[input_valid][mask_refined]

        fit_chi2 = np.sum(
            (residual / err_keep)**2
        )

        fit_chi2_red = fit_chi2 / dof

    # 观测跨度
    time_valid = np.asarray(time, dtype=float)
    time_valid = time_valid[np.isfinite(time_valid)]

    span_hr = (
        (np.max(time_valid) - np.min(time_valid)) * 24.0
    )

    coverage_ratio = span_hr / plot_period

    amp_rms_ratio = amp_P / max(fit_rms, 1e-8)

    fit_metrics = {
        "span_hr": span_hr,
        "coverage_ratio": coverage_ratio,
        "fit_order": fit_order,
        "fit_rms": fit_rms,
        "fit_chi2": fit_chi2,
        "fit_chi2_red": fit_chi2_red,
        "fit_amplitude": amp_P,
        "amp_rms_ratio": amp_rms_ratio,
        "n_points": n_points,
        "retention_ratio": n_points / max(
            len(p0_refined), 1
        )
    }


    # 绘图只使用散点；mag_err 仍参与上面的加权拟合与 χ² 计算。
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    cycle_id = np.floor(time / P_day)
    cycles = np.unique(cycle_id)
    colors = plt.cm.tab10(np.linspace(0, 1, len(cycles)))
    for cycle, color in zip(cycles, colors):
        in_cycle = cycle_id == cycle
        good = in_cycle & mask_refined
        bad = in_cycle & (~mask_refined)
        ax.scatter(phase_refined[good], mag[good], s=16, color=color,
                   alpha=0.85, linewidths=0)
        ax.scatter(phase_refined[bad], mag[bad], s=16, color="0.7",
                   alpha=0.55, linewidths=0)

    ax.plot(grid, model, color="black", lw=2.0)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("Phase", fontsize=12)
    ax.set_ylabel("H", fontsize=12)
    ax.tick_params(labelsize=11)

    # 仅一行标题，删除重复的 P 和无效 MPC 信息。
    # title 原格式："11875 20250424 recovered candidate 1 P=2.5849h"
    # 兼容 4196、4196.0 等小行星编号
    match = re.search(
        r"(?<![\d.])(\d+(?:\.0+)?)\s+(\d{8})\s+"
        r"(cleaned|recovered)\s+candidate\s+(\d+)",
        str(title),
        flags=re.IGNORECASE
    )

    def format_mpc_value(value, decimals=3):
        try:
            value = float(value)
            return f"{value:.{decimals}f}" if np.isfinite(value) else "N/A"
        except (TypeError, ValueError):
            return "N/A"

    
    if match:
        obj, date, mode, rank = match.groups()
        obj = str(int(float(obj)))
        date_text = f"{date[:4]}-{date[4:6]}-{date[6:]}"
        title_text = (
            f"({obj}) | {date_text} | {mode.capitalize()} | "
            f"Candidate {rank}: {period:.4f} h | "
            f"Refined P = {P_refined:.4f} h | "
            f"MPC P = {format_mpc_value(MPC_period, 4)} h | "
            f"MPC H = {format_mpc_value(MPC_H, 2)} mag | "
            f"Δm = {amp_P:.3f} mag"
        )
    else:
        # 不假设任意 title 的结构，保留原文字但移除末尾重复周期。
        short_title = re.sub(r"\s+P\s*=\s*[\d.]+\s*h\s*$", "", str(title)).strip()
        title_text = f"{short_title} | Refined P = {P_refined:.4f} h | Δm = {amp_P:.3f} mag"

    if not np.isfinite(P_refined):
        title_text = title_text.replace("Refined P = nan h", "Not refined")

    # ==========================================
    # 保存原有 Candidate 图片
    # ==========================================

    ax.set_title(title_text, fontsize=11, pad=14)
    fig.tight_layout(pad=1.5)
    fig.savefig(save_path, dpi=300, bbox_inches="tight")

    # ==========================================
    # 同一 Figure 保存简洁标题版本
    # 不重新拟合，不重新绘制数据
    # ==========================================

    if match:
        obj, date, mode, rank = match.groups()
        obj = str(int(float(obj)))
        date_text = f"{date[:4]}-{date[4:6]}-{date[6:]}"

        def format_error(value):
            try:
                value = float(value)
                return f"{value:.4f}" if np.isfinite(value) else "N/A"
            except (TypeError, ValueError):
                return "N/A"

        P_err_mean = (
            abs(P_err_low) + abs(P_err_high)
        ) / 2

        simple_title = (
            f"({obj}) | {date_text} | "
            f"P = {plot_period:.4f} ± {P_err_mean:.4f} h | "
            f"Δm = {amp_P:.3f} mag"
        )

        simple_path = (
            save_path.parent /
            f"{save_path.stem}_simple.png"
        )

        ax.set_title(simple_title, fontsize=12, pad=14)
        fig.tight_layout(pad=1.5)
        fig.savefig(
            simple_path,
            dpi=300,
            bbox_inches="tight"
        )

    plt.close(fig)


    # 不再保存 _P_refined.png / _P_refined_clean.png。
    return P_refined, P_err_low, P_err_high, fit_metrics


def phase_fold_and_plot_2P(time, mag, period, MPC_period, MPC_U, MPC_H, save_path, title, mag_err=None):

    time = np.array(time)
    mag = np.array(mag)

    if mag_err is not None:
        mag_err = np.array(mag_err)

    # ---------------------------------
    # 自动分夜
    # ---------------------------------

    night_id = np.floor(time)
    unique_nights = np.unique(night_id)

    colors = plt.cm.tab10(np.linspace(0,1,len(unique_nights)))
    night_map = {n:c for n,c in zip(unique_nights, colors)}

    # ---------------------------------
    # 周期
    # ---------------------------------

    P = period / 24
    P2 = (2 * period) / 24

    phase_P = (time % P) / P
    phase_2P = (time % P2) / P2


    # =================================
    # Fourier 拟合 (带 sigma clipping)
    # =================================

    def fourier_fit(phase, mag, mag_err=None, order=2, max_iter=5, sigma=3):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        keep_mask = np.ones(len(phase_orig), dtype=bool)

        for _ in range(max_iter):

            if mag_err is not None:
                w = 1/(mag_err**2)
            else:
                w = np.ones_like(mag)

            X = [np.ones_like(phase)]

            for k in range(1, order+1):

                X.append(np.cos(2*np.pi*k*phase))
                X.append(np.sin(2*np.pi*k*phase))

            X = np.vstack(X).T

            W = np.sqrt(w)

            Xw = X * W[:,None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff

            residual = mag - model

            # ============================
            # 修改部分：考虑 mag_err 的 sigma clipping
            # ============================

            if mag_err is not None:

                norm_res = residual / (mag_err + 1e-8)
                keep = np.abs(norm_res) < sigma

            else:

                std = np.std(residual)
                keep = np.abs(residual) < sigma*std

            if keep.sum() == len(mag):
                break

            phase = phase[keep]
            mag = mag[keep]

            if mag_err is not None:
                mag_err = mag_err[keep]

        # 重新计算 model
        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        model = X @ coeff

        res = np.sqrt(np.mean((mag-model)**2))

        # 构造 keep mask
        keep_mask = np.zeros(len(phase_orig), dtype=bool)

        for i,(p,m) in enumerate(zip(phase_orig,mag_orig)):
            if np.any(np.isclose(p,phase) & np.isclose(m,mag)):
                keep_mask[i] = True

        return coeff,res,phase_orig,mag_orig,phase,mag,keep_mask

    def fourier_fit_huber(phase, mag, mag_err=None, order=4, max_iter=20, delta=1.5):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        # 设计矩阵
        X = [np.ones_like(phase)]

        for k in range(1, order+1):
            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        # 初始权重
        if mag_err is not None:
            w = 1/(mag_err**2)
        else:
            w = np.ones_like(mag)

        for _ in range(max_iter):

            W = np.sqrt(w)

            Xw = X * W[:,None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff
            residual = mag - model

            if mag_err is not None:
                r = residual/(mag_err + 1e-8)
            else:
                r = residual/(np.std(residual)+1e-8)

            abs_r = np.abs(r)

            huber_w = np.ones_like(r)

            mask_large = abs_r > delta
            huber_w[mask_large] = delta/abs_r[mask_large]

            if mag_err is not None:
                w = huber_w/(mag_err**2)
            else:
                w = huber_w

        model = X @ coeff
        res = np.sqrt(np.mean((mag-model)**2))

        keep_mask = np.ones(len(phase_orig), dtype=bool)

        return coeff, res, phase_orig, mag_orig, phase, mag, keep_mask

    # =================================
    # 自动选择 Fourier 阶数
    # =================================

    def auto_fourier_fit(phase, mag, mag_err=None, k_min=2, k_max=6):

        k_max = min(3, int(len(phase)/30))

        best_res = np.inf

        for k in range(k_min,k_max+1):

            coeff,res,p0,m0,p1,m1,mask = fourier_fit(
                phase,mag,mag_err,order=k
            )

            if res < best_res:

                best_res = res
                best_coeff = coeff
                best_k = k

                best_p0 = p0
                best_m0 = m0
                best_p1 = p1
                best_m1 = m1
                best_mask = mask

        return best_coeff,best_res,best_k,best_p0,best_m0,best_p1,best_m1,best_mask


    # =================================
    # Fourier 曲线
    # =================================

    def fourier_curve(coeff, phase_grid):

        order = (len(coeff)-1)//2

        X = [np.ones_like(phase_grid)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase_grid))
            X.append(np.sin(2*np.pi*k*phase_grid))

        X = np.vstack(X).T

        return X @ coeff


    # =================================
    # harmonic power
    # =================================

    def harmonic_power(coeff):

        order = (len(coeff)-1)//2

        A = []

        for k in range(1, order+1):

            a = coeff[2*k-1]
            b = coeff[2*k]

            A.append(np.sqrt(a*a + b*b))

        A = np.array(A)

        if len(A) < 2:
            return 0

        return A[1] / (A[0] + 1e-8)


    # =================================
    # peak 判断
    # =================================

    def count_peaks_ori(coeff):

        grid = np.linspace(0,1,1000)

        model = fourier_curve(coeff, grid)

        # 振幅
        amp = np.percentile(model,95) - np.percentile(model,5)

        # 用振幅定义 prominence
        prom = amp * 0.1

        peaks,_ = find_peaks(-model, prominence=prom)

        return len(peaks)


    def count_peaks(coeff):

        # =========================
        # 1️⃣ 用低分辨率 grid（关键！）
        # =========================
        grid = np.linspace(0, 1, 120)

        model = fourier_curve(coeff, grid)

        # =========================
        # 2️⃣ 平滑（去掉高频拟合噪声）
        # =========================
        from scipy.ndimage import gaussian_filter1d
        model_smooth = gaussian_filter1d(model, sigma=2)

        # =========================
        # 3️⃣ 振幅（稳一点）
        # =========================
        amp = np.percentile(model_smooth, 95) - np.percentile(model_smooth, 5)

        # =========================
        # 4️⃣ prominence（更严格）
        # =========================
        prom = amp * 0.2   # ❗从 0.1 提高到 0.2

        # =========================
        # 5️⃣ distance（防止多峰）
        # =========================
        peaks, _ = find_peaks(
            -model_smooth,
            prominence=prom,
            distance=len(grid)//4   # ❗至少隔 1/4 相位
        )

        return len(peaks)

    def count_peaks_data(phase, mag, bins=20):

        edges = np.linspace(0,1,bins+1)
        bin_center = 0.5*(edges[:-1] + edges[1:])
        bin_mag = []

        for i in range(bins):
            mask = (phase>=edges[i]) & (phase<edges[i+1])
            if np.sum(mask) > 0:
                bin_mag.append(np.median(mag[mask]))
            else:
                bin_mag.append(np.nan)

        bin_mag = np.array(bin_mag)

        valid = np.isfinite(bin_mag)

        peaks,_ = find_peaks(-bin_mag[valid])

        return len(peaks)


    # =================================
    # overlap score
    # =================================

    def phase_overlap_score(phase, time, period, bins=20):

        P_day = period / 24

        cycle_id = np.floor(time / P_day)

        edges = np.linspace(0,1,bins+1)

        score = 0

        for i in range(bins):

            mask = (phase >= edges[i]) & (phase < edges[i+1])

            if np.sum(mask) >= 2:

                cycles = np.unique(cycle_id[mask])

                if len(cycles) >= 2:
                    score += 1

        return score

    # =================================
    # phase coverage
    # =================================

    def phase_coverage(phase, bins=20):

        phase = np.array(phase)

        hist, _ = np.histogram(phase, bins=bins, range=(0,1))

        filled = np.sum(hist > 0)

        return filled / bins


    # =================================
    # 峰不对称度 (双峰判断)
    # =================================

    def peak_asymmetry(coeff):

        grid = np.linspace(0,1,1000)
        model = fourier_curve(coeff, grid)

        amp = np.percentile(model,95) - np.percentile(model,5)
        prom = amp * 0.1

        peaks, _ = find_peaks(-model, prominence=prom, distance=150)

        if len(peaks) < 2:
            return 0

        # ⭐ valley 深度（越小越深）
        vals = model[peaks]

        # ⭐ 找两个最深 valley（最小值）
        idx = np.argsort(vals)[:2]

        v1, v2 = vals[idx[0]], vals[idx[1]]

        return abs(v1 - v2)

    # =================================
    # χ² period scan + plot
    # =================================

    def plot_chi2_period_scan_ori(time, mag, mag_err, best_period,
                            order_fixed,
                            scan_frac=0.2, ngrid=1000,
                            save_path=None):

        # ---------------------------------
        # 固定数据（不做 clipping）
        # ---------------------------------
        time = np.array(time)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(time) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        time = time[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        # ---------------------------------
        # period grid
        # ---------------------------------
        P_min = best_period * (1 - scan_frac)
        P_max = best_period * (1 + scan_frac)

        P_grid = np.linspace(P_min, P_max, ngrid)

        chi2 = []

        # ---------------------------------
        # χ² scan（固定模型）
        # ---------------------------------
        for P in P_grid:

            phase = (time / (P/24.0)) % 1

            coeff, _, _, _, _, _, _ = fourier_fit(
                phase,
                mag,
                mag_err,
                order=order_fixed,
                max_iter=1   # 不做 clipping
            )

            model = fourier_curve(coeff, phase)

            if mag_err is not None:
                chi = np.sum(((mag - model)/mag_err)**2)
            else:
                chi = np.sum((mag - model)**2)

            chi2.append(chi)

        chi2 = np.array(chi2)

        # ---------------------------------
        # χ² 最优周期
        # ---------------------------------
        idx_min = np.argmin(chi2)
        P_best = P_grid[idx_min]
        chi2_min = chi2[idx_min]

        # ---------------------------------
        # Δχ² = 1（非对称误差 + 插值）
        # ---------------------------------
        target = chi2_min + 1

        # ---- 左侧 ----
        err_low = np.nan
        P_low = np.nan

        for i in range(idx_min-1, -1, -1):
            if chi2[i] > target:
                x1, x2 = P_grid[i], P_grid[i+1]
                y1, y2 = chi2[i], chi2[i+1]

                P_low = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_low = P_best - P_low
                break

        # ---- 右侧 ----
        err_high = np.nan
        P_high = np.nan

        for i in range(idx_min+1, len(P_grid)):
            if chi2[i] > target:
                x1, x2 = P_grid[i-1], P_grid[i]
                y1, y2 = chi2[i-1], chi2[i]

                P_high = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_high = P_high - P_best
                break

        # ---------------------------------
        # 画图
        # ---------------------------------
        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(P_grid, chi2)

        # 用 χ² 最优
        ax.axvline(P_best, linestyle="--", label="best period")

        if not np.isnan(err_low):
            ax.axvline(P_low, linestyle=":", label="error range")

        if not np.isnan(err_high):
            ax.axvline(P_high, linestyle=":")

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        ax.set_title(
            f"Period scan: {P_best:.5f} -{err_low:.5f} +{err_high:.5f} h"
        )

        ax.legend()

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2


    def plot_chi2_period_scan(
        time, mag, mag_err,
        best_period,
        order_fixed,
        scan_frac=0.1,
        ngrid=500,
        max_expand=5,
        save_path=None):

        # =========================
        # 数据清理
        # =========================
        time = np.array(time)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(time) & np.isfinite(mag)
        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        time = time[mask]
        mag = mag[mask]
        if mag_err is not None:
            mag_err = mag_err[mask]

        # =========================
        # 自适应 scan（关键！）
        # =========================
        for expand_iter in range(max_expand):

            frac = scan_frac * (1.5 ** expand_iter)

            P_min = best_period * (1 - frac)
            P_max = best_period * (1 + frac)

            P_grid = np.linspace(P_min, P_max, ngrid)

            chi2 = []

            for P in P_grid:

                phase = (time / (P/24.0)) % 1

                coeff, *_ = fourier_fit(
                    phase,
                    mag,
                    mag_err,
                    order=order_fixed,
                    max_iter=1
                )

                model = fourier_curve(coeff, phase)

                if mag_err is not None:
                    chi = np.sum(((mag - model)/mag_err)**2)
                else:
                    chi = np.sum((mag - model)**2)

                chi2.append(chi)

            chi2 = np.array(chi2)

            idx_min = np.argmin(chi2)
            chi2_min = chi2[idx_min]

            # Δχ²=1 是否被覆盖
            if np.any(chi2[:idx_min] > chi2_min + 1) and np.any(chi2[idx_min:] > chi2_min + 1):
                break
        else:
            print("⚠️ scan range not sufficient, using fallback error")

        # =========================
        # 最优周期
        # =========================
        P_best = P_grid[idx_min]

        target = chi2_min + 1

        # =========================
        # 左侧插值
        # =========================
        P_low = np.nan
        err_low = np.nan

        for i in range(idx_min-1, -1, -1):
            if chi2[i] > target:

                x1, x2 = P_grid[i], P_grid[i+1]
                y1, y2 = chi2[i], chi2[i+1]

                if y2 != y1:
                    P_low = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                    err_low = P_best - P_low
                break

        # =========================
        # 右侧插值
        # =========================
        P_high = np.nan
        err_high = np.nan

        for i in range(idx_min+1, len(P_grid)):
            if chi2[i] > target:

                x1, x2 = P_grid[i-1], P_grid[i]
                y1, y2 = chi2[i-1], chi2[i]

                if y2 != y1:
                    P_high = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                    err_high = P_high - P_best
                break

        # =========================
        # fallback（⭐关键防 NaN）
        # =========================
        if np.isnan(err_low) or np.isnan(err_high):

            print("⚠️ Δχ²=1 not bracketed → fallback to curvature estimate")

            # 用二阶导数近似
            if 1 < idx_min < len(P_grid)-2:
                dP = P_grid[1] - P_grid[0]

                second_deriv = (
                    chi2[idx_min+1]
                    - 2*chi2[idx_min]
                    + chi2[idx_min-1]
                ) / (dP**2)

                if second_deriv > 0:
                    sigma = np.sqrt(1 / second_deriv)
                    err_low = err_high = sigma
                else:
                    err_low = err_high = np.nan
            else:
                err_low = err_high = np.nan

        # =========================
        # 画图
        # =========================
        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(P_grid, chi2)

        ax.axvline(P_best, linestyle="--", label="best period")

        if not np.isnan(err_low):
            ax.axvline(P_best - err_low, linestyle=":", color="gray")

        if not np.isnan(err_high):
            ax.axvline(P_best + err_high, linestyle=":", color="gray")

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        ax.set_title(
            f"Period scan: {P_best:.5f} -{err_low:.5f} +{err_high:.5f} h"
        )

        ax.legend()

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2


    # =================================
    # Fourier 拟合
    # =================================

    coeff_P, res_P, k_P, p_P0, m_P0, p_P1, m_P1, mask_P = auto_fourier_fit(phase_P, mag, mag_err)

    coeff_2P, res_2P, k_2P, p_2P0, m_2P0, p_2P1, m_2P1, mask_2P = auto_fourier_fit(phase_2P, mag, mag_err)


    # =================================
    # amplitude
    # =================================

    def calc_amp(coeff):

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid)

        return np.percentile(model,95) - np.percentile(model,5)


    amp_P = calc_amp(coeff_P)
    amp_2P = calc_amp(coeff_2P)

    print(f"Amplitudes:  P={amp_P:.3f}, 2P={amp_2P:.3f}")


    # =================================
    # harmonic / peak
    # =================================

    harm_P = harmonic_power(coeff_P)
    harm_2P = harmonic_power(coeff_2P)
    print(f"Harmonic power: P={harm_P:.3f}, 2P={harm_2P:.3f}")

    peaks_P = count_peaks(coeff_P)
    peaks_2P = count_peaks(coeff_2P)
    print(f"Peak counts:  P={peaks_P}, 2P={peaks_2P}")

    peaks_P_data = count_peaks_data(phase_P, mag)
    peaks_2P_data = count_peaks_data(phase_2P, mag)
    print(f"Peak counts (data):  P={peaks_P_data}, 2P={peaks_2P_data}")

    asym_P = peak_asymmetry(coeff_P)
    asym_2P = peak_asymmetry(coeff_2P)
    print(f"Peak asymmetry: P={asym_P:.3f}, 2P={asym_2P:.3f}")


    # =================================
    # overlap
    # =================================

    score_P = phase_overlap_score(phase_P, time, period)
    score_2P = phase_overlap_score(phase_2P, time, 2*period)
    print(f"Overlap Scores: P={score_P}, 2P={score_2P}")


    # =================================
    # phase coverage
    # =================================

    cov_P = phase_coverage(phase_P)
    cov_2P = phase_coverage(phase_2P)
    print(f"Phase coverage: P={cov_P:.3f}, 2P={cov_2P:.3f}")

    cov_all = np.array([cov_P, cov_2P])
    cov_norm = cov_all / (cov_all.max() + 1e-8)


    # =================================
    # 归一化
    # =================================

    res_all = np.array([res_P, res_2P])
    res_norm = res_all / (res_all.max() + 1e-8)

    overlap_all = np.array([score_P, score_2P])
    overlap_norm = overlap_all / (overlap_all.max() + 1e-8)

    amp_all = np.array([amp_P, amp_2P])
    amp_norm = amp_all / (amp_all.max() + 1e-8)

    harm_all = np.array([harm_P, harm_2P])
    harm_norm = harm_all / (harm_all.max() + 1e-8)

    factor_map = {
        "P": 1.0,
        "2P": 2.0
    }

    # =================================
    # 综合评分
    # =================================

    w1 = 0.4
    w2 = 0.3
    w3 = 0.2
    w4 = 0.1

    scores = {}

    types = ["P","2P"]

    for i,t in enumerate(types):

        scores[t] = (
            w1 * overlap_norm[i]
            - w2 * res_norm[i]
            + w3 * amp_norm[i]
            + w4 * harm_norm[i]
            + 0.2 * cov_norm[i]
        )

    best_type = max(scores, key=scores.get)

    best_period = factor_map[best_type] * period

    print(f"Best period: {best_period:.3f} h")


    # =================================
    # BIC 模型选择（替代原 if-else）
    # =================================

    def compute_bic(res, n, k):
        return n * np.log(res**2 + 1e-12) + k * np.log(n)

    n = len(mag)

    # 参数个数（Fourier）
    k_C_P    = len(coeff_P)
    k_C_2P   = len(coeff_2P)

    # ----------- BIC -----------
    bic_P    = compute_bic(res_P,    n, k_C_P)
    bic_2P   = compute_bic(res_2P,   n, k_C_2P)

    bic_map = {
        "P": bic_P,
        "2P": bic_2P
    }

    # ----------- 排序 -----------
    sorted_models = sorted(bic_map.items(), key=lambda x: x[1])

    best_type, best_bic = sorted_models[0]
    second_type, second_bic = sorted_models[1]

    # ----------- ΔBIC -----------
    delta_bic = second_bic - best_bic

    # =================================
    # 物理 sanity check（防假双峰）
    # =================================

    # 峰数映射
    peak_map = {
        "P": peaks_P,
        "2P": peaks_2P
    }

    # coverage 映射
    cov_map = {
        "P": cov_P,
        "2P": cov_2P
    }

    # residual 映射
    res_map = {
        "P": res_P,
        "2P": res_2P
    }

    # ----------- 防过拟合（关键）-----------
    if (peaks_P >= 4) and (peaks_2P >= 4):
        print("Too many peaks (likely overfitting), fallback to P")
        best_type = "P"

    else:

        # ----------- 防假 2P -----------
        if best_type == "2P":

            if (
                peak_map["2P"] < 2          # 没有双峰
                or cov_map["2P"] < 0.5      # coverage 太差
                or res_map["2P"] > res_map["P"] * 1.2   # 没明显更好
            ):
                best_type = "P"

    def double_peak_probability(
        peaks_2P,
        harm_2P,
        res_P,
        res_2P,
        cov_2P
    ):
        """
        返回：P(double peak)
        """

        # =========================
        # 1️⃣ 峰数（最强信号）
        # =========================
        if peaks_2P >= 2:
            peak_score = 1.0
        elif peaks_2P == 1:
            peak_score = 0.2
        else:
            peak_score = -1.2

        # =========================
        # 2️⃣ harmonic（双峰关键）
        # =========================
        # 单峰 ~0，双峰明显>0
        harm_score = np.tanh(3.5 * (harm_2P - 0.25))

        # =========================
        # 3️⃣ χ² 改进（最物理）
        # =========================
        ratio = res_P / (res_2P + 1e-8)

        # >1 → 支持 2P
        chi2_score = np.tanh(2.5 * (ratio - 1))

        # =========================
        # 4️⃣ coverage（防假解）
        # =========================
        cov_score = np.tanh(4.0 * (cov_2P - 0.5))

        # =========================
        # 组合（权重很关键）
        # =========================
        z = (
            2.8 * peak_score +     # ⭐ 最重要
            1.8 * harm_score +
            2.2 * chi2_score +
            1.2 * cov_score
        )

        prob = 1 / (1 + np.exp(-z))

        return prob

    p_double = double_peak_probability(
        peaks_2P,
        harm_2P,
        res_P,
        res_2P,
        cov_2P
    )

    print(f"Double peak probability = {p_double:.3f}")

    if p_double > 0.75:
        best_type = "2P"

    elif p_double < 0.35:
        best_type = "P"

    else:
        # 模糊区：用 BIC 兜底
        best_type = "2P" if bic_2P < bic_P else "P"

    time_spread = np.ptp(time)

    if time_spread < P2 * 24:
        print("⚠️ Time span is less than 2P, double peak detection may be unreliable")
        best_type = "P"


    # =================================
    # 最终结果
    # =================================

    best_period = factor_map[best_type] * period

    print(f"Final Best period: {best_period:.4f} h")
    print(f"Model: {best_type}, ΔBIC={delta_bic:.2f}")

    # 是否双峰
    is_double = peak_map[best_type] >= 2

    print(f"Double peak: {is_double}")

    amp_map = {
        "P": amp_P,
        "2P": amp_2P
    }

    amp = amp_map[best_type]


    # =================================
    # 作图函数
    # =================================

    def draw_panel(ax, phase, per, coeff, p0, m0, mask, suffix="",err=""):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        phase_removed = p0[~mask]
        mag_removed = m0[~mask]

        for c in cycles:

            mask_cycle = cycle_id == c
            color = cycle_map[c]

            # ⭐ 正常点
            good = mask_cycle & mask

            # ⭐ outlier
            bad = mask_cycle & (~mask)

            if mag_err is not None:

                # 正常数据
                ax.errorbar(
                    phase[good],
                    mag[good],
                    yerr=mag_err[good],
                    fmt=".",
                    ms=4,
                    color=color,
                    alpha=0.8
                )

                # ⭐ outlier 误差棒（灰色）
                ax.errorbar(
                    phase[bad],
                    mag[bad],
                    yerr=mag_err[bad],
                    fmt=".",
                    ms=4,
                    color="gray",
                    alpha=0.4
                )

            else:

                ax.scatter(
                    phase[good],
                    mag[good],
                    s=10,
                    color=color
                )

                ax.scatter(
                    phase[bad],
                    mag[bad],
                    s=10,
                    color="gray",
                    alpha=0.4
                )

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff,grid)

        ax.plot(grid,model,color="black",lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_title(f"{suffix} {per:.3f} {err}")


    # =================================
    # 清理后的作图函数
    # =================================

    def draw_panel_clean(ax, phase, per, coeff, p0, m0, mask, suffix="",err=""):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        for c in cycles:

            mask_cycle = cycle_id == c
            color = cycle_map[c]

            # 只保留非 outlier 点（mask=False）
            mask_cycle = mask_cycle & (mask)

            if mag_err is not None:

                ax.errorbar(
                    phase[mask_cycle],
                    mag[mask_cycle],
                    yerr=mag_err[mask_cycle],
                    fmt=".",
                    ms=4,
                    color=color,
                    alpha=0.8
                )

            else:

                ax.scatter(
                    phase[mask_cycle],
                    mag[mask_cycle],
                    s=10,
                    color=color
                )

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff,grid)

        ax.plot(grid,model,color="black",lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_title(f"{suffix} {per:.3f} {err} h")


    # =================================
    # 三联图
    # =================================

    fig, axes = plt.subplots(1, 2, figsize=(14,4))

    draw_panel(
        axes[0],
        phase_P,
        period,
        coeff_P,
        p_P0,
        m_P0,
        mask_P
    )

    draw_panel(
        axes[1],
        phase_2P,
        2*period,
        coeff_2P,
        p_2P0,
        m_2P0,
        mask_2P
    )

    axes[0].set_ylabel("Magnitude")

    fig.suptitle(
        f"{title} | Δmag={amp:.3f} | "
        f"P={period:.4f} h | 2P={2*period:.4f} h | "
        f"MPC_period={MPC_period} | MPC_U={MPC_U} | MPC_H={MPC_H}",
        fontsize=12
    )

    plt.tight_layout()

    plt.savefig(save_path, dpi=300)

    plt.close()

    # =================================
    # 对 P 和 2P 分别做 period scan
    # =================================

    scan_targets = {

        "P": {
            "period": period,
            "phase": phase_P,
            "coeff": coeff_P,
            "p0": p_P0,
            "m0": m_P0,
            "mask": mask_P,
            "order": k_P
        },

        "2P": {
            "period": 2*period,
            "phase": phase_2P,
            "coeff": coeff_2P,
            "p0": p_2P0,
            "m0": m_2P0,
            "mask": mask_2P,
            "order": k_2P
        }
    }

    refined_results = {}

    # =================================
    # 分别 refine
    # =================================

    for label, info in scan_targets.items():

        per_i = info["period"]

        order_i = info["order"]

        print(f"\nRefining {label} with order={order_i} ...")

        refined_period, err_low, err_high, *_ = plot_chi2_period_scan(

            time,
            mag,
            mag_err,

            per_i,

            order_fixed=order_i,

            save_path=(
                save_path.parent /
                f"{save_path.stem}_{label}_period_error_scan.png"
            )
        )

        refined_results[label] = {
            "period": refined_period,
            "err_low": err_low,
            "err_high": err_high,
            "order": order_i
        }

        print(
            f"{label} refined: "
            f"{refined_period:.4f} "
            f"-{err_low:.4f} "
            f"+{err_high:.4f} h"
        )

    # =================================
    # 用 refine 后周期重新拟合
    # =================================

    for label, result in refined_results.items():

        refined_period = result["period"]

        err_low = result["err_low"]

        err_high = result["err_high"]

        order_i = result["order"]

        # -----------------------------
        # phase
        # -----------------------------

        P_day = refined_period / 24.0

        phase_refined = (time % P_day) / P_day

        # -----------------------------
        # Fourier fit
        # -----------------------------

        (
            coeff_refined,
            _,
            p0_refined,
            m0_refined,
            p1_refined,
            m1_refined,
            mask_refined

        ) = fourier_fit(

            phase_refined,
            mag,
            mag_err,

            order=order_i,

            max_iter=5
        )

        # =================================
        # refine 拟合图
        # =================================

        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel(

            ax,

            phase_refined,

            refined_period,

            coeff_refined,

            p0_refined,

            m0_refined,

            mask_refined,

            suffix="Refined"
        )

        ax.set_ylabel("Magnitude")

        ax.set_title(
            f"{title}\n"
            f"{label} refined = "
            f"{refined_period:.4f} "
            f"-{err_low:.3f} "
            f"+{err_high:.3f} h"
        )

        save_i = (
            save_path.parent /
            f"{save_path.stem}_{label}_refined.png"
        )

        plt.tight_layout()

        plt.savefig(save_i, dpi=300)

        plt.close()

        # =================================
        # refine cleaned 图
        # =================================

        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel_clean(

            ax,

            phase_refined,

            refined_period,

            coeff_refined,

            p0_refined,

            m0_refined,

            mask_refined
        )

        ax.set_ylabel("Magnitude")

        ax.set_title(
            f"{title}\n"
            f"{label} refined = "
            f"{refined_period:.4f} "
            f"-{err_low:.3f} "
            f"+{err_high:.3f} h"
        )

        save_i = (
            save_path.parent /
            f"{save_path.stem}_{label}_refined_clean.png"
        )

        plt.tight_layout()

        plt.savefig(save_i, dpi=300)

        plt.close()

    # =================================
    # 返回 P 与 2P 的 refine 结果
    # =================================

    P_refined = refined_results["P"]["period"]

    P_err_low = refined_results["P"]["err_low"]

    P_err_high = refined_results["P"]["err_high"]


    P2_refined = refined_results["2P"]["period"]

    P2_err_low = refined_results["2P"]["err_low"]

    P2_err_high = refined_results["2P"]["err_high"]


    return (

        P_refined,
        P_err_low,
        P_err_high,

        P2_refined,
        P2_err_low,
        P2_err_high
    )



def phase_fold_and_plot_2P_new(time, mag, period, MPC_period, MPC_U, MPC_H, save_path, title, mag_err=None):

    time = np.array(time)
    mag = np.array(mag)

    if mag_err is not None:
        mag_err = np.array(mag_err)

    # ---------------------------------
    # 自动分夜
    # ---------------------------------

    night_id = np.floor(time)
    unique_nights = np.unique(night_id)

    colors = plt.cm.tab10(np.linspace(0,1,len(unique_nights)))
    night_map = {n:c for n,c in zip(unique_nights, colors)}

    # ---------------------------------
    # 周期
    # ---------------------------------

    P = period / 24
    P2 = (2 * period) / 24

    phase_P = (time % P) / P
    phase_2P = (time % P2) / P2


    # =================================
    # Fourier 拟合 (带 sigma clipping)
    # =================================

    def fourier_fit(phase, mag, mag_err=None, order=2, max_iter=5, sigma=3):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        keep_mask = np.ones(len(phase_orig), dtype=bool)

        for _ in range(max_iter):

            if mag_err is not None:
                w = 1/(mag_err**2)
            else:
                w = np.ones_like(mag)

            X = [np.ones_like(phase)]

            for k in range(1, order+1):

                X.append(np.cos(2*np.pi*k*phase))
                X.append(np.sin(2*np.pi*k*phase))

            X = np.vstack(X).T

            W = np.sqrt(w)

            Xw = X * W[:,None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff

            residual = mag - model

            # ============================
            # 修改部分：考虑 mag_err 的 sigma clipping
            # ============================

            if mag_err is not None:

                norm_res = np.abs(
                    residual / (mag_err + 1e-8)
                )

                keep = norm_res < sigma

                # 至少保留一半数据
                if keep.sum() < len(keep)//2:

                    n_keep = len(keep)//2

                    idx_keep = np.argsort(norm_res)[:n_keep]

                    keep = np.zeros_like(
                        norm_res,
                        dtype=bool
                    )

                    keep[idx_keep] = True

            else:

                std = np.std(residual)

                keep = np.abs(residual) < sigma*std

                # 至少保留一半数据
                if keep.sum() < len(keep)//1.5:

                    n_keep = len(keep)//1.5

                    idx_keep = np.argsort(
                        np.abs(residual)
                    )[:n_keep]

                    keep = np.zeros_like(
                        residual,
                        dtype=bool
                    )

                    keep[idx_keep] = True

            if keep.sum() == len(mag):
                break

            phase = phase[keep]
            mag = mag[keep]

            if mag_err is not None:
                mag_err = mag_err[keep]

        # 重新计算 model
        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        model = X @ coeff

        res = np.sqrt(np.mean((mag-model)**2))

        # 构造 keep mask
        keep_mask = np.zeros(len(phase_orig), dtype=bool)

        for i,(p,m) in enumerate(zip(phase_orig,mag_orig)):
            if np.any(np.isclose(p,phase) & np.isclose(m,mag)):
                keep_mask[i] = True

        return coeff,res,phase_orig,mag_orig,phase,mag,keep_mask

    def fourier_fit_new(phase, mag, mag_err=None, order=2, max_iter=5, sigma=3):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        # 保存原始索引
        idx = np.arange(len(phase_orig))

        for _ in range(max_iter):

            if mag_err is not None:
                w = 1.0 / (mag_err**2)
            else:
                w = np.ones_like(mag)

            X = [np.ones_like(phase)]

            for k in range(1, order + 1):

                X.append(
                    np.cos(2*np.pi*k*phase)
                )

                X.append(
                    np.sin(2*np.pi*k*phase)
                )

            X = np.vstack(X).T

            W = np.sqrt(w)

            Xw = X * W[:, None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(
                Xw,
                yw,
                rcond=None
            )

            model = X @ coeff

            residual = mag - model

            # ============================
            # robust sigma clipping
            # ============================

            mad = np.median(
                np.abs(
                    residual -
                    np.median(residual)
                )
            )

            scatter = 1.4826 * mad

            # MAD=0 时避免全部保留或全部删除
            if scatter < 1e-6:
                scatter = np.std(residual)

            if scatter < 1e-6:
                break

            if mag_err is not None:

                sigma_eff = np.sqrt(
                    scatter**2 +
                    mag_err**2
                )

            else:

                sigma_eff = scatter

            keep = (
                np.abs(residual)
                < sigma * sigma_eff
            )

            # 没有点被删则停止
            if keep.sum() == len(mag):
                break

            # 更新数据
            phase = phase[keep]
            mag = mag[keep]

            idx = idx[keep]

            if mag_err is not None:
                mag_err = mag_err[keep]

        # ============================
        # 最终模型
        # ============================

        X = [np.ones_like(phase)]

        for k in range(1, order + 1):

            X.append(
                np.cos(2*np.pi*k*phase)
            )

            X.append(
                np.sin(2*np.pi*k*phase)
            )

        X = np.vstack(X).T

        if mag_err is not None:

            w = 1.0 / (mag_err**2)

            W = np.sqrt(w)

            Xw = X * W[:, None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(
                Xw,
                yw,
                rcond=None
            )

        else:

            coeff, *_ = np.linalg.lstsq(
                X,
                mag,
                rcond=None
            )

        model = X @ coeff

        res = np.sqrt(
            np.mean(
                (mag - model)**2
            )
        )

        # ============================
        # keep mask
        # ============================

        keep_mask = np.zeros(
            len(phase_orig),
            dtype=bool
        )

        keep_mask[idx] = True

        return (
            coeff,
            res,
            phase_orig,
            mag_orig,
            phase,
            mag,
            keep_mask
        )

    def fourier_fit_fixed(
            phase,
            mag,
            mag_err=None,
            order=2):

        phase = np.asarray(phase)
        mag = np.asarray(mag)

        if mag_err is not None:
            mag_err = np.asarray(mag_err)

        if mag_err is not None:

            w = 1.0 / (mag_err**2)

        else:

            w = np.ones_like(mag)

        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(
                np.cos(
                    2*np.pi*k*phase
                )
            )

            X.append(
                np.sin(
                    2*np.pi*k*phase
                )
            )

        X = np.vstack(X).T

        W = np.sqrt(w)

        Xw = X * W[:, None]

        yw = mag * W

        coeff, *_ = np.linalg.lstsq(
            Xw,
            yw,
            rcond=None
        )

        model = X @ coeff

        rms = np.sqrt(
            np.mean(
                (mag-model)**2
            )
        )

        return coeff, rms

    # =================================
    # 自动选择 Fourier 阶数
    # =================================

    def compute_bic(rms, n, order):

        p = 2*order + 1

        return (
            n*np.log(rms**2 + 1e-12)
            + p*np.log(n)
        )

    def auto_fourier_fit_ori(phase, mag, mag_err=None, k_min=2, k_max=8):

        best_bic = np.inf

        for k in range(k_min,k_max+1):

            coeff,res,p0,m0,p1,m1,mask = fourier_fit(
                phase,mag,mag_err,order=k
            )

            bic = compute_bic(
                res,
                len(mag),
                k
            )

            if bic < best_bic:

                best_res = res
                best_coeff = coeff
                best_k = k

                best_p0 = p0
                best_m0 = m0
                best_p1 = p1
                best_m1 = m1
                best_mask = mask

        return best_coeff,best_res,best_k,best_p0,best_m0,best_p1,best_m1,best_mask


    def auto_fourier_fit(
            phase,
            mag,
            mag_err=None,
            k_min=2,
            k_max=8):

        # =================================
        # Step 1
        # order=2 做 sigma clipping
        # =================================

        (
            coeff0,
            res0,
            phase_orig,
            mag_orig,
            phase_keep,
            mag_keep,
            keep_mask
        ) = fourier_fit(
            phase,
            mag,
            mag_err,
            order=2
        )

        if mag_err is not None:

            mag_err_keep = np.asarray(
                mag_err
            )[keep_mask]

        else:

            mag_err_keep = None

        n = len(phase_keep)

        print(
            f"Fixed sample size = {n}"
        )

        # =================================
        # Step 2
        # 固定样本上比较 Fourier 阶数
        # =================================

        best_bic = np.inf

        for k in range(
                k_min,
                k_max+1):

            coeff, rms = fourier_fit_fixed(
                phase_keep,
                mag_keep,
                mag_err_keep,
                order=k
            )

            bic = compute_bic(
                rms,
                n,
                k
            )

            print(
                f"k={k} "
                f"RMS={rms:.5f} "
                f"BIC={bic:.3f}"
            )

            if bic < best_bic:

                best_bic = bic

                best_k = k

        print(
            f"Selected Fourier order = {best_k}"
        )

        # =================================
        # Step 3
        # best_k 对原始数据重新 clipping
        # =================================

        (
            best_coeff,
            best_res,
            phase_orig,
            mag_orig,
            phase_best,
            mag_best,
            best_keep_mask
        ) = fourier_fit(
            phase,
            mag,
            mag_err,
            order=best_k
        )

        print(
            f"Best-k clipped sample size = "
            f"{len(phase_best)}"
        )

        # =================================
        # 返回 best_k 的结果
        # =================================

        return (
            best_coeff,
            best_res,
            best_k,
            phase_orig,
            mag_orig,
            phase_best,
            mag_best,
            best_keep_mask
        )


    # =================================
    # Fourier 曲线
    # =================================

    def fourier_curve(coeff, phase_grid):

        order = (len(coeff)-1)//2

        X = [np.ones_like(phase_grid)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase_grid))
            X.append(np.sin(2*np.pi*k*phase_grid))

        X = np.vstack(X).T

        return X @ coeff

    # =================================
    # χ² period scan + plot
    # =================================

    def plot_chi2_period_scan_ori(time, mag, mag_err, best_period,
                            order_fixed,
                            scan_frac=0.2, ngrid=1000,
                            save_path=None):

        # ---------------------------------
        # 固定数据（不做 clipping）
        # ---------------------------------
        time = np.array(time)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(time) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        time = time[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        # ---------------------------------
        # period grid
        # ---------------------------------
        P_min = best_period * (1 - scan_frac)
        P_max = best_period * (1 + scan_frac)

        P_grid = np.linspace(P_min, P_max, ngrid)

        chi2 = []

        # ---------------------------------
        # χ² scan（固定模型）
        # ---------------------------------
        for P in P_grid:

            phase = (time / (P/24.0)) % 1

            coeff, _, _, _, _, _, _ = fourier_fit(
                phase,
                mag,
                mag_err,
                order=order_fixed,
                max_iter=1   # 不做 clipping
            )

            model = fourier_curve(coeff, phase)

            if mag_err is not None:
                chi = np.sum(((mag - model)/mag_err)**2)
            else:
                chi = np.sum((mag - model)**2)

            chi2.append(chi)

        chi2 = np.array(chi2)

        # ---------------------------------
        # χ² 最优周期
        # ---------------------------------
        idx_min = np.argmin(chi2)
        P_best = P_grid[idx_min]
        chi2_min = chi2[idx_min]

        # ---------------------------------
        # Δχ² = 1（非对称误差 + 插值）
        # ---------------------------------
        target = chi2_min + 1

        # ---- 左侧 ----
        err_low = np.nan
        P_low = np.nan

        for i in range(idx_min-1, -1, -1):
            if chi2[i] > target:
                x1, x2 = P_grid[i], P_grid[i+1]
                y1, y2 = chi2[i], chi2[i+1]

                P_low = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_low = P_best - P_low
                break

        # ---- 右侧 ----
        err_high = np.nan
        P_high = np.nan

        for i in range(idx_min+1, len(P_grid)):
            if chi2[i] > target:
                x1, x2 = P_grid[i-1], P_grid[i]
                y1, y2 = chi2[i-1], chi2[i]

                P_high = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_high = P_high - P_best
                break

        # ---------------------------------
        # 画图
        # ---------------------------------
        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(P_grid, chi2)

        # 用 χ² 最优
        ax.axvline(P_best, linestyle="--", label="best period")

        if not np.isnan(err_low):
            ax.axvline(P_low, linestyle=":", label="error range")

        if not np.isnan(err_high):
            ax.axvline(P_high, linestyle=":")

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        ax.set_title(
            f"Period scan: {P_best:.5f} -{err_low:.5f} +{err_high:.5f} h"
        )

        ax.legend()

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2


    def plot_chi2_period_scan(
        time, mag, mag_err,
        best_period,
        order_fixed,
        scan_frac=0.1,
        ngrid=500,
        max_expand=5,
        save_path=None):

        # =========================
        # 数据清理
        # =========================
        time = np.array(time)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(time) & np.isfinite(mag)
        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        time = time[mask]
        mag = mag[mask]
        if mag_err is not None:
            mag_err = mag_err[mask]

        # =========================
        # 自适应 scan（关键！）
        # =========================
        for expand_iter in range(max_expand):

            frac = scan_frac * (1.5 ** expand_iter)

            P_min = best_period * (1 - frac)
            P_max = best_period * (1 + frac)

            P_grid = np.linspace(P_min, P_max, ngrid)

            chi2 = []

            for P in P_grid:

                phase = (time / (P/24.0)) % 1

                coeff, *_ = fourier_fit(
                    phase,
                    mag,
                    mag_err,
                    order=order_fixed,
                    max_iter=1
                )

                model = fourier_curve(coeff, phase)

                if mag_err is not None:
                    chi = np.sum(((mag - model)/mag_err)**2)
                else:
                    chi = np.sum((mag - model)**2)

                chi2.append(chi)

            chi2 = np.array(chi2)

            idx_min = np.argmin(chi2)
            chi2_min = chi2[idx_min]

            # Δχ²=1 是否被覆盖
            if np.any(chi2[:idx_min] > chi2_min + 1) and np.any(chi2[idx_min:] > chi2_min + 1):
                break
        else:
            print("⚠️ scan range not sufficient, using fallback error")

        # =========================
        # 最优周期
        # =========================
        P_best = P_grid[idx_min]

        target = chi2_min + 1

        # =========================
        # 左侧插值
        # =========================
        P_low = np.nan
        err_low = np.nan

        for i in range(idx_min-1, -1, -1):
            if chi2[i] > target:

                x1, x2 = P_grid[i], P_grid[i+1]
                y1, y2 = chi2[i], chi2[i+1]

                if y2 != y1:
                    P_low = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                    err_low = P_best - P_low
                break

        # =========================
        # 右侧插值
        # =========================
        P_high = np.nan
        err_high = np.nan

        for i in range(idx_min+1, len(P_grid)):
            if chi2[i] > target:

                x1, x2 = P_grid[i-1], P_grid[i]
                y1, y2 = chi2[i-1], chi2[i]

                if y2 != y1:
                    P_high = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                    err_high = P_high - P_best
                break

        # =========================
        # fallback（⭐关键防 NaN）
        # =========================
        if np.isnan(err_low) or np.isnan(err_high):

            print("⚠️ Δχ²=1 not bracketed → fallback to curvature estimate")

            # 用二阶导数近似
            if 1 < idx_min < len(P_grid)-2:
                dP = P_grid[1] - P_grid[0]

                second_deriv = (
                    chi2[idx_min+1]
                    - 2*chi2[idx_min]
                    + chi2[idx_min-1]
                ) / (dP**2)

                if second_deriv > 0:
                    sigma = np.sqrt(1 / second_deriv)
                    err_low = err_high = sigma
                else:
                    err_low = err_high = np.nan
            else:
                err_low = err_high = np.nan

        # =========================
        # 画图
        # =========================
        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(P_grid, chi2)

        ax.axvline(P_best, linestyle="--", label="best period")

        if not np.isnan(err_low):
            ax.axvline(P_best - err_low, linestyle=":", color="gray")

        if not np.isnan(err_high):
            ax.axvline(P_best + err_high, linestyle=":", color="gray")

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        ax.set_title(
            f"Period scan: {P_best:.5f} -{err_low:.5f} +{err_high:.5f} h"
        )

        ax.legend()

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2


    # =================================
    # Fourier 拟合
    # =================================

    coeff_P, res_P, k_P, p_P0, m_P0, p_P1, m_P1, mask_P = auto_fourier_fit(phase_P, mag, mag_err)

    coeff_2P, res_2P, k_2P, p_2P0, m_2P0, p_2P1, m_2P1, mask_2P = auto_fourier_fit(phase_2P, mag, mag_err)

    time_spread = np.ptp(time)

    if time_spread < P2 * 24:
        print("⚠️ Time span is less than 2P, double peak detection may be unreliable")

    def calc_amp_ori(coeff):

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid)

        return np.percentile(model,95) - np.percentile(model,5)


    def calc_amp(coeff):

        phase = np.linspace(0, 1, 2000)

        mag = fourier_curve(coeff, phase)

        amp = np.max(mag) - np.min(mag)

        return amp


    amp_P = calc_amp(coeff_P)
    amp_2P = calc_amp(coeff_2P)
    print(amp_P)
    print(amp_2P)


    # =================================
    # 作图函数
    # =================================

    def draw_panel(ax, phase, per, coeff, p0, m0, mask, suffix="",err=""):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        phase_removed = p0[~mask]
        mag_removed = m0[~mask]

        for c in cycles:

            mask_cycle = cycle_id == c
            color = cycle_map[c]

            # ⭐ 正常点
            good = mask_cycle & mask

            # ⭐ outlier
            bad = mask_cycle & (~mask)

            # if mag_err is not None:

            #     # 正常数据
            #     ax.errorbar(
            #         phase[good],
            #         mag[good],
            #         yerr=mag_err[good],
            #         fmt=".",
            #         ms=4,
            #         color=color,
            #         alpha=0.8
            #     )

            #     # ⭐ outlier 误差棒（灰色）
            #     ax.errorbar(
            #         phase[bad],
            #         mag[bad],
            #         yerr=mag_err[bad],
            #         fmt=".",
            #         ms=4,
            #         color="gray",
            #         alpha=0.4
            #     )

            # else:

            ax.scatter(
                phase[good],
                mag[good],
                s=10,
                color=color
            )

            ax.scatter(
                phase[bad],
                mag[bad],
                s=10,
                color="gray",
                alpha=0.4
            )

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff,grid)

        ax.plot(grid,model,color="black",lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_ylabel("H")

        ax.set_title(f"{suffix} {per:.3f} {err}")


    # =================================
    # 清理后的作图函数
    # =================================

    def draw_panel_clean(ax, phase, per, coeff, p0, m0, mask, suffix="",err=""):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        for c in cycles:

            mask_cycle = cycle_id == c
            color = cycle_map[c]

            # 只保留非 outlier 点（mask=False）
            mask_cycle = mask_cycle & (mask)

            # if mag_err is not None:

            #     ax.errorbar(
            #         phase[mask_cycle],
            #         mag[mask_cycle],
            #         yerr=mag_err[mask_cycle],
            #         fmt=".",
            #         ms=4,
            #         color=color,
            #         alpha=0.8
            #     )

            # else:

            ax.scatter(
                phase[mask_cycle],
                mag[mask_cycle],
                s=10,
                color=color
            )

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff,grid)

        ax.plot(grid,model,color="black",lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_ylabel("H")

        ax.set_title(f"{suffix} {per:.3f} {err} h")


    # =================================
    # 三联图
    # =================================

    fig, axes = plt.subplots(1, 2, figsize=(14,4))

    draw_panel(
        axes[0],
        phase_P,
        period,
        coeff_P,
        p_P0,
        m_P0,
        mask_P
    )

    draw_panel(
        axes[1],
        phase_2P,
        2*period,
        coeff_2P,
        p_2P0,
        m_2P0,
        mask_2P
    )

    axes[0].set_ylabel("H")
    axes[1].set_ylabel("H")

    fig.suptitle(
        f"{title} | Δmag_P={amp_P:.3f} | Δmag_2P={amp_2P:.3f} | "
        f"P={period:.4f} h | 2P={2*period:.4f} h | "
        f"MPC_period={MPC_period} | MPC_U={MPC_U} | MPC_H={MPC_H}",
        fontsize=12
    )

    plt.tight_layout()

    plt.savefig(save_path, dpi=300)

    plt.close()

    # =================================
    # 对 P 和 2P 分别做 period scan
    # =================================

    scan_targets = {

        "P": {
            "period": period,
            "phase": phase_P,
            "coeff": coeff_P,
            "p0": p_P0,
            "m0": m_P0,
            "mask": mask_P,
            "order": k_P
        },

        "2P": {
            "period": 2*period,
            "phase": phase_2P,
            "coeff": coeff_2P,
            "p0": p_2P0,
            "m0": m_2P0,
            "mask": mask_2P,
            "order": k_2P
        }
    }

    refined_results = {}

    # =================================
    # 分别 refine
    # =================================

    for label, info in scan_targets.items():

        per_i = info["period"]

        order_i = info["order"]

        print(f"\nRefining {label} with order={order_i} ...")

        refined_period, err_low, err_high, *_ = plot_chi2_period_scan(

            time,
            mag,
            mag_err,

            per_i,

            order_fixed=order_i,

            save_path=(
                save_path.parent /
                f"{save_path.stem}_{label}_period_error_scan.png"
            )
        )

        refined_results[label] = {
            "period": refined_period,
            "err_low": err_low,
            "err_high": err_high,
            "order": order_i
        }

        print(
            f"{label} refined: "
            f"{refined_period:.4f} "
            f"-{err_low:.4f} "
            f"+{err_high:.4f} h"
        )

    # =================================
    # 用 refine 后周期重新拟合
    # =================================

    for label, result in refined_results.items():

        refined_period = result["period"]

        err_low = result["err_low"]

        err_high = result["err_high"]

        order_i = result["order"]

        # -----------------------------
        # phase
        # -----------------------------

        P_day = refined_period / 24.0

        phase_refined = (time % P_day) / P_day

        # -----------------------------
        # Fourier fit
        # -----------------------------

        (
            coeff_refined,
            _,
            p0_refined,
            m0_refined,
            p1_refined,
            m1_refined,
            mask_refined

        ) = fourier_fit(

            phase_refined,
            mag,
            mag_err,

            order=order_i,

            max_iter=5
        )

        # =================================
        # refine 拟合图
        # =================================

        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel(

            ax,

            phase_refined,

            refined_period,

            coeff_refined,

            p0_refined,

            m0_refined,

            mask_refined,

            suffix="Refined"
        )

        ax.set_ylabel("H")

        ax.set_title(
            f"{title}\n"
            f"{label} refined = "
            f"{refined_period:.4f} "
            f"-{err_low:.3f} "
            f"+{err_high:.3f} h"
        )

        save_i = (
            save_path.parent /
            f"{save_path.stem}_{label}_refined.png"
        )

        plt.tight_layout()

        plt.savefig(save_i, dpi=300)

        plt.close()

        # =================================
        # refine cleaned 图
        # =================================

        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel_clean(

            ax,

            phase_refined,

            refined_period,

            coeff_refined,

            p0_refined,

            m0_refined,

            mask_refined
        )

        ax.set_ylabel("H")

        ax.set_title(
            f"{title}\n"
            f"{label} refined = "
            f"{refined_period:.4f} "
            f"-{err_low:.3f} "
            f"+{err_high:.3f} h"
        )

        save_i = (
            save_path.parent /
            f"{save_path.stem}_{label}_refined_clean.png"
        )

        plt.tight_layout()

        plt.savefig(save_i, dpi=300)

        plt.close()

    # =================================
    # 返回 P 与 2P 的 refine 结果
    # =================================

    P_refined = refined_results["P"]["period"]

    P_err_low = refined_results["P"]["err_low"]

    P_err_high = refined_results["P"]["err_high"]


    P2_refined = refined_results["2P"]["period"]

    P2_err_low = refined_results["2P"]["err_low"]

    P2_err_high = refined_results["2P"]["err_high"]


    return (

        P_refined,
        P_err_low,
        P_err_high,

        P2_refined,
        P2_err_low,
        P2_err_high,

        amp_P,
        amp_2P
    )



def phase_fold_and_plot_2P_new_corrected(time, mag, period, MPC_period, MPC_U, MPC_H, save_path, title, mag_err=None):

    time = np.array(time)
    mag = np.array(mag)

    if mag_err is not None:
        mag_err = np.array(mag_err)

    # ---------------------------------
    # 自动分夜
    # ---------------------------------

    night_id = np.floor(time)
    unique_nights = np.unique(night_id)

    colors = plt.cm.tab10(np.linspace(0,1,len(unique_nights)))
    night_map = {n:c for n,c in zip(unique_nights, colors)}

    # ---------------------------------
    # 周期
    # ---------------------------------

    P = period / 24
    P2 = (2 * period) / 24

    phase_P = (time % P) / P
    phase_2P = (time % P2) / P2


    # =================================
    # Fourier 拟合 (带 sigma clipping)
    # =================================

    def fourier_fit(phase, mag, mag_err=None, order=2, max_iter=5, sigma=3):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        keep_mask = np.ones(len(phase_orig), dtype=bool)

        for _ in range(max_iter):

            if mag_err is not None:
                w = 1/(mag_err**2)
            else:
                w = np.ones_like(mag)

            X = [np.ones_like(phase)]

            for k in range(1, order+1):

                X.append(np.cos(2*np.pi*k*phase))
                X.append(np.sin(2*np.pi*k*phase))

            X = np.vstack(X).T

            W = np.sqrt(w)

            Xw = X * W[:,None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff

            residual = mag - model

            # ============================
            # 修改部分：考虑 mag_err 的 sigma clipping
            # ============================

            if mag_err is not None:

                norm_res = np.abs(
                    residual / (mag_err + 1e-8)
                )

                keep = norm_res < sigma

                # 至少保留一半数据
                if keep.sum() < len(keep)//2:

                    n_keep = len(keep)//2

                    idx_keep = np.argsort(norm_res)[:n_keep]

                    keep = np.zeros_like(
                        norm_res,
                        dtype=bool
                    )

                    keep[idx_keep] = True

            else:

                std = np.std(residual)

                keep = np.abs(residual) < sigma*std

                # 至少保留一半数据
                if keep.sum() < len(keep)//1.5:

                    n_keep = len(keep)//1.5

                    idx_keep = np.argsort(
                        np.abs(residual)
                    )[:n_keep]

                    keep = np.zeros_like(
                        residual,
                        dtype=bool
                    )

                    keep[idx_keep] = True

            if keep.sum() == len(mag):
                break

            phase = phase[keep]
            mag = mag[keep]

            if mag_err is not None:
                mag_err = mag_err[keep]

        # 重新计算 model
        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        model = X @ coeff

        res = np.sqrt(np.mean((mag-model)**2))

        # 构造 keep mask
        keep_mask = np.zeros(len(phase_orig), dtype=bool)

        for i,(p,m) in enumerate(zip(phase_orig,mag_orig)):
            if np.any(np.isclose(p,phase) & np.isclose(m,mag)):
                keep_mask[i] = True

        return coeff,res,phase_orig,mag_orig,phase,mag,keep_mask

    def fourier_fit_new(phase, mag, mag_err=None, order=2, max_iter=5, sigma=3):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        # 保存原始索引
        idx = np.arange(len(phase_orig))

        for _ in range(max_iter):

            if mag_err is not None:
                w = 1.0 / (mag_err**2)
            else:
                w = np.ones_like(mag)

            X = [np.ones_like(phase)]

            for k in range(1, order + 1):

                X.append(
                    np.cos(2*np.pi*k*phase)
                )

                X.append(
                    np.sin(2*np.pi*k*phase)
                )

            X = np.vstack(X).T

            W = np.sqrt(w)

            Xw = X * W[:, None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(
                Xw,
                yw,
                rcond=None
            )

            model = X @ coeff

            residual = mag - model

            # ============================
            # robust sigma clipping
            # ============================

            mad = np.median(
                np.abs(
                    residual -
                    np.median(residual)
                )
            )

            scatter = 1.4826 * mad

            # MAD=0 时避免全部保留或全部删除
            if scatter < 1e-6:
                scatter = np.std(residual)

            if scatter < 1e-6:
                break

            if mag_err is not None:

                sigma_eff = np.sqrt(
                    scatter**2 +
                    mag_err**2
                )

            else:

                sigma_eff = scatter

            keep = (
                np.abs(residual)
                < sigma * sigma_eff
            )

            # 没有点被删则停止
            if keep.sum() == len(mag):
                break

            # 更新数据
            phase = phase[keep]
            mag = mag[keep]

            idx = idx[keep]

            if mag_err is not None:
                mag_err = mag_err[keep]

        # ============================
        # 最终模型
        # ============================

        X = [np.ones_like(phase)]

        for k in range(1, order + 1):

            X.append(
                np.cos(2*np.pi*k*phase)
            )

            X.append(
                np.sin(2*np.pi*k*phase)
            )

        X = np.vstack(X).T

        if mag_err is not None:

            w = 1.0 / (mag_err**2)

            W = np.sqrt(w)

            Xw = X * W[:, None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(
                Xw,
                yw,
                rcond=None
            )

        else:

            coeff, *_ = np.linalg.lstsq(
                X,
                mag,
                rcond=None
            )

        model = X @ coeff

        res = np.sqrt(
            np.mean(
                (mag - model)**2
            )
        )

        # ============================
        # keep mask
        # ============================

        keep_mask = np.zeros(
            len(phase_orig),
            dtype=bool
        )

        keep_mask[idx] = True

        return (
            coeff,
            res,
            phase_orig,
            mag_orig,
            phase,
            mag,
            keep_mask
        )

    def fourier_fit_fixed(
            phase,
            mag,
            mag_err=None,
            order=2):

        phase = np.asarray(phase)
        mag = np.asarray(mag)

        if mag_err is not None:
            mag_err = np.asarray(mag_err)

        if mag_err is not None:

            w = 1.0 / (mag_err**2)

        else:

            w = np.ones_like(mag)

        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(
                np.cos(
                    2*np.pi*k*phase
                )
            )

            X.append(
                np.sin(
                    2*np.pi*k*phase
                )
            )

        X = np.vstack(X).T

        W = np.sqrt(w)

        Xw = X * W[:, None]

        yw = mag * W

        coeff, *_ = np.linalg.lstsq(
            Xw,
            yw,
            rcond=None
        )

        model = X @ coeff

        rms = np.sqrt(
            np.mean(
                (mag-model)**2
            )
        )

        return coeff, rms

    # =================================
    # 自动选择 Fourier 阶数
    # =================================

    def compute_bic(rms, n, order):

        p = 2*order + 1

        return (
            n*np.log(rms**2 + 1e-12)
            + p*np.log(n)
        )

    def auto_fourier_fit_ori(phase, mag, mag_err=None, k_min=2, k_max=8):

        best_bic = np.inf

        for k in range(k_min,k_max+1):

            coeff,res,p0,m0,p1,m1,mask = fourier_fit(
                phase,mag,mag_err,order=k
            )

            bic = compute_bic(
                res,
                len(mag),
                k
            )

            if bic < best_bic:

                best_res = res
                best_coeff = coeff
                best_k = k

                best_p0 = p0
                best_m0 = m0
                best_p1 = p1
                best_m1 = m1
                best_mask = mask

        return best_coeff,best_res,best_k,best_p0,best_m0,best_p1,best_m1,best_mask


    def auto_fourier_fit(
            phase,
            mag,
            mag_err=None,
            k_min=2,
            k_max=8):

        # =================================
        # Step 1
        # order=2 做 sigma clipping
        # =================================

        (
            coeff0,
            res0,
            phase_orig,
            mag_orig,
            phase_keep,
            mag_keep,
            keep_mask
        ) = fourier_fit(
            phase,
            mag,
            mag_err,
            order=2
        )

        if mag_err is not None:

            mag_err_keep = np.asarray(
                mag_err
            )[keep_mask]

        else:

            mag_err_keep = None

        n = len(phase_keep)

        print(
            f"Fixed sample size = {n}"
        )

        # =================================
        # Step 2
        # 固定样本上比较 Fourier 阶数
        # =================================

        best_bic = np.inf

        for k in range(
                k_min,
                k_max+1):

            coeff, rms = fourier_fit_fixed(
                phase_keep,
                mag_keep,
                mag_err_keep,
                order=k
            )

            bic = compute_bic(
                rms,
                n,
                k
            )

            print(
                f"k={k} "
                f"RMS={rms:.5f} "
                f"BIC={bic:.3f}"
            )

            if bic < best_bic:

                best_bic = bic

                best_k = k

        print(
            f"Selected Fourier order = {best_k}"
        )

        # =================================
        # Step 3
        # best_k 对原始数据重新 clipping
        # =================================

        (
            best_coeff,
            best_res,
            phase_orig,
            mag_orig,
            phase_best,
            mag_best,
            best_keep_mask
        ) = fourier_fit(
            phase,
            mag,
            mag_err,
            order=best_k
        )

        print(
            f"Best-k clipped sample size = "
            f"{len(phase_best)}"
        )

        # =================================
        # 返回 best_k 的结果
        # =================================

        return (
            best_coeff,
            best_res,
            best_k,
            phase_orig,
            mag_orig,
            phase_best,
            mag_best,
            best_keep_mask
        )


    # =================================
    # Fourier 曲线
    # =================================

    def fourier_curve(coeff, phase_grid):

        order = (len(coeff)-1)//2

        X = [np.ones_like(phase_grid)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase_grid))
            X.append(np.sin(2*np.pi*k*phase_grid))

        X = np.vstack(X).T

        return X @ coeff

    # =================================
    # χ² period scan + plot
    # =================================

    def plot_chi2_period_scan_ori(time, mag, mag_err, best_period,
                            order_fixed,
                            scan_frac=0.2, ngrid=1000,
                            save_path=None):

        # ---------------------------------
        # 固定数据（不做 clipping）
        # ---------------------------------
        time = np.array(time)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(time) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        time = time[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        # ---------------------------------
        # period grid
        # ---------------------------------
        P_min = best_period * (1 - scan_frac)
        P_max = best_period * (1 + scan_frac)

        P_grid = np.linspace(P_min, P_max, ngrid)

        chi2 = []

        # ---------------------------------
        # χ² scan（固定模型）
        # ---------------------------------
        for P in P_grid:

            phase = (time / (P/24.0)) % 1

            coeff, _, _, _, _, _, _ = fourier_fit(
                phase,
                mag,
                mag_err,
                order=order_fixed,
                max_iter=1   # 不做 clipping
            )

            model = fourier_curve(coeff, phase)

            if mag_err is not None:
                chi = np.sum(((mag - model)/mag_err)**2)
            else:
                chi = np.sum((mag - model)**2)

            chi2.append(chi)

        chi2 = np.array(chi2)

        # ---------------------------------
        # χ² 最优周期
        # ---------------------------------
        idx_min = np.argmin(chi2)
        P_best = P_grid[idx_min]
        chi2_min = chi2[idx_min]

        # ---------------------------------
        # Δχ² = 1（非对称误差 + 插值）
        # ---------------------------------
        target = chi2_min + 1

        # ---- 左侧 ----
        err_low = np.nan
        P_low = np.nan

        for i in range(idx_min-1, -1, -1):
            if chi2[i] > target:
                x1, x2 = P_grid[i], P_grid[i+1]
                y1, y2 = chi2[i], chi2[i+1]

                P_low = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_low = P_best - P_low
                break

        # ---- 右侧 ----
        err_high = np.nan
        P_high = np.nan

        for i in range(idx_min+1, len(P_grid)):
            if chi2[i] > target:
                x1, x2 = P_grid[i-1], P_grid[i]
                y1, y2 = chi2[i-1], chi2[i]

                P_high = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_high = P_high - P_best
                break

        # ---------------------------------
        # 画图
        # ---------------------------------
        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(P_grid, chi2)

        # 用 χ² 最优
        ax.axvline(P_best, linestyle="--", label="best period")

        if not np.isnan(err_low):
            ax.axvline(P_low, linestyle=":", label="error range")

        if not np.isnan(err_high):
            ax.axvline(P_high, linestyle=":")

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        ax.set_title(
            f"Period scan: {P_best:.5f} -{err_low:.5f} +{err_high:.5f} h"
        )

        ax.legend()

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2


    def plot_chi2_period_scan(
        time, mag, mag_err,
        best_period,
        order_fixed,
        scan_frac=0.1,
        ngrid=500,
        max_expand=5,
        save_path=None):

        # =========================
        # 数据清理
        # =========================
        time = np.array(time)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(time) & np.isfinite(mag)
        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        time = time[mask]
        mag = mag[mask]
        if mag_err is not None:
            mag_err = mag_err[mask]

        # =========================
        # 自适应 scan（关键！）
        # =========================
        for expand_iter in range(max_expand):

            frac = scan_frac * (1.5 ** expand_iter)

            P_min = best_period * (1 - frac)
            P_max = best_period * (1 + frac)

            P_grid = np.linspace(P_min, P_max, ngrid)

            chi2 = []

            for P in P_grid:

                phase = (time / (P/24.0)) % 1

                coeff, *_ = fourier_fit(
                    phase,
                    mag,
                    mag_err,
                    order=order_fixed,
                    max_iter=1
                )

                model = fourier_curve(coeff, phase)

                if mag_err is not None:
                    chi = np.sum(((mag - model)/mag_err)**2)
                else:
                    chi = np.sum((mag - model)**2)

                chi2.append(chi)

            chi2 = np.array(chi2)

            idx_min = np.argmin(chi2)
            chi2_min = chi2[idx_min]

            # Δχ²=1 是否被覆盖
            if np.any(chi2[:idx_min] > chi2_min + 1) and np.any(chi2[idx_min:] > chi2_min + 1):
                break
        else:
            print("⚠️ scan range not sufficient, using fallback error")

        # =========================
        # 最优周期
        # =========================
        P_best = P_grid[idx_min]

        # =========================
        # Best-period amplitude
        # =========================
        phase_best = (time / (P_best / 24.0)) % 1

        coeff_best, *_ = fourier_fit(
            phase_best,
            mag,
            mag_err,
            order=order_fixed,
            max_iter=1
        )

        amp_best = calc_amp(coeff_best)

        target = chi2_min + 1

        # =========================
        # 左侧插值
        # =========================
        P_low = np.nan
        err_low = np.nan

        for i in range(idx_min-1, -1, -1):
            if chi2[i] > target:

                x1, x2 = P_grid[i], P_grid[i+1]
                y1, y2 = chi2[i], chi2[i+1]

                if y2 != y1:
                    P_low = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                    err_low = P_best - P_low
                break

        # =========================
        # 右侧插值
        # =========================
        P_high = np.nan
        err_high = np.nan

        for i in range(idx_min+1, len(P_grid)):
            if chi2[i] > target:

                x1, x2 = P_grid[i-1], P_grid[i]
                y1, y2 = chi2[i-1], chi2[i]

                if y2 != y1:
                    P_high = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                    err_high = P_high - P_best
                break

        # =========================
        # fallback（⭐关键防 NaN）
        # =========================
        if np.isnan(err_low) or np.isnan(err_high):

            print("⚠️ Δχ²=1 not bracketed → fallback to curvature estimate")

            # 用二阶导数近似
            if 1 < idx_min < len(P_grid)-2:
                dP = P_grid[1] - P_grid[0]

                second_deriv = (
                    chi2[idx_min+1]
                    - 2*chi2[idx_min]
                    + chi2[idx_min-1]
                ) / (dP**2)

                if second_deriv > 0:
                    sigma = np.sqrt(1 / second_deriv)
                    err_low = err_high = sigma
                else:
                    err_low = err_high = np.nan
            else:
                err_low = err_high = np.nan

        # =========================
        # 画图
        # =========================
        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(P_grid, chi2)

        ax.axvline(P_best, linestyle="--", label="best period")

        if not np.isnan(err_low):
            ax.axvline(P_best - err_low, linestyle=":", color="gray")

        if not np.isnan(err_high):
            ax.axvline(P_best + err_high, linestyle=":", color="gray")

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        ax.set_title(
            f"Period scan: {P_best:.5f} -{err_low:.5f} +{err_high:.5f} h"
        )

        ax.legend()

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2, amp_best


    # =================================
    # Fourier 拟合
    # =================================

    coeff_P, res_P, k_P, p_P0, m_P0, p_P1, m_P1, mask_P = auto_fourier_fit(phase_P, mag, mag_err)

    coeff_2P, res_2P, k_2P, p_2P0, m_2P0, p_2P1, m_2P1, mask_2P = auto_fourier_fit(phase_2P, mag, mag_err)

    time_spread = np.ptp(time)

    if time_spread < P2 * 24:
        print("⚠️ Time span is less than 2P, double peak detection may be unreliable")

    def calc_amp(coeff):

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid)

        return np.percentile(model,95) - np.percentile(model,5)


    def calc_amp_new(coeff):

        phase = np.linspace(0, 1, 2000)

        mag = fourier_curve(coeff, phase)

        amp = np.max(mag) - np.min(mag)

        return amp


    amp_P = calc_amp(coeff_P)
    amp_2P = calc_amp(coeff_2P)
    print(amp_P)
    print(amp_2P)


    # =================================
    # 作图函数
    # =================================

    def draw_panel(ax, phase, per, coeff, p0, m0, mask, suffix="",err=""):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        phase_removed = p0[~mask]
        mag_removed = m0[~mask]

        for c in cycles:

            mask_cycle = cycle_id == c
            color = cycle_map[c]

            # ⭐ 正常点
            good = mask_cycle & mask

            # ⭐ outlier
            bad = mask_cycle & (~mask)

            # if mag_err is not None:

            #     # 正常数据
            #     ax.errorbar(
            #         phase[good],
            #         mag[good],
            #         yerr=mag_err[good],
            #         fmt=".",
            #         ms=4,
            #         color=color,
            #         alpha=0.8
            #     )

            #     # ⭐ outlier 误差棒（灰色）
            #     ax.errorbar(
            #         phase[bad],
            #         mag[bad],
            #         yerr=mag_err[bad],
            #         fmt=".",
            #         ms=4,
            #         color="gray",
            #         alpha=0.4
            #     )

            # else:

            ax.scatter(
                phase[good],
                mag[good],
                s=10,
                color=color
            )

            ax.scatter(
                phase[bad],
                mag[bad],
                s=10,
                color="gray",
                alpha=0.4
            )

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff,grid)

        ax.plot(grid,model,color="black",lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_ylabel("H")

        ax.set_title(f"{suffix} {per:.3f} {err}")


    # =================================
    # 清理后的作图函数
    # =================================

    def draw_panel_clean(ax, phase, per, coeff, p0, m0, mask, suffix="",err=""):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        for c in cycles:

            mask_cycle = cycle_id == c
            color = cycle_map[c]

            # 只保留非 outlier 点（mask=False）
            mask_cycle = mask_cycle & (mask)

            # if mag_err is not None:

            #     ax.errorbar(
            #         phase[mask_cycle],
            #         mag[mask_cycle],
            #         yerr=mag_err[mask_cycle],
            #         fmt=".",
            #         ms=4,
            #         color=color,
            #         alpha=0.8
            #     )

            # else:

            ax.scatter(
                phase[mask_cycle],
                mag[mask_cycle],
                s=10,
                color=color
            )

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff,grid)

        ax.plot(grid,model,color="black",lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_ylabel("H")

        ax.set_title(f"{suffix} {per:.3f} {err} h")


    # =================================
    # 三联图
    # =================================

    fig, axes = plt.subplots(1, 2, figsize=(14,4))

    draw_panel(
        axes[0],
        phase_P,
        period,
        coeff_P,
        p_P0,
        m_P0,
        mask_P
    )

    draw_panel(
        axes[1],
        phase_2P,
        2*period,
        coeff_2P,
        p_2P0,
        m_2P0,
        mask_2P
    )

    axes[0].set_ylabel("H")
    axes[1].set_ylabel("H")

    fig.suptitle(
        f"{title} | Δmag_P={amp_P:.3f} | Δmag_2P={amp_2P:.3f} | "
        f"P={period:.4f} h | 2P={2*period:.4f} h | "
        f"MPC_period={MPC_period} | MPC_U={MPC_U} | MPC_H={MPC_H}",
        fontsize=12
    )

    plt.tight_layout()

    plt.savefig(save_path, dpi=300)

    plt.close()

    # =================================
    # 对 P 和 2P 分别做 period scan
    # =================================

    scan_targets = {

        "P": {
            "period": period,
            "phase": phase_P,
            "coeff": coeff_P,
            "p0": p_P0,
            "m0": m_P0,
            "mask": mask_P,
            "order": k_P
        },

        "2P": {
            "period": 2*period,
            "phase": phase_2P,
            "coeff": coeff_2P,
            "p0": p_2P0,
            "m0": m_2P0,
            "mask": mask_2P,
            "order": k_2P
        }
    }

    refined_results = {}

    # =================================
    # 分别 refine
    # =================================

    for label, info in scan_targets.items():

        per_i = info["period"]

        order_i = info["order"]

        print(f"\nRefining {label} with order={order_i} ...")

        refined_period, err_low, err_high, *_, amp_refined = plot_chi2_period_scan(

            time,
            mag,
            mag_err,

            per_i,

            order_fixed=order_i,

            save_path=(
                save_path.parent /
                f"{save_path.stem}_{label}_period_error_scan.png"
            )
        )

        refined_results[label] = {
            "period": refined_period,
            "err_low": err_low,
            "err_high": err_high,
            "order": order_i,
            "amp": amp_refined
        }

        print(
            f"{label} refined: "
            f"{refined_period:.4f} "
            f"-{err_low:.4f} "
            f"+{err_high:.4f} h"
        )

    # =================================
    # 用 refine 后周期重新拟合
    # =================================

    for label, result in refined_results.items():

        refined_period = result["period"]

        err_low = result["err_low"]

        err_high = result["err_high"]

        order_i = result["order"]

        # -----------------------------
        # phase
        # -----------------------------

        P_day = refined_period / 24.0

        phase_refined = (time % P_day) / P_day

        # -----------------------------
        # Fourier fit
        # -----------------------------

        (
            coeff_refined,
            _,
            p0_refined,
            m0_refined,
            p1_refined,
            m1_refined,
            mask_refined

        ) = fourier_fit(

            phase_refined,
            mag,
            mag_err,

            order=order_i,

            max_iter=5
        )

        # =================================
        # refine 拟合图
        # =================================

        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel(

            ax,

            phase_refined,

            refined_period,

            coeff_refined,

            p0_refined,

            m0_refined,

            mask_refined,

            suffix="Refined"
        )

        ax.set_ylabel("H")

        ax.set_title(
            f"{title}\n"
            f"{label} refined = "
            f"{refined_period:.4f} "
            f"-{err_low:.3f} "
            f"+{err_high:.3f} h"
        )

        save_i = (
            save_path.parent /
            f"{save_path.stem}_{label}_refined.png"
        )

        plt.tight_layout()

        plt.savefig(save_i, dpi=300)

        plt.close()

        # =================================
        # refine cleaned 图
        # =================================

        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel_clean(

            ax,

            phase_refined,

            refined_period,

            coeff_refined,

            p0_refined,

            m0_refined,

            mask_refined
        )

        ax.set_ylabel("H")

        ax.set_title(
            f"{title}\n"
            f"{label} refined = "
            f"{refined_period:.4f} "
            f"-{err_low:.3f} "
            f"+{err_high:.3f} h"
        )

        save_i = (
            save_path.parent /
            f"{save_path.stem}_{label}_refined_clean.png"
        )

        plt.tight_layout()

        plt.savefig(save_i, dpi=300)

        plt.close()

    # =================================
    # 返回 P 与 2P 的 refine 结果
    # =================================

    P_refined = refined_results["P"]["period"]

    P_err_low = refined_results["P"]["err_low"]

    P_err_high = refined_results["P"]["err_high"]

    amp_P = refined_results["P"]["amp"]


    P2_refined = refined_results["2P"]["period"]

    P2_err_low = refined_results["2P"]["err_low"]

    P2_err_high = refined_results["2P"]["err_high"]

    amp_2P = refined_results["2P"]["amp"]


    return (

        P_refined,
        P_err_low,
        P_err_high,

        P2_refined,
        P2_err_low,
        P2_err_high,

        amp_P,
        amp_2P
    )


def phase_fold_and_plot_2P_ori(time, mag, period, MPC_period, MPC_U, MPC_H, save_path, title, mag_err=None):

    time = np.array(time)
    mag = np.array(mag)

    if mag_err is not None:
        mag_err = np.array(mag_err)

    # ---------------------------------
    # 自动分夜
    # ---------------------------------

    night_id = np.floor(time)
    unique_nights = np.unique(night_id)

    colors = plt.cm.tab10(np.linspace(0,1,len(unique_nights)))
    night_map = {n:c for n,c in zip(unique_nights, colors)}

    # ---------------------------------
    # 周期
    # ---------------------------------

    P = period / 24
    P2 = (2 * period) / 24

    phase_P = (time % P) / P
    phase_2P = (time % P2) / P2


    # =================================
    # Fourier 拟合 (带 sigma clipping)
    # =================================

    def fourier_fit(phase, mag, mag_err=None, order=2, max_iter=5, sigma=3):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        keep_mask = np.ones(len(phase_orig), dtype=bool)

        for _ in range(max_iter):

            if mag_err is not None:
                w = 1/(mag_err**2)
            else:
                w = np.ones_like(mag)

            X = [np.ones_like(phase)]

            for k in range(1, order+1):

                X.append(np.cos(2*np.pi*k*phase))
                X.append(np.sin(2*np.pi*k*phase))

            X = np.vstack(X).T

            W = np.sqrt(w)

            Xw = X * W[:,None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff

            residual = mag - model

            # ============================
            # 修改部分：考虑 mag_err 的 sigma clipping
            # ============================

            if mag_err is not None:

                norm_res = residual / (mag_err + 1e-8)
                keep = np.abs(norm_res) < sigma

            else:

                std = np.std(residual)
                keep = np.abs(residual) < sigma*std

            if keep.sum() == len(mag):
                break

            phase = phase[keep]
            mag = mag[keep]

            if mag_err is not None:
                mag_err = mag_err[keep]

        # 重新计算 model
        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        model = X @ coeff

        res = np.sqrt(np.mean((mag-model)**2))

        # 构造 keep mask
        keep_mask = np.zeros(len(phase_orig), dtype=bool)

        for i,(p,m) in enumerate(zip(phase_orig,mag_orig)):
            if np.any(np.isclose(p,phase) & np.isclose(m,mag)):
                keep_mask[i] = True

        return coeff,res,phase_orig,mag_orig,phase,mag,keep_mask

    def fourier_fit_huber(phase, mag, mag_err=None, order=4, max_iter=20, delta=1.5):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(phase) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        phase = phase[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        phase_orig = phase.copy()
        mag_orig = mag.copy()

        # 设计矩阵
        X = [np.ones_like(phase)]

        for k in range(1, order+1):
            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        # 初始权重
        if mag_err is not None:
            w = 1/(mag_err**2)
        else:
            w = np.ones_like(mag)

        for _ in range(max_iter):

            W = np.sqrt(w)

            Xw = X * W[:,None]
            yw = mag * W

            coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

            model = X @ coeff
            residual = mag - model

            if mag_err is not None:
                r = residual/(mag_err + 1e-8)
            else:
                r = residual/(np.std(residual)+1e-8)

            abs_r = np.abs(r)

            huber_w = np.ones_like(r)

            mask_large = abs_r > delta
            huber_w[mask_large] = delta/abs_r[mask_large]

            if mag_err is not None:
                w = huber_w/(mag_err**2)
            else:
                w = huber_w

        model = X @ coeff
        res = np.sqrt(np.mean((mag-model)**2))

        keep_mask = np.ones(len(phase_orig), dtype=bool)

        return coeff, res, phase_orig, mag_orig, phase, mag, keep_mask

    # =================================
    # 自动选择 Fourier 阶数
    # =================================

    def auto_fourier_fit(phase, mag, mag_err=None, k_min=2, k_max=6):

        k_max = min(3, int(len(phase)/30))

        best_res = np.inf

        for k in range(k_min,k_max+1):

            coeff,res,p0,m0,p1,m1,mask = fourier_fit(
                phase,mag,mag_err,order=k
            )

            if res < best_res:

                best_res = res
                best_coeff = coeff
                best_k = k

                best_p0 = p0
                best_m0 = m0
                best_p1 = p1
                best_m1 = m1
                best_mask = mask

        return best_coeff,best_res,best_k,best_p0,best_m0,best_p1,best_m1,best_mask


    # =================================
    # Fourier 曲线
    # =================================

    def fourier_curve(coeff, phase_grid):

        order = (len(coeff)-1)//2

        X = [np.ones_like(phase_grid)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase_grid))
            X.append(np.sin(2*np.pi*k*phase_grid))

        X = np.vstack(X).T

        return X @ coeff


    # =================================
    # harmonic power
    # =================================

    def harmonic_power(coeff):

        order = (len(coeff)-1)//2

        A = []

        for k in range(1, order+1):

            a = coeff[2*k-1]
            b = coeff[2*k]

            A.append(np.sqrt(a*a + b*b))

        A = np.array(A)

        if len(A) < 2:
            return 0

        return A[1] / (A[0] + 1e-8)


    # =================================
    # peak 判断
    # =================================

    def count_peaks_ori(coeff):

        grid = np.linspace(0,1,1000)

        model = fourier_curve(coeff, grid)

        # 振幅
        amp = np.percentile(model,95) - np.percentile(model,5)

        # 用振幅定义 prominence
        prom = amp * 0.1

        peaks,_ = find_peaks(-model, prominence=prom)

        return len(peaks)


    def count_peaks(coeff):

        # =========================
        # 1️⃣ 用低分辨率 grid（关键！）
        # =========================
        grid = np.linspace(0, 1, 120)

        model = fourier_curve(coeff, grid)

        # =========================
        # 2️⃣ 平滑（去掉高频拟合噪声）
        # =========================
        from scipy.ndimage import gaussian_filter1d
        model_smooth = gaussian_filter1d(model, sigma=2)

        # =========================
        # 3️⃣ 振幅（稳一点）
        # =========================
        amp = np.percentile(model_smooth, 95) - np.percentile(model_smooth, 5)

        # =========================
        # 4️⃣ prominence（更严格）
        # =========================
        prom = amp * 0.2   # ❗从 0.1 提高到 0.2

        # =========================
        # 5️⃣ distance（防止多峰）
        # =========================
        peaks, _ = find_peaks(
            -model_smooth,
            prominence=prom,
            distance=len(grid)//4   # ❗至少隔 1/4 相位
        )

        return len(peaks)

    def count_peaks_data(phase, mag, bins=20):

        edges = np.linspace(0,1,bins+1)
        bin_center = 0.5*(edges[:-1] + edges[1:])
        bin_mag = []

        for i in range(bins):
            mask = (phase>=edges[i]) & (phase<edges[i+1])
            if np.sum(mask) > 0:
                bin_mag.append(np.median(mag[mask]))
            else:
                bin_mag.append(np.nan)

        bin_mag = np.array(bin_mag)

        valid = np.isfinite(bin_mag)

        peaks,_ = find_peaks(-bin_mag[valid])

        return len(peaks)


    # =================================
    # overlap score
    # =================================

    def phase_overlap_score(phase, time, period, bins=20):

        P_day = period / 24

        cycle_id = np.floor(time / P_day)

        edges = np.linspace(0,1,bins+1)

        score = 0

        for i in range(bins):

            mask = (phase >= edges[i]) & (phase < edges[i+1])

            if np.sum(mask) >= 2:

                cycles = np.unique(cycle_id[mask])

                if len(cycles) >= 2:
                    score += 1

        return score

    # =================================
    # phase coverage
    # =================================

    def phase_coverage(phase, bins=20):

        phase = np.array(phase)

        hist, _ = np.histogram(phase, bins=bins, range=(0,1))

        filled = np.sum(hist > 0)

        return filled / bins


    # =================================
    # 峰不对称度 (双峰判断)
    # =================================

    def peak_asymmetry(coeff):

        grid = np.linspace(0,1,1000)
        model = fourier_curve(coeff, grid)

        amp = np.percentile(model,95) - np.percentile(model,5)
        prom = amp * 0.1

        peaks, _ = find_peaks(-model, prominence=prom, distance=150)

        if len(peaks) < 2:
            return 0

        # ⭐ valley 深度（越小越深）
        vals = model[peaks]

        # ⭐ 找两个最深 valley（最小值）
        idx = np.argsort(vals)[:2]

        v1, v2 = vals[idx[0]], vals[idx[1]]

        return abs(v1 - v2)

    # =================================
    # χ² period scan + plot
    # =================================

    def plot_chi2_period_scan_ori(time, mag, mag_err, best_period,
                            order_fixed,
                            scan_frac=0.2, ngrid=1000,
                            save_path=None):

        # ---------------------------------
        # 固定数据（不做 clipping）
        # ---------------------------------
        time = np.array(time)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(time) & np.isfinite(mag)

        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        time = time[mask]
        mag = mag[mask]

        if mag_err is not None:
            mag_err = mag_err[mask]

        # ---------------------------------
        # period grid
        # ---------------------------------
        P_min = best_period * (1 - scan_frac)
        P_max = best_period * (1 + scan_frac)

        P_grid = np.linspace(P_min, P_max, ngrid)

        chi2 = []

        # ---------------------------------
        # χ² scan（固定模型）
        # ---------------------------------
        for P in P_grid:

            phase = (time / (P/24.0)) % 1

            coeff, _, _, _, _, _, _ = fourier_fit(
                phase,
                mag,
                mag_err,
                order=order_fixed,
                max_iter=1   # 不做 clipping
            )

            model = fourier_curve(coeff, phase)

            if mag_err is not None:
                chi = np.sum(((mag - model)/mag_err)**2)
            else:
                chi = np.sum((mag - model)**2)

            chi2.append(chi)

        chi2 = np.array(chi2)

        # ---------------------------------
        # χ² 最优周期
        # ---------------------------------
        idx_min = np.argmin(chi2)
        P_best = P_grid[idx_min]
        chi2_min = chi2[idx_min]

        # ---------------------------------
        # Δχ² = 1（非对称误差 + 插值）
        # ---------------------------------
        target = chi2_min + 1

        # ---- 左侧 ----
        err_low = np.nan
        P_low = np.nan

        for i in range(idx_min-1, -1, -1):
            if chi2[i] > target:
                x1, x2 = P_grid[i], P_grid[i+1]
                y1, y2 = chi2[i], chi2[i+1]

                P_low = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_low = P_best - P_low
                break

        # ---- 右侧 ----
        err_high = np.nan
        P_high = np.nan

        for i in range(idx_min+1, len(P_grid)):
            if chi2[i] > target:
                x1, x2 = P_grid[i-1], P_grid[i]
                y1, y2 = chi2[i-1], chi2[i]

                P_high = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                err_high = P_high - P_best
                break

        # ---------------------------------
        # 画图
        # ---------------------------------
        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(P_grid, chi2)

        # 用 χ² 最优
        ax.axvline(P_best, linestyle="--", label="best period")

        if not np.isnan(err_low):
            ax.axvline(P_low, linestyle=":", label="error range")

        if not np.isnan(err_high):
            ax.axvline(P_high, linestyle=":")

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        ax.set_title(
            f"Period scan: {P_best:.5f} -{err_low:.5f} +{err_high:.5f} h"
        )

        ax.legend()

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2


    def plot_chi2_period_scan(
        time, mag, mag_err,
        best_period,
        order_fixed,
        scan_frac=0.1,
        ngrid=500,
        max_expand=5,
        save_path=None):

        # =========================
        # 数据清理
        # =========================
        time = np.array(time)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)

        mask = np.isfinite(time) & np.isfinite(mag)
        if mag_err is not None:
            mask &= np.isfinite(mag_err)

        time = time[mask]
        mag = mag[mask]
        if mag_err is not None:
            mag_err = mag_err[mask]

        # =========================
        # 自适应 scan（关键！）
        # =========================
        for expand_iter in range(max_expand):

            frac = scan_frac * (1.5 ** expand_iter)

            P_min = best_period * (1 - frac)
            P_max = best_period * (1 + frac)

            P_grid = np.linspace(P_min, P_max, ngrid)

            chi2 = []

            for P in P_grid:

                phase = (time / (P/24.0)) % 1

                coeff, *_ = fourier_fit(
                    phase,
                    mag,
                    mag_err,
                    order=order_fixed,
                    max_iter=1
                )

                model = fourier_curve(coeff, phase)

                if mag_err is not None:
                    chi = np.sum(((mag - model)/mag_err)**2)
                else:
                    chi = np.sum((mag - model)**2)

                chi2.append(chi)

            chi2 = np.array(chi2)

            idx_min = np.argmin(chi2)
            chi2_min = chi2[idx_min]

            # Δχ²=1 是否被覆盖
            if np.any(chi2[:idx_min] > chi2_min + 1) and np.any(chi2[idx_min:] > chi2_min + 1):
                break
        else:
            print("⚠️ scan range not sufficient, using fallback error")

        # =========================
        # 最优周期
        # =========================
        P_best = P_grid[idx_min]

        target = chi2_min + 1

        # =========================
        # 左侧插值
        # =========================
        P_low = np.nan
        err_low = np.nan

        for i in range(idx_min-1, -1, -1):
            if chi2[i] > target:

                x1, x2 = P_grid[i], P_grid[i+1]
                y1, y2 = chi2[i], chi2[i+1]

                if y2 != y1:
                    P_low = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                    err_low = P_best - P_low
                break

        # =========================
        # 右侧插值
        # =========================
        P_high = np.nan
        err_high = np.nan

        for i in range(idx_min+1, len(P_grid)):
            if chi2[i] > target:

                x1, x2 = P_grid[i-1], P_grid[i]
                y1, y2 = chi2[i-1], chi2[i]

                if y2 != y1:
                    P_high = x1 + (target - y1)/(y2 - y1)*(x2 - x1)
                    err_high = P_high - P_best
                break

        # =========================
        # fallback（⭐关键防 NaN）
        # =========================
        if np.isnan(err_low) or np.isnan(err_high):

            print("⚠️ Δχ²=1 not bracketed → fallback to curvature estimate")

            # 用二阶导数近似
            if 1 < idx_min < len(P_grid)-2:
                dP = P_grid[1] - P_grid[0]

                second_deriv = (
                    chi2[idx_min+1]
                    - 2*chi2[idx_min]
                    + chi2[idx_min-1]
                ) / (dP**2)

                if second_deriv > 0:
                    sigma = np.sqrt(1 / second_deriv)
                    err_low = err_high = sigma
                else:
                    err_low = err_high = np.nan
            else:
                err_low = err_high = np.nan

        # =========================
        # 画图
        # =========================
        fig, ax = plt.subplots(figsize=(6,4))

        ax.plot(P_grid, chi2)

        ax.axvline(P_best, linestyle="--", label="best period")

        if not np.isnan(err_low):
            ax.axvline(P_best - err_low, linestyle=":", color="gray")

        if not np.isnan(err_high):
            ax.axvline(P_best + err_high, linestyle=":", color="gray")

        ax.set_xlabel("Period (h)")
        ax.set_ylabel("Chi-square")

        ax.set_title(
            f"Period scan: {P_best:.5f} -{err_low:.5f} +{err_high:.5f} h"
        )

        ax.legend()

        fig.tight_layout()

        if save_path is not None:
            fig.savefig(save_path, dpi=300)

        plt.close(fig)

        return P_best, err_low, err_high, P_grid, chi2


    # =================================
    # Fourier 拟合
    # =================================

    coeff_P, res_P, k_P, p_P0, m_P0, p_P1, m_P1, mask_P = auto_fourier_fit(phase_P, mag, mag_err)

    coeff_2P, res_2P, k_2P, p_2P0, m_2P0, p_2P1, m_2P1, mask_2P = auto_fourier_fit(phase_2P, mag, mag_err)


    # =================================
    # amplitude
    # =================================

    def calc_amp(coeff):

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid)

        return np.percentile(model,95) - np.percentile(model,5)


    amp_P = calc_amp(coeff_P)
    amp_2P = calc_amp(coeff_2P)

    print(f"Amplitudes:  P={amp_P:.3f}, 2P={amp_2P:.3f}")


    # =================================
    # harmonic / peak
    # =================================

    harm_P = harmonic_power(coeff_P)
    harm_2P = harmonic_power(coeff_2P)
    print(f"Harmonic power: P={harm_P:.3f}, 2P={harm_2P:.3f}")

    peaks_P = count_peaks(coeff_P)
    peaks_2P = count_peaks(coeff_2P)
    print(f"Peak counts:  P={peaks_P}, 2P={peaks_2P}")

    peaks_P_data = count_peaks_data(phase_P, mag)
    peaks_2P_data = count_peaks_data(phase_2P, mag)
    print(f"Peak counts (data):  P={peaks_P_data}, 2P={peaks_2P_data}")

    asym_P = peak_asymmetry(coeff_P)
    asym_2P = peak_asymmetry(coeff_2P)
    print(f"Peak asymmetry: P={asym_P:.3f}, 2P={asym_2P:.3f}")


    # =================================
    # overlap
    # =================================

    score_P = phase_overlap_score(phase_P, time, period)
    score_2P = phase_overlap_score(phase_2P, time, 2*period)
    print(f"Overlap Scores: P={score_P}, 2P={score_2P}")


    # =================================
    # phase coverage
    # =================================

    cov_P = phase_coverage(phase_P)
    cov_2P = phase_coverage(phase_2P)
    print(f"Phase coverage: P={cov_P:.3f}, 2P={cov_2P:.3f}")

    cov_all = np.array([cov_P, cov_2P])
    cov_norm = cov_all / (cov_all.max() + 1e-8)


    # =================================
    # 归一化
    # =================================

    res_all = np.array([res_P, res_2P])
    res_norm = res_all / (res_all.max() + 1e-8)

    overlap_all = np.array([score_P, score_2P])
    overlap_norm = overlap_all / (overlap_all.max() + 1e-8)

    amp_all = np.array([amp_P, amp_2P])
    amp_norm = amp_all / (amp_all.max() + 1e-8)

    harm_all = np.array([harm_P, harm_2P])
    harm_norm = harm_all / (harm_all.max() + 1e-8)

    factor_map = {
        "P": 1.0,
        "2P": 2.0
    }

    # =================================
    # 综合评分
    # =================================

    w1 = 0.4
    w2 = 0.3
    w3 = 0.2
    w4 = 0.1

    scores = {}

    types = ["P","2P"]

    for i,t in enumerate(types):

        scores[t] = (
            w1 * overlap_norm[i]
            - w2 * res_norm[i]
            + w3 * amp_norm[i]
            + w4 * harm_norm[i]
            + 0.2 * cov_norm[i]
        )

    best_type = max(scores, key=scores.get)

    best_period = factor_map[best_type] * period

    print(f"Best period: {best_period:.3f} h")


    # =================================
    # BIC 模型选择（替代原 if-else）
    # =================================

    def compute_bic(res, n, k):
        return n * np.log(res**2 + 1e-12) + k * np.log(n)

    n = len(mag)

    # 参数个数（Fourier）
    k_C_P    = len(coeff_P)
    k_C_2P   = len(coeff_2P)

    # ----------- BIC -----------
    bic_P    = compute_bic(res_P,    n, k_C_P)
    bic_2P   = compute_bic(res_2P,   n, k_C_2P)

    bic_map = {
        "P": bic_P,
        "2P": bic_2P
    }

    # ----------- 排序 -----------
    sorted_models = sorted(bic_map.items(), key=lambda x: x[1])

    best_type, best_bic = sorted_models[0]
    second_type, second_bic = sorted_models[1]

    # ----------- ΔBIC -----------
    delta_bic = second_bic - best_bic

    # =================================
    # 物理 sanity check（防假双峰）
    # =================================

    # 峰数映射
    peak_map = {
        "P": peaks_P,
        "2P": peaks_2P
    }

    # coverage 映射
    cov_map = {
        "P": cov_P,
        "2P": cov_2P
    }

    # residual 映射
    res_map = {
        "P": res_P,
        "2P": res_2P
    }

    # ----------- 防过拟合（关键）-----------
    if (peaks_P >= 4) and (peaks_2P >= 4):
        print("Too many peaks (likely overfitting), fallback to P")
        best_type = "P"

    else:

        # ----------- 防假 2P -----------
        if best_type == "2P":

            if (
                peak_map["2P"] < 2          # 没有双峰
                or cov_map["2P"] < 0.5      # coverage 太差
                or res_map["2P"] > res_map["P"] * 1.2   # 没明显更好
            ):
                best_type = "P"

    def double_peak_probability(
        peaks_2P,
        harm_2P,
        res_P,
        res_2P,
        cov_2P
    ):
        """
        返回：P(double peak)
        """

        # =========================
        # 1️⃣ 峰数（最强信号）
        # =========================
        if peaks_2P >= 2:
            peak_score = 1.0
        elif peaks_2P == 1:
            peak_score = 0.2
        else:
            peak_score = -1.2

        # =========================
        # 2️⃣ harmonic（双峰关键）
        # =========================
        # 单峰 ~0，双峰明显>0
        harm_score = np.tanh(3.5 * (harm_2P - 0.25))

        # =========================
        # 3️⃣ χ² 改进（最物理）
        # =========================
        ratio = res_P / (res_2P + 1e-8)

        # >1 → 支持 2P
        chi2_score = np.tanh(2.5 * (ratio - 1))

        # =========================
        # 4️⃣ coverage（防假解）
        # =========================
        cov_score = np.tanh(4.0 * (cov_2P - 0.5))

        # =========================
        # 组合（权重很关键）
        # =========================
        z = (
            2.8 * peak_score +     # ⭐ 最重要
            1.8 * harm_score +
            2.2 * chi2_score +
            1.2 * cov_score
        )

        prob = 1 / (1 + np.exp(-z))

        return prob

    p_double = double_peak_probability(
        peaks_2P,
        harm_2P,
        res_P,
        res_2P,
        cov_2P
    )

    print(f"Double peak probability = {p_double:.3f}")

    if p_double > 0.75:
        best_type = "2P"

    elif p_double < 0.35:
        best_type = "P"

    else:
        # 模糊区：用 BIC 兜底
        best_type = "2P" if bic_2P < bic_P else "P"


    # =================================
    # 最终结果
    # =================================

    best_period = factor_map[best_type] * period

    print(f"Final Best period: {best_period:.4f} h")
    print(f"Model: {best_type}, ΔBIC={delta_bic:.2f}")

    # 是否双峰
    is_double = peak_map[best_type] >= 2

    print(f"Double peak: {is_double}")

    amp_map = {
        "P": amp_P,
        "2P": amp_2P
    }

    amp = amp_map[best_type]


    # =================================
    # 作图函数
    # =================================

    def draw_panel(ax, phase, per, coeff, p0, m0, mask, suffix="",err=""):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        phase_removed = p0[~mask]
        mag_removed = m0[~mask]

        for c in cycles:

            mask_cycle = cycle_id == c
            color = cycle_map[c]

            # ⭐ 正常点
            good = mask_cycle & mask

            # ⭐ outlier
            bad = mask_cycle & (~mask)

            if mag_err is not None:

                # 正常数据
                ax.errorbar(
                    phase[good],
                    mag[good],
                    yerr=mag_err[good],
                    fmt=".",
                    ms=4,
                    color=color,
                    alpha=0.8
                )

                # ⭐ outlier 误差棒（灰色）
                ax.errorbar(
                    phase[bad],
                    mag[bad],
                    yerr=mag_err[bad],
                    fmt=".",
                    ms=4,
                    color="gray",
                    alpha=0.4
                )

            else:

                ax.scatter(
                    phase[good],
                    mag[good],
                    s=10,
                    color=color
                )

                ax.scatter(
                    phase[bad],
                    mag[bad],
                    s=10,
                    color="gray",
                    alpha=0.4
                )

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff,grid)

        ax.plot(grid,model,color="black",lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_title(f"{suffix} {per:.3f} {err}")


    # =================================
    # 清理后的作图函数
    # =================================

    def draw_panel_clean(ax, phase, per, coeff, p0, m0, mask, suffix="",err=""):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        for c in cycles:

            mask_cycle = cycle_id == c
            color = cycle_map[c]

            # 只保留非 outlier 点（mask=False）
            mask_cycle = mask_cycle & (mask)

            if mag_err is not None:

                ax.errorbar(
                    phase[mask_cycle],
                    mag[mask_cycle],
                    yerr=mag_err[mask_cycle],
                    fmt=".",
                    ms=4,
                    color=color,
                    alpha=0.8
                )

            else:

                ax.scatter(
                    phase[mask_cycle],
                    mag[mask_cycle],
                    s=10,
                    color=color
                )

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff,grid)

        ax.plot(grid,model,color="black",lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_title(f"{suffix} {per:.3f} {err} h")


    # =================================
    # 三联图
    # =================================

    fig, axes = plt.subplots(1,2, figsize=(14,4))

    draw_panel(axes[0], phase_P, period, coeff_P, p_P0, m_P0, mask_P)
    draw_panel(axes[1], phase_2P, 2*period, coeff_2P, p_2P0, m_2P0, mask_2P)

    axes[0].set_ylabel("Magnitude")

    order_map = {
        "P": k_P,
        "2P": k_2P
    }

    order_fixed = order_map[best_type]
    print(f"Refining period with order={order_fixed} fit...")

    best_period_refined, err_low, err_high, *_ = plot_chi2_period_scan(
        time,
        mag,
        mag_err,
        best_period,
        order_fixed=order_fixed,
        save_path=save_path.parent / f"{save_path.stem}_period_error_scan.png"
    )

    print(f"Refined period: {best_period_refined:.4f} h, error: -{err_low:.3f} +{err_high:.3f} h")

    fig.suptitle(
        f"{title} | Best={best_type} | Δmag={amp:.3f} | Period={best_period:.3f} h | MPC_period={MPC_period} | MPC_U={MPC_U} | MPC_H={MPC_H}",
        fontsize=12
    )

    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()

    # =========================
    # ⭐ 用 best_period_refined 重新拟合（必须有）
    # =========================

    P_best_day = best_period_refined / 24.0
    phase_best_refined = (time % P_best_day) / P_best_day

    coeff_best_refined, _, p0_best_refined, m0_best_refined, p1_best_refined, m1_best_refined, mask_best_refined = fourier_fit(
        phase_best_refined,
        mag,
        mag_err,
        order=order_fixed,
        max_iter=5
    )

    fig, ax = plt.subplots(figsize=(5,4))

    draw_panel(
        ax,
        phase_best_refined,
        best_period_refined,
        coeff_best_refined,
        p0_best_refined,
        m0_best_refined,
        mask_best_refined,
        suffix="Refined"
    )

    ax.set_ylabel("Magnitude")

    ax.set_title(
        f"{title}\n Best_refined_period: {best_period_refined:.4f} - {err_low:.3f} + {err_high:.3f} h"
    )

    save_i = save_path.parent / f"{save_path.stem}_refined_{save_path.suffix}"

    plt.tight_layout()

    plt.savefig(save_i, dpi=300)

    plt.close()

    #================================
    # 清理后refined单独图
    #================================

    fig, ax = plt.subplots(figsize=(5,4))

    draw_panel_clean(
        ax,
        phase_best_refined,
        best_period_refined,
        coeff_best_refined,
        p0_best_refined,
        m0_best_refined,
        mask_best_refined
    )

    ax.set_ylabel("Magnitude")

    ax.set_title(
        f"{title}\n Best_refined_period: {best_period_refined:.4f} - {err_low:.3f} + {err_high:.3f} h"
    )

    save_i = save_path.parent / f"{save_path.stem}_refined_cleaned_{save_path.suffix}"

    plt.tight_layout()

    plt.savefig(save_i, dpi=300)

    plt.close()


    # =================================
    # 单独输出所有周期图
    # =================================

    period_map = {
        "P": (phase_P, period, coeff_P, p_P0, m_P0, mask_P),
        "2P": (phase_2P, 2*period, coeff_2P, p_2P0, m_2P0, mask_2P)
    }

    for label, (phase_i, per_i, coeff_i, p0_i, m0_i, mask_i) in period_map.items():

        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel(
            ax,
            phase_i,
            per_i,
            coeff_i,
            p0_i,
            m0_i,
            mask_i
        )

        ax.set_ylabel("Magnitude")

        ax.set_title(
            f"{title}\n{label} = {per_i:.4f} ±{err_low:.3f}/{err_high:.3f} h"
        )

        save_i = save_path.parent / f"{save_path.stem}_{label}{save_path.suffix}"

        plt.tight_layout()

        plt.savefig(save_i, dpi=300)

        plt.close()

        #================================
        # 清理后单独图
        #================================

        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel_clean(
            ax,
            phase_i,
            per_i,
            coeff_i,
            p0_i,
            m0_i,
            mask_i
        )

        ax.set_ylabel("Magnitude")

        ax.set_title(
            f"{title}\n{label} = {per_i:.4f} h"
        )

        save_i = save_path.parent / f"{save_path.stem}_{label}{save_path.suffix}".replace(".png", "_clean.png")

        plt.tight_layout()

        plt.savefig(save_i, dpi=300)

        plt.close()


        # =================================
        # best周期图
        # =================================

        best_phase_map = {
            "P": phase_P,
            "2P": phase_2P
        }

        best_coeff_map = {
            "P": (coeff_P, p_P0, m_P0, mask_P),
            "2P": (coeff_2P, p_2P0, m_2P0, mask_2P)
        }

        best_phase = best_phase_map[best_type]

        coeff_best, p0_best, m0_best, mask_best = best_coeff_map[best_type]


        fig, ax = plt.subplots(figsize=(5,4))

        draw_panel(
            ax,
            best_phase,
            best_period,
            coeff_best,
            p0_best,
            m0_best,
            mask_best
        )

        ax.set_ylabel("Magnitude")

        ax.set_title(
            f"{title}\nBEST = {best_period:.4f} ±{err_low:.3f}/{err_high:.3f} h"
        )

        best_path = save_path.parent / f"{save_path.stem}_best{save_path.suffix}"

        plt.tight_layout()

        plt.savefig(best_path, dpi=300)

        plt.close()

    # =================================
    #

    return best_period_refined, err_low, err_high


def phase_fold_and_plot_for_multi_nights(time, mag, period, MPC_period, MPC_U, MPC_H, save_path, title, mag_err=None):

    time = np.array(time)
    mag = np.array(mag)

    if mag_err is not None:
        mag_err = np.array(mag_err)

    # ---------------------------------
    # 自动分夜
    # ---------------------------------

    night_id = np.floor(time)
    unique_nights = np.unique(night_id)

    colors = plt.cm.tab10(np.linspace(0,1,len(unique_nights)))
    night_map = {n:c for n,c in zip(unique_nights, colors)}

    # ---------------------------------
    # 计算周期
    # ---------------------------------

    P = period / 24
    P2 = (2 * period) / 24
    P_half = (0.5 * period) / 24

    phase_P = (time % P) / P
    phase_2P = (time % P2) / P2
    phase_half = (time % P_half) / P_half

    # ---------------------------------
    # Weighted Fourier 拟合
    # ---------------------------------

    def fourier_fit(phase, mag, mag_err=None, order=4):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            w = 1.0 / (mag_err**2)
        else:
            w = np.ones_like(mag)

        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        W = np.sqrt(w)

        Xw = X * W[:, None]
        yw = mag * W

        coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

        model = X @ coeff

        residual = np.sqrt(np.mean(((mag - model)/np.sqrt(w))**2))

        return coeff, residual

    # ---------------------------------
    # Fourier 曲线生成
    # ---------------------------------

    def fourier_curve(coeff, phase_grid, order=4):

        X = [np.ones_like(phase_grid)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase_grid))
            X.append(np.sin(2*np.pi*k*phase_grid))

        X = np.vstack(X).T

        return X @ coeff

    # ---------------------------------
    # Fourier residual 判断最佳周期
    # ---------------------------------

    def phase_overlap_score(phase, time, period, bins=20):

        P_day = period / 24

        cycle_id = np.floor(time / P_day)

        edges = np.linspace(0,1,bins+1)

        score = 0

        for i in range(bins):

            mask = (phase >= edges[i]) & (phase < edges[i+1])

            if np.sum(mask) >= 2:

                cycles = np.unique(cycle_id[mask])

                if len(cycles) >= 2:
                    score += 1

        return score

    _, res_half = fourier_fit(phase_half, mag, mag_err)
    _, res_P = fourier_fit(phase_P, mag, mag_err)
    _, res_2P = fourier_fit(phase_2P, mag, mag_err)

    score_half = phase_overlap_score(phase_half, time, 0.5*period)
    score_P = phase_overlap_score(phase_P, time, period)
    score_2P = phase_overlap_score(phase_2P, time, 2*period)

    # amplitude from Fourier model
    def calc_amp(phase):

        coeff, _ = fourier_fit(phase, mag, mag_err)

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid)

        return np.percentile(model,95) - np.percentile(model,5)

    amp_half = calc_amp(phase_half)
    amp_P = calc_amp(phase_P)
    amp_2P = calc_amp(phase_2P)

    res_all = np.array([res_half, res_P, res_2P])
    res_norm = res_all / (res_all.max() + 1e-8)

    overlap_all = np.array([score_half, score_P, score_2P])
    overlap_norm = overlap_all / (overlap_all.max() + 1e-8)

    amp_all = np.array([amp_half, amp_P, amp_2P])
    amp_norm = amp_all / (amp_all.max() + 1e-8)

    w1 = 0.5
    w2 = 0.3
    w3 = 0.2

    scores = {}

    types = ["0.5P","P","2P"]

    for i,t in enumerate(types):

        scores[t] = (
            w1 * overlap_norm[i]
            - w2 * res_norm[i]
            + w3 * amp_norm[i]
        )

    best_type = max(scores, key=scores.get)

    factor_map = {
        "0.5P": 0.5,
        "P": 1.0,
        "2P": 2.0
    }

    best_period = factor_map[best_type] * period

    amp_map = {
        "0.5P": amp_half,
        "P": amp_P,
        "2P": amp_2P
    }

    amp = amp_map[best_type]

    # ---------------------------------
    # 作图函数（这里是唯一增强部分）
    # ---------------------------------

    def draw_panel(ax, phase, per):

        P_day = per / 24

        # -------- 单夜保持原逻辑 --------
        if len(unique_nights) == 1:

            cycle_id = np.floor(time / P_day)

            cycles = np.unique(cycle_id)

            colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

            cycle_map = {c:col for c,col in zip(cycles,colors)}

            for c in cycles:

                mask = cycle_id == c
                color = cycle_map[c]

                if mag_err is not None:

                    ax.errorbar(
                        phase[mask],
                        mag[mask],
                        yerr=mag_err[mask],
                        fmt=".",
                        ms=4,
                        color=color,
                        alpha=0.8
                    )

                else:

                    ax.scatter(
                        phase[mask],
                        mag[mask],
                        s=10,
                        color=color
                    )

        # -------- 多夜叠加 --------
        else:

            print("multi")

            for n in unique_nights:

                mask = night_id == n
                color = night_map[n]

                t_n = time[mask]
                m_n = mag[mask]

                if mag_err is not None:
                    e_n = mag_err[mask]

                phase_n = (t_n % P_day) / P_day

                if mag_err is not None:

                    ax.errorbar(
                        phase_n,
                        m_n,
                        yerr=e_n,
                        fmt=".",
                        ms=4,
                        color=color,
                        alpha=0.8,
                        label=f"Night {int(n)}"
                    )

                else:

                    ax.scatter(
                        phase_n,
                        m_n,
                        s=10,
                        color=color,
                        label=f"Night {int(n)}"
                    )

        coeff, _ = fourier_fit(phase, mag, mag_err)

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid)

        ax.plot(grid, model, color="black", lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_title(f"{per:.3f} h")

        if len(unique_nights) > 1:
            ax.legend(fontsize=7)

    # ---------------------------------
    # 三联图
    # ---------------------------------

    fig, axes = plt.subplots(1,3, figsize=(14,4))

    panels = [
        ("0.5P", phase_half, 0.5*period),
        ("P", phase_P, period),
        ("2P", phase_2P, 2*period)
    ]

    for ax, (_, phase, per) in zip(axes, panels):

        draw_panel(ax, phase, per)

    axes[0].set_ylabel("Magnitude")

    fig.suptitle(
        f"{title} | Best={best_type} | Δmag={amp:.3f} | MPC_period={MPC_period} h | MPC_U={MPC_U} | MPC_H={MPC_H}",
        fontsize=12
    )

    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()

    return best_period

def phase_fold_and_plot_ori(time, mag, period, MPC_period, MPC_U, MPC_H, save_path, title, mag_err=None):

    time = np.array(time)
    mag = np.array(mag)

    if mag_err is not None:
        mag_err = np.array(mag_err)

    # ---------------------------------
    # 自动分夜
    # ---------------------------------

    night_id = np.floor(time)
    unique_nights = np.unique(night_id)

    colors = plt.cm.tab10(np.linspace(0,1,len(unique_nights)))
    night_map = {n:c for n,c in zip(unique_nights, colors)}

    # ---------------------------------
    # 计算周期
    # ---------------------------------

    P = period / 24
    P2 = (2 * period) / 24
    P_half = (0.5 * period) / 24

    phase_P = (time % P) / P
    phase_2P = (time % P2) / P2
    phase_half = (time % P_half) / P_half

    # ---------------------------------
    # Weighted Fourier 拟合
    # ---------------------------------

    def fourier_fit(phase, mag, mag_err=None, order=4):

        phase = np.array(phase)
        mag = np.array(mag)

        if mag_err is not None:
            mag_err = np.array(mag_err)
            w = 1.0 / (mag_err**2)
        else:
            w = np.ones_like(mag)

        # 设计矩阵

        X = [np.ones_like(phase)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase))
            X.append(np.sin(2*np.pi*k*phase))

        X = np.vstack(X).T

        # 加权最小二乘

        W = np.sqrt(w)

        Xw = X * W[:, None]
        yw = mag * W

        coeff, *_ = np.linalg.lstsq(Xw, yw, rcond=None)

        model = X @ coeff

        # weighted residual

        residual = np.sqrt(np.mean(((mag - model)/np.sqrt(w))**2))

        return coeff, residual

    # ---------------------------------
    # Fourier 曲线生成
    # ---------------------------------

    def fourier_curve(coeff, phase_grid, order=4):

        X = [np.ones_like(phase_grid)]

        for k in range(1, order+1):

            X.append(np.cos(2*np.pi*k*phase_grid))
            X.append(np.sin(2*np.pi*k*phase_grid))

        X = np.vstack(X).T

        return X @ coeff

    # ---------------------------------
    # Fourier residual 判断最佳周期
    # ---------------------------------

    def phase_overlap_score(phase, time, period, bins=20):

        P_day = period / 24

        cycle_id = np.floor(time / P_day)

        edges = np.linspace(0,1,bins+1)

        score = 0

        for i in range(bins):

            mask = (phase >= edges[i]) & (phase < edges[i+1])

            if np.sum(mask) >= 2:

                # 检查是否来自不同 cycle
                cycles = np.unique(cycle_id[mask])

                if len(cycles) >= 2:
                    score += 1

        return score

    _, res_half = fourier_fit(phase_half, mag, mag_err)
    _, res_P = fourier_fit(phase_P, mag, mag_err)
    _, res_2P = fourier_fit(phase_2P, mag, mag_err)

    score_half = phase_overlap_score(phase_half, time, 0.5*period)
    score_P = phase_overlap_score(phase_P, time, period)
    score_2P = phase_overlap_score(phase_2P, time, 2*period)

    candidate = {
        "0.5P": (res_half, score_half),
        "P": (res_P, score_P),
        "2P": (res_2P, score_2P)
    }

    # 先筛选 overlap 好的周期
    valid = {k:v for k,v in candidate.items() if v[1] >= 5}

    if len(valid) > 0:
        best_type = min(valid, key=lambda k: valid[k][0])
    else:
        best_type = min(candidate, key=lambda k: candidate[k][0])

    factor_map = {
        "0.5P": 0.5,
        "P": 1.0,
        "2P": 2.0}

    best_period = factor_map[best_type] * period

    # ---------------------------------
    # 振幅测量
    # ---------------------------------

    amp = np.percentile(mag,95) - np.percentile(mag,5)

    # ---------------------------------
    # 作图函数
    # ---------------------------------

    def draw_panel(ax, phase, per):

        P_day = per / 24

        cycle_id = np.floor(time / P_day)

        cycles = np.unique(cycle_id)

        colors = plt.cm.tab10(np.linspace(0,1,len(cycles)))

        cycle_map = {c:col for c,col in zip(cycles,colors)}

        for c in cycles:

            mask = cycle_id == c
            color = cycle_map[c]

            if mag_err is not None:

                ax.errorbar(
                    phase[mask],
                    mag[mask],
                    yerr=mag_err[mask],
                    fmt=".",
                    ms=4,
                    color=color,
                    alpha=0.8
                )

            else:

                ax.scatter(
                    phase[mask],
                    mag[mask],
                    s=10,
                    color=color
                )

        # Fourier 拟合曲线

        coeff, _ = fourier_fit(phase, mag, mag_err)

        grid = np.linspace(0,1,500)

        model = fourier_curve(coeff, grid)

        ax.plot(grid, model, color="black", lw=2)

        ax.invert_yaxis()

        ax.set_xlim(0,1)

        ax.set_xlabel("Phase")

        ax.set_title(f"{per:.3f} h")

    # ---------------------------------
    # 三联图
    # ---------------------------------

    fig, axes = plt.subplots(1,3, figsize=(14,4))

    panels = [
        ("0.5P", phase_half, 0.5*period),
        ("P", phase_P, period),
        ("2P", phase_2P, 2*period)
    ]

    for ax, (_, phase, per) in zip(axes, panels):

        draw_panel(ax, phase, per)

    axes[0].set_ylabel("Magnitude")

    fig.suptitle(
        f"{title} | Best={best_type} | Δmag={amp:.3f} | MPC_period={MPC_period} h | MPC_U={MPC_U} | MPC_H={MPC_H}",
        fontsize=12
    )

    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    plt.close()

    # ---------------------------------
    # 单独图
    # ---------------------------------

    save_path = Path(save_path)
    base = save_path.stem
    folder = save_path.parent

    for label, phase, per in panels:

        fig, ax = plt.subplots(figsize=(6,4))

        draw_panel(ax, phase, per)

        ax.set_ylabel("Magnitude")

        plt.title(f"{title} | {label}={per:.3f} h")

        plt.tight_layout()

        plt.savefig(folder / f"{base}_{label}.png", dpi=300)

        plt.close()

    # ---------------------------------
    # MPC period phase plot (额外)
    # ---------------------------------

    if MPC_period is not None and not pd.isna(MPC_period) and MPC_period < 10:

        Pm = MPC_period / 24
        Pm2 = (2 * MPC_period) / 24
        Pm_half = (0.5 * MPC_period) / 24

        phase_mpc = (time % Pm) / Pm
        phase_mpc2 = (time % Pm2) / Pm2
        phase_mpc_half = (time % Pm_half) / Pm_half

        mpc_panels = [
            ("MPC_0.5P", phase_mpc_half, 0.5 * MPC_period),
            ("MPC_P", phase_mpc, MPC_period),
            ("MPC_2P", phase_mpc2, 2 * MPC_period)
        ]

        # ---------------------------------
        # MPC 三联图
        # ---------------------------------

        fig, axes = plt.subplots(1,3, figsize=(14,4))

        for ax, (label, phase, per) in zip(axes, mpc_panels):

            draw_panel(ax, phase, per)

        axes[0].set_ylabel("Magnitude")

        fig.suptitle(
            f"{title} | MPC_period={MPC_period:.3f} h | MPC_U={MPC_U} | MPC_H={MPC_H}",
            fontsize=12
        )

        plt.tight_layout()

        plt.savefig(folder / f"{base}_MPC_triplet.png", dpi=300)

        plt.close()

        # ---------------------------------
        # MPC 单独图
        # ---------------------------------

        for label, phase, per in mpc_panels:

            fig, ax = plt.subplots(figsize=(6,4))

            draw_panel(ax, phase, per)

            ax.set_ylabel("Magnitude")

            plt.title(f"{title} | {label}={per:.3f} h")

            plt.tight_layout()

            plt.savefig(folder / f"{base}_{label}.png", dpi=300)

            plt.close()


    return best_period

def update_log_ori_2(log_path, df_new):

    log_file = Path(log_path)

    df_new["number"] = df_new["number"].astype(str)
    df_new["date"] = df_new["date"].astype(str)

    if log_file.exists():

        old_df = pd.read_csv(log_file, sep="\t")

        old_df["number"] = old_df["number"].astype(str)
        old_df["date"] = old_df["date"].astype(str)

        # 删除旧记录
        old_df = old_df.merge(
            df_new[["number", "date"]],
            on=["number", "date"],
            how="left",
            indicator=True
        )

        old_df = old_df[old_df["_merge"] == "left_only"].drop(columns="_merge")

        df_total = pd.concat([old_df, df_new], ignore_index=True)

    else:
        df_total = df_new.copy()

    # ⭐ 最终去重
    df_total = df_total.drop_duplicates(subset=["number", "date"])

    df_total = df_total.sort_values(["number", "date"]).reset_index(drop=True)

    df_total.to_csv(
        log_path,
        sep="\t",
        index=False,
        mode="w",
        header=True,
        na_rep="NaN"
    )


import os
import fcntl
import tempfile



def update_log(log_path, df_new):

    log_file = Path(log_path)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # 使用独立锁文件，不能直接锁日志文件
    # 因为后面 os.replace 会替换日志文件 inode
    lock_file = Path(str(log_file) + ".lock")

    # 避免修改调用者传入的 DataFrame
    df_new = df_new.copy()

    df_new["number"] = df_new["number"].astype(str)
    df_new["date"] = df_new["date"].astype(str)

    # ==========================================
    # 获取独占文件锁
    # ==========================================

    with open(lock_file, "a+") as lock:

        # 阻塞等待，直到其他 Worker 释放锁
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)

        temp_path = None

        try:

            # ==========================================
            # 读取旧日志
            # ==========================================

            if log_file.exists():

                old_df = pd.read_csv(
                    log_file,
                    sep="\t",
                    dtype={"number": str, "date": str}
                )

                old_df["number"] = old_df["number"].astype(str)
                old_df["date"] = old_df["date"].astype(str)

                # 删除旧记录
                old_df = old_df.merge(
                    df_new[["number", "date"]],
                    on=["number", "date"],
                    how="left",
                    indicator=True
                )

                old_df = old_df[
                    old_df["_merge"] == "left_only"
                ].drop(columns="_merge")

                df_total = pd.concat(
                    [old_df, df_new],
                    ignore_index=True
                )

            else:
                df_total = df_new.copy()

            # ==========================================
            # 最终去重
            # ==========================================

            df_total = df_total.drop_duplicates(
                subset=["number", "date"]
            )

            df_total = df_total.sort_values(
                ["number", "date"]
            ).reset_index(drop=True)

            # ==========================================
            # 先写入同目录临时文件
            # ==========================================

            fd, temp_path = tempfile.mkstemp(
                prefix=f".{log_file.name}.",
                suffix=".tmp",
                dir=str(log_file.parent)
            )

            with os.fdopen(fd, "w", encoding="utf-8") as f:

                df_total.to_csv(
                    f,
                    sep="\t",
                    index=False,
                    header=True,
                    na_rep="NaN"
                )

                f.flush()
                os.fsync(f.fileno())

            # ==========================================
            # 原子替换正式日志
            # ==========================================

            os.replace(temp_path, log_file)
            temp_path = None

        finally:

            # 清理残留临时文件
            if temp_path is not None:
                try:
                    os.unlink(temp_path)
                except FileNotFoundError:
                    pass

            # 释放文件锁
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def update_log_ori(log_path, df_new):

    log_file = Path(log_path)

    # 类型统一
    df_new["number"] = df_new["number"].astype(str)
    df_new["date"] = df_new["date"].astype(str)

    if log_file.exists():

        old_df = pd.read_csv(log_file, sep="\t")

        old_df["number"] = old_df["number"].astype(str)
        old_df["date"] = old_df["date"].astype(str)

        # 删除旧记录
        old_df = old_df.merge(
            df_new[["number", "date"]],
            on=["number", "date"],
            how="left",
            indicator=True
        )

        old_df = old_df[old_df["_merge"] == "left_only"].drop(columns="_merge")

        df_total = pd.concat([old_df, df_new], ignore_index=True)

    else:
        df_total = df_new.copy()

    df_total = df_total.sort_values(["number", "date"]).reset_index(drop=True)

    df_total.to_csv(
        log_path,
        sep="\t",
        index=False,
        mode="w",
        header=True,
        na_rep="NaN"
    )

def main(result_folder):
    import pandas as pd
    result_folder = Path(result_folder)
    for csv_file in result_folder.glob("*_correction_result_Aper.csv"):
        df = pd.read_csv(csv_file)
        relative_epoch = df['relative_epoch']
        H = df['H_aperture']
        name = df['name'].iloc[0]

        # LS分析
        ls_result = Period_analysis_LS(relative_epoch, H)

        # PDM分析
        pdm_result = Period_analysis_PDM(relative_epoch, H)

        # FFT分析
        fft_result = Period_analysis_FFT(relative_epoch, H)

        # 保存图像
        prefix = str(csv_file.with_suffix('').name)
        save_period_analysis_sci(ls_result=ls_result, pdm_result=pdm_result,
                                 fft_result=fft_result, prefix=prefix,
                                 save_path=result_folder,name=name)
        
    for csv_file in result_folder.glob("*_correction_result_PSF.csv"):
        df = pd.read_csv(csv_file)
        relative_epoch = df['relative_epoch']
        H = df['H_PSF']
        name = df['name'].iloc[0]

        # LS分析
        ls_result = Period_analysis_LS(relative_epoch, H)

        # PDM分析
        pdm_result = Period_analysis_PDM(relative_epoch, H)

        # FFT分析
        fft_result = Period_analysis_FFT(relative_epoch, H)

        # 保存图像
        prefix = str(csv_file.with_suffix('').name)
        save_period_analysis_sci(ls_result=ls_result, pdm_result=pdm_result,
                                 fft_result=fft_result, prefix=prefix,
                                 save_path=result_folder,name=name)
        
def period_analysis_main(number,base_folder = "/mnt/nfs2/TMTS-asteroids/sfft_test/diff", log_path = log_period):
    import pandas as pd
    result_folder = Path(base_folder)/str(number)
    result_folder = Path(result_folder)
    df_total = pd.DataFrame()
    df1 = pd.DataFrame()
    df2 = pd.DataFrame()
    for csv_file in result_folder.glob("*recovered_cleaned.dat"):
        df = pd.read_csv(csv_file, sep="\t", engine="python")
        if 'relative_jd_emit' in df.columns:
            relative_epoch = df['relative_jd_emit']
        else:
            relative_epoch = df['JD_emit'] - df['JD_emit'].min()
        H = df['mag']

        # LS分析
        ls_result = Period_analysis_LS_2(relative_epoch, H)

        # PDM分析
        pdm_result = Period_analysis_PDM(relative_epoch, H)

        # FFT分析
        fft_result = Period_analysis_FFT_2(relative_epoch, H)

        # 保存图像
        date = csv_file.stem.split('_')[0]
        prefix = f"{date}_cleaned" 
        result = save_period_analysis_sci(ls_result=ls_result, pdm_result=pdm_result,
                                 fft_result=fft_result, prefix=prefix,
                                 save_path=result_folder,name=number)
        df1 = pd.concat([df1, result], axis=0)
        
    for csv_file in result_folder.glob("*recovered.dat"):
        df = pd.read_csv(csv_file, sep="\t", engine="python")
        if 'relative_jd_emit' in df.columns:
            relative_epoch = df['relative_jd_emit']
        else:
            relative_epoch = df['JD_emit'] - df['JD_emit'].min()
        H = df['mag']

        # LS分析
        ls_result = Period_analysis_LS_2(relative_epoch, H)

        # PDM分析
        pdm_result = Period_analysis_PDM(relative_epoch, H)

        # FFT分析
        fft_result = Period_analysis_FFT_2(relative_epoch, H)

        # 保存图像
        date = csv_file.stem.split('_')[0]
        prefix = f"{date}_recovered"
        result = save_period_analysis_sci(ls_result=ls_result, pdm_result=pdm_result,
                                 fft_result=fft_result, prefix=prefix,
                                 save_path=result_folder,name=number)
        df2 = pd.concat([df2, result], axis=0)

    print(df1.head())
    print(df2.head())

    df_total = pd.merge(
        df1,
        df2,
        on=["number", "date"],
        how="outer",
        suffixes=("_cleaned", "_recovered")
    )

    print(df_total.head())
        
    df_total[["MPC_period", "MPC_U"]] = df_total["number"].apply(
    lambda n: pd.Series(query_period_by_number(n))
    )

    # 排列列顺序
    ordered_cols = [
        "number", "date",

        "LS_period_hours_cleaned", "LS_double_period_hours_cleaned",
        "LS_period_hours_recovered", "LS_double_period_hours_recovered",

        "PDM_best_period_hours_cleaned", "PDM_double_period_hours_cleaned",
        "PDM_best_period_hours_recovered", "PDM_double_period_hours_recovered",

        "FFT_best_period_hours_cleaned", "FFT_double_period_hours_cleaned",
        "FFT_best_period_hours_recovered", "FFT_double_period_hours_recovered",

        "MPC_period", "MPC_U"
    ]

    df_total = df_total[[c for c in ordered_cols if c in df_total.columns]]

    # 排序
    df_total = df_total.sort_values(by=["number", "date"]).reset_index(drop=True)

    df_total.to_csv(
    log_path,
    sep="\t",
    index=False,
    mode="a",
    header=not log_period.exists(),
    na_rep="NaN")


def period_analysis_main_2(
        number,
        base_folder="/mnt/nfs2/TMTS-asteroids/sfft_test/valid"):
    
    base_folder = Path(base_folder)

    folder_name = base_folder.name

    log_path = LOG_FOLDER / f"period_{folder_name}_2_2P_ONLY.txt"

    result_folder = Path(base_folder) / str(number)

    if not result_folder.exists():
        print(f"❌ 目录不存在: {result_folder}")
        return

    results_cleaned = []
    results_recovered = []

    # ===============================
    # 周期分析函数
    # ===============================
    def run_period_analysis(csv_file, mode):

        try:

            df = pd.read_csv(csv_file, sep="\t")

            if len(df) < 60:
                print(f"⚠️ 数据太少: {csv_file.name}")
                return None

            if "relative_jd_emit" in df.columns:
                relative_epoch = pd.to_numeric(df["relative_jd_emit"], errors="coerce")
            else:
                jd_emit = pd.to_numeric(df["JD_emit"], errors="coerce")
                relative_epoch = jd_emit - jd_emit.min()

            H = pd.to_numeric(df["mag"], errors="coerce")

            mask = relative_epoch.notna() & H.notna()
            relative_epoch = relative_epoch[mask]
            H = H[mask]

            if len(relative_epoch) < 60:
                print(f"⚠️ 有效数据太少: {csv_file.name}")
                return None

            # ---------- 周期分析 ----------
            ls_result = Period_analysis_LS_2(relative_epoch, H)
            pdm_result = Period_analysis_PDM(relative_epoch, H)
            fft_result = Period_analysis_FFT_2(relative_epoch, H)

            date = csv_file.stem.split("_")[0]

            result = save_period_analysis_sci(
                ls_result=ls_result,
                pdm_result=pdm_result,
                fft_result=fft_result,
                prefix=f"{date}_{mode}",
                save_path=result_folder,
                name=number
            )

            result = result.add_suffix(f"_{mode}")

            result = result.rename(columns={
                f"number_{mode}": "number",
                f"date_{mode}": "date"
            })

            return result

        except Exception as e:

            print(f"❌ {mode} 失败: {csv_file.name} | {e}")
            return None

    # ===============================
    # cleaned
    # ===============================
    for csv_file in result_folder.glob("*_cleaned.dat"):

        res = run_period_analysis(csv_file, "cleaned")

        if res is not None:
            results_cleaned.append(res)

    # ===============================
    # recovered
    # ===============================
    for csv_file in result_folder.glob("*_recovered.dat"):

        res = run_period_analysis(csv_file, "recovered")

        if res is not None:
            results_recovered.append(res)

    df1 = pd.concat(results_cleaned, ignore_index=True) if results_cleaned else pd.DataFrame()
    df2 = pd.concat(results_recovered, ignore_index=True) if results_recovered else pd.DataFrame()

    # ===============================
    # 合并
    # ===============================
    if df1.empty and df2.empty:
        print("⚠️ 没有周期分析结果")
        return

    elif df1.empty:
        df_total = df2

    elif df2.empty:
        df_total = df1

    else:

        df_total = pd.merge(
            df1,
            df2,
            on=["number", "date"],
            how="outer"
        )

    # ===============================
    # MPC 周期
    # ===============================
    df_total[["MPC_period", "MPC_U", "MPC_H"]] = df_total["number"].apply(
        lambda n: pd.Series(query_period_by_number_H(n))
    )

    # ===============================
    # best period
    # ===============================
    df_total["best_period"] = df_total.apply(choose_best_period, axis=1)

    # ===============================
    # 列排序
    # ===============================
    ordered_cols = [

        "number", "date", "best_period","_after_check","best_period_low_err_after_check","best_period_high_err_after_check",

        "LS_period_hours_cleaned",
        "LS_double_period_hours_cleaned",
        "LS_period_hours_recovered",
        "LS_double_period_hours_recovered",

        "PDM_best_period_hours_cleaned",
        "PDM_double_period_hours_cleaned",
        "PDM_best_period_hours_recovered",
        "PDM_double_period_hours_recovered",

        "FFT_best_period_hours_cleaned",
        "FFT_double_period_hours_cleaned",
        "FFT_best_period_hours_recovered",
        "FFT_double_period_hours_recovered",

        "MPC_period", "MPC_U", "MPC_H"
    ]

    df_total = df_total[[c for c in ordered_cols if c in df_total.columns]]
    df_total = df_total.sort_values(["number", "date"]).reset_index(drop=True)

    df_total["number"] = df_total["number"].astype(float).astype(int).astype(str)
    df_total["date"] = df_total["date"].astype(int).astype(str)

    print(df_total.head())

    # ===============================
    # Phase folding
    # ===============================
    phase_folder = result_folder / "period_analysis"
    phase_folder.mkdir(exist_ok=True)

    if phase_folder.exists():
        print(f"{phase_folder} exists")

    for _, row in df_total.iterrows():

        best_period = row.get("best_period")

        print(f"Processing {row['number']} | {row['date']} | Best Period: {best_period} h")

        MPC_period = row.get("MPC_period")

        MPC_U = row.get("MPC_U")

        MPC_H = row.get("MPC_H")

        print(f"Processing {row['number']} | {row['date']} | Best Period: {best_period} h | MPC Period: {MPC_period} h | MPC U: {MPC_U} | MPC H: {MPC_H}")

        if pd.isna(best_period):
            continue

        number = row["number"]
        date = row["date"]

        # 优先 cleaned
        files = list(result_folder.glob(f"{date}*_cleaned.dat"))

        if not files:
            files = list(result_folder.glob(f"{date}*_recovered.dat"))

        if not files:
            continue

        df = pd.read_csv(files[0], sep="\t")

        if "relative_jd_emit" in df.columns:
            time = df["relative_jd_emit"]
        else:
            time = df["JD_emit"] - df["JD_emit"].min()

        mag = df["mag"]

        mag_err = None
        if "mag_err" in df.columns:
            mag_err = df["mag_err"]

        if best_period is None or pd.isna(best_period):
            print(f"⚠️ 无效周期，跳过: {number} | {date}")
            df_total["best_period_after_check"] = np.nan
            continue

        save_path = phase_folder / f"{number}_{date}_phase.png"

        best_type, err_low, err_high = phase_fold_and_plot_2P(
            time,
            mag,
            best_period,
            MPC_period,
            MPC_U,
            MPC_H,
            save_path,
            f"{number} Period={best_period:.3f}h",
            mag_err
        )

        print("Phase folding completed")
    
        df_total["best_period_after_check"] = best_type
        df_total["best_period_low_err_after_check"] = err_low
        df_total["best_period_high_err_after_check"] = err_high

        print(f"Best period after check: {best_type} h | Error range: [{err_low}, {err_high}] h")

    # ===============================
    # 写 log
    # ===============================
    update_log(log_path, df_total)

    print("✅ Period analysis finished")


def period_analysis_main_2_valid(
        number,
        base_folder="/mnt/nfs2/TMTS-asteroids/sfft_test/valid"):
    
    base_folder = Path(base_folder)

    folder_name = base_folder.name

    log_path = LOG_FOLDER / f"period_{folder_name}_2_2P_ONLY.txt"

    result_folder = Path(base_folder) / str(number)

    if not result_folder.exists():
        print(f"❌ 目录不存在: {result_folder}")
        return

    results_cleaned = []
    results_recovered = []

    # ===============================
    # 周期分析函数
    # ===============================
    def run_period_analysis(csv_file, mode):

        try:

            df = pd.read_csv(csv_file, sep="\t")

            if len(df) < 60:
                print(f"⚠️ 数据太少: {csv_file.name}")
                return None

            if "relative_jd_emit" in df.columns:
                relative_epoch = pd.to_numeric(df["relative_jd_emit"], errors="coerce")
            else:
                jd_emit = pd.to_numeric(df["JD_emit"], errors="coerce")
                relative_epoch = jd_emit - jd_emit.min()

            H = pd.to_numeric(df["mag"], errors="coerce")

            mask = relative_epoch.notna() & H.notna()
            relative_epoch = relative_epoch[mask]
            H = H[mask]

            if len(relative_epoch) < 60:
                print(f"⚠️ 有效数据太少: {csv_file.name}")
                return None

            # ---------- 周期分析 ----------
            ls_result = Period_analysis_LS_2(relative_epoch, H)
            pdm_result = Period_analysis_PDM(relative_epoch, H)
            fft_result = Period_analysis_FFT_2(relative_epoch, H)

            date = csv_file.stem.split("_")[0]

            result = save_period_analysis_sci(
                ls_result=ls_result,
                pdm_result=pdm_result,
                fft_result=fft_result,
                prefix=f"{date}_{mode}",
                save_path=result_folder,
                name=number
            )

            result = result.add_suffix(f"_{mode}")

            result = result.rename(columns={
                f"number_{mode}": "number",
                f"date_{mode}": "date"
            })

            return result

        except Exception as e:

            print(f"❌ {mode} 失败: {csv_file.name} | {e}")
            return None

    # ===============================
    # cleaned
    # ===============================
    for csv_file in result_folder.glob("*_cleaned.dat"):

        res = run_period_analysis(csv_file, "cleaned")

        if res is not None:
            results_cleaned.append(res)

    # ===============================
    # recovered
    # ===============================
    for csv_file in result_folder.glob("*_recovered.dat"):

        res = run_period_analysis(csv_file, "recovered")

        if res is not None:
            results_recovered.append(res)

    df1 = pd.concat(results_cleaned, ignore_index=True) if results_cleaned else pd.DataFrame()
    df2 = pd.concat(results_recovered, ignore_index=True) if results_recovered else pd.DataFrame()

    # ===============================
    # 合并
    # ===============================
    if df1.empty and df2.empty:
        print("⚠️ 没有周期分析结果")
        return

    elif df1.empty:
        df_total = df2

    elif df2.empty:
        df_total = df1

    else:

        df_total = pd.merge(
            df1,
            df2,
            on=["number", "date"],
            how="outer"
        )

    # ===============================
    # MPC 周期
    # ===============================
    df_total[["MPC_period", "MPC_U", "MPC_H"]] = df_total["number"].apply(
        lambda n: pd.Series(query_period_by_number_H(n))
    )

    # ===============================
    # best period
    # ===============================
    df_total["best_period"] = df_total.apply(choose_best_period, axis=1)

    # ===============================
    # 列排序
    # ===============================
    ordered_cols = [

        "number", "date", "best_period", 
        "P_refined",
        "P_err_low",
        "P_err_high",

        "P2_refined",
        "P2_err_low",
        "P2_err_high"

        "LS_period_hours_cleaned",
        "LS_double_period_hours_cleaned",
        "LS_period_hours_recovered",
        "LS_double_period_hours_recovered",

        "PDM_best_period_hours_cleaned",
        "PDM_double_period_hours_cleaned",
        "PDM_best_period_hours_recovered",
        "PDM_double_period_hours_recovered",

        "FFT_best_period_hours_cleaned",
        "FFT_double_period_hours_cleaned",
        "FFT_best_period_hours_recovered",
        "FFT_double_period_hours_recovered",

        "MPC_period", "MPC_U", "MPC_H"
    ]

    df_total = df_total[[c for c in ordered_cols if c in df_total.columns]]
    df_total = df_total.sort_values(["number", "date"]).reset_index(drop=True)

    df_total["number"] = df_total["number"].astype(float).astype(int).astype(str)
    df_total["date"] = df_total["date"].astype(int).astype(str)

    print(df_total.head())

    # ===============================
    # Phase folding
    # ===============================
    phase_folder = result_folder / "period_analysis"
    phase_folder.mkdir(exist_ok=True)

    if phase_folder.exists():
        print(f"{phase_folder} exists")

    for _, row in df_total.iterrows():

        best_period = row.get("best_period")

        print(f"Processing {row['number']} | {row['date']} | Best Period: {best_period} h")

        MPC_period = row.get("MPC_period")

        MPC_U = row.get("MPC_U")

        MPC_H = row.get("MPC_H")

        print(f"Processing {row['number']} | {row['date']} | Best Period: {best_period} h | MPC Period: {MPC_period} h | MPC U: {MPC_U} | MPC H: {MPC_H}")

        if pd.isna(best_period):
            continue

        number = row["number"]
        date = row["date"]

        # 优先 cleaned
        files = list(result_folder.glob(f"{date}*_cleaned.dat"))

        if not files:
            files = list(result_folder.glob(f"{date}*_recovered.dat"))

        if not files:
            continue

        df = pd.read_csv(files[0], sep="\t")

        if "relative_jd_emit" in df.columns:
            time = df["relative_jd_emit"]
        else:
            time = df["JD_emit"] - df["JD_emit"].min()

        mag = df["mag"]

        mag_err = None
        if "mag_err" in df.columns:
            mag_err = df["mag_err"]

        if best_period is None or pd.isna(best_period):
            print(f"⚠️ 无效周期，跳过: {number} | {date}")
            df_total.loc[df_total.index[_], "best_period_after_check"] = np.nan
            continue

        save_path = phase_folder / f"{number}_{date}_phase.png"

        P_refined, P_err_low, P_err_high, P2_refined, P2_err_low, P2_err_high = phase_fold_and_plot_2P(
            time,
            mag,
            best_period,
            MPC_period,
            MPC_U,
            MPC_H,
            save_path,
            f"{number} Period={best_period:.3f}h",
            mag_err
        )

        print("Phase folding completed")

        df_total.loc[df_total.index[_], "P_refined"] = P_refined
        df_total.loc[df_total.index[_], "P_err_low"] = P_err_low
        df_total.loc[df_total.index[_], "P_err_high"] = P_err_high
        df_total.loc[df_total.index[_], "P2_refined"] = P2_refined
        df_total.loc[df_total.index[_], "P2_err_low"] = P2_err_low
        df_total.loc[df_total.index[_], "P2_err_high"] = P2_err_high

    # ===============================
    # 写 log
    # ===============================
    update_log(log_path, df_total)

    print("✅ Period analysis finished")



def period_analysis_main_2_valid_new(
        number,
        base_folder="/mnt/nfs2/TMTS-asteroids/sfft_test/valid"):
    
    base_folder = Path(base_folder)

    folder_name = base_folder.name

    log_path = LOG_FOLDER / f"period_{folder_name}_2_2P_ONLY_NEW_2_amp.txt"

    result_folder = Path(base_folder) / str(number)

    if not result_folder.exists():
        print(f"❌ 目录不存在: {result_folder}")
        return

    results_cleaned = []
    results_recovered = []

    # ===============================
    # 周期分析函数
    # ===============================
    def run_period_analysis(csv_file, mode):

        try:

            df = pd.read_csv(csv_file, sep="\t")

            if len(df) < 60:
                print(f"⚠️ 数据太少: {csv_file.name}")
                return None

            if "relative_jd_emit" in df.columns:
                relative_epoch = pd.to_numeric(df["relative_jd_emit"], errors="coerce")
            else:
                jd_emit = pd.to_numeric(df["JD_emit"], errors="coerce")
                relative_epoch = jd_emit - jd_emit.min()

            H = pd.to_numeric(df["mag"], errors="coerce")

            mask = relative_epoch.notna() & H.notna()
            relative_epoch = relative_epoch[mask]
            H = H[mask]

            if len(relative_epoch) < 60:
                print(f"⚠️ 有效数据太少: {csv_file.name}")
                return None

            # ---------- 周期分析 ----------
            ls_result = Period_analysis_LS_2(relative_epoch, H)
            pdm_result = Period_analysis_PDM(relative_epoch, H)
            fft_result = Period_analysis_FFT_2(relative_epoch, H)

            date = csv_file.stem.split("_")[0]

            result = save_period_analysis_sci(
                ls_result=ls_result,
                pdm_result=pdm_result,
                fft_result=fft_result,
                prefix=f"{date}_{mode}",
                save_path=result_folder,
                name=number
            )

            result = result.add_suffix(f"_{mode}")

            result = result.rename(columns={
                f"number_{mode}": "number",
                f"date_{mode}": "date"
            })

            return result

        except Exception as e:

            print(f"❌ {mode} 失败: {csv_file.name} | {e}")
            return None

    # ===============================
    # cleaned
    # ===============================
    for csv_file in result_folder.glob("*_cleaned.dat"):

        res = run_period_analysis(csv_file, "cleaned")

        if res is not None:
            results_cleaned.append(res)

    # ===============================
    # recovered
    # ===============================
    for csv_file in result_folder.glob("*_recovered.dat"):

        res = run_period_analysis(csv_file, "recovered")

        if res is not None:
            results_recovered.append(res)

    df1 = pd.concat(results_cleaned, ignore_index=True) if results_cleaned else pd.DataFrame()
    df2 = pd.concat(results_recovered, ignore_index=True) if results_recovered else pd.DataFrame()

    # ===============================
    # 合并
    # ===============================
    if df1.empty and df2.empty:
        print("⚠️ 没有周期分析结果")
        return

    elif df1.empty:
        df_total = df2

    elif df2.empty:
        df_total = df1

    else:

        df_total = pd.merge(
            df1,
            df2,
            on=["number", "date"],
            how="outer"
        )

    # ===============================
    # MPC 周期
    # ===============================
    df_total[["MPC_period", "MPC_U", "MPC_H"]] = df_total["number"].apply(
        lambda n: pd.Series(query_period_by_number_H(int(float(n))))
    )

    print(df_total.head())

    # ===============================
    # best period
    # ===============================
    df_total["best_period"] = df_total.apply(choose_best_period, axis=1)

    # ===============================
    # 列排序
    # ===============================
    ordered_cols = [

        "number", "date", "best_period", 
        "P_refined",
        "P_err_low",
        "P_err_high",

        "P2_refined",
        "P2_err_low",
        "P2_err_high",

        "amp_P",
        "amp_2P",

        "LS_period_hours_cleaned",
        "LS_double_period_hours_cleaned",
        "LS_period_hours_recovered",
        "LS_double_period_hours_recovered",

        "PDM_best_period_hours_cleaned",
        "PDM_double_period_hours_cleaned",
        "PDM_best_period_hours_recovered",
        "PDM_double_period_hours_recovered",

        "MPC_period", "MPC_U", "MPC_H"
    ]

    df_total = df_total[[c for c in ordered_cols if c in df_total.columns]]
    df_total = df_total.sort_values(["number", "date"]).reset_index(drop=True)

    df_total["number"] = df_total["number"].astype(float).astype(int).astype(str)
    df_total["date"] = df_total["date"].astype(int).astype(str)

    print(df_total.head())

    # ===============================
    # Phase folding
    # ===============================
    phase_folder = result_folder / "period_analysis"
    phase_folder.mkdir(exist_ok=True)

    if phase_folder.exists():
        print(f"{phase_folder} exists")

    for _, row in df_total.iterrows():

        best_period = row.get("best_period")

        print(f"Processing {row['number']} | {row['date']} | Best Period: {best_period} h")

        MPC_period = row.get("MPC_period")

        MPC_U = row.get("MPC_U")

        MPC_H = row.get("MPC_H")

        print(f"Processing {row['number']} | {row['date']} | Best Period: {best_period} h | MPC Period: {MPC_period} h | MPC U: {MPC_U} | MPC H: {MPC_H}")

        if pd.isna(best_period):
            continue

        number = row["number"]
        date = row["date"]

        # 优先 cleaned
        files = list(result_folder.glob(f"{date}*_cleaned.dat"))

        if not files:
            files = list(result_folder.glob(f"{date}*_recovered.dat"))

        if not files:
            continue

        df = pd.read_csv(files[0], sep="\t")

        if "relative_jd_emit" in df.columns:
            time = df["relative_jd_emit"]
        else:
            time = df["JD_emit"] - df["JD_emit"].min()

        mag = df["mag"]

        mag_err = None
        if "mag_err" in df.columns:
            mag_err = df["mag_err"]

        if best_period is None or pd.isna(best_period):
            print(f"⚠️ 无效周期，跳过: {number} | {date}")
            df_total.loc[df_total.index[_], "best_period_after_check"] = np.nan
            continue

        save_path = phase_folder / f"{number}_{date}_phase.png"

        P_refined, P_err_low, P_err_high, P2_refined, P2_err_low, P2_err_high, amp_P, amp_2P = phase_fold_and_plot_2P_new(
            time,
            mag,
            best_period,
            MPC_period,
            MPC_U,
            MPC_H,
            save_path,
            f"{number} Period={best_period:.3f}h",
            mag_err
        )

        print("Phase folding completed")

        df_total.loc[df_total.index[_], "P_refined"] = P_refined
        df_total.loc[df_total.index[_], "P_err_low"] = P_err_low
        df_total.loc[df_total.index[_], "P_err_high"] = P_err_high
        df_total.loc[df_total.index[_], "P2_refined"] = P2_refined
        df_total.loc[df_total.index[_], "P2_err_low"] = P2_err_low
        df_total.loc[df_total.index[_], "P2_err_high"] = P2_err_high
        df_total.loc[df_total.index[_], "amp_P"] = amp_P
        df_total.loc[df_total.index[_], "amp_2P"] = amp_2P

    # ===============================
    # Multi-night phase folding
    # ===============================

    unique_dates = df_total["date"].unique()

    if len(unique_dates) > 1:

        print("\n==============================")
        print("Start multi-night phase folding")
        print("==============================\n")

        time_all = []
        mag_all = []
        mag_err_all = []

        best_period_list = []

        number_multi = None
        MPC_period_multi = None
        MPC_U_multi = None
        MPC_H_multi = None

        for _, row in df_total.iterrows():

            # 优先采用 refined 周期
            period_candidate = row.get("P_refined")

            if pd.isna(period_candidate):

                period_candidate = row.get("P2_refined")

            if pd.isna(period_candidate):
                continue

            best_period_list.append(period_candidate)

            number_multi = row["number"]

            date = row["date"]

            MPC_period_multi = row.get("MPC_period")
            MPC_U_multi = row.get("MPC_U")
            MPC_H_multi = row.get("MPC_H")

            files = list(
                result_folder.glob(
                    f"{date}*_cleaned.dat"
                )
            )

            if not files:

                files = list(
                    result_folder.glob(
                        f"{date}*_recovered.dat"
                    )
                )

            if not files:

                print(
                    f"⚠️ No file found for {date}"
                )

                continue

            try:

                df_multi = pd.read_csv(
                    files[0],
                    sep="\t"
                )

                # -----------------------
                # 使用绝对 JD
                # -----------------------

                if "JD_emit" in df_multi.columns:

                    time = pd.to_numeric(
                        df_multi["JD_emit"],
                        errors="coerce"
                    ).values

                else:

                    print(
                        f"⚠️ JD_emit not found in {files[0]}"
                    )

                    continue

                mag = pd.to_numeric(
                    df_multi["mag"],
                    errors="coerce"
                ).values

                mask = (
                    np.isfinite(time)
                    &
                    np.isfinite(mag)
                )

                time = time[mask]
                mag = mag[mask]

                time_all.append(time)
                mag_all.append(mag)

                if "mag_err" in df_multi.columns:

                    mag_err = pd.to_numeric(
                        df_multi["mag_err"],
                        errors="coerce"
                    ).values

                    mag_err = mag_err[mask]

                    mag_err_all.append(mag_err)

            except Exception as e:

                print(
                    f"❌ Failed to load {files[0]} : {e}"
                )

        # ===============================
        # 合并所有夜晚
        # ===============================

        if len(time_all) > 1:

            time_all = np.concatenate(
                time_all
            )

            mag_all = np.concatenate(
                mag_all
            )

            mag_err = None

            if len(mag_err_all) > 0:

                mag_err = np.concatenate(
                    mag_err_all
                )

            # --------------------------------
            # 全局归零并转换为小时
            # --------------------------------

            time_all = (
                time_all
                - np.min(time_all)
            ) * 24.0

            best_period_multi = np.median(
                best_period_list
            )

            print(
                f"Multi-night best period = "
                f"{best_period_multi:.4f} h"
            )

            save_path = (
                phase_folder
                /
                f"{number_multi}_multinight_phase.png"
            )

            try:

                (
                    P_refined_multi,
                    P_err_low_multi,
                    P_err_high_multi,
                    P2_refined_multi,
                    P2_err_low_multi,
                    P2_err_high_multi,
                    amp_P_multi,
                    amp_2P_multi
                ) = phase_fold_and_plot_2P_new(
                    time_all,
                    mag_all,
                    best_period_multi,
                    MPC_period_multi,
                    MPC_U_multi,
                    MPC_H_multi,
                    save_path,
                    (
                        f"{number_multi} "
                        f"Multi-night "
                        f"Period={best_period_multi:.3f}h"
                    ),
                    mag_err
                )

                print(
                    "✅ Multi-night phase folding completed"
                )

                df_total["P_refined_multi"] = (
                    P_refined_multi
                )

                df_total["P_err_low_multi"] = (
                    P_err_low_multi
                )

                df_total["P_err_high_multi"] = (
                    P_err_high_multi
                )

                df_total["P2_refined_multi"] = (
                    P2_refined_multi
                )

                df_total["P2_err_low_multi"] = (
                    P2_err_low_multi
                )

                df_total["P2_err_high_multi"] = (
                    P2_err_high_multi
                )

                df_total["amp_P_multi"] = (
                    amp_P_multi
                )

                df_total["amp_2P_multi"] = (
                    amp_2P_multi
                )

            except Exception as e:

                print(
                    f"❌ Multi-night phase folding failed: {e}"
                )

        else:

            print(
                "⚠️ Less than 2 nights available"
            )

    # ===============================
    # 写 log
    # ===============================
    update_log(log_path, df_total)

    print("✅ Period analysis finished")



def preprocess_lightcurve_ori(df, H_ref,
                          mag_margin=2.0,
                          sigma_clip=3):

    """
    根据 MPC 的 H 和统计方法去除异常光度点

    Parameters
    ----------
    H_ref : float
        MPC/JPL 查询得到的绝对星等

    mag_margin : float
        相对于 H 的允许偏差（mag）

    sigma_clip : float
        sigma clipping 阈值
    """

    df = df.copy()

    df["mag"] = pd.to_numeric(df["mag"], errors="coerce")
    df = df[np.isfinite(df["mag"])]

    # --------------------------
    # Step1
    # 去掉明显离谱的数据
    # --------------------------
    if pd.notna(H_ref):

        df = df[
            (df["mag"] > H_ref - mag_margin) &
            (df["mag"] < H_ref + mag_margin)
        ]

    # --------------------------
    # Step2
    # sigma clipping
    # --------------------------
    med = np.median(df["mag"])

    mad = np.median(np.abs(df["mag"] - med))

    if mad > 0:

        sigma = 1.4826 * mad

        df = df[
            np.abs(df["mag"] - med)
            < sigma_clip * sigma
        ]

    return df.reset_index(drop=True)

def preprocess_lightcurve(df, H_ref):

    """
    根据 H 将光变曲线分成两簇，只保留更接近 H 的那一簇。
    """

    df = df.copy()

    df["mag"] = pd.to_numeric(df["mag"], errors="coerce")
    df = df[np.isfinite(df["mag"])].reset_index(drop=True)

    # 没有 H，不做处理
    if pd.isna(H_ref):
        return df

    # 数据太少，不聚类
    if len(df) < 20:
        return df

    # ----------------------------
    # KMeans 聚类
    # ----------------------------
    X = df["mag"].values.reshape(-1, 1)

    kmeans = KMeans(
        n_clusters=2,
        random_state=0,
        n_init=10
    )

    label = kmeans.fit_predict(X)

    df["cluster"] = label

    # 两个 cluster 的平均星等
    means = (
        df.groupby("cluster")["mag"]
        .mean()
        .sort_index()
        .values
    )

    # 哪一簇更接近 H
    keep_cluster = np.argmin(np.abs(means - H_ref))

    print(f"H = {H_ref:.2f}")
    print(f"Cluster means = {means}")
    print(f"Keep cluster = {keep_cluster}")

    df = (
        df[df["cluster"] == keep_cluster]
        .drop(columns="cluster")
        .reset_index(drop=True)
    )

    return df

def period_analysis_main_2_valid_new_corrected(
        number,
        base_folder="/mnt/nfs2/TMTS-asteroids/sfft_test/valid"):
    
    base_folder = Path(base_folder)

    folder_name = base_folder.name

    log_path = LOG_FOLDER / f"period_{folder_name}_2_2P_ONLY_NEW_2_amp_corrected.txt"

    result_folder = Path(base_folder) / str(number)

    if not result_folder.exists():
        print(f"❌ 目录不存在: {result_folder}")
        return

    results_cleaned = []
    results_recovered = []

    # ===============================
    # 周期分析函数
    # ===============================
    def run_period_analysis(csv_file, mode):

        try:

            df = pd.read_csv(csv_file, sep="\t")

            period_ref, U_ref, H_ref = query_period_by_number_H(int(float(number)))

            print(f"查询到的 MPC 数据: Period={period_ref} h | U={U_ref} | H={H_ref}")

            n_before = len(df)

            df = preprocess_lightcurve(
                df,
                H_ref
            )

            print(
                f"{csv_file.name}: "
                f"{n_before} -> {len(df)} "
                f"(removed {n_before-len(df)})"
            )            

            if len(df) < 60:
                print("清洗后数据不足")
                return None

            if len(df) < 60:
                print(f"⚠️ 数据太少: {csv_file.name}")
                return None

            if "relative_jd_emit" in df.columns:
                relative_epoch = pd.to_numeric(df["relative_jd_emit"], errors="coerce")
            else:
                jd_emit = pd.to_numeric(df["JD_emit"], errors="coerce")
                relative_epoch = jd_emit - jd_emit.min()

            H = pd.to_numeric(df["mag"], errors="coerce")

            mask = relative_epoch.notna() & H.notna()
            relative_epoch = relative_epoch[mask]
            H = H[mask]

            if len(relative_epoch) < 60:
                print(f"⚠️ 有效数据太少: {csv_file.name}")
                return None

            # ---------- 周期分析 ----------
            ls_result = Period_analysis_LS_2(relative_epoch, H)
            pdm_result = Period_analysis_PDM(relative_epoch, H)
            fft_result = Period_analysis_FFT_2(relative_epoch, H)

            date = csv_file.stem.split("_")[0]

            result = save_period_analysis_sci(
                ls_result=ls_result,
                pdm_result=pdm_result,
                fft_result=fft_result,
                prefix=f"{date}_{mode}",
                save_path=result_folder,
                name=number
            )

            result = result.add_suffix(f"_{mode}")

            result = result.rename(columns={
                f"number_{mode}": "number",
                f"date_{mode}": "date"
            })

            return result

        except Exception as e:

            print(f"❌ {mode} 失败: {csv_file.name} | {e}")
            return None

    # ===============================
    # cleaned
    # ===============================
    for csv_file in result_folder.glob("*_cleaned.dat"):

        res = run_period_analysis(csv_file, "cleaned")

        if res is not None:
            results_cleaned.append(res)

    # ===============================
    # recovered
    # ===============================
    for csv_file in result_folder.glob("*_recovered.dat"):

        res = run_period_analysis(csv_file, "recovered")

        if res is not None:
            results_recovered.append(res)

    df1 = pd.concat(results_cleaned, ignore_index=True) if results_cleaned else pd.DataFrame()
    df2 = pd.concat(results_recovered, ignore_index=True) if results_recovered else pd.DataFrame()

    # ===============================
    # 合并
    # ===============================
    if df1.empty and df2.empty:
        print("⚠️ 没有周期分析结果")
        return

    elif df1.empty:
        df_total = df2

    elif df2.empty:
        df_total = df1

    else:

        df_total = pd.merge(
            df1,
            df2,
            on=["number", "date"],
            how="outer"
        )

    # ===============================
    # MPC 周期
    # ===============================
    df_total[["MPC_period", "MPC_U", "MPC_H"]] = df_total["number"].apply(
        lambda n: pd.Series(query_period_by_number_H(int(float(n))))
    )

    print(df_total.head())

    # ===============================
    # best period
    # ===============================
    df_total["best_period"] = df_total.apply(choose_best_period, axis=1)

    # ===============================
    # 列排序
    # ===============================
    ordered_cols = [

        "number", "date", "best_period", 
        "P_refined",
        "P_err_low",
        "P_err_high",

        "P2_refined",
        "P2_err_low",
        "P2_err_high",

        "amp_P",
        "amp_2P",

        "LS_period_hours_cleaned",
        "LS_double_period_hours_cleaned",
        "LS_period_hours_recovered",
        "LS_double_period_hours_recovered",

        "PDM_best_period_hours_cleaned",
        "PDM_double_period_hours_cleaned",
        "PDM_best_period_hours_recovered",
        "PDM_double_period_hours_recovered",

        "MPC_period", "MPC_U", "MPC_H"
    ]

    df_total = df_total[[c for c in ordered_cols if c in df_total.columns]]
    df_total = df_total.sort_values(["number", "date"]).reset_index(drop=True)

    df_total["number"] = df_total["number"].astype(float).astype(int).astype(str)
    df_total["date"] = df_total["date"].astype(int).astype(str)

    print(df_total.head())

    # ===============================
    # Phase folding
    # ===============================
    phase_folder = result_folder / "period_analysis"
    phase_folder.mkdir(exist_ok=True)

    if phase_folder.exists():
        print(f"{phase_folder} exists")

    for _, row in df_total.iterrows():

        best_period = row.get("best_period")

        print(f"Processing {row['number']} | {row['date']} | Best Period: {best_period} h")

        MPC_period = row.get("MPC_period")

        MPC_U = row.get("MPC_U")

        MPC_H = row.get("MPC_H")

        print(f"Processing {row['number']} | {row['date']} | Best Period: {best_period} h | MPC Period: {MPC_period} h | MPC U: {MPC_U} | MPC H: {MPC_H}")

        if pd.isna(best_period):
            continue

        number = row["number"]
        date = row["date"]

        # 优先 cleaned
        files = list(result_folder.glob(f"{date}*_cleaned.dat"))

        if not files:
            files = list(result_folder.glob(f"{date}*_recovered.dat"))

        if not files:
            continue

        df = pd.read_csv(files[0], sep="\t")

        df = preprocess_lightcurve(
            df,
            MPC_H
        )

        print(f"Phase plot: {len(df)} points")

        if "relative_jd_emit" in df.columns:
            time = df["relative_jd_emit"]
        else:
            time = df["JD_emit"] - df["JD_emit"].min()

        mag = df["mag"]

        mag_err = None
        if "mag_err" in df.columns:
            mag_err = df["mag_err"]

        if best_period is None or pd.isna(best_period):
            print(f"⚠️ 无效周期，跳过: {number} | {date}")
            df_total.loc[df_total.index[_], "best_period_after_check"] = np.nan
            continue

        save_path = phase_folder / f"{number}_{date}_phase.png"

        P_refined, P_err_low, P_err_high, P2_refined, P2_err_low, P2_err_high, amp_P, amp_2P = phase_fold_and_plot_2P_new(
            time,
            mag,
            best_period,
            MPC_period,
            MPC_U,
            MPC_H,
            save_path,
            f"{number} Period={best_period:.3f}h",
            mag_err
        )

        print("Phase folding completed")

        print(f"Refined Period: {P_refined} h | Error Low: {P_err_low} h | Error High: {P_err_high} h")
        print(f"Refined 2P Period: {P2_refined} h | Error Low: {P2_err_low} h | Error High: {P2_err_high} h")

        df_total.loc[df_total.index[_], "P_refined"] = P_refined
        df_total.loc[df_total.index[_], "P_err_low"] = P_err_low
        df_total.loc[df_total.index[_], "P_err_high"] = P_err_high
        df_total.loc[df_total.index[_], "P2_refined"] = P2_refined
        df_total.loc[df_total.index[_], "P2_err_low"] = P2_err_low
        df_total.loc[df_total.index[_], "P2_err_high"] = P2_err_high
        df_total.loc[df_total.index[_], "amp_P"] = amp_P
        df_total.loc[df_total.index[_], "amp_2P"] = amp_2P

    # ===============================
    # Multi-night phase folding
    # ===============================

    unique_dates = df_total["date"].unique()

    if len(unique_dates) > 1:

        print("\n==============================")
        print("Start multi-night phase folding")
        print("==============================\n")

        time_all = []
        mag_all = []
        mag_err_all = []

        best_period_list = []

        number_multi = None
        MPC_period_multi = None
        MPC_U_multi = None
        MPC_H_multi = None

        for _, row in df_total.iterrows():

            # 优先采用 refined 周期
            period_candidate = row.get("P_refined")

            if pd.isna(period_candidate):

                period_candidate = row.get("P2_refined")

            if pd.isna(period_candidate):
                continue

            best_period_list.append(period_candidate)

            number_multi = row["number"]

            date = row["date"]

            MPC_period_multi = row.get("MPC_period")
            MPC_U_multi = row.get("MPC_U")
            MPC_H_multi = row.get("MPC_H")

            files = list(
                result_folder.glob(
                    f"{date}*_cleaned.dat"
                )
            )

            if not files:

                files = list(
                    result_folder.glob(
                        f"{date}*_recovered.dat"
                    )
                )

            if not files:

                print(
                    f"⚠️ No file found for {date}"
                )

                continue

            try:

                df_multi = pd.read_csv(
                    files[0],
                    sep="\t"
                )

                df_multi = preprocess_lightcurve(
                    df_multi,
                    MPC_H_multi
                )

                # -----------------------
                # 使用绝对 JD
                # -----------------------

                if "JD_emit" in df_multi.columns:

                    time = pd.to_numeric(
                        df_multi["JD_emit"],
                        errors="coerce"
                    ).values

                else:

                    print(
                        f"⚠️ JD_emit not found in {files[0]}"
                    )

                    continue

                mag = pd.to_numeric(
                    df_multi["mag"],
                    errors="coerce"
                ).values

                mask = (
                    np.isfinite(time)
                    &
                    np.isfinite(mag)
                )

                time = time[mask]
                mag = mag[mask]

                time_all.append(time)
                mag_all.append(mag)

                if "mag_err" in df_multi.columns:

                    mag_err = pd.to_numeric(
                        df_multi["mag_err"],
                        errors="coerce"
                    ).values

                    mag_err = mag_err[mask]

                    mag_err_all.append(mag_err)

            except Exception as e:

                print(
                    f"❌ Failed to load {files[0]} : {e}"
                )

        # ===============================
        # 合并所有夜晚
        # ===============================

        if len(time_all) > 1:

            time_all = np.concatenate(
                time_all
            )

            mag_all = np.concatenate(
                mag_all
            )

            mag_err = None

            if len(mag_err_all) > 0:

                mag_err = np.concatenate(
                    mag_err_all
                )

            # --------------------------------
            # 全局归零并转换为小时
            # --------------------------------

            time_all = (
                time_all
                - np.min(time_all)
            ) * 24.0

            best_period_multi = np.median(
                best_period_list
            )

            print(
                f"Multi-night best period = "
                f"{best_period_multi:.4f} h"
            )

            save_path = (
                phase_folder
                /
                f"{number_multi}_multinight_phase.png"
            )

            try:

                (
                    P_refined_multi,
                    P_err_low_multi,
                    P_err_high_multi,
                    P2_refined_multi,
                    P2_err_low_multi,
                    P2_err_high_multi,
                    amp_P_multi,
                    amp_2P_multi
                ) = phase_fold_and_plot_2P_new(
                    time_all,
                    mag_all,
                    best_period_multi,
                    MPC_period_multi,
                    MPC_U_multi,
                    MPC_H_multi,
                    save_path,
                    (
                        f"{number_multi} "
                        f"Multi-night "
                        f"Period={best_period_multi:.3f}h"
                    ),
                    mag_err
                )

                print(
                    "✅ Multi-night phase folding completed"
                )

                df_total["P_refined_multi"] = (
                    P_refined_multi
                )

                df_total["P_err_low_multi"] = (
                    P_err_low_multi
                )

                df_total["P_err_high_multi"] = (
                    P_err_high_multi
                )

                df_total["P2_refined_multi"] = (
                    P2_refined_multi
                )

                df_total["P2_err_low_multi"] = (
                    P2_err_low_multi
                )

                df_total["P2_err_high_multi"] = (
                    P2_err_high_multi
                )

                df_total["amp_P_multi"] = (
                    amp_P_multi
                )

                df_total["amp_2P_multi"] = (
                    amp_2P_multi
                )

            except Exception as e:

                print(
                    f"❌ Multi-night phase folding failed: {e}"
                )

        else:

            print(
                "⚠️ Less than 2 nights available"
            )

    # ===============================
    # 写 log
    # ===============================
    update_log(log_path, df_total)

    print("✅ Period analysis finished")

def peroid_analysis_main_2_for_multi_night(
        number,
        base_folder="/mnt/nfs2/TMTS-asteroids/sfft_test/diff_dr4"):
    
    base_folder = Path(base_folder)

    folder_name = base_folder.name

    log_path = LOG_FOLDER / f"period_{folder_name}.txt"

    result_folder = Path(base_folder) / str(number)

    if not result_folder.exists():
        print(f"❌ 目录不存在: {result_folder}")
        return

    results_cleaned = []
    results_recovered = []

    # ===============================
    # 周期分析函数
    # ===============================
    def run_period_analysis(csv_file, mode):

        try:

            df = pd.read_csv(csv_file, sep="\t")

            if len(df) < 60:
                print(f"⚠️ 数据太少: {csv_file.name}")
                return None

            if "relative_jd_emit" in df.columns:
                relative_epoch = pd.to_numeric(df["relative_jd_emit"], errors="coerce")
            else:
                jd_emit = pd.to_numeric(df["JD_emit"], errors="coerce")
                relative_epoch = jd_emit - jd_emit.min()

            H = pd.to_numeric(df["mag"], errors="coerce")

            mask = relative_epoch.notna() & H.notna()
            relative_epoch = relative_epoch[mask]
            H = H[mask]

            if len(relative_epoch) < 60:
                print(f"⚠️ 有效数据太少: {csv_file.name}")
                return None

            # ---------- 周期分析 ----------
            ls_result = Period_analysis_LS_2(relative_epoch, H)
            pdm_result = Period_analysis_PDM(relative_epoch, H)
            fft_result = Period_analysis_FFT_2(relative_epoch, H)

            date = csv_file.stem.split("_")[0]

            result = save_period_analysis_sci(
                ls_result=ls_result,
                pdm_result=pdm_result,
                fft_result=fft_result,
                prefix=f"{date}_{mode}",
                save_path=result_folder,
                name=number
            )

            result = result.add_suffix(f"_{mode}")

            result = result.rename(columns={
                f"number_{mode}": "number",
                f"date_{mode}": "date"
            })

            return result

        except Exception as e:

            print(f"❌ {mode} 失败: {csv_file.name} | {e}")
            return None

    # ===============================
    # cleaned
    # ===============================
    for csv_file in result_folder.glob("*_cleaned.dat"):

        res = run_period_analysis(csv_file, "cleaned")

        if res is not None:
            results_cleaned.append(res)

    # ===============================
    # recovered
    # ===============================
    for csv_file in result_folder.glob("*_recovered.dat"):

        res = run_period_analysis(csv_file, "recovered")

        if res is not None:
            results_recovered.append(res)

    df1 = pd.concat(results_cleaned, ignore_index=True) if results_cleaned else pd.DataFrame()
    df2 = pd.concat(results_recovered, ignore_index=True) if results_recovered else pd.DataFrame()

    # ===============================
    # 合并
    # ===============================
    if df1.empty and df2.empty:
        print("⚠️ 没有周期分析结果")
        return

    elif df1.empty:
        df_total = df2

    elif df2.empty:
        df_total = df1

    else:

        df_total = pd.merge(
            df1,
            df2,
            on=["number", "date"],
            how="outer"
        )

    # ===============================
    # MPC 周期
    # ===============================
    df_total[["MPC_period", "MPC_U", "MPC_H"]] = df_total["number"].apply(
        lambda n: pd.Series(query_period_by_number_H(n))
    )

    # ===============================
    # best period
    # ===============================
    df_total["best_period"] = df_total.apply(choose_best_period, axis=1)

    # ===============================
    # 列排序
    # ===============================
    ordered_cols = [

        "number", "date", "best_period","best_period_after_check",

        "LS_period_hours_cleaned",
        "LS_double_period_hours_cleaned",
        "LS_period_hours_recovered",
        "LS_double_period_hours_recovered",

        "PDM_best_period_hours_cleaned",
        "PDM_double_period_hours_cleaned",
        "PDM_best_period_hours_recovered",
        "PDM_double_period_hours_recovered",

        "FFT_best_period_hours_cleaned",
        "FFT_double_period_hours_cleaned",
        "FFT_best_period_hours_recovered",
        "FFT_double_period_hours_recovered",

        "MPC_period", "MPC_U", "MPC_H"
    ]

    df_total = df_total[[c for c in ordered_cols if c in df_total.columns]]
    df_total = df_total.sort_values(["number", "date"]).reset_index(drop=True)

    df_total["number"] = df_total["number"].astype(int).astype(str)
    df_total["date"] = df_total["date"].astype(int).astype(str)

    print(df_total.head())

    # ===============================
    # Phase folding
    # ===============================
    phase_folder = result_folder / "period_analysis"
    phase_folder.mkdir(exist_ok=True)

    if phase_folder.exists():
        print(f"{phase_folder} exists")

    # ---------------------------------
    # 收集所有 night 数据
    # ---------------------------------

    time_all = []
    mag_all = []
    mag_err_all = []

    best_period_list = []

    number = None
    MPC_period = None
    MPC_U = None
    MPC_H = None

    for _, row in df_total.iterrows():

        best_period = row.get("best_period")

        print(f"Processing {row['number']} | {row['date']} | Best Period: {best_period} h")

        if pd.isna(best_period):
            continue

        number = row["number"]
        date = row["date"]

        MPC_period = row.get("MPC_period")
        MPC_U = row.get("MPC_U")
        MPC_H = row.get("MPC_H")

        best_period_list.append(best_period)

        # 优先 cleaned
        files = list(result_folder.glob(f"{date}*_cleaned.dat"))

        if not files:
            files = list(result_folder.glob(f"{date}*_recovered.dat"))

        if not files:
            continue

        df = pd.read_csv(files[0], sep="\t")

        if "relative_jd_emit" in df.columns:
            time = df["relative_jd_emit"].values
        else:
            time = (df["JD_emit"] - df["JD_emit"].min()).values

        mag = df["mag"].values

        mag_err = None
        if "mag_err" in df.columns:
            mag_err = df["mag_err"].values

        time_all.append(time)
        mag_all.append(mag)

        if mag_err is not None:
            mag_err_all.append(mag_err)

    # ---------------------------------
    # 合并所有 night
    # ---------------------------------

    if len(time_all) == 0:
        print("No lightcurve data found")
    else:

        time_all = np.concatenate(time_all)
        mag_all = np.concatenate(mag_all)

        mag_err = None
        if len(mag_err_all) > 0:
            mag_err = np.concatenate(mag_err_all)

        # 选一个周期（这里用 median）
        best_period = np.median(best_period_list)

        print(f"Multi-night best period: {best_period}")

        save_path = phase_folder / f"{number}_multinight_phase.png"

        best_type = phase_fold_and_plot_for_multi_nights(
            time_all,
            mag_all,
            best_period,
            MPC_period,
            MPC_U,
            MPC_H,
            save_path,
            f"{number} Multi-night Period={best_period:.3f}h",
            mag_err
        )

        print("Multi-night phase folding completed")

        df_total["best_period_after_check"] = best_type

def update_period_and_run(
    period_file=log_period,
    diff_dir="/mnt/nfs2/TMTS-asteroids/sfft_test/diff",
    min_lines=60):

    diff_dir = Path(diff_dir)

    print("读取 period.txt")

    if Path(period_file).exists():

        df = pd.read_csv(period_file, sep=r"\t", engine="python")

        # ===== 强制去掉 .0 =====
        df["number"] = (
            pd.to_numeric(df["number"], errors="coerce")
            .astype("Int64")
            .astype(str)
        )

        df["date"] = (
            pd.to_numeric(df["date"], errors="coerce")
            .astype("Int64")
            .astype(str)
        )

        df = df.drop_duplicates(["number", "date"])

    else:
        df = pd.DataFrame(columns=["number", "date"])


    # =========================
    # 安全寻找 target_dir
    # =========================
    def find_target_dir(number):

        d1 = diff_dir / number
        if d1.exists():
            return d1

        d2 = diff_dir / f"{number}.0"
        if d2.exists():
            return d2

        try:
            d3 = diff_dir / str(int(float(number)))
            if d3.exists():
                return d3
        except:
            pass

        return None


    # 建立 number -> date 集合
    period_dates_dict = df.groupby("number")["date"].apply(set).to_dict()

    keep_rows = []
    valid_numbers = set()

    print("检查 period.txt 中的目标")

    for i, row in df.iterrows():

        number = str(row["number"])

        target_dir = find_target_dir(number)

        if target_dir is None:
            print(f"{number} 目录不存在 -> 删除")
            continue

        cleaned_files = list(target_dir.glob("*_cleaned.dat"))

        if not cleaned_files:
            print(f"{number} 无 cleaned.dat -> 删除")
            continue

        valid_file_found = False

        for f in cleaned_files:

            lines = count_lines(f)

            if lines >= min_lines:
                valid_file_found = True
                break

        if not valid_file_found:
            print(f"{number} 所有 cleaned.dat 行数不足 -> 删除")
            continue

        keep_rows.append(i)
        valid_numbers.add(number)

    # 保留有效行
    df_new = df.loc[keep_rows]

    df_new["number"] = df_new["number"].astype(str)
    df_new["date"] = df_new["date"].astype(str)

    df_new.to_csv(period_file, sep="\t", index=False)

    print(df_new.head())
    print("period.txt 已更新")
    print(f"保留数量: {len(df_new)}")


    # =========================
    # 搜索新的或更新的目标
    # =========================

    print("扫描 cleaned.dat")

    all_dirs = [d for d in diff_dir.iterdir() if d.is_dir()]

    run_list = []

    for d in all_dirs:

        try:
            number = str(int(float(d.name)))
        except:
            continue

        cleaned_files = list(d.glob("*_cleaned.dat"))

        if not cleaned_files:
            continue

        cleaned_dates = set()

        for f in cleaned_files:

            lines = count_lines(f)

            if lines >= min_lines:

                date = str(int(f.name.split("_")[0]))

                cleaned_dates.add(date)

        if not cleaned_dates:
            continue

        # 新 number
        if number not in period_dates_dict:

            print(f"🆕 新目标: {number}")
            run_list.append(number)
            continue

        period_dates = period_dates_dict[number]

        new_dates = cleaned_dates - period_dates

        if new_dates:

            print(f"{number} 新增日期 {sorted(new_dates)} → 重新分析")
            run_list.append(number)

    run_list = sorted(set(run_list))

    print(f"发现 {len(run_list)} 个需要运行周期分析的目标")

    # =========================
    # 自动运行周期分析
    # =========================

    for number in run_list:

        try:

            print(f"运行周期分析 {number}")

            peroid_analysis_main_2(int(number))

        except Exception as e:

            print(f"{number} 运行失败: {e}")

    print("全部完成")

def add_radec_to_period(
    period_file,
    diff_dir="/mnt/nfs2/TMTS-asteroids/sfft_test/diff"):

    diff_dir = Path(diff_dir)

    print("读取 period.txt")

    df = pd.read_csv(period_file, sep=r"\t", engine="python")

    # 去掉 .0
    df["number"] = pd.to_numeric(df["number"], errors="coerce").astype("Int64").astype(str)
    df["date"] = pd.to_numeric(df["date"], errors="coerce").astype("Int64").astype(str)

    radec_list = []

    print("开始提取 RADEC")

    for _, row in df.iterrows():

        number = row["number"]
        date = row["date"]

        # =========================
        # 尝试寻找目录 (支持 .0)
        # =========================

        target_dir = diff_dir / number

        if not target_dir.exists():

            alt_dir = diff_dir / f"{number}.0"

            if alt_dir.exists():
                target_dir = alt_dir
            else:
                try:
                    alt_dir2 = diff_dir / str(int(float(number)))
                    if alt_dir2.exists():
                        target_dir = alt_dir2
                    else:
                        print(f"目录不存在: {number}")
                        radec_list.append(None)
                        continue
                except:
                    print(f"目录不存在: {number}")
                    radec_list.append(None)
                    continue

        # =========================
        # 找 cleaned 文件
        # =========================

        files = list(target_dir.glob(f"{date}*_cleaned.dat"))

        if not files:

            print(f"未找到 cleaned.dat: {number} {date}")
            radec_list.append(None)
            continue

        cleaned_file = files[0]

        try:

            with open(cleaned_file, "r") as f:

                first_line = f.readline().strip()

            filename = first_line.split()[0]

            parts = filename.split("_")

            radec = parts[2] if len(parts) >= 3 else None

            radec_list.append(radec)

        except Exception as e:

            print(f"读取失败 {cleaned_file}: {e}")
            radec_list.append(None)

    df["radec"] = radec_list

    df.to_csv(period_file, sep="\t", index=False)

    print("RADEC 已写入 period.txt")

def period_match(p, ref, tol=0.1):
    """
    判断两个周期是否匹配
    默认相对误差 < tol
    """

    if pd.isna(p) or pd.isna(ref):
        return False

    return abs(p - ref) / ref < tol


def judge_quality(match_count):

    if match_count >= 8:
        return "Excellent"
    elif match_count >= 5:
        return "Good"
    elif match_count >= 3:
        return "Fair"
    elif match_count >= 1:
        return "Poor"
    else:
        return "Bad"


def period_consistency(
    input_file,
    output_with_mpc="/mnt/nfs2/TMTS-asteroids/logs/period_consistency_with_mpc_no_fft.tsv",
    output_without_mpc="/mnt/nfs2/TMTS-asteroids/logs/period_consistency_without_mpc_no_fft.tsv",
    tol=0.1
):

    # =========================
    # 读取数据
    # =========================
    df = pd.read_csv(input_file, sep="\t")

    print(df.head())

    # =========================
    # 新周期列
    # =========================
    period_cols = [

        "LS_period_hours_cleaned",
        "LS_double_period_hours_cleaned",
        "LS_period_hours_recovered",
        "LS_double_period_hours_recovered",

        "PDM_best_period_hours_cleaned",
        "PDM_double_period_hours_cleaned",
        "PDM_best_period_hours_recovered",
        "PDM_double_period_hours_recovered"
    ]

    # =========================
    # 分别保存
    # =========================
    results_with_mpc = []
    results_without_mpc = []

    # =========================
    # 主循环
    # =========================
    for _, row in df.iterrows():

        number = row.get("number")
        date = row.get("date")

        # --------------------------------
        # 参考周期
        # --------------------------------
        mpc_period = row.get("MPC_period")

        if not pd.isna(mpc_period):

            ref = mpc_period
            ref_type = "MPC"

        else:

            ref = row.get("best_period")
            ref_type = "BEST"

        # 如果 reference 本身不存在
        if pd.isna(ref):
            continue

        # --------------------------------
        # 统计匹配
        # --------------------------------
        matches = []

        for col in period_cols:

            p = row.get(col)

            if period_match(p, ref, tol):
                matches.append(col)

        match_count = len(matches)

        quality = judge_quality(match_count)

        result = {
            "number": number,
            "date": date,
            "reference": ref,
            "reference_type": ref_type,
            "match_count": match_count,
            "quality": quality,
            "match_methods": ",".join(matches)
        }

        # --------------------------------
        # 分开保存
        # --------------------------------
        if ref_type == "MPC":
            results_with_mpc.append(result)
        else:
            results_without_mpc.append(result)

    # =========================
    # 转 DataFrame
    # =========================
    df_with_mpc = pd.DataFrame(results_with_mpc).sort_values(["match_count"]).reset_index(drop=True)

    df_without_mpc = pd.DataFrame(results_without_mpc).sort_values(["match_count"]).reset_index(drop=True)

    # =========================
    # 输出
    # =========================
    print("\n================ WITH MPC ================\n")
    print(df_with_mpc)

    print("\n================ WITHOUT MPC ================\n")
    print(df_without_mpc)

    # =========================
    # 保存
    # =========================
    df_with_mpc.to_csv(output_with_mpc, sep="\t", index=False)

    df_without_mpc.to_csv(output_without_mpc, sep="\t", index=False)

    print(f"\nSaved: {output_with_mpc}")
    print(f"Saved: {output_without_mpc}")

    return df_with_mpc, df_without_mpc


def copy_valid_sources():

    # =====================================
    # 路径
    # =====================================
    tsv_file = Path(
        "/mnt/nfs2/TMTS-asteroids/logs/period_consistency_with_mpc_no_fft.tsv"
    )

    src_root = Path(
        "/mnt/nfs2/TMTS-asteroids/sfft_test/diff_dr2_2"
    )

    dst_root = Path(
        "/mnt/nfs2/TMTS-asteroids/sfft_test/valid_mpc_no_fft"
    )

    dst_root.mkdir(parents=True, exist_ok=True)

    # =====================================
    # 读取 TSV
    # =====================================
    df = pd.read_csv(tsv_file, sep="\t")

    # =====================================
    # 筛选 match_count >= 3 的行
    # =====================================

    valid_df = df[df["reference"] <= 15]

    print(f"Valid sources: {len(valid_df)}")

    valid_df = df[df["match_count"] >= 1]

    print(f"Valid sources: {len(valid_df)}")

    copied = 0
    missing = 0

    # =====================================
    # 复制文件夹
    # =====================================
    for number in valid_df["number"]:

        number = str(number)

        src_dir = src_root / number
        dst_dir = dst_root / number

        if src_dir.exists():

            # 如果目标存在先删除
            if dst_dir.exists():
                shutil.rmtree(dst_dir)

            shutil.copytree(src_dir, dst_dir)

            copied += 1

            print(f"[COPIED] {number}")

        else:

            number = str(int(float(number)))  # 去掉可能的 .0

            src_dir = src_root / number
            if src_dir.exists():

                # 如果目标存在先删除
                if dst_dir.exists():
                    shutil.rmtree(dst_dir)

                shutil.copytree(src_dir, dst_dir)

                copied += 1

                print(f"[COPIED] {number}")

            else:

                missing += 1

                print(f"[MISSING] {number}")

    # =====================================
    # 总结
    # =====================================
    print("\n====================")
    print(f"Copied  : {copied}")
    print(f"Missing : {missing}")
    print("====================")

def remove_period_analysis():

    root = Path("/mnt/nfs2/TMTS-asteroids/sfft_test/diff_dr3_2")

    removed = 0
    missing = 0

    # =====================================
    # 遍历每个子目录
    # =====================================
    for subdir in root.iterdir():

        if not subdir.is_dir():
            continue

        target = subdir / "period_analysis"

        if target.exists() and target.is_dir():

            shutil.rmtree(target)

            removed += 1

            print(f"[REMOVED] {target}")

        else:

            missing += 1

            print(f"[NOT FOUND] {target}")

    # =====================================
    # 总结
    # =====================================
    print("\n====================")
    print(f"Removed : {removed}")
    print(f"Missing : {missing}")
    print("====================")

def plot_match_count_statistics(tsv_file):

    # =====================================
    # 读取数据
    # =====================================
    df = pd.read_csv(tsv_file, sep="\t")

    # =====================================
    # 统计
    # =====================================
    stat = (
        df["match_count"]
        .value_counts()
        .sort_index()
    )

    x = stat.index
    y = stat.values

    # =====================================
    # 作图
    # =====================================
    plt.figure(figsize=(7,5))

    plt.bar(x, y)

    plt.xlabel("match_count")

    plt.ylabel("Number of Objects")

    plt.title("Match Count Distribution")

    # 显示数值
    for xi, yi in zip(x, y):

        plt.text(
            xi,
            yi,
            str(yi),
            ha="center",
            va="bottom",
            fontsize=10
        )

    plt.tight_layout()

    # =====================================
    # 保存
    # =====================================
    save_path = tsv_file.replace(
        ".tsv",
        "_match_count_distribution.png"
    )

    plt.savefig(save_path, dpi=300)

    plt.close()

    print(f"Saved: {save_path}")

# =========================================================
# 复制 overlap.txt 中对应的小行星文件夹
# =========================================================
def copy_overlap_folders(
    overlap_file,
    src_root,
    dst_root,
    overwrite=True
):
    """
    根据 overlap.txt 中的小行星编号，
    从 src_root 复制对应文件夹到 dst_root

    Parameters
    ----------
    overlap_file : str or Path
        overlap.txt 路径

    src_root : str or Path
        源目录（包含小行星文件夹）

    dst_root : str or Path
        目标目录

    overwrite : bool
        如果目标文件夹已存在是否覆盖
    """

    overlap_file = Path(overlap_file)
    src_root = Path(src_root)
    dst_root = Path(dst_root)

    # 创建目标目录
    dst_root.mkdir(parents=True, exist_ok=True)

    # =====================================================
    # 读取 overlap.txt
    # =====================================================
    with open(overlap_file, "r") as f:

        asteroid_list = [
            line.strip()
            for line in f
            if line.strip()
        ]

    print("=" * 60)
    print(f"需要复制的文件夹数量: {len(asteroid_list)}")
    print("=" * 60)

    success = 0
    failed = []

    # =====================================================
    # 开始复制
    # =====================================================
    for asteroid in asteroid_list:

        src_dir = src_root / asteroid
        dst_dir = dst_root / asteroid

        # 源目录不存在
        if not src_dir.exists():

            print(f"[缺失] {src_dir}")

            failed.append(asteroid)

            continue

        try:

            # 已存在则覆盖
            if dst_dir.exists():

                if overwrite:

                    shutil.rmtree(dst_dir)

                else:

                    print(f"[跳过] {asteroid} 已存在")

                    continue

            # 复制目录
            shutil.copytree(src_dir, dst_dir)

            success += 1

            print(f"[完成] {asteroid}")

        except Exception as e:

            print(f"[失败] {asteroid} : {e}")

            failed.append(asteroid)

    # =====================================================
    # 输出总结
    # =====================================================
    print("\n" + "=" * 60)
    print(f"复制成功: {success}")
    print(f"复制失败: {len(failed)}")
    print("=" * 60)

    # 保存失败列表
    if failed:

        failed_file = dst_root / "failed_copy.txt"

        with open(failed_file, "w") as f:

            for item in failed:

                f.write(f"{item}\n")

        print(f"失败列表已保存: {failed_file}")

    return failed


def period_analysis_main_2_valid_new_modified(
        number,
        base_folder="/mnt/nfs2/TMTS-asteroids/sfft_test/valid"):
    
    number = str(int(float(number)))
    base_folder = Path(base_folder)

    folder_name = base_folder.name

    log_path = LOG_FOLDER / f"period_{folder_name}_2_2P_ONLY_NEW_2_P_only_v2.txt"
    multi_log_path = LOG_FOLDER / f"period_{folder_name}_multinight_P_only.txt"

    result_folder = base_folder / number

    if not result_folder.exists():
        old_folder = base_folder / f"{number}.0"

        if old_folder.exists():
            result_folder = old_folder
        else:
            print(f"❌ 目录不存在: {result_folder}")
            return

    results_cleaned = []
    results_recovered = []

    # 候选周期缓存：按 (date, mode) 保存，等待 MPC 查询后执行原有折叠函数
    candidate_jobs = []

    def select_local_fourier_candidates(relative_epoch, H, ls_result, pdm_result):
        """提取 LS 峰/PDM 谷，按 5% 相对差异合并，最多保留三个原始谱候选。"""
        from scipy.signal import find_peaks

        extrema = []
        merge_tol = 0.05

        # LS 返回 (period_hours, power, best_period, best_double)
        if ls_result is not None and ls_result[0] is not None and ls_result[1] is not None:
            periods = np.asarray(ls_result[0], dtype=float)
            power = np.asarray(ls_result[1], dtype=float)
            valid = np.isfinite(periods) & np.isfinite(power) & (periods >= 1.0) & (periods <= 10.0)
            periods, power = periods[valid], power[valid]
            if len(power) > 10:
                peaks, properties = find_peaks(power[5:-5], prominence=0.05)
                for idx, prominence in zip(peaks + 5, properties['prominences']):
                    extrema.append(dict(period=float(periods[idx]), source='LS',
                                        value=float(power[idx]), prominence=float(prominence)))

        # PDM 返回 (period_days, theta, best_period_hours, best_double)
        if pdm_result is not None and pdm_result[0] is not None and pdm_result[1] is not None:
            periods = np.asarray(pdm_result[0], dtype=float) * 24.0
            theta = np.asarray(pdm_result[1], dtype=float)
            valid = np.isfinite(periods) & np.isfinite(theta) & (periods >= 1.0) & (periods <= 10.0)
            periods, theta = periods[valid], theta[valid]
            if len(theta) > 2:
                valleys, properties = find_peaks(-theta, prominence=0.01)
                for idx, prominence in zip(valleys, properties['prominences']):
                    extrema.append(dict(period=float(periods[idx]), source='PDM',
                                        value=float(theta[idx]), prominence=float(prominence)))

        if not extrema:
            return []

        # 按周期升序分组；每组以首个周期为固定锚点，避免链式合并
        extrema.sort(key=lambda item: item['period'])
        groups = []
        for item in extrema:
            matching_group = next(
                (group for group in groups
                 if abs(item['period'] - group[0]['period']) / group[0]['period'] <= merge_tol),
                None
            )
            if matching_group is None:
                groups.append([item])
            else:
                matching_group.append(item)

        # 分别选择组内最强 LS 峰与最深 PDM 谷；代表周期优先取 LS 原始峰
        merged = []
        for group in groups:
            ls_items = [item for item in group if item['source'] == 'LS']
            pdm_items = [item for item in group if item['source'] == 'PDM']
            best_ls = max(ls_items, key=lambda item: item['value']) if ls_items else None
            best_pdm = min(pdm_items, key=lambda item: item['value']) if pdm_items else None
            representative = best_ls if best_ls is not None else best_pdm
            support_count = int(best_ls is not None) + int(best_pdm is not None)
            merged.append(dict(
                initial_period=representative['period'],
                candidate_period=representative['period'],
                source='LS+PDM' if support_count == 2 else representative['source'],
                strength=representative['value'],
                prominence=representative['prominence'],
                LS_period=best_ls['period'] if best_ls else np.nan,
                PDM_period=best_pdm['period'] if best_pdm else np.nan,
                LS_power=best_ls['value'] if best_ls else np.nan,
                PDM_theta=best_pdm['value'] if best_pdm else np.nan,
                support_count=support_count,
            ))

        # 不直接比较 LS power 与 PDM theta；同支持等级内按各自显著性排序
        # 共同支持优先；同组内 LS 峰的 prominence 以 0.05 归一，PDM 谷以 0.01 归一
        for item in merged:
            item['relative_prominence'] = item['prominence'] / (
                0.05 if item['source'] != 'PDM' else 0.01
            )
        merged.sort(key=lambda item: (-item['support_count'],
                                      -item['relative_prominence'],
                                      item['candidate_period']))
        return merged[:3]

    def rank_local_candidates(candidate_table):

        table = candidate_table.copy()

        metric_cols = [
            "P_refined", "fit_rms", "fit_chi2_red",
            "coverage_ratio", "fit_amplitude",
            "amp_rms_ratio", "period_shift_ratio"
        ]

        for col in metric_cols:
            if col not in table.columns:
                table[col] = np.nan
            table[col] = pd.to_numeric(table[col], errors="coerce")

        table["local_rank"] = np.nan
        table["local_quality"] = "unreliable"
        table["local_score"] = np.nan
        table["amplitude_penalty"] = np.nan

        for (date, mode), group in table.groupby(["date", "mode"]):

            valid = group[
                np.isfinite(group["P_refined"])
                & (group["P_refined"] > 0)
                & np.isfinite(group["fit_rms"])
                & (group["coverage_ratio"] >= 1.0)
            ].copy()

            if valid.empty:
                continue

            # 优先比较约化 chi-square；
            # 若该组没有完整误差，则统一使用 RMS。
            if (
                valid["fit_chi2_red"].notna().all()
                and (valid["fit_chi2_red"] > 0).all()
            ):
                fit_metric = valid["fit_chi2_red"]
            else:
                fit_metric = valid["fit_rms"]

            # 转换为组内相对拟合损失
            # 振幅/RMS 越大，光变信号相对于拟合残差越明显
            amp_ratio = valid["amp_rms_ratio"].replace([np.inf, -np.inf], np.nan)

            # 无效比值给予较差评分
            amp_ratio = amp_ratio.where(amp_ratio > 0, np.nan)

            if amp_ratio.notna().any():
                best_ratio = amp_ratio.max()
                relative_loss = best_ratio / amp_ratio.fillna(1e-6).clip(lower=1e-6)
            else:
                best_metric = max(float(fit_metric.min()), 1e-12)
                relative_loss = fit_metric / best_metric

            # 经验性排序分数，越小越好
            # 覆盖比 >=2 后不再继续奖励
            coverage_penalty = np.where(
                valid["coverage_ratio"] >= 2.0,
                0.0,
                0.10
            )

            # 精细周期偏移较大时轻微惩罚
            shift_penalty = np.where(
                valid["period_shift_ratio"] > 0.10,
                0.10,
                0.0
            )

            # 极小周期排名惩罚，仅作用于单夜
            small_period_penalty = np.where(
                (str(date) != "multinight") & (valid["P_refined"] < 1.5),
                0.50,
                0.0
            )

            # ==========================================
            # 振幅合理性惩罚
            # 正常范围：0.10 - 1.00 mag
            # ==========================================

            amplitude = valid["fit_amplitude"]

            amplitude_penalty = np.select(
                [
                    amplitude < 0.05,
                    (amplitude >= 0.05) & (amplitude < 0.10),
                    (amplitude > 1.00) & (amplitude <= 1.50),
                    amplitude > 1.50
                ],
                [
                    0.20,
                    0.10,
                    0.10,
                    0.20
                ],
                default=0.0
            )

            # 缺失或无效振幅也进行惩罚
            amplitude_penalty = np.where(
                np.isfinite(amplitude) & (amplitude >= 0),
                amplitude_penalty,
                0.20
            )

            valid["amplitude_penalty"] = amplitude_penalty

            valid["local_score"] = (
                relative_loss
                + coverage_penalty
                + shift_penalty
                + small_period_penalty
                + amplitude_penalty
            )

            valid = valid.sort_values(
                ["local_score", "fit_rms", "rank"]
            )

            table.loc[valid.index, "local_rank"] = np.arange(
                1, len(valid) + 1
            )

            table.loc[valid.index, "local_score"] = (
                valid["local_score"]
            )

            table.loc[valid.index, "local_quality"] = np.where(
                valid["coverage_ratio"] >= 2.0,
                "preferred",
                "possible"
            )

            table.loc[valid.index, "amplitude_penalty"] = (
                valid["amplitude_penalty"]
            )


        return table

        
    def detect_period_ratio(p1, p2, max_integer=4, tol=0.03):

        if not (
            np.isfinite(p1) and np.isfinite(p2)
            and p1 > 0 and p2 > 0
        ):
            return None

        ratio = max(p1, p2) / min(p1, p2)

        matches = []

        for a in range(1, max_integer + 1):
            for b in range(a + 1, max_integer + 1):

                target = b / a
                error = abs(ratio - target) / target

                if error <= tol:
                    matches.append((error, a, b))

        if not matches:
            return None

        # 优先相对误差最小的整数比例
        _, a, b = min(matches)

        return f"{a}:{b}"


    def recommend_periods(candidate_table, same_tol=0.05):

        table = candidate_table.copy()
        recommendations = []

        # 只使用 cleaned
        table = table[
            table["mode"] == "cleaned"
        ].copy()

        # 按观测日期分别处理
        for date, group in table.groupby("date"):

            # 筛选有效候选
            valid = group[
                group["local_rank"].notna()
                & np.isfinite(group["P_refined"])
                & (group["P_refined"] > 0)
                & np.isfinite(group["fit_rms"])
                & (group["coverage_ratio"] >= 1.0)
            ].copy()

            if valid.empty:
                recommendations.append({
                    "date": date,
                    "recommended_period": np.nan,
                    "confidence": "unreliable",
                    "status": "no_valid_candidate",
                    "harmonic_ambiguity": False,
                    "harmonic_details": ""
                })
                continue

            # 按已有排名排序
            valid = valid.sort_values(
                ["local_rank", "rank"]
            )

            # 第一名作为推荐周期
            best = valid.iloc[0]
            best_period = float(best["P_refined"])

            # 检查第一名与其余有效候选的整数比例
            ambiguities = []

            for _, other in valid.iloc[1:].iterrows():

                other_period = float(other["P_refined"])

                # 相同周期不算整数比例歧义
                relative_diff = (
                    abs(other_period - best_period)
                    / best_period
                )

                if relative_diff <= same_tol:
                    continue

                ratio = detect_period_ratio(
                    best_period,
                    other_period,
                    max_integer=4,
                    tol=0.03
                )

                if ratio is not None:
                    ambiguities.append(
                        f"{best_period:.5f}h vs "
                        f"{other_period:.5f}h "
                        f"({ratio}, rank={int(other['local_rank'])})"
                    )

            has_ambiguity = len(ambiguities) > 0

            # 简单可信度判断
            if has_ambiguity:
                confidence = "ambiguous"
                status = "harmonic_ambiguous"
            else:
                confidence = "recommended"
                status = "recommended"

            recommendations.append({
                "date": date,
                "recommended_period": best_period,
                "confidence": confidence,
                "status": status,
                "harmonic_ambiguity": has_ambiguity,
                "harmonic_details": "; ".join(ambiguities),
                "fit_rms": float(best["fit_rms"]),
                "amplitude": float(best["fit_amplitude"]),
                "coverage_ratio": float(best["coverage_ratio"]),
                "source": best["source"],
                "selected_mode": "cleaned",
                "selected_rank": int(best["rank"]),
                "local_rank": int(best["local_rank"])
            })

        return pd.DataFrame(recommendations)


    # ===============================
    # 周期分析函数
    # ===============================
    def run_period_analysis(csv_file, mode):

        try:

            df = pd.read_csv(csv_file, sep="\t")

            if len(df) < 60:
                print(f"⚠️ 数据太少: {csv_file.name}")
                return None

            if "relative_jd_emit" in df.columns:
                relative_epoch = pd.to_numeric(df["relative_jd_emit"], errors="coerce")
            else:
                jd_emit = pd.to_numeric(df["JD_emit"], errors="coerce")
                relative_epoch = jd_emit - jd_emit.min()

            H = pd.to_numeric(df["mag"], errors="coerce")

            mask = np.isfinite(relative_epoch) & np.isfinite(H)
            relative_epoch = relative_epoch[mask]
            H = H[mask]

            if len(relative_epoch) < 60:
                print(f"⚠️ 有效数据太少: {csv_file.name}")
                return None

            # 计算当前观测夜有效测光点的平均星等
            mean_mag = float(H.mean())

            # ---------- 周期分析 ----------
            ls_result = Period_analysis_LS_2(relative_epoch, H)
            pdm_result = Period_analysis_PDM(relative_epoch, H)
            fft_result = Period_analysis_FFT_2(relative_epoch, H)

            date = csv_file.stem.split("_")[0]

            # 新增：直接从已有 LS/PDM 谱选取三个候选周期
            try:
                candidates = select_local_fourier_candidates(
                    relative_epoch, H, ls_result, pdm_result
                )
                candidate_jobs.append((date, mode, csv_file, candidates))
                print(f"{date} {mode}: 提取到 {len(candidates)} 个 LS/PDM 原始候选周期")
            except Exception as candidate_error:
                print(f"⚠️ {date} {mode} 候选提取失败: {candidate_error}")

            result = save_period_analysis_sci(
                ls_result=ls_result,
                pdm_result=pdm_result,
                fft_result=fft_result,
                prefix=f"{date}_{mode}",
                save_path=result_folder,
                name=number
            )

            result = result.add_suffix(f"_{mode}")

            result = result.rename(columns={
                f"number_{mode}": "number",
                f"date_{mode}": "date"
            })

            # 保存 cleaned/recovered 各自的平均星等
            result[f"mean_mag_{mode}"] = mean_mag

            return result

        except Exception as e:

            print(f"❌ {mode} 失败: {csv_file.name} | {e}")
            return None

    # ===============================
    # cleaned
    # ===============================
    for csv_file in result_folder.glob("*_cleaned.dat"):

        res = run_period_analysis(csv_file, "cleaned")

        if res is not None:
            results_cleaned.append(res)

    # ===============================
    # recovered
    # ===============================
    for csv_file in result_folder.glob("*_recovered.dat"):

        res = run_period_analysis(csv_file, "recovered")

        if res is not None:
            results_recovered.append(res)

    df1 = pd.concat(results_cleaned, ignore_index=True) if results_cleaned else pd.DataFrame()
    df2 = pd.concat(results_recovered, ignore_index=True) if results_recovered else pd.DataFrame()

    # ===============================
    # 合并
    # ===============================
    if df1.empty and df2.empty:
        print("⚠️ 没有周期分析结果")
        return

    elif df1.empty:
        df_total = df2

    elif df2.empty:
        df_total = df1

    else:

        df_total = pd.merge(
            df1,
            df2,
            on=["number", "date"],
            how="outer"
        )

    # ===============================
    # MPC 周期
    # ===============================
    df_total[["MPC_period", "MPC_U", "MPC_H"]] = df_total["number"].apply(
        lambda n: pd.Series(query_period_by_number_H(int(float(n))))
    )

    print(df_total.head())

    # ===============================
    # best period
    # ===============================
    # 最佳周期由新的 recommend_periods() 确定
    df_total["best_period"] = np.nan

    # ===============================
    # 平均星等
    # 优先 cleaned，无 cleaned 时使用 recovered
    # ===============================
    df_total["mean_mag"] = np.nan

    if "mean_mag_cleaned" in df_total.columns:
        df_total["mean_mag"] = pd.to_numeric(
            df_total["mean_mag_cleaned"],
            errors="coerce"
        )

    if "mean_mag_recovered" in df_total.columns:
        recovered_mean = pd.to_numeric(
            df_total["mean_mag_recovered"],
            errors="coerce"
        )

        df_total["mean_mag"] = df_total["mean_mag"].fillna(
            recovered_mean
        )

    # ===============================
    # 列排序
    # ===============================
    ordered_cols = [
        "number",
        "date",

        # 最终 Fourier 周期
        "P_refined",
        "P_err_low",
        "P_err_high",
        "P_err_mean",
        "amp_P",
        "mean_mag",

        # LS 周期
        "LS_period_hours_cleaned",
        "LS_period_hours_recovered",

        # PDM 周期
        "PDM_best_period_hours_cleaned",
        "PDM_best_period_hours_recovered",

        # MPC 参考
        "MPC_period",
        "MPC_U",
        "MPC_H"
    ]

    # 新增：确保所有列存在
    for col in ordered_cols:
        if col not in df_total.columns:
            df_total[col] = np.nan

    # 按指定顺序排列
    df_total = df_total[ordered_cols]

    # 原有排序
    df_total = df_total.sort_values(
        ["number", "date"]
    ).reset_index(drop=True)

    df_total["number"] = df_total["number"].astype(float).astype(int).astype(str)
    df_total["date"] = df_total["date"].astype(int).astype(str)


    print(df_total.head())


    # ===============================
    # 三个原始谱候选周期分别进行 P-only Fourier 拟合
    # 不进行 2P 拟合或 P/2P 模型比较
    # 保持原有 best_period 流程不变
    # ===============================
    candidate_dir = result_folder / "period_analysis" / "local_fourier_candidates"
    candidate_dir.mkdir(parents=True, exist_ok=True)
    candidate_rows = []

    for date, mode, csv_file, candidates in candidate_jobs:
        if not candidates:
            continue

        try:
            source_df = pd.read_csv(csv_file, sep="\t")

            if "relative_jd_emit" in source_df.columns:
                time = pd.to_numeric(
                    source_df["relative_jd_emit"], errors="coerce"
                )
            else:
                jd = pd.to_numeric(source_df["JD_emit"], errors="coerce")
                time = jd - jd.min()

            mag = pd.to_numeric(source_df["mag"], errors="coerce")

            mag_err = (
                pd.to_numeric(source_df["mag_err"], errors="coerce")
                if "mag_err" in source_df.columns
                else None
            )

            valid = time.notna() & mag.notna()

            time = time[valid]
            mag = mag[valid]

            if mag_err is not None:
                mag_err = mag_err[valid]

            matching = df_total[
                df_total["date"].astype(str) == str(date)
            ]

            if matching.empty:
                print(f"⚠️ {date} 未找到 MPC 对应记录，跳过候选折叠")
                continue

            mpc_row = matching.iloc[0]

            MPC_period = mpc_row.get("MPC_period")
            MPC_U = mpc_row.get("MPC_U")
            MPC_H = mpc_row.get("MPC_H")

            # ===============================
            # 三个候选周期独立拟合
            # ===============================
            for rank, candidate in enumerate(candidates, 1):

                period = candidate["candidate_period"]

                # 每个候选周期独立保存
                rank_dir = candidate_dir / mode / f"candidate_{rank}"
                rank_dir.mkdir(parents=True, exist_ok=True)

                save_path = (
                    rank_dir /
                    f"{number}_{date}_{mode}_candidate_{rank}_phase.png"
                )

                record = dict(
                    number=str(number),
                    date=str(date),
                    mode=mode,
                    rank=rank,
                    initial_period=candidate["initial_period"],
                    candidate_period=period,
                    source=candidate["source"],
                    strength=candidate["strength"],
                    prominence=candidate["prominence"],
                    relative_prominence=candidate["relative_prominence"],
                    LS_period=candidate["LS_period"],
                    PDM_period=candidate["PDM_period"],
                    LS_power=candidate["LS_power"],
                    PDM_theta=candidate["PDM_theta"],
                    support_count=candidate["support_count"],
                    plot_path=str(save_path)
                )

                try:
                    # ===============================
                    # 仅拟合候选周期自身的 P
                    # ===============================
                    (
                        P_refined,
                        P_err_low,
                        P_err_high,
                        fit_metrics
                    ) = phase_fold_and_plot_P_only(
                        time,
                        mag,
                        period,
                        MPC_period,
                        MPC_U,
                        MPC_H,
                        save_path,
                        (
                            f"{number} {date} {mode} "
                            f"candidate {rank} P={period:.4f}h"
                        ),
                        mag_err
                    )

                    record.update(fit_metrics)

                    record["period_shift_ratio"] = (
                        abs(P_refined - period) / period
                        if np.isfinite(P_refined)
                        else np.nan
                    )

                    record.update(
                        P_refined=P_refined,
                        P_err_low=P_err_low,
                        P_err_high=P_err_high,
                        status="success" if np.isfinite(P_refined) else "unrefined"
                    )

                    print(
                        f"✅ {date} {mode} candidate {rank}: "
                        f"{period:.5f} h -> P_refined={P_refined:.5f} h"
                    )

                except Exception as fit_error:

                    record.update(
                        status="failed",
                        error=str(fit_error)
                    )

                    print(
                        f"❌ {date} {mode} candidate {rank} "
                        f"折叠失败: {fit_error}"
                    )

                candidate_rows.append(record)

        except Exception as load_error:
            print(
                f"❌ {date} {mode} 候选数据读取失败: {load_error}"
            )

    # ===============================
    # 保存三个候选周期的结果
    # ===============================

    if candidate_rows:

        candidate_table = pd.DataFrame(candidate_rows)

        # ===============================
        # 第一步、第二步：
        # 同一观测夜、同一模式下评价和排序
        # ===============================

        candidate_table = rank_local_candidates(
            candidate_table
        )

        # ===============================
        # 第三步：
        # cleaned/recovered 周期一致性
        # 以及整数比例歧义检查
        # ===============================

        recommended_table = recommend_periods(
            candidate_table,
            same_tol=0.05
        )


        # ==========================================
        # 新方案结果写回原总表 df_total
        # ==========================================

        for _, rec in recommended_table.iterrows():

            date = str(rec["date"])

            row_mask = (
                df_total["date"].astype(str) == date
            )

            if not row_mask.any():
                continue

            # 无有效推荐周期时保留 NaN
            if not np.isfinite(rec["recommended_period"]):
                continue

            best_rows = candidate_table[
                (candidate_table["date"].astype(str) == date)
                & (candidate_table["mode"] == "cleaned")
                & (candidate_table["local_rank"] == 1)
            ]

            if best_rows.empty:
                continue

            best = best_rows.iloc[0]

            P_best = float(best["P_refined"])

            err_low = pd.to_numeric(
                best["P_err_low"], errors="coerce"
            )

            err_high = pd.to_numeric(
                best["P_err_high"], errors="coerce"
            )

            amp = pd.to_numeric(
                best["fit_amplitude"], errors="coerce"
            )

            if np.isfinite(err_low) and np.isfinite(err_high):
                err_mean = (abs(err_low) + abs(err_high)) / 2.0
            else:
                err_mean = np.nan

            # 原有字段：改为保存新方案结果
            df_total.loc[row_mask, "P_refined"] = P_best
            df_total.loc[row_mask, "P_err_low"] = err_low
            df_total.loc[row_mask, "P_err_high"] = err_high
            df_total.loc[row_mask, "P_err_mean"] = err_mean
            df_total.loc[row_mask, "amp_P"] = amp

            print(
                f"✅ {date} 最佳周期: "
                f"P={P_best:.4f} ± {err_mean:.4f} h, "
                f"Δm={amp:.3f} mag"
            )



        # ==========================================
        # 每个观测夜保存 cleaned 最佳周期图
        # 直接复制同一次拟合生成的简洁版图片
        # ==========================================

        import shutil

        best_plot_dir = candidate_dir / "best_period"
        best_plot_dir.mkdir(parents=True, exist_ok=True)

        for _, rec in recommended_table.iterrows():

            date = str(rec["date"])

            if not np.isfinite(rec["recommended_period"]):
                continue

            # cleaned 中最终排名第一的候选
            best_rows = candidate_table[
                (candidate_table["date"].astype(str) == date)
                & (candidate_table["mode"] == "cleaned")
                & (candidate_table["local_rank"] == 1)
            ]

            if best_rows.empty:
                continue

            best = best_rows.iloc[0]

            # 原始 Candidate 图片路径
            original_path = Path(best["plot_path"])

            # 同一次 Fourier 拟合生成的简洁版
            simple_path = (
                original_path.parent /
                f"{original_path.stem}_simple.png"
            )

            if not simple_path.exists():
                print(f"⚠️ 最佳周期简洁图不存在: {simple_path}")
                continue

            # 最终最佳周期图片
            save_path = (
                best_plot_dir /
                f"{number}_{date}_best_period.png"
            )

            shutil.copy2(simple_path, save_path)

            print(
                f"✅ {date} cleaned 最佳周期图: "
                f"P={float(best['P_refined']):.4f} h "
                f"-> {save_path}"
            )


        # ===============================
        # 保存所有候选周期的评价结果
        # ===============================

        candidate_table.to_csv(
            candidate_dir / f"{number}_three_candidates_P_only.csv",
            index=False
        )

        # ===============================
        # 保存每个观测夜推荐的最佳周期
        # ===============================

        recommended_table.to_csv(
            candidate_dir / f"{number}_recommended_periods.csv",
            index=False
        )

        # ===============================
        # 打印最终推荐结果
        # ===============================

        print("\n========== Recommended periods ==========")

        print(
            recommended_table.to_string(index=False)
        )

        # 每个候选周期单独保存 CSV
        # cleaned 和 recovered 分开保存
        for mode in ("cleaned", "recovered"):

            mode_table = candidate_table[
                candidate_table["mode"] == mode
            ]

            if mode_table.empty:
                continue

            mode_dir = candidate_dir / mode
            mode_dir.mkdir(parents=True, exist_ok=True)

            # 保存该模式所有候选周期
            mode_table.to_csv(
                mode_dir / f"{number}_{mode}_three_candidates.csv",
                index=False
            )

            # 每个候选周期单独保存
            for rank in (1, 2, 3):

                rank_table = mode_table[
                    mode_table["rank"] == rank
                ]

                if rank_table.empty:
                    continue

                rank_dir = mode_dir / f"candidate_{rank}"
                rank_dir.mkdir(parents=True, exist_ok=True)

                rank_table.to_csv(
                    rank_dir / f"{number}_{mode}_candidate_{rank}_results.csv",
                    index=False
                )


    # ==========================================
    # Multi-night P-only period analysis
    # 单夜结果已经在前面完成，这里只处理多夜合并
    # ==========================================

    phase_folder = result_folder / "period_analysis"
    phase_folder.mkdir(parents=True, exist_ok=True)

    multi_cols = [
        "P_refined_multi",
        "P_err_low_multi",
        "P_err_high_multi",
        "P_err_mean_multi",
        "amp_P_multi",
        "mean_mag_multi"
    ]

    for col in multi_cols:
        if col not in df_total.columns:
            df_total[col] = np.nan

    # 仅合并已经得到有效单夜最佳周期的观测夜
    valid_nights = df_total[
        pd.to_numeric(
            df_total["P_refined"], errors="coerce"
        ).notna()
    ].copy()

    if valid_nights["date"].nunique() > 1:

        print("\n========== Multi-night P-only analysis ==========")

        time_all = []
        mag_all = []
        err_all = []
        used_dates = []
        night_spans = []

        # ==========================================
        # 读取多夜数据
        # ==========================================

        for _, row in valid_nights.iterrows():

            date = str(row["date"])

            files = sorted(
                result_folder.glob(f"{date}*_cleaned.dat")
            )

            if not files:
                print(f"⚠️ {date} 没有 cleaned 数据，跳过")
                continue

            if len(files) > 1:
                print(
                    f"⚠️ {date} 存在多个 cleaned 文件，"
                    f"使用 {files[0].name}"
                )

            try:
                df_multi = pd.read_csv(files[0], sep="\t")

                if "JD_emit" not in df_multi.columns:
                    print(f"⚠️ {date} 缺少 JD_emit")
                    continue

                time = pd.to_numeric(
                    df_multi["JD_emit"], errors="coerce"
                ).to_numpy(dtype=float)

                mag = pd.to_numeric(
                    df_multi["mag"], errors="coerce"
                ).to_numpy(dtype=float)

                if "mag_err" in df_multi.columns:
                    err = pd.to_numeric(
                        df_multi["mag_err"], errors="coerce"
                    ).to_numpy(dtype=float)
                else:
                    err = np.full(len(mag), np.nan)

                mask = np.isfinite(time) & np.isfinite(mag)

                time = time[mask]
                mag = mag[mask]
                err = err[mask]

                if len(time) < 60:
                    print(f"⚠️ {date} 有效数据不足60个点")
                    continue

                time_all.append(time)
                mag_all.append(mag)
                err_all.append(err)
                used_dates.append(date)
                night_spans.append(float(np.max(time) - np.min(time)))

                print(f"✅ {date}: {len(time)} points")

            except Exception as e:
                print(f"❌ {date} 多夜数据读取失败: {e}")

        # ==========================================
        # 合并数据，重新搜索周期
        # ==========================================

        if len(used_dates) >= 2:

            try:
                time_all = np.concatenate(time_all)
                mag_all = np.concatenate(mag_all)
                err_all = np.concatenate(err_all)

                # 多夜平均星等：所有有效 cleaned 测光点的算术平均
                mean_mag_multi = float(np.mean(mag_all))

                # 保持时间单位为天
                relative_epoch = pd.Series(
                    time_all - np.min(time_all),
                    dtype=float
                )

                mag_all = pd.Series(mag_all, dtype=float)
                err_all = pd.Series(err_all, dtype=float)

                # 多夜 LS/PDM/FFT
                ls_multi = Period_analysis_LS_2(
                    relative_epoch, mag_all
                )

                pdm_multi = Period_analysis_PDM(
                    relative_epoch, mag_all
                )

                fft_multi = Period_analysis_FFT_2(
                    relative_epoch, mag_all
                )

                # 沿用现有候选周期提取函数
                candidates_multi = select_local_fourier_candidates(
                    relative_epoch,
                    mag_all,
                    ls_multi,
                    pdm_multi
                )

                print(
                    f"多夜合并: {len(used_dates)} nights, "
                    f"{len(mag_all)} points, "
                    f"{len(candidates_multi)} candidates"
                )

                multi_dir = phase_folder / "multinight"
                multi_dir.mkdir(parents=True, exist_ok=True)

                multi_rows = []

                mpc_row = valid_nights.iloc[0]

                # ==========================================
                # 每个候选周期独立 P-only 拟合
                # ==========================================

                for rank, candidate in enumerate(
                    candidates_multi, 1
                ):

                    period = candidate["candidate_period"]

                    save_path = (
                        multi_dir /
                        f"{number}_multinight_candidate_{rank}.png"
                    )

                    record = dict(
                        number=str(number),
                        date="multinight",
                        mode="cleaned",
                        rank=rank,
                        initial_period=candidate["initial_period"],
                        candidate_period=period,
                        source=candidate["source"],
                        strength=candidate["strength"],
                        prominence=candidate["prominence"],
                        relative_prominence=candidate["relative_prominence"],
                        LS_period=candidate["LS_period"],
                        PDM_period=candidate["PDM_period"],
                        LS_power=candidate["LS_power"],
                        PDM_theta=candidate["PDM_theta"],
                        support_count=candidate["support_count"],
                        plot_path=str(save_path)
                    )

                    try:
                        # 仅当所有误差均有效时传入
                        fit_err = (
                            err_all
                            if np.all(
                                np.isfinite(err_all) & (err_all > 0)
                            )
                            else None
                        )

                        (
                            P_refined,
                            P_err_low,
                            P_err_high,
                            fit_metrics
                        ) = phase_fold_and_plot_P_only(
                            relative_epoch,
                            mag_all,
                            period,
                            mpc_row.get("MPC_period"),
                            mpc_row.get("MPC_U"),
                            mpc_row.get("MPC_H"),
                            save_path,
                            (
                                f"{number} multinight cleaned "
                                f"candidate {rank} P={period:.4f}h"
                            ),
                            fit_err
                        )

                        record.update(fit_metrics)

                        # 用各晚实际观测时长之和计算多夜覆盖比
                        if np.isfinite(P_refined) and P_refined > 0:
                            record["coverage_ratio"] = (
                                sum(night_spans) * 24.0 / P_refined
                            )
                        else:
                            record["coverage_ratio"] = np.nan

                        record["period_shift_ratio"] = (
                            abs(P_refined - period) / period
                            if np.isfinite(P_refined)
                            else np.nan
                        )

                        record.update(
                            P_refined=P_refined,
                            P_err_low=P_err_low,
                            P_err_high=P_err_high,
                            status="success"
                        )

                    except Exception as e:
                        record.update(
                            status="failed",
                            error=str(e)
                        )
                        print(
                            f"❌ Multi-night candidate {rank}: {e}"
                        )

                    multi_rows.append(record)

                # ==========================================
                # 多夜候选排名及最佳周期
                # ==========================================

                if multi_rows:

                    multi_table = pd.DataFrame(multi_rows)

                    multi_table = rank_local_candidates(
                        multi_table
                    )

                    multi_table.to_csv(
                        multi_dir /
                        f"{number}_multinight_candidates.csv",
                        index=False
                    )

                    best_rows = multi_table[
                        multi_table["local_rank"] == 1
                    ]

                    if not best_rows.empty:

                        best = best_rows.iloc[0]

                        P_multi = float(best["P_refined"])

                        err_low = pd.to_numeric(
                            best["P_err_low"], errors="coerce"
                        )

                        err_high = pd.to_numeric(
                            best["P_err_high"], errors="coerce"
                        )

                        err_mean = (
                            (abs(err_low) + abs(err_high)) / 2
                            if np.isfinite(err_low)
                            and np.isfinite(err_high)
                            else np.nan
                        )

                        amp_multi = pd.to_numeric(
                            best["fit_amplitude"],
                            errors="coerce"
                        )

                        # 保留原总表的多夜结果字段
                        df_total["P_refined_multi"] = P_multi
                        df_total["P_err_low_multi"] = err_low
                        df_total["P_err_high_multi"] = err_high
                        df_total["P_err_mean_multi"] = err_mean
                        df_total["amp_P_multi"] = amp_multi
                        df_total["mean_mag_multi"] = mean_mag_multi

                        # 原 2P 多夜字段不再使用
                        for col in (
                            "P2_refined_multi",
                            "P2_err_low_multi",
                            "P2_err_high_multi",
                            "amp_2P_multi"
                        ):
                            df_total[col] = np.nan

                        # 复制最佳候选图
                        import shutil

                        original_path = Path(best["plot_path"])
                        simple_path = (
                            original_path.parent /
                            f"{original_path.stem}_simple.png"
                        )

                        if simple_path.exists():
                            shutil.copy2(
                                simple_path,
                                multi_dir /
                                f"{number}_multinight_best_period.png"
                            )
                        elif original_path.exists():
                            shutil.copy2(
                                original_path,
                                multi_dir /
                                f"{number}_multinight_best_period.png"
                            )

                        print(
                            f"✅ Multi-night: "
                            f"P={P_multi:.4f} ± {err_mean:.4f} h, "
                            f"Δm={amp_multi:.3f} mag"
                        )

                    else:
                        print("⚠️ 多夜没有通过排名条件的候选周期")

                else:
                    print("⚠️ 多夜没有可用的拟合结果")

            except Exception as e:
                print(f"❌ Multi-night analysis failed: {e}")

        else:
            print("⚠️ 有效观测夜不足2晚，跳过合并")

    else:
        print("⚠️ 不足2晚有效单夜周期，跳过多夜拟合")


    # ===============================
    # 写 log
    # ===============================

    # 1. 单夜日志：删除所有多夜字段
    # ===============================
    # 单夜日志
    # ===============================

    df_single_log = df_total[ordered_cols].copy()

    update_log(log_path, df_single_log)

    # 2. 多夜日志：只保存成功拟合的多夜结果
    if (
        "P_refined_multi" in df_total.columns
        and df_total["P_refined_multi"].notna().any()
    ):

        multi_cols = [
            "number",
            "date",
            "P_refined_multi",
            "P_err_low_multi",
            "P_err_high_multi",
            "P_err_mean_multi",
            "amp_P_multi",
            "mean_mag_multi",
            "MPC_period",
            "MPC_U",
            "MPC_H"
        ]

        df_multi_log = df_total.iloc[[0]][multi_cols].copy()
        df_multi_log["date"] = "multinight"

        update_log(multi_log_path, df_multi_log)

    print("✅ Period analysis finished")


def filter_all_asteroid_periods_ori(
    input_file,
    output_dir=None,
    min_period=1.0,
    max_period=10.0,
    max_rel_err=0.03,
    min_amp=0.10,
    max_amp=1.50,
    period_tol=0.10,):
    """
    对所有小行星最终周期进行统一筛选和排序。

    输入:
        原周期分析汇总日志 CSV/TSV

    输出:
        所有周期排序表
        A级周期
        B级周期
        C级周期
        A+B有效候选

    新增规则:
        P_refined < 3.0 h 的有效周期统一标记为不确定，
        归入 B 级，不直接删除，不修改周期值。

    不读取单颗小行星数据，不重新拟合。
    """

    input_file = Path(input_file)

    if output_dir is None:
        output_dir = input_file.parent / "period_quality"

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # ====================================
    # 1. 读取总表
    # ====================================

    df = pd.read_csv(
        input_file,
        sep="\t",
        dtype={"number": str, "date": str}
    )

    df.columns = [
        str(c).strip().replace("*", "")
        for c in df.columns
    ]

    required = [
        "number",
        "date",
        "P_refined",
        "amp_P",
    ]

    missing = [c for c in required if c not in df.columns]

    if missing:
        raise ValueError(f"缺少必要字段: {missing}")

    period_cols = [
        "LS_period_hours_cleaned",
        "LS_period_hours_recovered",
        "PDM_best_period_hours_cleaned",
        "PDM_best_period_hours_recovered",
    ]

    numeric_cols = [
        "P_refined",
        "P_err_low",
        "P_err_high",
        "P_err_mean",
        "amp_P",
        *period_cols,
    ]

    for col in numeric_cols:
        if col not in df.columns:
            df[col] = np.nan

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # ====================================
    # 2. 去除完全重复记录
    # ====================================

    df = df.drop_duplicates().copy()

    # ====================================
    # 3. 周期误差
    # ====================================

    err = df["P_err_mean"].copy()

    fallback = (
        df["P_err_low"].abs()
        + df["P_err_high"].abs()
    ) / 2

    err = err.fillna(fallback)

    df["relative_error"] = np.where(
        np.isfinite(df["P_refined"])
        & (df["P_refined"] > 0),
        err.abs() / df["P_refined"],
        np.nan
    )

    # ====================================
    # 4. 单条记录评分
    # ====================================

    def evaluate(row):

        P = row["P_refined"]
        amp = row["amp_P"]
        rel_err = row["relative_error"]

        result = {
            "support_P": 0,
            "support_half": 0,
            "support_double": 0,
            "alias_flag": "INVALID",
            "quality_score": 0.0,
            "quality_grade": "C",
            "selection_reason": "",
        }

        if not np.isfinite(P) or P <= 0:
            result["selection_reason"] = "INVALID_PERIOD"
            return pd.Series(result)

        if P < min_period or P > max_period:
            result["selection_reason"] = "OUT_OF_RANGE"
            return pd.Series(result)

        score = 0.0
        reasons = []

        # -------------------------------
        # A. 周期误差：40分
        # -------------------------------

        if np.isfinite(rel_err):

            if rel_err <= 0.01:
                score += 40

            elif rel_err <= 0.02:
                score += 30

            elif rel_err <= max_rel_err:
                score += 20

            elif rel_err <= 0.05:
                score += 10
                reasons.append("LARGE_PERIOD_ERROR")

            else:
                reasons.append("LARGE_PERIOD_ERROR")

        else:
            reasons.append("ERROR_MISSING")

        # -------------------------------
        # B. LS/PDM 一致性：30分
        # -------------------------------

        support_p = 0
        support_half = 0
        support_double = 0

        for col in period_cols:

            Pi = row[col]

            if not np.isfinite(Pi) or Pi <= 0:
                continue

            if abs(Pi - P) / P <= period_tol:
                support_p += 1

            if abs(Pi - P / 2) / (P / 2) <= period_tol:
                support_half += 1

            if abs(Pi - 2 * P) / (2 * P) <= period_tol:
                support_double += 1

        result["support_P"] = support_p
        result["support_half"] = support_half
        result["support_double"] = support_double

        if support_p >= 2:
            score += 30

        elif support_p == 1:
            score += 20

        else:
            reasons.append("NO_PERIOD_SUPPORT")

        # -------------------------------
        # C. 振幅：20分
        # -------------------------------

        if np.isfinite(amp):

            if 0.1 <= amp <= 1.0:
                score += 20

            elif 0.05 <= amp < 0.1:
                score += 10
                reasons.append("LOW_AMPLITUDE")

            elif 1.0 < amp <= max_amp:
                score += 15

            elif amp > max_amp:
                score += 5
                reasons.append("HIGH_AMPLITUDE")

            else:
                reasons.append("LOW_AMPLITUDE")

        else:
            reasons.append("AMP_MISSING")

        # -------------------------------
        # D. 倍周期歧义：10分
        # -------------------------------

        if support_half > 0 or support_double > 0:

            result["alias_flag"] = "ALIAS"
            reasons.append("PERIOD_ALIAS")

        elif support_p > 0:

            result["alias_flag"] = "SUPPORTED"
            score += 10

        else:
            result["alias_flag"] = "UNSUPPORTED"

        # -------------------------------
        # E. 综合分类
        # -------------------------------

        result["quality_score"] = score

        # ====================================
        # 新增：小于3小时的周期标记为不确定
        # ====================================

        if P < 3.0:

            result["quality_grade"] = "B"

            reasons.append(
                "SHORT_PERIOD_UNCERTAIN"
            )

            result["selection_reason"] = ";".join(
                reasons
            )

        elif not reasons and score >= 60:

            result["quality_grade"] = "A"
            result["selection_reason"] = "PASS"

        else:

            result["quality_grade"] = "B"
            result["selection_reason"] = ";".join(
                reasons
            )

        return pd.Series(result)

    # ====================================
    # 5. 全样本计算
    # ====================================

    evaluated = df.apply(evaluate, axis=1)

    df = pd.concat(
        [df, evaluated],
        axis=1
    )

    # ====================================
    # 6. 全样本排序
    # ====================================

    grade_order = {
        "A": 0,
        "B": 1,
        "C": 2,
    }

    df["_grade_order"] = df["quality_grade"].map(
        grade_order
    )

    df = df.sort_values(
        [
            "_grade_order",
            "quality_score",
            "relative_error",
        ],
        ascending=[True, False, True],
        na_position="last",
        kind="stable",
    )

    df = df.drop(
        columns="_grade_order"
    ).reset_index(drop=True)

    # 全样本排名
    df.insert(
        0,
        "quality_rank",
        np.arange(1, len(df) + 1)
    )

    # ====================================
    # 7. 保存结果
    # ====================================

    df.to_csv(
        output_dir / "all_asteroids_ranked.txt",
        sep="\t",
        index=False,
        header=True,
        na_rep="NaN"
    )

    for grade in ["A", "B", "C"]:

        subset = df[
            df["quality_grade"] == grade
        ]

        subset.to_csv(
            output_dir / f"asteroids_grade_{grade}.txt",
            sep="\t",
            index=False,
            header=True,
            na_rep="NaN"
        )

    df[
        df["quality_grade"].isin(["A", "B"])
    ].to_csv(
        output_dir / "asteroids_valid_candidates.txt",
        sep="\t",
        index=False,
        header=True,
        na_rep="NaN"
    )

    # ====================================
    # 8. 统计
    # ====================================

    print("\n========== 全部小行星周期筛选 ==========")

    print(f"总记录数: {len(df)}")
    print(f"不同小行星数: {df['number'].nunique()}")

    for grade in ["A", "B", "C"]:

        subset = df[df["quality_grade"] == grade]

        print(
            f"{grade}级: {len(subset)} 条记录, "
            f"{subset['number'].nunique()} 颗小行星"
        )

    print("\n========== 可信度最高的前20条 ==========")

    show_cols = [
        "number",
        "date",
        "P_refined",
        "relative_error",
        "amp_P",
        "support_P",
        "alias_flag",
        "quality_score",
        "quality_grade",
    ]

    print(
        df[show_cols].head(20).to_string(index=False)
    )

    print(f"\n结果保存至: {output_dir}")

    return df


def filter_all_asteroid_periods(
    input_file,
    output_dir=None,
    min_period=1.0,
    max_period=10.0,
    max_rel_err=0.03,
    min_amp=0.10,
    max_amp=1.50,
    period_tol=0.10,):
    """
    对所有小行星最终周期进行统一筛选和排序。

    输入:
        含 span_hr、span_period_ratio、npts 的
        周期分析汇总日志 CSV/TSV

    输出:
        所有周期排序表
        A级周期
        B级周期
        C级周期
        A+B有效候选

    评分规则（100分）:
        周期误差       30分
        LS/PDM一致性   25分
        观测时长       25分
        振幅           10分
        倍频歧义       10分

    分类:
        A: score >= 75，且没有关键异常
        B: score >= 50，或存在需要复核的异常
        C: score < 50，或周期无效

    特殊规则:
        P_refined < 3.0 h 的有效周期统一归入 B 级。
        不删除记录，不修改周期值。

    不读取单颗小行星数据，不重新拟合。
    """

    input_file = Path(input_file)

    if output_dir is None:
        output_dir = input_file.parent / "period_quality"

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # ====================================
    # 1. 读取总表
    # ====================================

    # 自动兼容 TSV / CSV
    df = pd.read_csv(
        input_file,
        sep=None,
        engine="python",
        dtype={
            "number": str,
            "date": str,
        },
    )

    df.columns = [
        str(c).strip().replace("*", "")
        for c in df.columns
    ]

    required = [
        "number",
        "date",
        "P_refined",
        "amp_P",
    ]

    missing = [
        c for c in required
        if c not in df.columns
    ]

    if missing:
        raise ValueError(
            f"缺少必要字段: {missing}"
        )

    # 编号和日期标准化
    def normalize_number(value):

        try:
            return str(int(float(value)))

        except (ValueError, TypeError, OverflowError):
            return str(value).strip()

    def normalize_date(value):

        if pd.isna(value):
            return ""

        value = str(value).strip()

        if value.lower() in ["nan", "none", ""]:
            return ""

        if value.lower() == "multinight":
            return "multinight"

        try:
            return str(int(float(value)))

        except (ValueError, TypeError, OverflowError):
            return value

    df["number"] = df["number"].map(
        normalize_number
    )

    df["date"] = df["date"].map(
        normalize_date
    )

    period_cols = [
        "LS_period_hours_cleaned",
        "LS_period_hours_recovered",
        "PDM_best_period_hours_cleaned",
        "PDM_best_period_hours_recovered",
    ]

    numeric_cols = [
        "P_refined",
        "P_err_low",
        "P_err_high",
        "P_err_mean",
        "amp_P",
        "span_hr",
        "span_period_ratio",
        "npts",
        "MPC_period",
        "MPC_U",
        "MPC_H",
        "mean_mag",
        *period_cols,
    ]

    for col in numeric_cols:

        if col not in df.columns:
            df[col] = np.nan

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # ====================================
    # 2. 去除完全重复记录
    # ====================================

    df = df.drop_duplicates().copy()

    # ====================================
    # 2.1 生成单夜组合图 source 路径
    # ====================================

    IMAGE_ROOT = Path(
        "/mnt/nfs2/TMTS-asteroids/sfft_test"
    )

    if "source_folder" not in df.columns:
        raise ValueError("缺少 source_folder 列")

    def build_source(row):

        number = str(row["number"]).strip()
        date = str(row["date"]).strip()
        folder = str(row["source_folder"]).strip()

        if (
            not number.isdigit()
            or len(date) != 8
            or not date.isdigit()
            or not folder
            or folder.lower() == "nan"
        ):
            return ""

        image_path = (
            IMAGE_ROOT
            / folder
            / number
            / "period_analysis"
            / "local_fourier_candidates"
            / "cleaned"
            / f"{number}_{date}_cleaned_candidates_summary.png"
        )

        return str(image_path)

    df["source"] = df.apply(
        build_source,
        axis=1
    )

    # 检查图片是否存在
    df["source_exists"] = df["source"].map(
        lambda p: Path(p).is_file() if p else False
    )

    # ====================================
    # 2.2 生成三个候选周期 CSV 路径
    # ====================================

    def build_candidates_source(row):

        source = str(row["source"]).strip()
        number = str(row["number"]).strip()

        if not source or not number.isdigit():
            return ""

        csv_path = (
            Path(source).parent
            / f"{number}_cleaned_three_candidates.csv"
        )

        return str(csv_path)

    df["candidates_source"] = df.apply(
        build_candidates_source,
        axis=1
    )

    df["candidates_exists"] = df["candidates_source"].map(
        lambda p: Path(p).is_file() if p else False
    )

    # ====================================
    # 3. 周期误差
    # ====================================

    err = df["P_err_mean"].copy()

    # 仅在两侧误差均有效时使用平均值
    fallback = (
        df["P_err_low"].abs()
        + df["P_err_high"].abs()
    ) / 2

    err = err.fillna(fallback)

    valid_period = (
        np.isfinite(df["P_refined"])
        & (df["P_refined"] > 0)
    )

    df["relative_error"] = np.where(
        valid_period,
        err.abs() / df["P_refined"],
        np.nan
    )

    # ====================================
    # 4. 观测时长与周期之比
    # ====================================

    # 保留原始表格中的 ratio
    df["span_period_ratio_original"] = (
        df["span_period_ratio"].copy()
    )

    # 优先根据 span_hr 和当前 P_refined 计算
    # 保证观测时长与最终周期对应
    computed_ratio = np.where(
        np.isfinite(df["span_hr"])
        & (df["span_hr"] > 0)
        & valid_period,
        df["span_hr"] / df["P_refined"],
        np.nan
    )

    computed_ratio = pd.Series(
        computed_ratio,
        index=df.index
    )

    # 无法重新计算时使用原有 ratio
    df["span_period_ratio"] = (
        computed_ratio.fillna(
            df["span_period_ratio"]
        )
    )

    # ====================================
    # 5. 单条记录评分
    # ====================================

    def evaluate(row):

        P = row["P_refined"]
        amp = row["amp_P"]
        rel_err = row["relative_error"]
        span_ratio = row["span_period_ratio"]
        npts = row["npts"]

        result = {
            "support_P": 0,
            "support_half": 0,
            "support_double": 0,
            "alias_flag": "INVALID",
            "quality_score": 0.0,
            "quality_grade": "C",
            "selection_reason": "",
        }

        # -------------------------------
        # 检查周期有效性
        # -------------------------------

        if not np.isfinite(P) or P <= 0:

            result["selection_reason"] = (
                "INVALID_PERIOD"
            )

            return pd.Series(result)

        if P < min_period or P > max_period:

            result["selection_reason"] = (
                "OUT_OF_RANGE"
            )

            return pd.Series(result)

        score = 0.0
        reasons = []

        # -------------------------------
        # A. 周期误差：30分
        # -------------------------------

        if np.isfinite(rel_err):

            if rel_err <= 0.01:
                score += 30

            elif rel_err <= 0.02:
                score += 23

            elif rel_err <= max_rel_err:
                score += 15

            elif rel_err <= 0.05:
                score += 7
                reasons.append(
                    "LARGE_PERIOD_ERROR"
                )

            else:
                reasons.append(
                    "LARGE_PERIOD_ERROR"
                )

        else:

            reasons.append(
                "ERROR_MISSING"
            )

        # -------------------------------
        # B. LS/PDM一致性：25分
        # -------------------------------

        support_p = 0
        support_half = 0
        support_double = 0

        valid_methods = 0

        for col in period_cols:

            Pi = row[col]

            if not np.isfinite(Pi) or Pi <= 0:
                continue

            valid_methods += 1

            if abs(Pi - P) / P <= period_tol:
                support_p += 1

            if abs(Pi - P / 2) / (P / 2) <= period_tol:
                support_half += 1

            if abs(Pi - 2 * P) / (2 * P) <= period_tol:
                support_double += 1

        result["support_P"] = support_p
        result["support_half"] = support_half
        result["support_double"] = support_double

        if support_p >= 2:

            score += 25

        elif support_p == 1:

            score += 15
            reasons.append(
                "WEAK_PERIOD_SUPPORT"
            )

        else:

            if valid_methods == 0:

                reasons.append(
                    "METHODS_MISSING"
                )

            else:

                reasons.append(
                    "NO_PERIOD_SUPPORT"
                )

        # -------------------------------
        # C. 观测时长：25分
        # -------------------------------

        if np.isfinite(span_ratio):

            if span_ratio >= 2.0:

                score += 25

            elif span_ratio >= 1.5:

                score += 20

            elif span_ratio >= 1.0:

                score += 12
                reasons.append(
                    "LIMITED_TIME_SPAN"
                )

            else:

                reasons.append(
                    "INSUFFICIENT_TIME_SPAN"
                )

        else:

            reasons.append(
                "SPAN_MISSING"
            )

        # -------------------------------
        # D. 振幅：10分
        # -------------------------------

        if np.isfinite(amp):

            if min_amp <= amp <= 1.0:

                score += 10

            elif 0.05 <= amp < min_amp:

                score += 5
                reasons.append(
                    "LOW_AMPLITUDE"
                )

            elif 1.0 < amp <= max_amp:

                score += 7

            elif amp > max_amp:

                score += 2
                reasons.append(
                    "HIGH_AMPLITUDE"
                )

            else:

                reasons.append(
                    "LOW_AMPLITUDE"
                )

        else:

            reasons.append(
                "AMP_MISSING"
            )

        # -------------------------------
        # E. 倍周期歧义：10分
        # -------------------------------

        if (
            support_half > 0
            or support_double > 0
        ):

            result["alias_flag"] = "ALIAS"

            reasons.append(
                "PERIOD_ALIAS"
            )

        elif support_p > 0:

            result["alias_flag"] = "SUPPORTED"

            score += 10

        else:

            result["alias_flag"] = "UNSUPPORTED"

        # -------------------------------
        # F. 观测点数检查
        # -------------------------------

        # npts 不单独计分
        # 只标记观测点数不足

        if not np.isfinite(npts):

            reasons.append(
                "NPTS_MISSING"
            )

        elif npts < 60:

            reasons.append(
                "LOW_NPTS"
            )

        # -------------------------------
        # G. 综合分类
        # -------------------------------

        result["quality_score"] = score

        # 影响 A 级判定的关键异常
        critical_flags = {
            "LARGE_PERIOD_ERROR",
            "ERROR_MISSING",
            "NO_PERIOD_SUPPORT",
            "METHODS_MISSING",
            "INSUFFICIENT_TIME_SPAN",
            "SPAN_MISSING",
            "PERIOD_ALIAS",
            "HIGH_AMPLITUDE",
            "AMP_MISSING",
            "LOW_NPTS",
            "NPTS_MISSING",
        }

        has_critical_flag = any(
            reason in critical_flags
            for reason in reasons
        )

        # ====================================
        # 小于3小时统一归入 B 级
        # ====================================

        if P < 3.0:

            result["quality_grade"] = "B"

            reasons.append(
                "SHORT_PERIOD_UNCERTAIN"
            )

        # ====================================
        # A级：高分且无关键异常
        # ====================================

        elif (
            score >= 75
            and not has_critical_flag
        ):

            result["quality_grade"] = "A"

        # ====================================
        # B级：中等质量或存在关键异常
        # ====================================

        elif score >= 50:

            result["quality_grade"] = "B"

        # 高分但存在关键异常，降为 B
        elif score >= 75 and has_critical_flag:

            result["quality_grade"] = "B"

        # ====================================
        # C级：低分
        # ====================================

        else:

            result["quality_grade"] = "C"

        if reasons:

            result["selection_reason"] = (
                ";".join(dict.fromkeys(reasons))
            )

        else:

            result["selection_reason"] = "PASS"

        return pd.Series(result)

    # ====================================
    # 6. 全样本计算
    # ====================================

    evaluated = df.apply(
        evaluate,
        axis=1
    )

    df = pd.concat(
        [df, evaluated],
        axis=1
    )

    # ====================================
    # 7. 全样本排序
    # ====================================

    grade_order = {
        "A": 0,
        "B": 1,
        "C": 2,
    }

    df["_grade_order"] = (
        df["quality_grade"].map(
            grade_order
        )
    )

    df = df.sort_values(
        [
            "_grade_order",
            "quality_score",
            "relative_error",
        ],
        ascending=[
            True,
            False,
            True,
        ],
        na_position="last",
        kind="stable",
    )

    df = df.drop(
        columns="_grade_order"
    ).reset_index(drop=True)

    # 全样本排名
    df.insert(
        0,
        "quality_rank",
        np.arange(1, len(df) + 1)
    )

    # ====================================
    # 8. 保存结果
    # ====================================

    # 全部周期
    df.to_csv(
        output_dir / "all_asteroids_ranked.txt",
        sep="\t",
        index=False,
        header=True,
        na_rep="NaN"
    )

    # A/B/C三级
    for grade in ["A", "B", "C"]:

        subset = df[
            df["quality_grade"] == grade
        ]

        subset.to_csv(
            output_dir / f"asteroids_grade_{grade}.txt",
            sep="\t",
            index=False,
            header=True,
            na_rep="NaN"
        )

    # A+B有效候选
    df[
        df["quality_grade"].isin(["A", "B"])
    ].to_csv(
        output_dir / "asteroids_valid_candidates.txt",
        sep="\t",
        index=False,
        header=True,
        na_rep="NaN"
    )

    # ====================================
    # 9. 统计
    # ====================================

    print(
        "\n========== 全部小行星周期筛选 =========="
    )

    print(f"总记录数: {len(df)}")

    print(
        f"不同小行星数: "
        f"{df['number'].nunique()}"
    )

    for grade in ["A", "B", "C"]:

        subset = df[
            df["quality_grade"] == grade
        ]

        print(
            f"{grade}级: {len(subset)} 条记录, "
            f"{subset['number'].nunique()} 颗小行星"
        )

    print(
        "\n========== 观测时长统计 =========="
    )

    ratio = df["span_period_ratio"]

    print(
        f"span/P < 1: "
        f"{(ratio < 1).sum()}"
    )

    print(
        f"1 <= span/P < 1.5: "
        f"{((ratio >= 1) & (ratio < 1.5)).sum()}"
    )

    print(
        f"1.5 <= span/P < 2: "
        f"{((ratio >= 1.5) & (ratio < 2)).sum()}"
    )

    print(
        f"span/P >= 2: "
        f"{(ratio >= 2).sum()}"
    )

    print(
        f"span/P 缺失: "
        f"{ratio.isna().sum()}"
    )

    print(
        "\n========== 短周期统计 =========="
    )

    short_mask = (
        np.isfinite(df["P_refined"])
        & (df["P_refined"] > 0)
        & (df["P_refined"] < 3.0)
    )

    print(
        f"P < 3 h: "
        f"{short_mask.sum()} 条记录"
    )

    print(
        "\n========== 可信度最高的前20条 =========="
    )

    show_cols = [
        "number",
        "date",
        "P_refined",
        "relative_error",
        "span_period_ratio",
        "npts",
        "amp_P",
        "support_P",
        "alias_flag",
        "quality_score",
        "quality_grade",
        "selection_reason",
    ]

    print(
        df[show_cols].head(20).to_string(
            index=False
        )
    )

    print(
        f"\n结果保存至: {output_dir}"
    )

    return df


# ====================================
# 主程序
# ====================================

if __name__ == "__main__":

    INPUT_FILE = ("/mnt/nfs2/TMTS-asteroids/logs/period_all_2_2P_ONLY_NEW_2_P_only_v2_with_span.txt")

    OUTPUT_DIR = (
        "/mnt/nfs2/TMTS-asteroids/logs/"
        "period_quality"
    )

    filter_all_asteroid_periods(
        input_file=INPUT_FILE,
        output_dir=OUTPUT_DIR,
    )


        
# if __name__ == "__main__":
    # logger = Logger(log_file)
    # sys.stdout = logger
    # sys.stderr = logger

    # for folder in Path("/mnt/nfs2/TMTS-asteroids/sfft_test/diff_dr2_2").iterdir():
    #     if folder.is_dir():
    #         number = folder.name
    #         print(f"Processing {number}")
    #         try:
    #             peroid_analysis_main_2(number, base_folder="/mnt/nfs2/TMTS-asteroids/sfft_test/diff_dr2_2")
    #         except Exception as e:
    #             print(f"Error processing {number}: {e}")
    #             continue

    # peroid_analysis_main_2(16572)
    # update_period_and_run()
    # query_period_by_number(101306)
    # period_consistency("/mnt/nfs2/TMTS-asteroids/logs/period_diff_dr2_2_2_2P_ONLY.txt")
    # copy_valid_sources()
    # period_analysis_main_2_valid(6810.0)
    # remove_period_analysis()

    # valid_folder = Path("/mnt/nfs2/TMTS-asteroids/sfft_test/diff_dr3_2")

    # for file in valid_folder.iterdir():
    #     if file.is_dir():
    #         number = file.name
    #         print(f"Processing {number}")
    #         try:
    #             period_analysis_main_2_valid_new_modified(number, base_folder=valid_folder)
    #         except Exception as e:
    #             print(f"Error processing {number}: {e}")
    #             continue

    # input_file = (
    #     LOG_FOLDER /
    #     "period_diff_dr_1904_2_2P_ONLY_NEW_2_P_only_v2.txt"
    # )

    # ranked_df = filter_all_asteroid_periods(
    #     input_file=input_file,
    #     output_dir=LOG_FOLDER / "all_asteroid_period_quality",
    # )

    # period_analysis_main_2_valid_new_corrected(490, base_folder=valid_folder)

    # period_analysis_main_2_valid_new(14465, base_folder=valid_folder)

    # period_analysis_main_2_valid_new_modified(45460, base_folder=valid_folder)

    # plot_match_count_statistics("/mnt/nfs2/TMTS-asteroids/logs/period_consistency_with_mpc.tsv")
    # copy_overlap_folders(
    #     overlap_file="/mnt/nfs2/TMTS-asteroids/sfft_test/compare_results/overlap.txt",

    #     src_root="/mnt/nfs2/TMTS-asteroids/sfft_test/valid",

    #     dst_root="/mnt/nfs2/TMTS-asteroids/sfft_test/valid_final",

    #     overwrite=True
    # )
