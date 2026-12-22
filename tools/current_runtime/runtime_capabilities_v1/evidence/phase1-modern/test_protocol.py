#!/usr/bin/env python3
"""Check capability discovery, command separation and atomic rollback on real images."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--feature-bits", type=int, required=True)
    parser.add_argument("--legacy-binary", type=Path)
    parser.add_argument("--legacy-sha256")
    parser.add_argument("--bindings", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    need((args.legacy_binary is None) == (args.legacy_sha256 is None), "both legacy path and pin are required together")
    images = {"modern": args.binary.resolve(strict=True)}
    expected = {"modern": args.expected_sha256}
    if args.legacy_binary is not None:
        images["legacy"] = args.legacy_binary.resolve(strict=True)
        expected["legacy"] = args.legacy_sha256
    identities = {name: pin(path.read_bytes()) for name, path in images.items()}
    for name, identity in identities.items():
        need(identity["sha256"] == expected[name], name + " native identity")
    paths = [Path(__file__).resolve()] + sorted((args.bindings / "heptatorch").rglob("*.py"))
    inputs = {str(path.resolve()): pin(path.read_bytes()) for path in paths}
    sys.path.insert(0, str(args.bindings.resolve(strict=True)))
    from heptatorch._native import NativeError, NativeSession, Payload, encode_packet
    capability_word = (0x48544331 << 32) | args.feature_bits
    u64_max = (1 << 64) - 1
    rate32 = struct.unpack("<I", struct.pack("<f", 0.125))[0]
    rate64 = struct.unpack("<Q", struct.pack("<d", 0.125))[0]
    cases, sessions = [], []
    report = {"schema": "heptatorch.runtime-capabilities-protocol.v1", "status": "RUNNING",
              "native": identities, "feature_bits": args.feature_bits,
              "inputs": inputs, "cases": cases, "sessions": sessions,
              "frontend_request_mode_synchronization_used": False,
              "f64_binary_grad_mode_observations": [],
              "full_f64_no_grad_qualified": False}

    def passed(name, **details):
        cases.append({"name": name, "status": "PASS", **details})

    def exchange(native, commands):
        commands = tuple(tuple(command) for command in commands)
        return native.exchange(encode_packet(commands), expected_opcodes=tuple(c[0] for c in commands))

    def command(native, *record):
        result, = exchange(native, [record])
        return result

    def literal(native, dtype, value, requires_grad=False):
        raw = struct.pack("<f" if dtype == 0 else "<d", value)
        config = struct.pack("<8Q", 1, int(requires_grad), 1, 0, 0, 0, 160, len(raw))
        row = command(native, 97, dtype, Payload(config + raw))
        need(not row.payload and row.value >> 32 != 0, "complete literal handle")
        return row.value

    def fixture(native):
        p32, g32 = literal(native, 0, 1., True), literal(native, 0, 1.)
        p64, g64 = literal(native, 4, 1., True), literal(native, 4, 1.)
        exchange(native, [(92, p32, g32), (92, p64, g64)])
        return p32, g32, p64, g64

    def snapshot(native, handles):
        result = []
        for handle in handles:
            meta, typed, data = exchange(native, [(13, handle), (96, handle, 0), (98, handle, 0, 1)])
            need(meta.value == handle and len(meta.payload) == 128, "complete metadata")
            need(len(typed.payload) == 32 and data.value == 1, "complete typed values")
            result.append({"handle": handle, "metadata": meta.payload.hex(),
                           "typed": typed.payload.hex(), "data": data.payload.hex()})
        return result

    def query(native, count=1):
        rows = exchange(native, [(61000, 1, 0, 0, 0, 0, 0, 0)] * count)
        need(all(row.value == capability_word and not row.payload for row in rows), "exact capability response")
        return [row.value for row in rows]

    def audit(native):
        row = command(native, 53)
        need(row.value == 1 and not row.payload, "native audit")

    def reject(native, records, status):
        try:
            exchange(native, records)
        except NativeError as error:
            need(error.status == status, "exact native refusal: " + str(error.status))
        else:
            raise AssertionError("invalid frame unexpectedly succeeded")
        need(not native.closed, "rejected native frame remains recoverable")

    def mode(native, enabled):
        row = command(native, 60130, int(enabled), 0, 0, 0, 0, 0, 0)
        need(row.value == int(enabled) and not row.payload, "native mode acknowledgement")

    def computed_requires_grad(native, source):
        created = command(native, 2, 1, source, source)
        need(not created.payload, "computed mode probe handle")
        meta = command(native, 13, created.value)
        need(len(meta.payload) == 128, "computed mode probe metadata")
        words = struct.unpack("<16Q", meta.payload)
        released = command(native, 41, created.value)
        need(released.value == 1 and not released.payload, "mode probe public release")
        return words[2]

    def assert_mode(native, source, enabled):
        need(computed_requires_grad(native, source) == int(enabled),
             "F32 construction observes changed native gradient mode")

    def run_session(name, image_name, action):
        directory = args.output / "traces" / name
        with NativeSession(images[image_name], expected_sha256=expected[image_name],
                           trace_directory=directory) as native:
            action(native)
            audit(native)
        transport = json.loads((directory / "transport.json").read_bytes())
        need(transport["clean_eof"] and transport["exit_code"] == 0 and not transport["cleanup_errors"]
             and transport["error"] is None and transport["attempted_frames"] == transport["completed_frames"],
             "clean EOF and complete frame census")
        need(transport["binary_before"] == transport["binary_after"] == identities[image_name],
             "native image remains pinned")
        sessions.append({"name": name, "image": image_name, "transport": transport})

    def discovery_and_rollback(native):
        handles = fixture(native)
        p32, g32, p64, g64 = handles
        before = snapshot(native, handles)
        values = query(native, 4)
        need(snapshot(native, handles) == before, "four readonly queries preserve parameter bytes and metadata")
        passed("four-readonly-capability-queries", responses=values,
               parameter_and_gradient_bytes_and_metadata_unchanged=True)
        invalid = []
        for index in range(2, 8):
            for label, value in (("low", 1), ("high", 1 << 63)):
                record = [61000, 1, 0, 0, 0, 0, 0, 0]
                record[index] = value
                invalid.append(("reserved-" + str(index) + "-" + label, tuple(record)))
        for version in (0, 2, u64_max):
            invalid.append(("version-" + str(version), (61000, version, 0, 0, 0, 0, 0, 0)))
        for name, record in invalid:
            before = snapshot(native, handles)
            reject(native, [(9, p32, rate32), record], 7)
            need(snapshot(native, handles) == before, "invalid discovery rolls back prior SGD9: " + name)
            query(native)
            audit(native)
            passed("query-" + name, native_error=7, earlier_f32_sgd_rolled_back=True,
                   all_visible_metadata_and_values_unchanged=True, recovered=True)
        before = snapshot(native, handles)
        reject(native, [(61000, 1), (9, p32, rate32), (61130, 1, 0, rate64)], 1)
        need(snapshot(native, handles) == before, "query/SGD/invalid-handle frame rolls back entirely")
        query(native)
        passed("query-plus-invalid-sgd-frame", native_error=1, prior_sgd_and_entire_frame_rolled_back=True)

    def command_separation(native, enabled):
        handles = fixture(native)
        p32, g32, p64, g64 = handles
        mode(native, enabled)
        f64_before_query = computed_requires_grad(native, p64)
        query(native)
        assert_mode(native, p32, enabled)
        f64_after_query = computed_requires_grad(native, p64)
        need(f64_after_query == f64_before_query, "query changed pre-existing F64 construction behavior")
        report["f64_binary_grad_mode_observations"].append({
            "requested_grad_mode": enabled, "without_capability_query": f64_before_query,
            "after_capability_query": f64_after_query,
            "matches_requested_mode": f64_after_query == int(enabled),
            "scope": "F64 add construction is observed separately from protocol mode preservation"})
        passed("query-preserves-mode-" + str(enabled).lower(), native_grad_mode=enabled)
        before = snapshot(native, handles)
        step = command(native, 61130, 1, p64, rate64, 0, 0, 0, 0)
        need(step.value == 1 and not step.payload, "F64 SGD acknowledgement")
        after = snapshot(native, handles)
        need(after[2]["data"] == struct.pack("<d", 0.875).hex(), "F64 1 - .125 is exactly .875")
        need(after[:2] == before[:2] and after[3] == before[3], "SGD preserves other parameter and both gradients")
        before_meta = struct.unpack("<16Q", bytes.fromhex(before[2]["metadata"]))
        after_meta = struct.unpack("<16Q", bytes.fromhex(after[2]["metadata"]))
        need(after_meta[13] == before_meta[13] + 1, "successful SGD increments parameter Version once")
        assert_mode(native, p32, enabled)
        need(computed_requires_grad(native, p64) == f64_before_query,
             "SGD changed pre-existing F64 construction behavior")
        passed("sgd61130-preserves-mode-" + str(enabled).lower(), native_grad_mode=enabled,
               parameter_before=before[2], parameter_after=after[2], exact_value=0.875)
        invalid = [("schema-" + str(version), (61130, version, p64, rate64), 7)
                   for version in (0, 2, u64_max)]
        invalid += [("handle-zero", (61130, 1, 0, rate64), 1),
                    ("handle-high", (61130, 1, u64_max, rate64), 1)]
        for index in range(4, 8):
            for label, value in (("low", 1), ("high", 1 << 63)):
                record = [61130, 1, p64, rate64, 0, 0, 0, 0]
                record[index] = value
                invalid.append(("reserved-" + str(index) + "-" + label, tuple(record), 7))
        for name, record, status in invalid:
            before = snapshot(native, handles)
            reject(native, [record], status)
            need(snapshot(native, handles) == before, "invalid SGD preserves visible state")
            assert_mode(native, p32, enabled)
            query(native)
            passed("sgd61130-" + name + "-mode-" + str(enabled).lower(), native_error=status,
                   native_grad_mode_unchanged=True, all_visible_state_unchanged=True)
        mode(native, True)
        assert_mode(native, p32, True)
        passed("restore-native-mode-after-" + str(enabled).lower(), native_grad_mode=True)

    def legacy_discovery(native):
        handles = fixture(native)
        before = snapshot(native, handles)
        reject(native, [(61000, 1)], 4)
        need(snapshot(native, handles) == before, "legacy discovery preserves state")
        audit(native)
        # Legacy60130 is scalar64 SGD. Discovery must precede mode synchronization.
        row = command(native, 60130, 1, handles[2], rate64)
        need(row.value == 1 and not row.payload, "legacy scalar64 SGD recovers after unknown capability command")
        after = snapshot(native, handles)
        need(after[2]["data"] == struct.pack("<d", 0.875).hex(), "legacy SGD remains usable")
        passed("legacy-discovery-status4-recovery", native_error=4, state_unchanged_by_query=True,
               legacy60130_retains_sgd_meaning=True, recovered_value=0.875)

    try:
        run_session("modern-discovery-and-rollback", "modern", discovery_and_rollback)
        run_session("modern-native-mode-disabled", "modern", lambda native: command_separation(native, False))
        run_session("modern-native-mode-enabled", "modern", lambda native: command_separation(native, True))
        if "legacy" in images:
            run_session("legacy-unadvertised-discovery", "legacy", legacy_discovery)
        report["inputs_unchanged"] = inputs == {str(path.resolve()): pin(path.read_bytes()) for path in paths}
        need(report["inputs_unchanged"], "runner and frozen client changed during test")
        report.update(status="PASS" if "legacy" in images else "PASS_MODERN_PROTOCOL_LEGACY_PENDING",
                      passed=len(cases), failed=0, legacy_protocol_executed="legacy" in images,
                      complete_clean_sessions=len(sessions), full_pytorch_rewrite_complete=False)
    except BaseException:
        report.update(status="FAIL", passed=len(cases), failed=1, error=traceback.format_exc())
        raise
    finally:
        (args.output / "protocol-report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "passed", "complete_clean_sessions", "native")}, sort_keys=True))


if __name__ == "__main__":
    main()
