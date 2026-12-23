# EVIDENCE · 声称即对账

## 声称即对账表

| 产品声称 | 证据类型 | 如何复现 | 预期结果 |
| --- | --- | --- | --- |
| 体系构件定名的正册：定名规则、构件全目、铭文与范式、增补档案，全域占位确权之正本。 | README 审读 | 阅读 README.md 开头定位节 | 定位与仓库内容一致 |
| 可经 `python3` 运行 | 命令实测 | `python3 nomenclature_cli.py self          # 六断言自检` | 命令可跑通，输出与 README 一致 |

## 证据待补

本仓为存量仓，产品能力的逐项对账表待补；当前以 README 为权威说明，未在此编造数值。

## 一键复现

```bash
python3 nomenclature_cli.py self          # 六断言自检
python3 -m unittest discover -s . -t .    # 单元测试
```

## 回链

维护者站点与成果总册：[huodouai.com](https://huodouai.com)
