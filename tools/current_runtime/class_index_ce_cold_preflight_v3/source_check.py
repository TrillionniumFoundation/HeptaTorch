"""Verify complete cold/resource derivatives and all original resource boundaries."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete source")
    b=p.read_bytes();c=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source");return b
def module(p,n):
    spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked source preflight")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--repository",type=Path,required=True);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    root=a.repository;here=Path(__file__).resolve().parent
    lockraw=read(here/"package-lock.json");lock=json.loads(lockraw)
    inputs={str(here/"package-lock.json"):pin(lockraw)}
    for rel,want in lock["files"].items():
        q=Path(rel);need(not q.is_absolute() and ".." not in q.parts,"safe exact input path")
        b=read(root/q);need(pin(b)==want,"entire frozen source "+rel);inputs[str(root/q)]=pin(b)
        if q.suffix==".py":ast.parse(b)
    need(len(lock["files"])==25,"whole cold resource and preflight source population")
    cold=root/"tools/current_runtime/class_index_ce_cold_v3"
    wrap=root/"tools/current_runtime/class_index_ce_resource_cold_v3"
    B=module(here/"basis-source-checker-triple3410.py","whole_original_source_inverse_checker")
    for directory in (cold,wrap):
        source_lock=json.loads(read(directory/"inputs-lock.json"))
        need(set(source_lock["files"])|{"inputs-lock.json"}=={p.name for p in directory.iterdir()},"entire execution source directory")
        for n,want in source_lock["files"].items():need(pin(read(directory/n))==want,"whole inner source lock")
    B.inverse(read(cold/"basis-run-triple3410.py"),read(cold/"run.py"),json.loads(read(cold/"controller-inverse.json")))
    B.inverse(read(cold/"basis-run-portable-double.py"),read(cold/"basis-run-triple3410.py"),json.loads(read(cold/"basis-controller-inverse-triple3410.json")))
    B.inverse(read(wrap/"basis-run-triple3410-resource.py"),read(wrap/"run.py"),json.loads(read(wrap/"wrapper-inverse.json")))
    B.inverse(read(wrap/"basis-bootstrap-triple3410.py"),read(wrap/"basis-run-triple3410-resource.py"),json.loads(read(wrap/"basis-wrapper-inverse-triple3410.json")))
    B.inverse(read(cold/"basis-class-index-admission-v2.py"),read(cold/"class_index_admission.py"),json.loads(read(cold/"class-admission-inverse-v3.json")))
    def bodies(raw):
        s=raw.decode();return {n.name:ast.get_source_segment(s,n) for n in ast.walk(ast.parse(s)) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    old,new=bodies(read(cold/"basis-run-triple3410.py")),bodies(read(cold/"run.py"))
    protected=("need","pin","read","save","inventory","phase")
    need(all(old[n]==new[n] for n in protected),"all original physical read inventory and full phase process gates unchanged")
    oldw,neww=bodies(read(wrap/"basis-run-triple3410-resource.py")),bodies(read(wrap/"run.py"))
    need(oldw==neww,"all whole resource helper function bodies unchanged")
    def assigned(raw,name):
        for n in ast.parse(raw).body:
            if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets):return ast.literal_eval(n.value)
        raise ValueError("missing exact literal "+name)
    limits=assigned(read(wrap/"run.py"),"RESOURCE_LIMITS");oldlimits=assigned(read(wrap/"basis-run-triple3410-resource.py"),"RESOURCE_LIMITS")
    adjusted=dict(limits);adjusted["schema"]=oldlimits["schema"];need(adjusted==oldlimits,"all original numeric resource limits")
    need(pin(read(wrap/"resource.py"))==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"),"entire original resource implementation")
    need(pin(read(wrap/"current_runtime_process.py"))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire original process supervisor")
    res=module(wrap/"resource.py","actual_original_resource_boundaries");controls=[]
    for startup in (False,True):
        base=dict(disk_free_bytes=limits["startup_disk_bytes" if startup else "disk_reserve_bytes"],memory_available_bytes=limits["startup_memory_bytes" if startup else "memory_reserve_bytes"],group_logical_bytes=limits["stop_before_group_bytes"]-1,group_allocated_bytes=0)
        need(res.violation(base,limits,startup=startup) is None,"exact original admitted resource boundary")
        for field,expected in (("disk_free_bytes","HOSTED_DISK_RESERVE"),("memory_available_bytes","HOSTED_MEMORY_RESERVE"),("group_logical_bytes","HOSTED_GROUP_OUTPUT_BOUND"),("group_allocated_bytes","HOSTED_GROUP_OUTPUT_BOUND")):
            bad=dict(base);bad[field]=limits["stop_before_group_bytes"] if field.startswith("group_") else bad[field]-1
            need(res.violation(bad,limits,startup=startup)==expected,"actual original resource predicate rejects")
            controls.append(dict(startup=startup,field=field,status="PASS_EXPECTED_REJECTION",reason=expected))
    raw=read(wrap/"run.py");damaged=raw.replace(b"t['stdout_EOF']",b"True",1);need(damaged!=raw,"actual source process gate present")
    try:B.inverse(read(wrap/"basis-run-triple3410-resource.py"),damaged,json.loads(read(wrap/"wrapper-inverse.json")))
    except ValueError:controls.append(dict(field="complete_actual_stdout_EOF_gate_removed",status="PASS_EXPECTED_REJECTION"))
    else:raise ValueError("removed original EOF predicate accepted")
    need(len(controls)==9 and all(pin(read(p))==want for p,want in inputs.items()),"all original controls and full input reread")
    report=dict(schema="heptatorch.class-index-ce.cold-source-preflight.v1",status="PASS_COMPLETE_COLD_SOURCE_AND_RESOURCE_BOUNDARIES",inputs=inputs,whole_file_inverses=5,protected_original_functions=list(protected),resource_limits=limits,corruption_controls=controls,native_compilation_executed=False,Torch_executed=False,numerically_qualified=False)
    with a.report.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=report["status"],inputs=len(inputs),negative_controls=len(controls))),flush=True)
if __name__=="__main__":main()
