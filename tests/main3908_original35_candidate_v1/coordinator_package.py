"""Whole source custody for the explicit main3908 original35 coordinator."""
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import stat

from main3908_original35_candidate_v1 import context

NS = "tests/main3908_original35_candidate_v1"
CONTRACT_PATH = NS + "/coordinator-contract.json"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
GROUPS = ("bool27", "original76", "integral24", "sum_f32_17", "current35", "base270",
          "sum32", "live32", "logical147", "resource7", "asstrided16", "cat4", "metadata10",
          "generator131", "public_f64_logical192", "f64_48", "half47", "half_logical264",
          "half_transactions12", "numeric_predicates", "bf16_copy", "half_mul", "half_neg",
          "half_addsub", "wide_neg", "half_div", "public_f64_arithmetic",
          "same_f64_arithmetic", "typed_relu", "signbit", "typed_index_select", "indexed_f32",
          "forward_nograd", "join_forward", "spatial_forward")
COUNTS = (27,76,24,17,35,270,32,32,147,7,16,4,10,131,192,48,47,264,12,485,
          280,312,371,1006,405,1196,2541,5088,776,97,866,331,462,414,344)


def need(value, message):
    if not value:
        raise ValueError("original35 complete source package: " + message)


def identity(raw):
    need(type(raw) is bytes, "original bytes")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def path(repository, relative):
    need(type(relative) is str and relative and "\\" not in relative, "relative source spelling")
    p = PurePosixPath(relative)
    need(not p.is_absolute() and str(p) == relative
         and all(part not in (".", "..", "") for part in p.parts), "normalized source path")
    filename = Path(repository)
    for part in p.parts:
        filename = filename / part
        need(not filename.is_symlink(), "no source symlink component")
    return filename


def read(filename, inputs, expected=None):
    filename = Path(filename)
    need(filename.is_absolute() and filename.resolve(strict=True) == filename, "canonical source file")
    before = filename.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one physical regular source")
    row = lambda state: {field: getattr(state, field) for field in FIELDS}
    with filename.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    need(row(before) == row(opened) == row(closed) == row(filename.lstat())
         and len(raw) == before.st_size, "complete unchanged physical source")
    observed = identity(raw)
    if expected is not None:
        need(observed == {key: expected[key] for key in ("bytes", "sha256")},
             "whole source identity: " + str(filename))
        if "blob_sha" in expected:
            need(git_blob(raw) == expected["blob_sha"], "whole source Git identity")
    need(inputs.bind(filename, observed["sha256"]) == raw, "same complete original caller bytes")
    return raw, {"identity": observed, "physical": row(before), "mode": stat.S_IMODE(before.st_mode)}


def bind_all(repository, inputs, expected_contract_sha256):
    repository = Path(repository)
    need(repository.is_absolute() and repository.resolve(strict=True) == repository,
         "explicit source repository")
    need(type(expected_contract_sha256) is str
         and re.fullmatch(r"[0-9a-f]{64}", expected_contract_sha256) is not None,
         "the caller supplies the complete fixed coordinator contract identity")
    contract_raw, contract_fact = read(path(repository, CONTRACT_PATH), inputs)
    need(identity(contract_raw)["sha256"] == expected_contract_sha256,
         "whole expected coordinator contract")
    spec = context.decode(contract_raw)
    need(spec["schema"] == "heptatorch.main3908.original35.complete-coordinator-source-contract.v1"
         and spec["canonical_parent"] == "5d19332f36bbc7b6a8193c1098c64d0bc96ec287"
         and spec["candidate_profile"] == "main3908"
         and spec["candidate_source"] == {"bytes":12839315, "sha256":context.SOURCE}
         and spec["candidate_native"] == {"bytes":14401536, "sha256":context.IMAGE}
         and spec["candidate_functions"] == 3908 and spec["candidate_units"] == 64
         and spec["original_groups"] == list(GROUPS)
         and spec["original_comparisons"] == dict(zip(GROUPS, COUNTS))
         and spec["original_comparison_total"] == sum(COUNTS) == 16365
         and spec["separate_F64_view_comparisons"] == 1124
         and spec["separate_F64_view_native_sessions"] == 1175
         and spec["canonical800_modified"] is False
         and spec["original_numeric_or_resource_predicates_modified"] is False
         and spec["historical_qualification_transferred"] is False
         and spec["Generator_actual_source_and_preparation_required"] is True,
         "complete original obligations and one explicit current candidate")
    roles = spec["file_roles"]
    need(set(roles) == {"inherited_candidate87", "published_generator19", "new_coordinator"}
         and len(roles["inherited_candidate87"]) == len(set(roles["inherited_candidate87"])) == 87
         and len(roles["published_generator19"]) == len(set(roles["published_generator19"])) == 19,
         "all87 inherited candidate paths and all19 unchanged Generator paths are completely bound")
    listed = [name for values in roles.values() for name in values]
    need(len(listed) == len(set(listed)) and set(listed) == set(spec["package_files"])
         and CONTRACT_PATH not in listed,
         "one complete source role per file; contract is independently caller-bound")
    need(not set(spec["original_files"]).intersection(spec["package_files"])
         and "tests/qualify_current_runtime.py" in spec["original_files"]
         and "validation/current-runtime800/qualification-plan.json" in spec["original_files"],
         "current production and original lineage are separate complete paths")
    facts = {}
    for role, rows in (("original", spec["original_files"]), ("package", spec["package_files"])):
        for relative, pin in rows.items():
            raw, fact = read(path(repository, relative), inputs, pin)
            facts[relative] = {"role": role, **fact}
    return {
        "schema": "heptatorch.main3908.original35.complete-source-custody.v1",
        "contract": contract_fact, "complete_files": facts,
        "original_file_count": len(spec["original_files"]),
        "current_package_file_count": len(spec["package_files"]),
        "complete_file_count": len(facts),
        "complete_source_bytes": sum(row["identity"]["bytes"] for row in facts.values()),
        "candidate_profile": "main3908", "source": spec["candidate_source"],
        "native": spec["candidate_native"], "original_groups": 35,
        "original_comparisons": 16365, "separate_F64_view_comparisons": 1124,
        "canonical800_changed": False, "native_executed_by_source_binder": False,
        "Torch_executed_by_source_binder": False, "runtime_qualified_by_source_binder": False,
    }
