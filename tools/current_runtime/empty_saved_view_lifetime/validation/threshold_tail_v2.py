#!/usr/bin/env python3
"""Two empty high-offset controls with exact empty-owner descriptor-page accounting."""
import hashlib
import importlib.util
import sys
import json
import lzma
from pathlib import Path
import struct

EXPECTED = {
    "control_slots": 2, "threshold_forwards": 19, "successful_backwards": 27,
    "saved_version_refusals": 2, "stale_handle_refusals": 8,
    "successful_output_releases": 19,
}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

class CaptureWindow:
    """Observe the same unchanged bounded owner reader around original exchanges."""
    def __init__(self, session, directory):
        self.session, self.directory = session, directory
        directory.mkdir()
        self.owners = directory / "owners"
        self.owners.mkdir()
        self.before_exchange = session.exchange
        self.entries, self.events = {}, []
        self.events_file = (directory / "owner-events.jsonl").open("x")
        self.requests = (directory / "requests.frames.bin").open("xb")
        self.responses = (directory / "responses.frames.bin").open("xb")
        self.first_frame = session.frames + 1
        self.phase = "begin"
        self.installed = False

    def owner(self, observed):
        raw = observed["bytes"]
        assert observed["live"] == 1 and observed["length"] == len(raw) <= 64 * (1 << 20)
        assert (observed["pointer"] == 0) == (len(raw) == 0)
        digest = sha(raw)
        if digest not in self.entries:
            packed = lzma.compress(raw, preset=0)
            p = self.owners / (digest + ".owner.xz")
            p.write_bytes(packed)
            self.entries[digest] = dict(path=str(p.relative_to(self.directory)),
                bytes=len(raw), sha256=digest, compressed_bytes=len(packed), compressed_sha256=sha(packed))
        return dict(self.entries[digest], pointer=observed["pointer"],
                    length=observed["length"], live=observed["live"])

    def exchange(self, body):
        before = self.session.owner()
        response = self.before_exchange(body)
        after = self.session.owner()
        self.requests.write(b"HTOWNR01" + struct.pack("<Q", len(body)) + body)
        self.responses.write(b"HTOWNS01" + struct.pack("<Q", len(response)) + response)
        self.requests.flush()
        self.responses.flush()
        row = dict(window_frame=len(self.events) + 1, native_frame=self.session.frames,
            pid=self.session.pid, phase=self.phase,
            request_bytes=len(body), request_sha256=sha(body),
            response_bytes=len(response), response_sha256=sha(response),
            before=self.owner(before), after=self.owner(after))
        self.events.append(row)
        self.events_file.write(json.dumps(row, sort_keys=True) + "\n")
        self.events_file.flush()
        return response

    def start(self):
        assert not self.installed
        self.session.exchange = self.exchange
        self.installed = True

    def finish(self):
        assert self.installed
        self.session.exchange = self.before_exchange
        self.installed = False
        for stream in (self.events_file, self.requests, self.responses):
            stream.close()
        result = dict(schema="heptatorch.threshold-empty-tail-window.v1",
            pid=self.session.pid, first_native_frame=self.first_frame,
            last_native_frame=self.session.frames, frames=len(self.events),
            owner_files=len(self.entries), owner_raw_bytes=sum(x["bytes"] for x in self.entries.values()),
            owner_manifest=self.entries,
            complete_process_EOF_claimed=False,
            source_of_owner_reader="unchanged tests/integer_tensor_review/wire/owner_client.py",
            process_memory_writes_performed=False, address_read_range_extended=False)
        for name in ("requests.frames.bin", "responses.frames.bin", "owner-events.jsonl"):
            raw = (self.directory / name).read_bytes()
            result[name] = dict(bytes=len(raw), sha256=sha(raw))
        save(self.directory / "capture.json", result)
        return result


def cleanup_module():
    path=Path(__file__).with_name("descriptor_page_cleanup.py")
    raw=path.read_bytes()
    assert path.is_file() and not path.is_symlink() and path.stat().st_nlink==1
    assert sha(raw)=="6fe0f38757726e5e60f31b8cb1f4dff5079673ef9da0dd93128ea57b2af954e3"
    spec=importlib.util.spec_from_file_location("threshold_descriptor_page_cleanup",path)
    result=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=result
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    return result


