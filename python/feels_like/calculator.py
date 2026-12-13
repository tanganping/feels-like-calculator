"""体感温度计算核心。

UTCI 数值计算依赖 marvell/utci 包(MIT License)——
Bröde 官方 Fortran 实现(Version a 0.002, Oct 2009)的精确 Python 翻译, 210 系数多项式。
本项目在其上提供中文分级、多源对比与季节判定等工程化封装。
"""
from __future__ import annotations

from utci import utci_approx, rh_to_vp

_STRESS_MIN = "极端冷应激"


def stress_category(utci: float) -> str:
    """UTCI(℃) -> 中文热应激等级。"""
    if utci > 46: return "极端热应激"
    if utci >= 38: return "很强热应激"
    if utci >= 32: return "强热应激"
    if utci >= 26: return "中等热应激"
    if utci >= 9: return "无热应激"
    if utci >= 0: return "轻微冷应激"
    if utci >= -13: return "中等冷应激"
    if utci >= -27: return "强冷应激"
    if utci >= -40: return "很强冷应激"
    return _STRESS_MIN


def utci_feels_like(ta: float, rh: float, va: float, tmrt: float | None = None) -> float:
    """计算 UTCI 体感温度(℃)。

    参数:
        ta:   气温(℃), -50 ~ 50
        rh:   相对湿度(%), 1 ~ 100
        va:   10 米高度风速(m/s), 0.5 ~ 17
        tmrt: 平均辐射温度(℃); 缺省取 ta(阴天/树荫近似)。
              晴天暴晒可取 ta+10 ~ ta+20。

    返回: UTCI 等效体感温度(℃)。参数超出有效域时抛 ValueError。
    """
    if not (-50 <= ta <= 50):
        raise ValueError(f"气温 {ta}℃ 超出 UTCI 有效范围 [-50, 50] ℃")
    if not (0.5 <= va <= 17):
        raise ValueError(f"风速 {va} m/s 超出有效范围 [0.5, 17] (10m 高度)")
    if not (1 <= rh <= 100):
        raise ValueError(f"湿度 {rh}% 超出有效范围 [1, 100]")
    tmrt = ta if tmrt is None else tmrt
    if not (ta - 30 <= tmrt <= ta + 70):
        raise ValueError(f"辐射温度 {tmrt}℃ 超出有效范围 [{ta - 30}, {ta + 70}] ℃")

    u = utci_approx(ta, rh_to_vp(ta, rh), tmrt, va)
    if u != u:  # NaN: 参数组合超出多项式有效域
        raise ValueError("参数组合超出 UTCI 多项式有效域")
    return float(u)


def wind_chill(ta: float, va: float) -> float:
    """风寒温度(℃, JAG/TWI 2001 加拿大-美国联合标准)。

    基于人脸散热实验的生理标定公式(Osczevski & Bluestein 2005, AMS),
    替代高风速下系统性失真的 Siple-Passel 老公式。
    适用: ta <= 10℃ 且 va >= 1.34 m/s(10m 高度)。
    """
    if ta > 10 or va < 1.34:
        raise ValueError("风寒指数仅适用于 ta <= 10℃ 且 va >= 1.34 m/s")
    v16 = va ** 0.16
    return 13.12 + 0.6215 * ta - 11.37 * v16 + 0.3965 * ta * v16


def multi_source_compare(ta: float, rh: float, va: float, tmrt: float | None = None) -> dict:
    """多口径体感对比: UTCI(标准) + 风寒经验公式(低温场景)。

    返回 dict, 含各口径结果与适用性说明, 便于理解"为什么不同 App 的体感不一样"。
    """
    out: dict = {"ta": ta, "rh": rh, "va": va, "tmrt": tmrt or ta}
    out["utci"] = utci_feels_like(ta, rh, va, tmrt)
    out["utci_category"] = stress_category(out["utci"])
    if ta <= 10 and va >= 1.34:
        out["wind_chill"] = wind_chill(ta, va)
        out["wind_chill_note"] = "风寒温度(JAG/TWI 2001 标准, 人脸散热标定)"
    return out


def pentad_season(daily_means: list[float]) -> dict:
    """候温季节判定(基于 5 日滑动平均气温, QX/T 152-2012 思路)。

    中国气象季节划分标准: 5 日滑动均温 >= 22℃ 为夏, < 10℃ 为冬,
    10~22℃ 之间按均温走势分春(上升段)/秋(下降段)。

    参数: daily_means — 最近至少 10 天的日平均气温(℃), 按时间升序。
    返回: {"season": "春|夏|秋|冬", "t5": 最近5日均温, "prev_t5": 前5日均温}
    """
    if len(daily_means) < 10:
        raise ValueError("需要至少 10 天的日均温序列")
    t5 = sum(daily_means[-5:]) / 5.0
    prev_t5 = sum(daily_means[-10:-5]) / 5.0

    if t5 >= 22:
        season = "夏"
    elif t5 < 10:
        season = "冬"
    else:
        season = "春" if t5 >= prev_t5 else "秋"

    return {"season": season, "t5": round(t5, 1), "prev_t5": round(prev_t5, 1),
            "trend": "升温" if t5 >= prev_t5 else "降温"}
