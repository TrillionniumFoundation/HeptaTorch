#!/usr/bin/env python3
"""Restore exact original compressed SOURCE VM evidence; executes no HIA or native code."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path,PurePosixPath
EXPECTED=[{"bytes":1279816,"sha256":"f29163560ae2b8f051697cfea6d62ce8361c016765ab43bca5917626969aa028","git_blob_sha":"d6af83bb00f4c433e25cc816a7541ea916a855b6"},{"bytes":838164,"sha256":"34681be1f01f3ef248bb7f235b072cce311e78716ec8461f5cc3423da548b76f","git_blob_sha":"0fc5c4d2d917b03854e92ec7c48eba6311b27dbf"}]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--original-and-candidate-carrier",type=Path,required=True)
 ap.add_argument("--zero-clear-carrier",type=Path,required=True)
 ap.add_argument("--directory",type=Path,required=True)
 a=ap.parse_args();a.directory.mkdir(parents=True,exist_ok=False)
 rows=[]
 for ci,path in enumerate([a.original_and_candidate_carrier,a.zero_clear_carrier]):
  raw=path.read_bytes();need(pin(raw)==EXPECTED[ci],"complete immutable carrier identity")
  carrier=json.loads(raw);need(len(carrier["files"])==[8,4][ci],"complete declared population")
  for f in carrier["files"]:
   rel=PurePosixPath(f["path"]);need(not rel.is_absolute()and".."not in rel.parts,"safe exact archive relative path")
   z=base64.b64decode(f["data_base64"],validate=True);need(pin(z)==f["content"],"complete original compressed bytes")
   dec=zlib.decompressobj(31);b=dec.decompress(z)+dec.flush()
   need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,"single complete gzip stream")
   need(pin(b)==f["decoded"],"complete decoded original identity")
   out=a.directory/("zero-clear-vm"if ci else"source-vm-evidence")/str(rel)
   out.parent.mkdir(parents=True,exist_ok=True)
   with out.open("xb")as h:need(h.write(z)==len(z),"complete create-only original write")
   need(out.read_bytes()==z,"whole restored original readback")
   rows.append(dict(path=out.relative_to(a.directory).as_posix(),content=pin(z),decoded=pin(b)))
 report=dict(schema="heptatorch.mean-case04.restore-complete-source-vm-gzip-originals.v1",status="PASS_COMPLETE12_ORIGINALS",files=rows,original_files=len(rows),source_VM_executed=False,native_executed=False,original_physical_identity_inherited=False)
 rb=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
 with(a.directory/"RESTORE_REPORT.json").open("xb")as h:need(h.write(rb)==len(rb),"complete report")
 print(json.dumps(dict(status=report["status"],files=len(rows),report=pin(rb)),sort_keys=True))
if __name__=="__main__":main()
