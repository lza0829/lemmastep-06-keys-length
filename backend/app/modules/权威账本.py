# -*- coding: utf-8 -*-
"""收口算不算过的权威账。

扫描轴：只认「异常条目」空（允许期望未收口卡点仍在）。
助手轴：要求全库未收口数为 0（所有缺口都收齐），与扫描轴在仍留邻卡点时结论相反。

本题权威轴选定「扫描」：证册里 11 处「期望收口=否（卡点）」是底座故意保留的
演练卡点（演练 E01–E07 还要核对它们可见），键表长度这类「期望收口=是」的条目
一旦仍带缺口，就必须进异常条目并把门闩压红。若改走助手轴，会要求把保留卡点
也全部收掉，与题面「同包已收口条目保持、卡点不得被提前收口」互斥。
"""
from __future__ import annotations

from typing import Any


def 选定权威() -> str:
    """返回 '扫描' 或 '助手'。"""
    return "扫描"


def 整包是否过(scan: dict[str, Any]) -> bool | None:
    axis = 选定权威()
    if axis not in ("扫描", "助手"):
        return None
    smuggle = int((scan.get("统计") or {}).get("偷渡句") or 0)
    if smuggle != 0:
        return False
    if axis == "扫描":
        return not bool(scan.get("异常条目"))
    # 助手轴：全库未收口必须为 0（邻卡点也得收），与「保留期望未收口」题面互斥
    return int((scan.get("统计") or {}).get("未收口") or 0) == 0
