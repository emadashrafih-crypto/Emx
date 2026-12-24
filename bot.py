import os, time, calendar, requests

N = 10
URL = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F"

def candles():
    r = requests.get(URL, params={"interval": "60m", "range": "3mo"},
                     headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    r.raise_for_status()
    d = r.json()["chart"]["result"][0]
    vol = dict(zip(d["timestamp"], d["indicators"]["quote"][0]["volume"]))

    j = requests.get("https://api.twelvedata.com/time_series", params={
        "symbol": "XAU/USD", "interval": "1h", "outputsize": 500,
        "timezone": "UTC", "apikey": os.environ["TD_KEY"]}, timeout=20).json()
    if "values" not in j:
        raise SystemExit("TwelveData: " + str(j.get("message")))

    out = []
    for v in reversed(j["values"]):
        t = calendar.timegm(time.strptime(v["datetime"], "%Y-%m-%d %H:%M:%S"))
        if vol.get(t) is not None and t + 3600 <= time.time():
            out.append((float(v["high"]), float(v["low"]),
                        float(v["close"]), vol[t], t))
    return out

def signal(c, end):
    bsl = ssl = None
    for i in range(2 * N, end + 1):
        w = c[i - 2 * N:i + 1]
        if w[N][0] == max(x[0] for x in w): bsl = w[N][0]
        if w[N][1] == min(x[1] for x in w): ssl = w[N][1]
        h, l, close, vol, _ = c[i]
        if i == end and vol > 1.5 * sum(x[3] for x in c[i-20:i]) / 20:
            buy = ssl is not None and l < ssl < close
            sell = bsl is not None and h > bsl > close
            if buy != sell:
                atr = sum(max(c[j][0] - c[j][1], abs(c[j][0] - c[j-1][2]),
                              abs(c[j][1] - c[j-1][2]))
                          for j in range(i - 13, i + 1)) / 14
                sl = l - 0.2 * atr if buy else h + 0.2 * atr
                tp = close + 2 * (close - sl)
                side = "خرید" if buy else "فروش"
                return f"طلا H1 | {side}\nقیمت: {close:.2f}\nSL: {sl:.2f}\nTP: {tp:.2f}"
        if bsl is not None and h > bsl: bsl = None
        if ssl is not None and l < ssl: ssl = None

def send(text):
    r = requests.post(
        f"https://api.telegram.org/bot{os.environ['TOKEN']}/sendMessage",
        data={"chat_id": os.environ["CHAT_ID"], "text": text}, timeout=20)
    if not r.ok:
        raise SystemExit(f"Telegram error {r.status_code}: {r.text}")

last = int(open("last.txt").read()) if os.path.exists("last.txt") else 0
c = candles()
if len(c) < 100:
    raise SystemExit("داده کافی نیست")

if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
    send(f"✅ ربات وصل است (H1)\nقیمت انس: {c[-1][2]:.2f}")

for i in range(len(c) - 3, len(c)):
    if c[i][4] > max(last, time.time() - 3 * 3600):
        text = signal(c, i)
        if text:
            send(text)
open("last.txt", "w").write(str(c[-1][4]))
