"""Whole original mixed88 CI coordinator inverse with explicit new image and coexistence counts."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tools/ci/cross_family2230_v1/run.py"
ORIGINAL_SHA = "c0ef51143f6afd178a1a466eea6fd355888a3ede6d1af9d2d180992a0469c341"
DERIVED_SHA = "7fdbde3836afc349f61a1df9c70626b9c33d6e9ba374e20deaf66b96e43bd037"
EDITS = [
    [
        "\"\"\"Run every original mixed88 numerical/Owner predicate on the fresh CI cold pair.\"\"\"",
        "\"\"\"Run the complete mixed88 predicates and new coexistence352 on the combined nested training image.\"\"\"",
        1
    ],
    [
        "\"gate\",\"build-root\",\"reference\"",
        "\"gate\",\"application\",\"reference\"",
        1
    ],
    [
        "a.build_root.resolve(strict=True)",
        "a.application.resolve(strict=True)",
        1
    ],
    [
        "build/\"cold-a/native/",
        "build/\"native/",
        2
    ],
    [
        "dict(frames=5440,owner_observations=18268,ordered_events=23708,fields=117232)",
        "dict(frames=5968,owner_observations=19852,ordered_events=25820,fields=117232)",
        1
    ],
    [
        "need(pure[\"files_consumed\"]==2675,\"every original raw file consumed\")",
        "need(pure[\"files_consumed\"]==len(native[\"files\"]) and pure[\"files_consumed\"]>0\n   and pure[\"every_original_frame_and_Owner_object_consumed\"],\"every complete new execution raw file consumed\")",
        1
    ],
    [
        "create_refusals=304,legacy_family_refusals=352,snapshots=6896",
        "create_refusals=304,coexistence_successes=352,coexistence_late_rollbacks=352,\n   coexistence_views_created=176,coexistence_views_reclaimed=176,coexistence_empty_grad_queries=176,snapshots=6896",
        1
    ],
    [
        "PASS_INDEPENDENT_COLD2230_MIXED88_NATIVE_AND_COMPLETE_REPLAY",
        "PASS_NESTED_DUAL2371_MIXED88_AND_COMPLETE_REPLAY",
        1
    ],
    [
        "   multi_parent_Add_qualified=False,retained_graph_only=True,native_allocator_faults_executed=False)",
        "   native_executed=True,complete88=True,complete_raw_replay=True,\n   original352_family_refusal_qualification_transferred=False,new_coexistence_successes=352,new_coexistence_late_rollbacks=352,\n   multi_parent_Add_qualified=False,retained_graph_only=True,native_allocator_faults_executed=False)",
        1
    ],
    [
        "  report.update(status=\"FAIL\",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc());raise",
        "  report.update(status=\"FAIL\",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())\n  for path in sorted(out.rglob(\"runner.stderr\")):\n   raw=read(path)\n   for number,line in enumerate(raw.decode(\"utf-8\",errors=\"backslashreplace\").splitlines(),1):\n    print(json.dumps(dict(diagnostic=\"nested-child-stderr\",path=str(path),line=number,text=line)),file=sys.stderr,flush=True)\n  raise",
        1
    ]
]


def derive():
    raw = ORIGINAL.read_bytes()
    assert __debug__ and hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA
    path = HERE / "inherit.py"
    spec = importlib.util.spec_from_file_location("nested_gate_whole_inverse", path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    body, proof = helper.changed(raw, EDITS)
    assert hashlib.sha256(body).hexdigest() == DERIVED_SHA
    proof.update(original_path=str(ORIGINAL),
        all_original_nested_numerical_IEEE_input_lifetime_and_rollback_predicates_preserved=True,
        old352_session_family_refusals_transferred=False,
        new352_coexistence_successes_and352_late_rollbacks_independently_counted=True)
    return body, proof


def execute(location):
    location = Path(location).resolve(strict=True)
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    body, proof = derive()
    value = types.ModuleType("nested2371_original_mixed88_coordinator")
    value.__file__ = str(location)
    exec(compile(body, str(ORIGINAL) + ":new2371-image-and-coexistence", "exec",
                 dont_inherit=True, optimize=0), value.__dict__)
    value.main()
    assert derive()[1] == proof
    with (args.output / "coordinator-source-inverse.json").open("x") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
