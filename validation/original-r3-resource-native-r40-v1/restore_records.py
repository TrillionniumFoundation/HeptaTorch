#!/usr/bin/env python3
"""Restore every byte of the fixed prior source, oracle and failure records."""
import argparse,base64,lzma,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
def main():
 c.guard();p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--archive",type=Path,required=True);p.add_argument("--archive-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw,archive_pin=c.read(c.direct(a.archive));c.need(c.sha(raw)==a.archive_sha256,"complete fixed archive index");index=c.parse(raw)
 c.need(index["schema"]=="heptatorch.r3-resource.material-archive.r40.v1","prior records schema")
 package=a.archive.parent.parent;pieces=[]
 for name in index["part_order"]:pieces.append(c.read(package/c.relative(name),index["parts"][name])[0])
 compressed=base64.b64decode(b"".join(pieces),validate=True);c.need(len(compressed)==index["xz"]["bytes"]and c.sha(compressed)==index["xz"]["sha256"],"whole compressed original archive")
 body=lzma.decompress(compressed);c.need(len(body)==index["raw_json"]["bytes"]and c.sha(body)==index["raw_json"]["sha256"],"whole original record archive")
 bundle=c.parse(body);c.need(bundle["schema"]=="heptatorch.r3-resource.material-records.r40.v1"and set(bundle["records"])==set(index["files"])and len(bundle["records"])==index["record_count"],"all original records and membership")
 out=c.direct(a.output);c.need(not out.exists()and out.parent.is_dir(),"fresh archive restoration");out.mkdir(mode=0o700);outputs={}
 for name,row in bundle["records"].items():
  member=base64.b64decode(row["base64"],validate=True);pin=index["files"][name]
  c.need(len(member)==pin["bytes"]and c.sha(member)==pin["sha256"]and {k:row["original"][k]for k in("bytes","sha256","mode")}==pin,"every original full record digest")
  path=out/c.relative(name);c.put(path,member);path.chmod(pin["mode"]);outputs[name]=c.read(path,pin,watch=False)[1]
 for name,pin in outputs.items():c.need(c.read(out/c.relative(name),index["files"][name])[1]==pin,"all restored bytes and nine physical fields")
 c.unchanged()
 receipt=c.put(out.parent/(out.name+"-restoration.json"),c.encoded({"schema":"heptatorch.r3-resource.material-restoration.r40.v1","status":"PASS_ALL_ORIGINAL_RECORDS_RESTORED","archive":archive_pin,"records":index["record_count"],"files":outputs,"all_full_bytes_and_nine_fields":True,"historical_native_credit_transferred":False}))
 print(c.encoded({"status":"PASS_ALL_ORIGINAL_RECORDS_RESTORED","report":receipt,"records":index["record_count"]}).decode(),end="",flush=True)
if __name__=="__main__":main()
