"""Complete desktop producer census and exact original CI inverse."""
import ast
import hashlib
import json
from pathlib import Path
import stat
HERE=Path(__file__).resolve().parent
BASIS="c7b7a460ffee1beefd28183f679d3a1079033389be06dff67bcf116da4e685d2"
DERIVED="27bc98878fa5a990a6f8beb07b5f4d9084e0918939d11ec017253b06d84b5c32"

def need(ok,message):
    if not ok:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def identity(path):
    path=Path(path).resolve(strict=True);before=path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"one physical producer input")
    raw=path.read_bytes();after=path.stat()
    keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    fields={k:getattr(after,k) for k in keys}
    need(fields=={k:getattr(before,k) for k in keys},"whole stable producer input")
    return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode),physical=fields),raw

def derive():
    original=(HERE/"basis-ci.py").read_bytes()
    proof=json.loads((HERE/"whole-source-inverse.json").read_bytes())
    need(sha(original)==BASIS and proof["basis"]["sha256"]==BASIS,"entire fixed original CI source")
    actual=original
    for row in proof["edits"]:
        a,b=row["before"].encode(),row["after"].encode()
        need(actual.count(a)==row["count"] and b not in actual,"exact metadata-only edit count")
        actual=actual.replace(a,b)
    inverse=actual
    for row in reversed(proof["edits"]):
        a,b=row["before"].encode(),row["after"].encode()
        need(inverse.count(b)==row["count"],"exact complete original inverse count")
        inverse=inverse.replace(b,a)
    need(inverse==original and sha(actual)==DERIVED and actual==(HERE/"derived-desktop-ci.py").read_bytes(),
         "entire original source recovered and entire desktop derivative equal")
    old,new=ast.parse(original),ast.parse(actual)
    def calls(tree):
        return [ast.dump(n,include_attributes=False) for n in ast.walk(tree)
          if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and
             isinstance(n.func.value,ast.Name) and n.func.value.id=="S" and n.func.attr=="need"]
    need(calls(old)==calls(new),"every original qualification predicate byte-equivalent AST")
    def definitions(tree):
        return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(tree)
                if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    a,b=definitions(old),definitions(new)
    need(set(b)==set(a)|{"original_package"} and {k for k in a if a[k]!=b[k]}=={"main"},
         "only explicit desktop main metadata changes; original run/py and source-census bodies unchanged")
    return dict(whole_original_inverse_exact=True,original_need_ASTs_identical=True,
       original_need_calls=len(calls(old)),changed_original_functions=["main"],
       added_functions=["original_package"],original_run_py_and_source_census_unchanged=True,
       basis_sha256=BASIS,derived_sha256=DERIVED)

def verify(expected):
    row,raw=identity(HERE/"source-index.json");need(row["sha256"]==expected,"fixed whole desktop producer index")
    index=json.loads(raw)
    need(index["schema"]=="heptatorch.workspace32.desktop-original59-source.v1"
         and index["file_count"]==len(index["files"])==7,"all7 desktop producer sources")
    actual={p.name for p in HERE.iterdir() if p.is_file()}
    need(actual==set(index["files"])|{"source-index.json"} and
         all(not p.is_symlink() and p.is_file() for p in HERE.iterdir()),"exact complete desktop source census")
    result={str(HERE/"source-index.json"):row}
    for name,wanted in index["files"].items():
        row,raw=identity(HERE/name)
        need({k:row[k] for k in ("bytes","sha256","mode")}==wanted,"entire original desktop source and mode")
        if name.endswith(".py"):compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
        result[str(HERE/name)]=row
    return result,derive()
