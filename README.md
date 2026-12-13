# feels-like-calculator · 体感温度计算工具集

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**为什么"8℃ 但感觉像 -3℃"？** 气温只是故事的一半——湿度、风速、太阳辐射共同决定了你的真实体感。本项目提供基于国际标准 UTCI 的体感计算：浏览器端在线计算器 + Python 库。

> **在线版**：[体感温度计算器](https://tanganping-feels-like-calculator.netlify.app) — 纯静态页面，所有计算在本地浏览器完成，无任何数据上传。
>
> 仓库：[github.com/tanganping/feels-like-calculator](https://github.com/tanganping/feels-like-calculator)

**Deployed on Netlify** → [https://www.netlify.com](https://www.netlify.com)

本项目托管与部署由 [Netlify](https://www.netlify.com) 提供。

## 特性

- **标准算法**：UTCI 通用热气候指数（Bröde et al. 2012 官方多项式，210 系数精确求值），国际生物气象学会认可，10 级热应激分级有明确生理学标定
- **中文分级与建议**：每个等级配实用出行建议（补水/防风/冻伤风险提示）
- **多源对比**（Python）：同一气象条件下对比 UTCI 与风寒经验公式，理解"为什么不同 App 的体感不一样"
- **候温季节判定**（Python）：5 日滑动均温法（QX/T 152-2012 思路），≥22℃ 入夏、<10℃ 入冬
- **零依赖网页版**：单 HTML 文件，无需后端，手机直接可用

## 网页版用法

打开 [在线计算器](https://tanganping-feels-like-calculator.netlify.app)，输入气温 / 湿度 / 风速（进阶项有辐射温度，晴天暴晒可加 10~20℃），点"计算体感"。内置"盛夏湿热 / 冬日风寒 / 春日微风 / 湿冷冻雨"四个一键预设。

## Python 库用法

```bash
pip install feels-like   # 或 cd python && pip install .
```

```python
from feels_like import utci_feels_like, stress_category, multi_source_compare, pentad_season

# 盛夏湿热天: 35℃/80%/微风, 暴晒(辐射温度 40℃)
u = utci_feels_like(35, 80, 1.0, tmrt=40)
print(u, stress_category(u))        # 44.0 很强热应激

# 多口径对比 — 理解体感差异的来源
print(multi_source_compare(-5, 40, 10.0))
# {'utci': -33.9, 'utci_category': '很强冷应激', 'wind_chill': -19.2, ...}

# 候温季节判定(传入最近 10+ 天日均温)
print(pentad_season([12.1, 12.8, 13.0, ...]))
```

## 科学引用

- Bröde, P., et al. (2012). *Deriving the operational procedure for the Universal Thermal Climate Index (UTCI)*. International Journal of Biometeorology, 56, 481–494.
- JS/Python 数值实现移植自 [marvell/utci](https://github.com/marvell/utci)（MIT），与官方 Fortran 版本（Version a 0.002, 2009）数值逐位兼容，本仓库经 Python/JS 双端对拍验证。
- Hardy, R. (1998). *ITS-90 Formulations for Vapor Pressure*（饱和水汽压公式）。

## 项目结构

```
├── index.html               # 在线计算器(单文件, Netlify 直接部署)
├── python/
│   ├── pyproject.toml
│   └── feels_like/
│       ├── __init__.py
│       └── calculator.py    # UTCI 封装 / 中文分级 / 多源对比 / 候温判定
├── LICENSE                  # MIT
└── CODE_OF_CONDUCT.md
```

## 部署自己的实例

本仓库即 Netlify 配置——无需构建，`index.html` 就是根站点。Fork 后在 Netlify "Import from Git" 一键部署。

## License

[MIT](LICENSE)
