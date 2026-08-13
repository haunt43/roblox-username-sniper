import os, random, time, requests, string, threading, itertools
from concurrent.futures import ThreadPoolExecutor

BANNER = r"""
   _____ ______ _____ _____ ______ _____ _____ _ _ _____ _____ ______ _____
  / ____| ____/ ____| __ \| ____|/ ____| / ____| \ | |_ _| __ \| ____| __ \
 | (___ | |__ | | | |__) | |__ | (___ | (___ | \| | | | | |__) | |__ | |__) |
  \___ \| __|| | | _ /| __| \___ \ \___ \|. ` | | | | ___/| __| | _ /
  ____) | |___| |____| | \ \| |____ ____) | ____) | |\ |_| |_| | | |____| | \ \
 |_____/|______\_____|_| \_\______|_____/ |_____/|_| \_|_____|_| |______|_| \_\

  >> SECRES SNIPER | VOWELS / LIST / BASIC / CUSTOM <<
"""

PROXY_FILE = "proxies.txt"
proxies = []

def parse_proxy(line):
    line = line.strip()
    if not line or line.startswith("#"): return None
    if line.count(":") == 3 and "@" not in line and "http" not in line:
        ip, port, user, pwd = line.split(":")
        return f"http://{user}:{pwd}@{ip}:{port}"
    if "://" in line:
        return line
    return "http://" + line

if os.path.exists(PROXY_FILE):
    with open(PROXY_FILE) as f:
        for l in f:
            p = parse_proxy(l)
            if p: proxies.append(p)
    random.shuffle(proxies)

lock = threading.Lock()
found_global, checked_global, fail_count = [], 0, 0
start_time = time.time()

def check_roblox_real(username):
    global fail_count
    for _ in range(5):
        proxy_str = random.choice(proxies) if proxies else None
        proxy_dict = {"http": proxy_str, "https": proxy_str} if proxy_str else None
        try:
            r = requests.get(
                f"https://auth.roblox.com/v1/usernames/validate?birthday=2000-01-01T00:00:00.000Z&context=Signup&username={username}",
                proxies=proxy_dict, timeout=10, headers={"User-Agent":"Mozilla/5.0"}
            )
            if r.status_code == 429:
                time.sleep(0.6)
                continue
            if r.status_code!= 200:
                continue
            code = r.json().get("code")
            if code == 0: return True
            if code in [1,2]: return False
            return False
        except:
            with lock: fail_count += 1
            time.sleep(0.2)
            continue
    return None

def gen_vowel_name(total_chars):
    total_chars = max(3, min(20, total_chars))
    onsets = ["b","c","d","f","g","h","j","k","l","m","n","p","r","s","t","v","w","z","br","cr","fl","gl","li","lu","mi","na","ra","so","vi","ae","lo","sa"]
    vowels = ["a","e","i","o","u","ae","ia","io","ou","ei","ai"]
    ends = ["","n","r","s","ra","la","na","ri","li","ve","re","ia","ae"]
    name = ""
    while len(name) < total_chars:
        syl = random.choice(onsets) + random.choice(vowels) if random.random()<0.6 else random.choice(vowels) + random.choice(ends)
        if len(name) + len(syl) > total_chars:
            name += random.choice(["a","e","i","o","u","n","r","s","l"]) * (total_chars - len(name))
            break
        name += syl
    return name[:total_chars].lower()

def gen_basic(length, mode):
    if mode == "letters": chars = string.ascii_lowercase
    elif mode == "numbers": chars = string.digits
    else: chars = string.ascii_lowercase + string.digits
    return "".join(random.choice(chars) for _ in range(length))

def clear(): os.system('cls' if os.name=='nt' else 'clear')

def worker(username, target):
    global checked_global, found_global
    res = check_roblox_real(username)
    with lock:
        checked_global += 1
        cps = checked_global / max(1, time.time() - start_time)
        if res is True:
            if username not in found_global:
                found_global.append(username)
                with open("found.txt","a") as f: f.write(username+"\n")
            print(f" [{checked_global}] {username:<30} FREE ✅ | {len(found_global)}/{target} | {cps:.1f}/s")
        elif res is False:
            print(f" [{checked_global}] {username:<30} taken | {len(found_global)}/{target} | {cps:.1f}/s")
        else:
            print(f" [{checked_global}] {username:<30} RETRY | fails:{fail_count}")

