"""Pure source derivation and six original Range header controls; no network."""
import ast,hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(x,m):
    if not x:raise ValueError(m)
def main():
    original=(HERE/"original-range.py").read_bytes()
    need(hashlib.sha256(original).hexdigest()=="510e73ce85bf55589c3f48df738630af59af54eef9d21538c3989f117f2bbf70","whole fixed original Range producer")
    edits=json.loads((HERE/"range-changes.json").read_bytes())
    text=original.decode()
    for a,b in edits:
        need(text.count(a)==1 and b not in text,"unique forward source edit")
        text=text.replace(a,b)
    actual=(HERE/"numpy-range.py").read_bytes()
    need(text.encode()==actual,"whole exact NumPy transport source")
    inv=text
    for a,b in reversed(edits):
        need(inv.count(b)==1,"unique reverse source edit");inv=inv.replace(b,a)
    need(inv.encode()==original,"complete original Range producer inverse")
    old={n.name:ast.get_source_segment(original.decode(),n) for n in ast.parse(original).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    new={n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    need(set(new)-set(old)=={"retry_part"} and set(old)<=set(new),"one explicit finite-attempt helper")
    need([n for n in old if old[n]!=new[n]]==["worker","execute"],"original response/download/whole-hash/resource helpers unchanged")
    compile(text,str(HERE/"numpy-range.py"),"exec",dont_inherit=True)
    s=importlib.util.spec_from_file_location("fixed_numpy_range",HERE/"numpy-range.py")
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    need(m.PROFILE["parent_deadline_seconds"]==900 and m.PROFILE["per_socket_timeout_seconds"]==45
      and m.PROFILE["startup_disk_bytes"]==3<<30 and m.PROFILE["startup_memory_bytes"]==3<<30
      and m.PROFILE["running_disk_reserve_bytes"]==2<<30 and m.PROFILE["running_memory_reserve_bytes"]==2<<30,"original three/two GiB floors and finite transport deadline")
    m.check()
    out=HERE/"source-check";out.mkdir(exist_ok=False)
    rows={p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(HERE.iterdir()) if p.is_file()}
    proof=dict(status="PASS_WHOLE_ORIGINAL_RANGE_INVERSE_AND_SIX_HEADER_CONTROLS",original_bytes=len(original),
      original_sha256=hashlib.sha256(original).hexdigest(),effective_bytes=len(actual),effective_sha256=hashlib.sha256(actual).hexdigest(),
      changes=edits,unchanged_original_download_part=True,source_inputs=rows,HTTP_requests=0,Oracle_qualification=False)
    (out/"report.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
if __name__=="__main__":main()
