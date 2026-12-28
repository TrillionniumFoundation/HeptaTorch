#!/usr/bin/env python3
"""Audit native cast graphs while tensors, seeds and gradients remain alive."""
import argparse
import hashlib
import json
import math
import struct
import sys
import traceback
from pathlib import Path


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def packed(dtype, values):
    if dtype.startswith("complex"):
        lanes = [lane for value in values for lane in (complex(value).real, complex(value).imag)]
        return struct.pack("<" + str(len(lanes)) + ("f" if dtype == "complex64" else "d"), *lanes)
    values = [complex(value).real for value in values]
    if dtype == "bfloat16":
        words = [struct.unpack("<I", struct.pack("<f", value))[0] >> 16 for value in values]
        return struct.pack("<" + str(len(words)) + "H", *words)
    return struct.pack("<" + str(len(values)) + {"float16": "e", "float32": "f", "float64": "d"}[dtype], *values)


def main():
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):
        raise ValueError("use python3 -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("client", "native", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--native-sha256", required=True)
    args = parser.parse_args()
    client, native, out = (path.absolute() for path in (args.client, args.native, args.output))
    if out.exists():
        raise ValueError("fresh output required")
    native_pin = pin(native)
    if native_pin["sha256"] != args.native_sha256:
        raise ValueError("native identity mismatch")
    clients = {path.relative_to(client).as_posix(): pin(path) for path in sorted(client.rglob("*.py"))}
    if len(clients) != 14:
        raise ValueError("complete 14-file client required")
    out.mkdir(parents=True)
    sys.path.insert(0, str(client))
    import heptatorch as L
    shapes = ((), (2,), (2, 2), (1, 2, 1, 2))
    population = [(source, target, shape, chain, "none")
                  for source in ("float32", "float64", "float16", "bfloat16", "complex64", "complex128")
                  for target in ("complex64", "complex128")
                  for shape in shapes for chain in (False, True)]
    population += [("float64", "float16", shape, False, role)
                   for shape in shapes for role in ("source", "output")]
    report = dict(schema="heptatorch.cast-live-owner.native.v1", native=str(native), native_identity=native_pin,
                  client=str(client), client_files=clients, controller=pin(Path(__file__)),
                  reference="Exact dyadic forward values and identity/projection cast adjoints.",
                  original160_qualification=False, original224_qualification=False,
                  numerical_fallback=False, cases=[])
    for source, target, shape, chain, mutation in population:
        count = math.prod(shape)
        values = [complex(i + 1, -i - 2) if source.startswith("complex") else i + 1 for i in range(count)]
        seed_values = [complex(2 * i + 1, -3 * i - 2) if target.startswith("complex") else 2 * i + 1 for i in range(count)]
        case = dict(source=source, target=target, shape=list(shape), chain=chain,
                    mutation=mutation, checks=[], audits=[], forward_checks=[])
        name = source + "-" + target + "-r" + str(len(shape)) + ("-chain" if chain else "-direct") + "-" + mutation
        session = None
        held = []
        stage = "session"

        def audit(label):
            nonlocal stage
            stage = label
            result = session.audit()
            if result is not True:
                raise AssertionError((label, result))
            case["audits"].append(dict(stage=label, result=result, live_handles=sum(not tensor._released for tensor in held)))

        try:
            session = L.TensorSession(str(native), expected_sha256=args.native_sha256, trace_directory=out / name, timeout=30)
            stage = "create source"
            x = session.from_bytes(packed(source, values), shape, dtype=getattr(L, source), requires_grad=True)
            held.append(x)
            assert x.to_bytes() == packed(source, values)
            case["forward_checks"].append(dict(role="source", dtype=source))
            audit("live source")
            stage = "create middle cast"
            middle = x.to(dtype=getattr(L, target), copy=True)
            held.append(middle)
            assert middle.to_bytes() == packed(target, values)
            case["forward_checks"].append(dict(role="middle", dtype=target))
            audit("live cast before retention")
            stage = "retain middle gradient"
            middle.retain_grad()
            assert middle.retains_grad and not middle.is_leaf and middle.requires_grad
            audit("live retained cast before backward")
            if chain:
                final_dtype = "complex128" if target == "complex64" else "complex64"
                stage = "create output cast"
                y = middle.to(dtype=getattr(L, final_dtype), copy=True)
                held.append(y)
                assert y.to_bytes() == packed(final_dtype, values)
                case["forward_checks"].append(dict(role="output", dtype=final_dtype))
                y.retain_grad()
                audit("live two-cast retained graph")
            else:
                y, final_dtype = middle, target
            if mutation != "none":
                tensor = x if mutation == "source" else y
                stage = "no_grad fill " + mutation
                previous_version = tensor._version
                with L.no_grad():
                    tensor.fill_(3)
                assert tensor._version == previous_version + 1
                assert tensor.to_bytes() == packed(source if mutation == "source" else target, [3] * count)
                case["mutation_version"] = tensor._version
                audit("live graph after no_grad fill " + mutation)
            stage = "create seed"
            seed = session.from_bytes(packed(final_dtype, seed_values), shape, dtype=getattr(L, final_dtype))
            held.append(seed)
            audit("live graph and seed")
            gradient_population = [("leaf", x, source), ("retained-middle", middle, target)]
            if chain:
                gradient_population.append(("retained-output", y, final_dtype))
            for repetition in (1, 2):
                stage = "backward " + str(repetition)
                y.backward(seed, retain_graph=repetition == 1)
                audit("live graph after backward " + str(repetition))
                for role, tensor, dtype in gradient_population:
                    stage = "inspect " + role + " gradient " + str(repetition)
                    gradient = tensor.grad
                    assert gradient is not None
                    held.append(gradient)
                    metadata = gradient.metadata()
                    expected = packed(dtype, [value * repetition for value in seed_values])
                    observed = gradient.to_bytes()
                    assert tuple(metadata.shape) == shape and metadata.dtype is getattr(L, dtype)
                    assert observed == expected, (role, observed.hex(), expected.hex())
                    case["checks"].append(dict(repetition=repetition, role=role, dtype=dtype, raw_hex=observed.hex()))
                audit("live graph with held gradients " + str(repetition))
            case["status"] = "PASS"
        except Exception as error:
            case.update(status="FAIL", failed_stage=stage,
                        error=dict(type=type(error).__name__, message=str(error)), traceback=traceback.format_exc())
        finally:
            errors = []
            for tensor in reversed(held):
                try:
                    if not tensor._released:
                        tensor.release()
                except Exception as error:
                    errors.append(type(error).__name__ + ": " + str(error))
            if session is not None:
                try:
                    case["cleanup_owner_audit"] = session.audit()
                except Exception as error:
                    errors.append(type(error).__name__ + ": " + str(error))
                try:
                    session.close()
                except Exception as error:
                    errors.append(type(error).__name__ + ": " + str(error))
            case["cleanup_errors"] = errors
            if errors:
                case["status"] = "FAIL"
        report["cases"].append(case)
    report["counts"] = dict(cases=len(population), passed=sum(row["status"] == "PASS" for row in report["cases"]),
                            live_owner_audits=sum(len(row["audits"]) for row in report["cases"]),
                            gradient_checks=sum(len(row["checks"]) for row in report["cases"]),
                            forward_checks=sum(len(row["forward_checks"]) for row in report["cases"]))
    report["native_unchanged_after"] = pin(native) == native_pin
    report["client_unchanged_after"] = all(pin(client / name) == identity for name, identity in clients.items())
    report["status"] = "PASS_NATIVE_CAST_LIVE_OWNER" if report["counts"]["passed"] == len(population) else "FAIL_NATIVE_CAST_LIVE_OWNER"
    if not report["native_unchanged_after"] or not report["client_unchanged_after"]:
        report["status"] = "FAIL_INPUT_CHANGED"
    (out / "REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status=report["status"], counts=report["counts"], report=str(out / "REPORT.json")), sort_keys=True))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
