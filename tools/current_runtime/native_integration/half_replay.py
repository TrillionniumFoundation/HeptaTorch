#!/usr/bin/env python3
"""Preserve complete original Half matrices with exact refusal successors."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("integration_half_projection", HERE / "project.py")
integration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(integration)


SCALAR_OLD = '''        for shape, raw in [((1,1), pack([0])), ((32769,),pack([0]*32769))]:
            t = prod.create(w,s,code,shape,raw)
            s.error([(3, 26, t)], 7)
            s.run([(41,t)])
'''
SCALAR_NEW = '''        for shape, raw in [((1,1), pack([0])), ((32769,),pack([0]*32769))]:
            t = prod.create(w,s,code,shape,raw)
            if shape == (1,1):
                # The original request is now supported by the rank-two step.
                # The exact pre-Half ELF must still reject this same request.
                prior = prod.create(w,p,code,shape,raw)
                p.error([(3, 26, prior)], 7)
                p.run([(41,prior)])
                before = prod.meta(w,s,t)
                assert prod.physical(s,Memory,t,before)[0] == raw
                y = s.run([(3,26,t)])[0]["value"]
                assert prod.meta(w,s,t) == before
                assert prod.physical(s,Memory,t,before)[0] == raw
                s.run([(41,t)])
                expected = torch.frombuffer(bytearray(raw),dtype=dtype).reshape(shape).abs()
                digest = output(s,y,expected,code,[before])
                s.run([(41,y)])
                successors.append({"dtype":code,"shape":shape,"request":[3,26],
                                   "prior_status":7,"candidate_status":0,
                                   "input_sha256":sha(raw),"output_sha256":digest})
            else:
                s.error([(3, 26, t)], 7)
                s.run([(41,t)])
'''
RANK2_OLD = '''            sess.error([(3, 26, y)], 7)
            sess.run([(41, x), (41, v), (41, y)])
        refusals.append([tag, "transpose", (3, 2)])
'''
RANK2_NEW = '''            if sess is b:
                sess.error([(3, 26, y)], 7)
                sess.run([(41, x), (41, v), (41, y)])
            else:
                # Preserve the exact cast-produced input formerly refused here.
                backing, _ = prod.physical(sess, Memory, y, m)
                expected = torch.frombuffer(bytearray(backing),dtype=dtype).as_strided((3,2),(1,3)).abs()
                z = sess.run([(3,26,y)])[0]["value"]
                assert prod.meta(w,sess,y) == m
                assert prod.physical(sess,Memory,y,m)[0] == backing
                # The result must survive release of the complete input chain.
                sess.run([(41,x),(41,v),(41,y)])
                zm = prod.meta(w,sess,z)
                raw, node = prod.physical(sess,Memory,z,zm)
                assert (zm["rank"],zm["numel"]) == (expected.ndim,expected.numel())
                assert tuple(zm["shape"][:expected.ndim]) == tuple(expected.shape)
                assert tuple(zm["strides"][:expected.ndim]) == expected.stride()
                assert node[72] == tag and node[51] == node[5] == 0
                assert zm["requires_grad"] == zm["storage_offset"] == zm["version"] == 0
                assert zm["storage_id"] != m["storage_id"] and zm["version_id"] != m["version_id"]
                assert raw == bytes(expected.untyped_storage())
                logical = bytearray()
                for start in range(0,expected.numel(),1024):
                    n = min(1024,expected.numel()-start)
                    reply = sess.run([(98,z,start,n)])[0]
                    assert reply["value"] == n and len(reply["payload"]) == n*2
                    logical.extend(reply["payload"])
                assert logical == bytes(expected.contiguous().untyped_storage())
                sess.run([(41,z)])
                successors.append({"dtype":tag,"shape":[3,2],"strides":[1,3],
                                   "request":[3,26],"prior_status":7,"candidate_status":0,
                                   "input_sha256":sha(backing),"physical_output_sha256":sha(raw),
                                   "logical_output_sha256":sha(logical)})
        # The direct Half-view constructor remains refused in both images.
        refusals.append([tag, "direct-half-transpose", (3, 2)])
'''


def adapt(name):
    if name == "half-scalar":
        relative = "opt_in_half_abs_avx2/qualify.py"
        replacements = [
            ("    data = project(a.parent_source.read_bytes())\n",
             "    data = integration.from_sign_frac(a.parent_source.read_bytes())\n"),
            ("    controls = []\n", "    controls = []\n    successors = []\n"),
            (SCALAR_OLD, SCALAR_NEW),
            ('            "resource_controls":controls,"canonical_credit":False,',
             '            "resource_controls":controls,"refusal_successors":successors,"canonical_credit":False,'),
        ]
    elif name == "half-rank2":
        relative = "opt_in_half_abs_rank2/qualify.py"
        replacements = [
            ("    data = projection.project(a.parent_source.read_bytes())\n",
             "    data = integration.from_half_scalar(a.parent_source.read_bytes())\n"),
            ("    positives, retained, refusals, frames = [], [], [], {}\n",
             "    positives, retained, refusals, frames = [], [], [], {}\n    successors = []\n"),
            (RANK2_OLD, RANK2_NEW),
            ('            "refusals": refusals, "frames": frames, "canonical_credit": False,',
             '            "refusals": refusals, "refusal_successors": successors, "frames": frames, "canonical_credit": False,'),
        ]
    else:
        raise ValueError("unknown complete Half observer: " + name)
    raw = integration.pinned(relative)
    adapted = raw
    encoded = [(old.encode(), new.encode()) for old, new in replacements]
    for old, new in encoded:
        integration.need(adapted.count(old) == 1, "bound Half observer site differs")
        adapted = adapted.replace(old, new, 1)
    inverse = adapted
    for old, new in reversed(encoded):
        integration.need(inverse.count(new) == 1, "ambiguous Half observer inverse")
        inverse = inverse.replace(new, old, 1)
    integration.need(inverse == raw, "complete Half observer inverse differs")
    report = {"schema": "heptatorch.native-integration-half-successor.v1", "suite": name,
              "original_observer": relative, "original_sha256": integration.sha(raw),
              "adapted_sha256": integration.sha(adapted), "replacement_sites": len(encoded),
              "whole_observer_inverse_verified": True,
              "original_numeric_matrix_unchanged": True,
              "original_predecessor_refusals_retained": True,
              "refusal_successor_requests_per_dtype": 1}
    return relative, adapted, report


def main():
    if sys.flags.optimize or len(sys.argv) < 2:
        raise ValueError("an explicit Half observer and enabled assertions are required")
    name = sys.argv.pop(1)
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    relative, adapted, report = adapt(name)
    context = {"__name__": "__main__", "__file__": str(HERE.parent / relative),
               "integration": integration}
    exec(compile(adapted, str(HERE.parent / relative), "exec"), context)
    (args.output / "observer-adapter.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
