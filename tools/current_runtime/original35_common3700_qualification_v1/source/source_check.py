#!/usr/bin/env python3
"""Check the complete original qualification source inverses without running a build."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("original35_qualification_capsule", HERE / "capsule.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    files, policy, bridge, report = C.verify(args.expected_lock_sha256)
    profile = json.loads(files["actual-profile.json"])
    manifest = json.loads(files["actual-source-manifest.json"])
    builds = [json.loads(files[name]) for name in ("original-first-build.json", "original-second-build.json")]
    controls = []
    mutations = [
        ("wrong_source", lambda p,m,b: p.update(source_sha256="0"*64)),
        ("wrong_image", lambda p,m,b: p.update(native_sha256="0"*64)),
        ("wrong_function_census", lambda p,m,b: p.update(functions=3692)),
        ("wrong_unit_census", lambda p,m,b: p.update(units=31)),
        ("historical_numeric_transfer", lambda p,m,b: p.update(historical_native_PASS_transferred=True)),
        ("numeric_profile_promotion", lambda p,m,b: p.update(numerical_qualification_granted=True)),
        ("first_reused_as_second", lambda p,m,b: p.update(second_build_directory=p["build_directory"])),
        ("native_output_used_as_source_tree", lambda p,m,b: p.update(source_manifest=p["build_directory"]+"/manifest.json")),
        ("missing_object_role", lambda p,m,b: p["object_sha256"].pop(p["object_order"][0])),
        ("wrong_object_order", lambda p,m,b: p["object_order"].reverse()),
        ("missing_link_process", lambda p,m,b: b[1]["processes"].pop()),
        ("old_flat_partition_path", lambda p,m,b: m["units"][0].update(path="rng03.hepta")),
        ("wrong_second_object", lambda p,m,b: b[1]["units"][0].update(object_sha256="0"*64)),
        ("missing_original_physical_source", lambda p,m,b: b[0]["inputs"].pop(
            str(C.BUILD/"partition"/m["units"][0]["path"]))),
    ]
    for name, mutation in mutations:
        p, m, b = copy.deepcopy(profile), copy.deepcopy(manifest), copy.deepcopy(builds)
        mutation(p, m, b)
        try:
            C.validate_recorded(p, m, b)
        except (ValueError, KeyError) as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("altered original role or qualification accepted: " + name)
    for name, current, basis, proof in (
        ("qualification_extra_byte", "derived-qualification.py", "basis-qualification.py", "qualification-inverse.json"),
        ("builder_extra_byte", "derived-build.py", "basis-build.py", "builder-inverse.json"),
    ):
        try:
            C.undo(files[current]+b"\n", json.loads(files[proof]), files[basis])
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("whole-source mutation accepted: " + name)
    C.need(len(controls) == 16, "all complete role/source refusal controls actually executed")
    report["all_sixteen_role_and_whole_source_refusals"] = controls
    report["original_profile_runtime_replay_required"] = True
    report["physical_old_build_reader_execution_required"] = True
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "report.json").write_bytes(C.enc(report))
    print(json.dumps(dict(status=report["status"], whole_source_inverses=[5,4],
        source_role_census=[146,146,250], controls=len(controls),
        original35_numerically_qualified=False), sort_keys=True))


if __name__ == "__main__":
    main()
