#!/usr/bin/env python3
"""Reassemble the complete original60002 ZIP from frozen immutable base64 text parts."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
def need(x,m):
    if not x:raise AssertionError(m)
def main():
    p=argparse.ArgumentParser();p.add_argument("--manifest",type=Path,required=True);p.add_argument("--parts",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    raw=a.manifest.read_bytes();need(hashlib.sha256(raw).hexdigest()=="a010343d7928675cee4ea5762b08391628aece791ec29133846682f079d96207","exact complete actual manifest")
    m=json.loads(raw);data=bytearray()
    for row in m["parts"]:
        b=(a.parts/row["name"]).read_bytes()
        need(len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"],"entire base64 carrier")
        need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["actual_git"],"actual Git object identity")
        data+=base64.b64decode(b,validate=True)
    need(len(data)==m["compressed_bytes"] and hashlib.sha256(data).hexdigest()==m["compressed_sha256"],"whole compressed stream")
    d=zlib.decompressobj();out=d.decompress(data,m["original_bytes"]+1)
    need(len(out)==m["original_bytes"] and d.eof and not d.unused_data and not d.unconsumed_tail,"bounded complete single zlib stream")
    need(hashlib.sha256(out).hexdigest()==m["original_sha256"],"original ZIP whole identity")
    with a.output.open("xb") as f:f.write(out)
    print(json.dumps(dict(status="PASS_WHOLE_ORIGINAL_ZIP_REASSEMBLED",bytes=len(out),sha256=hashlib.sha256(out).hexdigest(),parts=len(m["parts"]),native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=="__main__":main()

