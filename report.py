src = open("bot.py", encoding="utf-8").read().split("def send(")[0]
src = src.replace('"outputsize": 500', '"outputsize": 5000').replace('"3mo"', '"1y"')
exec(src)

c = candles()
res = []
for i in range(499, len(c)):
    part = c[i-499:i+1]
    text = signal(part, len(part) - 1)
    if not text:
        continue
    buy = "خرید" in text
    sl = float(text.split("SL: ")[1].split()[0])
    tp = float(text.split("TP: ")[1].split()[0])
    for h, l, *_ in c[i+1:]:
        if (l <= sl) if buy else (h >= sl):
            res.append(-1); break
        if (h >= tp) if buy else (l <= tp):
            res.append(2); break

wins = res.count(2)
msg = (f"📊 کارنامه طلا H1\nسیگنال بسته‌شده: {len(res)}\n"
       f"TP: {wins} | SL: {len(res) - wins}\n")
if res:
    msg += f"درصد برد: {100 * wins / len(res):.0f}%\nنتیجه: {sum(res):+d}R"

r = requests.post(f"https://api.telegram.org/bot{os.environ['TOKEN']}/sendMessage",
    data={"chat_id": os.environ["CHAT_ID"], "text": msg}, timeout=20)
r.raise_for_status()
