# -*- coding: utf-8 -*-
"""电商经营指标口径计算与异常波动检测（纯标准库）。"""
import argparse
import json
import statistics

def calc(rows):
    gmv = sum(r["gmv"] for r in rows)
    orders = sum(r["orders"] for r in rows)
    visitors = sum(r["visitors"] for r in rows)
    cost = sum(r["ad_cost"] for r in rows)
    content = sum(r["content_gmv"] for r in rows)
    return {
        "gmv": gmv,
        "orders": orders,
        "visitors": visitors,
        "aov": round(gmv / orders, 2) if orders else 0,
        "cvr": round(orders / visitors * 100, 2) if visitors else 0,
        "ad_cost": cost,
        "roi": round(gmv / cost, 2) if cost else 0,
        "content_gmv": content,
        "content_share": round(content / gmv * 100, 1) if gmv else 0,
    }

def anomalies(rows, threshold=0.25, window=7):
    out = []
    for i, r in enumerate(rows):
        base = [x["gmv"] for x in rows[max(0, i - window):i]]
        if len(base) < 3:
            continue
        avg = statistics.mean(base)
        dev = (r["gmv"] - avg) / avg
        if abs(dev) >= threshold:
            out.append({"date": r["date"], "gmv": r["gmv"],
                        "baseline": round(avg), "deviation": round(dev * 100, 1),
                        "drill": "建议按渠道 / 商品 / 内容来源下钻定位"})
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="经营指标汇总与异常检测")
    ap.add_argument("--input", default="data/sample_metrics.json")
    a = ap.parse_args()
    rows = json.load(open(a.input, encoding="utf-8"))
    k = calc(rows)
    print("经营汇总：GMV=%.0f 订单=%d 访客=%d 客单价=%.2f 转化率=%.2f%% 消耗=%.0f ROI=%.2f 内容占比=%.1f%%"
          % (k["gmv"], k["orders"], k["visitors"], k["aov"], k["cvr"], k["ad_cost"], k["roi"], k["content_share"]))
    an = anomalies(rows)
    print("异常波动（%d）：" % len(an))
    for x in an:
        print("  %s GMV=%d 基线=%d 偏离=%+0.1f%% | %s" % (x["date"], x["gmv"], x["baseline"], x["deviation"], x["drill"]))
