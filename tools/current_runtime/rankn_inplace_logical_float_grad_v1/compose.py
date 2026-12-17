#!/usr/bin/env python3
"""Preserve floating Tensor graph fields during logical_not_ forward mutation."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "fdf7008c06db3fb06f2342570721dafa473e23d8d7ff81d7de5e97760b47fa5b"
PREDECESSOR = "tools/current_runtime/rankn_inplace_logical_float_v1/compose.py"
COMMON = "tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
TARGET = "rankn_inplace_logical_float_tensor"
ORIGINAL_BODY = "b811e0b4035db086c206d2bb601e5d87032c5cdbf06321d72c8a4d465f94a11f"
ANCESTORS = ("parent2784", "parent2778", "parent2777", "parent2769", "parent2764", "parent2699", "parent2712")
OWN = ("compose.py", "build.py", "freeze_lock.py", "kernel.hepta", "inherited-inputs.json", "source-lock.json")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
EDITS = json.loads("[[\"  branch admitted noad(s,node,action) unsupported(s)\\nblock noad(na_s:mutbuf,na_node:u64,na_action:u64)\\n  pointer:u64 = call(na_s,na_node) {\\\"function\\\":\\\"dptr\\\"}\\n  grad_field:u64 = const() {\\\"value\\\":32}\\n  grad_at:u64 = int.add.wrap(pointer,grad_field)\\n  gradient:u64 = call(na_s,grad_at) {\\\"function\\\":\\\"getw\\\"}\\n  zero:u64 = const() {\\\"value\\\":0}\\n  no_gradient:bool = compare.eq(gradient,zero)\\n  branch no_gradient overlap(na_s,na_node,na_action) gradient_error(na_s)\\nblock overlap(ov_s:mutbuf,ov_node:u64,ov_action:u64)\\n\",\"  branch admitted overlap(s,node,action) unsupported(s)\\nblock overlap(ov_s:mutbuf,ov_node:u64,ov_action:u64)\\n\"],[\"block gradient_error(gr_s:mutbuf)\\n  gradient_code:u64 = const() {\\\"value\\\":5}\\n  gradient_result:u64 = call(gr_s,gradient_code) {\\\"function\\\":\\\"terror\\\"}\\n  ret(gradient_result)\\nblock failed()\\n\",\"block failed()\\n\"]]")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete source " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "unchanged complete source " + str(path))
    return raw


def module(path, name):
    before = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == before, "whole imported source unchanged")
    return result


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {row[1].decode(): row[0] for row in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "all unique complete HIA bodies")
    return result


def inherited():
    seed = json.loads(read(HERE / "inherited-inputs.json"))
    need(seed["schema"] == "heptatorch.inplace-logical-float-grad.inherited-inputs.v1"
         and seed["parent"]["sha256"] == PARENT, "whole fixed actual floating parent")
    captured = {}
    for relative, pin in seed["producer_files"].items():
        path = ROOT / relative
        need(identity(read(path)) == pin, "complete inherited producer " + relative)
        captured[str(path)] = pin
    for name, pin in seed["feature_files"].items():
        need(identity(read(HERE / name)) == pin, "complete fixed new producer " + name)
    return seed, captured


def source_paths():
    seed, unused = inherited()
    return tuple(sorted({HERE / name for name in OWN} | {ROOT / name for name in seed["producer_files"]}))


def assemble(parent):
    old = functions(parent)[TARGET]
    need(identity(old)["sha256"] == ORIGINAL_BODY, "whole original 3008-byte floating mutation entry")
    body = old
    for before, after in EDITS:
        a, b = before.encode(), after.encode()
        need(body.count(a) == 1, "one explicit whole grad-refusal removal")
        body = body.replace(a, b, 1)
        need(body.count(b) == 1, "one exact inverse site after specialization")
    inverse = body
    for before, after in reversed(EDITS):
        a, b = before.encode(), after.encode()
        need(inverse.count(b) == 1, "one unique complete inverse site")
        inverse = inverse.replace(b, a, 1)
    need(inverse == old, "every byte of the original floating entry recovered")
    need(body == read(HERE / "kernel.hepta") and functions(body) == {TARGET: body},
         "complete new HIA forward body equals the exact derivation")
    need(parent.count(old) == 1, "one complete original forward entry")
    proof = dict(original=identity(old), effective=identity(body), edits=EDITS,
        complete_original_body_inverse=True,
        existing_overlap_address_version_preflight_loop_and_commit_preserved=True,
        new_graph_operations_added=False, descriptor_graph_fields_written=False,
        backward_qualification_granted=False)
    return parent.replace(old, body, 1), proof


def dependency(common, parent, source):
    checker = common.module(ROOT / common.CHECKER, "float_grad_original_declarations")
    before, after = functions(parent), functions(source)
    declarations = checker.external(before)
    need(declarations == checker.external(after), "complete external interface unchanged")
    return common.closure(after, [TARGET], declarations)


def prepare_lock(parent_path):
    seed, unused = inherited()
    parent = read(parent_path)
    need(identity(parent) == seed["parent"], "entire actual 2788 parent")
    source, derivation = assemble(parent)
    common = module(ROOT / COMMON, "float_grad_original_closure")
    closure, external = dependency(common, parent, source)
    return dict(schema="heptatorch.inplace-logical-float-grad.complete-source-lock.v1",
        parent=identity(parent), source=identity(source), functions=2788,
        native_derivation=derivation, kernel=identity(read(HERE / "kernel.hepta")),
        complete_dependency_closure=closure, complete_external_dependency_closure=external,
        opcode=60028, action=1, dtype_codes=[0, 4, 5, 6],
        contract="forward mutation preserves existing Tensor graph fields and increments shared Version",
        previous_qualification_transferred=False, backward_qualified=False)


def validate(parent, source, lock, common):
    before, after = functions(parent), functions(source)
    expected, derivation = assemble(parent)
    need(identity(parent) == lock["parent"] and lock["parent"]["sha256"] == PARENT,
         "complete exact floating parent")
    need(len(before) == len(after) == lock["functions"] == 2788 and before.keys() == after.keys(),
         "complete unchanged function population")
    need([name for name in before if before[name] != after[name]] == [TARGET],
         "all2787 other complete original functions unchanged")
    kernel = read(HERE / "kernel.hepta")
    need(after[TARGET] == kernel and identity(kernel) == lock["kernel"]
         and derivation == lock["native_derivation"], "whole forward kernel and exact complete inverse")
    need(source.count(kernel) == 1 and source.replace(kernel, before[TARGET], 1) == parent,
         "every original parent byte recovered")
    closure, external = dependency(common, parent, source)
    need(closure == lock["complete_dependency_closure"] and external == lock["complete_external_dependency_closure"],
         "complete direct and transitive dependencies")
    need(source == expected and identity(source) == lock["source"], "complete frozen source")
    return dict(complete_parent_inverse=True, original_functions_unchanged=2787,
        changed_function=TARGET, native_derivation=derivation,
        complete_dependency_closure=closure, complete_external_dependency_closure=external,
        graph_fields_preserved_by_original_mutation_loop=True,
        no_new_external_calls=True, no_new_functions=True,
        native_executed=False, runtime_qualified=False, backward_qualified=False)


def compose(parent_path, expected_parent_sha256=PARENT, parent2784=None, parent2778=None,
            parent2777=None, parent2769=None, parent2764=None, parent2699=None, parent2712=None):
    need(__debug__ and expected_parent_sha256 == PARENT, "exact parent with assertions enabled")
    seed, captured = inherited()
    ancestors = dict(parent2784=parent2784, parent2778=parent2778, parent2777=parent2777,
        parent2769=parent2769, parent2764=parent2764, parent2699=parent2699, parent2712=parent2712)
    need(all(path is not None for path in ancestors.values()), "all seven complete actual ancestors")
    parent = read(parent_path)
    need(identity(parent) == seed["parent"], "whole actual parent aggregate")
    captured[str(Path(parent_path))] = identity(parent)
    for name, path in ancestors.items():
        need(identity(read(path)) == seed["ancestors"][name], "whole fixed ancestor " + name)
        captured[str(Path(path))] = identity(read(path))
    for path in source_paths():
        captured[str(path)] = identity(read(path))
    previous = module(ROOT / PREDECESSOR, "float_grad_complete_previous_composer")
    regenerated, parent_report = previous.compose(parent2784, previous.PARENT, parent2778,
        parent2777, parent2769, parent2764, parent2699, parent2712)
    need(regenerated == parent, "whole parent regenerated through the complete original proof")
    for path, pin in parent_report["inputs"].items():
        simple = {key: pin[key] for key in ("bytes", "sha256")}
        need(captured.setdefault(path, simple) == simple and identity(read(path)) == simple,
             "every complete original producer still unchanged")
    common = module(ROOT / COMMON, "float_grad_complete_original_structure")
    source, derivation = assemble(parent)
    lock = json.loads(read(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.inplace-logical-float-grad.complete-source-lock.v1"
         and lock["opcode"] == 60028 and lock["action"] == 1 and lock["dtype_codes"] == [0, 4, 5, 6],
         "fixed public forward scope")
    proof = validate(parent, source, lock, common)
    structure = common.structural(parent, source)
    original_extra = parent_report["structure"]["complete_original_additional_readonly_closures"]
    contract = json.loads(read(ROOT / common.CONTRACT))
    allowed = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    readonly = common.module(ROOT / common.READONLY, "float_grad_original_readonly")
    extra = {"readonly_closures": {name: {"opcodes": allowed} for name in original_extra}}
    checked = readonly.readonly_closures(functions(source), extra, types.SimpleNamespace(need=need))
    need(len(checked) == 14 and checked == original_extra, "all original additional read-only closures")
    structure["complete_original_additional_readonly_closures"] = checked
    bodies = functions(source)
    changes = (
        ("restore-grad-refusal", source.replace(bodies[TARGET], functions(parent)[TARGET], 1)),
        ("bypass-version-preflight", source.replace(bodies[TARGET],
            bodies[TARGET].replace(b'"version_can_bump"', b'"bump_version"', 1), 1)),
        ("skip-shared-version-commit", source.replace(bodies[TARGET],
            bodies[TARGET].replace(b'"bump_version"', b'"version_can_bump"', 1), 1)),
        ("change-existing-floating-truth", source.replace(bodies["rankn_inplace_logical_float_value"],
            bodies["rankn_inplace_logical_float_value"].replace(b'"value":32767}', b'"value":65535}', 1), 1)),
    )
    controls = []
    for name, bad in changes:
        need(bad != source, "real changed-source control " + name)
        try:
            validate(parent, bad, dict(lock, source=identity(bad)), common)
        except (ValueError, KeyError) as error:
            controls.append(dict(name=name, status="EXPECTED_REJECTION", error=str(error),
                whole_candidate_identity_rebound=True))
        else:
            raise ValueError("changed source admitted: " + name)
    need(all(identity(read(path)) == pin for path, pin in captured.items()), "all whole physical inputs unchanged")
    return source, dict(schema="heptatorch.inplace-logical-float-grad.source-admission.v1",
        status="PASS_COMPLETE_FLOAT_GRAD_FORWARD_SOURCE_AND_ORIGINAL_ROUTE_PREDICATES",
        source=identity(source), parent=identity(parent), functions=2788, proof=proof,
        structure=structure, complete_original_float_report=parent_report,
        corruption_controls=controls, inputs=captured, all_inputs_unchanged=True,
        native_executed=False, runtime_qualified=False, backward_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    for name in ANCESTORS:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256,
        *(getattr(args, name) for name in ANCESTORS))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
