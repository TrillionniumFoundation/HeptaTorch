#!/usr/bin/env python3
"""Complete parent qualification with distinct fresh receipts at every object gate."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PHASES = ("before", "after", "final")
PATHS = {
    "scalar": "tests/public_dtype_sysv_v1/readback.py",
    "shared": "tests/public_dtype_shared_linker_v1/readback.py",
    "layout": "tests/layout_memory_format_qualification_v1/readback.py",
}
PINS = {
    "tests/public_dtype_sysv_v1/readback.py": dict(bytes=20103, sha256="fa3a54344c90cc0c90cb3d4662b4cf86ecdf8876bfd96855b47e9fd36aea4b55"),
    "tests/public_dtype_shared_linker_v1/readback.py": dict(bytes=26927, sha256="b6dff93eee4379dce9e6f64a842c8c2fdd1ba689b623b703656ce3d65035e68f"),
    "tests/layout_memory_format_qualification_v1/readback.py": dict(bytes=45249, sha256="4f8025c35f3e57f182af0cc636816d384ca03cc3123166fde7d4116a133774ce"),
    "tests/public_dtype_sysv_v1/reference.py": dict(bytes=25160, sha256="32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"),
    "tests/layout_memory_format_qualification_v1/parent.py": dict(bytes=4697, sha256="cc45be0e3b0e4303cdc5149a4ca64f1d4a7ab01060c49087e7b5d49d92cbfdaf"),
    "tests/public_layout_memory_format_v1/parent-source-edits.json": dict(bytes=105459, sha256="9992e8e3bc6a29eabed2e25f84005254a9ec87fad73c86cf527a5b781faa3642"),
}
RECEIPT_SCHEMA = "heptatorch.public-layout-memory-format.fresh-parent-receipts.v1"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def same(left, right):
    return canonical(left) == canonical(right)


def source_bytes(path, inputs=None):
    path = Path(path).resolve(strict=True)
    expected = PINS[path.relative_to(ROOT).as_posix()]
    before = path.stat()
    raw = path.read_bytes() if inputs is None else inputs.read(path, expected)
    after = path.stat()
    need(path.is_file() and identity(raw) == expected and len(raw) == before.st_size
         and all(getattr(before, key) == getattr(after, key) for key in
                 ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")),
         "the complete fixed parent source and its physical identity stay unchanged")
    return raw


def edits(kind, phase):
    need(kind in PATHS and phase in PHASES, "one explicit complete parent source and fresh gate phase")
    label = "public-layout-objects-" + phase
    if kind == "scalar":
        return [
            ('reference.read(args.reference,"after-native")',
             'reference.read(args.reference,"' + label + '-scalar")'),
            ('"after-native-original-pure.json"',
             '"' + label + '-scalar-original-pure.json"'),
        ]
    if kind == "shared":
        return [
            ('final_parent,final_inverse = parent.qualify("final",upstream,first,second,reference,final_parent_path)',
             'final_parent,final_inverse = _fresh_object_scalar(upstream,first,second,reference,final_parent_path)'),
        ]
    return [
        ('final_parent,final_inverse = parent.qualify("final",upstream,first,second,reference,shared,final_parent_path)',
         'final_parent,final_inverse = _fresh_object_shared(upstream,first,second,reference,shared,final_parent_path)'),
        ('oracle.read(reference,"layout-memory-format-fixture-final")',
         'oracle.read(reference,"' + label + '-fixture")'),
        ('"layout-memory-format-fixture-final-original-pure.json"',
         '"' + label + '-fixture-original-pure.json"'),
    ]


def definitions(raw):
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    return {node.name: "".join(lines[node.lineno-1:node.end_lineno]).encode("utf-8")
            for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def derive(kind, phase, inputs=None):
    original = source_bytes(ROOT / PATHS[kind], inputs)
    ledger = json.loads(source_bytes(HERE / "parent-source-edits.json", inputs))
    need(ledger["schema"] == "heptatorch.public-layout-memory-format.fresh-parent-sources.v1"
         and ledger["phases"] == list(PHASES) and set(ledger["files"]) == set(PATHS)
         and ledger["original_namespace_or_reference_guard_modified"] is False
         and ledger["all_original_numeric_resource_private_and_Owner_predicates_retained"] is True,
         "the exact fixed complete receipt-only source ledger")
    row = ledger["files"][kind]
    need(row["original_path"] == PATHS[kind] and row["original"] == identity(original)
         and row["original_text"].encode("utf-8") == original,
         "the ledger restores the entire actual original parent file")
    expected = row["phases"][phase]
    pairs = edits(kind, phase)
    need(expected["edits"] == [dict(before=before, after=after, count=1) for before, after in pairs],
         "only the explicitly declared receipt/callback substitutions are admitted")
    current, positions = original.decode("utf-8"), []
    for before, after in pairs:
        need(current.count(before) == 1, "one complete source location for each fresh-receipt edit")
        positions.append(current.index(before))
        current = current.replace(before, after)
    received = current.encode("utf-8")
    need(positions == expected["positions"] and identity(received) == expected["current"],
         "all exact current bytes and positioned source edits agree")
    reverse = current
    for (before, after), at in reversed(list(zip(pairs, positions))):
        need(reverse[at:at+len(after)] == after, "the complete positioned receipt source inverse")
        reverse = reverse[:at] + before + reverse[at+len(after):]
    need(reverse.encode("utf-8") == original, "every parent byte is restored by the positioned inverse")
    reverse = current
    for before, after in reversed(pairs):
        need(reverse.count(after) == 1, "one complete reverse receipt source substitution")
        reverse = reverse.replace(after, before)
    need(reverse.encode("utf-8") == original, "every parent byte is restored by the global inverse")
    old_defs, new_defs = definitions(original), definitions(received)
    names = sorted(set(old_defs) - {"qualify"})
    need(set(old_defs) == set(new_defs) and sorted(row["preserved_complete_functions"]) == names
         and all(old_defs[name] == new_defs[name] for name in names),
         "all complete original helper definitions are byte-identical")
    proof = dict(schema="heptatorch.public-layout-memory-format.fresh-parent-source-inverse.v1",
        kind=kind, phase=phase, original_path=PATHS[kind], original=identity(original),
        current=identity(received), edits=expected["edits"], positions=positions,
        complete_preserved_definitions={name: identity(old_defs[name]) for name in names},
        whole_forward_equal=True, whole_positioned_inverse_equal=True, whole_global_inverse_equal=True,
        original_numeric_resource_private_and_Owner_predicates_unchanged=True)
    return received, proof


def source_check(inputs=None):
    raw = {path: source_bytes(ROOT / path, inputs) for path in PINS}
    inverses = {phase: {kind: derive(kind, phase, inputs)[1] for kind in PATHS} for phase in PHASES}
    need(sum(len(proof["edits"]) for group in inverses.values() for proof in group.values()) == 18,
         "all18 literal edits across nine complete parent source derivations")
    reference = raw["tests/public_dtype_sysv_v1/reference.py"]
    reference_defs = definitions(reference)
    need(b'need(not output.exists(),"fresh pure-reader evidence output")' in reference_defs["pure"]
         and b'result,rows = pure(directory,label,proof)' in reference_defs["read"]
         and b'canonical(result) == canonical(original["full_original_qualifier"])' in reference_defs["read"],
         "the entire unchanged reference reader keeps fresh-output and complete original qualifier equality")
    names = [name for phase in PHASES for name in
             ("public-layout-objects-"+phase+"-scalar-original-pure.json",
              "public-layout-objects-"+phase+"-fixture-original-pure.json")]
    need(len(names) == len(set(names)) == 6 and not any(name.startswith("layout-memory-format-") for name in names),
         "six independent exact labels cannot reuse any old layout fixture or scalar receipt")
    return dict(schema="heptatorch.public-layout-memory-format.fresh-parent-source-check.v1",
        complete_source_inverses=inverses, complete_fixed_sources={path: identity(value) for path, value in raw.items()},
        original_reference_functions={name: identity(reference_defs[name]) for name in ("pure", "read")},
        full_original_files=3, full_receiving_sources=9, literal_edits=18,
        unchanged_helpers_per_source=dict(scalar=8, shared=8, layout=7),
        complete_fresh_reference_labels=names, original_reference_guard_unchanged=True,
        parent_gate_executed=False, Torch_or_native_executed=False)


def receipt_paths(output, reference, phase):
    need(phase in PHASES, "one explicit before/after/final parent gate")
    output = Path(output).absolute()
    reference = Path(reference).resolve(strict=True)
    need(output == output.resolve(), "canonical independent complete parent verdict path")
    shared = output.with_name(output.stem+"-original-shared.json")
    scalar = shared.with_name(shared.stem+"-original-sysv.json")
    label = "public-layout-objects-" + phase
    result = dict(
        scalar_pure=reference / (label+"-scalar-original-pure.json"),
        fixture_pure=reference / (label+"-fixture-original-pure.json"),
        primary=scalar.with_name(scalar.stem+"-actual-primary-records.json"),
        scalar_report=scalar, shared_report=shared, layout_report=output)
    need(len(result) == len(set(result.values())) == 6, "six distinct original pure/data/report outputs")
    return result


def load_derived(kind, phase, callbacks, inputs):
    raw, proof = derive(kind, phase, inputs)
    path = ROOT / PATHS[kind]
    expected = {"scalar": set(), "shared": {"_fresh_object_scalar"}, "layout": {"_fresh_object_shared"}}[kind]
    need(set(callbacks) == expected, "only the explicit full-parent callback boundary is supplied")
    spec = importlib.util.spec_from_file_location("public_layout_fresh_"+kind+"_"+phase, path)
    module = importlib.util.module_from_spec(spec)
    module.__dict__.update(callbacks)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(module.qualify.__globals__ is module.__dict__
         and all(module.__dict__[key] is value for key, value in callbacks.items())
         and derive(kind, phase, inputs) == (raw, proof),
         "the complete derived reader executes at its original path with the exact admitted callbacks")
    return module, proof


def receipt(result, output, reference, phase, inputs):
    paths = receipt_paths(output, reference, phase)
    facts = {}
    for name, path in paths.items():
        raw = inputs.read(path)
        facts[name] = dict(path=str(path), **identity(raw), mode=stat.S_IMODE(path.stat().st_mode))
    return dict(schema=RECEIPT_SCHEMA, phase=phase, output=str(paths["layout_report"]),
        reference=str(Path(reference).resolve(strict=True)), files=facts,
        complete_source_inverses={kind: derive(kind, phase, inputs)[1] for kind in PATHS},
        complete_parent_executed=True, original_reference_guard_unchanged=True,
        numeric_resource_private_and_Owner_predicates_changed=False,
        retained_native_or_Torch_executed=False)


def qualify(args, phase, inputs):
    paths = receipt_paths(args.output, args.reference, phase)
    need(all(not path.exists() for path in paths.values()),
         "all six independent parent receipts must be fresh before any complete gate starts")
    admitted = source_check(inputs)
    calls = []
    def scalar(upstream, first, second, reference, output):
        need(Path(output).absolute() == paths["scalar_report"], "exact fresh full scalar output")
        module, inverse = load_derived("scalar", phase, {}, inputs)
        result = module.qualify(argparse.Namespace(upstream=Path(upstream), first=Path(first),
            second=Path(second), reference=Path(reference), output=Path(output)))
        calls.append("scalar")
        return result, inverse
    def shared(upstream, first, second, reference, application, output):
        need(Path(output).absolute() == paths["shared_report"], "exact fresh full shared output")
        module, inverse = load_derived("shared", phase, {"_fresh_object_scalar": scalar}, inputs)
        result = module.qualify(argparse.Namespace(upstream=Path(upstream), first=Path(first),
            second=Path(second), reference=Path(reference), application=Path(application), output=Path(output)))
        calls.append("shared")
        return result, inverse
    module, _ = load_derived("layout", phase, {"_fresh_object_shared": shared}, inputs)
    result = module.qualify(args)
    calls.append("layout")
    need(calls == ["scalar", "shared", "layout"] and same(source_check(inputs), admitted),
         "the three complete original gates all finish once with unchanged admitted sources")
    value = receipt(result, args.output, args.reference, phase, inputs)
    comparison(result, value, inputs)
    return result, value


def comparison(result, declared, inputs):
    """A lossless role projection for comparison; all physical reports remain separate."""
    need(set(declared) == {"schema", "phase", "output", "reference", "files", "complete_source_inverses",
                         "complete_parent_executed", "original_reference_guard_unchanged",
                         "numeric_resource_private_and_Owner_predicates_changed", "retained_native_or_Torch_executed"}
         and declared["schema"] == RECEIPT_SCHEMA and declared["phase"] in PHASES
         and declared["complete_parent_executed"] is True
         and declared["original_reference_guard_unchanged"] is True
         and declared["numeric_resource_private_and_Owner_predicates_changed"] is False
         and declared["retained_native_or_Torch_executed"] is False,
         "one exact complete fresh-parent receipt without qualification expansion")
    phase = declared["phase"]
    paths = receipt_paths(declared["output"], declared["reference"], phase)
    current_proofs = {kind: derive(kind, phase, inputs)[1] for kind in PATHS}
    need(set(declared["files"]) == set(paths) and same(declared["complete_source_inverses"], current_proofs),
         "every full executed parent source and all six concrete files remain bound")
    raw, data, facts = {}, {}, {}
    for role, path in paths.items():
        expected = declared["files"][role]
        need(set(expected) == {"path", "bytes", "sha256", "mode"} and expected["path"] == str(path),
             "exact explicit original receipt path and full physical identity")
        facts[role] = {key: expected[key] for key in ("bytes", "sha256", "mode")}
        raw[role] = inputs.read(path, facts[role])
        data[role] = json.loads(raw[role])
    shared = result["whole_original_parent_final"]
    scalar = shared["whole_original_parent_final"]
    need(same(data["layout_report"], result) and same(data["shared_report"], shared)
         and same(data["scalar_report"], scalar),
         "all three complete nested returned reports equal their separate physical report files")
    need(same(result["whole_original_parent_final_inverse"], current_proofs["shared"])
         and same(shared["original_parent_receipt_inverse"], current_proofs["scalar"]),
         "both exact nested callback inverses retain their executed phase and every source byte")
    capture = json.loads(inputs.read(Path(declared["reference"]) / "capture.json"))
    need(same(data["scalar_pure"], capture["full_original_qualifier"])
         and same(data["fixture_pure"], capture["full_original_qualifier"])
         and raw["scalar_pure"] == raw["fixture_pure"]
         and scalar["actual_primary_records"] == str(paths["primary"])
         and scalar["actual_primary_records_identity"] == facts["primary"]
         and type(data["primary"]) is list and len(data["primary"]) == 4418,
         "both independent complete30186 pure gates and every actual4418 primary row remain exact")
    needed = {
        "scalar_report": {"scalar_pure", "primary"},
        "shared_report": {"scalar_pure", "primary", "scalar_report"},
        "layout_report": {"scalar_pure", "primary", "scalar_report", "shared_report", "fixture_pure"},
    }
    for role, expected in needed.items():
        found = {name for name, path in paths.items() if str(path) in data[role]["inputs"]}
        need(found == expected and all(data[role]["inputs"][str(paths[name])] == facts[name] for name in found),
             "the complete original input registry retains exactly every newly generated dependency: "+role)
    aliases = {str(path): "@public-layout-object-parent/"+role+".json" for role, path in paths.items()}
    inverse_aliases = {value: key for key, value in aliases.items()}
    need(len(inverse_aliases) == 6, "the comparison path projection is bijective")
    canonical_proofs = {kind: derive(kind, "before", inputs)[1] for kind in PATHS}
    projected_files = {}
    def projected_fact(role):
        if role not in projected_files:
            if role in ("scalar_report", "shared_report"):
                content = canonical(project(data[role])).encode("utf-8")
                projected_files[role] = dict(**identity(content), mode=facts[role]["mode"])
            else:
                projected_files[role] = facts[role]
        return projected_files[role]
    path_roles = {str(path): role for role, path in paths.items()}
    def project(value):
        if type(value) is str:
            return aliases.get(value, value)
        if type(value) is list:
            return [project(item) for item in value]
        if type(value) is not dict:
            return value
        answer = {}
        for key, item in value.items():
            received_key = aliases.get(key, key)
            need(received_key not in answer, "every original comparison key remains distinct")
            if key in path_roles:
                role = path_roles[key]
                need(item == facts[role], "only a complete verified generated input identity is projected")
                received = projected_fact(role)
            elif key == "whole_original_parent_final_inverse" and same(item, current_proofs["shared"]):
                received = canonical_proofs["shared"]
            elif key == "original_parent_receipt_inverse" and same(item, current_proofs["scalar"]):
                received = canonical_proofs["scalar"]
            else:
                received = project(item)
            answer[received_key] = received
        return answer
    projected = project(result)
    # Re-expand every projected role and generated file identity, then recover the whole raw report.
    def restore(value):
        if type(value) is str:
            return inverse_aliases.get(value, value)
        if type(value) is list:
            return [restore(item) for item in value]
        if type(value) is not dict:
            return value
        answer = {}
        for key, item in value.items():
            received_key = inverse_aliases.get(key, key)
            need(received_key not in answer, "every original role key is recovered uniquely")
            if key in inverse_aliases:
                role = path_roles[received_key]
                need(item == projected_fact(role), "the whole projected generated file identity is unchanged")
                received = facts[role]
            elif key == "whole_original_parent_final_inverse" and same(item, canonical_proofs["shared"]):
                received = current_proofs["shared"]
            elif key == "original_parent_receipt_inverse" and same(item, canonical_proofs["scalar"]):
                received = current_proofs["scalar"]
            else:
                received = restore(item)
            answer[received_key] = received
        return answer
    need(same(restore(projected), result), "the complete comparison projection restores every raw report field")
    return projected


def equal(left, left_receipt, right, right_receipt, inputs):
    left_projection = comparison(left, left_receipt, inputs)
    right_projection = comparison(right, right_receipt, inputs)
    return same(left_projection, right_projection)
