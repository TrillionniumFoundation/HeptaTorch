#!/usr/bin/env python3
"""Bind the actual fused tanh VJP pair with every complete original F32 ancestry."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SHARED = REPO / "tests/training_f32_tanh_vjp_fma_shared_v1"
HISTORICAL = Path("/data/heptatorch-native-gap-r5-f32-nonleaf3348-cold-r137-v1")
SOURCE = dict(bytes=11117679, sha256="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9")
NATIVE = dict(bytes=12525568, sha256="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7")
FUNCTIONS = 3395

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete current binding input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete current binding input " + str(path))
    return raw

def configuration(get=read):
    raw = get(HERE / "configuration.json")
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.training-f32-tanh-vjp-fma.nonleaf16.actual-binding.v1"
         and value["status"] == "READY_ACTUAL_OBSERVED_PAIR",
         "a real completed3395 pair observation is required")
    need(value["source"] == SOURCE and value["native"] == NATIVE and
         value["functions"] == FUNCTIONS and value["reference_sha256"] ==
         "4b5360eda9efd086159b16f6d0a16f90130c847a538183c7b0c150a3a259c970",
         "literal current image and unchanged original fixed reference")
    need(Path(value["paired"]).is_absolute() and Path(value["profile_path"]).is_absolute()
         and len(value["profile_sha256"]) == 64, "actual absolute pair and profile paths")
    return value

def frozen_sources(get=read):
    lock = json.loads(get(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.training-f32-tanh-vjp-fma.nonleaf16.sources.v1",
         "complete source-lock schema")
    need(lock["shared"] and "tests/training_f32_tanh_vjp_fma_shared_v1/admission.py" in lock["shared"],
         "complete frozen current shared reader closure")
    for collection in ("own", "shared", "basis", "production"):
        for name, wanted in lock[collection].items():
            relative = Path(name)
            need(not relative.is_absolute() and ".." not in relative.parts,
                 "contained frozen source path")
            need(pin(get(REPO / relative)) == wanted, "every complete locked " + collection + " source " + name)
    return lock

def _module(get):
    frozen_sources(get)
    path = SHARED / "admission.py"
    raw = get(path)
    name = "training_f32_tanh_vjp_fma_nonleaf16_original_shared_admission"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    need(get(path) == raw, "whole original current shared reader unchanged")
    module.validate_inverse()
    return module

def lineage(paired, get):
    """Retain the entire original3395 ancestry and independently undo the FMA VJP."""
    paired = Path(paired)
    config = configuration(get)
    old_paired = Path(config["original_paired"])
    old_binding_path = REPO / "tests/training_f32_joint3395_nonleaf16_v1/binding.py"
    old_binding_raw = get(old_binding_path)
    need(pin(old_binding_raw) == dict(bytes=9522,
         sha256="49a08df4d3582c627c9d98d7b62000b2a1ba241122582e01df5b3fc7b200f1cf"),
         "the complete original3395 consumer binding")
    spec = importlib.util.spec_from_file_location("tanh_fma_original3395_lineage", old_binding_path)
    original = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = original
    spec.loader.exec_module(original)
    original.frozen_sources(get)
    original_lineage = original.lineage(old_paired, get)
    need(get(old_binding_path) == old_binding_raw,
         "original3395 lineage helper unchanged at its real physical file")
    parent = get(old_paired / "composed/aggregate.hepta")
    parent_raw = get(old_paired / "composed/source-admission.json")
    parent_pin = dict(bytes=11117635,
         sha256="fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795")
    parent_proof_pin = dict(bytes=372997,
         sha256="50d1c86a8d00d136f4aa037692c21abd1b6fd8fd478a7bf8276a9320712dd929")
    need(pin(parent) == parent_pin and pin(parent_raw) == parent_proof_pin,
         "whole actual original3395 parent and source proof")
    current = get(paired / "composed/aggregate.hepta")
    raw = get(paired / "composed/source-admission.json")
    proof = json.loads(raw)
    need(pin(current) == SOURCE and proof["source"] == SOURCE and
         pin(raw) == dict(bytes=723660,
          sha256="b5bf27f164385b150312df15da1a3298622ab8c08650f7ef3649e70797dfac2e") and
         proof["status"] == "PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY" and
         proof["schema"] == "heptatorch.f32-tanh-vjp-fma.source.v1" and
         proof["functions"] == FUNCTIONS and proof["all_complete_inputs_unchanged"] and
         proof["all3395_function_SSA_checked"] and
         proof["original_native_highest_SSA_slot_limit"] == 2047 and
         proof["actual_source_highest_SSA_slot"] <= 2047,
         "whole actual one-function successor and full original compiler admission")
    need(proof["parent"] == parent_pin and proof["parent_source_admission"] == parent_proof_pin and
         proof["parent_source_path"] == str(old_paired / "composed/aggregate.hepta") and
         proof["parent_source_report_path"] == str(old_paired / "composed/source-admission.json") and
         proof["parent_report"] == json.loads(parent_raw),
         "complete original parent report and physical input paths without projection")
    for collection in ("inputs", "parents"):
        for filename, wanted in proof[collection].items():
            need(pin(get(Path(filename))) == wanted,
                 "every complete fused VJP source input " + filename)
    producer = REPO / "tools/current_runtime/rankn_f32_tanh_vjp_fma_v1"
    source_lock = json.loads(get(producer / "inputs-lock.json"))
    need(source_lock["schema"] == "heptatorch.f32-tanh-vjp-fma.complete-inputs.v1",
         "the entire actual one-function producer source lock")
    for name, wanted in source_lock["files"].items():
        rel = Path(name)
        need(not rel.is_absolute() and ".." not in rel.parts and
             pin(get(producer / rel)) == wanted, "whole source producer file " + name)
    graft_path = producer / "graft.py"
    graft_raw = get(graft_path)
    spec = importlib.util.spec_from_file_location("tanh_fma_original16_complete_graft", graft_path)
    graft = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = graft
    spec.loader.exec_module(graft)
    candidate, inverse = graft.generate(parent)
    need(candidate == current and inverse == proof["graft"] and
         get(graft_path) == graft_raw,
         "complete actual candidate regenerated and every original3395 byte recovered")
    before, after = graft.functions(parent), graft.functions(current)
    closure = proof["complete_existing_fmaf_closure"]
    need("fmaf" in closure and closure,
         "complete existing fused primitive transitive closure")
    for name, row in closure.items():
        body = row["body"].encode()
        need(body == before[name] == after[name] and pin(body) == row["identity"],
             "every complete existing fused primitive dependency " + name)
    names = ("old-split-derivative", "wrong-sign-mask", "wrong-fma-sign-argument",
             "changed-outer-gradient-multiply", "changed-sigmoid",
             "original-full-call-ABI", "original-full-SSA-definition",
             "remove-existing-whole-fmaf")
    need(tuple(x["name"] for x in proof["corruption_controls"]) == names and
         all(x["status"] == "PASS_EXPECTED_REJECTION" for x in proof["corruption_controls"]),
         "all eight actual complete source corruption controls")
    need(not proof["native_built"] and not proof["native_executed"] and
         not proof["Torch_executed"] and not proof["runtime_qualified"] and
         not proof["numerical_qualification_transferred"],
         "source evidence is not numerical qualification")
    return dict(status="PASS_COMPLETE_FMA_TO3395_TO3351_TO3348_SOURCE_INVERSES",
                current=SOURCE, original3395=parent_pin,
                current_source_admission=pin(raw),
                original3395_source_admission=parent_proof_pin,
                original3395_lineage=original_lineage,
                complete_current_to_original3395_inverse=inverse,
                complete_existing_fmaf_closure=closure,
                corruption_controls=proof["corruption_controls"],
                numerical_qualification_transferred=False)

def admit(paired, get=read):
    config = configuration(get)
    paired = Path(paired)
    need(str(paired) == config["paired"], "exact actual current paired root")
    module = _module(get)
    profile_raw = get(Path(config["profile_path"]))
    need(pin(profile_raw)["sha256"] == config["profile_sha256"],
         "full real observed profile")
    result = module.admit(paired, Path(config["profile_path"]), config["profile_sha256"])
    need(result["source"] == SOURCE and result["native"] == NATIVE,
         "the current full paired reader admits the actual chosen image")
    for filename, wanted in result["inputs"].items():
        need(pin(get(Path(filename))) == wanted, "each whole current cold input " + filename)
    result["complete_f32_source_lineage"] = lineage(paired, get)
    result["consumer_configuration"] = pin(get(HERE / "configuration.json"))
    frozen_sources(get)
    need(get(Path(config["profile_path"])) == profile_raw, "whole actual profile unchanged")
    return result
