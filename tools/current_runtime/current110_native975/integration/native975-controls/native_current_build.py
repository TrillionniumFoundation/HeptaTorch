"""Bind the exact candidate to a fresh complete original 64+1 build.

Only the original generic build verifier is called.  Its unrelated R53 suite
qualification is not claimed.  A native pin must come from a new actual build;
the candidate never inherits the old image's qualification.
"""
import importlib.util
import json
from pathlib import Path
import sys


def prepare(repository, controls, request, strict):
    repository, controls = Path(repository).resolve(), Path(controls).resolve()
    need, read, pin = strict.need, strict.read, strict.pin
    expected = json.loads(read(controls / "EXPECTED_SOURCE.json"))
    need(set(request) == {"candidate", "source_index", "build_report", "native", "supervised_report"},
         "complete explicit cold endpoint")
    need(all(request[key] is not None for key in request), "actual candidate cold endpoint remains unbound")
    candidate = Path(request["candidate"])
    need(candidate.is_absolute() and candidate.resolve(strict=True) == candidate, "physical complete candidate")
    for key in ("source_index", "build_report", "native", "supervised_report"):
        row = request[key]
        need(set(row) == {"path", "bytes", "sha256"} and Path(row["path"]).is_absolute(), "complete actual row: " + key)
        read(row["path"], row)
    index = json.loads(read(request["source_index"]["path"], request["source_index"]))
    need(request["supervised_report"] == expected["actual_supervised_report"], "fixed actual supervision record")
    supervised_raw = read(request["supervised_report"]["path"], request["supervised_report"])
    supervised = json.loads(supervised_raw)
    need(supervised["status"] == "PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"
         and supervised["original65_child_argv_cwd_env_runtime_observed"] is True
         and supervised["all65_children_completed"] is True and len(supervised["children"]) == 65
         and supervised["composition"] == request["source_index"]
         and supervised["build"] == request["build_report"] and supervised["native"] == request["native"],
         "actual observed original65 record binds this exact new source/build/native")
    need(index["files"] == expected["files"] and index["limits"] == expected["limits"],
         "complete two-function candidate, all 110 members and original 14 limits")
    prefix = "source82/tools/current_runtime/source/"
    need(index["files"][prefix + "runtime.hepta"] == expected["runtime"], "complete candidate runtime")
    compat = repository / "tests/integrated_compat_r53_v1"
    original_common = strict.module(compat / "common.py", "smallint_original_build_common")
    frozen_raw = read(compat / "FROZEN_INPUTS.json")
    need(pin(frozen_raw)["sha256"] == original_common.FROZEN_SHA256, "whole original build limits/toolchain manifest")
    frozen = json.loads(frozen_raw)
    need(frozen["limits"] == expected["limits"] and len(frozen["limits"]) == 14,
         "original build bounds, including 16 MiB")
    saved = sys.modules.get("common")
    try:
        sys.modules["common"] = original_common
        verifier = strict.module(compat / "verify.py", "smallint_complete_original_build_verifier")
    finally:
        if saved is None:
            sys.modules.pop("common", None)
        else:
            sys.modules["common"] = saved

    authority_module = strict.module(controls / "CURRENT_NATIVE_AUTHORITY.py", "logical_not_full_source65_machine_authority")
    authority = authority_module.prepare(strict, repository, controls, expected, request,
                                         supervised, verifier, frozen, frozen_raw)

    class CurrentBuild:
        SOURCE_SHA256 = expected["runtime"]["sha256"]

        @staticmethod
        def source_paths():
            return [compat / name for name in ("common.py", "verify.py", "FROZEN_INPUTS.json")]

        @staticmethod
        def bind(build_report, binary, expected_source_sha256, parent_source):
            need(Path(build_report).absolute() == Path(request["build_report"]["path"])
                 and Path(binary).absolute() == Path(request["native"]["path"])
                 and expected_source_sha256 == expected["runtime"]["sha256"]
                 and Path(parent_source).absolute() == candidate / prefix / "runtime.hepta",
                 "original call binds the exact current endpoint")
            for key in ("source_index", "build_report", "native", "supervised_report"):
                read(request[key]["path"], request[key])
            need(read(request["supervised_report"]["path"], request["supervised_report"]) == supervised_raw,
                 "whole original65 actual supervision record unchanged")
            value = authority["build"](candidate, Path(request["source_index"]["path"]),
                request["source_index"]["sha256"], Path(request["native"]["path"]),
                request["native"]["sha256"], Path(request["build_report"]["path"]), authority["frozen"])
            need(value["files"] == expected["files"] and value["complete_cold_build_bound"] is True
                 and value["machine_graph_reaudit_performed"] is False,
                 "all original cold predicates, no inherited full-machine qualification")
            for path, wanted in {**value["bound_inputs"], **value["build_artifacts"]}.items():
                read(path, wanted)
            authority["final_read"]()
            return dict(value, actual_supervised_original65=request["supervised_report"],
                        complete_current_source65_machine_relation=authority["relation"])

    return CurrentBuild
