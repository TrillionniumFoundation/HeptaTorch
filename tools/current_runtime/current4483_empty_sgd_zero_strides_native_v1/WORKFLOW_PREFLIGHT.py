#!/usr/bin/env python3
"""Read every fixed input and prove this once workflow preserves the full original native recipe."""
import argparse,ast,copy,fnmatch,hashlib,json,os,subprocess,sys,time
from pathlib import Path
P="tools/current_runtime/current4483_empty_sgd_zero_strides_native_v1"
PACKAGE="runtime/current4483_empty_sgd_zero_strides_native_v1"
WORKFLOW=".github/workflows/heptatorch-empty-sgd-zero-fresh65-once-v1.yml"
ORIGINAL=".github/workflows/current110-final-scalar-bulk-shared-v1-from-frozen.yml"
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def parse(raw):
 def pairs(rows):
  result={}
  for key,value in rows:need(key not in result,"unique JSON keys");result[key]=value
  return result
 return json.loads(raw,object_pairs_hook=pairs)
def expected_workflow(original):
 out=copy.deepcopy(original)
 out["name"]="Complete empty SGD zero stride explicit chain source toolchain4 fresh65 machine64 once"
 out["on"]={"push":{"branches":["main"],"paths":[P+"/TRIGGER.json"]}}
 out["concurrency"]={"group":"heptatorch-empty-sgd-zero-fresh65-once-v1","cancel-in-progress":False}
 job=out["jobs"]["cold-build"]
 job["if"]="${{ github.repository == 'TrillionniumFoundation/HeptaTorch' && github.event_name == 'push' && github.run_attempt == 1 }}"
 steps=job["steps"]
 steps[0]["run"]=steps[0]["run"].replace("CURRENT110_CI_ROOT","EMPTY_SGD_ZERO_CI_ROOT").replace("heptatorch-final-scalar-bulk-shared-v1-","heptatorch-empty-sgd-zero-fresh65-v1-")
 steps[1]["with"]["sparse-checkout"]+="/"+PACKAGE+"/PROFILE.json\n/"+P+"/\n/tools/current_runtime/current4483_empty_positive_strides_v1/controls/APPLY_CANDIDATE.py\n/tools/current_runtime/current4483_empty_positive_strides_v1/before/te_empty_contiguous.hepta\n/tools/current_runtime/current4483_empty_positive_strides_v1/after/te_empty_contiguous.hepta\n/tools/current_runtime/current4483_empty_zero_strides_v1/controls/APPLY_ZERO_CANDIDATE.py\n/tools/current_runtime/current4483_empty_zero_strides_v1/candidate/te_empty_contiguous.hepta\n/"+WORKFLOW+"\n"
 steps[1]["with"]["sparse-checkout"]+="/runtime/current4483_empty_zero_strides_native_v1/PROFILE.json\n/tools/current_runtime/current4483_empty_zero_strides_native_v1/PREPARE.py\n/tools/current_runtime/current4483_empty_zero_strides_native_v1/ENTRY.py\n/tools/current_runtime/sgd_empty_zero_stride_public_v1/package-propagation-v1/candidate/APPLY_SGD_ZERO_CANDIDATE.py\n/tools/current_runtime/sgd_empty_zero_stride_public_v1/package-propagation-v1/before/tb221_contiguous.hepta\n/tools/current_runtime/sgd_empty_zero_stride_public_v1/package-propagation-v1/after/tb221_contiguous.hepta\n"
 steps[2]["id"]="prepare-empty-sgd-zero";steps[2]["name"]="Apply full original 917d preparation then all three complete HIA source successors"
 steps[2]["run"]=steps[2]["run"].replace("heptatorch-current110-final-preparation-","hepta-empty-sgd-zero-preparation-").replace("CURRENT110_CI_ROOT","EMPTY_SGD_ZERO_CI_ROOT").replace("tools/current_runtime/current110_final_scalar_bulk_shared_v1/PREPARE_FINAL_CI.py",P+"/PREPARE.py").replace("$EMPTY_SGD_ZERO_CI_ROOT/preparation","$EMPTY_SGD_ZERO_CI_ROOT/candidate-preparation")
 steps[2]["run"]=steps[2]["run"].replace("  /usr/bin/python3",'  --setenv="GITHUB_RUN_ID=$GITHUB_RUN_ID" --setenv="GITHUB_RUN_ATTEMPT=$GITHUB_RUN_ATTEMPT" '+chr(92)+'\n  --setenv="GITHUB_JOB=$GITHUB_JOB" --setenv="GITHUB_SHA=$GITHUB_SHA" --setenv="GITHUB_REPOSITORY=$GITHUB_REPOSITORY" '+chr(92)+'\n  /usr/bin/python3')
 for step in steps[3:7]:
  step["run"]=step["run"].replace("CURRENT110_CI_ROOT","EMPTY_SGD_ZERO_CI_ROOT").replace("tools/current_runtime/current110_final_scalar_bulk_shared_v1_ci.py",P+"/CI.py").replace("tools/current_runtime/current110_final_scalar_bulk_shared_v1_supervised65.py",P+"/SUPERVISED65.py").replace("--supervisor-bytes 21976 --supervisor-sha256 71fc879188f00fe4d264267285930b425a03f1dd03f7dd2cf9f29fe35ffe30d1","--supervisor-bytes 21943 --supervisor-sha256 127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8")
 steps[7]["run"]=steps[7]["run"].replace("CURRENT110_CI_ROOT","EMPTY_SGD_ZERO_CI_ROOT")
 steps.insert(8,{"if":"${{ always() }}","name":"Transport complete preparation reports new image and all new objects in bounded log parts","run":'python3 -I -S -B '+P+'/READBACK_EXTRA.py --root "$EMPTY_SGD_ZERO_CI_ROOT"\n'})
 steps[9]["with"]["name"]="empty-sgd-zero-explicit-chain-fresh65-complete-${{ github.run_id }}-${{ github.run_attempt }}"
 steps[9]["with"]["path"]="${{ env.EMPTY_SGD_ZERO_CI_ROOT }}"
 return out
