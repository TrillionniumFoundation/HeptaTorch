"""Capture frozen complex Tensor/Python-scalar behavior independently on Torch and HIA."""
import argparse
import fcntl
import hashlib
import json
import math
import operator
import struct
import os
from pathlib import Path
import stat
import sys
import time
import traceback

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def physical(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and not path.is_symlink()
    return [s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink]

def read(path):
    before = physical(path)
    data = path.read_bytes()
    assert physical(path) == before
    return data, dict(**pin(data), physical=before)

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())

def metadata_native(value):
    m = value.metadata()
    data = value.to_bytes()
    return dict(shape=list(m.shape), strides=list(m.strides), numel=m.numel,
                dtype=m.dtype.name, requires_grad=m.requires_grad, is_leaf=m.is_leaf,
                storage_offset=m.storage_offset_bytes // m.dtype.itemsize,
                storage_bytes=m.storage_bytes, version=m.version,
                words=data.hex(), raw=pin(data))

def metadata_torch(value, torch):
    data = bytes(value.detach().reshape(-1).contiguous().view(torch.uint8).tolist())
    return dict(shape=list(value.shape), strides=list(value.stride()), numel=value.numel(),
                dtype=str(value.dtype).removeprefix("torch."),
                requires_grad=value.requires_grad, is_leaf=value.is_leaf,
                storage_offset=value.storage_offset(),
                storage_bytes=value.untyped_storage().nbytes(), version=value._version,
                words=data.hex(), raw=pin(data))

def scalar_value(spec):
    scalar = spec["scalar"]
    if scalar["kind"] == "int":
        return int(scalar["decimal"])
    if scalar["kind"] == "bool":
        return scalar["value"]
    if scalar["kind"] == "float":
        return struct.unpack("<d", bytes.fromhex(scalar["word"]))[0]
    assert scalar["kind"] == "complex"
    return complex(struct.unpack("<d", bytes.fromhex(scalar["real"]))[0],
                   struct.unpack("<d", bytes.fromhex(scalar["imag"]))[0])

def operation(spec, tensor):
    scalar = scalar_value(spec)
    fn = {"add": operator.add, "sub": operator.sub,
          "mul": operator.mul, "div": operator.truediv}[spec["operation"]]
    return fn(scalar, tensor) if spec["reverse"] else fn(tensor, scalar)

def torch_input(spec, torch):
    dtype = getattr(torch, spec["dtype"])
    raw = bytes.fromhex(spec["words"])
    if not raw:
        return torch.empty(tuple(spec["shape"]), dtype=dtype)
    return torch.frombuffer(bytearray(raw), dtype=dtype).clone().reshape(tuple(spec["shape"]))

