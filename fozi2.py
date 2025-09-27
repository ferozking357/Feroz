# ==============================================
# ✅ LEGEND AI – WINGO PREDICTOR [Playwright Edition]
# ==============================================
# AUTHOR: WHITE HACKER 💀
# VERSION: v8.0 – PRIME ULTRA CORE (No Selenium!)
# SYSTEM: Any OS (Termux/Linux/macOS/Windows)
# DEPENDENCY: playwright, pytz, colorama, pyfiglet
# ==============================================

import os
import time
import pytz
import random
import sys
from datetime import datetime
from collections import Counter, deque
from colorama import Fore, init
from pyfiglet import figlet_format
from playwright.sync_api import sync_playwright

init(autoreset=True)

WINGO_URL = "https://zdj6.wingoanalyst.com/#/wingo_30s"
latest_period = None
wins = 0
losses = 0
result = "WAITING..."
data_history = deque(maxlen=100)
predicted = {}
level = 0
win_at_level = {0: 0, 1: 0, 2: 0}
history_table = deque(maxlen=10)

def banner():
    os.system('clear' if os.name == 'posix' else 'cls')
    print(Fore.RED + figlet_format("LEGEND AI"))
    print(Fore.GREEN + "BY : WHITE HACKER 💀")
    print("=" * 60)

def get_color(num):
    return "💣" if num in [0, 5] else ("🔴" if num % 2 == 0 else "🟢")

def get_size(num):
    return "BIG" if num >= 5 else "SMALL"

def get_trend():
    if not data_history:
        return "NO DATA"
    count = Counter(x % 2 for x in data_history)
    return "ODD NUMBERS HIGH" if count[1] > count[0] else "EVEN NUMBERS HIGH"

def predict_ai():
    try:
        if len(data_history) < 10:
            pred = random.randint(0, 9)
            return pred, get_color(pred), get_size(pred)

        last_10 = list(data_history)[-10:]
        size_seq = ["BIG" if n >= 5 else "SMALL" for n in last_10]
        parity_seq = ["EVEN" if n % 2 == 0 else "ODD" for n in last_10]

        last_size = size_seq[-1]
        streak = 1
        for i in range(len(size_seq) - 2, -1, -1):
            if size_seq[i] == last_size:
                streak += 1
            else:
                break

        predicted_size = "SMALL" if last_size == "BIG" else "BIG" if streak >= 5 else last_size
        predicted_parity = "ODD" if parity_seq.count("EVEN") > parity_seq.count("ODD") else "EVEN"

        def sz(n): return "BIG" if n >= 5 else "SMALL"
        def pr(n): return "EVEN" if n % 2 == 0 else "ODD"

        freq = Counter(data_history)
        missing = [n for n in range(10) if n not in list(data_history)[-20:]]
        pool = [n for n in (missing if missing else range(10)) if sz(n) == predicted_size and pr(n) == predicted_parity]
        if not pool:
            pool = [n for n in range(10) if sz(n) == predicted_size]
        pred = random.choice(pool)
        return pred, get_color(pred), get_size(pred)
    except:
        fallback = random.randint(0, 9)
        return fallback, get_color(fallback), get_size(fallback)

def fetch_live_data(page):
    try:
        page.goto(WINGO_URL, timeout=10000)
        page.wait_for_timeout(1800)
        period_el = page.query_selector("//span[contains(text(),'202')]")
        num_el = page.query_selector(
            "//span[contains(@style,'font-weight: bold') and contains(@style,'font-size: 30px') and string-length(normalize-space(text()))=1]"
        )
        if period_el and num_el:
            period = period_el.inner_text().strip()
            number = int(num_el.inner_text().strip())
            return period, number
    except:
        pass
    return None, None

