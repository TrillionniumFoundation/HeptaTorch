"""Verify same-caaf original3918 records; no native, Torch, or raw Owner/wire rerun."""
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
 ix=json.loads((root/"RECORD_INDEX.json").read_bytes());need(ix["raw_owner_and_wire_uploaded"]is False and ix["full3918_pass"]is True,"honest publication scope")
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
 H=J(ix["handoff"]);R=J(H["report"]);A=J(H["actual_authority"]);X=J(H["complete31_control_inverses"]);G=J(H["full19_comparisons"]);F=J(H["current_failed_cases"]);K=J(H["original_comparison_recomputation"])
 need(H["cases"]==R["cases"]==3918 and H["matched"]==R["matched"]==3918 and H["failed"]==R["failed"]==0 and H["full3918_pass"]is True and H["full_SOURCE"]is None,"result boundary")
 need(len(A)==len(X)==31 and len(G)==19 and len(F)==0,"complete population")
 need(H["native"]["bytes"]==16760832 and H["native"]["sha256"]=="caafcd3b1730af96b514beae1ab42df076ea8d9f4981c76f6bb5778a384d3617","fixed qualified native")
 SI=J(H["source_index"]);need(all(len(SI[k])==n for k,n in(("source82",82),("client14",14),("canonical_client14",14)))and SI["limits"]==R["all14limits"],"complete endpoint maps and original14 limits")
 FH=J(ix["historical_feeb_handoff"]);FR=J(FH["report"]);HF=J(FH["failed112"]);HA=J(FH["actual_authority"]);HX=J(FH["complete31_control_inverses"]);HI=J(FH["complete_current_artifacts"])
 need(FH["matched"]==FR["matched"]==3806 and FH["failed"]==FR["failed"]==len(HF)==112 and FH["full3918_pass"]is False and FH["native"]!=H["native"],"historical feeb failures retain original endpoint")
 need(len(HA)==len(HX)==31 and HI["files_count"]==len(HI["files"])==99807 and HI["total_bytes"]==sum(x["bytes"]for x in HI["files"])==2088484042,"complete historical original artifact identity")
 historical_files={e["path"]:e for e in HI["files"]};need(len(historical_files)==99807,"historical unique artifact paths")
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
  so=b"";se=b"";last=None
  for page_raw in a["actual_api_read_json_utf8"]:
   page=json.loads(page_raw);need(page["job_id"]==a["job_id"],"actual API read identity")
   for stream,prior in(("stdout",so),("stderr",se)):
    p=page[stream];part=bytes.fromhex(p["bytes_hex"]);need(p["offset"]==len(prior)and p["next_offset"]==len(prior)+len(part)and p["text"].encode()==part,"lossless actual API byte cursors")
   so+=bytes.fromhex(page["stdout"]["bytes_hex"]);se+=bytes.fromhex(page["stderr"]["bytes_hex"]);last=page
  need(last is not None and last["stdout"]["eof"]and last["stderr"]["eof"]and so==six["stdout.log"]and se==six["stderr.log"],"full API and durable streams equal")
  exits[name]=ex["exit_code"]
 need(len(exits)==31 and all(v==0 for v in exits.values()),"current31 actual full0")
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
 need(totals==[3918,3918,0],"original3918 totals")
 historical_exits={}
 for name,a in HA.items():
  six={n:b.encode()for n,b in a["whole_six_utf8"].items()};need(set(six)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"six raw files")
  for n,b in six.items():need(pin(b)=={k:a["raw_six"][n][k]for k in("bytes","sha256")},"six byte identity")
  ex=json.loads(six["exit.json"]);rq=json.loads(six["request.json"]);wi=json.loads(six["exit.witness.json"]);api=a["actual_api_status"]
  need(all(v["job_id"]==a["job_id"]and v["launch_nonce"]==a["launch_nonce"]for v in(rq,ex,wi,api)),"original actual identity")
  need(all(api[k]==v for k,v in ex.items())and wi["exit_sha256"]==pin(six["exit.json"])["sha256"],"actual terminal witness")
  need(not ex["timed_out"]and not ex["cancelled"]and ex["output_complete"]and ex["output_durable"]and api["terminal_publication_confirmed"],"original terminal completeness")
  for k,v in a["original_resources"].items():need(rq[k]==a["actual_resources"][k]==v,"unchanged resource")
  for s in("stdout","stderr"):need(api["log_bytes"][s]==dict(seen=len(six[s+".log"]),stored=len(six[s+".log"])),"complete original streams")
  for kind,b in(("controller",rq["args"][-1].encode()),("request",six["stdin.bin"]),("runtime_request",six["request.json"])):
   need(inverse(HX[name][kind])[1]==b,"original full control inverse")
  need(pin(rq["args"][-1].encode())=={k:a["controller"][k]for k in("bytes","sha256")}and pin(six["stdin.bin"])=={k:a["request"][k]for k in("bytes","sha256")},"actual code and stdin")
  need(pin(a["whole_report_utf8"].encode())=={k:a["report"][k]for k in("bytes","sha256")},"original full report")
  historical_exits[name]=ex["exit_code"]
 need(sum(v==0 for v in historical_exits.values())==27 and sum(v==1 for v in historical_exits.values())==4,"preserved original four feeb failures")

 inventory=J(H["complete_current_artifacts"]);need(inventory["files_count"]==len(inventory["files"])==101039 and inventory["total_bytes"]==sum(e["bytes"]for e in inventory["files"])==2159843326,"complete original artifact index")
 files={e["path"]:e for e in inventory["files"]};need(len(files)==101039,"unique raw identities")
 for f in HF:
  key=(f["group"],f["id"]);need(key not in seen_fail and f["missing_owner_not_qualified"]is True and f["missing_owner_index"]not in historical_files,"honest missing Owner")
  n=f["whole_native_observation"];need(n["cleanup_error"]["type"]=="NativeError"and not n.get("owner")and not n.get("replay")and not f["comparison"]["passed"],"unchanged failed cleanup")
  seen_fail.add(key)
 distribution={g:sum(x[0]==g for x in seen_fail)for g in{z[0]for z in seen_fail}}
 need(distribution==dict(hardsigmoid160=40,hardsigmoid32=16,hardswish160=40,hardswish32=16),"all112 failure distribution")
 W=J(H["owner_and_wire_readback"]);need(W["complete_owner_reads"]==R["complete_owner_reads"]==20444 and W["current_failed_missing_owner_indexes"]==0,"recorded Owner scope")
 need(sum(x["reads"]for x in W["owner_index_records"])==20444,"all recorded Owner reads")
 for x in W["owner_index_records"]:
  e=x["index"];need(files[e["path"]]==e and x["full_byte_raw_and_all_eight_tables"]is True,"recorded Owner index identity")
 need(K["cases"]==3918 and K["matched"]==3918 and K["failed"]==0 and len(K["checks"])==19,"original comparator recomputation record")
 for ck in K["checks"]:
  src=read(ck["original_comparator"]).decode();ls=src.splitlines(keepends=True);g=ck["group"]
  names={"need","compare"}if g=="messages42"else{"compare"}if g.startswith(("hardsigmoid","hardswish"))else{"isnan","compare"}if g=="normalization494"else{"differences"}
  nodes=[n for n in ast.parse(src).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];need(len(nodes)==len(names),"original comparer functions")
  code="".join("".join(ls[n.lineno-1:n.end_lineno])for n in nodes);need(pin(code.encode())==ck["whole_original_functions"]and code==K["functions"][g]["whole_original_functions_utf8"],"exact original comparison bodies")
 need(len(R["all14limits"])==14 and R["all31_original_controller_bodies_byte_equal"]and R["all93_complete_original_CQL_forward_inverse"],"preserved original gates")
 CA=J(ix["collector_actual_authority"]);cs={n:s.encode()for n,s in CA["whole_six_utf8"].items()}
 need(set(cs)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"collector six whole originals")
 for n,b in cs.items():need(pin(b)=={k:CA["files"][n][k]for k in("bytes","sha256")},"collector six exact bytes")
 ce=json.loads(cs["exit.json"]);cw=json.loads(cs["exit.witness.json"]);cr=json.loads(cs["request.json"]);ca=CA["actual_api_status"]
 need(all(x["job_id"]==CA["job_id"]and x["launch_nonce"]==CA["launch_nonce"]for x in(ce,cw,cr,ca))and all(ca[k]==v for k,v in ce.items())and cw["exit_sha256"]==pin(cs["exit.json"])["sha256"],"collector actual identity and terminal witness")
 need(ce["exit_code"]==0 and ce["output_complete"]and ce["output_durable"]and not ce["timed_out"]and not ce["cancelled"]and ca["terminal_publication_confirmed"],"collector actual full0")
 need(cr["timeout_seconds"]==1200 and cr["memory_max_bytes"]==2147483648 and cr["cwd"]=="/home/qq/HeptaTorch-work"and cr["env"]=={},"original collector resources")
 need(read(H["controller"])==cr["args"][-1].encode()and read(H["request"])==cs["stdin.bin"],"collector exact execution")
 so=b"";se=b"";last=None
 for page_raw in CA["actual_api_read_json_utf8"]:
  p=json.loads(page_raw)
  for stream,prior in(("stdout",so),("stderr",se)):
   v=p[stream];b=bytes.fromhex(v["bytes_hex"]);need(v["offset"]==len(prior)and v["next_offset"]==len(prior)+len(b)and v["text"].encode()==b,"collector actual stream cursor")
  so+=bytes.fromhex(p["stdout"]["bytes_hex"]);se+=bytes.fromhex(p["stderr"]["bytes_hex"]);last=p
 need(last["stdout"]["eof"]and last["stderr"]["eof"]and so==cs["stdout.log"]and se==cs["stderr.log"]==b"","collector complete API streams")
 ci=J(H["collector_full_inverse"]);a,b=inverse(ci);need(b==read(H["controller"])and a==read(FH["controller"]),"whole collector exact forward/inverse")
 PI=J(ix["collector_identity"]);need(PI["all_original_helper_functions_byte_equal"]and PI["complete_group_owner_and_transport_loops_byte_equal"],"recorded whole helper and loop identities")
 CF=J(H["preserved_current_and_feeb_failures"]);PF=CF["new_failures_full_records"];need(len(PF)==10,"all original preparation and startup failures")
 for name,r in PF.items():
  ss={n:b.encode()for n,b in r["whole_six_utf8"].items()}
  for n,b in ss.items():need(pin(b)=={k:r["files"][n][k]for k in("bytes","sha256")},"preserved failed job bytes")
  ee=json.loads(ss["exit.json"]);ww=json.loads(ss["exit.witness.json"]);need(ee["job_id"]==r["job_id"]and ee["exit_code"]in(1,124)and ww["exit_sha256"]==pin(ss["exit.json"])["sha256"],"preserved failed original terminal")

 return dict(status="PASS_RECORD_VERIFICATION_ONLY",cases=3918,matched=3918,failed=0,full3918_pass=True,full_SOURCE=None,actual_jobs=31,original_control_inverses=93,groups=19,complete_failure_records=112,preserved_preparation_and_startup_failures=10,recorded_owner_reads=20444,original_raw_files=101039,original_raw_bytes=2159843326,raw_owner_and_wire_uploaded=False,raw_owner_and_wire_reexecuted=False,original_comparison_records_verified=True,original_comparisons_rerun=False,qualified_native_sha256=H["native"]["sha256"],historical_feeb_matched=3806,historical_feeb_failed=112,collector_actual_full0=True,native_executed=False,Torch_executed=False,logical_records=len(rows),logical_record_bytes=sum(e["bytes"]for e in rows),unique_record_objects=len(contents))
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",required=True);a=ap.parse_args();root=Path(__file__).resolve().parent;out=Path(a.output).resolve()
 need(not out.exists()and root not in out.parents,"fresh external output");r=verify(root);out.mkdir(parents=True);b=enc(r);(out/"REPORT.json").write_bytes(b);need((out/"REPORT.json").read_bytes()==b,"exact report")
 print(json.dumps(dict(status=r["status"],report=dict(path=str(out/"REPORT.json"),**pin(b)),cases=3918,matched=3918,failed=0,full3918_pass=True),sort_keys=True))
if __name__=="__main__":main()
