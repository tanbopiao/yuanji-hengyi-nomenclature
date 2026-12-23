# 元极恒一 · 构件定名册（yuanji-hengyi-nomenclature）

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
体系构件定名的正册：定名规则、构件全目、铭文与范式、增补档案，全域占位确权之正本。

## 内容
- `元极恒一构件定名册_铭文与范式_V1.0.md` —— 定名册正本文档（铭文与范式）
- `nomenclature-v2.json(+sha256)` —— 构件定名全目 v2
- `nomenclature-rule-establish.json(+sha256)` —— 定名七步规则立档
- `nomenclature-append-beichen.json(+sha256)` —— 北辰勘慝院入册增补（2026-11-02）
- `nomenclature-append-ziwei.json(+sha256)` —— 紫微讳入册增补（2026-11-02）
- `nomenclature-append-qizi.json(+sha256)` —— 道统算子谱七名+信玺入册增补（2026-11-23）
- `nomenclature-append-shenshi.json(+sha256)` —— 世界观立语·神识（AI智能体道统语义对应，2026-11-23）
- `nomenclature-append-yuanshen.json(+sha256)` —— 世界观立语·元神（先天本体语义对应，2026-11-23）
- `nomenclature-append-qizi-confirmed.json(+sha256)` —— 谳定档·七名铭文与信玺定名照准（2026-11-23）
- `nomenclature-full-compile.json(+sha256)` —— 汇编事件档

## 纪律
只增不覆盖：增补以 append 档追加并附 sha256，正本文档永不改写。

## 道统语义 | 工程语义 映射表

| 道统语义 | 工程语义 |
|---|---|
| 定名正册 | 权威登记册（JSON 正本，只增不覆盖） |
| 校和账本（+sha256） | SHA-256 校验和清单（标准行/裸哈希两种格式） |
| 铭文链 | 构件级哈希链（hash/prev_hash/chain_hash，head_chain_hash 收口） |
| 谳定档 | 裁决确认档（append 确认件） |
| 汇编档 | 全量汇编对账件（components_total 对账） |
| 登记守卫 | `nomenclature_guard`（校和互证＋链核验＋对账＋HMAC 封印，篡改现形） |
| 巡检 | `audit`（只读审计，发现逐条入 findings） |

## 登记守卫（六件套）

定名有册，册册可验。`nomenclature_guard.py` 提供四职：
1. **校和互证**——重算各册 SHA-256 与 `.sha256` 账本对读，篡改或误记现形（TamperError）；
2. **铭文链核验**——全目 v2 构件哈希、链环、链值、链首、count 五验，断链现形；
3. **增补对账**——汇编档与全目 v2 撞码/总数对账，README 目录与登记册对账；
4. **封印防篡改**——审计报告 HMAC-SHA256 封印，验封不符即报；safe_mode 只读。

```bash
python3 nomenclature_cli.py self          # 六断言自检
python3 nomenclature_cli.py demo          # 合成册全链演示
python3 nomenclature_cli.py audit .       # 巡检本正册仓
python3 -m unittest discover -s . -t .    # 单元测试
```

---
*元极恒一 · 定名有册 · 2026-11-02~03 定谳*

## Usage

本仓为文档/设计稿集合，无需安装，直接浏览文件即可；登记守卫为纯标准库实现，克隆后即可运行上方命令。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by 火斗云智AIOS</sub></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is yuanji-hengyi-nomenclature?**
元极恒一 · 构件定名册（yuanji-hengyi-nomenclature） (yuanji-hengyi-nomenclature) — 体系构件定名的正册：定名规则、构件全目、铭文与范式、增补档案，全域占位确权之正本。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
python3 nomenclature_cli.py self          # 六断言自检
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
