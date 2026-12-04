"""抓取中银理财官网全部个人产品，生成 products_all.json 给网页用。

接口来自官网“个人产品”页面：POST https://www.bocwm.cn/webApi/cms/product/queryStaticProducts
返回里有：productCode、productName、startsPrice（起售金额）、riskLevel、shareNetWorth（单位净值）、
cumulativeNetWorth、releaseDate（净值日期）。没有额度、状态、形态、币种字段，形态和币种按产品名称推断。
第一页原始返回另存为 raw_sample.json 方便核对。
"""
import json
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

API = "https://www.bocwm.cn/webApi/cms/product/queryStaticProducts"
HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json",
    "Origin": "https://www.bocwm.cn",
    "Referer": "https://www.bocwm.cn/html/1//151/183/index.html",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "X-CSRF-TOKEN": "csrfToken",
}
PAGE_SIZE = 50

# 输出字段 -> 接口里可能的字段名（按顺序尝试）
FIELDS = {
    "code": ["productCode", "prodCode", "code"],
    "name": ["productName", "prodName", "name"],
    "risk": ["riskLevel", "riskLevelName"],
    "min_amount": ["startsPrice", "minAmount"],
    "nav": ["shareNetWorth", "unitNav"],
    "acc_nav": ["cumulativeNetWorth", "accNav"],
    "nav_date": ["releaseDate", "navDate"],
}

# 按名称推断产品形态，顺序即优先级
FORMS = [
    ("现金管理", ("天天", "日日", "现金", "活钱")),
    ("最短持有期", ("持有期", "最短持有")),
    ("定期开放", ("定开", "月开", "季开", "年开", "双月开", "开放式")),
    ("封闭", ("封闭",)),
    ("周期滚续", ("滚续", "周期")),
    ("每日开放", ("日开", "每日开放")),
]
CURRENCIES = [("美元", "美元"), ("港币", "港币"), ("港元", "港币"), ("欧元", "欧元"), ("英镑", "英镑"), ("澳元", "澳元")]


def infer(name):
    form = next((f for f, ws in FORMS if any(w in name for w in ws)), "其他")
    cur = next((c for w, c in CURRENCIES if w in name), "人民币")
    return form, cur


def post(page_no):
    body = {"style": "", "timeLimit": "", "riskLevel": "", "currency": "", "productTypeName": "",
            "productClass": [], "investorRange": "   ", "productKeyword": "",
            "pageNo": page_no, "pageSize": PAGE_SIZE}
    req = urllib.request.Request(API, data=json.dumps(body).encode(), headers=HEADERS, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def find_list(obj):
    """在返回里找产品数组：含 productCode/productName 的最长 dict 列表。"""
    best = []
    def walk(o):
        nonlocal best
        if isinstance(o, list):
            if o and all(isinstance(x, dict) for x in o) and any(k in o[0] for k in FIELDS["code"] + FIELDS["name"]):
                if len(o) > len(best):
                    best = o
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
    walk(obj)
    return best


def pick(item, keys):
    for k in keys:
        v = item.get(k)
        if v not in (None, ""):
            return v
    return ""


def main(out="products_all.json"):
    products, seen, total = [], set(), None
    for page in range(1, 400):
        data = post(page)
        if page == 1:
            with open("raw_sample.json", "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
        items = find_list(data)
        if total is None:
            total = (data.get("data") or {}).get("total")
        new = 0
        for it in items:
            p = {k: pick(it, ks) for k, ks in FIELDS.items()}
            p["form"], p["currency"] = infer(str(p["name"]))
            if not p["code"] or p["code"] in seen:
                continue
            seen.add(p["code"])
            products.append(p)
            new += 1
        print(f"第 {page} 页：{len(items)} 条，新增 {new}")
        if not items or new == 0 or (total and len(seen) >= total):
            break
        time.sleep(1)  # 放慢一点，别给官网添压力
    if not products:
        sys.exit("没有解析到任何产品，请查看 raw_sample.json 里的返回格式")
    now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"updated_at": now + "（北京时间）", "total": total, "products": products}, f, ensure_ascii=False, indent=1)
    print(f"共 {len(products)} 个产品，已写入 {out}")


if __name__ == "__main__":
    main()
