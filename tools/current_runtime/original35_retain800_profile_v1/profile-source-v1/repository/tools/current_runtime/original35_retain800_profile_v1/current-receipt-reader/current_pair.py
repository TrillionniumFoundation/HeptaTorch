#!/usr/bin/env python3
"""Read the whole retained800 current pair and the original qualification files."""
import hashlib,json,os,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(value,message):
    if not value:raise ValueError("retained800 current physical pair: "+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,raw,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def inverse(before,after,proof):
    need(pin(before)==proof["original"] and pin(after)==proof["derived"],"whole admission endpoints")
    value=before
    for e in proof["changes"]:
        a=e["before"].encode();b=e["after"].encode()
        need(value.count(a)==e["count"],"complete admission forward count");value=value.replace(a,b)
    need(value==after,"whole admission forward")
    for e in reversed(proof["changes"]):
        a=e["before"].encode();b=e["after"].encode()
        need(value.count(b)==e["count"],"complete admission reverse count");value=value.replace(b,a)
    need(value==before,"entire previous admission recovered")
def admit(root,*,expected_policy_sha256,expected_source_lock_sha256,bind):
    need(__debug__ and not sys.flags.optimize,"all original assertions enabled")
    inputs={}
    def R(path,expected=None):
        path=Path(path);s=path.lstat()
        need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode) and s.st_nlink==1,"canonical single-link whole file")
        raw=bind(path,expected);t=path.lstat()
        need((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==
             (t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns) and len(raw)==s.st_size,"whole stable physical input")
        row=dict(**pin(raw),mode=stat.S_IMODE(s.st_mode))
        if str(path) in inputs:need(inputs[str(path)]==row,"every input remains identical")
        inputs[str(path)]=row;return raw
    lockraw=R(HERE/"source-lock.json",expected_source_lock_sha256);lock=json.loads(lockraw)
    expected={r["path"] for r in lock["files"]}
    need(len(expected)==len(lock["files"]) and {p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==expected|{"source-lock.json"},"closed complete current reader source population")
    for row in lock["files"]:
        p=HERE/row["path"];raw=R(p,row["sha256"])
        need(pin(raw)=={k:row[k]for k in("bytes","sha256")} and stat.S_IMODE(p.stat().st_mode)==row["mode"]==0o644,"whole current source bytes and modes")
    policyraw=R(HERE/"current-policy.json",expected_policy_sha256);policy=json.loads(policyraw)
    need(Path(root).resolve(strict=True)==Path(policy["build_root"]).parent,"the exact current resource root")
    jroot=HERE/"complete-j"
    jraw=R(jroot/"admission.py",policy["admission"]["sha256"])
    need(pin(jraw)==policy["admission"],"entire actual J v4")
    inverse(R(jroot/"basis-admission-v2.py"),jraw,json.loads(R(jroot/"admission-v2-to-retain800-inverse.json")))
    inverse(R(jroot/"previous-admission-v3.py"),jraw,json.loads(R(jroot/"admission-v3-to-v4-inverse.json")))
    J=load(jroot/"admission.py",jraw,"retained800_complete_source_native_admission")
    joined=J.admit(Path(policy["source_root"]),Path(policy["build_root"]),Path(policy["basis"]),R,
                   source_package=Path(policy["source_package"]))
    need(joined["status"]=="PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION"
         and joined["source"]==policy["full_source"] and joined["projected_source"]==policy["source"]
         and joined["native"]==policy["native"] and joined["units"]==31 and joined["products_per_side"]==66
         and joined["processes"]==64 and joined["external_call_sites"]==31533
         and joined["original_global_patch_capacity"]==32768 and joined["original_phase_timeout_seconds"]==1200
         and joined["original_outer_timeout_seconds"]==3600,"all complete current source/native facts and original resource budgets")
    readerroot=Path(policy["original_reader_root"])
    reader=load(readerroot/"read_originals.py",R(readerroot/"read_originals.py"),"retained800_original_reader_source")
    sources=reader.source_gate(policy["original_reader_source_lock_sha256"])
    need(len(sources)==13,"all13 original file-reader sources")
    for relative,raw in sources.items():need(R(readerroot/relative,pin(raw)["sha256"])==raw,"entire original reader source")
    conf=json.loads(sources["reader-policy.json"]);profile=conf["profile"]
    need(conf["build_root"]==policy["build_root"] and conf["projected"]==policy["source"]
         and conf["native"]==policy["native"],"the original readers target the same actual native pair")
    P=load(readerroot/"basis-common3700-profile.py",sources["basis-common3700-profile.py"],"retained800_original_Input_reader")
    Q=load(readerroot/"tools/current_runtime/qualification.py",sources["tools/current_runtime/qualification.py"],"retained800_complete_original_Q")
    bridgepath=readerroot/"tools/current_runtime"/conf["namespace"]/"builder_bridge.py"
    B=load(bridgepath,R(bridgepath),"retained800_actual_producer_bridge")
    need(Q.SOURCE==profile["source_sha256"] and Q.IMAGE==profile["native_sha256"]
         and Q.FUNCTIONS==3632 and Q.UNITS==31,"whole actual qualifier identities")
    manifest=json.loads(R(Path(profile["source_manifest"]),conf["manifest"]["sha256"]))
    qualification=[]
    for directory,wanted in zip((Path(profile["build_directory"]),Path(profile["second_build_directory"])),conf["builds"],strict=True):
        I=P.Inputs(R);built=Q.admit_build(directory,I.bind,wanted["sha256"])
        need(built==json.loads(R(directory/"build.json",wanted["sha256"])),"every original qualification receipt returned unchanged")
        paths=B.expected_physical_paths(readerroot,directory,Path(profile["source_manifest"]),manifest)
        need(sorted(I.records)==paths and len(paths)==142,"all142 original physical source/product/producer roles")
        I.recheck();qualification.append(dict(build=str(directory),physical_paths=paths,inputs=I.records))
    names=["runtime.hepta","manifest.json","heptatorch","link.request.bin","link.stderr","toolchain/stack-module-compiler","toolchain/stack-linker-session"]
    names+=[r["name"]+suffix for r in manifest["units"]for suffix in(".hepta",".o",".stderr")]
    need(len(names)==len(set(names))==100,"all3U+7 current product roles")
    first,second=Path(profile["build_directory"]),Path(profile["second_build_directory"])
    for directory in(first,second):
        need({p.relative_to(directory).as_posix()for p in directory.rglob("*")if p.is_file()}==set(names)|{"build.json"},"all original native files without omissions")
    comparison=[]
    for name in names:
        left,right=first/name,second/name;raw=R(left)
        need(R(right)==raw,"whole identical independent product "+name)
        a,b=left.stat(),right.stat()
        need((a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino) and stat.S_IMODE(a.st_mode)==stat.S_IMODE(b.st_mode),"independently created complete physical products and modes")
        if name=="heptatorch":need(a.st_mode&0o111 and os.access(left,os.X_OK)and os.access(right,os.X_OK),"actual executable modes")
        comparison.append(dict(path=name,**pin(raw),mode=stat.S_IMODE(a.st_mode),whole_bytes_equal=True,independent_current_file_identities=True))
    pair=json.loads(R(Path(policy["build_root"])/"paired.json"));selected={r["path"]:r for r in comparison}
    need(pair["products_count"]==len(pair["products"])==66,"all original paired native products")
    for row in pair["products"]:
        need(all(selected[row["path"]][k]==row[k]for k in("bytes","sha256","mode")),"all66 exact original selected product facts")
    for path,row in list(inputs.items()):
        need(pin(R(Path(path),row["sha256"]))=={k:row[k]for k in("bytes","sha256")},"complete current physical recheck")
    return dict(schema="heptatorch.original35.retained800.current-physical-pair.v1",
        status="PASS_COMPLETE_CURRENT_PAIR_AND_ORIGINAL_QUALIFICATION_FILES_ONLY",
        source=policy["source"],unprojected_source=policy["full_source"],native=policy["native"],
        units_per_build=31,products_per_build=100,comparison=comparison,
        original_qualification_readers=qualification,complete_actual_J_admission=joined,inputs=inputs,
        native_Torch_or_private_Owner_executed=False,numerical_qualification_transferred=False)
