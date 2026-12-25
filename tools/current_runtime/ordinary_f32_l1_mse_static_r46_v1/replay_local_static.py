#!/usr/bin/env python3
"""Replay the local L1/MSE static delta. This is not a source or cold-build gate."""
import argparse,ast,base64,copy,hashlib,json,os,re,stat,sys,types
from pathlib import Path
sys.dont_write_bytecode=True
SCOPE="tools/current_runtime/ordinary_f32_l1_mse_static_r46_v1"
NAMES=("l1loss3595_binary","mse3608_raw_binary")
HELPER="capacity_f32_l1_mse_binary_body_r46_v1"
EXPECTED_CODE={
 "code/TRANSFORM.py":(5269,"5f1f0e0cf02d2d6bec423026cf0fc918d0696dd2fc0749bc4eb2dcd4abb92dde"),
 "code/INDEPENDENT_VERIFIER.py":(9691,"ab25eedffc54205a3de3656ef07d1f69aa6db35b27798c0a3c404366d7a063bc"),
 "code/ORIGINAL_CFG_PARSER.py":(24406,"00cd2ef1b320e7f02b37a517e53fef01e2cf8d65e52269ba372da681e21ad1cb"),
 "code/ORIGINAL_TYPED_PARSER.py":(15677,"1693715895a941171c6ba642d7d4f69fe65cc14f6d9b82e49e04682ba3c226d3")}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def file_bytes(p):
 p=Path(p)
 assert not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  before=os.fstat(f.fileno());assert stat.S_ISREG(before.st_mode)and before.st_nlink==1,str(p)
  b=f.read();after=os.fstat(f.fileno())
 assert tuple(getattr(before,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))==tuple(getattr(after,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 return b
def safe_rel(s):
 p=Path(s);assert not p.is_absolute()and ".."not in p.parts and p.as_posix()==s
 return p
def module(raw,label):
 tree=ast.parse(raw)
 allowed=(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign,ast.Expr)
 assert all(isinstance(n,allowed)for n in tree.body),label
 for n in tree.body:
  if isinstance(n,ast.Expr):assert isinstance(n.value,ast.Constant)and isinstance(n.value.value,str)
 m=types.ModuleType(label);exec(compile(raw,label,"exec"),m.__dict__);return m
def declaration(line):
 m=re.fullmatch(r"fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) (?:entry\(\w+\)|external\(\))",line);assert m,line
 args=m[2].split(",")if m[2]else[]
 aa=[]
 for a in args:
  z=re.fullmatch(r"\w+:(\w+)",a);assert z,a;aa.append(z[1].encode())
 return m[1],(tuple(aa),tuple(x.encode()for x in m[3].split(",")if x),tuple(sorted(x.encode()for x in m[4].split(",")if x)))
def replay(root,output):
 lock=json.loads(file_bytes(root/"LOCK.json"))
 assert lock["schema"]=="r46-local-static-l1-mse-v1"and lock["scope"]==SCOPE
 expected=set(lock["files"])|{"LOCK.json"};actual=set()
 for d,dirs,files in os.walk(root,followlinks=False):
  for n in dirs:assert not(Path(d)/n).is_symlink()
  for n in files:
   p=Path(d)/n;assert not p.is_symlink();actual.add(p.relative_to(root).as_posix())
 assert actual==expected,("package inventory",sorted(actual-expected),sorted(expected-actual))
 blobs={}
 for rel,e in lock["files"].items():
  p=root/safe_rel(rel);b=file_bytes(p);assert pin(b)=={k:e[k]for k in("bytes","sha256")},rel
  assert stat.S_IMODE(p.stat().st_mode)==e["mode"]==0o644,rel
  blobs[rel]=b
 for rel,(size,sha)in EXPECTED_CODE.items():assert pin(blobs[rel])==dict(bytes=size,sha256=sha)
 index=json.loads(blobs["EVIDENCE_INDEX.json"])
 def evidence(role):
  z=index["roles"][role];b=blobs[z["public_path"]];assert pin(b)==z["public"]
  return json.loads(b)
 G=module(blobs["code/TRANSFORM.py"].decode(),"original_l1_mse_transform")
 V=module(blobs["code/INDEPENDENT_VERIFIER.py"].decode(),"original_l1_mse_verifier")
 T=module(blobs["code/ORIGINAL_CFG_PARSER.py"].decode(),"original_cfg_parser")
 I=module(blobs["code/ORIGINAL_TYPED_PARSER.py"].decode(),"original_typed_parser")
 before={n:blobs["functions/before/"+n+".hepta"].decode()for n in NAMES}
 after={n:blobs["functions/after/"+n+".hepta"].decode()for n in NAMES}
 helper=blobs["functions/new/"+HELPER+".hepta"].decode()
 made,made_helper,whole_inverse=G.transform(T,before)
 assert made==after and made_helper==helper
 inverse_raw=blobs[index["roles"]["creator_transform_whole_inverse"]["public_path"]]
 assert enc(whole_inverse)==inverse_raw
 for n in NAMES:
  assert whole_inverse["whole_before"][n]==before[n]
  assert whole_inverse["whole_after"][n]==after[n]
  assert I.parse_whole(before[n])["header"]==I.parse_whole(after[n])["header"]
 assert whole_inverse["helper_whole"]==helper
 abi=json.loads(blobs["context/CALLED_ABI.json"]);signatures={}
 for name,row in abi["calls"].items():
  actual_name,sig=declaration(row["whole_declaration"]);assert actual_name==name
  assert [[x.decode()for x in part]for part in sig]==row["signature"]
  signatures[name]=sig
 for name,body in{**before,HELPER:helper}.items():
  parsed=I.parse_whole(body);actual_name,sig=declaration(parsed["header"]);assert actual_name==name
  if name in signatures:assert signatures[name]==sig
  signatures[name]=sig
 required={o["attrs"]["function"]for body in list(before.values())+list(after.values())+[helper]for b in I.parse_whole(body)["blocks"].values()for o in b["ops"]if o["op"]=="call"}
 assert set(abi["calls"])==required-{HELPER}
 assert required<=set(signatures)
 effect=V.verify(I,T,G,before,after,helper,signatures)
 effect_raw=blobs[index["roles"]["creator_effect_proof"]["public_path"]]
 assert enc(effect)==effect_raw,("complete original effect bytes",pin(enc(effect)),pin(effect_raw))
 assert effect["all_helper_blocks_covered"]and effect["mode_partition_exhaustive_zero_or_nonzero"]and effect["no_nonzero_representative_used"]
 assert sum(len(x["all_body_blocks_related"])for x in effect["functions"].values())==18
 assert sum(len(x["arbitrary_zero_nonzero_prefix_cases"])for x in effect["functions"].values())==8
 assert len(effect["helper_typed_CFG"]["blocks"])==13
 scope=evidence("creator_complete_scope")
 independent=evidence("independent_report")
 root_receipt=evidence("root_acceptance")
 fulltree=evidence("independent_complete_two_parent_inverse")
 delta=evidence("creator_full_delta")
 assert independent["functions"]==root_receipt["functions"]==delta["functions"]==4395
 assert independent["external_calls"]==root_receipt["external_calls"]==delta["external_calls"]==24184
 assert root_receipt["status"]=="ACCEPTED_STATIC_ONLY_L1_MSE_COMPLETE_INDEPENDENT_REVIEW"
 assert root_receipt["static_only"]and not root_receipt["actual_source_cold_native_or_behavior_qualified"]
 assert root_receipt["measured_original_common_deficit_bytes"]==86016
 assert fulltree["complete_stage"]==delta["stage"]and fulltree["limits"]==lock["original_14_limits"]
 assert fulltree["all_owner_ABI_imports_DAG_verified"]and len(fulltree["after82"])==82 and len(fulltree["client14"])==14
 for n in NAMES:
  row=delta["stage"]["changed_functions"][n]
  assert row["whole_before"]==before[n]and row["whole_after"]==after[n]and row["owner"]=="scan3920v1_05"
 assert delta["stage"]["added_functions"][HELPER]["whole"]==helper
 assert delta["current_common_prior_deficit_bytes"]==86016 and delta["new_machine_image"]is None
 for n,row in scope["whole_guards_and_scalar_callees"].items():
  b=blobs["context/guards/"+n+".hepta"];assert b==row["whole_body"].encode()
  e=row.get("whole",row.get("original"));assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 caller_rows={}
 for name,row in scope["complete_callers"].items():
  if name==HELPER:
   assert set(row["after"])=={"scan3920v1_05::"+n for n in NAMES}
   assert all(r["call_count"]==1 for r in row["after"].values())
   continue
  assert row["before"]==row["after"]
  for key,z in row["complete_actual_callers"].items():
   b=blobs["context/callers/"+key.replace("::","__")+".hepta"]
   assert b==z["whole_body"].encode()and z["all_bytes_unchanged"]
   count=b.count(('{"function":"'+name+'"}').encode())
   assert count==z["call_count"];caller_rows[key]=dict(target=name,count=count,whole=pin(b))
 assert sorted(x["count"]for x in caller_rows.values())==[1,2]
 # Recheck the exact already proved guard bodies, without executing their operations.
 vg=I.parse_whole(blobs["context/guards/valid_f32.hepta"].decode())
 rg=I.parse_whole(blobs["context/guards/valid.hepta"].decode())
 assert [o["attrs"]["function"]for o in vg["blocks"]["b0"]["ops"]if o["op"]=="call"]==["valid"]
 assert [o["attrs"]["function"]for o in vg["blocks"]["b2"]["ops"]if o["op"]=="call"]==["tensor_dtype"]
 assert any(o["op"]=="const"and o["attrs"]=={"value":0}for o in vg["blocks"]["b2"]["ops"])
 assert any(o["op"]=="compare.ne"for o in vg["blocks"]["b2"]["ops"])
 assert any(o["op"]=="const"and o["attrs"]=={"value":4}for o in rg["blocks"]["inspect"]["ops"])
 assert any(o["op"]=="compare.gt"for o in rg["blocks"]["inspect"]["ops"])
 # These are prior complete-tree/all-u64 receipts, not a replacement admission.
 indep_effect=evidence("independent_complete_arbitrary_mode_effects")
 assert set(indep_effect["functions"])==set(NAMES) and indep_effect["helper_whole"]==helper
 assert len(indep_effect["all_helper_blocks_covered"])==13 and indep_effect["all_mode_values_partitioned_by_zero_not_zero"]
 for n,row in indep_effect["functions"].items():
  assert row["whole_original"]==before[n]and row["whole_wrapper"]==after[n]
  assert len(row["complete_blocks"])==9 and len(row["prefix_zero_partitions"])==4
 original_failure=evidence("creator_failed_review_history")
 assert original_failure["complete"]["error"]=="invalid HIA source header"
 assert original_failure["transform_and_verifier_whole_bytes_unchanged"]
 hist=json.loads(blobs["HISTORY.json"])
 assert hist["original_parser_adapter_failure_preserved"]and hist["original_read_timeouts_preserved"]
 assert len(hist["original_jobs"])==6 and sorted(x["exit_code"]for x in hist["original_jobs"].values())==[0,0,0,0,0,1]
 assert not output.exists(),"fresh output required"
 output.mkdir(parents=True)
 out={}
 def put(rel,b):
  p=output/safe_rel(rel);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b)
  assert file_bytes(p)==b;out[rel]=pin(b)
 for name,body in made.items():put("after/"+name+".hepta",body.encode())
 put("new/"+HELPER+".hepta",made_helper.encode())
 put("REPLAYED_EFFECT.json",enc(effect));put("REPLAYED_WHOLE_INVERSE.json",enc(whole_inverse))
 report=dict(status="PASS_LOCAL_STATIC_L1_MSE_REPLAY",check_name="local_l1_mse_whole_function_and_symbolic_effect_replay_v1",
  local_scope_only=True,package_members_verified=len(expected),original_transform_and_verifier_and_parsers_exact=True,
  whole_before_after_and_new_helper_exact=True,complete_original_effect_bytes_reproduced=True,complete_original_whole_inverse_bytes_reproduced=True,
  mode_domains=["all_u64_zero","all_u64_nonzero"],arbitrary_opaque_call_results=True,cutpoint_mode_pairs=18,helper_blocks=13,prefix_zero_nonzero_cases=8,
  all_called_ABIs_checked=len(required),unchanged_complete_actual_caller_bodies=caller_rows,
  prior_complete_tree_static_receipts_bound=dict(functions=4395,units=64,external_calls=24184,source_files=82,clients=14,old_ABIs_owners=4394,parent_trees=2),
  full_parent_or_source_admission_executed=False,cold_compile_or_link_executed=False,native_or_Torch_or_behavior_executed=False,
  machine_code_savings=None,image_savings=None,current_common_deficit_bytes=86016,all_original_failures_retained=True,outputs=out)
 put("LOCAL_CHECK_REPORT.json",enc(report))
 return report
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",required=True,type=Path);args=ap.parse_args()
 root=Path(__file__).resolve().parent;output=args.output.absolute()
 assert root!=output and root not in output.parents,"output must be outside the frozen package"
 def no_external(event,arguments):
  if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("local static checker has no external execution",event))
 sys.addaudithook(no_external)
 r=replay(root,output);print(json.dumps(dict(status=r["status"],check_name=r["check_name"],output=str(output),report=pin(file_bytes(output/"LOCAL_CHECK_REPORT.json"))),sort_keys=True))
if __name__=="__main__":main()
