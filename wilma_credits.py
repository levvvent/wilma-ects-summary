# counts credits (op) for my wilma courses
# codes from trays, credits from choices
import json, os, re, sys, getpass
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

CFG = os.path.expanduser("~/.wilma_config.json")
SID = os.path.expanduser("~/.wilma_session.json")
CODE = re.compile(r"^([A-ZÄÖÅ]+\d+)(?:\.|$)")  # MAA05.2 -> MAA05


def load(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def save(p, d):
    # 600 because the cookie is basically your password
    with open(os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        json.dump(d, f)


cfg = load(CFG)
if not cfg:
    cfg = {"login": input("login: ").strip(),
           "wilma_id": input("wilma id (!123456): ").strip(),
           "base": input("url (https://helsinki.inschool.fi): ").strip()}
    save(CFG, cfg)
base = cfg["base"].rstrip("/")
home = f"{base}/{cfg['wilma_id']}"
s = requests.Session()


def get(path):
    r = s.get(f"{home}/{path}", timeout=15, allow_redirects=False)
    if r.status_code == 200 and "login-page" not in r.text and "Istunnon tunniste ei kelpaa" not in r.text:
        return BeautifulSoup(r.text, "html.parser")


if old := load(SID):
    s.cookies.set("Wilma2SID", old.get("Wilma2SID", ""), domain=urlparse(base).hostname)

trays = get("trays")
if trays is None:
    s.cookies.clear()
    pw = getpass.getpass("password: ")
    try:
        sid = s.get(f"{base}/index_json", timeout=10).json()["SessionID"]
    except (ValueError, KeyError):
        sys.exit("no session id from wilma, wrong url?")
    s.post(f"{base}/login", data={"Login": cfg["login"], "Password": pw, "SESSIONID": sid},
           timeout=10, allow_redirects=False)
    if "Wilma2SID" not in s.cookies or (trays := get("trays")) is None:
        sys.exit(f"login failed (rm {CFG} if the details are wrong)")
    save(SID, {"Wilma2SID": s.cookies["Wilma2SID"]})
 
table = trays.select_one("table.trayoverview") or sys.exit("no course table on trays")
mine = set()
for tr in table.find_all("tr")[1:]:
    for td in tr.find_all("td"):
        if m := CODE.match(td.get_text(" ", strip=True)):
            mine.add(m[1])
 
choices = get("choices?view=choices") or sys.exit("can't open choices")
op = {}
for tr in choices.select("#choices-table tr"):
    tds = tr.find_all("td", recursive=False)
    a = tds[0].find("a") if len(tds) >= 3 else None
    name = a.get_text(" ", strip=True) if a else ""
    code = CODE.match(name.split()[0]) if name else None
    n = re.search(r"\d+(?:[.,]\d+)?", tds[2].get_text()) if code else None
    if n:
        op.setdefault(code[1], float(n[0].replace(",", ".")))

got = sorted(mine & op.keys())
print(f"{len(mine)} courses")
for c in got:
    print(f"  {c}: {op[c]:g} op")
print(f"\ntotal: {sum(op[c] for c in got):g} op")
if nope := sorted(mine - op.keys()):
    print("no credits for:", ", ".join(nope))
