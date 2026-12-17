import ast,hashlib,importlib.util,inspect,json,os,re,sys
from pathlib import Path
cfg=json.loads(sys.stdin.buffer.read())
prior=cfg["prior_unknown_stage"]
fence=prior["fence"]
if not (fence["future_original_launch_fenced"] and fence["historical_execution_outcome"]=="unknown"
        and fence["job_id"]=="1a282cb0556-774e-bc6"
        and fence["request_digest"]=="1314a14d1858f066aa54a2d897374683c31b4e0dbbc711ab31aae1146e895729"):
    raise ValueError("whole exact unknown original stage fence")
matches=[];unreadable=[];races=0;scanned=0
old_bytes=prior["original_producer"].encode()
for path in sorted(Path("/proc").iterdir()):
    if not path.name.isdigit() or int(path.name)==os.getpid():continue
    try:
        if path.stat().st_uid!=os.getuid():continue
        raw=(path/"cmdline").read_bytes();scanned+=1
        if old_bytes in raw.split(bytes([0])):matches.append(int(path.name))
    except FileNotFoundError:races+=1
    except PermissionError:unreadable.append(int(path.name))
current=dict(original_output_exists=Path("/data/heptatorch-native-retainedview2748-normal160-execution-v1").exists(),
    exact_original_processes=matches,unreadable_same_uid=unreadable,
    same_uid_cmdlines_read=scanned,vanished_processes=races,
    historical_original_outcome="unknown",original_request_restarted=False)
if current["original_output_exists"] or matches or unreadable:
    raise ValueError(("original stage is not currently known quiescent",current))
cfg["current_original_observation"]=current
root=Path("/data/heptatorch-native-retainedview2748-normal160-execution-v2")
root.mkdir(exist_ok=False)
(root/"input.json").write_text(json.dumps(cfg,sort_keys=True,indent=2)+"\n")
repo=root/"repository";source=repo/"tests/typed_retained_view160_v1"
source.mkdir(parents=True)
for row in cfg["files"]:
    name=row["name"]
    if "/" in name or name in ("",".",".."):raise ValueError("canonical source filename")
    raw=row["content"].encode()
    if len(raw)!=row["bytes"] or hashlib.sha256(raw).hexdigest()!=row["sha256"]:raise ValueError("whole frozen160 source")
    (source/name).write_bytes(raw)
    if name.endswith(".py"):compile(ast.parse(raw,filename=str(source/name)),str(source/name),"exec")
