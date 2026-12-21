"""Fresh native-only capture of the unchanged finite population; no Torch recapture."""
import argparse
import dataclasses
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import struct
import sys
import time
import traceback

KIND = 60122
EXPECTED_FIXTURE = "da95dec60db1d5d7dd45c5f7eaac933ed04dcafee37880031bb443ede21bc135"
EXPECTED_POLICY = "b96d4bb47b68cca98d8c86ba6bdd597ac8d9e1a36e0e01c0afcdd7428f46ac24"
TORCH = dict(version="2.15.0+cpu", git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
             interpreter="56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574",
             module="7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db",
             extension="b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0")
FIELDS = ["shape", "strides", "dtype", "numel", "requires_grad", "is_leaf",
          "storage_offset_bytes", "raw_hex"]


def encode(v):
    return (json.dumps(v, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def dump(p, v):
    with Path(p).open("xb") as f:
        f.write(encode(v))


def pin(p):
    p = Path(p).resolve(strict=True)
    s = p.stat()
    assert stat.S_ISREG(s.st_mode)
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    after = p.stat()
    attrs = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    assert all(getattr(s, k) == getattr(after, k) for k in attrs)
    return dict(path=str(p), bytes=s.st_size, sha256=h.hexdigest(),
                physical={k: getattr(s, k) for k in attrs})


def exception(e):
    return dict(type=type(e).__name__, message=str(e), status=getattr(e, "status", None),
                traceback=traceback.format_exc())


def comparable(v):
    return {k: v[k] for k in FIELDS}


def construct(case, backend, module, session=None):
    dtype = getattr(module, case.get("source_dtype", case["dtype"]))
    raw = bytes.fromhex(case["raw_hex"])
    shape = tuple(case["shape"])
    req = case.get("requires_grad", False)
    if backend == "torch":
        if raw:
            x = module.frombuffer(bytearray(raw), dtype=dtype).clone().reshape(shape)
        else:
            x = module.empty(shape, dtype=dtype)
        if req:
            x.requires_grad_(True)
    else:
        x = session.from_bytes(raw, shape, dtype=dtype, requires_grad=req)
    created = [x]
    for t in case.get("transforms", []):
        op, args = t["op"], t["args"]
        if op == "transpose":
            x = x.transpose(*args)
        elif op == "permute":
            x = x.permute(*args)
        elif op == "as_strided":
            x = x.as_strided(*args)
        else:
            raise AssertionError(op)
        created.append(x)
    if "complex_product" in case:
        x = x * complex(*case["complex_product"])
        created.append(x)
    return x, created


def observe(x, backend, session=None):
    if backend == "torch":
        import torch
        raw = bytes(x.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
        store = x.untyped_storage()
        return dict(shape=list(x.shape), strides=list(x.stride()), dtype=str(x.dtype).split(".")[-1],
                    numel=x.numel(), requires_grad=x.requires_grad, is_leaf=x.is_leaf,
                    storage_offset_bytes=x.storage_offset() * x.element_size(), raw_hex=raw.hex(),
                    storage_id=int(store._cdata), storage_bytes=store.nbytes(),
                    is_conj=x.is_conj(), version=x._version)
    start = session.native._attempted
    m = x.metadata()
    raw = x.to_bytes()
    return dict(shape=list(m.shape), strides=list(m.strides), dtype=m.dtype.name, numel=m.numel,
                requires_grad=m.requires_grad, is_leaf=m.is_leaf,
                storage_offset_bytes=m.storage_offset_bytes, raw_hex=raw.hex(),
                storage_id=m.storage_id, storage_bytes=m.storage_bytes,
                version_id=m.version_id, version=m.version, incarnation=m.incarnation,
                wire_frames=[start + 1, session.native._attempted])


def stable(v):
    return {k: x for k, x in v.items() if k != "wire_frames"}


def release_all(created):
    seen = set()
    for t in reversed(created):
        if id(t) in seen:
            continue
        seen.add(id(t))
        if not t._released:
            t.release()


def probe(session, ht):
    p = session.from_bytes(struct.pack("<f", 3.0), (), dtype=ht.float32)
    assert p.to_bytes() == struct.pack("<f", 3.0)
    p.release()
    assert session.audit()
    return dict(value_hex=struct.pack("<f", 3.0).hex(), audit=True)


def run_case(case, backend, module, out, profile):
    result = dict(id=case["id"], category=case["category"], status="FAIL")
    session, created = None, []
    try:
        if backend == "native":
            session = module.TensorSession(profile["image"]["path"],
                       expected_sha256=profile["image"]["sha256"], trace_directory=out / "transport")
        x, created = construct(case, backend, module, session)
        result["input_before"] = observe(x, backend, session)
        y = x.conj_physical() if case["call"] == "method" else module.conj_physical(x)
        created.append(y)
        result["output"] = observe(y, backend, session)
        result["input_after"] = observe(x, backend, session)
        result["same_object"] = y is x
        result["same_storage"] = result["output"]["storage_id"] == result["input_before"]["storage_id"]
        assert stable(result["input_before"]) == stable(result["input_after"])
        z = module.conj_physical(y)
        created.append(z)
        result["second_output"] = observe(z, backend, session)
        result["second_same_object"] = z is y
        result["second_same_storage"] = result["second_output"]["storage_id"] == result["output"]["storage_id"]
        result["second_same_input_storage"] = result["second_output"]["storage_id"] == result["input_before"]["storage_id"]
        # Observe the pinned implementation's raw involution, including signaling NaNs.
        result["double_raw_identity"] = result["second_output"]["raw_hex"] == result["input_before"]["raw_hex"]
        if case["category"] == "identity":
            assert y is x and z is y and result["same_storage"] and result["second_same_storage"]
        else:
            assert y is not x and z is not y and not result["same_storage"] and not result["second_same_storage"]
            assert not result["second_same_input_storage"]
            if backend == "native":
                z.release()
                release_all([t for t in created if t is not y and t is not z])
            else:
                created = [y]
                del x, z
            result["after_input_release"] = observe(y, backend, session)
            assert stable(result["after_input_release"]) == stable(result["output"])
        result["status"] = "PASS"
    except BaseException as e:
        result["error"] = exception(e)
        if session is not None and not session.closed and created and not created[0]._released:
            try:
                current = x if "x" in locals() and not x._released else created[0]
                result["input_after_failure"] = observe(current, "native", session)
                result["input_preserved_after_failure"] = stable(result["input_before"]) == stable(result["input_after_failure"])
            except BaseException as extra:
                result["failure_observation_error"] = exception(extra)
    finally:
        if session is not None:
            try:
                if not session.closed:
                    release_all(created)
                    result["post_probe"] = probe(session, module)
                    session.close()
            except BaseException as e:
                result["cleanup_error"] = exception(e)
                result["status"] = "FAIL"
                session.native._abort()
            tp = out / "transport/transport.json"
            if tp.exists():
                tr = json.loads(tp.read_text())
                result["transport"] = tr
                if not (tr["clean_eof"] and tr["exit_code"] == 0 and tr["process_stopped"]
                        and tr["attempted_frames"] == tr["completed_frames"]
                        and tr["stderr"]["bytes"] == 0 and tr["stdout_after_responses"]["bytes"] == 0):
                    result["status"] = "FAIL"
            else:
                result["transport_missing"] = True
                result["status"] = "FAIL"
    dump(out / "case.json", result)
    return result


def run_control(case, ht, out, profile):
    result = dict(id=case["id"], expected_status=case["expected_status"], status="FAIL")
    session, created = None, []
    try:
        session = ht.TensorSession(profile["image"]["path"],
                     expected_sha256=profile["image"]["sha256"], trace_directory=out / "transport")
        x, created = construct(case, "native", ht, session)
        before = observe(x, "native", session)
        result["input_before"] = before
        label, status = case["label"], 0
        old_handle = x._handle
        if label == "expired-handle":
            x.release()
        result["command_frame_first"] = session.native._attempted + 1
        try:
            if label == "oversized":
                y = x.conj_physical(); created.append(y)
            elif label == "old-neg":
                y = -x; created.append(y)
            elif label == "old-clone":
                y = x.clone(); created.append(y)
            elif label == "old-unsqueeze":
                y = x.unsqueeze(0); created.append(y)
            elif label == "old-requires":
                session.native.command(90, x._handle, 1)
            elif label == "reserved":
                session.native.command(3, KIND, x._handle, 1)
            elif label == "expired-handle":
                session.native.command(3, KIND, old_handle)
            elif label == "same-frame-double":
                rows = session.native.request([(3, KIND, x._handle),
                       (3, KIND, ht.reference(1)), (41, ht.reference(1))])
                assert rows[2].value == 1 and not rows[2].payload
                y = session._wrap(rows[1]); created.append(y)
                result["output"] = observe(y, "native", session)
                assert result["output"]["raw_hex"] == before["raw_hex"]
                assert result["output"]["storage_id"] != before["storage_id"]
                x.release()
                result["after_input_release"] = observe(y, "native", session)
                assert stable(result["output"]) == stable(result["after_input_release"])
            else:
                raise AssertionError(label)
        except ht.NativeError as e:
            status = e.status
            result["native_error"] = dict(type=type(e).__name__, message=str(e), status=e.status)
        result["command_frame_last"] = session.native._attempted
        result["observed_status"] = status
        if not x._released:
            result["input_after"] = observe(x, "native", session)
            assert stable(before) == stable(result["input_after"])
        assert status == case["expected_status"], (status, case["expected_status"])
        result["status"] = "PASS"
    except BaseException as e:
        result["error"] = exception(e)
    finally:
        if session is not None:
            try:
                if not session.closed:
                    release_all(created)
                    result["post_probe"] = probe(session, ht)
                    session.close()
            except BaseException as e:
                result["cleanup_error"] = exception(e)
                result["status"] = "FAIL"
                session.native._abort()
            tp = out / "transport/transport.json"
            if tp.exists():
                tr = json.loads(tp.read_text()); result["transport"] = tr
                if not (tr["clean_eof"] and tr["exit_code"] == 0 and tr["process_stopped"]
                        and tr["attempted_frames"] == tr["completed_frames"]
                        and tr["stderr"]["bytes"] == 0 and tr["stdout_after_responses"]["bytes"] == 0):
                    result["status"] = "FAIL"
            else:
                result["transport_missing"] = True
                result["status"] = "FAIL"
    dump(out / "case.json", result)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["native"], required=True)
    ap.add_argument("--fixture", type=Path, required=True)
    ap.add_argument("--policy", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--bindings", type=Path)
    ap.add_argument("--profile", type=Path)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    paths = [Path(__file__), a.fixture, a.policy]
    assert pin(a.fixture)["sha256"] == EXPECTED_FIXTURE
    assert pin(a.policy)["sha256"] == EXPECTED_POLICY
    fixture = json.loads(a.fixture.read_text())
    assert len(fixture["cases"]) == 64 and len(fixture["native_controls"]) == 16
    profile, lock = None, None
    if a.backend == "torch":
        lock = open("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock", "a+b")
        fcntl.flock(lock, fcntl.LOCK_EX)
        import torch as module
        assert module.__version__ == TORCH["version"] and module.version.git_version == TORCH["git"]
        paths.extend([Path(sys.executable), Path(module.__file__), Path(module._C.__file__)])
        for key, path in zip(["interpreter", "module", "extension"], paths[-3:]):
            assert pin(path)["sha256"] == TORCH[key], (key, pin(path))
        oracle = dict(torch_version=module.__version__, torch_git=module.version.git_version,
                      lock_path=lock.name, lock_identity=pin(lock.name),
                      complete_installed_distribution_qualification=False)
    else:
        assert a.bindings and a.profile
        paths.extend(sorted((a.bindings / "heptatorch").glob("*.py")))
        paths.append(a.profile)
        profile = json.loads(a.profile.read_text())
        paths.extend([Path(profile["image"]["path"]), Path(profile["source"]["path"])])
        assert pin(profile["image"]["path"])["sha256"] == profile["image"]["sha256"]
        assert pin(profile["source"]["path"])["sha256"] == profile["source"]["sha256"]
        sys.path.insert(0, str(a.bindings))
        import heptatorch as module
        oracle = None
    before = [pin(p) for p in paths]
    dump(a.output / "inputs-before.json", before)
    dump(a.output / "request.json", dict(argv=sys.argv, backend=a.backend,
         profile=profile, oracle=oracle, fixture_count=64, native_control_count=16,
         source33_qualified=False, original35_qualified=False, default_changed=False))
    observations = []
    for c in fixture["cases"]:
        out = a.output / c["id"]; out.mkdir()
        observations.append(run_case(c, a.backend, module, out, profile))
    controls = []
    if a.backend == "native":
        for c in fixture["native_controls"]:
            out = a.output / c["id"]; out.mkdir()
            controls.append(run_control(c, module, out, profile))
    after = [pin(p) for p in paths]
    dump(a.output / "inputs-after.json", after)
    assert before == after
    if lock is not None:
        fcntl.flock(lock, fcntl.LOCK_UN); lock.close()
    failures = [x["id"] for x in observations + controls if x["status"] != "PASS"]
    report = dict(schema="heptatorch.complex-conj-physical.finite-capture.v1",
                  status="PASS" if not failures else "FAIL_FINITE_TESTS", backend=a.backend,
                  fixture_sha256=EXPECTED_FIXTURE, policy_sha256=EXPECTED_POLICY,
                  cases=len(observations), cases_passed=sum(x["status"] == "PASS" for x in observations),
                  controls=len(controls), controls_passed=sum(x["status"] == "PASS" for x in controls),
                  failures=failures, observations=observations, native_controls=controls,
                  inputs_stable=True, profile=profile, oracle=oracle,
                  elapsed_seconds=time.monotonic() - started,
                  source33_qualified=False, original35_qualified=False, default_changed=False)
    dump(a.output / "report.json", report)
    print(json.dumps({k: v for k, v in report.items() if k not in ("observations", "native_controls")}, sort_keys=True))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
