#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""示例：合成迷你定名册，走校和互证→铭文链→对账→封印全链。"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nomenclature_cli import build_demo_repo  # noqa: E402
import nomenclature_guard as ng  # noqa: E402


def main():
    with tempfile.TemporaryDirectory() as td:
        build_demo_repo(td)
        report = ng.audit_repo(td)
        seal = ng.seal_report(report, "example-key")
        ng.verify_seal(report, "example-key", seal)
        print(json.dumps(report, ensure_ascii=False, indent=1))
        print("EXAMPLE OK：合成册全链通过" if not report["findings"] else "EXAMPLE FINDINGS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
