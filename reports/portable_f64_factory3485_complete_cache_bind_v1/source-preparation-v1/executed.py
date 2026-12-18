import base64,hashlib,json,os,resource,runpy,stat,sys,time,traceback
from pathlib import Path
ROOT=Path("/tmp/heptatorch-noalias3485-complete-cache-source-c10d-v1")
PARTS=json.loads("[{\"path\":\"/tmp/heptatorch-noalias3485-complete-cache-source-inputs-c10d-v1-part-00.jsonb\",\"bytes\":700000,\"sha256\":\"556d18bc2bfd932de11d17f0edcc72de4498dd5f11c36f6a1e751e905e2db4b0\"},{\"path\":\"/tmp/heptatorch-noalias3485-complete-cache-source-inputs-c10d-v1-part-01.jsonb\",\"bytes\":603183,\"sha256\":\"d4ff89bb66aeeb6c50467c18f4718feb27ee181a3213b147349132026d2cd45c\"}]")
WHOLE=json.loads("{\"bytes\":1303183,\"sha256\":\"4e958aa60c5e6e93e584ea17a99001e12f4006b10972e5d6f8bc28e5f3ebfc36\"}")
LOCK="a2349691e542b6743d6a1c096a09557eba1483e19fd8f046101ef6d82fe4eafc"
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
started=time.monotonic();old_mask=os.umask(0o022)
resource.setrlimit(resource.RLIMIT_AS,(512*(1<<20),)*2)
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
assert __debug__ and sys.implementation.name=="cpython" and sys.version_info[:3]==(3,12,16)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert len(sys.argv)==2 and len(sys.argv[1])==64
assert not ROOT.exists() and not ROOT.is_symlink()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(path):return {key:getattr(path.lstat(),key) for key in FIELDS}
def read(path,wanted=None,mode=0o644):
    assert path.is_absolute() and path.resolve(strict=True)==path
    before=identity(path);assert stat.S_ISREG(before["st_mode"]) and before["st_nlink"]==1
    assert stat.S_IMODE(before["st_mode"])==mode
    with path.open("rb") as stream:
        assert {k:getattr(os.fstat(stream.fileno()),k) for k in FIELDS}==before
        raw=stream.read()
        assert {k:getattr(os.fstat(stream.fileno()),k) for k in FIELDS}==before
    assert identity(path)==before and len(raw)==before["st_size"]
    if wanted is not None:assert pin(raw)=={key:wanted[key] for key in ("bytes","sha256")}
    return raw,dict(path=str(path),**pin(raw),mode=mode,physical_identity=before)
def write(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    assert not path.exists() and not path.is_symlink()
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644);actual,row=read(path,pin(raw))
    assert actual==raw
    return row
def parse(raw):
    def pairs(items):
        value={}
        for key,item in items:
            assert key not in value;value[key]=item
        return value
    def constant(value):raise AssertionError("nonfinite JSON")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def census(root,names):
    dirs={str(p) for name in names for p in Path(name).parents if str(p)!="."}
    files=set();observed_dirs=set()
    for path in root.rglob("*"):
        mode=path.lstat().st_mode
        assert not path.is_symlink() and (stat.S_ISREG(mode) or stat.S_ISDIR(mode))
        (files if stat.S_ISREG(mode) else observed_dirs).add(path.relative_to(root).as_posix())
    assert files==set(names) and observed_dirs==dirs
own,own_record=read(Path(__file__),mode=0o600)
assert pin(own)["sha256"]==sys.argv[1]
raw_parts=[];part_records=[]
for row in PARTS:
    raw,record=read(Path(row["path"]),row,0o600)
    raw_parts.append(raw);part_records.append(record)
