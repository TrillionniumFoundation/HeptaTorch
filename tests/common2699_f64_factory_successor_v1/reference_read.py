"""Entire original reference/process reader with an explicit four-case body inverse."""
import ast
import gzip
import json
from pathlib import Path
import binding
import cases
import model

HERE, ROOT, need, sha = binding.HERE, binding.ROOT, binding.need, binding.sha
ORIGINAL = ROOT / "tests/unified_retained_unary_coexistence_v1/support.py"

def identity(path):
    value=binding.identity(path)
    return {k:value[k] for k in ("bytes","sha256")}

def validate_case(sample, actual):
    need(actual["id"]==sample["id"] and actual["input_sha256"]==cases.digest(sample)
         and actual["actual_torch_executed"] is True
         and actual["host_operator_results_or_gradients_calculated"] is False
         and actual["native_public_capability_and_Python_wrapper_identity_equated"] is False,
         "one entire literal case and actual-only Torch result")
    initial, original = actual["initial"], actual["factory_before_requires_grad"]
    model.check_reference_value(initial);model.check_reference_value(original)
    need(original["snapshot"]==initial["snapshot"]==cases.snapshot(sample["input"])
         and not original["identity"]["requires_grad"] and initial["identity"]["requires_grad"],
         "exact original F64 factory words plus true differentiable leaf")
    changed=dict(original["identity"]);changed["requires_grad"]=True
    need(changed==initial["identity"],"requires_grad_ only changes the actual requires flag")
    seeds=actual["seeds_before"]
    need(len(seeds)==3 and seeds==actual["seeds_after"],"all three complete actual seed states unchanged")
    for recipe,seed in zip(sample["seeds"],seeds):
        model.check_reference_value(seed)
        need(seed["snapshot"]==cases.snapshot(recipe) and not seed["identity"]["requires_grad"],
             "entire literal noAD F64 seed")
    need(len({v["identity"]["tensor_impl"] for v in [initial]+seeds})==4
         and len({v["identity"]["storage_impl"] for v in [initial]+seeds})==4,
         "four independently owned actual input Tensors/Storages")
    retention=actual["retention"]
    need(len(retention)==2 and all(row["repetition"]==i and row["status"]=="success"
         and row["before"]==row["after"]==dict(leaf=initial,gradient=None,held=[])
         for i,row in enumerate(retention)), "both actual leaf retain_grad no-ops")
    rows=actual["results"]
    need(actual["calls"]==len(rows)==5 and [row["action"] for row in rows]==sample["actions"]
         and all(row["status"]=="success" and row["native_status"]==0 for row in rows),
         "all five original new-contract events and their exact order")
    need(actual["backwards"]==[rows[i] for i in (0,1,3)],"complete original three backward observations")
    for row in rows:
        for side in ("before","after"):
            if side not in row: continue
            state=row[side]
            need(set(state)=={"leaf","gradient","held"} and state["leaf"]==initial,
                 "entire actual leaf remains unchanged at every recorded step")
            for value in [state["gradient"]]+state["held"]:
                if value is not None:
                    model.check_reference_value(value)
                    need(not value["identity"]["requires_grad"],"actual gradient is noAD")
    first, second, third = [rows[i]["gradient"] for i in (0,1,3)]
    for value in (first,second,third):
        model.check_reference_value(value)
        need(not value["identity"]["requires_grad"],"complete noAD actual gradient")
    need(rows[0]["same_previous_gradient_tensor"] is None
         and rows[1]["same_previous_gradient_tensor"] is True
         and rows[3]["same_previous_gradient_tensor"] is False,
         "actual initial/existing/new gradient object relations")
    fields=("tensor_impl","storage_impl","tensor_data_ptr","storage_data_ptr")
    need(all(first["identity"][key]==second["identity"][key] for key in fields)
         and all(third["identity"][key]!=second["identity"][key] for key in fields),
         "actual in-place accumulation followed by independently owned replacement")
    need(rows[0]["before"]==dict(leaf=initial,gradient=None,held=[])
         and rows[0]["after"]==dict(leaf=initial,gradient=first,held=[first])
         and rows[1]["before"]==rows[0]["after"]
         and rows[1]["after"]==dict(leaf=initial,gradient=second,held=[second])
         and rows[2]["before"]==rows[1]["after"]
         and rows[2]["after"]==dict(leaf=initial,gradient=None,held=[second])
         and rows[3]["before"]==rows[2]["after"]
         and rows[3]["after"]==dict(leaf=initial,gradient=third,held=[second,third])
         and rows[4]["before"]==rows[3]["after"], "all complete actual state transitions")
    release=rows[4]
    need(release["leaf_wrapper_collected"] is True and release["held_after_leaf_release"]==[second,third],
         "both full gradients actually survive source wrapper release")
    expected={"leaf","seed0","seed1","seed2","gradient0","gradient1"}
    if sample["lifetime"]=="private-gradient-republish":
        private=release["private"]
        need(private["original_gradient"]==private["republished_gradient"]==third
             and type(private["wrapper_alive_before_republication"]) is bool
             and private["tensor_impl_and_storage_identity_preserved"] is True
             and private["Python_wrapper_to_native_capability_lifetime_equivalence_claimed"] is False,
             "actual private TensorImpl lifetime independent of Python wrapper/public capability")
        expected.add("republished_wrapper")
    else:
        need(sample["lifetime"]=="held-after-leaf" and release["private"] is None,
             "explicit held-after-leaf route")
    need(actual["watched_wrapper_names"]==actual["collected_wrapper_names"]==sorted(expected),
         "all actual explicitly watched wrappers eventually collected")

