#!/usr/bin/env python3
"""Prepare a parallel FLORES-200 slice without changing text content."""
import argparse,csv,hashlib,json,unicodedata
from pathlib import Path
DEFAULT_LANGUAGES=["eng_Latn","hin_Deva","kan_Knda","tam_Taml"]
def load_file(path):
    # Keep blank records so validation can catch alignment problems.
    return [unicodedata.normalize("NFC",line.rstrip("\r\n"))
            for line in path.read_text(encoding="utf-8").splitlines()]
def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--flores-root",required=True,help="Extracted FLORES-200 root with dev/devtest directories")
    ap.add_argument("--split",choices=["dev","devtest"],default="devtest")
    ap.add_argument("--languages",nargs="+",default=DEFAULT_LANGUAGES)
    ap.add_argument("--out",required=True); args=ap.parse_args()
    root=Path(args.flores_root); out=Path(args.out); out.parent.mkdir(parents=True,exist_ok=True)
    lines={}; paths={}
    for lang in args.languages:
        path=root/args.split/f"{lang}.{args.split}"
        if not path.is_file(): raise FileNotFoundError(f"Missing expected FLORES file: {path}")
        lines[lang]=load_file(path); paths[lang]=path
    lengths={lang:len(rows) for lang,rows in lines.items()}
    if len(set(lengths.values()))!=1: raise ValueError(f"Parallel files have different line counts: {lengths}")
    if any(not row.strip() for rows in lines.values() for row in rows): raise ValueError("Blank sentence found")
    with out.open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f); writer.writerow(["sentence_id","language","text"])
        for i in range(lengths[args.languages[0]]):
            for lang in args.languages: writer.writerow([i+1,lang,lines[lang][i]])
    manifest={"dataset":"FLORES-200","split":args.split,"languages":args.languages,
        "sentence_count":lengths[args.languages[0]],
        "preprocessing":"NFC normalization; remove line endings; preserve case, punctuation, internal spacing",
        "source_sha256":{lang:sha256(path) for lang,path in paths.items()},
        "prepared_csv_sha256":sha256(out)}
    out.with_suffix(out.suffix+".manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
