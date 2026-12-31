import json, urllib.request, urllib.error, concurrent.futures, pathlib

SITES = {
    "tickera": "tickera.com",
    "venuera": "venuera.com",
    "restrict": "restrict.io",
    "fythemes": "fythemes.com",
    "fyplugins": "fyplugins.com",
}

def check(domain):
    try:
        req = urllib.request.Request("https://" + domain + "/", headers={"User-Agent": "Mozilla/5.0 (SuppeyStatus)"})
        with urllib.request.urlopen(req, timeout=12) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
    codes = list(ex.map(check, SITES.values()))

out = {}
up = warn = down = 0
down_names = []
for (key, domain), code in zip(SITES.items(), codes):
    if 0 < code < 400:
        out[key] = "🟢"
        up += 1
    elif 400 <= code < 500:
        out[key] = "🟡"
        warn += 1
    else:
        out[key] = "🔴"
        down += 1
        down_names.append(domain)
    out[key + "_kod"] = str(code)

out["skora"] = f"{up}/{len(SITES)}"
if down == 1:
    out["stanje"] = "pao " + down_names[0]
elif down > 1:
    out["stanje"] = f"{down} sajta pala"
elif warn:
    out["stanje"] = "svi rade, uz upozorenje"
else:
    out["stanje"] = "svi sajtovi rade"

p = pathlib.Path("status.json")
text = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
if not p.exists() or p.read_text(encoding="utf-8") != text:
    p.write_text(text, encoding="utf-8")
    print("promenjeno")
else:
    print("isto")
