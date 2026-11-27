from astroquery.jplsbdb import SBDB
from astroquery.jplhorizons import Horizons
from astropy.time import Time
import astropy.units as u
import numpy as np


def query_asteroid_radec(
    target,
    epoch,
    location='216',   # 500 = 地心；也可用 MPC 台站编号，如 'C51'
    id_type='smallbody'
):
    """
    使用 JPL Horizons 查询小行星在指定历元的 RA / Dec

    参数
    ----
    target : str
        小行星编号 / 名称 / 临时编号
        例如: '111324', 'Apophis', '2023 AB'
    epoch : str or float
        历元
        - JD: 2460300.5
        - ISO: '2023-11-18T12:00:00'
    location : str
        观测点
        - '500'   : 地心
        - '399'   : 地球质心
        - 'C51'   : MPC 台站
    id_type : str
        一般用 'smallbody'

    返回
    ----
    dict
        ra_deg, dec_deg, ra_str, dec_str, delta, r, V
    """

    # ---- 处理历元 ----
    if isinstance(epoch, str):
        t = Time(epoch, scale='utc')
        epochs = t.jd
    else:
        epochs = epoch  # 直接 JD

    # ---- Horizons 查询 ----
    obj = Horizons(
        id=target,
        id_type=id_type,
        location=location,
        epochs=epochs
    )

    eph = obj.ephemerides()

    result = {
        "ra_deg": eph['RA'][0],        # deg
        "dec_deg": eph['DEC'][0],      # deg
        "ra_str": eph['RA'][0].to_string(unit=u.hour, sep=':'),
        "dec_str": eph['DEC'][0].to_string(unit=u.deg, sep=':'),
        "delta": eph['delta'][0],      # AU (地心距离)
        "r": eph['r'][0],              # AU (日心距离)
        "V": eph['V'][0] if 'V' in eph.colnames else None
    }

    return result


def query_period_by_number(number):
    """
    用 astroquery 从 JPL SBDB 查询小行星旋转周期（若存在）
    """
    try:
        # 查询 SBDB
        sb = SBDB.query(str(number), phys=True)

        phys = sb.get("phys_par", {})

        period = phys.get("rot_per")   # 自转周期（小时）
        H = phys.get("H")              # 绝对星等
        albedo = phys.get("albedo")    # 几何反照率
        U = phys.get("U")              # 质量不确定度

        print(f"=== Asteroid {number} ===")
        print(f"Rotational Period (hr): {period}")
        print(f"H: {H}")
        print(f"Albedo: {albedo}")
        print(f"Uncertainty (U): {U}")

        return period, U

    except Exception as e:
        print("查询失败：", e)
        return None, None

def query_period_by_number_H(number):

    try:

        sb = SBDB.query(str(number), phys=True)

        phys = sb.get("phys_par", {})

        period = phys.get("rot_per")
        H = phys.get("H")
        U = phys.get("U")

        # 转 float
        if hasattr(period, "value"):
            period = float(period.value)

        if H is not None:
            H = float(H)

        print(f"=== Asteroid {number} ===")
        print(f"Rotational Period (hr): {period}")
        print(f"H: {H}")
        print(f"Uncertainty (U): {U}")

        return period, U, H

    except Exception as e:
        print("查询失败：", e)
        return np.nan, np.nan, np.nan

if __name__ == "__main__":
    # 测试代码
    test_number = 1382
    query_period_by_number_H(test_number)
    # query_asteroid_radec('111324', 2460266.943423)