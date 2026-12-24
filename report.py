src = open("bot.py", encoding="utf-8").read().split("def send(")[0]
src = src.replace('"outputsize": 500', '"outputsize": 5000').replace('"3mo"', '"1y"')
exec(src)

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
    ema = part[0][2]
    for x in part[1:]:
        ema += (x[2] - ema) * 2 / 201
    for h, l, *_ in c[i+1:]:
        hit_sl = (l <= sl) if buy else (h >= sl)
        hit_tp = (h >= tp) if buy else (l <= tp)
        if hit_sl or hit_tp:
            r = -1 if hit_sl else 2
            base.append((i, r))
            if (c[i][2] > ema) == buy:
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

msg = "📊 مقایسه طلا H1\n\n" + stats("بدون فیلتر", base) + "\n\n" + stats("با EMA200", filt)
r = requests.post(f"https://api.telegram.org/bot{os.environ['TOKEN']}/sendMessage",
    data={"chat_id": os.environ["CHAT_ID"], "text": msg}, timeout=20)
r.raise_for_status()
