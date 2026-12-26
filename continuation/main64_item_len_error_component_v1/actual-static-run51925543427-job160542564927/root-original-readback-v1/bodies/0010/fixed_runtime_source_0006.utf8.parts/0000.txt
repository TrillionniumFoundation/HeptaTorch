"""Static, current-parent item/len source admission. Never import a client or run HIA."""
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

PREFIX = "continuation/main64_item_len_error_component_v1/"
MANIFEST_PIN = {"path":"continuation/main64_item_len_error_component_v1/client14-manifest.json","blob_sha":"68351c2e3e0b7e77e5e7b049cd262798a9987408","bytes":33828,"sha256":"da048d06003e4f9e10debd432a8175902375272e987a216a0e2071bd3841cf3c"}
PARENT_INPUT_PIN = {"path":"continuation/main64_requires_grad_attribute_source_v1/production-v1/input.json","blob_sha":"a6cf6de6ea78483f4f0e05fef0e3b98edb0bd13a","bytes":366338,"sha256":"27681e2537e5f12614a94d9b8a1c925e447a7dc88cf293174d39b4177046894a"}
CLIENT_NAMES = ["heptatorch/__init__.py","heptatorch/_functional.py","heptatorch/_functional_binary.py","heptatorch/_functional_complex.py","heptatorch/_functional_ops.py","heptatorch/_functional_partition.py","heptatorch/_functional_selection.py","heptatorch/_grad_mode.py","heptatorch/_hooks.py","heptatorch/_native.py","heptatorch/_rankn.py","heptatorch/_tensor.py","heptatorch/nn.py","heptatorch/optim.py"]
ORIGINAL_LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
SCHEMA = "heptatorch.current4403.item-len.static-input.v1"
_CHECKS = 0


def need(condition, message):
    global _CHECKS
    if not condition:
        raise ValueError("item-len SOURCE: " + message)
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
    tree = ast.parse(raw.decode("utf-8"), filename="<fixed-donor-source>", mode="exec")
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            key = node.targets[0].id
            if key in ("BEFORE", "AFTER"):
                need(key not in found, "unique donor literal")
                value = ast.literal_eval(node.value)
                need(type(value) is str and value.endswith("\n"), "complete donor method string")
                found[key] = value.encode("utf-8")
    need(set(found) == {"BEFORE", "AFTER"} and found["BEFORE"] != found["AFTER"], "two distinct complete donor literals")
    return found["BEFORE"], found["AFTER"]


def validate_edits(edits):
    need(type(edits) in (tuple, list) and len(edits) == 2, "exact two method edits")
    for before, after in edits:
        need(type(before) is bytes and type(after) is bytes and before and after and before != after, "nonempty exact byte edits")


def apply_exact(raw, edits):
    need(type(raw) is bytes, "original Tensor bytes")
    validate_edits(edits)
    result = raw
    for before, after in edits:
        need(result.count(before) == 1 and result.count(after) == 0, "unique complete original method and absent successor")
        result = result.replace(before, after, 1)
        need(result.count(after) == 1 and result.count(before) == 0, "unique complete successor")
    return result


def inverse_exact(raw, edits):
    need(type(raw) is bytes, "candidate Tensor bytes")
    validate_edits(edits)
    result = raw
    for before, after in reversed(edits):
        need(result.count(after) == 1 and result.count(before) == 0, "inverse requires unique complete successor")
        result = result.replace(after, before, 1)
        need(result.count(before) == 1 and result.count(after) == 0, "unique complete reconstructed original")
    return result


def verify_round_trip(before, after, edits):
    need(apply_exact(before, edits) == after, "complete forward bytes")
    need(inverse_exact(after, edits) == before, "complete inverse bytes")
    need(apply_exact(before, tuple(reversed(edits))) == after, "independent edits commute")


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


