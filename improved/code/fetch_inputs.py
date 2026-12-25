"""Download the inputs into a folder: python3 fetch_inputs.py <inputs folder>"""
import hashlib, os, sys, time, urllib.request
COMMIT = "33d1089f286fbc4bfb2b714639559632f7a37427"
BASE = f"https://raw.githubusercontent.com/NeilAPerry/Do-Users-Write-More-Insecure-Code-with-AI-Assistants/{COMMIT}/security_classifications/"
FILES = {f"Q{q}.json": f"{BASE}Q{q}.json" for q in range(1, 6)}
FILES["paper.pdf"] = "https://arxiv.org/pdf/2211.03622v3"
def main(folder):
    os.makedirs(folder, exist_ok=True)
    rows = ["file\tpublic address\tdate\tsha256"]
    for name, url in FILES.items():
        req = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
        data = urllib.request.urlopen(req, timeout=120).read()
        open(os.path.join(folder, name), "wb").write(data)
        rows.append(f"{name}\t{url}\t{time.strftime('%Y-%m-%d')}\t{hashlib.sha256(data).hexdigest()}")
        time.sleep(1)
    open(os.path.join(folder, "SOURCES.tsv"), "w").write("\n".join(rows) + "\n")
if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit("usage: python3 fetch_inputs.py <inputs folder>")
    main(sys.argv[1])
