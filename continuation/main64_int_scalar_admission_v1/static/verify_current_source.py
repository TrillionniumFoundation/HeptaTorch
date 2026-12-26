"""Independent C4 SOURCE admission; execute only verified static tools, never clients or native code."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import stat
import sys
import types

PREFIX = "continuation/main64_int_scalar_admission_v1/"
OLD_CHECKER_PIN = {"path":"continuation/main64_item_len_error_component_v1/static/verify_current_source.py","blob_sha":"2449e96f8e4e98b04579c57cd3804e66a227ce56","bytes":18447,"sha256":"66566388ac3b900df8c0c1a2d2f8fdbe4245fbd901773bd78d6ff5a784872f77"}
OLD_INPUT_PIN = {"path":"continuation/main64_item_len_error_component_v1/static/input.json","blob_sha":"7dacc0226631f3629dcb8011bf32d2cea9e3e2a6","bytes":7208,"sha256":"ce89d8bfb38f17007efbe5c168d76a2643d188cf25e7bcc113c519ec8bb1a57d"}
MANIFEST_PIN = {"path":"continuation/main64_int_scalar_component_v1/client14-manifest.json","blob_sha":"028bdfebe7e7e8fe4609b6cf811a25913ef09d5c","bytes":18736,"sha256":"71985322feb107e8c05bcd5b064573dd63b710a229c1e114f72409166425c389"}
DONOR_PIN = {"path":"continuation/main64_int_scalar_component_v1/donor/TRANSFORM.py","blob_sha":"3625e76d0a00fb3cee3d1c7496d64e87b919bee4","bytes":1747,"sha256":"511bbf74c0809c515a1cca296adc46207879c1024c0fb072aaec95327cf7dbf7"}
PARENT_TENSOR_PIN = {"path":"continuation/main64_int_scalar_component_v1/before/client/heptatorch/_tensor.py","blob_sha":"1eac7c2afb87e65ba44ffd483674d0885535e636","bytes":129511,"sha256":"fcc1b67043c1f1fa6b3582500e6f61fa311f9e0208e16c48b988e13cd0f0f987"}
CANDIDATE_TENSOR_PIN = {"path":"continuation/main64_int_scalar_component_v1/after/client/heptatorch/_tensor.py","blob_sha":"a677ad6eb0d08083c5121741559caab2a4431ecd","bytes":130239,"sha256":"da3da0aa7eabb4cab5f3e4a9a4a92e04d1276118484f390e7ae0755dd1b63f2a"}
CLIENT_NAMES = ["heptatorch/__init__.py","heptatorch/_functional.py","heptatorch/_functional_binary.py","heptatorch/_functional_complex.py","heptatorch/_functional_ops.py","heptatorch/_functional_partition.py","heptatorch/_functional_selection.py","heptatorch/_grad_mode.py","heptatorch/_hooks.py","heptatorch/_native.py","heptatorch/_rankn.py","heptatorch/_tensor.py","heptatorch/nn.py","heptatorch/optim.py"]
ORIGINAL_LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
SCHEMA = "heptatorch.current4403.int-scalar.static-input.v1"
SCOPE = "SOURCE_ONLY_C4_NO_CLIENT_IMPORT_NO_NATIVE"
REPORT_LIMIT = 2097152
_CHECKS = 0


def need(condition, message):
    global _CHECKS
    if not condition:
        raise ValueError("int-scalar C4 SOURCE: " + message)
    _CHECKS += 1


def identity(raw):
    need(type(raw) is bytes, "identity requires original bytes")
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def strict_json(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid)


def validate_pin(pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}, "complete pin fields")
    need(type(pin["path"]) is str, "pin path")
    path = PurePosixPath(pin["path"])
    need(not path.is_absolute() and str(path) == pin["path"] and len(path.parts) > 1, "canonical relative path")
    need(all(part not in ("", ".", "..") for part in path.parts), "safe path components")
    need(pin["path"].startswith("continuation/"), "fixed continuation source path")
    need(type(pin["bytes"]) is int and 0 <= pin["bytes"] <= 1048576, "fixed source byte bound")
    need(type(pin["blob_sha"]) is str and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"]) is not None, "git blob identity")
    need(type(pin["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]) is not None, "SHA256 identity")


def stable_read(root, relative, expected_bytes=None, bound=1048576):
    path = PurePosixPath(relative)
    need(not path.is_absolute() and str(path) == relative and all(x not in ("", ".", "..") for x in path.parts), "read relative path")
    cursor = root
    for part in path.parts[:-1]:
        cursor = cursor / part
        mode = cursor.lstat().st_mode
        need(stat.S_ISDIR(mode) and not stat.S_ISLNK(mode), "physical directory")
    final = cursor / path.parts[-1]
    before = final.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= bound, "regular bounded single-link source")
    if expected_bytes is not None:
        need(before.st_size == expected_bytes, "exact source size before open")
    with final.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need((opened.st_dev, opened.st_ino, opened.st_size, opened.st_mode, opened.st_mtime_ns, opened.st_ctime_ns) ==
             (before.st_dev, before.st_ino, before.st_size, before.st_mode, before.st_mtime_ns, before.st_ctime_ns), "source open stability")
        raw = stream.read(bound + 1)
        ended = os.fstat(stream.fileno())
    after = final.lstat()
    stamp = lambda value: (value.st_dev, value.st_ino, value.st_size, value.st_mode, value.st_nlink, value.st_mtime_ns, value.st_ctime_ns)
    need(stamp(before) == stamp(ended) == stamp(after) and len(raw) == before.st_size, "whole source stability")
    return raw


def read_pin(root, pin):
    validate_pin(pin)
    raw = stable_read(root, pin["path"], pin["bytes"])
    need(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}, "complete source identity: " + pin["path"])
    return raw


def donor_literals(raw):
    tree = ast.parse(raw.decode("utf-8"), filename="<fixed-int-donor-source>", mode="exec")
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("ANCHOR", "METHOD"):
                need(name not in found, "unique donor literal")
                value = ast.literal_eval(node.value)
                need(type(value) is str and value.endswith("\n"), "complete donor string")
                found[name] = value.encode("utf-8")
    need(set(found) == {"ANCHOR", "METHOD"}, "two complete int donor literals")
    validate_literals(found["ANCHOR"], found["METHOD"])
    return found["ANCHOR"], found["METHOD"]


def validate_literals(anchor, method):
    need(type(anchor) is bytes and type(method) is bytes, "original donor byte literals")
    need(len(anchor) == 410 and len(method) == 727 and anchor.endswith(b"\n") and method.endswith(b"\n"), "410-byte anchor and 727-byte method")
    need(anchor.startswith(b"    def item(self):\n") and method.startswith(b"    def __int__(self):\n"), "fixed method slots")
    need(anchor.count(b"    def item(") == 1 and method.count(b"    def __int__(") == 1, "unique donor slots")


def apply_exact(raw, anchor, method):
    need(type(raw) is bytes, "original C3 Tensor bytes")
    validate_literals(anchor, method)
    need(raw.count(anchor) == 1 and b"    def __int__(" not in raw, "unique original anchor and absent integer slot")
    result = raw.replace(anchor, anchor + b"\n" + method, 1)
    need(len(result) == len(raw) + 728, "only 728 inserted bytes")
    return result


def inverse_exact(raw, anchor, method):
    need(type(raw) is bytes, "candidate C4 Tensor bytes")
    validate_literals(anchor, method)
    joined = anchor + b"\n" + method
    need(raw.count(joined) == 1 and raw.count(b"    def __int__(") == 1, "inverse requires unique complete integer insertion")
    result = raw.replace(joined, anchor, 1)
    need(len(result) + 728 == len(raw), "only 728 removed bytes")
    return result


def verify_round_trip(before, after, anchor, method):
    need(apply_exact(before, anchor, method) == after, "complete C3 to C4 forward bytes")
    need(inverse_exact(after, anchor, method) == before, "complete C4 to C3 inverse bytes")
    need(len(before) == 129511 and len(after) == 130239, "fixed whole Tensor byte totals")


def validate_client_rows(before, after, expected):
    need(type(before) is list and type(after) is list and len(before) == len(after) == 14, "complete client14 rows")
    need([x["logical_path"] for x in before] == [x["logical_path"] for x in after] == CLIENT_NAMES, "exact ordered client14 domain")
    changed = []
    for old, new in zip(before, after):
        need(set(old) == set(new) == {"logical_path", "pin"}, "client row fields")
        validate_pin(old["pin"])
        validate_pin(new["pin"])
        name = old["logical_path"]
        need({k: old["pin"][k] for k in ("blob_sha", "bytes", "sha256")} == expected[name], "parent input client identity")
        if old["pin"] != new["pin"]:
            changed.append(name)
        if name != "heptatorch/_tensor.py":
            need(old == new, "other client whole pin unchanged")
    need(changed == ["heptatorch/_tensor.py"], "only Tensor source changes")


def node_raw(lines, node):
    decorators = getattr(node, "decorator_list", ())
    start = min([node.lineno] + [x.lineno for x in decorators])
    return "".join(lines[start - 1:node.end_lineno]).encode("utf-8")


def verify_tensor_ast(before, after, method):
    old_text, new_text = before.decode("utf-8"), after.decode("utf-8")
    old_tree = ast.parse(old_text, filename="<fixed-C3-Tensor>")
    new_tree = ast.parse(new_text, filename="<fixed-C4-Tensor>")
    old_classes = [x for x in old_tree.body if isinstance(x, ast.ClassDef) and x.name == "Tensor"]
    new_classes = [x for x in new_tree.body if isinstance(x, ast.ClassDef) and x.name == "Tensor"]
    need(len(old_classes) == len(new_classes) == 1, "unique Tensor class")
    old_class, new_class = old_classes[0], new_classes[0]
    kinds = (ast.FunctionDef, ast.AsyncFunctionDef)
    old_methods = [x for x in old_class.body if isinstance(x, kinds)]
    new_methods = [x for x in new_class.body if isinstance(x, kinds)]
    need(len(old_methods) == 169 and len(new_methods) == 170, "169 original methods plus one integer method")
    need(not any(x.name in ("__int__", "__float__", "__index__") for x in old_methods), "C3 has no scalar protocol additions")
    added = [x for x in new_methods if x.name == "__int__"]
    need(len(added) == 1 and isinstance(added[0], ast.FunctionDef), "one synchronous integer method")
    need(not any(x.name in ("__float__", "__index__") for x in new_methods), "no additional scalar protocol")
    item = [x for x in new_class.body if isinstance(x, kinds) and x.name == "item"]
    need(len(item) == 1 and new_class.body.index(added[0]) == new_class.body.index(item[0]) + 1, "integer method immediately after item")
    retained = [x for x in new_methods if x is not added[0]]
    need([x.name for x in old_methods] == [x.name for x in retained], "all original method names and accessor order")
    old_lines, new_lines = old_text.splitlines(keepends=True), new_text.splitlines(keepends=True)
    need(node_raw(new_lines, added[0]) == method, "complete added method equals original donor")
    unchanged = []
    for ordinal, (left, right) in enumerate(zip(old_methods, retained)):
        old_raw, new_raw = node_raw(old_lines, left), node_raw(new_lines, right)
        need(old_raw == new_raw, "complete unchanged Tensor method: " + left.name)
        unchanged.append({"ordinal": ordinal, "name": left.name, "identity": identity(old_raw)})
    need(sum(x["name"] == "requires_grad" for x in unchanged) == 3, "getter setter deleter preserved")
    for name in ("item", "__len__", "__bool__", "metadata", "_metadata_native", "numel", "_values", "backward"):
        need(sum(x["name"] == name for x in unchanged) == 1, "protected method preserved: " + name)
    old_helpers = [x for x in old_tree.body if isinstance(x, ast.FunctionDef) and x.name == "tensor"]
    new_helpers = [x for x in new_tree.body if isinstance(x, ast.FunctionDef) and x.name == "tensor"]
    need(len(old_helpers) == len(new_helpers) == 1, "unique existing top-level tensor helper")
    need(node_raw(old_lines, old_helpers[0]) == node_raw(new_lines, new_helpers[0]), "complete top-level tensor helper preserved")
    new_class.body = [x for x in new_class.body if x is not added[0]]
    need(ast.dump(old_tree, include_attributes=False) == ast.dump(new_tree, include_attributes=False), "all other complete module AST nodes preserved")
    return unchanged


def prepare(root, data):
    fields = {"schema", "program", "test_program", "parent_checker", "parent_input",
              "manifest", "donor", "parent_tensor", "candidate_tensor", "files",
              "file_count", "python_files", "full_file_bytes", "static_budget",
              "report_byte_limit", "scope"}
    need(type(data) is dict and set(data) == fields, "exact C4 static input fields")
    need(data["schema"] == SCHEMA and data["scope"] == SCOPE, "C4 SOURCE-only schema and scope")
    need(data["parent_checker"] == OLD_CHECKER_PIN and data["parent_input"] == OLD_INPUT_PIN, "fixed C3 checker and its own input")
    need(data["manifest"] == MANIFEST_PIN and data["donor"] == DONOR_PIN, "fixed C4 manifest and original donor")
    need(data["parent_tensor"] == PARENT_TENSOR_PIN and data["candidate_tensor"] == CANDIDATE_TENSOR_PIN, "fixed C3 alias and C4 Tensor")
    need(data["program"]["path"] == PREFIX + "static/verify_current_source.py" and data["test_program"]["path"] == PREFIX + "static/test_int_scalar.py", "exact new static programs")
    need(data["static_budget"] == {"process_seconds": 120, "kill_grace_seconds": 10, "job_minutes": 6}, "original finite SOURCE budget")
    need(type(data["report_byte_limit"]) is int and data["report_byte_limit"] == REPORT_LIMIT, "original two MiB report limit")
    files = data["files"]
    need(type(files) is list and type(data["file_count"]) is int and len(files) == data["file_count"] == 28, "complete 28 source inputs")
    paths = [pin["path"] for pin in files]
    need(paths == sorted(set(paths)), "unique sorted physical paths")
    need(type(data["python_files"]) is int and data["python_files"] == sum(x.endswith(".py") for x in paths) == 24, "24 Python source inventory")
    need(type(data["full_file_bytes"]) is int and data["full_file_bytes"] == sum(pin["bytes"] for pin in files), "whole source byte total")
    bodies = {pin["path"]: read_pin(root, pin) for pin in files}
    by_path = {pin["path"]: pin for pin in files}
    need(Path(__file__).resolve() == root / data["program"]["path"], "actual C4 verifier path")
    old_input = strict_json(bodies[OLD_INPUT_PIN["path"]])
    need(old_input["program"] == OLD_CHECKER_PIN and old_input["file_count"] == 21 and old_input["python_files"] == 19 and old_input["full_file_bytes"] == 911626, "unaltered C3 source input domain")
    old_manifest = strict_json(bodies[old_input["manifest"]["path"]])
    manifest = strict_json(bodies[MANIFEST_PIN["path"]])
    need(old_manifest["schema"] == "heptatorch.current4403.item-len.source-component.v1", "old C3 component schema")
    need(manifest["schema"] == "heptatorch.current4403.int-scalar.source-component.v1", "new C4 component schema")
    need(manifest["parent_client14_manifest"] == old_input["manifest"], "C4 starts at original C3 manifest")
    need(manifest["before_client14"] == old_manifest["after_client14"], "C3 whole client14 is the unchanged intermediate")
    need(manifest["original14_limits"] == old_manifest["original14_limits"] == ORIGINAL_LIMITS, "all fourteen original limits")
    before_rows, after_rows = manifest["before_client14"], manifest["after_client14"]
    expected_clients = {row["logical_path"]: {key: row["pin"][key] for key in ("blob_sha", "bytes", "sha256")} for row in old_manifest["after_client14"]}
    validate_client_rows(before_rows, after_rows, expected_clients)
    need(manifest["parent_client14_count"] == manifest["after_client14_count"] == 14 and manifest["unchanged_client_count"] == 13, "14 clients with thirteen unchanged")
    need(manifest["parent_client14_bytes"] == 352667 and manifest["after_client14_bytes"] == 353395, "C3 and C4 manifest byte totals")
    need(sum(row["pin"]["bytes"] for row in before_rows) == 352667 and sum(row["pin"]["bytes"] for row in after_rows) == 353395, "complete mapped client byte totals")
    old_tensor = next(row["pin"] for row in before_rows if row["logical_path"] == "heptatorch/_tensor.py")
    new_tensor = next(row["pin"] for row in after_rows if row["logical_path"] == "heptatorch/_tensor.py")
    need(old_tensor == manifest["parent_tensor_original"] and new_tensor == CANDIDATE_TENSOR_PIN, "exact original and final Tensor carriers")
    need(manifest["preserved_parent_tensor"] == PARENT_TENSOR_PIN and manifest["donor"]["preserved_carrier"] == DONOR_PIN, "original preserved source carriers")
    expected = {}
    added_pins = [OLD_INPUT_PIN, MANIFEST_PIN, DONOR_PIN, PARENT_TENSOR_PIN,
                  CANDIDATE_TENSOR_PIN, data["program"], data["test_program"]]
    for pin in old_input["files"] + added_pins:
        validate_pin(pin)
        if pin["path"] in expected:
            need(expected[pin["path"]] == pin, "union duplicate complete identity")
        expected[pin["path"]] = pin
    need(by_path == expected and len(expected) == 28, "complete exact old21 plus seven source union")
    for row in before_rows + after_rows:
        need(by_path[row["pin"]["path"]] == row["pin"], "complete client carrier in verified source union")
    before = bodies[PARENT_TENSOR_PIN["path"]]
    after = bodies[CANDIDATE_TENSOR_PIN["path"]]
    need(before == bodies[old_tensor["path"]], "preserved C3 alias is exact original whole source")
    anchor, method = donor_literals(bodies[DONOR_PIN["path"]])
    donor = manifest["donor"]
    need(anchor == donor["complete_ANCHOR"].encode("utf-8") and method == donor["complete_METHOD"].encode("utf-8"), "AST constants equal complete manifest literals")
    need(identity(anchor) == donor["anchor_identity"] and identity(method) == donor["method_identity"], "complete anchor and method identities")
    need({key: donor["original_main_source"][key] for key in ("blob_sha", "bytes", "sha256")} == {key: DONOR_PIN[key] for key in ("blob_sha", "bytes", "sha256")}, "preserved original donor bytes")
    need(donor["inserted_bytes"] == 728 and donor["method_bytes"] == 727 and donor["separator_bytes"] == 1, "one LF plus original method")
    change = manifest["change"]
    need(change["before"].encode("utf-8") == anchor and change["after"].encode("utf-8") == anchor + b"\n" + method, "complete component literal relation")
    need(change["original_Tensor_definitions"] == 169 and change["candidate_Tensor_definitions"] == 170 and change["unchanged_original_Tensor_definitions"] == 169, "component method domain")
    return {"bodies": bodies, "old_input": old_input, "manifest": manifest,
            "before": before, "after": after, "anchor": anchor, "method": method}


def load_verified_c3_checker(root, raw):
    need(identity(raw) == {key: OLD_CHECKER_PIN[key] for key in ("blob_sha", "bytes", "sha256")}, "verified old static tool bytes")
    module = types.ModuleType("_fixed_c3_item_len_source_verifier")
    module.__file__ = str(root / OLD_CHECKER_PIN["path"])
    code = compile(raw, module.__file__, "exec", flags=0, dont_inherit=True, optimize=0)
    exec(code, module.__dict__)  # This fixed static tool only; no client or donor is imported.
    return module


def verify(root, data):
    context = prepare(root, data)
    old_raw = context["bodies"][OLD_CHECKER_PIN["path"]]
    old_input_raw = context["bodies"][OLD_INPUT_PIN["path"]]
    old_checker = load_verified_c3_checker(root, old_raw)
    old_input = old_checker.strict_json(old_input_raw)
    need(old_input == context["old_input"], "old checker parses its own original input")
    parent_report = old_checker.verify(root, old_input)
    parent_report["input_identity"] = old_checker.identity(old_input_raw)
    need(parent_report["schema"] == "heptatorch.current4403.item-len.static-report.v1" and parent_report["status"] == "PASS_SOURCE_ONLY", "fresh C2 to C3 SOURCE admission")
    need(parent_report["input_source_files"] == 21 and parent_report["input_source_bytes"] == 911626 and parent_report["runtime_python_files"] == 19, "original C3 source inventory")
    need(parent_report["parent_client14_bytes"] == 352637 and parent_report["candidate_client14_bytes"] == 352667, "parent report remains C2 to C3")
    need(parent_report["changed_methods"] == ["Tensor.item", "Tensor.__len__"] and parent_report["unchanged_client_count"] == 13, "old report method and client domain unchanged")
    need(parent_report["candidate_client_texts_compiled"] == CLIENT_NAMES and parent_report["compile_count_distinct_clients"] == 14, "old C3 fourteen compile gate")
    need(parent_report["original14_limits"] == ORIGINAL_LIMITS, "old report original limits")
    for key in ("client_imported", "donor_transform_executed", "HIA_executed", "native_qualification", "numerical_qualification"):
        need(parent_report[key] is False, "old SOURCE-only report: " + key)
    before, after = context["before"], context["after"]
    anchor, method = context["anchor"], context["method"]
    verify_round_trip(before, after, anchor, method)
    preserved = verify_tensor_ast(before, after, method)
    compiled = []
    for row in context["manifest"]["after_client14"]:
        raw = context["bodies"][row["pin"]["path"]]
        tree = ast.parse(raw.decode("utf-8"), filename=row["logical_path"], mode="exec")
        compile(tree, row["logical_path"], "exec", flags=0, dont_inherit=True, optimize=0)
        compiled.append(row["logical_path"])
    need(compiled == CLIENT_NAMES and len(compiled) == 14, "fourteen complete C4 clients parsed and compiled without import")
    return {"schema": "heptatorch.current4403.int-scalar.static-report.v1",
            "status": "PASS_SOURCE_ONLY_C4", "scope": data["scope"],
            "input_source_files": data["file_count"], "input_source_bytes": data["full_file_bytes"],
            "runtime_python_files": data["python_files"],
            "parent_C3_report": parent_report,
            "parent_C3_context": {"domain": "C2_to_C3", "checker": OLD_CHECKER_PIN,
                                  "input": OLD_INPUT_PIN, "fresh_verify_invocations": 1,
                                  "old_main_invoked": False, "old_CI_result_reused": False,
                                  "report_is_derived_in_this_process": True},
            "candidate_domain": "C3_to_C4", "parent_client14_bytes": 352667,
            "candidate_client14_bytes": 353395, "changed_methods": ["Tensor.__int__"],
            "inserted_bytes": 728, "anchor_identity": identity(anchor), "method_identity": identity(method),
            "full_forward_inverse": True, "unchanged_client_count": 13,
            "unchanged_tensor_methods": preserved, "original_method_count": 169,
            "candidate_method_count": 170, "whole_module_AST_after_removal_equal": True,
            "candidate_client_texts_compiled": compiled, "compile_count_distinct_clients": 14,
            "parent_compile_count_distinct_clients": 14, "original14_limits": ORIGINAL_LIMITS,
            "client_imported": False, "donor_transform_executed": False,
            "finite_fixtures_executed": False, "HIA_executed": False,
            "native_qualification": False, "numerical_qualification": False,
            "complex_F64_highrank_qualification": False, "actual_CPython_source_verifier": True,
            "python": sys.version, "static_assertions": _CHECKS}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    need(platform.python_implementation() == "CPython" and sys.version_info[:2] == (3, 12), "CPython3.12")
    need(sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.dont_write_bytecode and sys.flags.optimize == 0, "isolated -I -S -B and optimize zero")
    root = Path(args.root).resolve(strict=True)
    need(args.input == PREFIX + "static/input.json", "fixed C4 input path")
    input_raw = stable_read(root, args.input, bound=65536)
    data = strict_json(input_raw)
    output = Path(args.output)
    need(output.is_absolute() and not output.exists(), "fresh absolute report directory")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    resolved = output.resolve()
    need(resolved != temp and temp in resolved.parents and root not in resolved.parents and resolved != root, "report under RUNNER_TEMP outside repository")
    report = verify(root, data)
    report["input_identity"] = identity(input_raw)
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    need(len(raw) <= REPORT_LIMIT, "complete SOURCE report at most two MiB")
    output.mkdir(parents=False, exist_ok=False)
    with (output / "REPORT.json").open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    print(json.dumps({"schema": "heptatorch.current4403.int-scalar.static-pointer.v1",
                      "status": report["status"], "report": str(output / "REPORT.json"),
                      "identity": identity(raw)}, sort_keys=True))


if __name__ == "__main__":
    main()
