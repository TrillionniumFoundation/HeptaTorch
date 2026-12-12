#!/usr/bin/env python3
"""Materialize one complete HIA query extension and verify whole-source inverses."""
from pathlib import Path
import hashlib,json,sys,time,types
SEED=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/is-set-to1317-kernel-draft-v1.json");SEED_SHA="13185794abcdc8e4c008b1c72a7de3586b59d31cb1021812be96aa337c9ae7c8"
PROJECT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/is-set-to1317-project-v1.py");PROJECT_SHA="1eb2a4ba3cf9bd12b00b0b62d81024a056dcf3d732981059b11d7a6f6e733a26"
READER=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/package-memory-formats1313-source-cold-portable-v1.py")
READER_SHA="bd11906fdab05cb2ca596b9540db83d5fd60c300f9d086dd2736af48601fc2ea"
def main():
 started=time.monotonic()
 if not(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise ValueError("pure fixed Python source environment")
 rr=READER.read_bytes();assert hashlib.sha256(rr).hexdigest()==READER_SHA
 ns={"__name__":"is_set_to_source_stable_reader","__file__":str(READER)}
 exec(compile(rr,str(READER),"exec"),ns)
 read,need,sha,js=(ns[k]for k in("read","need","sha","js"))
 seed_raw,_=read(SEED);need(sha(seed_raw)==SEED_SHA,"whole frozen draft seed")
 seed=json.loads(seed_raw);need(seed["schema"]=="heptatorch.is-set-to1317.kernel-draft.v1","fixed seed")
 project,_=read(PROJECT);need(sha(project)==PROJECT_SHA,"whole project")
 parent,_=read(seed["parent_path"]);need(sha(parent)==seed["parent_sha256"],"whole original1313")
 before=seed["before_command"].encode();after=seed["after_command"].encode()
 need(parent.count(before)==1 and before.startswith(b"fn command(")and after.startswith(b"fn command("),"entire command")
 files={"before/command.hepta":before,"after/command.hepta":after};tail=b""
 for row in seed["added"]:
  raw=row["source"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole new body")
  files["added/"+row["path"]]=raw;tail+=raw
 candidate=parent.replace(before,after,1)+tail
 need(len(candidate)==seed["source_bytes"]and sha(candidate)==seed["source_sha256"],"independently constructed exact source")
 need(candidate[:-len(tail)].replace(after,before,1)==parent,"whole immediate source inverse")
 files["aggregate.hepta"]=candidate;files["project.py"]=project
 contract=dict(schema="heptatorch.is-set-to1317.source-contract.v1",source_sha256=sha(candidate),
  functions=1317,previous_functions=1313,previous_source_sha256=sha(parent),opcode=146,
  changed_previous_functions=["command"],added_previous_functions=[Path(r["path"]).stem for r in seed["added"]],
  local_inputs={n:sha(b)for n,b in sorted(files.items())},previous_project_sha256=seed["parent_project_sha256"],
  previous_contract_sha256=seed["parent_contract_sha256"],upstream=seed["upstream"],
  request_words=["146","left_public_tensor_handle","right_public_tensor_handle","0","0","0","0","0"],
  reply_words=["146","status","boolean_or_zero_on_error","0"],
  validation_order=["left public handle","right public handle","five reserved zero words","query"],
  public_dtype_codes=[0,1,2,4,5,6],rank_domain=[0,1,2,3,4],
  comparison=["Storage identity","logical element offset","rank","each size","each stride"],
  values_dtype_version_gradfn_base_identity_not_compared=True,
  native_executed=False,native_qualification_transferred=False,full_rewrite_complete=False)
 files["source-contract.json"]=js(contract)
 out=Path(seed["output"]);need(out.is_absolute()and not out.exists(),"new source directory")
 out.mkdir(parents=True)
 for name,raw in sorted(files.items()):
  target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb")as f:f.write(raw)
  need(read(target)[0]==raw,"complete source file readback")
 mod=types.ModuleType("is_set_to1317_source_admission");mod.__file__=str(out/"project.py")
 exec(compile(project,mod.__file__,"exec",dont_inherit=True,optimize=0),mod.__dict__)
 proof=mod.verify_source(candidate);need(mod.recover_previous(candidate)==parent,"API whole previous inverse")
 original=mod.recover_parent(candidate);typed=mod.recover_typed_parent(candidate)
 need(sha(original)=="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79","entire original1300 inverse")
 need(sha(typed)=="506b40fa93366bbceeb1f6eaa060e923fa18443ea1bf10d2d91b7233d7ac6672","entire typed1300 inverse")
 captures=mod.verify_inputs()
 for path,raw in captures.items():need(read(path)[0]==raw,"all frozen parent and new source inputs")
 need(read(SEED)[0]==seed_raw and read(PROJECT)[0]==project and read(READER)[0]==rr,"generator sources unchanged")
 report=dict(status="PASS_IS_SET_TO1317_COMPLETE_SOURCE_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),
  functions=1317,previous_source_sha256=sha(parent),project_sha256=sha(project),source_contract_sha256=sha(files["source-contract.json"]),
  all1312_other_previous_functions_unchanged=True,whole_previous_parent_inverse=True,whole_original1300_inverse=True,whole_typed1300_inverse=True,
  proof=proof,inputs=[dict(path=str(p),bytes=len(b),sha256=sha(b))for p,b in sorted(captures.items(),key=lambda x:str(x[0]))],
  outputs={name:dict(bytes=len(raw),sha256=sha(raw))for name,raw in sorted(files.items())},
  all_inputs_unchanged=True,native_executed=False,Torch_executed=False,native_qualification_transferred=False,
  full_upstream_contract_qualified=False,seconds=time.monotonic()-started)
 with(out/"report.json").open("xb")as f:f.write(js(report))
 print(json.dumps({k:v for k,v in report.items()if k not in("proof","inputs","outputs")},sort_keys=True),flush=True)
if __name__=="__main__":main()
