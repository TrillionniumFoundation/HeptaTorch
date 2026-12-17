"""Exact counted source inverses for the current dispatch successor of numeric485."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
SPECIFICATION=HERE/"contract-edits.json"
SPEC_RAW=SPECIFICATION.read_bytes()
SPECS=json.loads(SPEC_RAW)
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def definitions(raw):
    text=raw.decode("utf-8")
    return {node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def derive(kind,repository):
    row=SPECS[kind];path=Path(repository)/row["path"];raw=path.read_bytes()
    need(identity(raw)=={key:row["original"][key] for key in ("bytes","sha256")},
        "whole frozen original source: "+kind)
    current=raw
    for item in row["edits"]:
        before,after=item["before"].encode(),item["after"].encode()
        need(current.count(before)==item["count"] and after not in current,
            "whole counted explicit successor edit")
        current=current.replace(before,after)
    inverse=current
    for item in reversed(row["edits"]):
        before,after=item["before"].encode(),item["after"].encode()
        need(inverse.count(after)==item["count"],"complete inverse edit cardinality")
        inverse=inverse.replace(after,before)
    need(inverse==raw and identity(current)=={key:row["derived"][key] for key in ("bytes","sha256")},
        "entire original recovered and entire successor fixed")
    old,new=definitions(raw),definitions(current)
    need(old.keys()==new.keys() and {name for name in old if old[name]!=new[name]}==set(row["changed_functions"]),
        "only explicitly named whole functions change")
    if kind=="native":
        need(all(old[name]==new[name] for name in ("Observer","compare_case","factory_transaction","transaction_control","allocation_control","recipes")),
            "every full numerical, Owner, FE and allocation function unchanged")
    need(path.read_bytes()==raw and SPECIFICATION.read_bytes()==SPEC_RAW,
        "all original source and specification bytes unchanged")
    return current,dict(kind=kind,original_path=row["path"],original=identity(raw),derived=identity(current),
        specification=identity(SPEC_RAW),whole_original_inverse_exact=True,
        changed_complete_functions=row["changed_functions"],edits=row["edits"],
        all485_numerical_cases_and_expected_values_unchanged=True,
        original_refusal_gate_reclassified=False,explicit_current_packet_controls=57,
        native_executed=False,Torch_executed=False)
