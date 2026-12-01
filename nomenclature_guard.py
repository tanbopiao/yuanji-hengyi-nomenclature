#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""元极恒一 · 构件定名册登记守卫（nomenclature_guard）

定名有册，册册可验。守卫四职：
  1. 校和互证——重算各登记册 SHA-256，与 .sha256 校和账本互证，篡改现形；
  2. 铭文链核验——全目 v2 构件哈希、链环、链首逐环复算，断链现形；
  3. 增补对账——汇编档与全目 v2 对账、README 目录与登记册对账；
  4. 封印防篡改——审计报告 HMAC-SHA256 封印，验封不符即报 TamperError。

只增不覆盖：守卫为只读巡检，safe_mode 下拒绝任何落盘写操作。stdlib only。
"""
import hashlib
import hmac
import json
import os
import re

__version__ = "1.0.0"

CHAIN_SCHEMA = "NOMENCLATURE-ESTABLISH-V2"
GENESIS = "NOMEN-GENESIS"
REGISTER_RE = re.compile(r"^nomenclature-.*\.json$")
HASH_RE = re.compile(r"^[0-9a-fA-F]{64}$")


class GuardError(Exception):
    """守卫基异常。"""


class ValidationError(GuardError):
    """登记册或账本结构不合规。"""


class ReconcileError(GuardError):
    """账册对账不平。"""


class TamperError(GuardError):
    """篡改现形：哈希、封印或链环不符。"""


def canonical_json(obj):
    """定名册规范序列化：不转义非 ASCII、键排序（与正册哈希口径一致）。"""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


# ---------- 校和账本（.sha256） ----------

def read_checksum_ledger(path):
    """读校和账本，兼容两种格式：sha256sum 标准行（哈希  两空格  文件名）与裸哈希行。
    返回 [(declared_hash, filename_or_None)]；格式不合规抛 ValidationError。"""
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as e:
        raise ValidationError(f"校和账本不可读: {path} ({e})")
    entries = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+)$", line)
        if m:
            entries.append((m.group(1).lower(), m.group(2).strip()))
            continue
        if HASH_RE.match(line):
            entries.append((line.lower(), None))
            continue
        raise ValidationError(f"校和账本存在无法解析的行: {path}")
    if not entries:
        raise ValidationError(f"校和账本为空: {path}")
    return entries


def ledger_path(json_path):
    """账本命名口径：与正册仓一致，`<册名>.json` 对应 `<册名>.sha256`（去 .json）。"""
    if json_path.endswith(".json"):
        return json_path[:-5] + ".sha256"
    return json_path + ".sha256"


def verify_register(json_path, sha_path=None):
    """重算登记册 SHA-256 并与账本互证。相符返回实际哈希；
    不符抛 TamperError（篡改或误记），账本/文件缺失或格式不合规抛 ValidationError。"""
    if sha_path is None:
        sha_path = ledger_path(json_path)
    if not os.path.isfile(json_path):
        raise ValidationError(f"登记册缺失: {json_path}")
    if not os.path.isfile(sha_path):
        raise ValidationError(f"校和账本缺失: {sha_path}")
    entries = read_checksum_ledger(sha_path)
    actual = sha256_bytes(open(json_path, "rb").read())
    base = os.path.basename(json_path)
    declared = None
    for h, name in entries:
        if name is None or os.path.basename(name) == base:
            declared = h
            break
    if declared is None:
        raise ValidationError(f"校和账本未登记本册: {base}")
    if declared != actual:
        raise TamperError(
            f"校和不符: {base} 账本记 {declared[:16]}…，实算 {actual[:16]}…，篡改或误记现形"
        )
    return actual


# ---------- 铭文链（全目 v2 哈希链） ----------

def component_hash(comp):
    """构件哈希 = 去除 hash/chain_hash/prev_hash 三链字段后的规范 JSON 之 SHA-256。"""
    payload = {k: v for k, v in comp.items()
               if k not in ("hash", "chain_hash", "prev_hash")}
    return sha256_text(canonical_json(payload))


def verify_chain(doc):
    """逐环复算全目 v2 铭文链：构件哈希、链环衔接、链值、链首、count 五验。
    全过返回 {"ok": True, "components": n, "head_chain_hash": ...}，否则抛错。"""
    if not isinstance(doc, dict) or doc.get("schema") != CHAIN_SCHEMA:
        raise ValidationError(f"非{CHAIN_SCHEMA}规格文档，链核验拒绝")
    comps = doc.get("components")
    if not isinstance(comps, list) or not comps:
        raise ValidationError("components 缺失或为空，链核验拒绝")
    if doc.get("count") != len(comps):
        raise ValidationError(
            f"count 记 {doc.get('count')}，实收 {len(comps)} 条，册目不平"
        )
    prev = GENESIS
    chain = None
    for i, comp in enumerate(comps):
        for field in ("name", "hash", "prev_hash", "chain_hash"):
            if field not in comp:
                raise ValidationError(f"第{i}条构件缺 {field} 字段")
        h = component_hash(comp)
        if h != comp["hash"]:
            raise TamperError(
                f"第{i}条构件「{comp['name']}」铭文哈希不符：实算 {h[:16]}…，册记 {comp['hash'][:16]}…"
            )
        if comp["prev_hash"] != prev:
            raise TamperError(
                f"第{i}条构件「{comp['name']}」链环断裂：prev 记 {comp['prev_hash'][:16]}…，应接 {str(prev)[:16]}…"
            )
        ch = sha256_text(comp["prev_hash"] + h)
        if ch != comp["chain_hash"]:
            raise TamperError(f"第{i}条构件「{comp['name']}」链值不符，篡改现形")
        prev = comp["chain_hash"]
        chain = ch
    head = doc.get("head_chain_hash")
    if head != chain:
        raise TamperError(
            f"链首不符：册记 {str(head)[:16]}…，实算 {str(chain)[:16]}…，篡改现形"
        )
    return {"ok": True, "components": len(comps), "head_chain_hash": chain}


# ---------- 增补对账 ----------

_CODE_PAT = re.compile(r"[（(]([A-Z][A-Z0-9]*)[）)]")


def reconcile_full_compile(v2_doc, fc_doc):
    """汇编档与全目 v2 对账：新增构件不得与 v2 撞码，总数须等于 v2 收数加新增数。"""
    v2_codes = {c.get("code") for c in v2_doc.get("components", [])}
    added = fc_doc.get("components_added_vs_v2", [])
    if not isinstance(added, list):
        raise ReconcileError("汇编档 components_added_vs_v2 非清单")
    for item in added:
        m = _CODE_PAT.search(str(item))
        if not m:
            raise ReconcileError(f"汇编新增条目无代号可对账: {item}")
        if m.group(1) in v2_codes:
            raise ReconcileError(f"汇编新增「{m.group(1)}」与全目 v2 撞码，账不平")
    total = fc_doc.get("components_total")
    expect = v2_doc.get("count", len(v2_doc.get("components", []))) + len(added)
    if total != expect:
        raise ReconcileError(f"汇编总数记 {total}，v2 收数加新增应为 {expect}，账不平")
    return {"ok": True, "v2_count": v2_doc.get("count"), "added": len(added), "total": total}


def reconcile_readme(repo_dir, register_files):
    """README 目录与登记册对账：每本登记册须在 README 中有名可查。"""
    readme_path = os.path.join(repo_dir, "README.md")
    if not os.path.isfile(readme_path):
        raise ReconcileError("README 缺失，目录对账无从谈起")
    text = open(readme_path, encoding="utf-8").read()
    missing = [os.path.basename(f) for f in register_files
               if os.path.basename(f) not in text]
    if missing:
        raise ReconcileError(f"README 目录漏登: {'、'.join(missing)}")
    return {"ok": True, "registers": len(register_files)}


# ---------- 审计与封印 ----------

def audit_repo(repo_dir, safe_mode=True):
    """只读巡检整册仓：校和互证＋链核验＋两路对账，产出审计报告（dict）。
    发现逐条记入 findings，不抛出中断；safe_mode 仅作只读声明位。"""
    repo_dir = os.path.abspath(repo_dir)
    report = {"repo": os.path.basename(repo_dir), "registers": [], "chain": None,
              "reconcile": {}, "findings": []}
    jsons = sorted(f for f in os.listdir(repo_dir) if REGISTER_RE.match(f))
    v2_doc = fc_doc = None
    for jf in jsons:
        jp = os.path.join(repo_dir, jf)
        entry = {"file": jf, "ledger": os.path.basename(ledger_path(jp))}
        try:
            actual = verify_register(jp)
            entry["status"] = "ok"
            entry["sha256"] = actual
        except GuardError as e:
            entry["status"] = "tamper" if isinstance(e, TamperError) else "invalid"
            entry["sha256"] = None
            report["findings"].append(str(e))
        report["registers"].append(entry)
        try:
            doc = json.load(open(jp, encoding="utf-8"))
        except (OSError, ValueError) as e:
            report["findings"].append(f"{jf} 不可解析: {e}")
            continue
        if jf == "nomenclature-v2.json":
            v2_doc = doc
            try:
                report["chain"] = verify_chain(doc)
            except GuardError as e:
                report["findings"].append(str(e))
        elif jf == "nomenclature-full-compile.json":
            fc_doc = doc
    if v2_doc is not None and fc_doc is not None:
        try:
            report["reconcile"]["full_compile"] = reconcile_full_compile(v2_doc, fc_doc)
        except GuardError as e:
            report["findings"].append(str(e))
    try:
        report["reconcile"]["readme"] = reconcile_readme(repo_dir, jsons)
    except GuardError as e:
        report["findings"].append(str(e))
    report["findings_count"] = len(report["findings"])
    return report


def seal_report(report, key):
    """审计报告封印：对规范 JSON 取 HMAC-SHA256。"""
    return hmac.new(key.encode("utf-8"), canonical_json(report).encode("utf-8"),
                    hashlib.sha256).hexdigest()


def verify_seal(report, key, seal):
    """验封：不符即抛 TamperError，报告篡改现形。"""
    if not hmac.compare_digest(seal_report(report, key), seal):
        raise TamperError("审计报告封印不符，报告遭篡改")
    return True


def save_report(report, path, safe_mode=True):
    """落盘审计报告。safe_mode（默认）下拒绝写盘，守卫只读。"""
    if safe_mode:
        raise GuardError("safe_mode 下守卫只读，落盘须显式 safe_mode=False")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    return path
