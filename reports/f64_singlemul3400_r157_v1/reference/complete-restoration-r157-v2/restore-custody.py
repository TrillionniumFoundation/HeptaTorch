#!/usr/bin/env python3
"""Restore only the previously archived complete custody, without scanning its source installation."""
import argparse,base64,hashlib,json,sys
from pathlib import Path
def fail(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--sha256",required=True);a=p.parse_args()
 fail(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated data reconstruction")
 config_raw=a.config.read_bytes();fail(pin(config_raw)["sha256"]==a.sha256,"whole frozen configuration")
 c=json.loads(config_raw);basis_raw=Path(c["basis"]["path"]).read_bytes();fail(pin(basis_raw)==c["basis"]["pin"],"whole original reference80 reader")
 scope={"__name__":"original_reference80_pure_basis","__file__":c["basis"]["path"]}
 exec(compile(basis_raw,c["basis"]["path"],"exec",dont_inherit=True,optimize=0),scope)
 read,want,parse,single_gzip=map(scope.__getitem__,("read","want","parse","single_gzip"))
 manifest_raw=want(read(c["manifest"]["path"]),c["manifest"]["pin"],"whole original43 manifest");manifest=parse(manifest_raw)
 fail(len(manifest["parts"])==43,"all43 original parts")
 pieces=[];rows=[]
 for row in manifest["parts"]:
  path=Path(c["parts_root"])/row["path"];raw=want(read(path),{k:row[k] for k in ("bytes","sha256")},"whole original base64 fragment")
  fail(raw.endswith(b"\n") and raw.count(b"\n")==1,"exact base64 LF")
  b=want(base64.b64decode(raw[:-1],validate=True),{k:row["raw"][k] for k in ("bytes","sha256")},"whole decoded fragment")
  pieces.append(b);rows.append(dict(path=str(path),transport=pin(raw),decoded=pin(b),blob=row["blob"]))
 compressed=want(b"".join(pieces),{k:manifest["gzip"][k] for k in ("bytes","sha256")},"whole original compressed custody")
 raw=want(single_gzip(compressed,manifest["original_custody"]["bytes"]),{k:manifest["original_custody"][k] for k in ("bytes","sha256")},"whole exact original custody")
 fail(pin(raw)==c["custody"],"independent fixed full custody identity")
 out=Path(c["output"]);fail(not out.exists(),"fresh data-only restoration");out.mkdir(mode=0o700,parents=True)
 for name,data in (("complete-private-custody.json",raw),("complete-private-custody.json.gz",compressed)):
  target=out/name;target.write_bytes(data);target.chmod(0o600);fail(read(target)==data,"whole restored artifact reread")
 for row in rows:fail(pin(read(row["path"]))==row["transport"],"all43 inputs unchanged")
 fail(read(a.config)==config_raw and read(c["manifest"]["path"])==manifest_raw and read(c["basis"]["path"])==basis_raw,"whole code/config/manifest unchanged")
 fail(scope["AUDIT"]==dict(process_attempts=0,network_attempts=0,Torch_import_attempts=0),"pure data only")
 result=dict(status="PASS_COMPLETE_ORIGINAL_CUSTODY_RESTORATION",original_custody=pin(raw),gzip=pin(compressed),parts=rows,original_full_manifest=pin(manifest_raw),basis_reader=pin(basis_raw),new_private_installation_scan=False,Torch_executed=False,native_executed=False,audit=scope["AUDIT"])
 report=scope["encode"](result);(out/"report.json").write_bytes(report);fail(read(out/"report.json")==report,"complete report reread")
 print(json.dumps(dict(status=result["status"],report=pin(report),custody=pin(raw),parts=len(rows)),sort_keys=True),flush=True)
if __name__=="__main__":main()
