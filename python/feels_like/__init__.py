"""feels_like — 体感温度计算工具集

核心能力:
- UTCI(通用热气候指数)体感计算, 基于 marvell/utci(MIT, Bröde 官方 Fortran 实现的忠实移植)
- UTCI 10 级热应激中文分级
- 多源体感对比(UTCI / 风寒经验公式)
- 候温(5 日滑动均温)季节判定, 依据 QX/T 152-2012 思路

在线版: https://feels-like-calculator.netlify.app (纯静态, 本仓库 index.html)
"""
from .calculator import utci_feels_like, stress_category, pentad_season, multi_source_compare, wind_chill

__all__ = ["utci_feels_like", "stress_category", "pentad_season", "multi_source_compare", "wind_chill"]
__version__ = "0.1.0"