def verify_tensor_ast(before, after):
    old_text, new_text = before.decode("utf-8"), after.decode("utf-8")
    old_tree = ast.parse(old_text, filename="<parent-Tensor>")
    new_tree = ast.parse(new_text, filename="<candidate-Tensor>")
    old_classes = [x for x in old_tree.body if isinstance(x, ast.ClassDef) and x.name == "Tensor"]
    new_classes = [x for x in new_tree.body if isinstance(x, ast.ClassDef) and x.name == "Tensor"]
    need(len(old_classes) == len(new_classes) == 1, "unique Tensor class")
    old_class, new_class = old_classes[0], new_classes[0]
    old_methods = [x for x in old_class.body if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))]
    new_methods = [x for x in new_class.body if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))]
    need([x.name for x in old_methods] == [x.name for x in new_methods], "all method names/order including property accessors")
    need(sum(x.name == "item" for x in old_methods) == sum(x.name == "__len__" for x in old_methods) == 1, "unique changed methods")
    need(not any(x.name in ("__int__", "__float__", "__index__") for x in new_methods), "unrequested scalar protocols absent")
    unchanged = []
    old_lines, new_lines = old_text.splitlines(keepends=True), new_text.splitlines(keepends=True)
    for ordinal, (left, right) in enumerate(zip(old_methods, new_methods)):
        if left.name not in ("item", "__len__"):
            old_raw, new_raw = node_raw(old_lines, left), node_raw(new_lines, right)
            need(old_raw == new_raw, "complete unchanged Tensor method: " + left.name)
            unchanged.append({"ordinal": ordinal, "name": left.name, "identity": identity(old_raw)})
    old_class.body = [x for x in old_class.body if not isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) or x.name not in ("item", "__len__")]
    new_class.body = [x for x in new_class.body if not isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) or x.name not in ("item", "__len__")]
    need(ast.dump(old_tree, include_attributes=False) == ast.dump(new_tree, include_attributes=False), "all other complete module AST nodes preserved")
    return unchanged


