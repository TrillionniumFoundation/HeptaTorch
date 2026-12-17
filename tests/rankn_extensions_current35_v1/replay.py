#!/usr/bin/env python3
"""Replay the original 35 recorded Owner journals and wire streams on exact2434."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from rankn_extensions_current35_v1 import image

ORIGINAL_SHA = "116ca27a24475ba755371f7d976fcabe3270afd28bdaa1b9fd90ccb63e7baa20"


def derive(repository):
    original = Path(repository) / "tests/triangle_write_views_current35_replay_v1/read.py"
    raw = image.base.read(original, ORIGINAL_SHA)
    edits = [
        (b"2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a", image.SOURCE.encode(), 1,
         "actual2434 whole source identity"),
        (b"f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e", image.IMAGE.encode(), 1,
         "actual2434 whole native identity"),
        (b'from triangle_write_views_current35_v1 import adapter',
         b'from rankn_extensions_current35_v1 import adapter', 1, "exact actual2434 admission"),
        (b'2350', b'2434', 4, "actual primary qualification and replay image labels"),
        (b'    output.mkdir(parents=True, exist_ok=False)\n',
         b'    output.mkdir(parents=True, exist_ok=False)\n'
         b'    (output / "replay-derived.py").write_bytes(EXECUTED_REPLAY)\n'
         b'    (output / "replay-inverse.json").write_bytes(REPLAY_INVERSE_BYTES)\n', 1,
         "retain every byte of the executed complete reader and inverse"),
        (b'        inputs.bind(__file__)\n',
         b'        inputs.bind(__file__)\n'
         b'        for executed_path in EXECUTED_WRAPPER_PATHS:\n'
         b'            inputs.bind(executed_path)\n'
         b'        inputs.bind(output / "replay-derived.py")\n'
         b'        inputs.bind(output / "replay-inverse.json")\n', 1,
         "bind all actual wrapper and retained derivation bytes before and after replay"),
    ]
    body, proof = image.base.edited(raw, edits, allowed_functions={"main"})
    proof.update(schema="heptatorch.readonly2434.current35.replay-inverse.v1",
                 source_sha256=image.SOURCE, native_sha256=image.IMAGE,
                 original_Owner_and_wire_definition_predicates_changed=False,
                 original_35_case_population_and_6344_frame_count_changed=False,
                 original_unrecorded_heap_boundary_preserved=True,
                 native_executed=False, Torch_executed=False)
    return original, body, proof


def main():
    p = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    p.add_argument("--repository", type=Path, required=True)
    a, unused = p.parse_known_args()
    original, body, proof = derive(a.repository.resolve(strict=True))
    module = image.base.module(body, original, "readonly2434_whole_original_journal_reader",
             dict(EXECUTED_REPLAY=body, REPLAY_INVERSE_BYTES=image.json_bytes(proof),
                  EXECUTED_WRAPPER_PATHS=(Path(__file__).resolve(), HERE / "image.py", image.BASE)))
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
