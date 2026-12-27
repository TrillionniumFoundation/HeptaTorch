"""Verify published records only; raw Owner/wire artifacts remain on the recorded host."""
import argparse,ast,base64,hashlib,json,lzma
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise ValueError(m)
def inverse(e):
 a=e["whole_before"].encode();b=e["whole_after"].encode();need(pin(a)==e["before"]and pin(b)==e["after"],"inverse identity")
 for rev in(False,True):
  w=b if rev else a
  for x in sorted(e["exact_edits"],key=lambda x:x["after_offset"]if rev else x["before_offset"],reverse=True):
   i=x["after_offset"]if rev else x["before_offset"];old=x["after"if rev else"before"].encode();new=x["before"if rev else"after"].encode()
   need(w[i:i+len(old)]==old,"exact edit preimage");w=w[:i]+new+w[i+len(old):]
  need(w==(a if rev else b),"whole inverse")
 return a,b
def verify(root):
 lock=json.loads((root/"LOCK.json").read_bytes());mb=(root/"PACKAGE_MANIFEST.json").read_bytes();need(pin(mb)==lock["package_manifest"],"manifest")
 physical=json.loads(mb);need(sorted(p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file())==sorted(["LOCK.json","PACKAGE_MANIFEST.json"]+list(physical)),"physical membership")
 for name,e in physical.items():
  p=root/name;need(not p.is_symlink(),"regular package file");b=p.read_bytes();need(pin(b)=={k:e[k]for k in("bytes","sha256")}and git(b)==e["git_blob_sha1"],"physical bytes "+name)
 ix=json.loads((root/"RECORD_INDEX.json").read_bytes());need(ix["raw_owner_and_wire_uploaded"]is False and ix["full3918_pass"]is False,"honest publication scope")
 contents={}
 for sha,obj in ix["objects"].items():
  b64=b"".join((root/p).read_bytes()for p in obj["parts"]);z=base64.b64decode(b64,validate=True);need(pin(z)==obj["packed"],"complete compressed record")
  d=lzma.LZMADecompressor();b=d.decompress(z);need(d.eof and not d.unused_data,"complete xz record")
  need(pin(b)==obj["original"]and hashlib.sha256(b).hexdigest()==sha and git(b)==obj["git_blob_sha1"],"complete original record");contents[sha]=b
 rows=ix["records"];need([x["path"]for x in rows]==sorted({x["path"]for x in rows}),"unique logical record set")
 need(set(contents)=={x["sha256"]for x in rows},"complete unique objects")
 def read(p):
  e=next((x for x in rows if x["path"]==p["path"]),None);need(e is not None and {k:e[k]for k in("bytes","sha256")}=={k:p[k]for k in("bytes","sha256")},"declared original identity")
  b=contents[e["sha256"]];need(pin(b)=={k:p[k]for k in("bytes","sha256")},"original bytes");return b
 def J(p):return json.loads(read(p))
 H=J(ix["handoff"]);R=J(H["report"]);A=J(H["actual_authority"]);X=J(H["complete31_control_inverses"]);G=J(H["full19_comparisons"]);F=J(H["failed112"]);K=J(H["original_comparison_recomputation"])
 need(H["cases"]==R["cases"]==3918 and H["matched"]==R["matched"]==3806 and H["failed"]==R["failed"]==112 and H["full3918_pass"]is False and H["full_SOURCE"]is None,"result boundary")
 need(len(A)==len(X)==31 and len(G)==19 and len(F)==112,"complete population")
 exits={}
 for name,a in A.items():
  six={n:b.encode()for n,b in a["whole_six_utf8"].items()};need(set(six)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"six raw files")
  for n,b in six.items():need(pin(b)=={k:a["raw_six"][n][k]for k in("bytes","sha256")},"six byte identity")
  ex=json.loads(six["exit.json"]);rq=json.loads(six["request.json"]);wi=json.loads(six["exit.witness.json"]);api=a["actual_api_status"]
  need(all(v["job_id"]==a["job_id"]and v["launch_nonce"]==a["launch_nonce"]for v in(rq,ex,wi,api)),"original actual identity")
  need(all(api[k]==v for k,v in ex.items())and wi["exit_sha256"]==pin(six["exit.json"])["sha256"],"actual terminal witness")
  need(not ex["timed_out"]and not ex["cancelled"]and ex["output_complete"]and ex["output_durable"]and api["terminal_publication_confirmed"],"original terminal completeness")
  for k,v in a["original_resources"].items():need(rq[k]==a["actual_resources"][k]==v,"unchanged resource")
  for s in("stdout","stderr"):need(api["log_bytes"][s]==dict(seen=len(six[s+".log"]),stored=len(six[s+".log"])),"complete original streams")
  for kind,b in(("controller",rq["args"][-1].encode()),("request",six["stdin.bin"]),("runtime_request",six["request.json"])):
   need(inverse(X[name][kind])[1]==b,"original full control inverse")
  need(pin(rq["args"][-1].encode())=={k:a["controller"][k]for k in("bytes","sha256")}and pin(six["stdin.bin"])=={k:a["request"][k]for k in("bytes","sha256")},"actual code and stdin")
  need(pin(a["whole_report_utf8"].encode())=={k:a["report"][k]for k in("bytes","sha256")},"original full report")
  exits[name]=ex["exit_code"]
 need(sum(v==0 for v in exits.values())==27 and sum(v==1 for v in exits.values())==4,"original four failed jobs")
 totals=[0,0,0];seen_fail=set()
 for g in G:
  cb=g["whole_comparison_utf8"].encode();need(pin(cb)=={k:g["comparison"][k]for k in("bytes","sha256")},"whole original comparison")
  c=json.loads(cb);need(g["source_native"]==H["native"]and g["source_index"]==H["source_index"]and g["actual_SOURCE"]is None,"single endpoint")
  if g["group"]=="messages42":
   need(c["passed"]==42 and len(c["compared"])==42,"42 original comparisons")
  else:
   rr=c["cases"]if g["group"]=="mish152"else c["rows"];need(len(rr)==g["cases"],"complete case rows")
   passed=sum(bool(r.get("passed",r.get("pass")))for r in rr);need(passed==g["passed"]and len(rr)-passed==g["failed"],"recorded unchanged comparison count")
  totals=[totals[0]+g["cases"],totals[1]+g["passed"],totals[2]+g["failed"]]
 need(totals==[3918,3806,112],"original3918 totals")
 inventory=J(H["complete_current_artifacts"]);need(inventory["files_count"]==len(inventory["files"])==99807 and inventory["total_bytes"]==sum(e["bytes"]for e in inventory["files"])==2088484042,"complete original artifact index")
 files={e["path"]:e for e in inventory["files"]};need(len(files)==99807,"unique raw identities")
 for f in F:
  key=(f["group"],f["id"]);need(key not in seen_fail and f["missing_owner_not_qualified"]is True and f["missing_owner_index"]not in files,"honest missing Owner")
  n=f["whole_native_observation"];need(n["cleanup_error"]["type"]=="NativeError"and not n.get("owner")and not n.get("replay")and not f["comparison"]["passed"],"unchanged failed cleanup")
  seen_fail.add(key)
 distribution={g:sum(x[0]==g for x in seen_fail)for g in{z[0]for z in seen_fail}}
 need(distribution==dict(hardsigmoid160=40,hardsigmoid32=16,hardswish160=40,hardswish32=16),"all112 failure distribution")
 W=J(H["owner_and_wire_readback"]);need(W["complete_owner_reads"]==R["complete_owner_reads"]==19884 and W["failed112_missing_owner_indexes_not_qualified"]is True,"recorded Owner scope")
 need(sum(x["reads"]for x in W["owner_index_records"])==19884,"all recorded Owner reads")
 for x in W["owner_index_records"]:
  e=x["index"];need(files[e["path"]]==e and x["full_byte_raw_and_all_eight_tables"]is True,"recorded Owner index identity")
 need(K["cases"]==3918 and K["matched"]==3806 and K["failed"]==112 and len(K["checks"])==19,"original comparator recomputation record")
 for ck in K["checks"]:
  src=read(ck["original_comparator"]).decode();ls=src.splitlines(keepends=True);g=ck["group"]
  names={"need","compare"}if g=="messages42"else{"compare"}if g.startswith(("hardsigmoid","hardswish"))else{"isnan","compare"}if g=="normalization494"else{"differences"}
  nodes=[n for n in ast.parse(src).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];need(len(nodes)==len(names),"original comparer functions")
  code="".join("".join(ls[n.lineno-1:n.end_lineno])for n in nodes);need(pin(code.encode())==ck["whole_original_functions"]and code==K["functions"][g]["whole_original_functions_utf8"],"exact original comparison bodies")
 need(len(R["all14limits"])==14 and R["all31_original_controller_bodies_byte_equal"]and R["all93_complete_original_CQL_forward_inverse"],"preserved original gates")
 return dict(status="PASS_RECORD_VERIFICATION_ONLY",cases=3918,matched=3806,failed=112,full3918_pass=False,full_SOURCE=None,actual_jobs=31,original_control_inverses=93,groups=19,complete_failure_records=112,recorded_owner_reads=19884,original_raw_files=99807,original_raw_bytes=2088484042,raw_owner_and_wire_uploaded=False,raw_owner_and_wire_reexecuted=False,original_comparison_records_verified=True,original_comparisons_rerun=False,native_executed=False,Torch_executed=False,logical_records=len(rows),logical_record_bytes=sum(e["bytes"]for e in rows),unique_record_objects=len(contents))
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",required=True);a=ap.parse_args();root=Path(__file__).resolve().parent;out=Path(a.output).resolve()
 need(not out.exists()and root not in out.parents,"fresh external output");r=verify(root);out.mkdir(parents=True);b=enc(r);(out/"REPORT.json").write_bytes(b);need((out/"REPORT.json").read_bytes()==b,"exact report")
 print(json.dumps(dict(status=r["status"],report=dict(path=str(out/"REPORT.json"),**pin(b)),cases=3918,matched=3806,failed=112,full3918_pass=False),sort_keys=True))
if __name__=="__main__":main()
