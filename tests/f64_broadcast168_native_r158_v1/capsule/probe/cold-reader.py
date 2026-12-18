"""Exact source and cold artifacts for the explicitly limited two-case diagnostic."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
SOURCE = "bb7ad3f6e78bdead333f53bef749f8abd8cc87353f47271b5989eeecb8822885"
PARENT = "3f534214e1577ff18213972d8291356b902b37ba293bc2e1bdf12fa4d0546c75"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode), "ordinary whole diagnostic input: "+str(path))
    with path.open("rb") as f:
        h=hashlib.sha256();count=0
        for b in iter(lambda:f.read(1<<20),b""):h.update(b);count+=len(b)
    b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
         and count==a.st_size, "stable complete bytes: "+str(path))
    return dict(bytes=count,sha256=h.hexdigest())


def read(path, expected=None):
    path=Path(path);before=identity(path);raw=path.read_bytes()
    need(identity(path)==before and sha(raw)==before["sha256"], "whole stable reader")
    need(expected is None or sha(raw)==expected, "complete fixed original reader input: "+str(path))
    return raw


def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")


def load(path,name):
    raw=read(path);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(read(path)==raw,"whole imported input unchanged")
    return module


def source_paths():
    lock=json.loads(read(HERE/"inputs-lock.json"))
    native_lock=json.loads(read(ROOT/"tests/common2699_f64_factory_successor_v1/source-lock.json"))
    inherited=set(lock["inherited_sources"])
    inherited.update(name for name in native_lock["fixed_sources"]
        if name.startswith(("tests/numeric_predicates/","tests/half_logical/","tests/differentiable_view_native_review/")))
    inherited.update(("tests/common2699_f64_factory_successor_v1/model.py",
                      "tests/common2699_f64_factory_successor_v1/engine.py",
                      "tests/common2699_f64_factory_successor_v1/transport.py",
                      "tests/common2699_f64_factory_successor_v1/source-lock.json"))
    composer=load(ROOT/"tools/current_runtime/f64_clone_autograd_v1/compose.py","f64clone_smoke_compose")
    paths={ROOT/name for name in inherited}|set(composer.source_paths())
    paths.update(HERE/name for name in ("binding.py","cases.py","reference.py","collect_reference.py",
                                      "inputs-lock.json","model.py","engine.py","reader.py","run.py"))
    return sorted(paths)


def native_modules():
    import sys
    original=ROOT/"tests/common2699_f64_factory_successor_v1/source-lock.json"
    lock=json.loads(read(original))
    for relative,pin in lock["fixed_sources"].items():
        if relative.startswith(("tests/numeric_predicates/","tests/half_logical/","tests/differentiable_view_native_review/")):
            need(identity(ROOT/relative)==pin,"whole original native transport/observer: "+relative)
    sys.path.insert(0,str(ROOT/"tests"))
    from numeric_predicates import native
    wire=native.load_wire(ROOT,read)
    return native,wire


def bind(binary,build_report,parent_source):
    build_report=Path(build_report).resolve();binary=Path(binary).resolve();directory=build_report.parent
    raw=read(build_report);report=json.loads(raw)
    need(report["status"]=="PASS_NATIVE_BUILD_ONLY" and report["objects_reused"] is False
         and report["all_inputs_unchanged"] is True and report["functions"]==3405
         and report["source_sha256"]==SOURCE,"actual whole candidate cold build only")
    need(binary==directory/report["native_basename"] and identity(binary)==dict(
         bytes=report["native_bytes"],sha256=report["native_sha256"]),"actual entire candidate ELF")
    source=directory/"runtime.hepta"
    need(identity(source)["sha256"]==SOURCE and identity(parent_source)["sha256"]==PARENT,"whole actual child and parent source")
    composer=load(HERE/"source-bridge.py","broadcast168_complete_actual_HIA_parent_composition")
    generated,proof=composer.compose(parent_source)
    need(read(source)==generated,"complete actual source recomposed from every frozen input")
    inputs={path:identity(path) for path in report["inputs"]}
    need(inputs==report["inputs"],"all physical original portable build inputs fully re-read")
    need(report["compiler_sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
         and report["linker_sha256"]=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
         "fixed original compiler and image16 linker")
    units=report["units"];processes=report["processes"]
    need(len(units)==report["units_planned"] and len(processes)==len(units)+1
         and len({u["name"] for u in units})==len(units),"all fresh unit and linker process census")
    artifacts={}
    for unit,process in zip(units,processes):
        name=unit["name"]
        need(name==process["name"] and unit["compiler_exit"]==0 and unit["compiler_stderr_bytes"]==0,
             "one actual successful compiler result per whole unit")
        for suffix,pin in ((".hepta",dict(bytes=process["input_bytes"],sha256=process["input_sha256"])),
                           (".o",dict(bytes=unit["object_bytes"],sha256=unit["object_sha256"])),
                           (".stderr",dict(bytes=process["stderr_bytes"],sha256=process["stderr_sha256"]))):
            path=directory/(name+suffix);need(identity(path)==pin,"whole native unit artifact: "+str(path));artifacts[str(path)]=pin
        need(process["stdout_sha256"]==unit["object_sha256"] and process["stdout_bytes"]==unit["object_bytes"]
             and process["input_sha256"]==unit["source_sha256"],"exact original compiler input/output binding")
    link=processes[-1]
    need(link["name"]=="link" and link["stdout_sha256"]==report["native_sha256"]
         and link["stdout_bytes"]==report["native_bytes"],"whole real link output")
    for path,pin in ((directory/"link.request.bin",dict(bytes=link["input_bytes"],sha256=link["input_sha256"])),
                     (directory/"link.stderr",dict(bytes=link["stderr_bytes"],sha256=link["stderr_sha256"]))):
        need(identity(path)==pin,"whole link stream");artifacts[str(path)]=pin
    need(all(p["started"] is True and p["exit_code"]==0 and p["stdout_EOF"] is True
             and p["stderr_EOF"] is True and p["stderr_bytes"]==0 for p in processes),
         "all complete cold process EOF and zero-stderr predicates")
    need(read(build_report)==raw,"actual cold report unchanged")
    return dict(source_sha256=SOURCE,native_sha256=report["native_sha256"],functions=3405,
                units=len(units),processes=len(processes),complete_source_proof=proof,
                complete_native_artifacts=artifacts,portable_inputs=inputs,
                diagnostic_only=True,full_historical_gate_qualification_transferred=False)
