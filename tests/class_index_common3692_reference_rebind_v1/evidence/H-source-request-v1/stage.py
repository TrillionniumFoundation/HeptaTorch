"""Materialize and check the entire independent reference successor source."""
import base64,gzip,hashlib,importlib.util,json,pathlib,stat,sys,traceback
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link complete source")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"entire stable source");return b
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    p.chmod(0o644);need(read(p)==b,"whole create-only source")
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source gate")
root=pathlib.Path("/tmp/HeptaTorch-ND192-reference-rebind-source-H-v1")
need(not root.exists(),"fresh independent source root");root.mkdir(parents=True)
report=dict(schema="heptatorch.ND192.reference-rebind-source-controller.v1",status="FAIL_RETAINED",Torch_executed=False,native_executed=False,physical_rebind_executed=False,numerical_qualification_granted=False)
try:
    packed=base64.b64decode(sys.stdin.buffer.read(),validate=True)
    need(pin(packed)=={"bytes":78311,"sha256":"ee4dafecda6ed56d6560bacdcc8dee80ab5cae73672e73baabec7f230e14d39e"},"complete frozen source transport")
    plain=gzip.decompress(packed);need(pin(plain)=={"bytes":372874,"sha256":"79e6d04c2b91e63f052b494b2d7a4953f941e075848b2385b9a96d1ec7d3f314"},"complete frozen source capsule")
    files=json.loads(plain);need(type(files) is dict and len(files)==43,"complete independent43 source files")
    write(root/"source-capsule.json.gz",packed)
    for name,text in files.items():
        p=pathlib.Path(name);need(not p.is_absolute() and ".." not in p.parts and p.as_posix()==name and type(text) is str,"ordinary contained frozen source")
        write(root/"source"/p,text.encode())
    source=root/"source";path=source/"source_check.py"
    spec=importlib.util.spec_from_file_location("actual_ND192_complete_source_gate",path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    value=m.verify(source,root/"source-admission.json")
    need(value["status"]=="PASS_COMPLETE_REFERENCE_REBIND_SOURCE_ONLY" and value["files"]==43,"entire actual current source gate")
    for name,text in files.items():need(read(source/name)==text.encode(),"all entire source inputs unchanged")
    report.update(status="PASS_COMPLETE_REFERENCE_REBIND_SOURCE_ONLY",files=43,source_proof=pin(read(root/"source-admission.json")),whole_original_reader_inverse=True,original_fixed_source_files=11,new_provenance_source_files=20)
except BaseException:report["error"]=traceback.format_exc()
save(root/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
raise SystemExit(int(report["status"]!="PASS_COMPLETE_REFERENCE_REBIND_SOURCE_ONLY"))
