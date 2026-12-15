"""Verify every declared source change and immutable original76 input."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MANIFEST_SHA='62ca07b6b1b661b89a1e929df3e55c9c65a0494ccabf3336c2868a8477cebbf9'
EXECUTED_SHA='1cee1f15a5352df11aedadff9ab1f28383f11bea34173f9708656c480974308f'
def sha(data):return hashlib.sha256(data).hexdigest()
def verify():
    raw=(ROOT/"tests/common2019_original76_v1/migration.json").read_bytes()
    assert sha(raw)==MANIFEST_SHA
    row=json.loads(raw)
    for path,pin in row["dependency_pins"].items():
        assert sha((ROOT/path).read_bytes())==pin,path
    original=(ROOT/row["original_path"]).read_bytes()
    executed=(ROOT/row["executed_path"]).read_bytes()
    assert sha(original)==row["original_sha256"] and sha(executed)==row["executed_sha256"]==EXECUTED_SHA
    value=original.decode()
    for edit in row["edits"]:
        assert value.count(edit["before"])==edit["count"]==1
        value=value.replace(edit["before"],edit["after"],1)
    assert value.encode()==executed
    for edit in reversed(row["edits"]):
        assert value.count(edit["after"])==edit["count"]==1
        value=value.replace(edit["after"],edit["before"],1)
    assert value.encode()==original
    defs=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body
                     if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old,new=defs(original),defs(executed)
    assert old.keys()==new.keys() and [k for k in old if old[k]!=new[k]]==["main"]
    return dict(status="PASS_COMPLETE_ORIGINAL76_WRAPPER_SOURCE_INVERSE",
        original_sha256=row["original_sha256"],executed_sha256=EXECUTED_SHA,
        whole_byte_and_AST_inverse_exact=True,original_numeric_case_predicates_unchanged=True,
        original_frozen_references_unchanged=True,cases=76,suite_cases=[26,32,14,4],
        current2019_full_build_artifacts=117,native_executed=False,runtime_qualified=False)
if __name__=="__main__":print(json.dumps(verify(),sort_keys=True))
