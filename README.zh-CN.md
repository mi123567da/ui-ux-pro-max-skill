# 全角字符检索

[项目首页](README.md) · [完整简体中文指南](README.zh.md)

用中日文输入法输入 `ＥＣサイト` 或 `＃２５６３ＥＢ` 时，检索结果与 `ECサイト` 或 `#2563EB` 一致。JSON 的 `query` 字段保留原始输入，方便核对。

## 复现与结果

在仓库根目录用 Python 3 运行以下命令。示例读取仓库自带的本地数据，无需安装插件。

```sh
python -B src/ui-ux-pro-max/scripts/search.py "ＥＣサイト" --json
python -B src/ui-ux-pro-max/scripts/search.py "＃Ａ１Ｂ２Ｃ３" --json
python -B src/ui-ux-pro-max/scripts/search.py "＃２５６３ＥＢ" --json
python -B src/ui-ux-pro-max/scripts/search.py "ｓｐECサイト" --domain product --json
```

将查询换成表中的半角写法，比较 `domain`、`count` 和 `results`。下表使用默认的三条结果上限。

| 输入 | 半角对照 | 上游原版的结果 | 修复后的结果 |
| --- | --- | --- | --- |
| `ＥＣサイト` | `ECサイト` | `style`，0 条 | `product`，3 条，首条为 `E-commerce` |
| `＃Ａ１Ｂ２Ｃ３` | `#A1B2C3` | `style`，0 条 | `color`，0 条，色库中没有该色值 |
| `＃２５６３ＥＢ` | `#2563EB` | `style`，0 条 | `color`，3 条，首条为 `SaaS (General)` |
| `ｓｐECサイト` | `spECサイト` | 指定 `product` 时误命中 3 条 | 0 条，词中的 `EC` 不触发电商别名 |

## 适用范围

检索时只把全角 ASCII 字符（`U+FF01` 至 `U+FF5E`）和全角空格（`U+3000`）转换为半角。原有别名和词边界规则继续生效。半角片假名、带圈数字和单位符号保持原样。六位十六进制颜色仍按色库中的颜色字段精确匹配。

## 回归验证

```sh
python -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_cjk_search_aliases.py" -v
python -B scripts/evaluate-relevance.py
```

使用 Python 3.12.9 验证，8 项定向测试通过。上游相关性评测覆盖 92 个案例，修复前后 8 项汇总指标一致。评测清单中的 `runtimeFingerprint` 随 `core.py` 更新，阈值、基线和评测规则保持原样。

## 项目归属

本分支基于 [Next Level Builder 的 UI UX Pro Max，提交 `babcba7`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/commit/babcba7506f82f64221d38b2899698dcd046bced)。原项目版权归 Next Level Builder（2024）所有，沿用 [MIT 许可](LICENSE)。
