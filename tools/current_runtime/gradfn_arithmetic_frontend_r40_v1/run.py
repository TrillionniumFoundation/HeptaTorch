"""Apply the six native-node frontend types and run the frozen 97 decoder controls."""
import argparse, hashlib, io, json, os, pathlib, stat, sys
FILES=("run.py","README.md","frontend.patch.json","frontend-before-index.json","frontend-after-index.json","decoder97.py","decoder67-request.json","driver-changes.json","ABI.json","fixture67/plan.json","fixture67/case-results.json")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
WATCH={}
def require(ok,message):
    if not ok: raise ValueError(message)
def canonical(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def digest(raw): return hashlib.sha256(raw).hexdigest()
def physical(st): return {k:str(getattr(st,k)) for k in FIELDS}
def read(path,pin=None):
    path=pathlib.Path(path)
    require(path.is_absolute() and not any(p.is_symlink() for p in (path,*path.parents)),"absolute symlink-free input")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd)
        require(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary single-link input")
        parts=[]
        while True:
            b=os.read(fd,1048576)
            if not b: break
            parts.append(b)
        raw=b"".join(parts);z=os.fstat(fd)
        require(physical(a)==physical(z) and len(raw)==a.st_size,"stable complete input")
    finally: os.close(fd)
    observed={"bytes":len(raw),"sha256":digest(raw),"physical":physical(z)}
    if pin: require(len(raw)==pin["bytes"] and digest(raw)==pin["sha256"],"complete input pin: "+path.name)
    old=WATCH.get(str(path))
    require(old is None or old==observed,"unchanged bytes and nine physical fields")
    WATCH[str(path)]=observed
    return raw
def write(path,raw):
    path=pathlib.Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        p=0
        while p<len(raw): p+=os.write(fd,raw[p:])
        os.fsync(fd)
    finally: os.close(fd)
    require(read(path)==raw,"complete publication readback")
def pin(path,raw): return {"path":str(path),"bytes":len(raw),"sha256":digest(raw)}
def main():
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use unoptimized Python with -I -S -B")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base",required=True,help="exact query6 frontend heptatorch directory")
    parser.add_argument("--inputs-sha256",required=True)
    parser.add_argument("--output",required=True)
    args=parser.parse_args()
    package=pathlib.Path(__file__).absolute().parent
    base=pathlib.Path(args.base)
    out=pathlib.Path(args.output)
    require(base.is_absolute() and out.is_absolute(),"absolute base and output")
    require(not out.exists() and not out.is_symlink(),"new output required")
    require(out.parent.is_dir() and not any(p.is_symlink() for p in (out.parent,*out.parents)),"existing symlink-free output parent")
    indexraw=read(package/"INPUTS.json")
    require(digest(indexraw)==args.inputs_sha256,"INPUTS digest mismatch")
    index=json.loads(indexraw)
    require(index["schema"]=="heptatorch.gradfn-node12-frontend.inputs.r40.v1" and set(index["files"])==set(FILES),"finite package manifest")
    resources={name:read(package/name,index["files"][name]) for name in FILES}
    before=json.loads(resources["frontend-before-index.json"])
    after=json.loads(resources["frontend-after-index.json"])
    patch=json.loads(resources["frontend.patch.json"])
    require(len(before)==13 and set(before)==set(after),"exact thirteen module population")
    require(all(pathlib.PurePosixPath(n).name==n and n.endswith(".py") for n in before),"plain module filenames")
    originals={name:read(base/name,expected) for name,expected in before.items()}
    old=patch["old"].encode("utf-8");new=patch["new"].encode("utf-8")
    require(originals["_tensor.py"].count(old)==1,"unique frontend base literal")
    candidate=dict(originals);candidate["_tensor.py"]=originals["_tensor.py"].replace(old,new,1)
    require(candidate["_tensor.py"].count(new)==1 and candidate["_tensor.py"].replace(new,old,1)==originals["_tensor.py"],"complete frontend inverse")
    for name,raw in candidate.items():
        require(len(raw)==after[name]["bytes"] and digest(raw)==after[name]["sha256"],"exact candidate module: "+name)
    require([n for n in before if before[n]!=after[n]]==["_tensor.py"],"only Tensor node types changed")
    parent=json.loads(resources["decoder67-request.json"])["args"][4]
    changes=json.loads(resources["driver-changes.json"])
    rebuilt=parent
    for change in changes:
        require(rebuilt.count(change["old"])==1,"unique original decoder literal")
        rebuilt=rebuilt.replace(change["old"],change["new"],1)
    require(rebuilt.encode()==resources["decoder97.py"],"byte-identical qualified decoder")
    restored=rebuilt
    for change in reversed(changes):
        require(restored.count(change["new"])==1,"unique inverse decoder literal")
        restored=restored.replace(change["new"],change["old"],1)
    require(restored==parent,"complete decoder inverse")
    for path,observed in tuple(WATCH.items()): read(path,observed)
    os.umask(0o077);out.mkdir(mode=0o700,exist_ok=False)
    material=out/"frontend"
    for name,raw in candidate.items(): write(material/"client"/"heptatorch"/name,raw)
    write(material/"CLIENT_INPUTS.json",resources["frontend-after-index.json"])
    config={
        "source":resources["decoder97.py"].decode(),
        "driver_parent":pin(package/"decoder67-request.json",resources["decoder67-request.json"]),
        "driver_changes":changes,
        "frontend":str(material),"index_pin":index["files"]["frontend-after-index.json"],
        "modules":after,"previous_frontend":str(base),"previous_modules":before,
        "frontend_patch":patch,"abi_text":resources["ABI.json"].decode("ascii"),
        "abi_pin":index["files"]["ABI.json"],
        "frozen_plan":pin(package/"fixture67/plan.json",resources["fixture67/plan.json"]),
        "previous_tests":str(package/"fixture67"),
        "output":str(out/"decoder")
    }
    previous_stdin=sys.stdin
    try:
        sys.stdin=io.StringIO(canonical(config).decode("ascii"))
        exec(compile(resources["decoder97.py"],str(package/"decoder97.py"),"exec"),
             {"__name__":"__main__","__file__":str(package/"decoder97.py"),"__package__":None})
    finally: sys.stdin=previous_stdin
    result_raw=read(out/"decoder"/"report.json")
    result=json.loads(result_raw)
    require(result["counts"]=={"failed":0,"passed":97,"total":97},"all 97 decoder controls pass")
    require(result["status"]=="PASS_DECODER_STUB_ONLY" and result["native_processes"]==0 and result["torch_runs"]==0,"decoder-only scope")
    require(result["original_67_observations_equal_except_unknown_enum_label"] and result["all_input_bytes_and_physical_fields_unchanged"] and not result["blocked_process_attempts"],"retained original observations and stable inputs")
    for path,observed in tuple(WATCH.items()): read(path,observed)
    report={"schema":"heptatorch.gradfn-node12-frontend.portable.r40.v1",
        "status":"PASS_FRONTEND_AND_DECODER97","counts":result["counts"],
        "decoder_report":pin(out/"decoder"/"report.json",result_raw),
        "inputs_sha256":digest(indexraw),"frontend_source_forward_and_inverse_equal":True,
        "decoder_source_forward_and_inverse_equal":True,"original_67_observations_equal_except_unknown_enum_label":True,
        "source_and_resources_bytes_and_nine_physical_fields_unchanged":True,
        "native_processes":0,"torch_runs":0,"full_pytorch_rewrite_complete":False,
        "node_types":["AddBackward0","MulBackward0","SumBackward0","NegBackward0","ReluBackward0","SigmoidBackward0"]}
    report_raw=canonical(report);write(out/"portable-report.json",report_raw)
    print(json.dumps({"portable_report":pin(out/"portable-report.json",report_raw),"status":report["status"],"counts":report["counts"]},sort_keys=True),flush=True)
if __name__=="__main__": main()