fixed_old=Path("/data/heptatorch-native2743-normal144-execution-v2/repository/tests/fixed_torch_ci_v2")
raw=(fixed_old/"common.py").read_bytes()
if len(raw)!=4977 or hashlib.sha256(raw).hexdigest()!="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471":raise ValueError("whole original common")
spec=importlib.util.spec_from_file_location("normal160_stage_common",fixed_old/"common.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
fixed_inputs=C.source_manifest(fixed_old,"39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46")
fixed=repo/"tests/fixed_torch_ci_v2";fixed.mkdir()
for path,identity in fixed_inputs.items():
    path=Path(path);raw=C.read(path,C.simple(identity));target=fixed/path.name
    target.write_bytes(raw);os.chmod(target,identity["mode"])
    C.need(C.simple(C.identity(target))==C.simple(identity) and C.identity(target)["mode"]==identity["mode"],"whole exact original11 source copied with mode")
C.source_manifest(fixed,"39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46")
source_inputs=C.source_manifest(source,cfg["source_manifest_sha256"])
old_repo=Path("/data/heptatorch-root26f138-r33-native2743/repository")
relative="reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json"
raw=C.read(old_repo/relative,dict(bytes=1575659,sha256="54fbc1266dd95c7655c8023640c6e8505ac1420805717b64f51c47ca0322d416"))
index=json.loads(raw);index_path=repo/relative;index_path.parent.mkdir(parents=True);index_path.write_bytes(raw)
process=C.module(fixed/"basis-process.py","normal160_stage_original_process",dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"))
command=["/usr/bin/python3","-I","-S","-B",str(source/"verify-source.py"),"--source-manifest-sha256",cfg["source_manifest_sha256"],"--output",str(root/"source-check.json")]
directory=root/"source-check-process";directory.mkdir()
inspect.signature(process.execute).bind(command,directory,180,cwd=root,mirror_stderr=True)
C.save(directory/"request-intent.json",dict(argv=command,cwd=str(root),timeout_seconds=180))
receipt=process.execute(command,directory,180,cwd=root,mirror_stderr=True)
C.need(C.complete_receipt(receipt,command),"actual original source checker exit0 bothEOF")
def git_pin(raw):return dict(**C.bytes_pin(raw),blob=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest())
extra={}
for current,basis,proof_name in [
    ("verify-source.py","basis-direct96-verify-source.py","verify-source-inverse.json"),
    ("capture-bound-inputs.py","basis-capture-bound-inputs.py","capture-bound-inverse.json")]:
    current_raw=C.read(source/current);basis_raw=C.read(source/basis);proof=json.loads(C.read(source/proof_name))
    C.need(git_pin(current_raw)==proof["derived"] and git_pin(basis_raw)==proof["original"],"complete extra producer identities")
    forward=basis_raw.decode()
    for edit in proof["edits"]:
        C.need(forward.count(edit["before"])==edit["count"],"complete extra forward count")
        forward=forward.replace(edit["before"],edit["after"])
    C.need(forward.encode()==current_raw,"complete extra source forward")
    reverse=current_raw.decode()
    for edit in reversed(proof["edits"]):
        C.need(reverse.count(edit["after"])==edit["count"],"complete extra inverse count")
        reverse=reverse.replace(edit["after"],edit["before"])
    C.need(reverse.encode()==basis_raw,"complete extra source inverse")
    extra[current]=dict(original=git_pin(basis_raw),derived=git_pin(current_raw),whole_inverse=True)
original="/data/heptatorch-26f138-typed-clone4-reference-v1/source/tests/typed_clone_lifecycle_v1/cases.py"
logical=index["frozen_root"]+original
actual_original=Path("/data/heptatorch-root26f138-r33-native2743/normal4-basis-restored/tree")/logical.lstrip("/")
expected=index["files"][logical]
original_identity=C.identity(actual_original)
C.need(C.simple(original_identity)=={k:expected[k] for k in ("bytes","sha256")} and original_identity["mode"]==expected["mode"],"whole actual source and mode from unchanged complete original index")
basis=C.read(source/"basis-cases.py");basis_text=basis.decode()
C.need(basis_text.count(original)==1 and str(actual_original) not in basis_text,"exact original cases path-only substitution")
derived=basis_text.replace(original,str(actual_original))
C.need(derived.replace(str(actual_original),original).encode()==basis,"whole original cases source recovered")
generated=root/"generated-basis-cases.py";generated.write_text(derived)
original_cases=C.module(generated,"normal160_stage_original_cases")
cases=C.module(source/"cases.py","normal160_stage_new_cases")
population=cases.cases(original_cases);coverage=cases.coverage(population)
C.need(coverage["cases"]==160 and coverage["clone_calls"]==288 and coverage["view_retain_calls"]==320 and coverage["backward_calls"]==640 and coverage["held_view_gradients"]==304,"all declared literal160 population products")
C.save(root/"literal-population.json",population)
hia=Path("/data/heptatorch-native-retainedview2748-paired-v1/paired/composed/aggregate.hepta")
hia_identity=C.identity(hia)
C.need(C.simple(hia_identity)==dict(bytes=9091888,sha256="012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27"),"whole frozen2748 HIA only read")
text=C.read(hia,C.simple(hia_identity)).decode()
functions={match.group(1):match.group(0) for match in re.finditer(r"(?ms)^fn ([A-Za-z0-9_]+)\(.*?^end\n",text)}
C.need(len(functions)==2748,"whole frozen2748 function census")
selected={name:body for name,body in functions.items() if '"function":"typed_autograd217_backward"' in body}
command_selected={name:body for name,body in functions.items() if ("command" in name or "dispatch" in name) and ("typed_autograd217" in body or "217" in name)}
selected.update(command_selected)
C.need(selected,"actual whole current protocol217 callsite source located")
(root/"protocol217-functions.hepta").write_text("\n".join(selected[name] for name in sorted(selected)))
C.unchanged(source_inputs);C.unchanged(fixed_inputs)
C.need(C.identity(hia)==hia_identity and C.identity(actual_original)==original_identity,"original source inputs remain unchanged")
report=dict(status="PASS_RETAINED_VIEW160_COMPLETE_SOURCE_STAGE_ONLY",source_manifest_sha256=cfg["source_manifest_sha256"],
    source_check=json.loads(C.read(root/"source-check.json")),extra_whole_inverses=extra,
    source_files=len(source_inputs),source_inputs=source_inputs,fixed_source_inputs=fixed_inputs,
    index=C.identity(index_path),population=C.identity(root/"literal-population.json"),coverage=coverage,
    original_cases_source=original_identity,generated_cases_source=C.identity(generated),
    original_cases_path_only_inverse=dict(before=original,after=str(actual_original),count=1,whole_original_inverse=True),
    source_checker_receipt=receipt,protocol217_functions=list(sorted(selected)),
    protocol217_source=C.identity(root/"protocol217-functions.hepta"),whole_HIA=hia_identity,
    Torch_executed=False,native_executed=False,numerical_qualification=False,private_prefix_copied=False)
C.save(root/"stage-report.json",report)
print(json.dumps({key:report[key] for key in ("status","source_files","coverage","protocol217_functions","Torch_executed","native_executed")},sort_keys=True),flush=True)
