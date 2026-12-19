#!/usr/bin/env python3
"""Exercise the generated official() against complete frozen metadata; no network or archive."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import traceback
import types


def need(ok, message):
    if not ok:
        raise ValueError("fixed official source controls: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = encode(value)
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "whole control report readback")
    return identity(raw)


def run(args):
    root = args.source_root.resolve(strict=True)
    output = args.output.resolve()
    need(root.is_dir() and not root.is_symlink(), "complete fixed profile directory")
    need(not output.exists() and root not in output.parents and output != root,
         "fresh control output outside fixed source")
    output.mkdir(parents=True)
    try:
        lock_raw = (root / "source-lock.json").read_bytes()
        need(identity(lock_raw)["sha256"] == args.source_lock_sha256,
             "workflow-bound complete source lock")
        lock = json.loads(lock_raw)
        need(lock["schema"] == "heptatorch.public.tensor-baseline-cdfa-source-lock.v1"
             and lock["archived_code_executed"] is False, "fixed source-only lock")
        prefix = "tools/public_tensor_baseline_cdfa_failure_receive_v1/" + root.name + "/"
        need(root.name in ("autograd", "tensor"), "only the two fixed profiles")
        needed = ("receive.py", "contract.json", "original-run.json", "original-jobs.json",
                  "original-artifacts.json", "source-controls.py")
        raw = {}
        for name in needed:
            raw[name] = (root / name).read_bytes()
            need(identity(raw[name]) == lock["files"][prefix + name],
                 "complete independently locked control input " + name)
        contract = json.loads(raw["contract.json"])
        original_run = json.loads(raw["original-run.json"])
        original_jobs = json.loads(raw["original-jobs.json"])
        original_artifacts = json.loads(raw["original-artifacts.json"])
        expected_ids = contract["original"]["complete_original_artifact_ids"]
        need(len(expected_ids) == len(set(expected_ids)) == 2
             and original_artifacts["total_count"] == len(original_artifacts["artifacts"]) == 2
             and [row["id"] for row in original_artifacts["artifacts"]] == expected_ids,
             "both exact original artifact rows")
        chosen = [row for row in original_artifacts["artifacts"]
                  if row["id"] == contract["artifact_id"]]
        need(len(chosen) == 1, "one fixed artifact selected by ID")
        selected_index = next(i for i, row in enumerate(original_artifacts["artifacts"])
                              if row["id"] == contract["artifact_id"])
        other_index = 1 - selected_index
        need(selected_index == (0 if root.name == "autograd" else 1),
             "actual original selected artifact ordinal")

        # Compile and execute the complete generated receiver definitions. Its
        # __main__ entry is not invoked; no archived module is compiled or run.
        module = types.ModuleType("_fixed_cdfa_official_source_control")
        module.__file__ = str(root / "receive.py")
        code = compile(raw["receive.py"], module.__file__, "exec",
                       dont_inherit=True, optimize=0)
        exec(code, module.__dict__)
        need(module.HERE == root and module.CONTRACT_SHA256 == identity(raw["contract.json"])["sha256"],
             "actual generated receiver definition and full contract")
        fixed = contract["original"]
        api_prefix = "/actions/runs/" + str(fixed["run_id"])
        expected_routes = [api_prefix,
            api_prefix + "/attempts/" + str(fixed["attempt"]) + "/jobs?per_page=100",
            api_prefix + "/artifacts?per_page=100"]

        class FrozenMetadataAPI:
            def __init__(self, artifact_value):
                self.calls = []
                self.values = [original_run, original_jobs, artifact_value]

            @staticmethod
            def parse_json(value):
                return json.loads(value)

            def api_json(self, actual_contract, route, token, path):
                ordinal = len(self.calls)
                need(actual_contract == contract and token == "SOURCE_CONTROL_NO_NETWORK",
                     "complete fixed contract and noncredential marker")
                need(ordinal < 3 and route == expected_routes[ordinal],
                     "only the exact three original official routes")
                self.calls.append(route)
                value = copy.deepcopy(self.values[ordinal])
                module.write_raw(path, encode(value))
                return value

        tests = [("positive-complete-two-artifacts", original_artifacts, False)]
        def changed(label, mutate):
            value = copy.deepcopy(original_artifacts)
            mutate(value)
            tests.append((label, value, True))

        def remove(value, index):
            del value["artifacts"][index]
            value["total_count"] = len(value["artifacts"])

        changed("missing-selected-artifact", lambda value: remove(value, selected_index))
        changed("missing-excluded-build-artifact", lambda value: remove(value, other_index))
        changed("replaced-selected-ID", lambda value: value["artifacts"][selected_index].__setitem__("id", 1))
        changed("replaced-excluded-ID", lambda value: value["artifacts"][other_index].__setitem__("id", 1))
        changed("duplicate-selected-ID", lambda value: value["artifacts"][other_index].__setitem__("id", contract["artifact_id"]))
        changed("selected-size-changed", lambda value: value["artifacts"][selected_index].__setitem__("size_in_bytes", contract["zip"]["bytes"] + 1))
        changed("selected-digest-changed", lambda value: value["artifacts"][selected_index].__setitem__("digest", "sha256:" + "0" * 64))
        changed("excluded-complete-row-changed", lambda value: value["artifacts"][other_index].__setitem__("size_in_bytes", value["artifacts"][other_index]["size_in_bytes"] + 1))
        changed("whole-population-reordered", lambda value: value["artifacts"].reverse())
        changed("wrong-total-count", lambda value: value.__setitem__("total_count", 1))
        results = []
        for ordinal, (label, artifacts, refuse) in enumerate(tests):
            directory = output / ("%02d-" % ordinal + label)
            directory.mkdir()
            api = FrozenMetadataAPI(artifacts)
            try:
                binding = module.official(api, contract, "SOURCE_CONTROL_NO_NETWORK",
                                          directory, "actual-official")
            except ValueError as error:
                need(refuse, "positive actual official() must accept frozen metadata: " + str(error))
                result = dict(label=label, expected_refusal=True, refused=True,
                              exception_type=type(error).__name__, error=str(error),
                              complete_API_routes=api.calls)
            else:
                need(not refuse, "mutated actual official() unexpectedly accepted " + label)
                need(binding["complete_artifact"] == chosen[0]
                     and binding["complete_original_artifact_population"] == original_artifacts
                     and binding["complete_job"] == original_jobs["jobs"][0],
                     "actual function returned the full chosen row and full original population")
                result = dict(label=label, expected_refusal=False, refused=False,
                              complete_binding=binding, complete_API_routes=api.calls)
            need(api.calls == expected_routes, "complete original API route population")
            result["report_identity"] = save(directory / "result.json", result)
            results.append(result)
        for name in needed:
            need((root / name).read_bytes() == raw[name], "all complete input bytes unchanged " + name)
        report = dict(schema="heptatorch.public.tensor-cdfa.actual-official-source-controls.v1",
            status="PASS_ACTUAL_GENERATED_OFFICIAL_METADATA_CONTROLS",
            profile=contract["profile_id"], complete_receiver=identity(raw["receive.py"]),
            complete_source_lock=identity(lock_raw),
            complete_original_inputs={name: identity(value) for name, value in raw.items()},
            original_artifact_ids=expected_ids, selected_artifact_id=contract["artifact_id"],
            actual_selected_artifact_ordinal=selected_index,
            positive_controls=1, refusal_controls=len(tests) - 1, complete_results=results,
            complete_generated_receiver_compiled=True, actual_official_function_executed=True,
            network_accessed=False, archive_downloaded=False, archived_code_executed=False,
            native_executed=False, Torch_executed=False, original_failure_reclassified=False)
        save(output / "report.json", report)
        print(json.dumps(dict(status=report["status"], profile=report["profile"],
            positive_controls=1, refusal_controls=len(tests) - 1,
            complete_report=identity((output / "report.json").read_bytes()),
            network_accessed=False, archive_downloaded=False), sort_keys=True))
        return report
    except BaseException as error:
        save(output / "failure.json", dict(status="FAIL_ACTUAL_OFFICIAL_SOURCE_CONTROLS",
            exception_type=type(error).__name__, error=str(error), traceback=traceback.format_exc(),
            network_accessed=False, archive_downloaded=False, original_failure_reclassified=False))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    return run(parser.parse_args())


if __name__ == "__main__":
    main()