def acquire_reference_lock():
    path = Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock")
    fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    st = os.fstat(fd)
    assert stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and stat.S_IMODE(st.st_mode) == 0o600
    deadline = time.monotonic() + 60
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd, dict(path=str(path), dev=st.st_dev, inode=st.st_ino)
        except BlockingIOError:
            if time.monotonic() >= deadline:
                os.close(fd)
                raise TimeoutError("finite reference lock remained occupied")
            time.sleep(0.1)

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--backend", choices=("torch", "native"), required=True)
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--binding-kind", choices=("baseline", "candidate"))
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    source = Path(__file__).resolve()
    config_bytes = read(a.config)[0]
    config = json.loads(config_bytes)
    assert pin(read(source)[0]) == config["worker"]
    fixture_path = Path(config["fixture_path"])
    fixture_bytes = read(fixture_path)[0]
    assert pin(fixture_bytes) == config["fixture"]
    fixture = json.loads(fixture_bytes)
    assert len(fixture["cases"]) == 576
    assert len({c["id"] for c in fixture["cases"]}) == 576
    out = a.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    paths = [source, a.config, fixture_path, Path(sys.executable).resolve()]
    torch = ht = profile = None
    lock_fd = None
    try:
        if a.backend == "torch":
            assert a.binding_kind is None
            ref = config["reference"]
            assert pin(read(paths[-1])[0]) == ref["interpreter"]
            lock_fd, lock = acquire_reference_lock()
            save(out / "oracle-lock.json", enc(lock))
            import torch
            assert torch.__version__ == ref["torch_version"]
            assert torch.version.git_version == ref["torch_git_version"]
            torch.set_num_threads(1)
            assert torch.get_default_dtype() is torch.float32
            ti, tc = Path(torch.__file__).resolve(), Path(torch._C.__file__).resolve()
            assert pin(read(ti)[0])["sha256"] == ref["torch_init_sha256"]
            assert pin(read(tc)[0])["sha256"] == ref["torch_C_sha256"]
            paths.extend([ti, tc])
        else:
            assert sys.flags.no_site and a.binding_kind is not None
            def forbid(event, args):
                if event == "import" and (args[0] == "torch" or args[0].startswith("torch.")):
                    raise RuntimeError("Torch is forbidden in the native worker")
            sys.addaudithook(forbid)
            profile = config["bindings"][a.binding_kind]
            bindings = Path(profile["root"])
            for name, expected in profile["files"].items():
                p = bindings / "heptatorch" / name
                assert pin(read(p)[0]) == expected
                paths.append(p)
            assert len(profile["files"]) == 10
            image = Path(config["image"]["path"])
            assert pin(read(image)[0]) == {k: config["image"][k] for k in ("bytes", "sha256")}
            paths.append(image)
            sys.path.insert(0, str(bindings))
            import heptatorch as ht
            assert Path(ht.__file__).resolve() == bindings / "heptatorch/__init__.py"
        before = {str(p): read(p)[1] for p in paths}
        save(out / "inputs-before.json", enc(before))
        for name, p in (("run.py", source), ("config.json", a.config), ("fixture.json", fixture_path)):
            save(out / "executed-source" / name, read(p)[0])
        if profile is not None:
            for name in profile["files"]:
                save(out / "executed-source/bindings" / name,
                     read(bindings / "heptatorch" / name)[0])
        start = time.monotonic()
        observations, terminals = [], []
        for spec in fixture["cases"]:
            directory = out / "cases" / spec["id"]
            row = dict(id=spec["id"], status="OK")
            if torch is not None:
                base = torch_input(spec, torch)
                row["input_before"] = metadata_torch(base, torch)
                try:
                    value = operation(spec, base)
                    row["metadata"] = metadata_torch(value, torch)
                    del value
                except Exception as error:
                    row.update(status="ERROR", exception=type(error).__name__,
                               message=str(error), traceback=traceback.format_exc())
                row["input_after"] = metadata_torch(base, torch)
                assert row["input_before"] == row["input_after"]
                del base
            else:
                with ht.TensorSession(image, expected_sha256=config["image"]["sha256"],
                                      trace_directory=directory) as session:
                    value = None
                    base = session.from_bytes(bytes.fromhex(spec["words"]), tuple(spec["shape"]),
                                              dtype=getattr(ht, spec["dtype"]))
                    row["input_before"] = metadata_native(base)
                    try:
                        value = operation(spec, base)
                        row["metadata"] = metadata_native(value)
                    except Exception as error:
                        row.update(status="ERROR", exception=type(error).__name__,
                                   message=str(error), traceback=traceback.format_exc())
                        if hasattr(error, "status"):
                            row["native_error_status"] = error.status
                    finally:
                        row["input_after"] = metadata_native(base)
                        assert row["input_before"] == row["input_after"]
                        base.release()
                        row["input_released"] = True
                        if value is not None:
                            row["result_after_input_release"] = metadata_native(value)
                            assert row["result_after_input_release"] == row["metadata"]
                            value.release()
                        assert session.audit()
                        row["released_and_audited"] = True
                transport = json.loads(read(directory / "transport.json")[0])
                assert transport["exit_code"] == 0 and transport["clean_eof"]
                assert transport["process_stopped"] and not transport["cleanup_errors"]
                assert transport["error"] is None and not transport["automatic_request_retry"]
                assert transport["attempted_frames"] == transport["completed_frames"]
                assert transport["binary_before"] == transport["binary_after"] == {
                    k: config["image"][k] for k in ("bytes", "sha256")}
                assert read(directory / "stderr.bin")[0] == b""
                assert read(directory / "stdout-after-responses.bin")[0] == b""
                row["terminal"] = dict(exit_code=0, clean_eof=True, process_stopped=True,
                                       frames=transport["completed_frames"])
                terminals.append(dict(id=spec["id"], **row["terminal"]))
            observations.append(row)
            save(directory / "observation.json", enc(row))
        after = {str(p): read(p)[1] for p in paths}
        save(out / "inputs-after.json", enc(after))
        assert before == after
        save(out / "cases-result.json", enc(observations))
        save(out / "terminals.json", enc(terminals))
        report = dict(schema="heptatorch.complex-python-scalar.capture.v1",
                      status="PASS_COMPLETE_CAPTURE", comparison_performed=False,
                      backend=a.backend, binding_kind=a.binding_kind,
                      cases=len(observations), observed_ok=sum(r["status"] == "OK" for r in observations),
                      observed_error=sum(r["status"] == "ERROR" for r in observations),
                      frames=sum(r["frames"] for r in terminals), native_sessions=len(terminals),
                      inputs_unchanged=True, fixture=pin(fixture_bytes), worker=pin(read(source)[0]),
                      config=pin(config_bytes), native_executed=ht is not None,
                      torch_executed=torch is not None, default_promoted=False,
                      full_rewrite_complete=False, elapsed_seconds=time.monotonic() - start)
        save(out / "report.json", enc(report))
        print(json.dumps(report, sort_keys=True), flush=True)
        return 0
    finally:
        if lock_fd is not None:
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
            os.close(lock_fd)

if __name__ == "__main__":
    raise SystemExit(main())
