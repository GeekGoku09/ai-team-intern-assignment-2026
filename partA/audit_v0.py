#!/usr/bin/env python3
"""Reproduce the supplied v0 metric and compare isolated corrections."""
import argparse,unicodedata
from pathlib import Path
import tiktoken
def read_lines(path):
    return [unicodedata.normalize("NFC",raw.strip()) for raw in Path(path).read_text(encoding="utf-8").splitlines() if raw.strip()]
def analyze(lines,encode,split_mode="literal",macro=True):
    rows=[]
    for line in lines:
        line=line.lower(); tokens=len(encode(line))
        words=line.split(" ") if split_mode=="literal" else line.split()
        rows.append((tokens,len(words),len(line)))
    if macro:
        return (sum(t/w for t,w,_ in rows)/len(rows),sum(t/c for t,_,c in rows)/len(rows))
    return (sum(t for t,_,_ in rows)/sum(w for _,w,_ in rows),
            sum(t for t,_,_ in rows)/sum(c for _,_,c in rows))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--corpus",action="append",required=True,metavar="LANG=PATH")
    ap.add_argument("--tokenizer",default="gpt2"); args=ap.parse_args()
    enc=tiktoken.get_encoding(args.tokenizer)
    print("lang,lines,v0_macro_tok_per_literal_word,v0_macro_tok_per_codepoint,split_fixed_macro_tok_per_word,aggregate_tok_per_word")
    for spec in args.corpus:
        lang,path=spec.split("=",1); rows=read_lines(path)
        v0=analyze(rows,enc.encode,"literal",True); fixed=analyze(rows,enc.encode,"whitespace",True)
        aggregate=analyze(rows,enc.encode,"whitespace",False)
        print(f"{lang},{len(rows)},{v0[0]:.6f},{v0[1]:.6f},{fixed[0]:.6f},{aggregate[0]:.6f}")
if __name__=="__main__": main()
