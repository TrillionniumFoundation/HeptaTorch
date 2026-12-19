"""Execute every complete v3 inverse before the single current physical profile pin."""
import ast, hashlib, json, types
from pathlib import Path
def need(value, message):
    if not value:
        raise ValueError("original206 physical profile v4: " + message)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def definitions(raw):
    text=raw.decode()
    return {node.name: ast.get_source_segment(text,node) for node in ast.parse(text).body
            if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
def verify(root):
    root=Path(root);basis=root/"basis-v3"
    lock=json.loads((basis/"source-lock.json").read_bytes())
    need({p.relative_to(basis).as_posix() for p in basis.rglob("*") if p.is_file()}
         =={row["path"] for row in lock["files"]}|{"source-lock.json"},"complete closed original28 source files")
    for row in lock["files"]:
        need(pin((basis/row["path"]).read_bytes())=={k:row[k] for k in("bytes","sha256")},"entire original v3 source")
    old=types.ModuleType("original206_complete_v3_inverse_for_physical_v4")
    old.__file__=str(basis/"verify_source.py")
    exec(compile((basis/"verify_source.py").read_bytes(),old.__file__,"exec",dont_inherit=True,optimize=0),old.__dict__)
    previous=old.verify(basis)
    need(previous["status"]=="PASS_ALL_COMPLETE_V2_AND_V3_SOURCE_INVERSES_ONLY","entire original v2/v3 gates execute")
    raw=(root/"physical-profile-pin-inverse.json").read_bytes();inverse=json.loads(raw)
    before=(basis/"run_prepare.py").read_bytes();after=(root/"run_prepare.py").read_bytes()
    need(pin(before)==inverse["original"] and pin(after)==inverse["derived"],"both complete physical pin source endpoints")
    need(len(inverse["edits"])==1,"one explicit whole source pin edit")
    edit=inverse["edits"][0];left=edit["before"].encode();right=edit["after"].encode()
    need(left==b'PROFILE="e8b9db3ec4397f9d28134242ea7ee43056c16c2f213a31e5a131ea59ec54eb6a"'
         and right==b'PROFILE="9f0763d43bf2651b7168c3fcc13be1029ff1d120f0662e8304b3b5a5c2c49d0c"'
         and edit["count"]==before.count(left)==after.count(right)==1,"only the actual complete fresh profile pin changes")
    need(before.replace(left,right)==after and after.replace(right,left)==before,"whole forward and inverse")
    need(definitions(before)==definitions(after),"every original entry body and assertion remains exact")
    retained=[]
    for row in lock["files"]:
        name=row["path"]
        if name in("run_prepare.py","verify_source.py"):
            continue
        need((root/name).read_bytes()==(basis/name).read_bytes(),"every other complete v3 source is unchanged")
        retained.append(name)
    return dict(status="PASS_ALL_COMPLETE_V2_V3_INVERSES_AND_SINGLE_PHYSICAL_PROFILE_PIN_ONLY",
                previous=previous,whole_profile_pin_inverse=pin(raw),unchanged_files=retained,
                every_original_entry_body_unchanged=True,original206_and_35_and_F64_denominators_unchanged=True,
                original1200_child_and3600_outer_unchanged=True,actual_compiled_source_or_image_changed=False,
                numerical_qualification_transferred=False)