payload_raw=b"".join(raw_parts);assert pin(payload_raw)==WHOLE
payload=parse(payload_raw)
assert payload["schema"]=="heptatorch.noalias3485.complete-cache-finite-deployment-inputs.v1"
assert payload["package_inputs_sha256"]==LOCK and payload["scope"]=="FINITE_COMPOSITION_SOURCE_ONLY_NO_FULL_READER"
ROOT.mkdir(mode=0o755);package=ROOT/"package";package.mkdir(mode=0o755)
phase="copy-fixed-source"
request=dict(argv=list(sys.argv),python_executable=str(Path(sys.executable).resolve()),
    exact_python_version=sys.version,source=own_record,payload=WHOLE,parts=part_records,
    expected_package_inputs_sha256=LOCK,cpus=sorted(os.sched_getaffinity(0)),
    address_space_bytes=512*(1<<20),timeout_seconds=120,inherited_umask=old_mask,requested_umask=0o022,
    complete_binding_executed=False,source_verify_executed=False,pair_executed=False,
    compiler_executed=False,native_executed=False,Torch_executed=False)
write(ROOT/"executed.py",own);write(ROOT/"request.json",request)
try:
    records={}
    for name,row in payload["files"].items():
        path=Path(name)
        assert type(name) is str and str(path)==name and not path.is_absolute() and ".." not in path.parts
        assert type(row["mode"]) is int and row["mode"]==0o644
        raw=base64.b64decode(row["content_base64"],validate=True);assert pin(raw)=={k:row[k] for k in ("bytes","sha256")}
        records[name]=write(package/path,raw)
    census(package,records);assert read(package/"inputs.json")[1]["sha256"]==LOCK
    write(ROOT/"deployment.json",dict(status="PASS_COMPLETE_FIXED_COMPOSITION_SOURCE_DEPLOYMENT_ONLY",
        files=records,exact_files=len(records),total_bytes=sum(r["bytes"] for r in records.values()),
        parts=part_records,full_binding_executed=False,native_executed=False))
    phase="finite-composition-cli"
    cli=[str(package/"composition_controls.py"),"--expected-inputs-sha256",LOCK,
         "--output",str(ROOT/"controls")]
    prior=list(sys.argv);sys.argv=cli
    write(ROOT/"finite-cli-request.json",dict(argv=cli,whole_program=records["composition_controls.py"],
        timeout_seconds=120,address_space_bytes=512*(1<<20),cpus=sorted(os.sched_getaffinity(0))))
    try:
        try:runpy.run_path(cli[0],run_name="__main__")
        except SystemExit as result:
            assert type(result.code) is int and result.code==0
    finally:sys.argv=prior
    phase="whole-source-postread"
    after={name:read(package/name,row)[1] for name,row in records.items()}
    assert after==records;census(package,records)
    for row in part_records:assert read(Path(row["path"]),row,0o600)[1]==row
    assert read(Path(__file__),own_record,0o600)[1]==own_record
    raw,report=read(ROOT/"controls/report.json");value=parse(raw)
    assert value["status"]=="PASS_FINITE_COMPLETE_CACHE_COMPOSITION_SOURCE_ONLY"
    elapsed=time.monotonic()-started
    assert elapsed<=120
    final=dict(status="PASS_COMPLETE_CACHE_FINITE_COMPOSITION_ONLY",finite_report=report,
        positive=value["positive_count"],rejected=value["rejection_count"],elapsed_seconds=elapsed,
        source_inputs_before=records,source_inputs_after=after,parts=part_records,
        whole_source_inverses=True,full_binding_executed=False,source_verify_executed=False,
        pair_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,
        runtime_qualified=False,performance_qualified=False)
    row=write(ROOT/"report.json",final)
    assert time.monotonic()-started<=120
    print(json.dumps(dict(status=final["status"],report=row,positive=final["positive"],rejected=final["rejected"]),
        sort_keys=True,separators=(",",":")),flush=True)
except BaseException:
    write(ROOT/"failure.json",dict(status="FAIL_COMPLETE_CACHE_FINITE_COMPOSITION_ONLY",phase=phase,
        complete_traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started,
        full_binding_executed=False,native_executed=False))
    raise
finally:os.umask(old_mask)
