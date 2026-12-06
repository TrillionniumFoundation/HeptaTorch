#!/usr/bin/env python3
"""Preserve sign/frac qualification while verifying its exact reciprocal successors."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("sign_frac_integration_projection", HERE / "project.py")
integration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(integration)


class Admission:
    @staticmethod
    def verify(parent, candidate):
        return integration.verify(parent, candidate)


OLD_RECIPROCAL = '''        s.error([(3, 17, x)], 5)  # Reciprocal keeps its independent AD boundary.
        s.run([(41, x)])
'''
NEW_RECIPROCAL = '''        # This exact original reciprocal request is now implemented. Keep
        # the fixed original parent's refusal and validate the new result,
        # derivative, input bytes, independent ownership and release behavior.
        successor_frame_start = s.frames + parent.frames
        parent.error([(3, 17, xp)], 5)
        reciprocal_raw = struct.pack("<2f", .5, -1.5)
        reciprocal_before = prod.meta(w, s, x)
        assert prod.physical(s, Memory, x, reciprocal_before)[0] == reciprocal_raw
        reciprocal_px = eager(reciprocal_raw, (2,), True)
        reciprocal_py = torch.reciprocal(reciprocal_px)
        reciprocal_y = s.run([(3, 17, x)])[0]["value"]
        reciprocal_meta = prod.meta(w, s, reciprocal_y)
        reciprocal_physical, reciprocal_node = prod.physical(s, Memory, reciprocal_y, reciprocal_meta)
        reciprocal_expected = bytes(reciprocal_py.untyped_storage())
        assert reciprocal_physical == reciprocal_expected == read(s, reciprocal_y, 2)
        assert tuple(reciprocal_meta["shape"][:reciprocal_meta["rank"]]) == tuple(reciprocal_py.shape)
        assert tuple(reciprocal_meta["strides"][:reciprocal_meta["rank"]]) == tuple(reciprocal_py.stride())
        assert reciprocal_meta["requires_grad"] == 1 and reciprocal_node[5] == 57
        assert reciprocal_meta["version"] == reciprocal_meta["storage_offset"] == 0
        assert reciprocal_meta["storage_bytes"] == 8
        assert reciprocal_meta["storage_id"] != reciprocal_before["storage_id"]
        assert reciprocal_meta["version_id"] != reciprocal_before["version_id"]
        reciprocal_seed = struct.pack("<2f", .5, -.25)
        reciprocal_g = create(s, reciprocal_seed, (2,))
        reciprocal_py.backward(eager(reciprocal_seed, (2,)))
        assert s.run([(29, reciprocal_y, reciprocal_g)])[0]["value"] == 1
        reciprocal_gradient = gradient(s, x, reciprocal_px.grad)
        assert prod.meta(w, s, x) == reciprocal_before
        assert prod.physical(s, Memory, x, reciprocal_before)[0] == reciprocal_raw
        s.run([(41, reciprocal_g), (41, x)])
        assert read(s, reciprocal_y, 2) == reciprocal_expected
        s.run([(41, reciprocal_y)])
        reciprocal_successors.append({"operation": name, "request": [3, 17],
            "shape": [2], "prior_status": 5, "candidate_status": 0,
            "input_sha256": sha(reciprocal_raw), "output_sha256": sha(reciprocal_expected),
            "gradient_sha256": reciprocal_gradient, "independent_output_ownership": True,
            "input_unchanged": True, "output_survives_input_release": True,
            "original_control_frames": 2,
            "observed_control_frames": s.frames + parent.frames - successor_frame_start,
            "added_frames": s.frames + parent.frames - successor_frame_start - 2})
'''


def adapt():
    relative = "opt_in_sign_frac_autograd/qualify.py"
    raw = integration.pinned(relative)
    replacements = [
        ('        project = load(HERE / "project.py", "rounding_ad_projection")\n',
         '        project = integration_source_admission\n'),
        ('    controls = []\n', '    controls = []\n    reciprocal_successors = []\n'),
        (OLD_RECIPROCAL, NEW_RECIPROCAL),
        ('"parent_grad_refusal": 5, "reciprocal_grad_refusal": 5,',
         '"parent_grad_refusal": 5, "reciprocal_refusal_successor": reciprocal_successors[-1],'),
        ('"graph_compositions": graph_rows, "controls": controls, "actual_resource_controls": resources,',
         '"graph_compositions": graph_rows, "controls": controls, "actual_resource_controls": resources,\n'
         '            "reciprocal_refusal_successors": reciprocal_successors,'),
    ]
    encoded = [(old.encode(), new.encode()) for old, new in replacements]
    adapted = raw
    for old, new in encoded:
        integration.need(adapted.count(old) == 1, "bound sign/frac observer site differs")
        adapted = adapted.replace(old, new, 1)
    inverse = adapted
    for old, new in reversed(encoded):
        integration.need(inverse.count(new) == 1, "ambiguous sign/frac observer inverse")
        inverse = inverse.replace(new, old, 1)
    integration.need(inverse == raw, "complete sign/frac observer inverse differs")
    report = {"schema": "heptatorch.native-integration-reciprocal-successor.v1",
              "original_observer": relative, "original_sha256": integration.sha(raw),
              "adapted_sha256": integration.sha(adapted), "replacement_sites": len(encoded),
              "whole_observer_inverse_verified": True,
              "original_sign_frac_numeric_matrix_unchanged": True,
              "original_predecessor_refusals_retained": True,
              "original_reciprocal_request_instances": 2}
    return relative, adapted, report


def main():
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    relative, adapted, report = adapt()
    context = {"__name__": "__main__", "__file__": str(HERE.parent / relative),
               "integration_source_admission": Admission()}
    exec(compile(adapted, str(HERE.parent / relative), "exec"), context)
    (args.output / "executed-successor-observer.py").write_bytes(adapted)
    (args.output / "observer-adapter.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
