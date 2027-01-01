#!/usr/bin/env python3
"""Execute the unchanged original Adjoint population as an isolated functional component."""
from __future__ import annotations
import argparse,ast,base64,copy,hashlib,json,os,stat,sys,time,types,zlib
from pathlib import Path

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

def ident(row):
    return {key: row[key] for key in ("bytes", "sha256")}

def entity(st):
    return {"device": st.st_dev, "inode": st.st_ino, "mode": st.st_mode, "nlink": st.st_nlink,
            "uid": st.st_uid, "gid": st.st_gid, "bytes": st.st_size,
            "mtime_ns": st.st_mtime_ns, "ctime_ns": st.st_ctime_ns}

def whole(path, want):
    path = Path(path)
    need(path.is_absolute() and str(path) == os.path.normpath(str(path)), "absolute normalized source path")
    parents = []
    fd = None
    try:
        directory = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        parents.append(directory)
        for part in path.parts[1:-1]:
            directory = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            parents.append(directory)
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size == want["bytes"],
             "ordinary complete unique file")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(want["bytes"] + 1)
        after = os.fstat(fd)
        named = os.stat(path.name, dir_fd=directory, follow_symlinks=False)
        need(entity(before) == entity(after) == entity(named) and pin(raw) == ident(want),
             "whole EOF and all nine entity fields unchanged")
        code = git(raw)
        if "git_blob_sha" in want:
            need(code == want["git_blob_sha"], "whole Git identity")
        return raw, {"path": str(path), **pin(raw), "git_blob_sha": code, "entity": entity(after), "whole_EOF": True}
    finally:
        if fd is not None:
            os.close(fd)
        for directory in reversed(parents):
            os.close(directory)

def module(raw,name,path):
 result=types.ModuleType(name);result.__file__=str(path)
 need(name not in sys.modules,"fresh source-only module name")
 sys.modules[name]=result
 try:exec(compile(raw,str(path),"exec"),result.__dict__)
 except BaseException:
  del sys.modules[name];raise
 return result


import resource,signal,traceback
ROOT=Path("/tmp/heptatorch-source-current4483-adjoint-bridge-v1")
INPUTS=ROOT/"restored-source-inputs-v2"
SUPPORT=ROOT/"source-inputs"
OUT=ROOT/"actual-adjoint-functional-component-v1"
CONTROLLER_PIN=json.loads("{\"name\":\"CURRENT4483_ADJOINT_ORIGINAL147_RELATION.v1.py\",\"bytes\":47890,\"sha256\":\"6e176b6b900a2e00acab72a46d0c9ee99a88cc1ba2bebcaf305ead2e0baa05d3\",\"git_blob_sha\":\"5c4193154794c53c185761add288c9286d73e189\",\"whole_Git_readback_equal\":true}")
INPUT_REPORT_PIN=json.loads("{\"name\":\"restored-source-inputs-v2/REPORT.json\",\"bytes\":35575,\"sha256\":\"f17fed4f3911726ac7044ab33a7c0168df3770cd17b7f9c927abab13d40c9659\",\"git_blob_sha\":\"db1dd1a0632106f817718a5ad28687184c797f9a\",\"whole_Git_readback_equal\":true}")
READS=[]
INITIAL={}
def read(path,want,prior=None):
 raw,row=whole(path,want)
 if prior is not None:
  need(row==prior,"all nine actual prepared entity fields and complete pin remain identical")
 old=INITIAL.setdefault(str(path),row)
 need(old==row,"same complete current process input entity")
 READS.append(row)
 return raw
