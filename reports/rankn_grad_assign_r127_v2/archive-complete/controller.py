#!/usr/bin/env python3
"""Archive completed gradient-assignment originals with the unchanged physical archive program."""
from pathlib import Path
import hashlib,json,os,stat,sys

def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary single-link input: "+str(path))
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input: "+str(path))
    return raw
def save(path,value):
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated archive controller")
    os.umask(0o022)
    root=Path("/data/heptatorch-root-gradassign24-native-r127-v3")
    extra_roots=[
        Path("/data/heptatorch-root-gradassign24-native-r127-v1"),
        Path("/data/heptatorch-root-gradassign24-native-r127-v2"),
        Path("/data/heptatorch-root-rankn-gradassign3230-r127-v1"),
        Path("/data/heptatorch-root-rankn-gradassign3230-r127-v2"),
        Path("/data/heptatorch-root-gradassign24-fixed-r127-v1"),
        Path("/data/heptatorch-root-gradassign24-strict-r127-v1"),
    ]
    control=Path("/data/heptatorch-r127-gradassign24-complete-archive-controller-v1")
    output=Path("/data/HeptaTorch_RankN_GradAssignment24_Complete_r127_v1.zip")
    archive=Path("/data/heptatorch-root-unified3227-original48-r126-v2/observer48/archive.py")
    archive_raw=read(archive)
    need(pin(archive_raw)==dict(bytes=3880,sha256="555fde8fa7066697560a6ad98953d369d8be335e5b0447d5e563f6b07661b128"),"entire unchanged original physical archive program")
    for path in (output,output.with_suffix(".manifest.json"),output.with_suffix(".readback.json")):
        need(not path.exists(),"new archive and sidecar: "+str(path))
    for scope in (root,*extra_roots):
        need(scope.is_dir() and not scope.is_symlink(),"completed original scope: "+str(scope))
        need(control!=scope and scope not in control.parents,"controller outside every recursive raw scope")
    manifests={}
    expected={}
    origins={}
    def add_inputs(origin,items):
        need(isinstance(items,dict) and items,"nonempty original input mapping: "+origin)
        for path,wanted in items.items():
            need(isinstance(path,str) and path.startswith("/") and isinstance(wanted,dict),"absolute pinned ordinary file: "+origin)
            need(isinstance(wanted.get("bytes"),int) and wanted["bytes"]>=0 and isinstance(wanted.get("sha256"),str) and len(wanted["sha256"])==64,"complete input pin: "+path)
            identity={k:wanted[k] for k in ("bytes","sha256")}
            need(path not in expected or expected[path]==identity,"same declared identity across input manifests: "+path)
            expected[path]=identity;origins.setdefault(path,[]).append(origin)
    for pair in extra_roots[2:4]:
        path=pair/"inputs.json";raw=read(path);manifests[str(path)]=pin(raw)
        add_inputs(str(path),json.loads(raw))
    fixed_path=extra_roots[4]/"actual/report.json"
    fixed_raw=read(fixed_path);fixed=json.loads(fixed_raw);manifests[str(fixed_path)]=pin(fixed_raw)
    need(fixed["status"]=="PASS_COMPLETE_FIXED_TORCH24_GRAD_ASSIGNMENTS_AND_FULL_CUSTODY" and fixed["cases"]==24 and fixed["private_files"]==17467 and fixed["official_members"]==12567 and fixed["entire_before_after_custody_equal"] and fixed["all_inputs_unchanged"],"completed exact fixed24 suite")
    for field in ("inputs","fixed_sources"):add_inputs(str(fixed_path)+"#"+field,fixed[field])
    checked={}
    for path,wanted in sorted(expected.items()):
        actual=pin(read(path));need(actual==wanted,"whole declared external input unchanged: "+path);checked[path]=actual
    for path,wanted in manifests.items():need(pin(read(path))==wanted,"whole input manifest unchanged before capture")
    includes=sorted({*map(str,extra_roots),*expected,str(archive)})
    save(control/"include-plan.json",dict(schema="heptatorch.gradassign24.complete-original-archive-inputs.r127.v1",
        root=str(root),output=str(output),recursive_extra_roots=list(map(str,extra_roots)),includes=includes,
        original_archive=dict(path=str(archive),**pin(archive_raw)),input_manifests=manifests,
        declared_ordinary_inputs=checked,declared_input_origins=origins,
        business_application_rerun=False,runtime_qualification_transferred=False))
    includes.extend([str(control/"controller.py"),str(control/"request.json"),str(control/"include-plan.json")])
    argv=[str(archive),"--root",str(root)]
    for path in includes:argv.extend(["--include",path])
    argv.extend(["--output",str(output)])
    print(json.dumps(dict(phase="all_declared_input_files_verified",files=len(checked),manifests=len(manifests),original_archive=pin(archive_raw))),flush=True)
    original_argv=sys.argv
    try:
        sys.argv=argv
        namespace={"__name__":"unchanged_original_physical_archive","__file__":str(archive)}
        exec(compile(archive_raw,str(archive),"exec"),namespace)
        namespace["main"]()
    finally:sys.argv=original_argv
    need(read(archive)==archive_raw,"whole original archive program unchanged")
    for path,wanted in manifests.items():need(pin(read(path))==wanted,"whole original input manifests unchanged after capture")
    for path,wanted in checked.items():need(pin(read(path))==wanted,"whole declared inputs unchanged after capture")
    proof_path=output.with_suffix(".readback.json")
    proof_raw=read(proof_path);proof=json.loads(proof_raw)
    need(proof["status"]=="PASS_COMPLETE_FINISHED_COHORT_ARCHIVE_READBACK" and proof["independent_verify_original_paths_opened"]==0 and proof["all_CRC_SHA_modes_verified"] and not proof["physical_restore_claimed"] and not proof["runtime_qualified"],"entire original independent archive readback")
    result=dict(schema="heptatorch.gradassign24.complete-original-archive.r127.v1",status="PASS_COMPLETE_RAW_ARCHIVE_AND_ORIGINAL_READBACK",
        root=str(root),archive=proof["archive"],manifest=proof["manifest"],readback=dict(path=str(proof_path),**pin(proof_raw)),
        files=proof["files"],logical_bytes=proof["logical_bytes"],declared_ordinary_input_files=len(checked),
        whole_declared_inputs_unchanged=True,original_archive_program=pin(archive_raw),
        native_qualification_commit="25a3379a42bff3d47420c17b2be47c5f6b7de014",
        runtime_qualification_transferred=False,business_application_rerun=False,physical_restore_claimed=False,Library_uploaded=False)
    save(control/"report.json",result)
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
