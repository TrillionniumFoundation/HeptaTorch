"""Run the real candidate classes against an in-process transport test double.

The wire recognizer, locking, registry synchronization and finalizer control
are actual production Python. No native process is started by these tests.
The native semantics themselves remain subject to the complete HIA audit and
the unchanged original SOURCE/32/3043 execution gates.
"""
import ast
import gc
import hashlib
import importlib
import json
import pathlib
import struct
import sys
import threading
import weakref

ROOT = pathlib.Path(__file__).resolve().parent


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


class Gate:
    def __init__(self):
        self.lock = threading.RLock()
        self.depth = 0

    def __enter__(self):
        self.lock.acquire()
        self.depth += 1
        return self

    def __exit__(self, *unused):
        self.depth -= 1
        self.lock.release()


class Node:
    def __init__(self, identity, lease, finalizer=None):
        self._identity = identity
        self._lease = lease
        self.finalizer = finalizer

    def __del__(self):
        if self.finalizer is not None:
            self.finalizer()


def main():
    original = (ROOT / "matching_tensor.py").read_bytes()
    candidate = (ROOT / "matching_candidate_v2/heptatorch/_tensor.py").read_bytes()
    manifest = json.loads((ROOT / "MATCHING_CLIENT_CANDIDATE.v2.json").read_bytes())
    rows = {r["path"]: r for r in manifest["candidate_files"]}
    for name, row in rows.items():
        raw = (ROOT / "matching_candidate_v2" / name).read_bytes()
        assert pin(raw) == {k: row[k] for k in ("bytes", "sha256")}
        compile(raw, name, "exec")
    inverse = json.loads((ROOT / "WHOLE_TENSOR_INVERSE.v2.json").read_bytes())
    restored = candidate.decode()
    for step in reversed(inverse["ordered_whole_source_steps"]):
        assert pin(restored.encode()) == step["output"] and restored.count(step["after"]) == 1
        restored = restored.replace(step["after"], step["before"], 1)
        assert pin(restored.encode()) == step["input"]
    assert restored.encode() == original == inverse["original_utf8"].encode()
    guard_raw = (ROOT / "ORIGINAL_NO_EFFECTS.py").read_bytes()
    assert pin(guard_raw) == {"bytes": 2346, "sha256": "54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9"}
    space = {}
    exec(compile(guard_raw, "ORIGINAL_NO_EFFECTS.py", "exec"), space)
    effects = space["NoEffects"]()
    assert "heptatorch" not in sys.modules
    sys.path.insert(0, str(ROOT / "matching_candidate_v2"))
    results = []
    try:
        with effects:
            package = importlib.import_module("heptatorch")
            modules = []
            for name in sorted(rows):
                dotted = name[:-3].replace("/", ".")
                if dotted.endswith(".__init__"):
                    dotted = dotted[:-9]
                modules.append(importlib.import_module(dotted))
            tensor = importlib.import_module("heptatorch._tensor")
            native = importlib.import_module("heptatorch._native")
            grad_mode = importlib.import_module("heptatorch._grad_mode")
            recognize = tensor._graph_inspection_preserves_owners
            for mode in (4, 6):
                for handle in (0, 1, 0xFE000001, (1 << 64) - 1):
                    raw = native.encode_packet([(96, handle, mode)])
                    assert recognize(raw)
                    results.append("accept_complete_mode_%d_handle_%d" % (mode, handle))
            sample = native.encode_packet([(96, 17, 6)])
            rejected = {
                "bytearray_not_frozen": bytearray(sample),
                "memoryview_not_frozen": memoryview(sample),
                "wrong_type": object(),
                "short": sample[:-1],
                "long": sample + b"\0",
                "empty": b"",
                "legacy_profile": b"HTORCH03" + sample[8:],
                "unknown_profile": b"HTOTHER1" + sample[8:],
            }
            for offset, value in [(8, 0), (8, 2), (16, 95), (16, 1048577), (24, 0),
                                  (24, 2), (32, 41), (48, 0), (48, 1), (48, 2),
                                  (48, 3), (48, 5), (48, 7), (48, 8), (48, (1 << 64) - 1),
                                  (56, 1), (64, 1), (72, 1), (80, 1), (88, 1)]:
                raw = bytearray(sample)
                struct.pack_into("<Q", raw, offset, value)
                rejected["offset_%d_value_%d" % (offset, value)] = bytes(raw)
            for name, raw in rejected.items():
                assert recognize(raw) is False, name
                results.append("reject_" + name)

            def environment():
                owner = tensor.TensorSession.__new__(tensor.TensorSession)
                owner._gate = Gate()
                owner._grad_nodes = weakref.WeakValueDictionary()
                owner._native_graph_owners = {}
                owner._syncing_graph_owners = False
                owner._graph_sync_again = False
                owner._closing_graph = False
                owner._session_finalizer = None
                transport = tensor._OwnedGraphNativeSession.__new__(tensor._OwnedGraphNativeSession)
                transport._graph_owner = weakref.ref(owner)
                transport._closed = False
                transport._lock = threading.RLock()
                owner.native = transport
                live = {23: True}
                trace, probes, callbacks = [], [], []
                node = Node("n", 23)
                owner._grad_nodes["n"] = node
                owner._native_graph_owners["n"] = node

                def probe(handle, action):
                    assert owner._gate.depth > 0 and action == 2
                    probes.append((handle, action))
                    if callbacks:
                        callbacks.pop(0)()
                    return live[handle]

                transport._graph_probe = probe
                return owner, transport, node, live, trace, probes, callbacks

            original_exchange = native.NativeSession.exchange
            owner, transport, node, live, trace, probes, callbacks = environment()
            behaviour = {"exception": None, "close": False, "mutate": None}

            def exchange_test_double(self, body, *, expected_opcodes=None):
                assert owner._gate.depth > 0
                assert type(body) is bytes
                if behaviour["mutate"]:
                    behaviour["mutate"]()
                trace.append((body, expected_opcodes))
                if behaviour["close"]:
                    self._closed = True
                if behaviour["exception"] is not None:
                    raise behaviour["exception"]
                opcode = struct.unpack_from("<Q", body, 32)[0]
                value = struct.unpack_from("<Q", body, 40)[0] if opcode == 60130 else 0
                return (native.Response(opcode, value, b""),)

            native.NativeSession.exchange = exchange_test_double
            try:
                assert not getattr(transport, "_graph_inspection_boundary_clean", False)
                transport.exchange(sample, expected_opcodes=(96,))
                assert probes == [(23, 2)] and transport._graph_inspection_boundary_clean
                probes.clear()
                trace.clear()
                results.append("initial_unknown_boundary_requires_complete_sync")
                expected = (96,)
                response = transport.exchange(sample, expected_opcodes=expected)
                assert len(response) == 1 and trace[-1] == (sample, expected)
                assert not probes and owner._native_graph_owners == {"n": node}
                results.append("real_class_inspection_keeps_registry_without_probe")

                mutable = bytearray(sample)
                behaviour["mutate"] = lambda: struct.pack_into("<Q", mutable, 48, 5)
                transport.exchange(mutable, expected_opcodes=expected)
                assert trace[-1][0] == sample and type(trace[-1][0]) is bytes
                assert struct.unpack_from("<Q", mutable, 48)[0] == 5 and not probes
                behaviour["mutate"] = None
                results.append("mutable_request_frozen_before_transport")

                class Mutable(bytearray):
                    def __bytes__(self):
                        assert owner._gate.depth > 0
                        result = memoryview(self).tobytes()
                        self[48:56] = struct.pack("<Q", 5)
                        return result

                mutable = Mutable(sample)
                transport.exchange(mutable)
                assert trace[-1][0] == sample and not probes
                results.append("custom_bytes_conversion_runs_under_session_gate")

                # A refreshing metadata query must update the real registry.
                live[23] = False
                transport.exchange(native.encode_packet([(96, 17, 5)]))
                assert probes == [(23, 2)] and owner._native_graph_owners == {}
                results.append("refresh_query_retains_original_registry_update")
                live[23] = True
                transport.exchange(native.encode_packet([(41, 17)]))
                assert owner._native_graph_owners == {"n": node}
                results.append("mutation_retains_original_registry_update")

                before = len(probes)
                callbacks.append(lambda: transport.exchange(sample))
                with owner._gate:
                    owner._sync_native_graph_owners()
                assert len(probes) == before + 2 and not owner._syncing_graph_owners
                results.append("reentrant_inspection_keeps_original_rescan_flag")

                trace.clear()
                before = len(probes)
                with grad_mode.no_grad():
                    transport.request([(96, 17, 6)])
                assert [struct.unpack_from("<Q", b, 32)[0] for b, _ in trace] == [60130, 96, 60130]
                assert len(probes) == before + 2
                assert grad_mode.is_grad_enabled()
                results.append("no_grad_control_frames_and_restoration_unchanged")

                refusal = native.NativeError(7)
                behaviour["exception"] = refusal
                before = len(probes)
                try:
                    transport.exchange(sample)
                except native.NativeError as error:
                    assert error is refusal
                else:
                    raise AssertionError("refusal was swallowed")
                assert len(probes) == before and not transport.closed
                assert owner._native_graph_owners == {"n": node}
                results.append("atomic_refusal_keeps_original_no_sync_exception")
                behaviour["exception"] = None

                assert not transport._graph_inspection_boundary_clean
                before = len(probes)
                live[23] = False
                transport.exchange(sample)
                assert len(probes) == before + 1 and not owner._native_graph_owners
                assert transport._graph_inspection_boundary_clean
                results.append("failed_frame_then_inspection_runs_complete_sync")
                live[23] = True
                transport.exchange(native.encode_packet([(41, 17)]))

                def sync_failure():
                    raise native.NativeError(17)
                callbacks.append(sync_failure)
                try:
                    transport.exchange(native.encode_packet([(41, 17)]))
                except native.NativeError:
                    pass
                else:
                    raise AssertionError("sync refusal was swallowed")
                assert not owner._syncing_graph_owners and not transport._graph_inspection_boundary_clean
                before = len(probes)
                transport.exchange(sample)
                assert len(probes) == before + 1 and transport._graph_inspection_boundary_clean
                results.append("full_sync_exception_keeps_next_inspection_dirty")

                def caught_nested_failure():
                    behaviour["mutate"] = None
                    behaviour["exception"] = native.NativeError(19)
                    try:
                        transport.exchange(native.encode_packet([(41, 17)]))
                    except native.NativeError:
                        pass
                    else:
                        raise AssertionError("nested refusal absent")
                    finally:
                        behaviour["exception"] = None
                    live[23] = False
                behaviour["mutate"] = caught_nested_failure
                before = len(probes)
                transport.exchange(sample)
                assert len(probes) == before + 1 and not owner._native_graph_owners
                assert transport._graph_inspection_boundary_clean
                results.append("caught_nested_frame_failure_cannot_reuse_outer_clean_token")
                live[23] = True
                transport.exchange(native.encode_packet([(41, 17)]))

                def caught_failure_during_sync():
                    behaviour["exception"] = native.NativeError(21)
                    try:
                        transport.exchange(sample)
                    except native.NativeError:
                        pass
                    else:
                        raise AssertionError("nested sync refusal absent")
                    finally:
                        behaviour["exception"] = None
                callbacks.append(caught_failure_during_sync)
                transport.exchange(native.encode_packet([(41, 17)]))
                assert not owner._syncing_graph_owners and not transport._graph_inspection_boundary_clean
                before = len(probes)
                transport.exchange(sample)
                assert len(probes) == before + 1 and transport._graph_inspection_boundary_clean
                results.append("caught_nested_failure_during_sync_keeps_boundary_dirty")

                class NestedMutable(bytearray):
                    def __bytes__(self):
                        assert owner._gate.depth > 0
                        caught_nested_failure()
                        return memoryview(self).tobytes()
                before = len(probes)
                transport.exchange(NestedMutable(sample))
                assert len(probes) == before + 1 and not owner._native_graph_owners
                assert transport._graph_inspection_boundary_clean
                results.append("mutable_conversion_nested_failure_invalidates_token")
                live[23] = True
                transport.exchange(native.encode_packet([(41, 17)]))

                before = len(trace)
                try:
                    transport.request([(96, 1 << 64)])
                except (TypeError, ValueError, OverflowError):
                    pass
                else:
                    raise AssertionError("out-of-range wire field admitted")
                assert len(trace) == before and not transport._graph_inspection_boundary_clean
                before = len(probes)
                transport.exchange(sample)
                assert len(probes) == before + 1 and transport._graph_inspection_boundary_clean
                results.append("request_encoding_failure_keeps_next_inspection_dirty")

                behaviour["exception"] = native.NativeError(23)
                before = len(probes)
                with owner._gate:
                    try:
                        tensor._OwnedGraphNativeSession._graph_probe(transport, 23, 3)
                    except native.NativeError:
                        pass
                    else:
                        raise AssertionError("probe refusal absent")
                assert not transport._graph_inspection_boundary_clean and len(probes) == before
                behaviour["exception"] = None
                transport.exchange(sample)
                assert len(probes) == before + 1 and transport._graph_inspection_boundary_clean
                results.append("standalone_probe_failure_keeps_next_inspection_dirty")

                with owner._gate:
                    assert tensor._OwnedGraphNativeSession._graph_probe(transport, 23, 3) is False
                assert not transport._graph_inspection_boundary_clean
                before = len(probes)
                transport.exchange(sample)
                assert len(probes) == before + 1 and transport._graph_inspection_boundary_clean
                results.append("standalone_probe_success_conservatively_requires_next_sync")

                # Dropping the last Python owner still runs its release inside
                # the unchanged original synchronization reentrancy guard.
                released = []
                def finalizer():
                    released.append((owner._gate.depth, owner._syncing_graph_owners))
                    transport.exchange(native.encode_packet([(41, 23)]))
                node.finalizer = finalizer
                live[23] = False
                del node
                transport.exchange(native.encode_packet([(41, 17)]))
                assert released and released == [(1, True)]
                assert not owner._native_graph_owners and not owner._grad_nodes
                assert not owner._syncing_graph_owners
                results.append("last_owner_finalizer_releases_with_original_reentrancy")

                owner, transport, node, live, trace, probes, callbacks = environment()
                behaviour["close"] = True
                transport.exchange(sample)
                assert transport.closed and owner._closing_graph and not owner._native_graph_owners
                assert not probes
                results.append("successful_transport_close_clears_owners")

                owner, transport, node, live, trace, probes, callbacks = environment()
                behaviour["exception"] = KeyboardInterrupt("local test")
                try:
                    transport.exchange(sample)
                except KeyboardInterrupt:
                    pass
                else:
                    raise AssertionError("BaseException was swallowed")
                assert transport.closed and owner._closing_graph and not owner._native_graph_owners
                assert not probes
                results.append("closed_BaseException_clears_owners")

                behaviour["exception"] = None
                behaviour["close"] = False
                owner, transport, node, live, trace, probes, callbacks = environment()
                owner._closing_graph = True
                transport.exchange(native.encode_packet([(41, 17)]))
                assert not probes
                results.append("closing_graph_suppresses_original_sync")
            finally:
                native.NativeSession.exchange = original_exchange
            # Exercise the actual transport's input refusal without a process.
            owner, transport, node, live, trace, probes, callbacks = environment()
            transport._closed = True
            try:
                transport.exchange(object())
            except TypeError:
                pass
            else:
                raise AssertionError("non-byte request admitted")
            assert owner._closing_graph and not owner._native_graph_owners
            results.append("real_transport_type_error_keeps_closed_cleanup")
            assert len({m.__name__ for m in modules}) == 14
            assert package.TensorSession is tensor.TensorSession
        assert effects.events == []
        assert effects.stdout.getvalue() == "" and effects.stderr.getvalue() == ""
    finally:
        sys.path.pop(0)
    report = {"schema": "r54.inspection.client-local-checks.v1", "status": "PASS_LOCAL_PRODUCTION_CLASS_CHECKS_ONLY",
              "candidate": pin(candidate), "original": pin(original), "loaded_complete_modules": 14,
              "whole_inverse_replayed_equal": True, "checks": results, "checks_count": len(results),
              "NoEffects_events": effects.events, "native_processes_started": 0,
              "transport_backend": "in-process test double except genuine input TypeError",
              "HIA_executed": False, "full_SOURCE_qualification": None,
              "original32_qualification": None, "original3043_qualification": None}
    raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    path = ROOT / "LOCAL_CLIENT_CHECKS.v2.final.json"
    if path.exists(): assert path.read_bytes() == raw
    else: path.write_bytes(raw)
    assert path.read_bytes() == raw
    print(json.dumps({"report": pin(raw), "checks": len(results), "status": report["status"]}, sort_keys=True))


if __name__ == "__main__":
    main()
