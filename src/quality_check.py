# -*- coding: utf-8 -*-
"""数据质量与口径校验：字段完整性、日期连续性、非负约束。"""
import datetime
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUM_FIELDS = ["gmv", "orders", "visitors", "ad_cost", "content_gmv"]

def check(rows):
    issues = []
    for i, r in enumerate(rows):
        for k in ["date"] + NUM_FIELDS:
            if k not in r:
                issues.append("第 %d 行缺少字段 %s" % (i + 1, k))
        for k in NUM_FIELDS:
            if k in r and (not isinstance(r[k], (int, float)) or r[k] < 0):
                issues.append("第 %d 行 %s 非法（须为非负数）" % (i + 1, k))
        if "content_gmv" in r and "gmv" in r and r["content_gmv"] > r["gmv"]:
            issues.append("第 %d 行内容带动成交大于 GMV，口径异常" % (i + 1))
    dates = [datetime.datetime.strptime("2026-" + r["date"], "%Y-%m-%d") for r in rows if "date" in r]
    for a, b in zip(dates, dates[1:]):
        if (b - a).days != 1:
            issues.append("日期不连续：%s -> %s" % (a.strftime("%m-%d"), b.strftime("%m-%d")))
    return issues

if __name__ == "__main__":
    rows = json.load(open(os.path.join(ROOT, "data", "sample_metrics.json"), encoding="utf-8"))
    issues = check(rows)
    print("口径与质量校验：%s（共 %d 条记录）" % ("通过" if not issues else "发现 %d 项问题" % len(issues), len(rows)))
    for i in issues:
        print("  ! " + i)