def verify(root, data):
    need(type(data) is dict and set(data) == {"schema", "program", "test_program", "manifest", "parent_input", "files", "file_count", "python_files", "full_file_bytes", "static_budget", "scope"}, "static input fields")
    need(data["schema"] == SCHEMA, "static input schema")
    need(data["manifest"] == MANIFEST_PIN and data["parent_input"] == PARENT_INPUT_PIN, "immutable source authority pins")
    need(data["program"]["path"] == PREFIX + "static/verify_current_source.py" and data["test_program"]["path"] == PREFIX + "static/test_source_contract.py", "exact static-only programs")
    need(data["static_budget"] == {"process_seconds": 120, "kill_grace_seconds": 10, "job_minutes": 6}, "finite SOURCE limits unchanged")
    need(data["scope"] == "SOURCE_ONLY_NO_CLIENT_IMPORT_NO_NATIVE", "source-only input")
    files = data["files"]
    need(type(files) is list and len(files) == data["file_count"] == 21, "complete 21 source inputs")
    paths = [p["path"] for p in files]
    need(paths == sorted(set(paths)), "unique sorted physical paths")
    need(data["python_files"] == sum(p.endswith(".py") for p in paths) == 19, "source Python inventory")
    need(type(data["full_file_bytes"]) is int and data["full_file_bytes"] == sum(p["bytes"] for p in files), "exact whole source byte total")
    bodies = {p["path"]: read_pin(root, p) for p in files}
    by_path = {p["path"]: p for p in files}
    need(Path(__file__).resolve() == root / data["program"]["path"], "actual verifier path")
    manifest = strict_json(bodies[MANIFEST_PIN["path"]])
    parent = strict_json(bodies[PARENT_INPUT_PIN["path"]])
    need(manifest["schema"] == "heptatorch.current4403.item-len.source-component.v1", "component schema")
    need(manifest["parent_input"] == PARENT_INPUT_PIN, "exact parent authority")
    need(parent["original14_limits"] == manifest["original14_limits"] == ORIGINAL_LIMITS, "all fourteen original limits")
    need(sorted(parent["client14"]) == CLIENT_NAMES, "parent complete14 logical names")
    need(sum(x["bytes"] for x in parent["client14"].values()) == 352637, "parent complete14 bytes")
    before_rows, after_rows = manifest["before_client14"], manifest["after_client14"]
    validate_client_rows(before_rows, after_rows, parent["client14"])
    need(manifest["parent_client14_count"] == manifest["after_client14_count"] == 14 and manifest["unchanged_client_count"] == 13, "component cardinalities")
    need(manifest["parent_client14_bytes"] == 352637 and manifest["after_client14_bytes"] == 352667, "component byte totals")
    need(sum(x["pin"]["bytes"] for x in before_rows) == 352637 and sum(x["pin"]["bytes"] for x in after_rows) == 352667, "actual mapped byte totals")
    expected_pins = [MANIFEST_PIN, PARENT_INPUT_PIN, data["program"], data["test_program"]]
    expected_pins += [x["pin"] for x in before_rows + after_rows]
    expected_pins += [x["carrier"] for x in manifest["donors"]]
    expected = {}
    for pin in expected_pins:
        if pin["path"] in expected:
            need(expected[pin["path"]] == pin, "union duplicate full identity")
        expected[pin["path"]] = pin
    need(by_path == expected, "complete exact runtime union")
    donors = manifest["donors"]
    need([x["name"] for x in donors] == ["item", "len"], "fixed donor order")
    edits = []
    for row in donors:
        before_literal, after_literal = donor_literals(bodies[row["carrier"]["path"]])
        need(before_literal == row["complete_before"].encode("utf-8") and after_literal == row["complete_after"].encode("utf-8"), "AST literal equals complete manifest text")
        need(identity(before_literal) == row["before_identity"] and identity(after_literal) == row["after_identity"], "whole donor method identity")
        need({k: row["original"][k] for k in ("blob_sha", "bytes", "sha256")} == {k: row["carrier"][k] for k in ("blob_sha", "bytes", "sha256")}, "whole immutable donor source")
        edits.append((before_literal, after_literal))
    old = next(x["pin"] for x in before_rows if x["logical_path"] == "heptatorch/_tensor.py")
    new = next(x["pin"] for x in after_rows if x["logical_path"] == "heptatorch/_tensor.py")
    need(old["blob_sha"] == "2b875970327f83fe0840456995d92ccc6cd1f5e8" and old["bytes"] == 129481, "current requires_grad parent Tensor")
    before, after = bodies[old["path"]], bodies[new["path"]]
    verify_round_trip(before, after, edits)
    preserved = verify_tensor_ast(before, after)
    for region in manifest["preserved_regions"]:
        raw = region["complete_raw"].encode("utf-8")
        need(identity(raw) == region["identity"] and before.count(raw) == after.count(raw) == 1, "whole protected region: " + region["label"])
    compiled = []
    for row in after_rows:
        raw = bodies[row["pin"]["path"]]
        tree = ast.parse(raw.decode("utf-8"), filename=row["logical_path"], mode="exec")
        compile(tree, row["logical_path"], "exec", dont_inherit=True, optimize=0)
        compiled.append(row["logical_path"])
    need(len(compiled) == 14 and len(set(compiled)) == 14, "fourteen distinct candidate texts parsed/compiled")
    return {"schema": "heptatorch.current4403.item-len.static-report.v1", "status": "PASS_SOURCE_ONLY",
            "scope": data["scope"], "input_source_files": len(files), "input_source_bytes": data["full_file_bytes"],
            "runtime_python_files": data["python_files"], "candidate_client_texts_compiled": compiled,
            "compile_count_distinct_clients": 14, "parent_client14_bytes": 352637, "candidate_client14_bytes": 352667,
            "changed_methods": ["Tensor.item", "Tensor.__len__"], "full_forward_inverse": True,
            "independent_edit_commutation": True, "unchanged_client_count": 13,
            "unchanged_tensor_methods": preserved, "protected_regions": [x["label"] for x in manifest["preserved_regions"]],
            "original14_limits": ORIGINAL_LIMITS, "original_NLL_preserved": True, "requires_grad_preserved": True,
            "client_imported": False, "donor_transform_executed": False, "HIA_executed": False,
            "native_qualification": False, "numerical_qualification": False,
            "actual_CPython_source_verifier": True, "python": sys.version, "static_assertions": _CHECKS}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    need(platform.python_implementation() == "CPython" and sys.version_info[:2] == (3, 12), "CPython3.12")
    need(sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.dont_write_bytecode, "isolated -I -S -B")
    root = Path(args.root).resolve(strict=True)
    need(args.input == PREFIX + "static/input.json", "fixed static input path")
    input_raw = stable_read(root, args.input, bound=65536)
    data = strict_json(input_raw)
    output = Path(args.output)
    need(output.is_absolute() and not output.exists(), "fresh absolute report directory")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    resolved = output.resolve()
    need(resolved != temp and temp in resolved.parents and root not in resolved.parents and resolved != root, "report under RUNNER_TEMP outside repository")
    report = verify(root, data)
    report["input_identity"] = identity(input_raw)
    output.mkdir(parents=False, exist_ok=False)
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with (output / "REPORT.json").open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    print(json.dumps({"schema": "heptatorch.current4403.item-len.static-pointer.v1",
                      "status": report["status"], "report": str(output / "REPORT.json"),
                      "identity": identity(raw)}, sort_keys=True))


if __name__ == "__main__":
    main()
