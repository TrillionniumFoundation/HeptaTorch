#!/usr/bin/env python3
"""Whole-byte source admission for the combined memory-format candidate."""
from pathlib import Path
import hashlib, json, stat, types

HERE = Path(__file__).resolve().parent
EXPECTED_SOURCE_SHA256 = "95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"
EXPECTED_RECIPE_SHA256 = "f0c81af78094ae4c4a38f861b095e34ae2bc6bedfe08b68d79a66ab30a85fe09"
EXPECTED_CONFIG_SHA256 = "275626634c407a1c3b8cf63bea24685ac9983c604138fa32c35bf35f18861cad"
EXPECTED_LOCAL_PATHS = ['added/memory_formats_previous_command.hepta', 'added/native_is_contiguous_channels_last.hepta', 'added/native_is_contiguous_command.hepta', 'added/native_is_contiguous_memory_format.hepta', 'added/native_memory_format_clone.hepta', 'added/native_memory_format_clone_channels_last.hepta', 'added/native_memory_format_clone_command.hepta', 'added/native_memory_format_clone_copy.hepta', 'added/native_tensor_contiguous.hepta', 'added/native_tensor_contiguous_channels_last_layout.hepta', 'added/native_tensor_contiguous_command.hepta', 'added/native_tensor_contiguous_copy.hepta', 'added/native_tensor_contiguous_is_channels_last.hepta', 'after/command.hepta', 'aggregate.hepta', 'before/command.hepta', 'compose.py', 'composition-inputs.json', 'project.py', 'typed-detach/after/command_argument.hepta', 'typed-detach/before/command_argument.hepta']

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def stable(path, expected=None):
    path = Path(path)
    a = path.lstat()
    raw = path.read_bytes()
    b = path.lstat()
    signature = lambda s: (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and signature(a) == signature(b) and len(raw) == a.st_size, "stable complete source " + str(path))
    need(expected is None or sha(raw) == expected, "complete source SHA256 " + str(path))
    return raw

def load_recipe():
    path = HERE / "compose.py"
    raw = stable(path, EXPECTED_RECIPE_SHA256)
    module = types.ModuleType("_heptatorch_combined_memory_format_recipe")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def evidence(bind=None):
    recipe = load_recipe()
    captures = {}
    recipe.read(HERE/"compose.py", EXPECTED_RECIPE_SHA256, captures)
    config_raw = recipe.read(HERE/"composition-inputs.json", EXPECTED_CONFIG_SHA256, captures)
    config = json.loads(config_raw)
    need(config["schema"] == "heptatorch.memory-formats-composition-inputs.v1", "fixed composition config")
    need(config["native_qualification_transferred"] is False and config["full_rewrite_complete"] is False, "no transferred or full qualification")
    result = recipe.compose_from_config(config, captures)
    need(sha(result["combined"]) == EXPECTED_SOURCE_SHA256, "whole constructed candidate")
    contract_path = HERE/"source-contract.json"
    contract_raw = stable(contract_path)
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.combined-memory-formats.source-contract.v1", "exact source contract schema")
    need(contract["source_sha256"] == EXPECTED_SOURCE_SHA256 and contract["recipe_sha256"] == EXPECTED_RECIPE_SHA256 and contract["config_sha256"] == EXPECTED_CONFIG_SHA256, "fixed literal composition identities")
    need(contract["functions"] == len(result["final_functions"]), "exact complete function count")
    need(contract["native_qualification_transferred"] is False and contract["native_executed"] is False and contract["full_rewrite_complete"] is False, "source-only contract")
    need(set(contract["local_inputs"]) == set(EXPECTED_LOCAL_PATHS), "entire exact local source input domain")
    recipe.read(contract_path, sha(contract_raw), captures)
    for relative, digest in contract["local_inputs"].items():
        path = Path(relative)
        need(not path.is_absolute() and ".." not in path.parts and str(path) == relative, "normalized admitted local source")
        recipe.read(HERE/path, digest, captures)
    for row in contract["source_inputs"]:
        recipe.read(row["path"], row["sha256"], captures)
    raw_inputs = {}
    for row in list(captures.values()):
        path = Path(row["path"])
        raw = recipe.read(path, row["sha256"], captures)
        if bind is not None:
            need(bind(path,row["sha256"]) == raw, "whole external source binding")
        raw_inputs[path] = raw
    return result, raw_inputs, sha(contract_raw)

def verify_inputs():
    result, inputs, _ = evidence()
    need(inputs[HERE/"aggregate.hepta"] == result["combined"], "actual full aggregate equals construction")
    return inputs

def verify_source(candidate, bind=None):
    result, inputs, contract_sha = evidence(bind)
    need(type(candidate) is bytes and sha(candidate) == EXPECTED_SOURCE_SHA256 and candidate == result["combined"], "entire exact supplied candidate")
    need(inputs[HERE/"aggregate.hepta"] == candidate, "entire recorded aggregate")
    return {
        "source_sha256": EXPECTED_SOURCE_SHA256,
        "functions": len(result["final_functions"]),
        "source_contract_sha256": contract_sha,
        "parent_source_sha256": sha(result["original"]),
        "typed_parent_source_sha256": sha(result["typed"]),
        "whole_original_parent_byte_inverse": True,
        "whole_typed_parent_byte_inverse": True,
        "all_three_independent_candidates_reconstructed": result["roundtrips"],
        "all_kernel_complete_bytes_preserved": True,
        "changed": sorted(set(result["typed_spec"]["changed"]) | {"command"}),
        "added": result["typed_spec"]["added"] + result["added"],
        "native_qualification_transferred": False,
        "full_upstream_contract_qualified": False
    }

def recover_parent(candidate):
    result, inputs, _ = evidence()
    need(candidate == result["combined"] and inputs[HERE/"aggregate.hepta"] == candidate, "whole candidate before original-parent inverse")
    return result["original"]

def recover_typed_parent(candidate):
    result, inputs, _ = evidence()
    need(candidate == result["combined"] and inputs[HERE/"aggregate.hepta"] == candidate, "whole candidate before typed-parent inverse")
    return result["typed"]
