# -*- coding: utf-8 -*-
"""经营简报输出：核心指标、异常波动提醒与下钻建议。"""
import json
import os
from metrics import calc, anomalies

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def build(out="经营简报.md"):
    rows = json.load(open(os.path.join(ROOT, "data", "sample_metrics.json"), encoding="utf-8"))
    shops = json.load(open(os.path.join(ROOT, "data", "sample_shops.json"), encoding="utf-8"))
    k, an = calc(rows), anomalies(rows)
    lines = [
        "# 电商经营简报（演示数据 %s ~ %s）" % (rows[0]["date"], rows[-1]["date"]), "",
        "## 一、核心指标",
        "- GMV：¥%s ｜ 订单量：%s ｜ 客单价：¥%.2f" % (format(k["gmv"], ","), format(k["orders"], ","), k["aov"]),
        "- 访客数：%s ｜ 转化率：%.2f%%" % (format(k["visitors"], ","), k["cvr"]),
        "- 推广消耗：¥%s ｜ ROI：%.2f" % (format(k["ad_cost"], ","), k["roi"]),
        "- 内容带动成交：¥%s（占比 %.1f%%）" % (format(k["content_gmv"], ","), k["content_share"]),
        "", "## 二、店铺维度",
    ]
    for s in sorted(shops, key=lambda x: x["gmv"], reverse=True):
        lines.append("- %s：GMV ¥%s，订单 %s，ROI %.2f" % (s["shop"], format(s["gmv"], ","), format(s["orders"], ","), s["gmv"] / s["ad_cost"]))
    lines += ["", "## 三、异常波动提醒与下钻建议"]
    if an:
        for a in an:
            lines.append("- %s GMV ¥%s，较前 7 日基线 ¥%s 偏离 %+0.1f%%：建议按渠道 / 商品 / 内容来源下钻定位" %
                         (a["date"], format(a["gmv"], ","), format(a["baseline"], ","), a["deviation"]))
    else:
        lines.append("- 本期无超过阈值的异常波动")
    lines += ["", "## 四、复盘口径",
              "指标口径见 `src/metrics.py`；数据质量校验见 `src/quality_check.py`，确保可用、可比、可追溯。"]
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return out

if __name__ == "__main__":
    print("已生成：", build())
