src = open("bot.py", encoding="utf-8").read().split("def send(")[0]
src = src.replace('"outputsize": 500', '"outputsize": 5000').replace('"3mo"', '"1y"')
exec(src)

def rsi_list(cl, n=14):
    out, up, dn = [50] * len(cl), 0, 0
    for k in range(1, len(cl)):
        d = cl[k] - cl[k-1]
        a = 1 / min(k, n)
        up += (max(d, 0) - up) * a
        dn += (max(-d, 0) - dn) * a
        out[k] = 100 * up / (up + dn) if up + dn else 50
    return out

def divergence(part, buy):
    rsi = rsi_list([x[2] for x in part])
    col, best = (1, min) if buy else (0, max)
    for p in range(len(part) - 1 - N, N - 1, -1):
        if part[p][col] == best(x[col] for x in part[p-N:p+N+1]):
            return rsi[-1] > rsi[p] if buy else rsi[-1] < rsi[p]
    return False

c = candles()
base, filt = [], []
for i in range(499, len(c)):
    part = c[i-499:i+1]
    text = signal(part, len(part) - 1)
    if not text:
        continue
    buy = "خرید" in text
    sl = float(text.split("SL: ")[1].split()[0])
    tp = float(text.split("TP: ")[1].split()[0])
    div = divergence(part, buy)
    for h, l, *_ in c[i+1:]:
        hit_sl = (l <= sl) if buy else (h >= sl)
        hit_tp = (h >= tp) if buy else (l <= tp)
        if hit_sl or hit_tp:
            r = -1 if hit_sl else 2
            base.append((i, r))
            if div:
                filt.append((i, r))
            break

mid = (499 + len(c)) // 2

def stats(name, res):
    if not res:
        return f"{name}: بدون سیگنال"
    total = sum(r for _, r in res)
    wins = sum(r == 2 for _, r in res)
    first = sum(r for i, r in res if i < mid)
    return (f"{name}\nتعداد: {len(res)} | برد: {100 * wins / len(res):.0f}%\n"
            f"نتیجه: {total:+d}R | با هزینه: {total - 0.1 * len(res):+.1f}R\n"
            f"نیمه اول: {first:+d}R | نیمه دوم: {total - first:+d}R")

msg = "📊 طلا H1\n\n" + stats("حجم + نقدینگی", base) + "\n\n" + stats("+ واگرایی RSI", filt)
r = requests.post(f"https://api.telegram.org/bot{os.environ['TOKEN']}/sendMessage",
    data={"chat_id": os.environ["CHAT_ID"], "text": msg}, timeout=20)
r.raise_for_status()
