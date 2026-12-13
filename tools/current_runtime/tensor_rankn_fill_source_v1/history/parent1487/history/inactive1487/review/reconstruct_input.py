#!/usr/bin/env python3
"""Restore exact original local input bytes using the frozen 1486 parent."""
import argparse,hashlib,json
from pathlib import Path
def digest(b):return hashlib.sha256(b).hexdigest()
def restore(parent,template):
    assert len(parent)==4868484 and digest(parent)=="d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a"
    assert len(template)==235130 and digest(template)=="711954243f3494523072fc5b4a32e29956659ad67491f558ed510397803e5d2f"
    marker=b'"__EXACT_1486_PARENT_TEXT__"'
    assert template.count(marker)==1
    token=json.dumps(parent.decode("utf-8"),ensure_ascii=False).encode("utf-8")
    raw=template.replace(marker,token)
    assert len(raw)==5327262 and digest(raw)=="3cdf8ec7dd7e16c9392a52f93c0bf4b7ea12c61e854c80292cfa0c26d4f62037"
    return raw
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--parent",required=True);p.add_argument("--template",required=True);p.add_argument("--output",required=True);a=p.parse_args()
    raw=restore(Path(a.parent).read_bytes(),Path(a.template).read_bytes())
    with Path(a.output).open("xb")as f:f.write(raw)
    print(json.dumps({"bytes":len(raw),"sha256":digest(raw),"HIA_executed":False},sort_keys=True))
