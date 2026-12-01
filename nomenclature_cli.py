#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定名册守卫 CLI：self 自检（6 断言）/ demo 合成册演示 / audit 正册巡检。

用法：
  python3 nomenclature_cli.py self            # 六断言自检
  python3 nomenclature_cli.py demo            # 合成定名册全链演示
  python3 nomenclature_cli.py audit [目录]    # 巡检正册仓，默认当前目录
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import nomenclature_guard as ng  # noqa: E402


def build_demo_repo(repo):
    """合成一座迷你定名册仓：全目 v2（3 构件）＋汇编档＋README。"""
    os.makedirs(repo, exist_ok=True)
    prev = ng.GENESIS
    comps = []
    for name, code in (("天枢", "TIANSHU"), ("玄圭", "XUANGUI"), ("璇衡", "XUANHENG")):
        comp = {"name": name, "code": code, "duty": "演示职守", "parent": "root",
                "inscription": "演示铭文八字"}
        comp["hash"] = ng.component_hash(comp)
        comp["prev_hash"] = prev
        comp["chain_hash"] = ng.sha256_text(prev + comp["hash"])
        prev = comp["chain_hash"]
        comps.append(comp)
    v2 = {"schema": ng.CHAIN_SCHEMA, "created": "demo", "authority": "演示册",
          "head_chain_hash": prev, "count": 3, "components": comps}
    fc = {"event": "NOMENCLATURE_FULL_COMPILE", "components_added_vs_v2":
          ["圭本(GUIBEN):基线快照"], "components_total": 4}
    for stem, doc in (("nomenclature-v2", v2), ("nomenclature-full-compile", fc)):
        jp = os.path.join(repo, stem + ".json")
        with open(jp, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        digest = ng.sha256_bytes(open(jp, "rb").read())
        with open(ng.ledger_path(jp), "w", encoding="utf-8") as f:
            f.write("%s  %s.json\n" % (digest, stem))
    with open(os.path.join(repo, "README.md"), "w", encoding="utf-8") as f:
        f.write("# 演示册\n- nomenclature-v2.json 全目\n- nomenclature-full-compile.json 汇编\n")
    return v2, fc


def cmd_self():
    """六断言自检，全过打印 PASS 并返回 0。"""
    import tempfile
    checks = []
    with tempfile.TemporaryDirectory() as td:
        v2, fc = build_demo_repo(td)
        # 1. 校和互证：账本与实算相符
        jp = os.path.join(td, "nomenclature-v2.json")
        ok1 = ng.verify_register(jp) == ng.sha256_bytes(open(jp, "rb").read())
        checks.append(("校和互证", ok1))
        # 2. 铭文链逐环复算通过
        ok2 = ng.verify_chain(v2)["ok"] and ng.verify_chain(v2)["head_chain_hash"] == v2["head_chain_hash"]
        checks.append(("铭文链核验", ok2))
        # 3. 篡改现形：改一字即报 TamperError
        bad = dict(v2)
        bad["components"] = [dict(c) for c in v2["components"]]
        bad["components"][0]["duty"] = "暗改职守"
        try:
            ng.verify_chain(bad)
            ok3 = False
        except ng.TamperError:
            ok3 = True
        checks.append(("篡改现形", ok3))
        # 4. 汇编对账：总数与撞码两验
        ok4 = ng.reconcile_full_compile(v2, fc)["ok"]
        checks.append(("汇编对账", ok4))
        # 5. 封印防篡改：验封通过、改报告即现形
        report = ng.audit_repo(td)
        seal = ng.seal_report(report, "demo-key")
        forged = dict(report, findings=["伪造发现"])
        try:
            ng.verify_seal(forged, "demo-key", seal)
            ok5 = False
        except ng.TamperError:
            ok5 = True
        checks.append(("封印防篡改", ok5))
        # 6. safe_mode 只读：落盘被拒
        try:
            ng.save_report(report, os.path.join(td, "r.json"), safe_mode=True)
            ok6 = False
        except ng.GuardError:
            ok6 = True
        checks.append(("safe_mode 只读", ok6))
    failed = False
    for name, ok in checks:
        print(("PASS" if ok else "FAIL") + "  " + name)
        failed |= not ok
    if failed:
        print("SELF FAIL：六断言未全过")
        return 1
    print("SELF OK：六断言全过")
    return 0


def cmd_demo():
    """合成迷你定名册并走完整守卫链，打印审计报告。"""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        build_demo_repo(td)
        report = ng.audit_repo(td)
        seal = ng.seal_report(report, "demo-key")
        ng.verify_seal(report, "demo-key", seal)
        print(json.dumps({"report": report, "seal": seal}, ensure_ascii=False, indent=1))
        print("DEMO OK：合成册全链通过，报告已封印" if not report["findings"]
              else "DEMO WITH FINDINGS")
    return 0


def cmd_audit(repo_dir):
    """巡检真实定名册仓，打印报告；有发现时退出码 1。"""
    report = ng.audit_repo(repo_dir)
    key = os.environ.get("NOMENCLATURE_GUARD_KEY")
    out = {"report": report}
    if key:
        out["seal"] = ng.seal_report(report, key)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    if report["findings"]:
        print("AUDIT：发现 %d 条，逐条见 findings" % report["findings_count"])
        return 1
    print("AUDIT OK：全册校和、铭文链与对账俱平")
    return 0


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "self"
    if cmd == "self":
        return cmd_self()
    if cmd == "demo":
        return cmd_demo()
    if cmd == "audit":
        return cmd_audit(argv[2] if len(argv) > 2 else ".")
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
