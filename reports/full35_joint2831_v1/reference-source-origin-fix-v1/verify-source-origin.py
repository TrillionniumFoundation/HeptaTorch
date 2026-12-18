#!/usr/bin/env python3
"""Read exact fixed Git originals; exercise the production reference-source function only."""
import ast, base64, hashlib, json, os, shutil, stat, subprocess, sys, time, traceback, types
from pathlib import Path

def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def write(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as handle:handle.write(raw)
    path.chmod(mode)
def save(path,value):
    write(path,(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
def module(path,name):
    value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value
def definitions(raw):
    tree=ast.parse(raw)
    return {node.name:ast.dump(node,include_attributes=False) for node in tree.body
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
root=Path(payload["root"])
need(root.is_absolute() and root.resolve()==root and not root.exists(),"new canonical source-only root")
root.mkdir()
write(root/"request-stdin.json",payload_raw)
for name,text in payload["files"].items():
    data=text.encode();need(pin(data)==payload["source_pins"][name],"frozen source "+name)
    write(root/name,data)
old=module(root/"basis-run.py","joint_reference_origin_basis")
new=module(root/"candidate-run.py","joint_reference_origin_candidate")
basis=(root/"basis-run.py").read_bytes();candidate_source=(root/"candidate-run.py").read_bytes()
proof=json.loads((root/"source-inverse.json").read_bytes())
recovered=candidate_source.decode()
for edit in reversed(proof["edits"]):
    need(recovered.count(edit["after"])==1,"unique complete inverse edit")
    recovered=recovered.replace(edit["after"],edit["before"])
need(recovered.encode()==basis,"whole35328-byte controller inverse")
a,b=definitions(basis),definitions(candidate_source)
need(set(a)==set(b),"all definitions preserved")
changed=[name for name in a if a[name]!=b[name]]
need(changed==["reference_source"],"only the source-origin function changed")
need(pin(basis)=={k:proof["basis"][k] for k in pin(basis)}
     and pin(candidate_source)==proof["candidate"],"both complete controller pins")
locked=json.loads((root/"inputs.json").read_bytes())
need(len(locked["files"])==71,"unchanged original71 driver lock")
gh=shutil.which("gh");need(gh is not None,"existing ordinary gh transport")
downloads=[];deadline=time.monotonic()+780
for index,row in enumerate(payload["original_inputs"]):
    directory=root/"read-only-original-downloads"/str(index);directory.mkdir(parents=True)
    argv=[gh,"api","repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+row["git_sha1"]]
    save(directory/"request.json",dict(argv=argv,timeout_seconds=120,credential_values_read_or_logged=False))
    need(deadline-time.monotonic()>1,"bounded source-control download budget")
    started=time.monotonic()
    process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    timed_out=False
    try:stdout,stderr=process.communicate(timeout=min(120,deadline-time.monotonic()))
    except subprocess.TimeoutExpired:
        timed_out=True;process.kill();stdout,stderr=process.communicate(timeout=10)
    write(directory/"stdout.json",stdout);write(directory/"stderr",stderr)
    receipt=dict(pid=process.pid,exit_code=process.returncode,timed_out=timed_out,
                 stdout_EOF=True,stderr_EOF=True,stdout=pin(stdout),stderr=pin(stderr),
                 elapsed_seconds=time.monotonic()-started)
    save(directory/"terminal.json",receipt)
    need(process.returncode==0 and not timed_out and not stderr,"ordinary fixed Git GET complete")
    response=json.loads(stdout)
    need(response["sha"]==row["git_sha1"] and response["encoding"]=="base64","whole original Git blob response")
    raw=base64.b64decode("".join(response["content"].split()),validate=True)
    need(response["size"]==len(raw) and pin(raw)=={k:row[k] for k in pin(raw)},"entire exact original file")
    path=root/"staged"/row["role"]/row["path"]
    write(path,raw,row["mode"])
    if row["role"]=="driver":
        wanted=locked["files"][row["path"]]
        need(all(row[k]==wanted[k] for k in ("bytes","sha256","git_sha1","mode")),"entire unchanged driver fixed lock")
    downloads.append(dict(original=row,restored_path=str(path),physical=new.physical(path),terminal=receipt))
save(root/"complete-original-input-restoration.json",downloads)
need(len(downloads)==8 and sum(r["original"]["role"]=="candidate" for r in downloads)==5,"five plus three original inputs")
CANDIDATE=tuple(r["path"] for r in payload["original_inputs"] if r["role"]=="candidate")
DRIVER=tuple(r["path"] for r in payload["original_inputs"] if r["role"]=="driver")
REQ="compatibility/pytorch-reference-requirements.txt"
def census(directory):
    return {str(path.relative_to(directory)):new.physical(path) for path in sorted(directory.rglob("*")) if path.is_file()}
staged_before={role:census(root/"staged"/role) for role in ("candidate","driver")}
results=[]
def setup(name):
    base=root/"cases"/name;base.mkdir(parents=True)
    repository=base/"driver";candidate=base/"candidate";output=base/"output"
    repository.mkdir();candidate.mkdir();output.mkdir()
    for row in payload["original_inputs"]:
        source=root/"staged"/row["role"]/row["path"]
        write(base/row["role"]/row["path"],source.read_bytes(),row["mode"])
    return repository,candidate,output,json.loads(json.dumps(locked)),new.Inputs()
def accepted(name,prebind=False):
    repository,candidate,output,lock,inputs=setup(name)
    source_before={str(p):new.physical(p) for r in (candidate,repository) for p in sorted(r.rglob("*")) if p.is_file()}
    need(not (candidate/REQ).exists(),"original actually absent candidate requirements remains absent")
    if prebind:
        for relative in DRIVER:inputs.bind(repository/relative,lock["files"][relative])
    destination=new.reference_source(repository,candidate,output,lock,inputs)
    need(destination==output/"reference-source","unchanged production return API")
    need(set(census(destination))==set(CANDIDATE+DRIVER),"all original eight destination subjects")
    for relative in CANDIDATE+DRIVER:
        origin=(candidate if relative in CANDIDATE else repository)/relative
        copy=destination/relative
        need(copy.read_bytes()==origin.read_bytes(),"entire original copied file")
        need(stat.S_IMODE(copy.stat().st_mode)==stat.S_IMODE(origin.stat().st_mode),"entire original mode")
        need((copy.stat().st_dev,copy.stat().st_ino)!=(origin.stat().st_dev,origin.stat().st_ino),
             "each output is a distinct ordinary inode")
    inputs.recheck()
    need({p:new.physical(Path(p)) for p in source_before}==source_before,"all actual staged sources remain physically unchanged")
    need(len(inputs.records)==8,"all eight inputs consumed")
    row=dict(name=name,accepted=True,source_population=8,candidate_population=5,driver_population=3,
             inputs=inputs.records,destination=census(destination),candidate_requirement_added=False)
    save(output/"control-result.json",row);results.append(row)
def rejected(name,mutate,old_version=False,post_copy_mutation=False):
    repository,candidate,output,lock,inputs=setup(name)
    mutate(repository,candidate,output,lock,inputs);error=None
    try:
        (old if old_version else new).reference_source(repository,candidate,output,lock,inputs)
        if post_copy_mutation:
            p=repository/REQ;raw=p.read_bytes();p.write_bytes(bytes([raw[0]^1])+raw[1:])
            inputs.recheck()
    except (ValueError,AssertionError,OSError,KeyError) as exc:
        error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
    need(error is not None,"required refusal "+name)
    row=dict(name=name,rejected=True,error=error);save(output/"control-result.json",row);results.append(row)
accepted("01-all-eight-real-original-files")
accepted("02-original-driver-requirements-prebound-by-source-inputs",True)
rejected("03-original-observed-missing-candidate-requirements",lambda *a:None,old_version=True)
rejected("04-driver-whole-byte-mutation",lambda r,c,o,l,i:(r/REQ).write_bytes((r/REQ).read_bytes()+b"x"))
rejected("05-driver-mode-mutation",lambda r,c,o,l,i:(r/REQ).chmod(0o600))
rejected("06-driver-Git-identity-mutation",lambda r,c,o,l,i:l["files"][REQ].update(git_sha1="0"*40))
def missing_with_decoy(r,c,o,l,i):
    write(c/REQ,(r/REQ).read_bytes());(r/REQ).unlink()
rejected("07-missing-driver-even-with-candidate-decoy",missing_with_decoy)
rejected("08-missing-original-driver-lock-record",lambda r,c,o,l,i:l["files"].pop(REQ))
def symlink(r,c,o,l,i):
    path=r/REQ;target=path.with_name("actual-requirements.txt");path.rename(target);path.symlink_to(target.name)
rejected("09-driver-symlink",symlink)
def hardlink(r,c,o,l,i):
    path=r/REQ;os.link(path,path.with_name("hardlink.txt"))
rejected("10-driver-hardlink",hardlink)
rejected("11-missing-candidate-whole-wheel-anchor",lambda r,c,o,l,i:(c/"compatibility/pytorch-official-wheel-members.json").unlink())
rejected("12-existing-destination",lambda r,c,o,l,i:(o/"reference-source").mkdir())
rejected("13-post-copy-driver-byte-mutation",lambda *a:None,post_copy_mutation=True)
need(len(results)==13 and sum(x.get("accepted")is True for x in results)==2
     and sum(x.get("rejected")is True for x in results)==11,"complete control population")
need({role:census(root/"staged"/role) for role in ("candidate","driver")}==staged_before,"all original staged bytes/physical identities preserved")
for name,text in payload["files"].items():
    need((root/name).read_bytes()==text.encode(),"all frozen source/control inputs unchanged")
bind_calls=[]
for node in ast.walk(ast.parse(candidate_source)):
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=="bind":
        bind_calls.append(dict(line=node.lineno,expression=ast.get_source_segment(candidate_source.decode(),node)))
save(root/"complete-bind-call-census.json",sorted(bind_calls,key=lambda r:r["line"]))
report=dict(schema="heptatorch.joint-reference-source-origin-controls.v2",
 status="PASS_TWO_ACTUAL_EIGHT_FILE_COPIES_AND_ELEVEN_REQUIRED_REJECTIONS",
 controller_basis=pin(basis),controller_candidate=pin(candidate_source),changed_definitions=changed,
 unchanged_definitions=sorted(set(a)-set(changed)),whole_original_controller_inverse=True,
 unchanged_driver_lock=pin((root/"inputs.json").read_bytes()),driver_lock_population=71,
 reconstructed_actual_original_input_count=8,synthetic_input_payloads=False,
 full_materialized3483_candidate_reconstructed=False,historical_physical_identity_transferred=False,
 original_inputs=downloads,all_original_staged_sources_unchanged=True,
 source_gate_reexecuted=False,original900second_outer_budget_unmodified=True,
 installed_python=False,Torch_executed=False,native_HIA_executed=False,
 numerical_qualification_claimed=False,results=results)
save(root/"report.json",report)
print(json.dumps({k:report[k] for k in ("status","changed_definitions","whole_original_controller_inverse",
 "driver_lock_population","reconstructed_actual_original_input_count","synthetic_input_payloads",
 "source_gate_reexecuted","installed_python","Torch_executed","native_HIA_executed",
 "numerical_qualification_claimed")},sort_keys=True),flush=True)
