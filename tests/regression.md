# 回归记录（regression）

## R1 合成册全链回归
合成迷你定名册（3 构件全目＋汇编档＋README），守卫全链应零发现：
校和互证 ok、铭文链 3 环全过（head 收口）、汇编对账 total=4、README 对账 ok、
封印验封通过、safe_mode 拒绝落盘。对应 `nomenclature_cli.py demo` 与
`test_nomenclature_guard.py::TestSealAndAudit::test_audit_clean_repo_no_findings`。

## R2 正册巡检真实数据回归（2026-12-02 实测）
对正册仓 `nomenclature_guard audit .` 实测口径：
- 9 本登记册（v2＋rule-establish＋7 份 append/compile）中，5 份标准格式校和账本
  （v2、rule-establish、beichen、ziwei、full-compile）互证全过；
- 4 份 2026-11-23 裸哈希账本（qizi、qizi-confirmed、shenshi、yuanshen）与实算
  SHA-256 不符，守卫如实报 4 条 tamper 发现——该 4 册自校和提交当次
  （99108ed/09474e4/bccd143/8090091）起账本与文件即不一致，属账本误记待勘，
  守卫不代改正本，只报现形；
- 铭文链 31 构件逐环复算全过，head_chain_hash=6665f24e… 收口，count=31 平；
- 汇编对账 31+3=34 平、README 目录 9 册俱登。
回归口径：链与对账必须恒绿；4 条校和发现为已知账本误记，修复账本后应归零。

## R3 防篡改回归
构件 duty 改一字、prev_hash 断链、链首错记、count 错记、账本改记、报告改一字
六类篡改，守卫必须分别现形（TamperError/ValidationError），不得静默放行。
对应 TestChainVerify／TestChecksumLedger／TestSealAndAudit 各篡改用例。
