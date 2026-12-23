"""Bind metadata10 to the proved actual owner checker; original predicates remain intact."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).absolute().parent
BASE_BINDING = (5037, "0b7fdf8a9472cc9af3a57f2c1872815a412a31e17bf25967fd71a11974c0202f")
ADAPTER = (10447, "2e54cfb121ca56d641c0feca30ede4992d1fad505f7a4ea5bd399e966a4392d7")
FRAGMENT = (14236, "6e906166893fad317e9a69a08f8adb5712c30f52499c05ed0134fac718f861f4")
PARAMETER_QUALIFIER = (13310, "e806ec4cb71ced200165fefaa14d700d359ee20daa89e6326b5815abbc76f5b1")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def checked(raw, expected):
    assert pin(raw) == dict(bytes=expected[0], sha256=expected[1])
    return raw


def module(raw, path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    sys.modules[name] = obj
    exec(compile(raw, str(path), "exec"), obj.__dict__)
    return obj


def derive_adapter(original, fragment):
    checked(original, ADAPTER)
    checked(fragment, FRAGMENT)
    edits = [
        (b"\ndef source_tag(bodies, producer, checker):\n",
         b"\n" + fragment + b"\ndef source_tag(bodies, producer, checker):\n"),
        (b"    state = source_tag(bodies, 'init_state', 'state_header')\n",
         b"    state_checker, state_tag_proof = prove_state_tag_checker(bodies)\n"
         b"    state = source_tag(bodies, 'init_state', state_checker)\n"),
        (b"        runtime_qualification_transferred=False)\n",
         b"        runtime_qualification_transferred=False,\n"
         b"        actual_state_header_projection=state_tag_proof)\n"),
    ]
    derived = original
    for before, after in edits:
        assert derived.count(before) == 1 and after not in derived
        derived = derived.replace(before, after, 1)
    inverse = derived
    for before, after in reversed(edits):
        assert inverse.count(after) == 1
        inverse = inverse.replace(after, before, 1)
    assert inverse == original
    old_ast, new_ast = ast.parse(original), ast.parse(derived)
    old_functions = {node.name: ast.dump(node, include_attributes=False)
                     for node in ast.walk(old_ast) if isinstance(node, ast.FunctionDef)}
    new_functions = {node.name: ast.dump(node, include_attributes=False)
                     for node in ast.walk(new_ast) if isinstance(node, ast.FunctionDef)}
    assert old_functions.keys() <= new_functions.keys()
    changed = [name for name in old_functions if old_functions[name] != new_functions[name]]
    assert changed == ["make_bindings"]
    for name in ("source_tag", "owner_module", "admission_module", "main", "load", "admit", "recheck"):
        assert old_functions[name] == new_functions[name]
    return derived, dict(
        schema="heptatorch.root64.actual-owner-checker-adapter-binding.v1",
        original=pin(original), current=pin(derived), fragment=pin(fragment),
        whole_original_inverse_exact=True, changed_original_function_bodies=changed,
        edits=[dict(before=a.decode(), after=b.decode(), count=1) for a, b in edits],
        source_tag_original_entire_predicate_unchanged=True,
        owner_module_and_all_snapshot_transition_predicates_unchanged=True,
        current_cold_admission_and_process_handling_unchanged=True,
        checker_selected_only_after_complete_actual_call_path_proof=True,
        original_format_check_not_skipped=True, native_executed=False)


def derive(consumer, native, output, inputs):
    base_raw = checked(inputs.bind(HERE / "bind.py"), BASE_BINDING)
    base = module(base_raw, HERE / "bind.py", "_root64_metadata_original_product_binding")
    fragment = checked(inputs.bind(HERE / "owner_header_fragment.py"), FRAGMENT)
    original = checked(inputs.bind(HERE / "originals/current_runtime270.py"), ADAPTER)
    adapter, adapter_proof = derive_adapter(original, fragment)
    actual_adapter = inputs.bind(consumer / "tests/current_runtime270.py", sha(adapter))
    assert actual_adapter == adapter
    source = inputs.bind(native / "runtime.hepta", base.ROOT64_SOURCE)
    pattern = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)
    bodies = {name.decode(): body for body, name in pattern.findall(source)}
    assert len(bodies) == 3965
    checker_module = module(fragment, HERE / "owner_header_fragment.py", "_root64_complete_owner_checker")
    checker, actual_proof = checker_module.prove_state_tag_checker(bodies)
    assert checker == "ua2019_state_header"
    stage = output.with_name(output.name + "-original-product-binding")
    base_proof = base.derive(consumer, native, stage, inputs)
    raw = {name: inputs.bind(stage / name) for name in base.ORIGINALS}
    before_source = raw["source.json"]
    old_json = json.loads(before_source)
    old_row = dict(bytes=ADAPTER[0], sha256=ADAPTER[1], mode=0o644)
    assert old_json["dependencies"]["tests/current_runtime270.py"] == old_row
    manifest_edits = [
        (b'"bytes": 10447', ('"bytes": ' + str(len(adapter))).encode()),
        (ADAPTER[1].encode(), sha(adapter).encode()),
    ]
    after_source = before_source
    for before, after in manifest_edits:
        assert after_source.count(before) == 1 and after not in after_source
        after_source = after_source.replace(before, after, 1)
    inverse = after_source
    for before, after in reversed(manifest_edits):
        assert inverse.count(after) == 1
        inverse = inverse.replace(after, before, 1)
    assert inverse == before_source
    new_json = json.loads(after_source)
    assert old_json.keys() == new_json.keys()
    assert {name for name in old_json if old_json[name] != new_json[name]} == {"dependencies"}
    assert old_json["dependencies"].keys() == new_json["dependencies"].keys()
    assert {name for name in old_json["dependencies"]
            if old_json["dependencies"][name] != new_json["dependencies"][name]} == {"tests/current_runtime270.py"}
    assert new_json["dependencies"]["tests/current_runtime270.py"] == dict(pin(adapter), mode=0o644)
    common_before = ("SOURCE_MANIFEST = '" + sha(before_source) + "'").encode()
    common_after = ("SOURCE_MANIFEST = '" + sha(after_source) + "'").encode()
    before_common = raw["common.py"]
    assert before_common.count(common_before) == 1 and common_after not in before_common
    after_common = before_common.replace(common_before, common_after, 1)
    assert after_common.replace(common_after, common_before, 1) == before_common
    actual = dict(raw)
    actual.update({"source.json": after_source, "common.py": after_common})
    output.mkdir(parents=True, exist_ok=False)
    records = {}
    for name, content in actual.items():
        if name.endswith(".py"):
            ast.parse(content)
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(content)
        path.chmod((stage / name).stat().st_mode & 0o777)
        assert inputs.bind(path) == content
        records[name] = dict(before=pin(raw[name]), current=pin(content),
                             changed=raw[name] != content, whole_original_inverse_exact=True)
    assert [name for name in records if records[name]["changed"]] == ["common.py", "source.json"]
    report = dict(base_proof)
    report.update(
        schema="heptatorch.root64.metadata10.proved-owner-product-binding.v1",
        status="PASS_EXACT_PRODUCT_AND_ACTUAL_OWNER_CHECKER_BINDING_ONLY",
        original_product_binding=base_proof, owner_adapter=adapter_proof,
        actual_state_header_projection=actual_proof, dependency_files=records,
        dependency_manifest_edits=[dict(before=a.decode(), after=b.decode(), count=1)
                                   for a, b in manifest_edits],
        dependency_common_manifest_literal=dict(before=common_before.decode(), after=common_after.decode(), count=1),
        only_one_dependency_identity_changed=True,
        original_owner_snapshot_transition_predicates_unchanged=True,
        original_native_observer_entire_bytes_unchanged=True,
        original_worker_qualifier_readback_entire_bytes_unchanged=True,
        reference_or_numerical_expected_value_edits=[],
        original_common_predicates_unchanged=True,
        native_execution_performed=False, numerical_qualification=False)
    return report