def put(name,body):
 p=OUT/name
 with p.open("xb")as f:f.write(body);f.flush();os.fsync(f.fileno())
 data,row=whole(p,pin(body));need(data==body,"whole created source output")
 return row
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 started=time.monotonic();cpu=time.process_time();OUT.mkdir(exist_ok=False);report={"status":"FAILED"}
 try:
  report_raw=read(INPUTS/"REPORT.json",INPUT_REPORT_PIN);original=document(report_raw)
  need(original["status"]=="PASS_EXACT_ORIGINAL8_INPUTS_AND_CURRENT35_COMPLETE_BYTES"
       and original["Core_models_started"]is False and original["Core_grant"]is False
       and original["full_SOURCE_admission"]is None,"complete source input restoration without permission transfer")
  outputs=original["outputs"];source_records={x["path"]:x for x in original["inputs"]}
  def existing(p):
   p=Path(p)
   if str(p)in source_records:row=source_records[str(p)]
   else:
    rows=[row for row in outputs.values()if row["path"]==str(p)]
    need(len(rows)==1,"one complete actual restored input role");row=rows[0]
   return read(p,row,row)
  p_raw=read(ROOT/"CURRENT4483_ADJOINT_ORIGINAL147_RELATION.v1.py",CONTROLLER_PIN)
  old_raw=existing(SUPPORT/"controls/ADJOINT_CURRENT147_RELATION.py")
  need(p_raw[:len(old_raw)]==old_raw and len(old_raw)==29484,"complete original147 relation prefix unchanged")
  P=module(p_raw,"_complete_current4483_adjoint_source_bridge",ROOT/"CURRENT4483_ADJOINT_ORIGINAL147_RELATION.v1.py")
  assets_raw=existing(SUPPORT/"controls/ORIGINAL_CURRENT_ASSETS.json");assets=document(assets_raw)
  request=assets["adjoint"]["inputs"]
  locations={
    "current_semantic_runtime":INPUTS/"REFERENCE147_SEMANTIC.hepta",
    "original_effective_spec":SUPPORT/"controls/ADJOINT_SPEC.original.json",
    "original_model":SUPPORT/"controls/ADJOINT_MODEL.original.py",
    "original_vm":SUPPORT/"controls/ADJOINT_VM.original.py",
    "primitive_delta":SUPPORT/"controls/ADJOINT_DELTA.original.json",
    "prior_complete_relation":INPUTS/"PRIOR_COMPLETE_SOURCE_RELATION.json.zlib",
    "prior_complete_result":INPUTS/"PRIOR_COMPLETE_RESULT.json.zlib",
    "prior_composed_spec":INPUTS/"PRIOR_COMPOSED_SPEC.json"}
  logical={};logical_reads=[]
  for name,path in locations.items():
   row=request[name]["compressed"]if name.startswith("prior_complete_")else request[name]
   need(row["path"]not in logical,"eight original logical paths are unique")
   logical[row["path"]]=(name,row,path)
  need(len(logical)==8,"all eight complete original Adjoint input roles")
  def original_read(path,want):
   need(path in logical,"closed original eight input mapping")
   name,row,actual_path=logical[path]
   need(want==row,"original exact input row unchanged")
   raw=existing(actual_path)
   need(pin(raw)==ident(row),"whole original bytes equal the unchanged original logical input")
   logical_reads.append(dict(role=name,original_logical_row=row,actual_path=str(actual_path),complete_byte_pin=pin(raw)))
   return raw
  source_bridge=dict(
    physical=existing(Path("/tmp/heptatorch-source-finite53062821796-recovery-v1/restored/runtime.hepta")),
    semantic=existing(INPUTS/"CURRENT4483_SEMANTIC35.hepta"),
    scope=existing(INPUTS/"COMPLETE_GETTER_SCOPE.json"),
    projection=existing(INPUTS/"COMPLETE_PROJECTION35.json"),
    certificate=existing(SUPPORT/"controls/CERTIFICATE.json"),
    certificate_controller=existing(SUPPORT/"controls/E.py"),
    certificate_inputs=existing(SUPPORT/"controls/CERTIFICATE_INPUTS.json"),usize_bits=64)
  bridge=dict(getter_controller=existing(SUPPORT/"controls/B.py"),
    reference_physical=existing(INPUTS/"REFERENCE147_PHYSICAL.hepta"),
    reference_result=existing(INPUTS/"REFERENCE147_MODEL_RESULT.json"),
    current_source_bridge=source_bridge)
  context=P.prepare_current4483(original_read,request,bridge)
  source_report_pin={"bytes":92459,"sha256":"c568e0fa0578cd203617f426179c0ee6d1d0df7971f7f2ff87e10b64834c570e","git_blob_sha":"02dbc2547ed57f2da7644bef766731ab02e9499d"}
  source_report_raw=read(ROOT/"actual-source-bridge-v1/REPORT.json",source_report_pin)
  source_report=document(source_report_raw)
  need(source_report["status"]=="PASS_COMPLETE_CURRENT4483_ORIGINAL_ADJOINT_SOURCE_BINDING_ONLY"
       and source_report["Core_models_started"]is False and source_report["Core_grant"]is False
       and source_report["full_SOURCE_admission"]is None,
       "original source-only preparation remains a distinct historical observation")
  for name,key in(("CURRENT4483_ADJOINT_MODEL_BASE.hepta","runtime_raw"),("CURRENT4483_ADJOINT_SPEC.json","spec_raw")):
   row=source_report["outputs"][name]
   need(read(row["path"],row,row)==context[key],"freshly reconstructed complete model input equals whole prepared entity")
  model_started=time.monotonic();model_cpu=time.process_time()
  AM=module(context["model_raw"],"_actual_original_adjoint_finite_component",SUPPORT/"controls/ADJOINT_MODEL.original.py")
  actual=AM.verify(context["runtime_raw"],context["spec_raw"],context["vm_raw"])
  model_elapsed=time.monotonic()-model_started;model_cpu_elapsed=time.process_time()-model_cpu
  need(actual["status"]=="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"
       and actual["total_controls"]==1115 and actual["legacy_complete_trace_matches"]==745
       and len(actual["mutants"])==5 and all(x["detected"]is True for x in actual["mutants"]),
       "the original complete1115/745/5 model actually returned")
  actual_raw=enc(actual)
  # This is the result returned by the unchanged original verifier above.
  # No record is synthesized from a stored result before normalization.
  checked=P.verify_current4483(actual,context)
  need(checked["status"]=="PASS_CURRENT4483_ORIGINAL_ADJOINT_COMPLETE_MODEL_RELATION_ONLY"
       and checked["Core_grant"]is False and checked["full_SOURCE_admission"]is None,
       "complete original147/e09/historical chain gives no SOURCE permission")
  refusals=checked["complete_relation_refusals"]
  need(len(refusals["original17_controls"]["controls"])==17
       and len(refusals["current14_controls"])==14
       and all(x["rejected"]is True for x in refusals["original17_controls"]["controls"])
       and all(x["rejected"]is True for x in refusals["current14_controls"]),
       "all seventeen unchanged and fourteen new actual-result refusals ran")
  proof=dict(schema="heptatorch.current4483.original-adjoint.actual-finite-functional-component.v1",
    status="PASS_ACTUAL_ORIGINAL1115_745_5_AND_COMPLETE147_E09_HISTORICAL_RESULT_CHAIN",
    actual_direct_original_model_result=actual,
    complete_source_preparation=context["proof"],
    complete_model_base_and_semantic_source_relation=context["source_relation"],
    complete_actual_result_relation=checked,original_request=request,
    logical_role_map={name:str(path)for name,path in locations.items()},
    original29484_contract_prefix_unchanged=True,original_model_and_VM_bytes_unchanged=True,
    actual_current1115_745_5_model_executed=True,
    actual_result_normalizer_and_original17_plus_new14_result_refusals_executed=True,
    independent_functional_component=True,Core_supervisor_started=False,Core_grant=False,
    Linux_aggregate_qualification=False,same_UID_user_bus_qualification=False,
    native_executed=False,Torch_executed=False,full_SOURCE_admission=None)
  proof_raw=enc(proof);packed=zlib.compress(proof_raw,9);d=zlib.decompressobj()
  decoded=d.decompress(packed,len(proof_raw)+1)
  need(len(proof_raw)<=134217728 and d.eof and not d.unused_data and not d.unconsumed_tail
       and d.flush()==b""and decoded==proof_raw,"complete actual component proof within unchanged128MiB decoded cap")
  made={"COMPLETE_ACTUAL_ADJOINT_MODEL_RESULT.json":put("COMPLETE_ACTUAL_ADJOINT_MODEL_RESULT.json",actual_raw),
    "COMPLETE_ADJOINT_FUNCTIONAL_COMPONENT.json.zlib":dict(
       compressed=put("COMPLETE_ADJOINT_FUNCTIONAL_COMPONENT.json.zlib",packed),decoded=pin(proof_raw))}
  for path,row in list(INITIAL.items()):
   body,after=whole(path,row);need(after==row,"every complete input entity unchanged through actual model and all result checks")
  actual_elapsed=time.monotonic()-started;actual_cpu=time.process_time()-cpu
  need(actual_elapsed<90 and actual_cpu<60 and resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024<=2147483648,
       "actual finite component wall/CPU/high-water RSS within requested original component values")
  report=dict(schema="heptatorch.current4483.original-adjoint-actual-finite-component.v1",
    status=proof["status"],input_restoration_report=pin(report_raw),source_preparation_report=pin(source_report_raw),
    controller=pin(p_raw),actual_driver=pin(Path(__file__).read_bytes()),
    original_prefix=pin(old_raw),original_model=P.MODEL,original_VM=P.VM,
    complete_original_logical_request=request,complete_original_logical_reads=logical_reads,
    complete_physical_reads=READS,distinct_physical_inputs=len(INITIAL),outputs=made,
    original_reference_population=4470,current_source_population=4483,
    original_primitive_count=len(context["proof"]["complete11_original_synthetic_cutpoints"]),
    actual_loop_closure_count=len(context["proof"]["complete_transitive_loop_closure"]),
    scalar_callee_closure_count=len(context["proof"]["complete_original_scalar_callee_closure"]),
    changes_outside_original_model_closure=len(context["proof"]["complete_changes_outside_original_model_closure"]),
    actual_model_controls=1115,actual_complete_legacy_traces=745,actual_model_mutants=5,
    actual_original_result_refusals=17,actual_current_result_refusals=14,
    actual_model_elapsed_seconds=model_elapsed,actual_model_CPU_seconds=model_cpu_elapsed,
    requested_component_budget=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648),
    observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),
    observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
    actual_original_SOURCE_budget=dict(inner_seconds=180,outer_seconds=420,memory_bytes=2147483648),
    actual_finite_functional_component_executed=True,actual_original_model_returned=True,
    complete_actual_result_compared_to_original147_e09_historical=True,
    resource_values_within_requested_component_bounds=True,
    set_getrlimit_not_claimed_as_enforcement_proof=True,
    Linux_aggregate_qualification=False,same_UID_user_bus_qualification=False,
    Core_supervisor_started=False,Core_grant=False,full_SOURCE_admission=None,
    native_executed=False,Torch_executed=False)
 except BaseException as e:
  report=dict(schema="heptatorch.current4483.original-adjoint-source-binding-actual.v1",
    status="FAILED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),
    complete_physical_reads=READS,Core_models_started=False,Core_grant=False,
    full_SOURCE_admission=None,native_executed=False)
  raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
    maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  p=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=p)))
if __name__=="__main__":main()
