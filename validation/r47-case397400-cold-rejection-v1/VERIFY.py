"""Verify preserved failed cold records only; never compile or execute a native image."""
import argparse,base64,hashlib,json,pathlib,stat,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def load(root,e):
 p=root/e["file"];need(p.parent==root and not p.is_symlink(),"one ordinary package member")
 b=p.read_bytes();need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole package member identity");return b
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--host-verify",action="store_true");a=ap.parse_args()
 root=pathlib.Path(__file__).absolute().parent;M=parse((root/"MANIFEST.json").read_bytes())
 need(M["schema"]=="r47.case397400.failed-cold-metadata-package.v1","exact package schema")
 need(pin(pathlib.Path(__file__).read_bytes())==M["verifier"],"exact readonly verifier")
 encoded=b"".join(load(root,e).strip()for e in M["parts"]);compressed=base64.b64decode(encoded,validate=True)
 need(pin(compressed)==M["compressed"],"whole compressed identity")
 z=zlib.decompressobj();raw=z.decompress(compressed,M["decoded"]["bytes"]+1)
 need(len(raw)<=M["decoded"]["bytes"]and not z.unconsumed_tail,"decoded bound")
 raw+=z.flush();need(z.eof and not z.unused_data and pin(raw)==M["decoded"],"single complete inverse archive")
 X=parse(raw);need(X["schema"]=="r47.case397400.preserved-failed-cold-originals.v1","archive schema")
 idx=parse(load(root,M["records_index"]));physical=parse(load(root,M["physical_index"]))
 need(X["physical_index"]==physical and set(X["files"])==set(idx["files"]),"all exact declared original members")
 need(len(X["files"])==M["selected_original_count"]and len(physical)==M["physical_file_count"],"no omitted metadata or physical members")
 for n,row in X["files"].items():
  b=row["whole_utf8"].encode();need(pin(b)==row["pin"]==idx["files"][n]=={k:physical[n][k]for k in("bytes","sha256")},"complete original text identity")
 def j(n):return parse(X["files"][n]["whole_utf8"].encode())
 J=j("original-cold-v1/cold/build.json");R=j("original-cold-v1/REPORT.json");rc=j("operator-cold-v1/RECEIPT.json")
 need(J["status"]=="FAIL"and J["error"]=="native tool refused: scan3920v1_27","preserved native compiler rejection")
 need(len(J["processes"])==29 and len(J["units"])==28 and len(R["children"])==29 and J["units_planned"]==64,"actual partial build population")
 need(all(p["exit_code"]==0 for p in J["processes"][:-1])and J["processes"][-1]["exit_code"]==2,"28 successful and one failed compiler process")
 need(J["processes"][-1]["name"]=="scan3920v1_27"and J["processes"][-1]["stdout_bytes"]==J["processes"][-1]["stderr_bytes"]==0,"actual failed compiler streams")
 need(rc["exit_code"]==1 and rc["output_complete"]and not rc["supervisor_timeout"]and rc["error"]is None and rc["observation_check"],"preserved complete actual outer failure")
 need(rc["timeout_seconds"]==600 and rc["memory_max_bytes"]==4294967296,"original actual budget")
 need(X["facts"]==M["facts"]and X["facts"]["original318_started"]is False and X["facts"]["native_created"]is False,"record-only scope")
 checked=0
 if a.host_verify:
  for n,e in physical.items():
   p=pathlib.Path(e["path"]);need(p.is_absolute()and not any(v.is_symlink()for v in(p,*p.parents)),"fixed ordinary original path")
   with p.open("rb")as f:
    before=p.stat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"regular original");b=f.read()
   after=p.stat();need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"stable original")
   need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete original host identity")
   if n in X["files"]:need(b==X["files"][n]["whole_utf8"].encode(),"whole archive/original equality")
   checked+=1
 print(json.dumps(dict(status="PASS_PRESERVED_FAILED_COLD_RECORDS_ONLY",selected_originals=len(X["files"]),physical_indexed=len(physical),host_files_checked=checked,actual_cold_exit_code=1,actual_compiler_success=28,actual_compiler_failed=1,compiler_executed_by_verifier=False,native_executed=False,original318_qualification=None),sort_keys=True))
if __name__=="__main__":main()
