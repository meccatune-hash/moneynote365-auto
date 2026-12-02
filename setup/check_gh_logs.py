# -*- coding: utf-8 -*-
import os, requests, zipfile, io
from dotenv import load_dotenv
load_dotenv()

OWNER = "meccatune-hash"
REPO = "moneynote365-auto"
TOKEN = os.getenv("GITHUB_TOKEN")
hdrs = {"Authorization": f"token {TOKEN}", "Accept": "application/vnd.github+json"}

r = requests.get(f"https://api.github.com/repos/{OWNER}/{REPO}/actions/runs?per_page=15", headers=hdrs, timeout=15).json()
checked = 0
for run in r.get("workflow_runs", []):
    if "Category" in run["name"] or "Daily Investment" in run["name"]:
        print("\n=== RUN:", run["id"], run["name"], run["created_at"], run["conclusion"], "===")
        lr = requests.get(f"https://api.github.com/repos/{OWNER}/{REPO}/actions/runs/{run['id']}/logs", headers=hdrs, timeout=20)
        if lr.status_code == 200:
            z = zipfile.ZipFile(io.BytesIO(lr.content))
            print("Files:", z.namelist())
            for fn in z.namelist():
                txt = z.read(fn).decode("utf-8", errors="ignore")
                if "Step" in txt or "차단" in txt or "발행" in txt or "오류" in txt or "main" in fn.lower() or "report" in fn.lower():
                    print("--- LOG:", fn, "---")
                    print(txt[-2000:])
        checked += 1
        if checked >= 2:
            break
