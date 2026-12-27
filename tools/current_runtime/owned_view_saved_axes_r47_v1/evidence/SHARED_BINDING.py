"""Complete record-only V7 storage+query source/client inverses and actual original65.
The fixed Torch reference and behavioral population are checked by the original consumer.
Historical Torch installation trees are not re-admitted by this source/cold binding.
"""
import ast,base64,hashlib,json,pathlib,re,sys,types,zlib
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def verify(read,bq):
 need(bq["source_index"]is not None and bq["native"]is not None and bq["cold_report"]is not None and bq["cold_authority"]is not None,"complete actual source/cold binding required")
 q=json.loads(read(bq["root_cold_request"]));original=read(bq["root_cold_controller"])
 start=original.index(b"def module(name,raw,path):");end=original.index(b"children=[]\n")
 original_prebuild=original[start:end]
 need(original_prebuild.decode()==bq["original_prebuild_utf8"],"whole actual original cold prebuild")
 R=json.loads(read(bq["cold_report"]))
 def verify_composition_output(name,value):
  need(name=="EXACT_PARENT_SAVED_AXES_QUERY_COMPOSITION.json","only original recorded composition output")
  raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
  need(raw==read(R["composition_fact"]),"whole original recorded composition fact")
  return R["composition_fact"]
 namespace=dict(ast=ast,base64=base64,hashlib=hashlib,json=json,pathlib=pathlib,re=re,types=types,sys=sys,zlib=zlib,read=read,need=need,pin=pin,ident=ident,q=q,put=verify_composition_output)
 exec(compile(original_prebuild,bq["root_cold_controller"]["path"],"exec"),namespace)
 M=namespace["m"];ix=namespace["A"];H=namespace["H"];VH=namespace["VH"]
 need(H["source_index"]==bq["source_index"]and ix==json.loads(read(bq["source_index"])),"complete actual candidate source/client index")
 need(q["storage_handoff"]==bq["storage_handoff"]and q["static_handoff"]==bq["query_handoff"],"same complete V7 and query stages")
 A=bq["cold_authority"];six={n:read(e)for n,e in A["six"].items()}
 need(set(six)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"complete cold six")
 need(all(v==A["whole_six_utf8"][n].encode()for n,v in six.items()),"whole cold six byte custody")
 run=json.loads(six["request.json"]);exit=json.loads(six["exit.json"]);witness=json.loads(six["exit.witness.json"])
 for z in(run,exit,witness):need(z["job_id"]==A["job_id"] and z["launch_nonce"]==A["nonce"],"actual cold job/nonce")
 need(exit["exit_code"]==0 and exit["output_complete"] and exit["output_durable"] and not exit["timed_out"] and not exit["cancelled"] and not six["stderr.log"],"actual full0 cold terminal")
 need(witness["exit_sha256"]==pin(six["exit.json"])["sha256"],"cold witness digest")
 need(run["executable"]=="/usr/bin/python3" and run["args"]==["-I","-S","-B","-c",original.decode()],"exact actual cold controller")
 need(run["timeout_seconds"]==600 and run["memory_max_bytes"]==4294967296 and run["cpu_quota_percent"]is None and run["cwd"]is None and run["env"]=={} and run["nice"]==0,"unchanged actual cold resources")
 need(six["stdin.bin"]==read(bq["root_cold_request"]) and json.loads(six["stdin.bin"])==q,"actual original cold input")
 terminal=json.loads(six["stdout.log"].splitlines()[-1]);R=json.loads(read(bq["cold_report"]))
 need(terminal["report"]==bq["cold_report"]==A["report"] and terminal["native"]==R["native"]==bq["native"],"actual cold output identity")
 need(R["status"]=="PASS_SAVED_AXES_ORIGINAL64_COLD_BUILD_ONLY" and R["source_index"]==bq["source_index"] and R["static_handoff"]==q["static_handoff"],"graph cold facts")
 need(R["all14limits"]==M.LIMITS==ix["limits"] and len(M.LIMITS)==14 and R["counts"]==H["counts"],"graph fixed counts and all original limits")
 build=json.loads(read(R["original65"]));parent=namespace["parent"]
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"] and build["objects_reused"]is False and build["limits"]==M.LIMITS,"original build contract")
 need(len(build["units"])==build["units_planned"]==64 and len(build["processes"])==len(R["children"])==65,"original complete64+1")
 need(all(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"]==0 for p in build["processes"]),"all65 complete0")
 need(build["functions"]==build["complete_core_bodies_matched"]==ix["functions"] and build["blocks"]==ix["blocks"] and build["instructions"]==ix["instructions"] and build["link_exit"]==0,"actual current counts")
 directory=pathlib.Path(R["original65"]["path"]).parent
 for i,c in enumerate(R["children"]):
  executable=str(directory/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
  need(c==dict(executable=executable,argv=[executable],cwd=str(directory),env={"PATH":""}),"original child executable argv cwd env")
 changed=[];same=[]
 for oldunit,unit in zip(parent["units"],build["units"]):
  name=unit["name"];need(oldunit["name"]==name,"same64 unit order")
  e=dict(path=str(directory/(name+".o")),bytes=unit["object_bytes"],sha256=unit["object_sha256"]);read(e)
  need(unit["source_sha256"]==ix["source82"]["tools/current_runtime/source/units/"+name+".hepta"]["sha256"],"each object actual current HIA")
  (changed if oldunit["object_sha256"]!=unit["object_sha256"] else same).append(name)
 need(set(changed)==set(R["changed_objects"])==set(namespace["expected_changed_objects"]) and len(changed)==5 and len(same)==R["unchanged_objects"]==59,"whole five changed/59 preserved objects")
 need(build["native_sha256"]==bq["native"]["sha256"] and build["native_bytes"]==bq["native"]["bytes"]<=M.LIMITS["image_bytes"],"native full pin and original image bound")
 need(build["stack"]["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"],"original full call stack bound")
 read(bq["native"])
 for e in R["watched_inputs"].values():read(e)
 lines=[json.loads(x)for x in six["stdout.log"].splitlines()if x.strip()]
 need(len(lines)==2,"whole builder and final cold stdout objects")
 pb,po=lines
 runtime=ix["source82"]["tools/current_runtime/source/runtime.hepta"]
 need(pb["status"]=="PASS_NATIVE_BUILD_ONLY"and pb["functions"]==ix["functions"]and pb["units_planned"]==64 and pb["native_sha256"]==bq["native"]["sha256"]and pb["source_sha256"]==runtime["sha256"]and pb["runtime_qualified"]is False,"complete original builder stdout binding")
 need(po["report"]==bq["cold_report"]and po["native"]==bq["native"]and po["status"]==R["status"],"complete final cold stdout")
 for name,label in(("stdout.log","stdout"),("stderr.log","stderr")):
  need(exit["log_bytes"][label]["seen"]==exit["log_bytes"][label]["stored"]==len(six[name])and exit["log_synced"][label]and not exit["log_truncated"][label]and exit["log_errors"][label]is None,"all actual stream bytes and EOF")
 fact=dict(status="PASS_RECORDED_SAVED_AXES_SOURCE_CLIENT_AND_ACTUAL65_ONLY",
  scope="Complete380a source/cold parent, original37CSE and8storage plus helper, corrected count identities, root query/client inverse, and this actual64+1. No historical Torch installation re-admission or SOURCE/PyTorch qualification.",
  parent_index=q["comparison_source_index"],source_index=bq["source_index"],storage_handoff=q["storage_handoff"],query_handoff=q["static_handoff"],
  storage_whole_inverse=VH["whole_inverse"],storage_proof=VH["independent_proof"],CSE_proof=VH["constant_reuse_proof"],
  whole_functions=H["whole_functions"],whole_client=H["whole_client"],manifest_inverse=H["manifest_inverse"],
  parent_fact=namespace["parent_fact"],cold_authority=A,cold_report=bq["cold_report"],native=bq["native"],
  whole_source82_forward_inverse=True,complete_client28_forward_inverse=True,all14limits=M.LIMITS,counts=H["counts"],original65=R["original65"],
  unchanged_objects=same,changed_objects=changed,canonical_client14_unchanged=True,composition_fact=R["composition_fact"],
  historical_behavior_re_admission=None,SOURCE_admission=None,native_behavior=None)
 return M,ix,fact