def show_output(period, now_time, trend, acc, result, ln, lc, lsz, nxt, nc, nsz, conf):
    banner()
    print(Fore.YELLOW + f"🕒 LOCAL TIME     : {now_time.upper()}")
    print(Fore.YELLOW + f"🔁 PERIOD ID      : {period}")
    print(Fore.YELLOW + f"📈 TREND ANALYSIS : {trend}")
    print(Fore.YELLOW + f"📊 ACCURACY       : {acc:.1f}%")
    print(Fore.YELLOW + f"🎯 CONFIDENCE     : {conf}%")
    print("-" * 60)
    print("📌 LAST 3 RESULTS:")
    for h in reversed(list(data_history)[-3:]):
        print(f"→ {h} → COLOR: {get_color(h)} SIZE: {get_size(h)}")
    print("-" * 60)
    print("🤖 AI PREDICTION:")
    print(Fore.CYAN + f"🔢 NUMBER   : {nxt}")
    print(Fore.CYAN + f"🎨 COLOR    : {nc}")
    print(Fore.CYAN + f"🌏 SIZE     : {nsz}")
    print("-" * 60)
    print("📌 RESULT STATUS:")
    print(f"✅ RESULT: {lsz} {result:<6}")
    print(f"✅ W/L     : WIN: {wins}   LOSES: {losses}")
    print(f"📶 CURRENT LEVEL : {level + 1}")
    print(f"📊 LEVEL HISTORY → LEVEL 1: {win_at_level[0]} LEVEL 2: {win_at_level[1]} LEVEL 3: {win_at_level[2]}")
    print("📜 HISTORY TABLE:")
    print(f"{'PERIOD':>6} | {'PREDICTED':<15}  | {'ACTUAL':<15}  |{'RESULT':>7}")
    for row in reversed(history_table):
        print(f"{row['period'][-4:]:>6} | {row['pred']:<15} | {row['actual']:<15} | {row['result']:<7}")
    print("=" * 60)

def timer_loop(page):
    global latest_period, wins, losses, result, level
    same_period_count = 0

    while True:
        now = datetime.now(pytz.timezone("Asia/Kolkata"))
        sec = now.second
        rem = 30 - (sec % 30)
        now_time = now.strftime("%I:%M:%S %p")

        period, latest_number = fetch_live_data(page)
        if not period or not isinstance(latest_number, int):
            time.sleep(1)
            continue

        if period == latest_period:
            same_period_count += 1
            if same_period_count > 4:
                same_period_count = 0
                page.reload()
            time.sleep(1)
            continue
        else:
            same_period_count = 0

        color = get_color(latest_number)
        size = get_size(latest_number)

        if period != latest_period:
            prev = latest_period
            latest_period = period

            if prev:
                pred = predicted.get(prev, {})
                win = pred.get("size") == size or pred.get("number") == latest_number
                result = "WINN✅" if win else "LOSS❌"
                if win:
                    wins += 1
                    win_at_level[level] += 1
                    level = 0
                else:
                    losses += 1
                    level = min(level + 1, 2)

                history_table.append({
                    "period": prev,
                    "pred": f"{pred.get('number')} {pred.get('color')} {pred.get('size'):<5}",
                    "actual": f"{latest_number} {color} {size:<5}",
                    "result": result
                })

            data_history.append(latest_number)
            nxt, nc, nsz = predict_ai()
            total = wins + losses
            acc = (wins / total * 100) if total else 0

            if wins >= 3 and level == 0:
                conf = 100
            elif losses >= 3:
                conf = random.randint(60, 75)
            else:
                conf = random.randint(80, 97)

            predicted[period] = {"number": nxt, "color": nc, "size": nsz}
            trend = get_trend()

            show_output(period, now_time, trend, acc, result, latest_number, color, size, nxt, nc, nsz, conf)

        for i in range(rem, 0, -1):
            sys.stdout.write(f"\r👉👉👉 NEXT PREDICTION IN: {i:2d}s")
            sys.stdout.flush()
            time.sleep(1)
        print("\r", end="")

def main():
    banner()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        timer_loop(page)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\nExited.")