def main():
    global start_time, found_global, checked_global, fail_count
    clear()
    print(BANNER)
    threads = min(10, max(4, len(proxies)//4)) if proxies else 4
    print(f" Proxies: {len(proxies)} loaded | Threads: {threads}")
    print("="*90)
    while True:
        print("""
  [1] VOWELS MODE - Infinite pronounceable
  [2] LIST MODE - Combine words from lists/
  [3] BASIC MODE - Custom letters/numbers
  [4] CUSTOM MODE - word + numbers brute force (new)
  [5] Reload proxies
  [0] Exit
""")
        print("="*90)
        choice = input(" Select > ").strip()
        if choice == "0": break
        if choice == "5":
            proxies.clear()
            if os.path.exists(PROXY_FILE):
                with open(PROXY_FILE) as f:
                    for l in f:
                        p = parse_proxy(l)
                        if p: proxies.append(p)
            print(f" Reloaded {len(proxies)} proxies")
            continue

        found_global, checked_global, fail_count = [], 0, 0
        start_time = time.time()

        if choice == "1":
            clear(); print(BANNER)
            try:
                total_chars = int(input("\n Max characters EXACT (3-12) > ") or 6)
                amount = int(input(" How many to find > ") or 10)
            except: continue
            print(f"\n Generating EXACT {total_chars} chars\n")
            with ThreadPoolExecutor(max_workers=threads) as ex:
                while len(found_global) < amount:
                    for _ in range(threads):
                        ex.submit(worker, gen_vowel_name(total_chars), amount)
                        time.sleep(0.12)
                    time.sleep(0.3)
            input("\n Done. Enter...")

        elif choice == "2":
            clear(); print(BANNER)
            words = []
            if os.path.exists("lists"):
                for file in os.listdir("lists"):
                    try:
                        with open(f"lists/{file}", errors="ignore") as f:
                            words += [l.strip().lower() for l in f if l.strip()]
                    except: pass
            words = list(set(words))
            random.shuffle(words)
            print(f"\n Loaded {len(words)} words")
            try:
                num_words = int(input(" Number of words to combine (1=single, 2=2 words) > ") or 1)
                max_chars = int(input(" Max chars filter (0=no filter) > ") or 0)
                amount = int(input(" How many to find > ") or 10)
            except: continue
            def gen_combined():
                if num_words <= 1: return random.choice(words)
                picked = [random.choice(words) for _ in range(num_words)]
                combined = "".join(picked)
                if max_chars>0 and len(combined)>max_chars: combined = combined[:max_chars]
                return combined
            with ThreadPoolExecutor(max_workers=threads) as ex:
                while len(found_global) < amount:
                    for _ in range(threads*2):
                        name = gen_combined()
                        if max_chars>0 and len(name)>max_chars: continue
                        ex.submit(worker, name, amount)
                        time.sleep(0.12)
                    time.sleep(0.3)
            input("\n Done. Enter...")

        elif choice == "3":
            clear(); print(BANNER)
            print("\n [a] letters only\n [b] numbers only\n [c] both\n")
            m=input(" a/b/c > ").lower()
            mode="letters" if m=="a" else "numbers" if m=="b" else "both"
            try:
                length=int(input(" Number of chars (3-20) > ") or 5)
                amount=int(input(" How many to find > ") or 10)
            except: continue
            with ThreadPoolExecutor(max_workers=threads) as ex:
                while len(found_global) < amount:
                    for _ in range(threads*2):
                        ex.submit(worker, gen_basic(length, mode), amount)
                        time.sleep(0.12)
                    time.sleep(0.3)
            input("\n Done. Enter...")

        elif choice == "4":
            clear(); print(BANNER)
            print("\n >> CUSTOM MODE - brute force numbers at end of word <<\n")
            base_word = input(" Enter base word (ex: shadow) > ").strip().lower()
            if not base_word: continue
            try:
                num_digits = int(input(f" How many numbers at end? (1=0-9, 2=00-99, 3=000-999) > ") or 2)
                amount = int(input(" How many FREE to find? (0 = check ALL combos) > ") or 10)
            except: continue

            total_combos = 10 ** num_digits
            print(f"\n Will check {base_word} + {total_combos} combos: {base_word}{'0'*num_digits} to {base_word}{'9'*num_digits}")
            print(f" Example: {base_word}{''.join(['0']*num_digits)}, {base_word}{''.join(['1']*num_digits)},...\n")

            # generate all combos in order 000,001,002...
            all_names = [f"{base_word}{str(i).zfill(num_digits)}" for i in range(total_combos)]
            random.shuffle(all_names) # shuffle so you get hits faster, not in order

            print(f" Starting {threads} threads...\n")
            with ThreadPoolExecutor(max_workers=threads) as ex:
                for i in range(0, len(all_names), threads):
                    if amount!= 0 and len(found_global) >= amount:
                        break
                    batch = all_names[i:i+threads]
                    for name in batch:
                        ex.submit(worker, name, amount if amount!=0 else total_combos)
                        time.sleep(0.12)
                    time.sleep(0.2)
                    # if amount=0, run through all
                    if checked_global >= total_combos:
                        break

            print(f"\n Done. Checked {checked_global}/{total_combos}. Found {len(found_global)}")
            input("\n Enter to return...")

        clear(); print(BANNER)
        print(f" Proxies: {len(proxies)} loaded | Threads: {threads}\n")
        print("="*90)

if __name__=="__main__":
    main()