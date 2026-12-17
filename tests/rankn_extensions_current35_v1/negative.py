#!/usr/bin/env python3
"""Execute both original copied-journal corruption controls on the actual2434 reader."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from rankn_extensions_current35_v1 import image, replay

ORIGINAL_SHA = "6a62937029d282701fac5722a30bfcfa35725973569bd18a6e0c4174c8b53e06"


def derive(repository):
    path = Path(repository) / "tests/triangle_write_views_current35_replay_v1/negative.py"
    raw = image.base.read(path, ORIGINAL_SHA)
    edits = [
        (image.base.function_span(raw, "load_reader"),
         b"def load_reader():\n    return EXACT_REPLAY_SUPPORT", 1,
         "load the same whole positively qualified derived reader"),
        (b'str(HERE / "read.py")', b'str(EXACT_REPLAY_ENTRY)', 1,
         "run the actual2434 replay entry on both complete private corruptions"),
        (b'2350', b'2434', 3, "actual positive-reader and rejection image labels"),
        (b'    out.mkdir(parents=True, exist_ok=False)\n',
         b'    out.mkdir(parents=True, exist_ok=False)\n'
         b'    (out / "controls-derived.py").write_bytes(EXECUTED_CONTROLS)\n'
         b'    (out / "controls-inverse.json").write_bytes(CONTROLS_INVERSE_BYTES)\n', 1,
         "retain complete executed corruption coordinator and whole inverse"),
        (b'        inputs.bind(__file__)\n',
         b'        inputs.bind(__file__)\n'
         b'        for wrapper_path in EXECUTED_WRAPPER_PATHS:\n'
         b'            inputs.bind(wrapper_path)\n'
         b'        inputs.bind(out / "controls-derived.py")\n'
         b'        inputs.bind(out / "controls-inverse.json")\n', 1,
         "bind all actual coordinator and derivation bytes before and after controls"),
        (b'        original = reader.census(records, inputs)\n',
         b'        inputs.bind(EXACT_REPLAY_ENTRY, good["inputs"][str(EXACT_REPLAY_ENTRY)]["sha256"])\n'
         b'        original = reader.census(records, inputs)\n', 1,
         "whole actual entry must equal the successful positive replay input"),
    ]
    body, proof = image.base.edited(raw, edits, allowed_functions={"load_reader", "main"})
    proof.update(schema="heptatorch.readonly2434.current35.negative-controls-inverse.v1",
                 original_corruption_operations_and_failure_predicates_changed=False,
                 original_complete_private_copy_and_final_custody_checks_changed=False,
                 original_controls=2, native_executed=False, Torch_executed=False)
    return path, body, proof


def main():
    p = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    p.add_argument("--repository", type=Path, required=True)
    a, unused = p.parse_known_args()
    repository = a.repository.resolve(strict=True)
    original, reader_body, reader_proof = replay.derive(repository)
    support = image.base.module(reader_body, original, "readonly2434_replay_control_support")
    path, body, proof = derive(repository)
    entry = repository / "tests/rankn_extensions_current35_v1/replay.py"
    module = image.base.module(body, path, "readonly2434_whole_original_journal_controls",
             dict(EXACT_REPLAY_SUPPORT=support, EXACT_REPLAY_ENTRY=entry,
                  EXECUTED_CONTROLS=body, CONTROLS_INVERSE_BYTES=image.json_bytes(proof),
                  EXECUTED_WRAPPER_PATHS=(Path(__file__).resolve(), HERE / "replay.py", HERE / "image.py", image.BASE)))
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
