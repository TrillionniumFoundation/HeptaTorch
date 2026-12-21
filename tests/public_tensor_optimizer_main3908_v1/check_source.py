#!/usr/bin/env python3
"""Complete optimizer Python source and explicit NON_NATIVE interface gate."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOURCE = {"bytes":12901676,"sha256":"ee3eabee9e9c7007a8f4f56096313d70609cdcfa3d06ac33056fb881298d9293"}
FILES = ("options.py","protocol.py","state.py","stateio.py","loading.py","owned.py",
         "sgd.py","adamw.py","runtime.py","__init__.py","heptatorch-optim.py")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return {"bytes":len(raw), "sha256":hashlib.sha256(raw).hexdigest()}


def pairs(rows):
    value = {}
    for key, item in rows:
        need(key not in value, "duplicate JSON key")
        value[key] = item
    return value


def decode(raw):
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs,
                      parse_constant=lambda word: (_ for _ in ()).throw(ValueError(word)))


def physical(info):
    return [info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns, info.st_nlink]


def relative(value):
    name = PurePosixPath(value)
    need(type(value) is str and value and str(name) == value and not name.is_absolute()
         and ".." not in name.parts and "\\" not in value, "fixed relative input")
    result = ROOT
    for part in name.parts:
        result /= part
        need(not result.is_symlink(), "input path has no symlink")
    return result


def read(path, expected, rows):
    path = Path(path)
    need(not path.is_symlink(), "regular exact input")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode), "regular input descriptor")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) and len(raw) == before.st_size,
         "whole stable input")
    fact = identity(raw)
    need(fact == {key:expected[key] for key in ("bytes","sha256")}, "whole input identity")
    if "blob_sha" in expected:
        # Standard Git object identity, not an alternate source/image predicate.
        need(hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
             == expected["blob_sha"], "whole Git source identity")
    row = {"identity":fact, "physical":physical(after)}
    key = str(path.resolve(strict=True))
    need(key not in rows or rows[key] == row, "repeated complete source unchanged")
    rows[key] = row
    return raw


def write(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(0o600)
    need(path.read_bytes() == raw, "whole result readback")


def run(a):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated CPython3.12 -I -S -B with assertions")
    need(re.fullmatch("[0-9a-f]{64}", a.source_lock_sha256), "fixed source-lock SHA256")
    output = a.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh exact output")
    output.mkdir(parents=True)
    rows, checks = {}, []
    report = dict(schema="heptatorch.optimizer3924.public-python-source.v1",
                  status="FAIL_COMPLETE_PUBLIC_SOURCE", actual_Python=True,
                  source=SOURCE, actual_native=False, actual_Torch=False,
                  actual_math_qualification=False, native_image=None,
                  old_image_qualification_transferred=False, error=None,
                  complete_checks=checks, complete_inputs=rows)
    def check(label, ok):
        need(ok, label)
        checks.append({"label":label, "passed":True})
    try:
        lock_path = HERE / "source-inputs.json"
        lock_raw = lock_path.read_bytes()
        check("exact source-lock", identity(lock_raw)["sha256"] == a.source_lock_sha256)
        lock_raw = read(lock_path, identity(lock_raw), rows)
        fixed = decode(lock_raw)
        check("complete public source-lock schema and3924 source",
              fixed["schema"] == "heptatorch.optimizer3924.public-python-inputs.v1"
              and fixed["source"] == SOURCE and fixed["native_execution_enabled"] is False
              and fixed["native_image"] is None and set(fixed["sources"]) == set(FILES))
        sources = {}
        for name in FILES:
            pin = fixed["sources"][name]
            raw = read(relative(pin["path"]), pin, rows)
            source = raw.decode("utf-8", "strict")
            tree = ast.parse(source, filename=pin["path"])
            compile(tree, pin["path"], "exec", dont_inherit=True, optimize=0)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports = [item.name.split(".")[0] for item in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    imports = [(node.module or "").split(".")[0]]
                else:
                    continue
                check("public import remains in source-bound interface: " + name + ":" + str(node.lineno),
                      all(item not in {"torch","numpy","math","subprocess","ctypes","socket","urllib"}
                          for item in imports))
            sources[name] = source
            check("complete compiled production source: " + name, True)
        basis_pin = fixed["archived_adapter"]
        basis = decode(read(relative(basis_pin["path"]), basis_pin, rows))
        before = basis["complete_sources"]
        check("complete archived8-source interface retained", len(before) == 8)
        torch_pin = fixed["pinned_Torch_sources"]
        torch = decode(read(relative(torch_pin["path"]), torch_pin, rows))
        check("complete pinned Torch2.15 SOURCE target",
              torch["repository"] == "pytorch/pytorch" and torch["tag"] == "v2.15.0"
              and torch["actual_loaded_Torch"] is False and len(torch["files"]) == 4)
        for source in torch["files"]:
            raw = source["body"].encode("utf-8")
            check("whole official Torch source: " + source["path"],
                  identity(raw) == {key:source[key] for key in ("bytes","sha256")})
        for role in ("source_contract","original_state_functions","original_owner_and_rollback",
                     "module_runtime","module_nn"):
            pin = fixed["dependencies"][role]
            read(relative(pin["path"]), pin, rows)
            check("complete fixed dependency: " + role, True)
        contract_pin = fixed["dependencies"]["source_contract"]
        contract = decode(read(relative(contract_pin["path"]), contract_pin, rows))
        check("own3924 source population and all original bounds",
              contract["source"] == SOURCE and contract["complete_counts"]["core_functions"] == 3924
              and contract["complete_counts"]["all_calls"] == 43728
              and contract["complete_counts"]["external_calls"] == 32638
              and contract["native_execution_enabled"] is False)
        controls_pin = fixed["interface_controls"]
        control_raw = read(relative(controls_pin["path"]), controls_pin, rows)
        control = types.ModuleType("optimizer3924_explicit_non_native_controls")
        control.__file__ = str(relative(controls_pin["path"]))
        exec(compile(control_raw, control.__file__, "exec", dont_inherit=True, optimize=0), control.__dict__)
        result = control.run(sources, before)
        check("explicit NON_NATIVE controls complete",
              result["status"] == "PASS_NON_NATIVE_INTERFACE_CONTROLS"
              and result["actual_Python"] is True and result["actual_native"] is False
              and result["actual_Torch"] is False and result["actual_math_qualification"] is False
              and result["full_HIA_compatibility_qualified"] is False
              and result["cases"] == len(result["complete_results"])
              and all(item["passed"] is True for item in result["complete_results"]))
        report["complete_interface_controls"] = result
        for path, before_row in list(rows.items()):
            after_rows = {}
            read(Path(path), before_row["identity"], after_rows)
            check("whole source unchanged after controls: " + path,
                  after_rows[path] == before_row)
        report.update(status="PASS_COMPLETE_PUBLIC_PYTHON_SOURCE_ONLY",
                      complete_inputs_unchanged=True, checks=len(checks),
                      public_native_admission="PENDING_OWN3924_IMAGE_AND_JOINT_MODULE_OPTIMIZER")
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        write(output / "result.json", report)
    print(json.dumps({"status":report["status"],"checks":len(checks),
                      "NON_NATIVE_controls":report["complete_interface_controls"]["cases"]},
                     sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())
