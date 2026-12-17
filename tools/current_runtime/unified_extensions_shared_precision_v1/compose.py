#!/usr/bin/env python3
"""Source-only final layer sharing the same frozen DD tanh across AD and noAD."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
NAME = "trans64_2448_tanh"
KEYS = ("precision-source", "precision-package", "shared-source", "shared-package",
        "base", "fma", "precise", "base-package", "fma-package", "precise-package",
        "extension-parent", "original2504", "ancestor2414", "reconstruction-repository")
PRECISION = "2de50359ea6aa46e24893ba7ef486be54cb6b021d19224d171ad1917ee104b11"
SHARED = "ca7535e6fd73852217afca625a49c5dba183f2ddee771592d436b41eccb2f33f"

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value

def compose(configuration, output):
    need(set(configuration) == set(KEYS), "complete explicit composition configuration")
    paths = {name: Path(value).resolve(strict=True) for name, value in configuration.items()}
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = {}
    report = dict(schema="heptatorch.unified-extensions-shared-precision.source-admission.v1",
        status="FAIL_INCOMPLETE_SOURCE_ONLY_COMPOSITION", source_only=True,
        native_executed=False, Torch_executed=False, native_qualified=False,
        numerical_qualification_transferred=False, default_runtime_changed=False,
        original_strict_AD597_failures_preserved=True, strict_MKL_parity_claimed=False,
        actual_requires_grad_forward_parity_qualified=False, full_pytorch_rewrite_complete=False,
        complete_configuration={key:str(paths[key]) for key in KEYS})
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        need(path.is_file() and not path.is_symlink(), "ordinary complete source input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
        need(all(getattr(before,k) == getattr(after,k) for k in fields) and len(raw) == before.st_size,
             "every whole source input stable")
        pin = identity(raw)
        need(expected is None or pin == expected, "whole fixed source input")
        need(inputs.setdefault(str(path), pin) == pin, "repeated complete source input agrees")
        return raw
    try:
        for path in sorted(HERE.iterdir()):
            if path.is_file():
                capture(path)
        lock = json.loads(capture(HERE/"source-lock.json"))
        for label in ("precision", "shared"):
            package = paths[label+"-package"]
            pins = lock["packages"][label]
            need({p.name for p in package.iterdir() if p.is_file()} == set(pins),
                 "complete exact frozen producer package: "+label)
            for name, pin in pins.items():
                raw = capture(package/name, pin)
                if name.endswith(".py"):
                    ast.parse(raw)
                    compile(raw,str(package/name),"exec")
        m = module(paths["precision-package"]/"compose.py", "unified_shared_exact_precision_producer")
        base = module(paths["base-package"]/"compose.py", "unified_shared_exact_base_producer")
        h = module(paths["base-package"]/"source-checker.py", "unified_shared_exact_source_checker")
        parent = capture(paths["precision-source"], lock["precision_source"])
        shared = capture(paths["shared-source"], lock["shared_donor_source"])
        need(identity(parent)["sha256"] == PRECISION and identity(shared)["sha256"] == SHARED,
             "exact whole unified2611 and shared2475 donor")
        produced, prior = m.compose(paths["base"], paths["fma"], paths["precise"],
            paths["base-package"],paths["fma-package"],paths["precise-package"],
            paths["extension-parent"],paths["original2504"],paths["ancestor2414"],
            paths["reconstruction-repository"], output/"precision-reconstruction")
        need(produced == parent and prior["status"] == "PASS_SOURCE_ONLY_UNIFIED_FMA_PRECISE_DONOR_INVERSES"
             and prior["complete_base_inverse"] and prior["complete_precise_donor_projection"],
             "entire original13-stage producer and every original source inverse executed")
        report["precision_reconstruction"] = prior
        for path,pin in prior["inputs"].items():
            capture(path,pin)
        capture(output/"precision-reconstruction/source-admission.json")
        reproduced, kernels, original = m.original_compose(paths["shared-package"],"shared",paths["precise"])
        need(reproduced == shared and original["complete_parent_inverse"]
             and original["changed_functions"] == [NAME] and not original["added_functions"]
             and original["parent"]["sha256"] == m.PRECISE_SHA,
             "complete original shared-dispatch producer actually reexecuted")
        for path,pin in original["inputs"].items():
            capture(path,pin)
        report["original_shared_producer"] = original
        (output/"original-shared-source-admission.json").write_bytes(encoded(original))
        (output/"reconstructed-shared2475.hepta").write_bytes(reproduced)
        before, donor, old_donor = h.functions(parent),h.functions(shared),h.functions(capture(paths["precise"]))
        need(len(before) == 2611 and len(donor) == len(old_donor) == 2475, "complete function populations")
        need(before[NAME] == old_donor[NAME]
             and identity(before[NAME]) == original["original_dispatch"]
             and identity(donor[NAME]) == original["replacement_dispatch"],
             "whole exact original and shared noAD dispatch")
        need(donor[NAME] == kernels and original["edits"] == [
            dict(name=NAME,before=before[NAME].decode(),after=donor[NAME].decode(),occurrences=1)],
             "entire original shared dispatch edit, not reconstructed instructions")
        source = m.once(parent,before[NAME],donor[NAME],"whole final shared tanh dispatch")
        inverse = m.once(source,donor[NAME],before[NAME],"entire unified2611 parent inverse")
        need(inverse == parent, "entire previous unified source restored exactly")
        after = h.functions(source)
        need(list(after) == list(before) and len(after) == 2611, "same complete function inventory and order")
        changed = [name for name in before if before[name] != after[name]]
        need(changed == [NAME], "only one complete native dispatch changes")
        base.check_ssa_and_calls(NAME,after[NAME],after,h)
        need(h.external(after) == h.external(before) == h.external(donor), "no new external runtime dependencies")
        need(base.router_census(after) == base.router_census(before), "entire explicit unified protocol unchanged")
        closure = m.scalar_closure(after,(NAME,),h)
        need(closure == m.scalar_closure(donor,(NAME,),h), "entire shared scalar native dependency graph")
        for name in closure:
            need(after[name] == donor[name], "every complete shared dependency is original donor bytes")
        for name in m.SELECTED:
            need(after[name] == before[name] == donor[name], "exact AD/FMA/DD implementation preserved")
        projection = m.project_complete2475(shared,source,h)
        need(projection["complete_source_projection"] and projection["source"] == identity(shared),
             "entire shared2475 donor recovered from actual candidate functions")
        preserved = ["tensor_row_release","gradient_assign","backward_execute","strided60015_node_valid",
            "dtype_original_graph_node_release","u1542_rankn_adview_or_original_descriptor_valid","command"]
        for name in preserved:
            need(after[name] == before[name], "full merged lifecycle/protocol function unchanged: "+name)
        readonly = base.module(paths["reconstruction-repository"]/
            "tools/current_runtime/rankn_readonly_validation_v1/compose.py","unified_shared_original_readonly")
        contract = json.loads(capture(paths["reconstruction-repository"]/
            "tests/common2019_original35_v1/source-contract.json"))
        original_closures = readonly.readonly_closures(after,contract,h)
        roots = ("strided60015_node_valid",*base.READONLY_HELPERS.values())
        allowlist = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
        extra = readonly.readonly_closures(after,{"readonly_closures":
            {name:{"opcodes":allowlist} for name in roots}},h)
        need(prior["readonly_closures"]["original"] == original_closures
             and prior["readonly_closures"]["additional"] == extra,
             "all original and new readonly closures retain complete original opcode allowlists")
        report.update(status="PASS_SOURCE_ONLY_UNIFIED_SHARED_TANH_DONOR_INVERSES",
            source=identity(source),source_sha256=identity(source)["sha256"],source_bytes=len(source),
            functions=len(after),parent=identity(parent),shared_donor=identity(shared),
            complete_parent_inverse=True,complete_shared_donor_projection=True,
            source_composition_stages=14,changed_functions=changed,added_functions=[],removed_functions=[],
            unchanged_parent_functions=len(before)-1,whole_parent_inverse=identity(inverse),
            original_shared_producer_actually_reexecuted=True,shared_donor_projection=projection,
            scalar_dependency_closure=closure,no_new_externals=True,
            lifecycle_and_protocol_functions_unchanged=preserved,
            readonly_closures=dict(original=original_closures,additional=extra),
            noAD_forward_semantics_changed=True,AD_forward_and_backward_byte_identical=True,
            same_complete_DD_function_reached_by_both_source_paths=True,
            includes_complete_extensions2537_and_retained2504=True,
            retained_opcode=60024,layout_opcode=60021,strict_MKL_parity_status="OPEN_ORIGINAL_FAIL",
            observed_previous_separate_path_parity="FAIL_REQUIRES_GRAD_FORWARD_PARITY_ON_EXACT2475",
            new_same_image_forward_parity_and_all_numerical_gates_pending=True)
        (output/"aggregate.hepta").write_bytes(source)
        for path,pin in list(inputs.items()):
            need(identity(capture(path)) == pin, "every full source input unchanged after composition")
        report["all_complete_inputs_unchanged"] = True
    except BaseException as error:
        report.update(status="FAIL_SOURCE_ONLY_UNIFIED_SHARED_TANH_COMPOSITION",
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        raise
    finally:
        report["inputs"] = inputs
        (output/"source-admission.json").write_bytes(encoded(report))
    return source,report

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--configuration",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.dont_write_bytecode,"assertions on and no producer cache writes")
    configuration=json.loads(args.configuration.read_bytes())
    _,report=compose(configuration,args.output)
    print(json.dumps({k:report[k] for k in ("status","source","functions","complete_parent_inverse",
        "complete_shared_donor_projection","native_executed","strict_MKL_parity_claimed")},sort_keys=True))
if __name__=="__main__":
    main()
