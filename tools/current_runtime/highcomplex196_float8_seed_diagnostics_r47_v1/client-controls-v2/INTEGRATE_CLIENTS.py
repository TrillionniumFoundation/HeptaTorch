#!/usr/bin/env python3
"""Create a distinct-client-only complete110 candidate and rerun the original structure guards.
All82 source files, all64 HIA units, 4461 functions, original14 limits and the
known native bytes remain unchanged. This controller runs no compiler/native/
Torch/numerical model and grants no new native196/257/Owner/SOURCE result.
"""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(180,180))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(180)
WATCH={}
def need(ok,label):
    if not ok:raise AssertionError(label)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
    p=Path(e["path"]);a=p.lstat()
    need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"regular source "+str(p))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb")as f:b=f.read();z=os.fstat(f.fileno())
    c=p.lstat()
    need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable source "+str(p))
    need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete pin "+str(p))
    WATCH[str(p)]=dict(e);return b
def put(p,x):
    b=x if isinstance(x,bytes)else enc(x)
    need(not any(x.is_symlink()for x in(p,*p.parents)),"output symlinks")
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"whole output readback")
    return dict(path=str(p),**pin(b))
def module(name,raw,path):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec"),m.__dict__)
    return m
def audit(event,args):
    if event in("subprocess.Popen","os.system","os.posix_spawn","os.exec","socket.connect","socket.__new__"):
        raise RuntimeError("structure-only controller denies subprocess/network execution")