def check_workflow(original,current):
 need(current==expected_workflow(original),"complete workflow equals the exact bounded original-recipe transform")
 need("env"not in current["jobs"]["cold-build"],"use first-step GITHUB_ENV")
 need([x.get("id")for x in current["jobs"]["cold-build"]["steps"]if "id"in x]==["prepare-empty-sgd-zero","source","toolchain","native","machine"],"all four stages in original order")
 return dict(complete_workflow_exact_transform=True,complete_original_four_stage_bodies_preserved=True,
  aggregate_preparation=dict(cpu_seconds=120,wall_seconds=180,memory_max_bytes=2147483648,nice=19),
  four_stages=[dict(name=name,wall_seconds=600,memory_max_bytes=4294967296,nice=nice,cpu_limit="infinity")for name,nice in[("source",0),("toolchain",19),("native",0),("machine",19)]],
  new_compilations=64,new_final_link=1,old_objects_reused=0,one_trigger_only=True,no_schedule=True,no_dispatch=True,no_automatic_rerun=True)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--repo",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 repo=args.repo.resolve();out=args.output.absolute();need(not out.exists(),"fresh static output")
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated static verification")
 started=time.monotonic();seen=[];data={};stamps={}
 def stamp(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 def read(name,expected=None):
  path=repo/name;need(not any(p.is_symlink()for p in(path,*path.parents)),"ordinary fixed path")
  before=path.stat();raw=path.read_bytes();after=path.stat()
  need(stamp(before)==stamp(after)and len(raw)==after.st_size and after.st_nlink==1,"whole stable input")
  if expected:need(pin(raw)=={k:expected[k]for k in("bytes","sha256")}and git(raw)==expected["git_blob_sha"],"complete fixed input identity "+name)
  data[name]=raw;stamps[name]=stamp(after);return raw
 trigger=parse(read(P+"/TRIGGER.json"));inputs_raw=read(P+"/INPUTS.json",trigger["inputs"]);inputs=parse(inputs_raw)
 need(inputs["schema"]=="heptatorch.empty-sgd-zero-native.complete-inputs.v1"and len(inputs["files"])==inputs["files_count"],"complete input population")
 need(len({r["path"]for r in inputs["files"]})==len(inputs["files"]),"unique input paths")
 need(sum(r["bytes"]for r in inputs["files"])==inputs["total_bytes"],"whole input byte count")
 asts=[];jsons=[]
 for row in inputs["files"]:
  raw=read(row["path"],row);seen.append(dict(path=row["path"],**pin(raw),git_blob_sha=git(raw)))
  if row["path"].endswith(".py"):ast.parse(raw,filename=row["path"]);asts.append(row["path"])
  if row["path"].endswith(".json"):parse(raw);jsons.append(row["path"])
 original_inputs=parse(data["tools/current_runtime/current110_final_scalar_bulk_shared_v1/CI_INPUTS.json"])
 actual={row["path"]:{key:row[key]for key in("bytes","sha256","git_blob_sha")}for row in inputs["files"]}
 for row in original_inputs["files"]:need(actual[row["path"]]=={key:row[key]for key in("bytes","sha256","git_blob_sha")},"whole original58 closure retained")
 need(len(original_inputs["files"])==58,"original complete input count")
 original=parse(data[ORIGINAL]);current=parse(data[WORKFLOW]);relation=check_workflow(original,current)
 patterns=current["jobs"]["cold-build"]["steps"][1]["with"]["sparse-checkout"].splitlines()
 for name in actual:
  absolute="/"+name
  need(any(absolute.startswith(p)if p.endswith("/")else fnmatch.fnmatchcase(absolute,p)for p in patterns),"all exact inputs selected by sparse checkout "+name)
 need([name for name in actual if name.startswith(PACKAGE+"/")]==[PACKAGE+"/PROFILE.json"],"tracked new package has only profile")
 shells=[]
 for index,step in enumerate(current["jobs"]["cold-build"]["steps"]):
  if "run"not in step:continue
  completed=subprocess.run(["/bin/bash","-n"],input=step["run"].encode(),capture_output=True,timeout=5)
  need(completed.returncode==0 and completed.stdout==completed.stderr==b"","complete workflow shell syntax")
  shells.append(dict(index=index,name=step["name"],script=pin(step["run"].encode()),returncode=completed.returncode,stdout=pin(completed.stdout),stderr=pin(completed.stderr)))
 controls=[]
 for name,change in[
  ("extra-trigger-path",lambda w:w["on"]["push"]["paths"].append(P+"/**")),
  ("remove-machine-stage",lambda w:w["jobs"]["cold-build"]["steps"].pop(6)),
  ("enlarge-native-memory",lambda w:w["jobs"]["cold-build"]["steps"][5].update(run=w["jobs"]["cold-build"]["steps"][5]["run"].replace("MemoryMax=4294967296","MemoryMax=8589934592"))),
  ("remove-attempt-guard",lambda w:w["jobs"]["cold-build"].pop("if")),
  ("change-nice",lambda w:w["jobs"]["cold-build"]["steps"][4].update(run=w["jobs"]["cold-build"]["steps"][4]["run"].replace("Nice=19","Nice=0"))),
  ("job-level-runner-context",lambda w:w["jobs"]["cold-build"].update(env={"X":"${{ runner.temp }}"})),
 ]:
  bad=copy.deepcopy(current);change(bad)
  try:check_workflow(original,bad)
  except AssertionError as error:controls.append(dict(name=name,rejected=True,error=str(error)));continue
  raise AssertionError("invalid workflow accepted "+name)
 for name,raw in data.items():
  path=repo/name;need(path.read_bytes()==raw and stamp(path.stat())==stamps[name],"every complete input unchanged")
 report=dict(schema="heptatorch.empty-sgd-zero-native.actual-workflow-preflight.v1",status="PASS_ALL_FIXED_INPUTS_FULL_WORKFLOW_RELATION_AST_AND_SHELL",
  python=sys.version,platform=sys.platform,elapsed_seconds=time.monotonic()-started,controller=pin(Path(__file__).read_bytes()),
  inputs=pin(inputs_raw),trigger=pin(data[P+"/TRIGGER.json"]),whole_fixed_inputs=seen,fixed_files=len(seen),fixed_bytes=inputs["total_bytes"],
  all_original58_inputs_retained=True,all_fixed_inputs_selected_by_sparse_checkout=True,python_AST=asts,JSON_unique_keys=jsons,
  workflow_format="JSON, a YAML 1.2 subset",workflow_semantics=relation,shell_scripts=shells,rejected_controls=controls,
  all_fixed_inputs_unchanged=True,complete_original_controller_proof=pin(data[P+"/COMPLETE_CONTROLLER_DERIVATIONS.json"]),
  GitHub_server_workflow_validation_claimed=False,model_executed=False,native_executed=False,cgroup_qualification_claimed=False,
  full_SOURCE_admission=False,Core_gate_grant_issued=False,runtime_qualified=False,fresh65_qualified=False)
 out.parent.mkdir(parents=True,exist_ok=True);raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with out.open("xb")as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 need(out.read_bytes()==raw,"whole retained report")
 print(json.dumps(dict(status=report["status"],report=pin(raw),fixed_files=len(seen),fixed_bytes=inputs["total_bytes"],AST=len(asts),JSON=len(jsons),shell_scripts=len(shells),rejections=len(controls),elapsed_seconds=report["elapsed_seconds"]),sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
