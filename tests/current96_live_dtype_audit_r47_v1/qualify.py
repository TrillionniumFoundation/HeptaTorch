#!/usr/bin/env python3
"""Execute live dtype audits, signed storage aliases and native refusal rollback.

All failures and complete native wire traces are retained, including failures
on the Mish parent. This finite suite does not qualify general dtype arithmetic
or general rank-N construction.
"""
import argparse
from dataclasses import asdict
from enum import Enum
import hashlib
import json
from pathlib import Path, PurePosixPath
import struct
import sys
import traceback

DTYPES = ("float32", "bool", "int64", "float64", "float16", "bfloat16",
          "complex64", "complex128", "uint8", "int8", "int16", "int32")
SIGNED = ("int8", "int16", "int32")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path, expected=None):
    require(path.is_file() and not any(p.is_symlink() for p in (path, *path.parents)),
            "regular nonsymlink file required: " + str(path))
    raw = path.read_bytes()
    if expected is not None:
        require(pin(raw) == expected, "input identity mismatch: " + str(path))
    return raw


def normalized(value):
    if isinstance(value, Enum):
        return value.name
    if isinstance(value, complex):
        return {"real": value.real, "imag": value.imag}
    if isinstance(value, bytes):
        return {"hex": value.hex(), **pin(value)}
    if isinstance(value, dict):
        return {str(key): normalized(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [normalized(item) for item in value]
    return value


def save(path, value):
    path.write_text(json.dumps(normalized(value), indent=2, sort_keys=True, allow_nan=False) + "\n")


def check_inputs(assembly, native):
    index_raw = read(assembly / "ASSEMBLED_FILES.json")
    index = json.loads(index_raw)
    for key, directory, count in (("source82", "source82", 82), ("client14", "client14", 14),
                                  ("canonical_client14", "canonical-client14", 14)):
        entries = index[key]
        require(len(entries) == count, "complete source/client index required")
        root = assembly / directory
        require(root.is_dir() and not root.is_symlink(), "source/client directory required")
        require(not any(path.is_symlink() for path in root.rglob("*")), "symlinked source/client entry")
        actual = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()}
        require(actual == set(entries), "source/client membership mismatch")
        for name, expected in entries.items():
            relative = PurePosixPath(name)
            require(str(relative) == name and not relative.is_absolute() and ".." not in relative.parts,
                    "normalized relative source path required")
            read(root / name, expected)
    native_pin = pin(read(native))
    cold_raw = read(native.parent / "build.json")
    cold = json.loads(cold_raw)
    prefix = "tools/current_runtime/source/"
    require(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["objects_reused"] is False
            and cold["all_inputs_unchanged"] is True, "fresh successful cold build required")
    require(cold["source_sha256"] == index["source82"][prefix + "runtime.hepta"]["sha256"]
            and cold["manifest_sha256"] == index["source82"][prefix + "manifest.json"]["sha256"],
            "native image is paired with different source")
    require(native_pin == {"bytes": cold["native_bytes"], "sha256": cold["native_sha256"]},
            "native image differs from cold build report")
    require(len(cold["units"]) == 64 and len(cold["processes"]) == 65
            and all(row.get("started") is True and row.get("exit_code") == 0
                    and row.get("stdout_EOF") is True and row.get("stderr_EOF") is True
                    and row.get("stderr_bytes") == 0 for row in cold["processes"]),
            "complete original 64-compiler and linker execution required")
    return {"assembly_index": pin(index_raw), "native": native_pin, "cold_report": pin(cold_raw),
            "client14": index["client14"], "source82": index["source82"]}


def constant(shape, value):
    return value if not shape else [constant(shape[1:], value) for _ in range(shape[0])]


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="fresh result and trace directory")
    parser.add_argument("--include-complex32", action="store_true",
                        help="test complex32 explicitly; unknown dtype tags become 14/15/max-u64")
    args = parser.parse_args()
    require(sys.version_info >= (3, 12) and not sys.flags.optimize, "unoptimized Python3.12+ required")
    assembly, native, output = args.assembly.absolute(), args.native.absolute(), args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "cases").mkdir()
    (output / "traces").mkdir()
    report = {"schema": "heptatorch.live-dtype-audit.r47.v1", "status": "RUNNING", "cases": [],
              "scope": "live dtype audit; signed scalar/empty/as_strided/fill/release; mixed training; invalid-tag rollback",
              "rollback_observation": "complete public Tensor bytes and metadata plus native ownership audit",
              "full_pytorch_rewrite_complete": False, "torch_executed": False}

    def record():
        save(output / "REPORT.json", report)

    record()
    try:
        before = check_inputs(assembly, native)
        report["inputs"] = before
        report["entry"] = pin(read(Path(__file__).resolve()))
        sys.path.insert(0, str(assembly / "client14"))
        import heptatorch as ht
        from heptatorch._native import NativeError, Payload
        dtype_names = DTYPES + (("complex32",) if args.include_complex32 else ())
        for name in dtype_names:
            require(hasattr(ht, name), "required supported dtype missing: " + name)
        unknown_tags = [14, 15, (1 << 64) - 1] if args.include_complex32 else [13, 14, (1 << 64) - 1]
        report.update(supported_dtypes=list(dtype_names), unknown_native_dtype_tags=unknown_tags)

        def run_case(name, body):
            row = {"name": name, "checks": []}

            def equal(label, actual, expected):
                row["checks"].append({"label": label, "actual": normalized(actual),
                                      "expected": normalized(expected), "passed": actual == expected})

            def audit(session, label):
                try:
                    equal(label, session.audit(), True)
                except Exception as error:
                    row["checks"].append({"label": label, "passed": False,
                                          "error_type": type(error).__name__, "error": str(error)})

            try:
                with ht.TensorSession(native, expected_sha256=before["native"]["sha256"],
                                      trace_directory=output / "traces" / name) as session:
                    row["native_pid"] = session.native.pid
                    body(session, equal, audit)
            except Exception as error:
                row.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
            row["status"] = ("PASS" if row["checks"] and all(item["passed"] for item in row["checks"])
                             and "error" not in row else "FAIL")
            save(output / "cases" / (name + ".json"), row)
            report["cases"].append(row)
            record()

        for dtype_name in dtype_names:
            def live_case(session, equal, audit, name=dtype_name):
                dtype = getattr(ht, name)
                if name == "bool":
                    first, second = False, True
                elif name.startswith("complex"):
                    first, second = complex(1, 2), complex(-3, 4)
                elif name in SIGNED or name == "int64":
                    first, second = -7, 3
                elif name == "uint8":
                    first, second = 5, 9
                else:
                    first, second = 1.5, -2.25
                tensor = session.full((2, 2), first, dtype=dtype)
                initial = tensor.metadata()
                equal("constructed-values", tensor.tolist(), constant((2, 2), first))
                audit(session, "live-after-construction")
                tensor.fill_(second)
                final = tensor.metadata()
                equal("filled-values", tensor.tolist(), constant((2, 2), second))
                equal("shared-version-increment", final.version, initial.version + 1)
                equal("storage-and-version-identity", (final.storage_id, final.version_id),
                      (initial.storage_id, initial.version_id))
                audit(session, "live-after-fill")
                tensor.release()
                audit(session, "after-final-release")
            run_case("live-" + dtype_name, live_case)

        for dtype_name in SIGNED:
            for shape in ((), (0,), (2, 0, 3)):
                def shape_case(session, equal, audit, name=dtype_name, dimensions=shape):
                    tensor = session.full(dimensions, -7, dtype=getattr(ht, name))
                    initial = tensor.metadata()
                    equal("shape", initial.shape, dimensions)
                    equal("constructed-values", tensor.tolist(), constant(dimensions, -7))
                    audit(session, "live-after-construction")
                    tensor.fill_(3)
                    equal("filled-values", tensor.tolist(), constant(dimensions, 3))
                    equal("version-increment", tensor.metadata().version, initial.version + 1)
                    audit(session, "live-after-fill")
                    tensor.release()
                    audit(session, "after-final-release")
                suffix = "scalar" if not shape else "empty-" + "x".join(map(str, shape))
                run_case(dtype_name + "-" + suffix, shape_case)

            def alias_case(session, equal, audit, name=dtype_name):
                base = session.tensor([[-3, -2, -1], [0, 1, 2]], dtype=getattr(ht, name))
                view = base.as_strided((3, 2), (1, 3))
                original, alias = base.metadata(), view.metadata()
                equal("strided-values", view.tolist(), [[-3, 0], [-2, 1], [-1, 2]])
                equal("strides", alias.strides, (1, 3))
                equal("storage-and-version-alias", (alias.storage_id, alias.version_id),
                      (original.storage_id, original.version_id))
                audit(session, "two-live-aliases")
                view.fill_(4)
                equal("base-observes-view-fill", base.tolist(), [[4, 4, 4], [4, 4, 4]])
                equal("base-version", base.metadata().version, original.version + 1)
                equal("view-version", view.metadata().version, original.version + 1)
                audit(session, "after-alias-fill")
                base.release()
                equal("surviving-view-values", view.tolist(), [[4, 4], [4, 4], [4, 4]])
                audit(session, "after-base-release")
                view.fill_(5)
                equal("surviving-view-fill", view.tolist(), [[5, 5], [5, 5], [5, 5]])
                audit(session, "after-surviving-view-fill")
                view.release()
                audit(session, "after-final-release")
            run_case(dtype_name + "-strided-alias", alias_case)

            def mixed_case(session, equal, audit, name=dtype_name):
                parameter = session.tensor([2.0, 3.0], requires_grad=True)
                signed = session.full((2, 2), -7, dtype=getattr(ht, name))
                half = session.full((2,), 1.5, dtype=ht.float16)
                audit(session, "mixed-before-forward")
                loss = (parameter * parameter).sum()
                loss.backward()
                equal("loss", loss.item(), 13.0)
                equal("gradient", parameter.grad.tolist(), [4.0, 6.0])
                parameter.sgd_(0.125)
                equal("sgd", parameter.tolist(), [1.5, 2.25])
                signed.fill_(3)
                half.fill_(0.25)
                equal("signed-fill", signed.tolist(), [[3, 3], [3, 3]])
                equal("half-fill", half.tolist(), [0.25, 0.25])
                audit(session, "mixed-after-backward-and-mutation")
                signed.release()
                audit(session, "after-signed-release")
            run_case(dtype_name + "-mixed-training", mixed_case)

        for tag in unknown_tags:
            def refusal_case(session, equal, audit, dtype_tag=tag):
                sentinel = session.tensor([2.0, 3.0])
                original_bytes = sentinel.to_bytes()
                original_metadata = asdict(sentinel.metadata())
                invalid_data = bytes(8)
                # Two 64-byte command records precede the constructor config.
                config = struct.pack("<8Q", 1, 0, 2, 0, 0, 0, 224, len(invalid_data))
                seven = struct.unpack("<I", struct.pack("<f", 7.0))[0]
                commands = [(163, 1, 1, session._handle(sentinel), seven, 0),
                            (97, dtype_tag, Payload(config + invalid_data))]
                status = None
                try:
                    session.native.request(commands)
                except NativeError as error:
                    status = error.status
                equal("unknown-tag-native-refusal", status, 7)
                equal("complete-logical-bytes-rollback", sentinel.to_bytes(), original_bytes)
                equal("complete-public-metadata-rollback", asdict(sentinel.metadata()), original_metadata)
                audit(session, "owner-audit-after-rollback")
                sentinel.fill_(8)
                equal("recovery-after-refusal", sentinel.tolist(), [8.0, 8.0])
                audit(session, "owner-audit-after-recovery")
            run_case("unknown-tag-" + str(tag), refusal_case)

        after = check_inputs(assembly, native)
        require(after == before, "source/client/native identities changed during execution")
        checks = [check for row in report["cases"] for check in row["checks"]]
        report.update(cases_total=len(report["cases"]), cases_passed=sum(row["status"] == "PASS" for row in report["cases"]),
                      checks_total=len(checks), checks_passed=sum(check["passed"] for check in checks),
                      all_inputs_unchanged=True, native_executed=True)
        report["status"] = "PASS" if report["cases_passed"] == report["cases_total"] else "FAIL"
        record()
        print(json.dumps({key: report[key] for key in ("status", "cases_total", "cases_passed", "checks_total", "checks_passed")},
                         sort_keys=True), flush=True)
        return 0 if report["status"] == "PASS" else 1
    except Exception as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        record()
        print(json.dumps({"status": "FAIL", "error": str(error)}), file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
