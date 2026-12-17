"""Exact coordinator successor: create the required original process directory; preserve all original predicates."""
import ast,hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=Path("/tmp/HeptaTorch-common2778-desktop-discovery-inputs-v1/run.py")
def need(x,m):
    if not x:raise ValueError(m)
def pin(p):
    p=Path(p);a=p.stat();raw=p.read_bytes();b=p.stat()
    need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"complete unchanged source")
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def derive():
    raw=ORIGINAL.read_bytes();copy=(HERE/"original-run.py").read_bytes()
    proof=json.loads((HERE/"source-inverse.json").read_bytes())
    need(raw==copy and len(raw)==proof["original_bytes"] and hashlib.sha256(raw).hexdigest()==proof["original_sha256"],"whole original failed coordinator retained")
    effective=raw.decode()
    for a,b in proof["edits"]:
        need(effective.count(a)==1,"exact forward boundary");effective=effective.replace(a,b)
    inverse=effective
    for a,b in reversed(proof["edits"]):
        need(inverse.count(b)==1,"exact reverse boundary");inverse=inverse.replace(b,a)
    need(inverse.encode()==raw and len(effective.encode())==proof["effective_bytes"]
      and hashlib.sha256(effective.encode()).hexdigest()==proof["effective_sha256"],"entire original file inverse")
    def functions(s):
        return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    left=functions(raw.decode());right=functions(effective)
    need(set(left)==set(right) and [k for k in left if left[k]!=right[k]]==["main"],"only coordinator main setup/custody changes")
    compile(effective,str(HERE/"effective-run.py"),"exec",dont_inherit=True)
    return effective,proof
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"isolated full source and execution predicates")
    effective,proof=derive()
    frozen={str(HERE/n):pin(HERE/n) for n in ("run.py","original-run.py","source-inverse.json")}
    frozen[str(ORIGINAL)]=pin(ORIGINAL)
    if sys.argv[1:]==["--source-check"]:
        print(json.dumps(dict(status="PASS_WHOLE_ORIGINAL_COORDINATOR_INVERSE_SOURCE_ONLY",proof=proof,source_inputs=frozen,native_or_Torch_executed=False)),flush=True);return
    module=types.ModuleType("complete_original_discovery_explicit_process_directory_successor")
    module.__file__=str(ORIGINAL);module.EXPLICIT_OUTER_SOURCES=frozen
    exec(compile(effective,str(HERE/"effective-run.py"),"exec",dont_inherit=True),module.__dict__)
    module.main()
    need(all(pin(p)==value for p,value in frozen.items()),"all actual explicit coordinator sources unchanged")
if __name__=="__main__":main()
