# -*- coding: utf-8 -*-
"""06-keys-length 回归：键表长度必须与表长一致收口，且廊/台/导出同快照同计数。

这些断言直接扫真实 proofs/ 目录（只读），不依赖活服务；
模块接线契约另见 test_surface_forced.py。
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.catalog import ENTRIES, PACKS  # noqa: E402
from app.scanner import ProofWorkspace  # noqa: E402
from app.modules import 对读票 as compare_ticket  # noqa: E402


@pytest.fixture(scope="module")
def ws() -> ProofWorkspace:
    workspace = ProofWorkspace(ROOT / "proofs")
    # 测试只验正则扫描轴，不触发可选的 lake 子进程，保证快且确定。
    workspace._lake = None
    workspace._lean = None
    return workspace


@pytest.fixture(scope="module")
def scan(ws: ProofWorkspace) -> dict:
    return ws.full_scan()


def test_keys_length_theorem_is_closed(ws: ProofWorkspace) -> None:
    text = ws._read("Lemmastep/MapStep.lean")
    assert ws.theorem_has_gap(text, "keys_length_gap") is False, (
        "keys_length_gap 的真实归纳证明中不得残留 sorry/admit"
    )
    row = next(r for r in ws.full_scan()["条目"] if r["标题"] == "键表长度卡点")
    assert row["包编号"] == "P04"
    assert row["状态"] == "已收口"
    assert row["期望收口"] == "是"


def test_global_counts_match_catalog_contract(scan: dict) -> None:
    stats = scan["统计"]
    assert stats["偷渡句"] == 0
    assert stats["未找到"] == 0
    assert len(scan["条目"]) == len(ENTRIES) == 28
    # 17 条「期望收口=是」全部已收口；11 条「期望收口=否（卡点）」仍可见为未收口。
    assert stats["已收口"] == sum(1 for e in ENTRIES if e["期望收口"]) == 17
    assert stats["未收口"] == sum(1 for e in ENTRIES if not e["期望收口"]) == 11
    assert scan["异常条目"] == []
    assert scan["邻包违规"] == []


def test_gallery_and_gap_table_align(ws: ProofWorkspace, scan: dict) -> None:
    view = ws.catalog_view()
    assert [p["编号"] for p in view["包"]] == [p["编号"] for p in PACKS]
    total_entries = sum(p["条目数"] for p in view["包"])
    total_unclosed = sum(p["未收口"] for p in view["包"])
    total_sealed = sum(p["已收口"] for p in view["包"])
    assert total_entries == 28
    assert (total_unclosed, total_sealed) == (11, 17)
    gaps = ws.gap_view()
    assert len(gaps) == total_unclosed == 11
    gallery_gap_titles = {
        r["标题"] for r in view["条目"] if r["状态"] == "未收口"
    }
    assert {r["标题"] for r in gaps} == gallery_gap_titles
    p04 = next(p for p in view["包"] if p["编号"] == "P04")
    assert (p04["条目数"], p04["已收口"], p04["未收口"]) == (4, 2, 2)


def test_export_fingerprint_matches_scan_states(scan: dict) -> None:
    fp = compare_ticket.快照指纹(scan)
    assert "键表长度卡点=已收口" in fp
    assert "加法结合卡点=未收口" in fp  # 保留卡点不得被提前收口
    # 指纹只由条目状态构成：同一快照连算两次必须逐字一致（连导指纹一致的根）。
    assert compare_ticket.快照指纹(scan) == fp


def test_channels_unified_after_import() -> None:
    assert len(set(compare_ticket.通道世代().values())) == 1