def derive():
    raw=ORIGINAL.read_bytes()
    fixed=json.loads((HERE/"source-lock.json").read_bytes())["fixed_sources"][str(ORIGINAL.relative_to(ROOT))]
    need(binding.bytes_identity(raw)==fixed,"whole frozen original process/reference reader")
    source=raw.decode();lines=source.splitlines(keepends=True)
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=="read_reference")
    original="".join(lines[node.lineno-1:node.end_lineno])
    start=original.index("    for sample, actual in zip(rows, observed):\n")
    end=original.index("    need(initial == ",start)
    old_loop=original[start:end]
    new_loop="    for sample, actual in zip(rows, observed):\n        validate_case(sample, actual)\n"
    edits=[
        ('heptatorch.common2671.retained-coexistence.reference.v1',
         'heptatorch.common2699.f64-factory-successor.reference.v1',1),
        ('and report["cases"] == fixed["cases"] == len(rows) == 8',
         'and report["cases"] == fixed["cases"] == len(rows) == 4',1),
        ('and report["calls"] == report["success_calls"] == fixed["calls"] == 40',
         'and report["calls"] == report["success_calls"] == fixed["calls"] == 20',1),
        ('len({row["id"] for row in observed}) == 8','len({row["id"] for row in observed}) == 4',1),
        (old_loop,new_loop,1),
        ('actual_cases=8, actual_logical_not_calls=40,\n                                actual_backward_calls=16, actual_retention_calls=32,',
         'actual_cases=4, actual_events=20,\n                                actual_backward_calls=12, actual_retention_calls=8,',1),
    ]
    derived=original
    for before,after,count in edits:
        need(derived.count(before)==count and after not in derived,"complete reference-reader substitution")
        derived=derived.replace(before,after)
    restored=derived
    for before,after,count in reversed(edits):
        need(restored.count(after)==count,"exact reference-reader inverse cardinality")
        restored=restored.replace(after,before)
    need(restored==original,"entire original reference/process/member/source/EOF reader restored")
    return derived,dict(original_path=str(ORIGINAL.relative_to(ROOT)),original_file=fixed,
        complete_original_function=binding.bytes_identity(original.encode()),
        effective_function=binding.bytes_identity(derived.encode()),whole_original_function_inverse=True,
        original_loaded_members_rehashed_from_actual_current_files=True,
        original_all_source_argv_process_two_EOF_and_gzip_EOF_predicates_unchanged=True,
        edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits])

derived, DERIVATION=derive()
pin=binding.load(ROOT/"tests/rankn_float_unary_v1/reference_identity.py","f64_factory_exact_reference_members")
scope=dict(Path=Path,gzip=gzip,json=json,HERE=HERE,ROOT=ROOT,cases=cases,pin=pin,
           identity=identity,sha=sha,need=need,validate_case=validate_case)
exec(compile(derived,str(HERE/"derived-reference-reader.py"),"exec"),scope)
read_reference=scope["read_reference"]
