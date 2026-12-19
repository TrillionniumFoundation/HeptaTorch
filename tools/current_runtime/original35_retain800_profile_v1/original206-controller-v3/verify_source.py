"""Verify complete v2 history and every explicit v3 source edit."""
import ast,hashlib,json,types
from pathlib import Path
def need(value,message):
    if not value:raise ValueError("original206 complete v3 source inverse: "+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def definitions(raw):
    text=raw.decode();return {n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body
                            if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def verify(root):
    root=Path(root);basis=root/"basis-v2"
    module=types.ModuleType("complete_previous206_source_inverse");module.__file__=str(basis/"verify_source.py")
    exec(compile((basis/"verify_source.py").read_bytes(),module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    previous=module.verify(basis)
    lock=json.loads((basis/"source-lock.json").read_bytes())
    need({p.relative_to(basis).as_posix()for p in basis.rglob("*")if p.is_file()}=={r["path"]for r in lock["files"]}|{"source-lock.json"},"whole closed v2 package")
    for row in lock["files"]:
        need(pin((basis/row["path"]).read_bytes())=={k:row[k]for k in("bytes","sha256")},"complete previous source: "+row["path"])
    rows=json.loads((root/"complete-v2-to-v3-inverses.json").read_bytes())["files"]
    result=[]
    for row in rows:
        old=(root/row["original"]).read_bytes();new=(root/row["derived"]).read_bytes()
        need(pin(old)==row["original_pin"]and pin(new)==row["derived_pin"],"whole declared source identities")
        value=old
        for edit in row["edits"]:
            before=edit["before"].encode();after=edit["after"].encode();need(before!=after and value.count(before)==edit["count"],"whole explicit forward anchor")
            value=value.replace(before,after,edit["count"])
        need(value==new,"entire forward result")
        for edit in reversed(row["edits"]):
            before=edit["before"].encode();after=edit["after"].encode();need(value.count(after)==edit["count"],"whole explicit inverse anchor")
            value=value.replace(after,before,edit["count"])
        need(value==old,"entire inverse result")
        od,nd=definitions(old),definitions(new);need(od.keys()==nd.keys(),"unchanged definition inventory")
        changed={k for k in od if od[k]!=nd[k]}
        need(changed==({"prepare"}if row["derived"]=="prepare_execution_routes_v1.py"else{"main"}),"only the explicit entry function is derived")
        result.append(dict(original=row["original"],derived=row["derived"],whole_forward_and_inverse_exact=True,changed_definitions=sorted(changed),edits=len(row["edits"])))
    old=(basis/"prepare_execution_header_v1.py").read_bytes();new=(root/"prepare_execution_routes_v1.py").read_bytes()
    need(definitions(old)["source_transition"]==definitions(new)["source_transition"],"complete original source_transition unchanged")
    for retained in (b'need(len(hooks) == 1 and hooks[0].decode() in current_bodies, "one actual command unary delegation hook")',
                     b'need(command_guard.count("native_parameterized_leaky_unary") == 3, "all three original command hook guards")'):
        need(old.count(retained)==new.count(retained)==1,"original hook and command-guard assertions unchanged")
    need((root/"basis-process.py").read_bytes()==(basis/"basis-process.py").read_bytes(),"entire original process supervisor unchanged")
    return dict(status="PASS_ALL_COMPLETE_V2_AND_V3_SOURCE_INVERSES_ONLY",previous=previous,files=result,
                complete_original_source_transition_unchanged=True,original_command_guard_assertions_preserved=True,
                actual_compiled_source_or_image_changed=False,original_request_domain_qualification_granted=False,
                numerical_qualification_transferred=False)
