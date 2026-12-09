# -*- coding: utf-8 -*-
"""导出摘要是否与门槛同快照。

接线契约：
- 摘要通过当且仅当本轮全部门闩通过（与 /api/check/run 的门槛同真假，
  异常缺口红时摘要不得绿——表面测试 tests/test_surface_forced.py 强制）；
- 判定时调用对读票「拨同票」，把卡点台 / 对读栏 / 导出三通道拨到同一世代；
- 备注行只允许条目化短句（同票世代、偷渡命中行），不堆原始数据块。
"""
from __future__ import annotations

from typing import Any

from . import 对读票


def 摘要是否通过(scan: dict[str, Any], gates: dict[str, Any]) -> bool:
    # 同轮拨票：导出与门槛必须基于同一通道世代、同一次扫描快照。
    对读票.拨同票()
    return all(bool((g or {}).get("通过")) for g in (gates or {}).values())


def 备注行(scan: dict[str, Any]) -> list[str]:
    notes: list[str] = []
    gens = 对读票.通道世代()
    if gens and len(set(gens.values())) == 1:
        notes.append(f"同票世代：{next(iter(gens.values()))}（卡点台/对读栏/导出同轮一致）")
    # 偷渡命中逐条列名（条目行口径），干净基线为空 → 禁偷渡页无偷渡种类行。
    for hit in scan.get("扫描命中") or []:
        if hit.get("种类") == "偷渡":
            notes.append(f"偷渡命中：{hit.get('包名')} · 第{hit.get('行号')}行")
    return notes