def run(env):
    """Called from the original qualify scope; returns the two original control slots."""
    actual, torch = env["actual"], env["torch"]
    prod, wire, old, Memory = (env[name] for name in ("prod", "wire", "old", "Memory"))
    create, release, empty_owners, get = (env[name] for name in ("create", "release", "empty_owners", "get"))
    torch_root, assert_output, assert_retained, capture = (
        env[name] for name in ("torch_root", "assert_output", "assert_retained", "capture"))
    pairs, kinds = env["PAIRS"], env["KINDS"]
    cleanup = cleanup_module()
    cleanup_checks = []
    make_command, activation = env["make_command"], env["activation"]
    assert kinds == tuple(range(8)) and len(pairs) == 8
    directory = env["args"].output / "empty-tail"
    window = CaptureWindow(actual, directory)
    window.start()
    totals = {key: 0 for key in EXPECTED}
    controls = []
    shape, strides, offset = (0, 3), (20, 2), 1 << 30
    raw = struct.pack("<4f", 1, 2, 3, 4)
    failure = None

    def phase(name):
        window.phase = name

    def meta(handle):
        return prod.meta(wire, actual, handle)

    def output_release(y):
        phase("successful-output-release")
        status, records = wire.parse(actual.exchange(wire.packet([(41, y)])))
        assert status == 0 and len(records) == 1 and records[0]["opcode"] == 41
        totals["successful_output_releases"] += 1

    def root_intact(x, px, before, expected_raw=raw):
        assert meta(x) == before
        assert prod.physical(actual, Memory, x, before)[0] == expected_raw
        assert bytes(px.untyped_storage()) == expected_raw and px._version == before["version"]

    def view_intact(v, pv, root_meta, requires, version=0):
        value = meta(v)
        assert value["rank"] == 2 and value["numel"] == 0
        assert tuple(value["shape"][:2]) == tuple(pv.shape) == shape
        assert tuple(value["strides"][:2]) == tuple(pv.stride()) == strides
        assert value["storage_offset"] == 4 * offset and pv.storage_offset() == offset
        assert value["storage_bytes"] == 16 and value["requires_grad"] == int(requires)
        assert value["storage_id"] == root_meta["storage_id"]
        assert value["version_id"] == root_meta["version_id"]
        assert value["version"] == pv._version == version
        assert get(v, 0) == b""
        return value

    def retain(v, pv, requires):
        if requires:
            pv.retain_grad()
            assert actual.run([(93, v)])[0]["value"] == 1
        assert actual.run([(94, v)])[0]["value"] == int(requires)
        assert actual.run([(59, v)])[0]["value"] == 0

    def backward(y, py, g, pv, v, name, x=None, px=None):
        phase("repeated-backward-" + name)
        py.backward(torch.empty(shape, dtype=torch.float32), retain_graph=True)
        assert actual.run([(29, y, g)])[0]["value"] == 1
        totals["successful_backwards"] += 1
        gradient = None
        if x is not None:
            answer = actual.run([(11, x)])[0]
            wanted = bytes(px.grad.untyped_storage())
            assert answer["value"] == 4 and answer["payload"] == wanted == bytes(16)
            gradient = capture(wanted, name + "-root-gradient")
        retained = assert_retained(v, pv.grad, name)
        return dict(gradient=gradient, retained_gradient=retained)

    try:
        for requires in (False, True):
            phase("empty-high-offset-constructor-" + str(int(requires)))
            baseline = empty_owners()
            baseline_owner = actual.owner()
            px = torch_root(raw, (4,), requires)
            pv = torch.as_strided(px, shape, strides, offset)
            assert tuple(pv.shape) == (0, 3) and pv.storage_offset() == 1 << 30
            x = create((4,), raw, int(requires))
            before = meta(x)
            status, records = wire.parse(actual.exchange(wire.packet([
                old.view_packet(wire, x, shape, strides, offset)])))
            assert status == 0 and len(records) == 1 and records[0]["opcode"] == 111
            v = records[0]["value"]
            vm = view_intact(v, pv, before, requires)
            root_intact(x, px, before)
            retain(v, pv, requires)
            g = create(shape, b"") if requires else None
            seed_meta = meta(g) if requires else None
            groups = []
            for kind in kinds:
                phase("all-eight-threshold-parameters-" + str(kind))
                threshold, replacement = pairs[kind]
                name = "empty-high-" + str(int(requires)) + "-" + str(kind)
                py = activation(torch, pv, kind)
                y = actual.run([make_command(kind, v)])[0]["value"]
                ym, physical, logical = assert_output(y, py, [before, vm], requires,
                    name, threshold, replacement)
                assert ym["numel"] == ym["storage_bytes"] == 0
                totals["threshold_forwards"] += 1
                rounds = []
                if requires:
                    for iteration in range(3):
                        rounds.append(backward(y, py, g, pv, v, name + "-" + str(iteration), x, px))
                        assert meta(g) == seed_meta and get(g, 0) == b""
                        assert view_intact(v, pv, before, requires) == vm
                        root_intact(x, px, before)
                output_release(y)
                groups.append(dict(kind=kind, threshold_binary64=f"{threshold:016x}",
                    value_binary64=f"{replacement:016x}", physical=physical,
                    logical=logical, rounds=rounds, output_release_status=0))

            saved = []
            if requires:
                phase("saved-version-new-threshold-output")
                py = activation(torch, pv, 0)
                y = actual.run([make_command(0, v)])[0]["value"]
                assert_output(y, py, [before, vm], True, "empty-high-saved", *pairs[0])
                totals["threshold_forwards"] += 1
                phase("saved-version-public-root-mutation")
                with torch.no_grad():
                    px.add_(1.0)
                actual.run([(95, x, 0x3f800000)])
                changed = meta(x)
                expected_changed = struct.pack("<4f", 2, 3, 4, 5)
                assert changed["version"] == 1
                assert changed["storage_id"] == before["storage_id"] and changed["version_id"] == before["version_id"]
                root_intact(x, px, changed, expected_changed)
                view_intact(v, pv, before, requires, 1)
                for iteration in range(2):
                    phase("saved-version-refusal-" + str(iteration))
                    try:
                        py.backward(torch.empty(shape, dtype=torch.float32), retain_graph=True)
                    except RuntimeError as error:
                        assert "modified by an inplace operation" in str(error)
                        torch_error = dict(type=type(error).__name__, message=str(error))
                    else:
                        raise AssertionError("Torch accepted the mutated saved empty threshold input")
                    owner = actual.owner()
                    actual.error([(29, y, g)], 6)
                    assert actual.owner() == owner
                    assert root_intact(x, px, changed, expected_changed) is None
                    saved.append(dict(native_status=6, owner_rollback=True, oracle_error=torch_error))
                    totals["saved_version_refusals"] += 1
                output_release(y)
            if g is not None:
                release(g)
            release(v, x)
            after_counts = empty_owners()
            cleanup_checks.append(cleanup.check(baseline_owner, actual.owner(), env["life"], Memory))
            assert after_counts == env["life"].with_results(baseline, 0, after_counts["descriptor_pages"])

            phase("root-first-public-release-" + str(int(requires)))
            px = torch_root(raw, (4,), requires)
            pv = torch.as_strided(px, shape, strides, offset)
            x = create((4,), raw, int(requires))
            before = meta(x)
            v = actual.run([old.view_packet(wire, x, shape, strides, offset)])[0]["value"]
            vm = view_intact(v, pv, before, requires)
            retain(v, pv, requires)
            py = activation(torch, pv, 2)
            y = actual.run([make_command(2, v)])[0]["value"]
            assert_output(y, py, [before, vm], requires,
                "empty-high-root-released-" + str(int(requires)), *pairs[2])
            totals["threshold_forwards"] += 1
            release(x)
            assert view_intact(v, pv, before, requires) == vm
            # Only the public native root handle is released. No Python root
            # object-deallocation claim is made.
            for reuse in range(4):
                temporary = create((3,), struct.pack("<3f", 1, 2, 3))
                release(temporary)
            rounds = []
            if requires:
                g = create(shape, b"")
                for iteration in range(3):
                    rounds.append(backward(y, py, g, pv, v,
                        "empty-high-released-root-" + str(iteration)))
                    assert view_intact(v, pv, before, requires) == vm
                release(g)
            assert_output(y, py, [before, vm], requires,
                "empty-high-root-released-final-" + str(int(requires)), *pairs[2])
            output_release(y)
            release(v)
            for command in ((13, v), (93, v), make_command(0, v), (29, v, 0)):
                phase("stale-empty-public-handle")
                owner = actual.owner()
                actual.error([command], 1)
                assert actual.owner() == owner
                totals["stale_handle_refusals"] += 1
            phase("public-terminal-audit")
            assert actual.run([(53,)])[0]["value"] == 1
            terminal = empty_owners()
            cleanup_checks.append(cleanup.check(baseline_owner, actual.owner(), env["life"], Memory))
            assert terminal == env["life"].with_results(baseline, 0, terminal["descriptor_pages"])
            row = dict(name="inherited-empty-high-offset-boundary", requires_grad=requires,
                native_constructor_status=0, Torch_constructor_accepted=True, threshold_executed=True,
                boundary_closed_by_this_extension=True, parameter_groups=groups,
                saved_version=saved, root_first_release_rounds=rounds,
                native_public_root_released_before_backward=True, python_root_object_deallocation_claimed=False,
                output_release_status=0, terminal_counts=terminal)
            controls.append(row)
            totals["control_slots"] += 1
            save(directory / "partial-controls.json", controls)
        assert totals == EXPECTED, (totals, EXPECTED)
    except BaseException as error:
        failure = dict(type=type(error).__name__, message=str(error), phase=window.phase)
        raise
    finally:
        captured = window.finish()
        result = dict(schema="heptatorch.threshold-empty-successor-controls.v2",
            descriptor_page_cleanup=cleanup_checks,
            cleanup_source_sha256="6fe0f38757726e5e60f31b8cb1f4dff5079673ef9da0dd93128ea57b2af954e3",
            status="FAIL" if failure else "PASS_TWO_EMPTY_TAIL_CONTROLS",
            totals=totals, expected=EXPECTED, controls=controls, failure=failure,
            capture=captured, native_executed=True, pytorch_executed=True,
            original_matrix_executed_by_this_helper=False,
            original_control_slots_replaced=2, other_original_assertions_modified=False,
            process_memory_writes_performed=False, address_read_range_extended=False)
        save(directory / "report.json", result)
    return controls