sys.addaudithook(audit)
q=json.loads(sys.stdin.buffer.read());start=time.monotonic()
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.json",q)
phase="complete parent inputs"
try:
    controller=read(q["controller"]);ast.parse(controller)
    old_controller=read(q["original_structure_controller"])
    G=module("original_combined47_structure",old_controller,q["original_structure_controller"]["path"])
    original=json.loads(read(q["source_index"]))
    need(q["source_index"]["sha256"]=="45e70aa7b1cf695c61a01e69e3c50ca9c5f86e28cdce843c8eb929435699cf1f","fixed combined47 endpoint")
    parent_report=json.loads(read(q["parent_structure_report"]))
    need(parent_report["source_index"]==q["source_index"]and parent_report["all110_input_output_readback"]is True
         and parent_report["all64_units"]==64 and parent_report["original14limits"]==original["limits"],"actual parent structure binding")
    unit=json.loads(read(q["unit_report"]))
    uq=json.loads(read(q["unit_request"]))
    need(unit["status"]=="PASS_CLIENT_DIAGNOSTIC_CONTROLS_ONLY"and unit["all_inputs_unchanged"]is True
         and unit["source_index"]==q["source_index"]and unit["patch_spec"]==q["patch_spec"]
         and uq["source_index"]==q["source_index"]and uq["patch_spec"]==q["patch_spec"],"actual client controls binding")
    need(len(unit["original_four_recorded_input_controls"])==20 and len(unit["all_dtype_flag_domain_controls"])==1088
         and len(unit["negative_controls"])==72 and len(unit["fallback_and_precedence_controls"])==32,"all actual client control populations")
    need(all(unit[k]is False for k in("native_execution","Torch_execution","compiler_execution","numerical_execution")),"control scope")
    for e in unit["input_pins"].values():read(e)
    starts,status,streams=[json.loads(read(x))for x in q["unit_execution_receipts"]]
    job=starts["job"]["id"]
    need(starts["reused"]is False and starts["launch"]["ok"]is True and job==status["job_id"]==streams["job_id"],"actual unit process")
    need(status["state"]=="succeeded"and status["exit_code"]==0 and not status["timed_out"]
         and status["output_complete"]and status["output_durable"],"unit terminal success")
    for name in("stdout","stderr"):
        st=streams[name]
        need(st["offset"]==0 and st["eof"]and st["next_offset"]==st["size"]and bytes.fromhex(st["bytes_hex"])==st["text"].encode(),"unit complete stream")
    need(streams["stderr"]["size"]==0 and json.loads(streams["stdout"]["text"])["report"]==q["unit_report"],"actual unit report output")
    spec=json.loads(read(q["patch_spec"]));read(spec["scope"])
    need(spec["source_index"]==q["source_index"]and len(spec["changes"])==2 and spec["HIA_changed"]is False,"exact client-only patch scope")
    groups={}
    for group,(_,count)in G.GROUPS.items():
        need(len(original[group])==count,"whole original group population")
        groups[group]={name:read(row)for name,row in original[group].items()}
    need(sum(map(len,groups.values()))==110,"complete110 input")
    newgroups={g:dict(rows)for g,rows in groups.items()}
    inverses={};changes=[]
    for change in spec["changes"]:
        group,name=change["group"],change["name"]
        need(group in("canonical_client14","client14")and name=="heptatorch/_tensor.py","only selected tensor clients")
        need(original[group][name]==change["before"],"distinct client original identity")
        before=groups[group][name];after=read(change["after"]);inv=json.loads(read(change["whole_inverse"]))
        need(before==inv["before_utf8"].encode()and after==inv["after_utf8"].encode()
             and inv["edits"]==change["edits"]and len(inv["edits"])==3,"complete distinct client inverse")
        current=before
        for edit in inv["edits"]:
            a,b=edit["before_utf8"].encode(),edit["after_utf8"].encode()
            need(current.count(a)==1,"unique precise edit");current=current.replace(a,b)
        need(current==after,"complete forward client")
        for edit in reversed(inv["edits"]):
            a,b=edit["before_utf8"].encode(),edit["after_utf8"].encode()
            need(current.count(b)==1,"unique precise reverse");current=current.replace(b,a)
        need(current==before,"complete reverse client")
        current=before
        for fn in inv["whole_functions"]:
            a,b=fn["before_utf8"].encode(),fn["after_utf8"].encode()
            need(pin(a)==fn["before_pin"]and pin(b)==fn["after_pin"]and current.count(a)==1,"complete function identity")
            current=current.replace(a,b)
        need(current==after and len(inv["whole_functions"])==2,"only two complete functions")
        for fn in reversed(inv["whole_functions"]):
            a,b=fn["before_utf8"].encode(),fn["after_utf8"].encode()
            need(current.count(b)==1,"whole function reverse unique");current=current.replace(b,a)
        need(current==before,"whole function reverse")
        newgroups[group][name]=after
        inverses[group+"/"+name]=change["whole_inverse"]
        changes.append(dict(group=group,name=name,before=pin(before),after=pin(after),delta_bytes=len(after)-len(before)))
    need(len(changes)==2 and {(x["group"],x["name"])for x in changes}=={("client14","heptatorch/_tensor.py"),("canonical_client14","heptatorch/_tensor.py")},"two distinct selected changes")
    need(newgroups["source82"]==groups["source82"],"all82 HIA/compiler/historical clients byte unchanged")
    for group in("client14","canonical_client14"):
        need({n for n in groups[group]if groups[group][n]!=newgroups[group][n]}=={"heptatorch/_tensor.py"},"other13 clients unchanged")
    old_native=read(q["known_native"])
    need(len(old_native)==16769024 and len(old_native)<=original["limits"]["image_bytes"],"actual old native identity and original16MiB limit")
    phase="complete110 fresh assembly"
    index=dict(original)
    index.update(schema="r47.combined47.float8-seed-diagnostic-distinct-clients.index.v1",parent_index=q["source_index"],
        client_diagnostic_patch=q["patch_spec"],client_diagnostic_controls=q["unit_report"],
        compiler=None,native=None,actual_cold=None,actual_model=None,actual_native=None,actual_source=False,actual_stack=None,
        actual_image_bytes=None,actual_structure=True,full_SOURCE_admission=None,highcomplex196_qualification=None,highrank_C32_qualification=None,
        warning_scope="Complete110 client-only candidate with fresh original structure guards and client fixture controls; no new native196/257, cold, Owner or SOURCE qualification.")
    binding=[]
    for group,(directory,count)in G.GROUPS.items():
        index[group]={}
        for name,raw in newgroups[group].items():
            need(not Path(name).is_absolute()and".."not in Path(name).parts,"safe member")
            row=put(O/"candidate"/directory/name,raw);index[group][name]=row
            if name.endswith(".py"):ast.parse(raw,filename=row["path"]);compile(raw,row["path"],"exec")
            equal=raw==groups[group][name]
            binding.append(dict(group=group,name=name,before=original[group][name],after=row,whole_bytes_equal=equal,
                                complete_inverse=None if equal else inverses[group+"/"+name]))
    need(len(binding)==110 and sum(x["whole_bytes_equal"]for x in binding)==108,"complete110 exact2 changed108 unchanged")

    phase="original complete64/14 structure guards"
    B=module("unchanged_original_builder",groups["source82"]["tools/current_runtime/build.py"],original["source82"]["tools/current_runtime/build.py"]["path"])
    need(B.LIMITS==original["limits"]and len(B.LIMITS)==14,"original14 limits unchanged")
    manifest=json.loads(newgroups["source82"][G.PREFIX+"manifest.json"])
    by_path={x["path"]:x for x in index["source82"].values()}
    def bound(path,sha):
        row=by_path[str(path)];need(row["sha256"]==sha,"manifest/index exact bound")
        return read(row)
    runtime,units,summary=B.check_sources(manifest,O/"candidate"/"source82"/G.PREFIX,bound)
    parsed=B.parse_source(runtime)
    need(len(units)==64 and summary["complete_core_bodies_matched"]==4461
         and all(parsed[k]==original[k]for k in("functions","blocks","instructions")),"unchanged original aggregate and64 units")
    external=sum(sum(t.decode()in unit["imports"]for t in B.CALL.findall(body))for _,_,unit in units for body in unit["definitions"].values())
    need(external==original["external_calls"]==26485,"all64 original imported calls unchanged")
    guards={}
    for name,(size,sha)in G.GUARD_PINS.items():
        guards[name]=read(dict(path=str(Path(q["guard_root"])/name),bytes=size,sha256=sha))
    SG=module("original_ssa_capacity",guards["NATIVE_SSA_CAPACITY_GUARD.py"],"NATIVE_SSA_CAPACITY_GUARD.py")
    DU=module("original_unique_declarations",guards["SSA_DECLARATION_UNIQUENESS.py"],"SSA_DECLARATION_UNIQUENESS.py")
    CFG=module("original_complete_cfg",guards["CFG_EQUIVALENCE.py"],"CFG_EQUIVALENCE.py")
    negative_decl=DU.negative_controls()
    negative_cfg=CFG.negative_controls(json.loads(guards["SPEC.original.json"]))
    ssa=SG.verify(B,runtime,units,guards["SSA_CHECK.original.py"],guards["SSA_PROFILE.json"])
    declarations=DU.scan(B,runtime,units)
    cfg=CFG.all_cfg(B,runtime,units)
    need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047,"original SSA capacity")
    need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all declarations")
    need(cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY","all native CFGs")
    need(all(x["aggregate_functions"]==parsed["functions"]and x["unit_function_instances"]==sum(u["functions"]for _,_,u in units)for x in(ssa,declarations,cfg)),"all original function populations")
    proof_raw=enc(dict(ssa=ssa,declarations=declarations,cfg=cfg,negative_declarations=negative_decl,negative_cfg=negative_cfg))
    proof=put(O/"COMPLETE_ORIGINAL_STRUCTURE_PROOF.json.zlib",zlib.compress(proof_raw,1))
    need(zlib.decompress(Path(proof["path"]).read_bytes())==proof_raw,"whole structural proof decoded readback")
    phase="all110 final byte readback"
    for group in G.GROUPS:
        for name,row in original[group].items():
            need(read(row)==groups[group][name],"whole parent final readback")
            need(read(index[group][name])==newgroups[group][name],"whole new final readback")
    for entry in list(WATCH.values()):read(entry)
    bp=put(O/"COMPLETE110_BINDING.json",dict(schema="r47.combined47.float8-seed-diagnostic-complete110-binding.v1",
        parent_index=q["source_index"],members=binding,changed_members=changes,unchanged_members=108,
        all110_inputs_and_outputs_fully_read=True,all82_source_bytes_equal=True,all64_native_unit_bytes_equal=True,
        all28_client_members_bound=True,unchanged_selected_group_clients=26,
        source82_historical_tensor_unchanged=True,whole_changed_client_inverses=inverses,
        original14limits=B.LIMITS,aggregate_counts={k:parsed[k]for k in("functions","blocks","instructions")}))
    equivalence=put(O/"SOURCE_BYTE_EQUIVALENCE.json",dict(schema="r47.combined47.float8-seed-diagnostic-source82-native-equality.v1",
        source82_before={name:original["source82"][name]for name in original["source82"]},
        source82_after=index["source82"],all82_bytes_equal=True,all64_units_and_imports_equal=True,
        known_actual_native=q["known_native"],known_actual_native_fully_read=True,known_native_image_bytes=len(old_native),
        original_image_limit=B.LIMITS["image_bytes"],remaining_image_bytes=B.LIMITS["image_bytes"]-len(old_native),
        new_native=None,new_cold=None,new_SOURCE_admission=None,
        scope="Source82 and known actual image identity only. Current client/native/cold execution binding remains unassigned."))
    target=put(O/"STATIC_SOURCE_INDEX.json",index)
    report=dict(schema="r47.combined47.float8-seed-diagnostic-complete110-original64-14-structure.v1",
        status="PASS_FLOAT8_SEED_DIAGNOSTIC_COMPLETE110_ORIGINAL64_14_STRUCTURE_ONLY",
        source_index=target,parent_index=q["source_index"],parent_structure_report=q["parent_structure_report"],
        patch_spec=q["patch_spec"],client_controls=q["unit_report"],client_control_receipts=q["unit_execution_receipts"],
        summary=summary,counts={k:parsed[k]for k in("functions","blocks","instructions")},
        limits=B.LIMITS,original14limits=B.LIMITS,all64_units=64,
        changed_members=changes,unchanged_members=108,all28_clients_unchanged=False,
        selected_client_changes=sorted(inverses),unchanged_selected_group_clients=26,
        source82_historical_tensor_client_unchanged=True,source82_historical_rankn_client_unchanged=True,
        changed_native_functions=[],changed_physical_owners=[],owner_import_changes={},
        source_deltas=dict(assignments=0,blocks=0,runtime_text_bytes=0),native_bytes_changed=False,
        structure_proof=dict(compressed=proof,decoded=pin(proof_raw)),complete110_binding=bp,source_byte_equivalence=equivalence,
        whole_client_inverse_checked=True,all110_input_output_readback=True,all82_source_bytes_unchanged=True,
        maximum_ssa_slot=ssa["maximum_highest_slot"],unit_function_instances=sum(u["functions"]for _,_,u in units),
        external_calls_before=external,external_calls_after=external,
        known_previous_native=q["known_native"],known_previous_native_fully_read=True,
        actual_image_bytes=None,actual_stack=None,actual_cold=None,actual_native=None,Owner=None,original196=None,original257=None,
        semantic_models_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_gate_executed=False,
        full_SOURCE_admission=None,all_inputs_unchanged=True,input_pins=WATCH,elapsed_seconds=time.monotonic()-start)
    rp=put(O/"REPORT.json",report)
    put(O/"CONTROLLER.py",controller)
    hp=put(O/"HANDOFF.json",dict(status=report["status"],source_index=target,report=rp,parent_index=q["source_index"],
        assembly=str(O/"candidate"),complete110_binding=bp,source_byte_equivalence=equivalence,
        structure_proof=report["structure_proof"],all82_source_bytes_unchanged=True,all64_units=64,original14limits=B.LIMITS,
        compiler_executed=False,native_executed=False,full_SOURCE_admission=None))
    print(json.dumps(dict(status=report["status"],source_index=target,report=rp,handoff=hp,
        changed_members=2,unchanged_members=108,maximum_ssa_slot=report["maximum_ssa_slot"],elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
except BaseException as e:
    put(O/"FAILURE.json",dict(phase=phase,type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),inputs=WATCH))
    raise
