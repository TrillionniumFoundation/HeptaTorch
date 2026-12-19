"""Verify whole selected consumers and the unchanged observation/request methods."""
import ast
import copy
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()

def need(ok,message):
    if not ok:
        raise ValueError("complete selected factory consumer: "+message)

def node(raw,name):
    tree=ast.parse(raw)
    values=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name]
    need(len(values)==1,"exactly one full selected AST node")
    value=values[0]
    return b"".join(raw.splitlines(keepends=True)[value.lineno-1:value.end_lineno])

def admit(repository,legacy,inputs,policy):
    proof=json.loads(inputs.bind(HERE/policy["consumer_binding_proof"]))
    inverse=json.loads(inputs.bind(HERE/"runner-inverse.json"))
    current=inputs.bind(HERE/"run.py",inverse["derived_sha256"])
    for edit in reversed(inverse["replacements"]):
        before,after=edit["before"].encode(),edit["after"].encode()
        need(current.count(after)==edit["count"],"complete unique runner inverse site")
        current=current.replace(after,before,edit["count"])
    previous=inputs.bind(HERE/"basis-v1/run.py",inverse["original_sha256"])
    need(current==previous,"every original v1 check and reference admission byte restored")
    original_policy=json.loads(inputs.bind(HERE/"basis-v1/policy.json"))
    restored=copy.deepcopy(policy)
    del restored["consumer_binding_proof"]
    del restored["source_basis_status"]
    for table in ("original_sources","legacy_sources"):
        for old,new in (
            ("tests/original35_f64_grad_factory_control/reader.py","tests/f64_grad_factory_control/reader.py"),
            ("tests/original35_f64_grad_factory_control/cases.py","tests/f64_grad_factory_control/cases.py"),
        ):
            restored[table][old]=restored[table].pop(new)
        for pair in proof["pairs"]:
            restored[table][pair["path"]]=pair["before"]
    need(restored==original_policy,"complete old source policy reconstructed, including its original failure")
    result=[]
    for pair in proof["pairs"]:
        old=inputs.bind(HERE/pair["before_file"],pair["before"]["sha256"])
        new=inputs.bind(HERE/pair["after_file"],pair["after"]["sha256"])
        need(len(old)==pair["before"]["bytes"] and len(new)==pair["after"]["bytes"],
             "complete historical and selected source extents")
        for root in (repository,legacy):
            need(inputs.bind(root/pair["path"],pair["after"]["sha256"])==new,
                 "both full independent current copies equal the saved selected source")
        unchanged={}
        for name in pair["unchanged_whole_nodes"]:
            a,b=node(old,name),node(new,name)
            need(a==b,"all original observation or request statements retained: "+name)
            unchanged[name]=dict(bytes=len(a),sha256=sha(a))
        old_tree=ast.parse(old);new_tree=ast.parse(new)
        old_names={n.name for n in old_tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        new_names={n.name for n in new_tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        need(old_names==new_names,"complete old function and class population retained")
        changed=sorted(name for name in old_names if node(old,name)!=node(new,name))
        result.append(dict(path=pair["path"],historical=pair["before"],selected=pair["after"],
                           identical_whole_nodes=unchanged,other_changed_whole_nodes=changed,
                           both_original_and_selected_whole_files_retained=True))
    return dict(schema=proof["schema"],status="PASS_COMPLETE_SELECTED_SOURCE_BINDING_ONLY",
                source_sha256=proof["source_sha256"],native_sha256=proof["native_sha256"],
                pairs=result,whole_v1_runner_and_policy_inverse_exact=True,
                no_selected_consumer_modified=True,existing_semantic_controls_retained=True,
                numerical_qualification=False)
