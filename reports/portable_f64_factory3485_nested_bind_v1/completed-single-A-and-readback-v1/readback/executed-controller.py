import copy,hashlib,json,os,resource,stat,sys,time,traceback,types
from pathlib import Path
ROOT=Path("/tmp/heptatorch-noalias3485-nested-sidecar-readback-c10d-v1")
SOURCE=Path("/tmp/heptatorch-noalias3485-nested-sidecar-readback-source-c10d-v1.py")
PACKAGE=Path("/tmp/heptatorch-noalias3485-nested-bind-consumer-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_nested_bind_v1")
OUTPUT=Path("/tmp/heptatorch-noalias3485-nested-single-bind-A-c10d-v1/result.json")
LOCK="40e664b9930f570a3871be4d413f50e4fc3f02aea18b4f88df908293a6e80c56"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
started=time.monotonic();os.umask(0o022)
resource.setrlimit(resource.RLIMIT_AS,(512*(1<<20),)*2)
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
assert sys.version_info[:3]==(3,12,16) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert not ROOT.exists() and not ROOT.is_symlink()
ROOT.mkdir(mode=0o755)
def write(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb") as f:f.write(raw)
    path.chmod(0o644);assert path.read_bytes()==raw
    return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(path):return {k:getattr(path.lstat(),k) for k in FIELDS}
before=identity(SOURCE);raw=SOURCE.read_bytes()
assert stat.S_ISREG(before["st_mode"]) and before["st_nlink"]==1 and stat.S_IMODE(before["st_mode"])==0o600
assert len(raw)==19481 and hashlib.sha256(raw).hexdigest()=="d7bde47712251ee0dfec297b40251a11e827c83e820c47ebb2cc013d065a5a97" and identity(SOURCE)==before
write(ROOT/"executed-module.py",raw)
write(ROOT/"request.json",dict(source=str(SOURCE),source_identity=before,source_sha256=hashlib.sha256(raw).hexdigest(),
    optimization_package=str(PACKAGE),optimization_lock_sha256=LOCK,binding_output=str(OUTPUT),
    address_space_bytes=512*(1<<20),timeout_seconds=120,cpus=sorted(os.sched_getaffinity(0)),
    compiler_executed=False,native_executed=False,full_binding_reexecuted=False))
phase="compile"
try:
    M=types.ModuleType("actual_complete_optimization_readback");M.__file__=str(SOURCE)
    exec(compile(raw,str(SOURCE),"exec",dont_inherit=True,optimize=0),M.__dict__)
    phase="finite-controls";results=[]
    def accept(label,call):
        value=call();results.append(dict(label=label,accepted=True));return value
    def reject(label,call):
        try:call()
        except (AssertionError,ValueError) as error:
            results.append(dict(label=label,rejected=True,exception_type=type(error).__name__,message=str(error)));return
        raise AssertionError("negative accepted: "+label)
    root=ROOT/"finite-population";root.mkdir();(root/"fixed").write_bytes(b"source")
    accept("complete-population",lambda:M.closed_population(root,{"fixed"}))
    (root/"extra").mkdir();reject("extra-empty-directory",lambda:M.closed_population(root,{"fixed"}));(root/"extra").rmdir()
    os.mkfifo(root/"fifo");reject("actual-fifo",lambda:M.closed_population(root,{"fixed"}));(root/"fifo").unlink()
    (root/"link").symlink_to(root/"fixed");reject("symlink",lambda:M.closed_population(root,{"fixed"}));(root/"link").unlink()
    (root/"fixed").unlink();reject("missing-fixed-input",lambda:M.closed_population(root,{"fixed"}))
    (root/"fixed").write_bytes(b"source");accept("restored-population",lambda:M.closed_population(root,{"fixed"}))
    O,sources,rows=M.subject(PACKAGE,LOCK)
    C=O.load(sources["parser/cache.py"],PACKAGE/"parser/cache.py","finite_actual_cache_source")
    empty=C.MatchCache().statistics();accept("original-zero-statistics",lambda:M.checked_cache(O,copy.deepcopy(empty),empty))
    tag=next(iter(empty["parsers"]))
    mutations=[
        ("limits",lambda r:r["limits"].__setitem__("max_entries",9)),
        ("negative-retained",lambda r:r["retained"].__setitem__("entries",-1)),
        ("boolean-retained",lambda r:r["retained"].__setitem__("entries",True)),
        ("over-limit",lambda r:r["retained"].__setitem__("entries",9)),
        ("missing-parser",lambda r:r["parsers"].pop(tag)),
        ("negative-counter",lambda r:r["parsers"][tag].__setitem__("calls",-1)),
        ("boolean-counter",lambda r:r["parsers"][tag].__setitem__("calls",True)),
        ("inconsistent-scans",lambda r:r["parsers"][tag].__setitem__("scans",1)),
        ("scope-changed",lambda r:r.__setitem__("physical_reads_skipped",True)),
        ("unexpected-field",lambda r:r.__setitem__("unused",0))]
    for label,mutate in mutations:
        value=copy.deepcopy(empty);mutate(value);reject(label,lambda value=value:M.checked_cache(O,value,empty))
    controls=write(ROOT/"finite-controls.json",dict(status="PASS_FINITE_READBACK_SOURCE_CONTROLS_ONLY",cases=results,
        positive=sum(x.get("accepted",False) for x in results),negative=sum(x.get("rejected",False) for x in results),
        full_binding_reexecuted=False,compiler_executed=False,native_executed=False))
    phase="complete-existing-sidecar-readback"
    result=M.verify(OUTPUT,PACKAGE,LOCK)
    final=write(ROOT/"report.json",result)
    assert SOURCE.read_bytes()==raw and identity(SOURCE)==before and time.monotonic()-started<=120
    print(json.dumps(dict(status=result["status"],report=final,finite_controls=controls,
        elapsed_seconds=time.monotonic()-started,full_binding_reexecuted=False),sort_keys=True),flush=True)
except BaseException:
    write(ROOT/"failure.json",dict(status="FAIL_INDEPENDENT_OPTIMIZATION_READBACK",phase=phase,
        complete_traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started,
        full_binding_reexecuted=False,compiler_executed=False,native_executed=False))
    raise
