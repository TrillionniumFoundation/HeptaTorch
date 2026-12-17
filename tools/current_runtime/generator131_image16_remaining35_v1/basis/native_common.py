"""Explicit original Generator131 successor source and complete input custody."""
import contextlib
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

ABI_SUPPORT="11a0f1a2a5c3b8815c678e4c50e172c6af2706317407f21baacea83cbeb43270"
ABI_INDEX="39ab7d5e73c1fbc3f3373d06f0c13375b827ef802e8e03c262436df10c6ac8b4"
ABI_CORRECTION_MAP="41d18bb183945877736797d39bfe69a6b2aad8f9"
SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
TORCH_MANIFEST="39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46"
HERE=Path(__file__).resolve().parent

def need(ok,message):
    if not ok: raise ValueError(message)

def sha(raw): return hashlib.sha256(raw).hexdigest()

def load(path,name,expected=None):
    path=Path(path);raw=path.read_bytes()
    need(expected is None or sha(raw)==expected,"fixed full source: "+str(path))
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

@contextlib.contextmanager
def abi(repository,*,replay=False):
    repository=Path(repository).resolve(strict=True)
    package=repository/"tests/generator_workspace32_abi59_ci_v1"
    names=("support","stage","native59","ci","pure59")
    previous={name:sys.modules.get(name) for name in names}
    try:
        S=load(package/"support.py","support",ABI_SUPPORT)
        sys.modules["support"]=S
        inputs=S.Inputs()
        inputs.bind(package/"support.py",ABI_SUPPORT)
        inputs.bind(package/"source-index.json",ABI_INDEX)
        modules={"support":S}
        for name in ("stage","native59","ci")+(("pure59",) if replay else ()):
            module=S.module(package/(name+".py"),name,inputs)
            sys.modules[name]=modules[name]=module
        modules["ci"].inspect_own_sources(repository,inputs)
        modules["admission_inputs"]=inputs.finish()
        yield modules
    finally:
        for name,value in previous.items():
            if value is None: sys.modules.pop(name,None)
            else: sys.modules[name]=value

@contextlib.contextmanager
def qualifier(S,package,inputs):
    names=("admission","observe","processes","controls","client","reference")
    previous={name:sys.modules.get(name) for name in names}
    try:
        result={}
        for name in names[:4]:
            result[name]=sys.modules[name]=S.module(package/(name+".py"),name,inputs)
        result["run"]=S.module(package/"run.py","actual_original_generator131_successor",inputs)
        yield result
    finally:
        for name,value in previous.items():
            if value is None:sys.modules.pop(name,None)
            else:sys.modules[name]=value

def own_sources(S,inputs,expected_manifest):
    raw=inputs.bind(HERE/"source-index.json",expected_manifest)
    index=json.loads(raw)
    need(index["schema"]=="heptatorch.generator131.explicit-source-successor.v1","own explicit fixed index")
    need(index["file_count"]==len(index["files"]) and index["file_count"]>=4,"all own complete sources")
    S.fixed_members(HERE,index["files"],inputs,extras=("source-index.json",))
    for name in index["files"]:
        if name.endswith(".py"):
            compile(inputs.bind(HERE/name),str(HERE/name),"exec",dont_inherit=True,optimize=0)
    return dict(bytes=len(raw),sha256=sha(raw),files=len(index["files"]))

def rebind(S,rows,inputs):
    for name,row in rows.items():
        inputs.bind(name,row["sha256"])
        need(inputs.rows[str(Path(name).absolute())]==row,"complete actual physical input identity")

def process(S,path,inputs,command=None):
    request=json.loads(inputs.bind(path/"request.json"))
    receipt=json.loads(inputs.bind(path/"runner.json"))
    need(receipt["argv"]==request["argv"] and (command is None or request["argv"]==command),
         "exact actual command and request")
    need(receipt["started"] and receipt["pid"]>0 and receipt["exit_code"]==0
         and not receipt["forced_cleanup"] and not receipt.get("execution_error")
         and not receipt["cleanup_errors"] and not receipt["terminated_process_groups"]
         and not receipt["running_descendants_after_cleanup"],"successful complete actual process")
    for name in ("stdout","stderr"):
        raw=inputs.bind(path/("runner."+name),receipt[name+"_sha256"])
        need(receipt[name+"_EOF"] and len(raw)==receipt[name+"_bytes"],"complete actual captured stream")
    return receipt

def flags():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "real assertion-enabled -I -S -B")

