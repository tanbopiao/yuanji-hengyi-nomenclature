#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""nomenclature_guard 单元测试：校和互证、铭文链、增补对账、封印防篡改。
全部用例基于临时目录合成册，不依赖仓内正本。"""
import hashlib
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import nomenclature_guard as ng  # noqa: E402


def make_component(name, code, prev_chain, duty="值守", parent="root"):
    comp = {"name": name, "code": code, "duty": duty, "parent": parent,
            "inscription": "八字铭文占位"}
    comp["hash"] = ng.component_hash(comp)
    comp["prev_hash"] = prev_chain
    comp["chain_hash"] = ng.sha256_text(prev_chain + comp["hash"])
    return comp


def build_chain_doc(n=3):
    prev = ng.GENESIS
    comps = []
    names = ["天枢", "玄圭", "璇衡", "巡衡", "宗伯"]
    for i in range(n):
        c = make_component(names[i], "CODE%d" % i, prev)
        prev = c["chain_hash"]
        comps.append(c)
    return {"schema": ng.CHAIN_SCHEMA, "created": "2026-12-02T04:43+08:00",
            "authority": "测试定名册", "head_chain_hash": prev,
            "count": n, "components": comps}


class FixtureBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = self.tmp.name

    def write(self, name, data):
        path = os.path.join(self.repo, name)
        mode = "wb" if isinstance(data, bytes) else "w"
        with open(path, mode, **({} if isinstance(data, bytes) else {"encoding": "utf-8"})) as f:
            f.write(data)
        return path

    def write_register(self, stem, doc, bare=False):
        jp = self.write(stem + ".json", json.dumps(doc, ensure_ascii=False, indent=1))
        digest = ng.sha256_bytes(open(jp, "rb").read())
        ledger = digest + "\n" if bare else "%s  %s.json\n" % (digest, stem)
        self.write(stem + ".sha256", ledger)
        return jp

class TestChecksumLedger(FixtureBase):
    def test_standard_format_ok(self):
        doc = {"event": "NOMENCLATURE_APPEND", "note": "标准格式校和"}
        jp = self.write_register("nomenclature-append-a", doc)
        self.assertEqual(ng.verify_register(jp, ng.ledger_path(jp)),
                         ng.sha256_bytes(open(jp, "rb").read()))

    def test_bare_format_ok(self):
        doc = {"event": "NOMENCLATURE_APPEND", "note": "裸哈希校和"}
        jp = self.write_register("nomenclature-append-b", doc, bare=True)
        ng.verify_register(jp, ng.ledger_path(jp))

    def test_checksum_mismatch_raises_tamper(self):
        doc = {"event": "NOMENCLATURE_APPEND", "note": "原文"}
        jp = self.write_register("nomenclature-append-c", doc)
        doc["note"] = "改过的账"
        self.write(jp[:-5] + ".json", json.dumps(doc, ensure_ascii=False, indent=1))
        with self.assertRaises(ng.TamperError):
            ng.verify_register(jp, ng.ledger_path(jp))

    def test_missing_ledger_raises_validation(self):
        doc = {"event": "NOMENCLATURE_APPEND"}
        jp = self.write_register("nomenclature-append-d", doc)
        with self.assertRaises(ng.ValidationError):
            ng.verify_register(jp, jp + ".nope.sha256")

    def test_bad_ledger_line_raises_validation(self):
        jp = self.write("nomenclature-append-e.json", "{}")
        self.write("nomenclature-append-e.sha256", "这不是哈希\n")
        with self.assertRaises(ng.ValidationError):
            ng.verify_register(jp, ng.ledger_path(jp))


class TestChainVerify(FixtureBase):
    def test_chain_ok(self):
        doc = build_chain_doc(4)
        rep = ng.verify_chain(doc)
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["components"], 4)
        self.assertEqual(rep["head_chain_hash"], doc["head_chain_hash"])

    def test_component_tamper_raises(self):
        doc = build_chain_doc(3)
        doc["components"][1]["duty"] = "被改过的职守"
        with self.assertRaises(ng.TamperError):
            ng.verify_chain(doc)

    def test_broken_link_raises(self):
        doc = build_chain_doc(3)
        doc["components"][2]["prev_hash"] = "0" * 64
        with self.assertRaises(ng.TamperError):
            ng.verify_chain(doc)

    def test_head_mismatch_raises(self):
        doc = build_chain_doc(3)
        doc["head_chain_hash"] = "f" * 64
        with self.assertRaises(ng.TamperError):
            ng.verify_chain(doc)

    def test_count_mismatch_raises(self):
        doc = build_chain_doc(3)
        doc["count"] = 9
        with self.assertRaises(ng.ValidationError):
            ng.verify_chain(doc)

    def test_wrong_schema_raises(self):
        with self.assertRaises(ng.ValidationError):
            ng.verify_chain({"schema": "OTHER-V1", "components": []})


class TestReconcile(FixtureBase):
    def test_full_compile_ok(self):
        v2 = build_chain_doc(3)
        fc = {"components_added_vs_v2": ["圭本(GUIBEN):基线", "圭例库(GUILI):先例"],
              "components_total": 5}
        rep = ng.reconcile_full_compile(v2, fc)
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["total"], 5)

    def test_full_compile_code_clash_raises(self):
        v2 = build_chain_doc(3)
        fc = {"components_added_vs_v2": ["撞名(CODE1):重复"], "components_total": 4}
        with self.assertRaises(ng.ReconcileError):
            ng.reconcile_full_compile(v2, fc)

    def test_full_compile_total_mismatch_raises(self):
        v2 = build_chain_doc(3)
        fc = {"components_added_vs_v2": ["圭本(GUIBEN):基线"], "components_total": 99}
        with self.assertRaises(ng.ReconcileError):
            ng.reconcile_full_compile(v2, fc)

    def test_readme_ok(self):
        self.write("README.md", "# 册\n- nomenclature-v2.json 全目\n")
        rep = ng.reconcile_readme(self.repo, ["nomenclature-v2.json"])
        self.assertTrue(rep["ok"])

    def test_readme_missing_entry_raises(self):
        self.write("README.md", "# 册\n")
        with self.assertRaises(ng.ReconcileError):
            ng.reconcile_readme(self.repo, ["nomenclature-v2.json"])


class TestSealAndAudit(FixtureBase):
    def test_seal_verify_ok(self):
        report = {"repo": "x", "findings": []}
        seal = ng.seal_report(report, "key-密钥")
        self.assertTrue(ng.verify_seal(report, "key-密钥", seal))

    def test_tampered_report_raises(self):
        report = {"repo": "x", "findings": []}
        seal = ng.seal_report(report, "key")
        report["findings"] = ["被抹掉的发现"]
        with self.assertRaises(ng.TamperError):
            ng.verify_seal(report, "key", seal)

    def test_safe_mode_blocks_write(self):
        with self.assertRaises(ng.GuardError):
            ng.save_report({}, os.path.join(self.repo, "r.json"), safe_mode=True)

    def test_save_report_allowed_unsafe(self):
        p = ng.save_report({"a": 1}, os.path.join(self.repo, "r.json"), safe_mode=False)
        self.assertTrue(os.path.isfile(p))

    def test_audit_clean_repo_no_findings(self):
        doc = build_chain_doc(3)
        self.write_register("nomenclature-v2", doc)
        fc = {"components_added_vs_v2": ["圭本(GUIBEN):基线"], "components_total": 4}
        self.write_register("nomenclature-full-compile", fc)
        self.write("README.md", "nomenclature-v2.json 与 nomenclature-full-compile.json 俱在册")
        rep = ng.audit_repo(self.repo)
        self.assertEqual(rep["findings"], [])
        self.assertTrue(rep["chain"]["ok"])
        self.assertTrue(rep["reconcile"]["full_compile"]["ok"])

    def test_audit_reports_tamper_as_finding(self):
        doc = build_chain_doc(2)
        jp = self.write_register("nomenclature-v2", doc)
        doc["components"][0]["duty"] = "暗改"
        with open(jp, "w", encoding="utf-8") as f:
            f.write(json.dumps(doc, ensure_ascii=False, indent=1))
        rep = ng.audit_repo(self.repo)
        self.assertGreaterEqual(rep["findings_count"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
