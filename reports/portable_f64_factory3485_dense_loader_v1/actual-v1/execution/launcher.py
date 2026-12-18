"""Create one fixed source package, then exec exactly one authorized finite CLI."""
import argparse,base64,hashlib,json,os,stat,sys
from pathlib import Path,PurePosixPath
ROOT=Path("/tmp/heptatorch-dense-loader-finite-c10d-v1")
PACKAGE=ROOT/"package"
PYTHON=Path("/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12")
PYTHON_PIN={"bytes":13363368,"sha256":"ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796"}
SOURCE_REF="e5b280dfe6ff681465a0e13683a9f308e98a87aa"
LOCK="32ab61af3101dfcd67c97b9c0efa98d7cb092c067d46b7003e86861d2f023801"
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def need(ok,message):
    if not ok:raise AssertionError("fixed finite dense deployment: "+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(("blob %d\0"%len(raw)).encode()+raw).hexdigest()
def canonical(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None,mode=None):
    path=Path(path);need(path.is_absolute() and path.resolve(strict=True)==path,"canonical input")
    a=path.lstat();identity={k:getattr(a,k) for k in FIELDS}
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"independent regular input")
    if mode is not None:need(stat.S_IMODE(a.st_mode)==mode,"fixed mode")
    with path.open("rb") as stream:
        need({k:getattr(os.fstat(stream.fileno()),k) for k in FIELDS}==identity,"opened identity")
        raw=stream.read()
        need({k:getattr(os.fstat(stream.fileno()),k) for k in FIELDS}==identity,"stable opened input")
    need({k:getattr(path.lstat(),k) for k in FIELDS}==identity and len(raw)==a.st_size,"complete stable input")
    if expected is not None:need(pin(raw)=={k:expected[k] for k in ("bytes","sha256")},"fixed full input")
    return raw,dict(path=str(path),**pin(raw),git_blob_sha1=git(raw),
                    mode=stat.S_IMODE(a.st_mode),physical_identity=identity)
def write(path,raw):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    need(not path.exists() and not path.is_symlink(),"create-only output")
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644)
    actual,row=read(path,pin(raw),0o644);need(actual==raw,"complete copied bytes")
    return row
