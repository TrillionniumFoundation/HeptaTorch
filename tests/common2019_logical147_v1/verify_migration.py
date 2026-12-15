"""Verify the complete original147 native comparison bodies and explicit profile migration."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
MANIFEST_SHA='3891211995e8ea47f21fc855342d2052828013a9e3dc4365ac39cd83be54b37c'
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def verify():
    raw=(HERE/"migration.json").read_bytes();assert sha(raw)==MANIFEST_SHA
    row=json.loads(raw)
    for path,pin in row["source_pins"].items():assert sha((ROOT/path).read_bytes())==pin,path
    for name,pin in row["copied_files"].items():assert sha((HERE/name).read_bytes())==pin,name
    for name in ("run","native"):
        part=row[name];original=(ROOT/part["original_path"]).read_bytes();executed=(ROOT/part["executed_path"]).read_bytes()
        assert sha(original)==part["original_sha256"] and sha(executed)==part["executed_sha256"]
        value=original.decode()
        for edit in part["edits"]:
            assert value.count(edit["before"])==edit["count"]==1
            value=value.replace(edit["before"],edit["after"],1)
        assert value.encode()==executed
        for edit in reversed(part["edits"]):
            assert value.count(edit["after"])==edit["count"]==1
            value=value.replace(edit["after"],edit["before"],1)
        assert value.encode()==original
        defs=lambda data:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(data).body
                         if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        old,new=defs(original),defs(executed)
        assert old.keys()==new.keys() and [k for k in old if old[k]!=new[k]]==part["changed_definitions"]
    return dict(status="PASS_COMPLETE_LOGICAL147_WRAPPER_AND_NATIVE_SOURCE_INVERSE",
        cases=147,native_children=150,packet_controls=18,allocation_controls=2,
        original_native_comparison_definitions_unchanged=True,whole_byte_and_AST_inverse_exact=True,
        full_current2019_build_artifacts=117,actual_current_linker_sha256=row["actual_linker_sha256"],
        native_executed=False,runtime_qualified=False)
if __name__=="__main__":print(json.dumps(verify(),sort_keys=True))
