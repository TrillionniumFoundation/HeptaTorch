import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Recompute the five frozen observations and verify their complete stored Owner and wire evidence."""
import argparse,ast,copy,hashlib,json,lzma,math,os,stat,struct,subprocess
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 R=Path(a.package).resolve();O=Path(a.output).absolute();assert not O.exists();O.mkdir(parents=True)
 inv=json.loads((R/"RESTORATION.json").read_bytes())["files"];I=json.loads((R/"QUALIFICATION_INDEX.json").read_bytes());Q=json.loads((R/"PACKAGE.json").read_bytes())
 assert set(I)=={"maxpool360","pool256","dropout326","elu410","messages42"}and Q["cases"]==Q["passed"]==1394
 def raw(e):
  name=e["path"];assert name in inv and not Path(name).is_absolute()and".."not in Path(name).parts
  path=R/name;assert not any(p.is_symlink()for p in(path,*path.parents))
  b=path.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")}=={k:inv[name][k]for k in("bytes","sha256")};return b
 def entry(name):return dict(path=name,**inv[name])
 def obj(e):return json.loads(raw(e))
 def frames(data,magic):
  at=n=0
  while at<len(data):
   assert at+16<=len(data);m,size=struct.unpack_from("<8sQ",data,at);assert m==magic and at+16+size<=len(data);at+=16+size;n+=1
  assert at==len(data);return n
 def checktree(G):
  root=G["actual_tree"];tree=obj(G["tree_index"]);assert len(tree["files"])==tree["count"]==G["actual_files"]
  assert {name for name in inv if name.startswith(root+"/")}==set(tree["files"])
  for name,e in tree["files"].items():raw(dict(path=name,**e))
  return root,tree
 projection=obj(entry("CONTROL_BINDING_PROJECTION.json"));assert set(projection["groups"])=={"maxpool360","pool256","dropout326","elu410"}
 results={};owner_extents={};decoded_owner_bytes=0
 for label,count in(("maxpool360",360),("pool256",256),("dropout326",326),("elu410",410)):
  G=I[label];f=G["files"];P=obj(f["plan"]);A=obj(f["actual"]);E=obj(f["reference"]);old=obj(f["comparison"])
  records=projection["groups"][label]["records"];assert len(records)==2 and {r["record"]for r in records}=={"reference","actual"}
  for item in records:
   assert item["changed_fields"]==["plan_sha256"]and item["after_value"]==pin(raw(f["plan"]))["sha256"]
   value=obj(f[item["record"]]);assert value["plan_sha256"]==item["after_value"];before=copy.deepcopy(value);before["plan_sha256"]=item["before_value"]
   assert pin(enc(before))==item["projected_before_binding"]and pin(enc(value["cases"]))==item["cases"]
  assert [x["id"]for x in P["cases"]]==[x["id"]for x in A["cases"]]==[x["id"]for x in E["cases"]]
  assert len(A["cases"])==len(E["cases"])==count and A["backend"]=="native"and E["backend"]=="torch"and not A["native_imported_oracle_modules"]
  for name in("worker","comparator"):raw(f[name])
  D=O/label;D.mkdir()
  argv=[sys.executable,"-I","-B","-S",str(R/f["comparator"]["path"]),"--plan",str(R/f["plan"]["path"]),"--reference",str(R/f["reference"]["path"]),"--actual",str(R/f["actual"]["path"]),"--output",str(D/"COMPARISON.json")]
  p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},timeout=180);(D/"stdout.bin").write_bytes(p.stdout);(D/"stderr.bin").write_bytes(p.stderr);assert p.returncode==0 and not p.stderr
  C=json.loads((D/"COMPARISON.json").read_bytes());assert C["cases"]==C["passed"]==C["owner"]==C["replay"]==count and C["rows"]==old["rows"]and C["policy"]==old["policy"]==P["comparison_policy"]
  root,tree=checktree(G);total_frames=owner_reads=0
  for case in A["cases"]:
   base=root+"/"+case["id"];result=obj(entry(base+"/RESULT.json"));assert result==case and case["status"]=="CAPTURED"and case["audit"]is True
   assert case["owner"]["all_eight_tables_checked"]and case["owner"]["only_descriptor_pages_remain"]and case["replay"]["all_wire_bytes_equal"]
   req=raw(entry(base+"/native/requests.frames.bin"));rsp=raw(entry(base+"/native/responses.frames.bin"))
   assert req==raw(entry(base+"/replay/requests.frames.bin"))and rsp==raw(entry(base+"/replay/responses.frames.bin"))
   n=frames(req,b"HTOWNR01");assert frames(rsp,b"HTOWNS01")==n==case["replay"]["frames"];total_frames+=n
   rep=obj(entry(base+"/replay/full-owner-replay.json"));assert rep["status"]=="PASS"and rep["reads"]==case["replay"]["owner_reads"]
   indexraw=raw(entry(base+"/native/owners/index.json"));assert pin(indexraw)==case["owner"]["index"]
   index=json.loads(indexraw);assert len(index)==case["owner"]["full_owner_reads"];owner_reads+=len(index)
   for item in index:
    census=raw(entry(base+"/native/owners/"+item["census"]["path"]));assert pin(census)=={k:item["census"][k]for k in("bytes","sha256")}
    compressed=raw(entry(base+"/native/owners/"+item["raw"]));digest=pin(compressed)["sha256"]
    if digest not in owner_extents:
     z=lzma.LZMADecompressor();body=z.decompress(compressed,max_length=item["length"]+1);assert z.eof and not z.unused_data and len(body)==item["length"]and pin(body)["sha256"]==item["sha256"]
     owner_extents[digest]=pin(body);decoded_owner_bytes+=len(body)
    assert owner_extents[digest]=={"bytes":item["length"],"sha256":item["sha256"]}
  assert total_frames==G["wire_frame_pairs"]
  results[label]={"cases":count,"passed":count,"owner":count,"replay":count,"actual_files":len(tree["files"]),"wire_frame_pairs":total_frames,"owner_reads":owner_reads,"complete_original_comparison_rows_equal":True}
 G=I["messages42"];f=G["files"];root,tree=checktree(G)
 plan=obj(f["plan"]);reports={"native":obj(f["native"]),"torch":obj(f["reference"])};summary=obj(f["comparison"])
 assert len(plan["cases"])==len(reports["native"]["cases"])==len(reports["torch"]["cases"])==42
 assert reports["native"]["passed"]==reports["torch"]["passed"]==42
 assert summary["cases"]==summary["passed"]==summary["fresh_native_wire_replays"]==42 and summary["native"]==Q["native"]and not summary["errors"]
 original=raw(f["run"]);assert pin(original)=={"bytes":8811,"sha256":"9b8a3373988238551b0c097d34f43dcc50f0fc4ed43764e955668fbe492a750e"}
 original_tree=ast.parse(original);nodes={n.name:n for n in original_tree.body if isinstance(n,ast.FunctionDef)}
 selected=ast.Module(body=[nodes["need"],nodes["compare"]],type_ignores=[])
 scope={"math":math,"errors":[],"compared":[],"checks":0,"max_abs":0.0,"reports":reports,"q":{"plan":plan}}
 exec(compile(selected,f["run"]["path"],"exec"),scope)
 text=original.decode();start=text.index('reference={c["id"]:c for c in reports["torch"]["cases"]}');end=text.index('traces=sorted((O/"native").glob("*/trace"))',start)
 pure=text[start:end];assert pin(pure.encode())==G["original_comparison_loop"]
 exec(compile(pure,f["run"]["path"]+":stored-comparison","exec"),scope)
 assert not scope["errors"]and len(scope["compared"])==42 and scope["compared"]==summary["compared"]
 assert scope["checks"]==summary["numerical_fields"]and scope["max_abs"]==summary["maximum_absolute_difference"]
 assert summary["tolerance"]=={"atol":2e-13,"rtol":2e-12}
 current=G["current_controls"];parent=G["original_controls"];assert set(current)==set(parent)=={"run.py","worker.py","PLAN.json","EXPECTED.json","INPUTS.json"}
 assert raw(current["run.py"])==raw(parent["run.py"])and raw(current["worker.py"])==raw(parent["worker.py"])
 assert obj(current["PLAN.json"])["cases"]==obj(parent["PLAN.json"])["cases"]==plan["cases"]
 E=obj(current["EXPECTED.json"]);assert E["native"]==Q["native"]
 SI=obj(entry("SOURCE_INDEX.json"));assert E["client14"]=={name:{k:e[k]for k in("bytes","sha256")}for name,e in SI["candidate"]["client"].items()}
 for name,e in obj(current["INPUTS.json"])["files"].items():assert pin(raw(current[name]))==e
 replays=obj(f["replays"]);assert len(replays)==42;replay_by={x["directory"]:x for x in replays};assert len(replay_by)==42
 total_frames=0;owner_audits=0
 for case in reports["native"]["cases"]:
  base=root+"/actual/native/"+case["id"]+"/trace";t=case["transport"];rep=replay_by[base]
  rq=raw(entry(base+"/requests.frames.bin"));rs=raw(entry(base+"/responses.frames.bin"))
  assert pin(rq)==t["requests.frames.bin"]==rep["request"]and pin(rs)==t["responses.frames.bin"]==rep["response"]
  assert pin(raw(entry(base+"/frames.jsonl")))==t["frames.jsonl"]
  n=frames(rq,b"HTOWNR01");assert frames(rs,b"HTOWNS01")==n==t["attempted_frames"]==t["completed_frames"];total_frames+=n
  assert rep["exit_code"]==0 and rep["stdout_EOF"]and rep["stderr_EOF"]and t["binary_before"]==t["binary_after"]==Q["native"]
  lifetime=case["lifetime"];assert lifetime["all_handles_revoked"]and all(x is True for x in lifetime["audits"]);owner_audits+=len(lifetime["audits"])
 assert owner_audits==summary["owner_audits"]==168 and summary["all_public_handles_revoked"]
 results["messages42"]={"cases":42,"passed":42,"replay":42,"owner_audits":owner_audits,"numeric_fields":scope["checks"],"maximum_absolute_difference":scope["max_abs"],"tolerance":summary["tolerance"],"actual_files":len(tree["files"]),"wire_frame_pairs":total_frames,"original_comparison_function_and_loop_unmodified":True,"original_bounded_rank0_to2_scope_unchanged":True}
 result={"status":"PASS_ORIGINAL1394_COMPARISONS_AND_COMPLETE_STORED_OWNER_WIRE","native":Q["native"],"cases":1394,"passed":sum(g["passed"]for g in results.values()),"groups":results,"distinct_raw_owner_extents":len(owner_extents),"decoded_owner_bytes":decoded_owner_bytes,"actual_case_semantics_unchanged_by_public_projection":True,"native_or_Torch_executed":False,"full_pytorch_rewrite_complete":False}
 assert result["passed"]==1394
 (O/"REPORT.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
