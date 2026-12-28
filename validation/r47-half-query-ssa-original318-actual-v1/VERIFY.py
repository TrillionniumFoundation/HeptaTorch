#!/usr/bin/env python3
"""Verify complete published records only. Never execute compiler, linker, native, or Torch."""
import argparse,ast,base64,hashlib,json,pathlib,sys,zlib
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main(argv=None):
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--verify-host-artifacts",action="store_true");args=ap.parse_args(argv)
 root=pathlib.Path(__file__).resolve().parent
 lock=json.loads((root/"LOCK.json").read_bytes());mraw=(root/"MANIFEST.json").read_bytes();assert pin(mraw)==lock["manifest"];M=json.loads(mraw)
 for rel,e in M["files"].items():
  p=pathlib.PurePosixPath(rel);assert not p.is_absolute()and ".."not in p.parts
  assert pin((root/rel).read_bytes())==e,rel
 idx=json.loads((root/"RECORDS_INDEX.json").read_bytes());parts=[]
 for r in idx["chunks"]:
  raw=(root/r["file"]).read_bytes();assert pin(raw)==r["file_pin"]
  raw64=raw[:-1]if raw.endswith(b"\n")else raw
  b=base64.b64decode(raw64,validate=True);assert base64.b64encode(b)==raw64 and pin(b)==r["decoded_pin"];parts.append(b)
 compressed=b"".join(parts);assert pin(compressed)==idx["compressed"]
 dec=zlib.decompressobj();decoded=dec.decompress(compressed,idx["decoded"]["bytes"]+1)
 assert dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(decoded)==idx["decoded"]
 A=json.loads(decoded);assert A["schema"]=="r47.original65-dual318.lossless-metadata-archive.v1"
 assert A["files"]==idx["original_files"]and set(A["pool"])=={e["sha256"]for e in A["files"].values()}
 files={}
 for path,e in A["files"].items():
  pb=A["pool"][e["sha256"]];b=base64.b64decode(pb["base64"],validate=True)
  assert pin(b)=={k:e[k]for k in("bytes","sha256")}and pb["bytes"]==len(b)
  files[path]=b
 def get(name):return json.loads(files[M["semantic_files"][name]])
 reports={role:get(role+"_report")for role in("canonical","matching")}
 assert M["behavioral_status"] in ("PASS_NATIVE_CAST_AUTOGRAD_LOW_RANK_HALF_BFLOAT16_318","FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES")
 assert M["native_exit_codes"]=={role:(0 if M["counts"][role]["mismatched"]==0 else 1)for role in("canonical","matching")}
 selected=get("selected_cases");expected=get("selected_expected");pop=get("population")
 ids=[c["id"]for c in selected];assert len(ids)==318 and ids==pop["original_case_ids"]
 assert pin(enc(selected))==pop["selected_cases_identity"]and pin(enc(expected))==pop["selected_reference_identity"]
 custody=get("original_function_custody");body=custody["whole_original_diff"];nodes=ast.parse(body).body
 assert len(nodes)==1 and isinstance(nodes[0],ast.FunctionDef)and nodes[0].name=="diff"
 scope={};exec(compile(body,"original_diff_record","exec"),scope);diff=scope["diff"]
 for role,r in reports.items():
  obs=get(role+"_observations");dif=get(role+"_differences")
  assert [x["case_id"]for x in obs]==ids
  exact=[{"case":c,"expected":w,"actual":g,"fields":f}for c,w,g in zip(selected,expected,obs)if(f:=diff(w,g))]
  assert enc(exact)==files[M["semantic_files"][role+"_differences"]]
  assert r["status"]==M["behavioral_status"]and r.get("failure")is None
  counts={"cases":318,"observed":318,"matched":318-len(exact),"mismatched":len(exact),"fields":sum(len(x["fields"])for x in exact),"values":sum(x["kind"]=="value"for x in obs),"errors":sum(x["kind"]=="error"for x in obs)}
  assert counts==r["counts"]==M["counts"][role]
  assert r["native"]==M["native"]and r["source_index"]==M["source_index"]
  assert len(r["actual_children"])==6 and len(r["batches"])==3 and r["batch_size"]==128
  for b in r["batches"]:
   assert b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and b["audit_after_release"]is True
   assert b["replay"]["all_wire_bytes_equal"]is True and b["replay"]["owner"]["status"]=="PASS"
   for t in(b["native_terminal"],b["replay"]["terminal"]):
    assert t["exit_code"]==0 and t["error"]is None and t["clean_eof"]and t["process_stopped"]and t["cleanup_errors"]==[]
    assert t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0
  rec=get(role+"_receipt");assert rec["exit_code"]==M["native_exit_codes"][role] and not rec["supervisor_timeout"]and rec["output_complete"]and rec["error"]is None
  assert rec["timeout_seconds"]==1200 and rec["memory_max_bytes"]==4294967296 and rec["stderr"]["bytes"]==0
 assert files[M["semantic_files"]["canonical_observations"]]==files[M["semantic_files"]["matching_observations"]]
 assert files[M["semantic_files"]["canonical_differences"]]==files[M["semantic_files"]["matching_differences"]]
 rd=get("complete_readback_report");assert rd["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_VERIFIED"and rd["behavioral_status"]==M["behavioral_status"]
 actual=get("complete_readback_actual");assert actual["exit_code"]==0 and not actual["timed_out"]and actual["output_complete"]and not actual["native_execution"]
 cold=get("cold_report");build=get("cold_build");assert cold["status"]=="PASS_CUMULATIVE_SOURCE_ORIGINAL64_COLD_BUILD_ONLY"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 assert len(build["processes"])==65 and len(build["units"])==64 and cold["native"]==M["native"]
 for r in build["processes"]:assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 and not r.get("timed_out",False)
 host_count=0
 if args.verify_host_artifacts:
  allidx=get("complete_physical_read_index")
  for path,e in allidx["files"].items():
   p=pathlib.Path(path);assert p.is_file()and not p.is_symlink();h=hashlib.sha256();n=0
   with p.open("rb")as f:
    for b in iter(lambda:f.read(1048576),b""):h.update(b);n+=len(b)
   assert {"bytes":n,"sha256":h.hexdigest()}=={k:e[k]for k in("bytes","sha256")};host_count+=1
 result={"schema":"r47.original65-dual318.published-record-check.v1","status":"PASS_RECORD_VERIFICATION_ONLY","counts":M["counts"],"original_behavioral_status":M["behavioral_status"],"original_metadata_files":len(files),"unique_payloads":len(A["pool"]),"host_artifacts_checked":host_count,"raw_owner_wire_in_package":False,"raw_owner_wire_preserved_at_original_paths":True,"native_executed":False,"compiler_executed":False,"Torch_executed":False,"new_qualification":False}
 print(json.dumps(result,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
