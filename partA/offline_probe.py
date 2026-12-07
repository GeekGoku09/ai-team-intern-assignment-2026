#!/usr/bin/env python3
"""Measure denominator behavior with transparent, non-model controls."""
import argparse,csv,random,unicodedata,sys
from pathlib import Path
import regex
def load(path):
    return [unicodedata.normalize("NFC",raw.strip()) for raw in Path(path).read_text(encoding="utf-8").splitlines() if raw.strip()]
def summarize(rows,encode):
    tokens=[encode(s.lower()) for s in rows]
    old=sum(len(t)/len(s.lower().split(" ")) for t,s in zip(tokens,rows))/len(rows)
    fixed=sum(len(t)/len(s.lower().split()) for t,s in zip(tokens,rows))/len(rows)
    return old,fixed
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--english",required=True); ap.add_argument("--hindi",required=True); args=ap.parse_args()
    encoders={"utf8_byte":lambda s:list(s.encode("utf-8")),
              "grapheme_cluster":lambda s:regex.findall(r"\X",s)}
    result=[]
    for lang,path in (("eng",args.english),("hin",args.hindi)):
        rows=load(path); cp=sum(map(len,rows)); graph=sum(len(regex.findall(r"\X",s)) for s in rows)
        nbytes=sum(len(s.encode("utf-8")) for s in rows)
        literal=sum(len(s.split(" ")) for s in rows); words=sum(len(s.split()) for s in rows)
        repeated=sum("  " in s for s in rows)
        for name,encode in encoders.items():
            before,after=summarize(rows,encode)
            result.append([lang,name,len(rows),repeated,literal,words,cp,graph,nbytes,before,after,100*(after/before-1)])
        random.seed(1337); a=summarize(rows,encoders["utf8_byte"])
        random.seed(7); b=summarize(rows,encoders["utf8_byte"])
        print(f"{lang}: random.seed change leaves outputs identical: {a==b}")
    w=csv.writer(sys.stdout,lineterminator="\n")
    w.writerow(["language","control_tokenizer","sentences","repeated_space_rows","literal_split_fields",
                "whitespace_words","codepoints","grapheme_clusters","utf8_bytes",
                "v0_macro_tok_per_word","split_fixed_macro_tok_per_word","increase_percent"])
    w.writerows(result)
if __name__=="__main__": main()
