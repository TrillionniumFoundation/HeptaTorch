#!/usr/bin/env python3
"""Bind the current paired image while retaining the complete historical F32 donor."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SHARED = REPO / "tests/training_f32_joint3395_shared_v1"
HISTORICAL = Path("/data/heptatorch-native-gap-r5-f32-nonleaf3348-cold-r137-v1")
SOURCE = dict(bytes=11117635, sha256="fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795")
NATIVE = dict(bytes=12525568, sha256="7addbce8a9aab618099a6296349b13db87f8b352fec634f57cddbac648b90d52")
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
    need(value["schema"] == "heptatorch.training-f32-joint3395.nonleaf16.actual-binding.v1"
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
    need(lock["schema"] == "heptatorch.training-f32-joint3395.nonleaf16.sources.v1",
         "complete source-lock schema")
    need(lock["shared"] and "tests/training_f32_joint3395_shared_v1/admission.py" in lock["shared"],
         "complete frozen current shared reader closure")
    for collection in ("own", "shared"):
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
    name = "training_f32_joint3395_nonleaf16_original_shared_admission"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    need(get(path) == raw, "whole original current shared reader unchanged")
    module.validate_inverse()
    return module

def lineage(paired, get):
    """Reconstruct all original3348 bytes through the current Q60 and training inverse."""
    paired = Path(paired)
    current = get(paired / "composed/aggregate.hepta")
    raw = get(paired / "composed/source-admission.json")
    proof = json.loads(raw)
    need(pin(current) == SOURCE and proof["source"] == SOURCE and proof["functions"] == FUNCTIONS
         and proof["status"] == "PASS_COMPLETE_TRAINING_JOINT3395_SOURCE_ONLY"
         and proof["all_complete_inputs_unchanged"]
         and proof["all3395_function_SSA_checked"]
         and proof["original_native_highest_SSA_slot_limit"] == 2047
         and proof["actual_source_highest_SSA_slot"] <= 2047,
         "full current source and original compiler admission")
    graft = proof["graft"]
    need(graft["joint_parent_complete_inverse"] and
         graft["training_parent_complete_ordered_projection"] and
         graft["complete_3392_parent_inverse"] and
         graft["complete_3348_math_parent_inverse"] and
         graft["complete_training_source_reproduced"] and
         graft["conflicts"] == [] and graft["added_name_collisions"] == [],
         "entire disjoint training and mathematical source ancestry")
    for collection in ("inputs", "parents"):
        for filename, wanted in proof[collection].items():
            need(pin(get(Path(filename))) == wanted, "every complete original3395 producer input " + filename)
    config = configuration(get)
    math = Path(config["math_source"])
    q_source = get(math / "aggregate.hepta")
    q_raw = get(math / "source-admission.json")
    q = json.loads(q_raw)
    inverse_raw = get(math / "whole-parent-inverse.json")
    inverse = json.loads(inverse_raw)
    historical_source = get(HISTORICAL / "composed/aggregate.hepta")
    historical_pin = dict(bytes=10960271, sha256="d5e8ba41495f1f20fa1ed47c3f370a1b7221429bd8906a7a9442556a8290bc8a")
    need(pin(historical_source) == historical_pin and pin(q_raw) == proof["actual_q60_source_admission"]
         and pin(inverse_raw) == proof["actual_q60_inverse"] == q["whole_parent_inverse"],
         "entire historical donor and actual mathematical receipts")
    need(q["status"] == "PASS_COMPLETE_SOURCE_INVERSE" and q["functions"] == 3351
         and q["parent"] == historical_pin and q["source"] == pin(q_source) == graft["math_parent"]
         and q["complete_parent_inverse"] and q["all3351_function_SSA_checked"]
         and q["whole_call_arities_and_DAG_checked"] and q["all_inputs_unchanged"]
         and not q["native_executed"] and not q["numerically_qualified"],
         "whole Q60 source admission without numerical qualification transfer")
    size = graft["training_append"]["bytes"]
    need(isinstance(size, int) and 0 < size < len(current), "nonempty complete training suffix")
    appended = current[-size:]
    need(pin(appended) == graft["training_append"], "every appended training byte")
    restored = current[:-size]
    need(set(graft["complete_replacements"]) == set(graft["changed_joint"]),
         "every whole training replacement is declared")
    for name in reversed(graft["changed_joint"]):
        change = graft["complete_replacements"][name]
        before, after = change["original"].encode(), change["replacement"].encode()
        need(pin(before) == change["original_identity"] and pin(after) == change["replacement_identity"]
             and restored.count(after) == 1, "entire training inverse body " + name)
        restored = restored.replace(after, before, 1)
    need(restored == q_source, "all original3351 bytes restored from the current candidate")
    math_size = inverse["appended"]["bytes"]
    need(isinstance(math_size, int) and 0 < math_size < len(q_source) and
         pin(q_source[-math_size:]) == inverse["appended"],
         "complete Q60 helper suffix")
    math_restored = q_source[:-math_size]
    before, after = inverse["whole_before"].encode(), inverse["whole_after"].encode()
    need(before == graft["numerical_original_body"].encode() and
         after == graft["numerical_replacement_body"].encode() and
         math_restored.count(after) == 1,
         "entire frozen forward numerical replacement")
    math_restored = math_restored.replace(after, before, 1)
    need(math_restored == historical_source and inverse["source"] == pin(q_source) and
         inverse["restored_parent"] == historical_pin and inverse["complete_parent_inverse"],
         "every original3348 byte restored independently")
    need(inverse["append_order"] == q["added"] == graft["numerical_added"] ==
         ["ranknf32nonleafmath_q60mul", "ranknf32nonleafmath_q60ratio", "ranknf32nonleafmath_tanh_word"],
         "all and only the three whole mathematical helpers")
    return dict(status="PASS_COMPLETE_CURRENT_TO3351_TO3348_SOURCE_INVERSES",
                current=SOURCE, mathematical=pin(q_source), historical=historical_pin,
                current_source_admission=pin(raw), mathematical_admission=pin(q_raw),
                whole_current_to_math_inverse=True, whole_math_to_original_inverse=True,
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