def inventory(rows):
    expected={r["path"]:r for r in rows}
    need(len(expected)==34,"all thirty-four fixed package files")
    actual={};dirs=set()
    for path in PACKAGE.rglob("*"):
        mode=path.lstat().st_mode
        need(not path.is_symlink() and (stat.S_ISREG(mode) or stat.S_ISDIR(mode)),
             "no symlink or special filesystem entry")
        if stat.S_ISDIR(mode):dirs.add(path.relative_to(PACKAGE).as_posix());continue
        name=path.relative_to(PACKAGE).as_posix();need(name in expected,"no extra package file")
        data,row=read(path,expected[name],0o644)
        need(git(data)==expected[name]["git_blob_sha1"],"full copied Git source object")
        need(data==base64.b64decode(expected[name]["base64"],validate=True),"whole original deployed bytes")
        actual[name]=row
    expected_dirs={str(p) for name in expected for p in PurePosixPath(name).parents if str(p)!="."}
    need(set(actual)==set(expected) and dirs==expected_dirs,"exact file and directory population")
    return actual

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase",choices=("source","controls"),required=True)
    parser.add_argument("--payload",type=Path,required=True)
    parser.add_argument("--expected-payload-sha256",required=True)
    parser.add_argument("--expected-launcher-sha256",required=True)
    args=parser.parse_args()
    prior_umask=os.umask(0o022)
    need(sys.implementation.name=="cpython" and sys.version_info[:3]==(3,12,16)
         and Path(sys.executable)==PYTHON and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.flags.optimize==0,"exact isolated fixed interpreter")
    python_raw,python=read(PYTHON,PYTHON_PIN,0o755)
    payload_raw,payload_record=read(args.payload)
    need(pin(payload_raw)["sha256"]==args.expected_payload_sha256,"whole deployment payload")
    own_raw,own_record=read(Path(__file__))
    need(pin(own_raw)["sha256"]==args.expected_launcher_sha256,"whole explicit launcher")
    payload=json.loads(payload_raw)
    need(payload["source_ref"]==SOURCE_REF and payload["package_lock_sha256"]==LOCK
         and payload["files_count"]==34 and payload["files_bytes"]==394172,"exact fixed source deployment")
    rows=payload["files"]
    need(type(rows) is list and len(rows)==34,"complete deployment manifest")
    for row in rows:
        name=row["path"];p=PurePosixPath(name)
        need(type(name) is str and str(p)==name and not p.is_absolute() and ".." not in p.parts,
             "fixed relative source path")
        raw=base64.b64decode(row["base64"],validate=True)
        need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and git(raw)==row["git_blob_sha1"]
             and row["mode"]==0o644,"complete payload source bytes and mode")
    need(sum(r["bytes"] for r in rows)==394172 and len({r["path"] for r in rows})==34,
         "fixed complete source-byte census")
    if args.phase=="source":
        need(ROOT.parent.resolve(strict=True)==ROOT.parent and not ROOT.exists()
             and not ROOT.is_symlink(),"independent new deployment root")
        ROOT.mkdir(mode=0o755);PACKAGE.mkdir(mode=0o755)
        for row in rows:write(PACKAGE/row["path"],base64.b64decode(row["base64"],validate=True))
        deployed=inventory(rows)
        deployment=dict(schema="heptatorch.dense-loader-finite-deployment.v1",
            status="PASS_COMPLETE_FIXED34_SOURCE_DEPLOYMENT_ONLY",source_ref=SOURCE_REF,
            files_count=34,files_bytes=394172,package=str(PACKAGE),package_lock_sha256=LOCK,
            deployed_files=deployed,payload=payload_record,launcher=own_record,interpreter=python,
            exact_python_version=sys.version,prior_umask=prior_umask,effective_umask=0o022,
            compiler_executed=False,native_executed=False,full_reader_executed=False)
        write(ROOT/"deployment.json",canonical(deployment))
    else:
        need(ROOT.resolve(strict=True)==ROOT and PACKAGE.resolve(strict=True)==PACKAGE,"original new deployment root")
        deployed=inventory(rows)
        deployment_raw,deployment_record=read(ROOT/"deployment.json",mode=0o644)
        deployment=json.loads(deployment_raw)
        need(deployment["status"]=="PASS_COMPLETE_FIXED34_SOURCE_DEPLOYMENT_ONLY"
             and deployment["deployed_files"]==deployed and deployment["launcher"]==own_record
             and deployment["payload"]==payload_record and deployment["interpreter"]==python,
             "all actual original deployed inputs unchanged before independent controls")
        source_raw,source_record=read(ROOT/"source-output/report.json",mode=0o644)
        source=json.loads(source_raw)
        need(source["status"]=="PASS_DENSE_LOADER_FULL_SOURCE_INVERSES_ONLY"
             and source["lock_sha256"]==LOCK and source["inputs_before"]==source["inputs_after"],
             "actual successful source-only CLI required before finite controls")
    output=ROOT/(args.phase+"-output")
    need(not output.exists() and not output.is_symlink(),"fresh actual CLI output")
    entry=PACKAGE/(args.phase+".py")
    argv=[str(PYTHON),"-I","-S","-B",str(entry),"--expected-inputs-sha256",LOCK,"--output",str(output)]
    request=dict(schema="heptatorch.dense-loader-finite-exec-request.v1",phase=args.phase,
        original_launcher_argv=sys.argv,executed_original_cli_argv=argv,cwd=str(ROOT),
        prior_umask=prior_umask,effective_umask=0o022,exact_python_version=sys.version,
        interpreter=python,source_ref=SOURCE_REF,package_lock_sha256=LOCK,
        launcher=own_record,payload=payload_record,complete_fixed_source_files=deployed,
        timeout_seconds=120,memory_max_bytes=(256 if args.phase=="source" else 512)*(1<<20),
        cpu_quota_percent=100,full_reader_or_candidate_execution=False)
    write(ROOT/(args.phase+"-request.json"),canonical(request))
    need(inventory(rows)==deployed and read(args.payload)[1]==payload_record
         and read(Path(__file__))[1]==own_record and read(PYTHON,PYTHON_PIN,0o755)[1]==python,
         "all exact source, launcher, payload and interpreter inputs unchanged before exec")
    os.chdir(ROOT)
    print(json.dumps(dict(phase=args.phase,status="EXEC_FIXED_FINITE_ORIGINAL_CLI",
                          root=str(ROOT),files_count=34,package_lock_sha256=LOCK)),flush=True)
    os.execv(str(PYTHON),argv)
    raise AssertionError("exec unexpectedly returned")

if __name__=="__main__":
    main()
