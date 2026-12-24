#!/usr/bin/env python3
"""Execute the complete fixed r46 client merge after the current cold build."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

COMMON = {"path":"continuation/public_tensor_truth_value_v1/common.py","blob_sha":"f90eac5292c19f5be6318f1fb29ec9d5893877a3","bytes":9157,"sha256":"0eef6631d4ca36c9504bf3ef4a1b2c5b8db229288b8caf7e459fc305a4328670"}

def bootstrap():
    root = Path(__file__).resolve(strict=True).parents[2]
    path = root / COMMON["path"]
    raw = path.read_bytes()
    got = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
           "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if got != {k: COMMON[k] for k in got}:
        raise ValueError("whole common input")
    C = types.ModuleType("joint_client_support")
    C.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), C.__dict__)
    C.physical(path, COMMON)
    return C


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "parent", "binary", "output"):
        ap.add_argument("--" + name, required=True)
    a = ap.parse_args()
    C = bootstrap()
    R, T, O = Path(a.repository), Path(a.retained_root), Path(a.output)
    C.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "actual current isolated interpreter")
    C.need(R.is_absolute() and R.resolve(strict=True) == R and Path.cwd() == R
           and T.is_absolute() and T.resolve(strict=True) == T and T != R,
           "two exact checkout roots")
    C.need(O.is_absolute() and not O.exists() and not O.is_symlink()
           and O.parent.resolve(strict=True) == O.parent
           and not O.is_relative_to(R) and not O.is_relative_to(T), "fresh external client output")
    result = {"schema": "heptatorch.r46-joint.current-client14.v1", "status": "RUNNING",
              "native_execution": False, "full_PyTorch_qualification": False}
    try:
        raw, input_fact = C.physical(Path(a.input))
        C.need(input_fact["identity"]["sha256"] == a.input_sha256, "whole current materializer input")
        I = C.decode(raw)
        C.need(I["schema"] == "heptatorch.retained-r46.current-client-materializer-inputs.v1"
               and C.physical(T / ".git/HEAD")[0] == (I["retained_commit"] + "\n").encode(),
               "actual fixed detached retained source")
        pins = {}
        for p in I["files"]:
            C.checked_pin(p)
            body, _ = C.physical(T / p["path"], p)
            C.need(p["path"] not in pins, "complete unique materializer input")
            pins[p["path"]] = p
            if p["path"] in I["standalone_python_modules"]:
                compile(body, str(T / p["path"]), "exec", dont_inherit=True, optimize=0)
        prefix = I["prefix"]
        common = C.load_module("common", T / (prefix + "common.py"), pins[prefix + "common.py"])
        materializer = C.load_module("joint_original_materializer", T / (prefix + "materialize.py"),
                                     pins[prefix + "materialize.py"])
        returned = materializer.materialize(T / prefix, Path(a.parent), O, Path(a.binary))
        proof_raw, proof_fact = C.physical(O / "SOURCE_PROOF.json", track=False)
        proof = C.decode(proof_raw)
        C.need(returned == {"path": str(O / "SOURCE_PROOF.json"),
                           "bytes": proof_fact["identity"]["bytes"], "sha256": proof_fact["identity"]["sha256"]}
               and proof["schema"] == "heptatorch.combined-client.public-reconstruction.r46.v1"
               and proof["status"] == "PASS_COMPLETE_CLIENT14_SOURCE_MERGE"
               and proof["native_execution_performed"] is False
               and proof["native_image_modified"] is False and proof["runtime_arithmetic_added_in_Python"] is False,
               "whole original actual client merge")
        for key in ("complete_parent_inverse", "all_three_complete_component_deltas_commute",
                    "all12_other_hardsigmoid_client_files_unchanged", "all_other_Tensor_and_Module_AST_unchanged",
                    "byte_identical_to_original_root_client14"):
            C.need(proof[key] is True, "original complete client source predicate")
        files = {}
        for name, expected in I["expected_integrated_client14"].items():
            body, fact = C.physical(O / "client14" / name, track=False)
            C.need({k: fact["identity"][k] for k in ("bytes", "sha256")} == expected,
                   "all fourteen complete integrated modules")
            compile(body, str(O / "client14" / name), "exec", dont_inherit=True, optimize=0)
            files[name] = fact
        C.need(len(files) == 14 and sorted(p.relative_to(O / "client14").as_posix()
                   for p in (O / "client14").rglob("*") if p.is_file()) == sorted(files),
               "exact integrated fourteen-file tree")
        C.stable()
        result.update(status="PASS_CURRENT_R46_COMPLETE_CLIENT14", input=input_fact,
                      complete_original_proof={"fact": proof_fact, "value": proof},
                      complete_integrated_client14=files, complete_fixed_inputs=list(C.WATCH.values()))
    except BaseException as exc:
        result.update(status="FAIL_CURRENT_R46_CLIENT_PRESERVED",
                      primary={**C.error(exc), "traceback": traceback.format_exc()})
        O.mkdir(parents=True, exist_ok=True)
    finally:
        sys.modules.pop("joint_original_materializer", None)
        sys.modules.pop("common", None)
    fact = C.put(O / "report.json", result)
    print(json.dumps({"status": result["status"], "complete_report": fact}, sort_keys=True, allow_nan=False))
    return 0 if result["status"] == "PASS_CURRENT_R46_COMPLETE_CLIENT14" else 1


if __name__ == "__main__":
    raise SystemExit(main())
