#!/usr/bin/env python3
"""Check native half leaf gradients, repeated publication and ownership."""
import argparse
import hashlib
import json
import struct
import sys
import traceback
from pathlib import Path

sys.dont_write_bytecode = True


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def tree(root):
    return {p.relative_to(root).as_posix(): pin(p) for p in root.rglob("*") if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "client", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--native-sha256", required=True)
    args = parser.parse_args()
    native, client, output = (p.absolute() for p in (args.native, args.client, args.output))
    native_pin = pin(native)
    if native_pin["sha256"] != args.native_sha256 or output.exists():
        raise ValueError("native identity or fresh separate output")
    client_pin = tree(client)
    output.mkdir(parents=True)
    sys.path.insert(0, str(client))
    import heptatorch as H

    report = {"schema": "heptatorch.highrank-half-leaf-gradient.native-probe.v1", "native": native_pin, "client": str(client), "client_tree": client_pin, "probe": pin(Path(__file__)), "original196_qualification": False, "cases": []}
    encodings = {
        "float16": {
            "root": (0x3c00,0x4000,0x3800,0xbc00,0xc000,0x0000),
            "seed": (0x3800,0x3c00,0x4000,0xb800,0xbc00,0xc000),
            "twice": (0x3c00,0x4000,0x4400,0xbc00,0xc000,0xc400),
            "thrice": (0x3e00,0x4200,0x4600,0xbe00,0xc200,0xc600),
        },
        "bfloat16": {
            "root": (0x3f80,0x4000,0x3f00,0xbf80,0xc000,0x0000),
            "seed": (0x3f00,0x3f80,0x4000,0xbf00,0xbf80,0xc000),
            "twice": (0x3f80,0x4000,0x4080,0xbf80,0xc000,0xc080),
            "thrice": (0x3fc0,0x4040,0x40c0,0xbfc0,0xc040,0xc0c0),
        },
    }
    for dtype, words in encodings.items():
        for rank in (5, 6, 64):
            for empty in (False, True):
                shape = (1,) * (rank - 2) + (2, 0 if empty else 3)
                raw = b"" if empty else struct.pack("<6H", *words["root"])
                seed_raw = b"" if empty else struct.pack("<6H", *words["seed"])
                row = {"dtype": dtype, "rank": rank, "empty": empty, "shape": list(shape), "stage": "construct", "backward": []}
                held = []
                session = None
                try:
                    session = H.TensorSession(str(native), expected_sha256=args.native_sha256, trace_directory=output / (dtype + "-r" + str(rank) + ("-empty" if empty else "-dense")), timeout=30)
                    x = session.from_bytes(raw, shape, dtype=getattr(H, dtype), requires_grad=True)
                    held.append(x)
                    seed = session.from_bytes(seed_raw, shape, dtype=getattr(H, dtype))
                    held.append(seed)
                    assert x.to(dtype=getattr(H, dtype), copy=False) is x
                    assert x.grad is None
                    source_version = x.metadata().version
                    for step, (retain, key) in enumerate(zip((True, False, False), ("seed", "twice", "thrice")), 1):
                        row["stage"] = "backward_" + str(step)
                        assert x.backward(seed, retain_graph=retain) is None
                        expected = b"" if empty else struct.pack("<6H", *words[key])
                        row["stage"] = "gradient_" + str(step)
                        first = x.grad
                        assert first is not None
                        held.append(first)
                        second = x.grad
                        assert second is not None
                        held.append(second)
                        for gradient in (first, second):
                            metadata = gradient.metadata()
                            assert tuple(metadata.shape) == shape and tuple(metadata.strides) == tuple(x.metadata().strides)
                            assert metadata.version == step and metadata.is_leaf and not metadata.requires_grad
                            assert gradient.to_bytes() == expected
                        cached_query = first is second
                        first.release()
                        if not cached_query:
                            assert second.to_bytes() == expected
                            second.release()
                        # The public client may return its cached Tensor object
                        # and balance the extra native reference internally.
                        # Republish after release to check the private binding.
                        republished = x.grad
                        assert republished is not None
                        held.append(republished)
                        assert republished.to_bytes() == expected and republished.metadata().version == step
                        republished.release()
                        assert x.to_bytes() == raw and x.metadata().version == source_version
                        assert seed.to_bytes() == seed_raw and seed.metadata().version == 0
                        session.audit()
                        row["backward"].append({"retain_graph": retain, "result": None, "gradient_raw_hex": expected.hex(), "gradient_version": step, "repeated_query_release": True, "client_reused_cached_object": cached_query, "private_gradient_republished": True, "audit_passed": True})
                    row.update(status="PASS", stage="complete")
                except Exception as error:
                    row.update(status="FAIL", error={"type": type(error).__name__, "message": str(error)}, traceback=traceback.format_exc())
                finally:
                    cleanup = []
                    for value in reversed(held):
                        try:
                            if not value._released:
                                value.release()
                        except Exception as error:
                            cleanup.append(type(error).__name__ + ": " + str(error))
                    if session is not None:
                        for action in (session.audit, session.close):
                            try:
                                action()
                            except Exception as error:
                                cleanup.append(type(error).__name__ + ": " + str(error))
                    row["cleanup_errors"] = cleanup
                    if cleanup:
                        row["status"] = "FAIL"
                report["cases"].append(row)
    report["counts"] = {"cases": len(report["cases"]), "passed": sum(row["status"] == "PASS" for row in report["cases"])}
    report["unchanged_native"] = pin(native) == native_pin
    report["unchanged_complete_client_tree"] = tree(client) == client_pin
    report["unchanged_probe"] = pin(Path(__file__)) == report["probe"]
    report["status"] = "PASS_NATIVE_HIGHRANK_HALF_LEAF_GRADIENT" if report["counts"]["passed"] == 12 and report["unchanged_native"] and report["unchanged_complete_client_tree"] and report["unchanged_probe"] else "FAIL_NATIVE_HIGHRANK_HALF_LEAF_GRADIENT"
    (output / "REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "counts": report["counts"], "report": str(output / "REPORT.json")}, sort_keys=True))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
