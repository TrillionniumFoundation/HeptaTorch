"""Run fixed public SGD trajectories in independent Torch and native processes."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import platform
import struct
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
RATES = [0.0, -0.0, 0.125, 0.1, 1e-3, 0.1234567890123456, 1e-100, 1e100]
LAYOUTS = ["scalar", "vector", "matrix", "rank3", "rank4", "transpose", "offset", "stride2", "empty"]


def plan():
    rows = [dict(name=f"trajectory-{layout}-{index}", kind="trajectory", layout=layout, lr=rate)
            for layout in LAYOUTS for index, rate in enumerate(RATES)]
    return rows + [dict(name=name, kind=name) for name in (
        "mixed_groups", "mixed_single_group", "state_roundtrip", "add_group", "closure",
        "training", "missing_gradient", "disabled_leaf", "zero_modes", "invalid_group")]


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def reference_identity(torch):
    lock_path = ROOT / "compatibility/pytorch-oracle-lock.json"
    lock = json.loads(lock_path.read_text())["oracle"]
    need(torch.__version__ == lock["version"] and torch.version.git_version == lock["git_commit"],
         "fixed wheel version and build commit")
    need(list(sys.version_info[:2]) == lock["python"]["version"] and
         sys.platform == lock["platform"]["sys_platform"] and
         platform.machine() == lock["platform"]["machine"], "fixed oracle platform")
    root = Path(torch.__file__).resolve().parent
    metadata = root.parent / ("torch-" + torch.__version__ + ".dist-info") / "METADATA"
    need(pin(metadata.read_bytes())["sha256"] == lock["wheel"]["metadata_sha256"],
         "fixed official wheel metadata")
    paths = [Path(sys.executable).resolve(), metadata, Path(torch._C.__file__).resolve()]
    paths += [root / name for name in ("__init__.py", "version.py", "optim/sgd.py", "optim/optimizer.py")]
    paths += sorted((root / "lib").glob("*.so*"))
    files = {str(path): pin(path.read_bytes()) for path in paths if path.is_file()}
    mapped = sorted({line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines()
                     if len(line.split()) >= 6 and str(root) in line.split()[-1]})
    need(str(Path(torch._C.__file__).resolve()) in mapped and
         any(path.endswith("libtorch_cpu.so") for path in mapped), "actual loaded Torch native libraries")
    return dict(oracle_lock=pin(lock_path.read_bytes()), build_commit=torch.version.git_version,
                files=files, mapped_torch_files=mapped)


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def need(value, message):
    if not value:
        raise AssertionError(message)


def reshape(values, shape):
    if not shape:
        return values[0]
    if len(shape) == 1:
        return values
    stride = math.prod(shape[1:])
    return [reshape(values[i * stride:(i + 1) * stride], shape[1:]) for i in range(shape[0])]


class Backend:
    def __init__(self, module, session=None):
        self.module, self.session = module, session

    def tensor(self, values, shape=None, dtype="float64", requires_grad=False):
        if shape is not None:
            values = reshape(values, shape)
        create = self.module.tensor if self.session is None else self.session.tensor
        return create(values, dtype=getattr(self.module, dtype), requires_grad=requires_grad)

    def optimizer(self, *args, **kwargs):
        if self.session is None:
            kwargs.update(foreach=False, fused=False)
        return self.module.optim.SGD(*args, **kwargs)

    def raw(self, tensor):
        if self.session is not None:
            return tensor.to_bytes().hex()
        return tensor.detach().contiguous().numpy().tobytes().hex()

    def version(self, tensor):
        return tensor._version if self.session is None else tensor.metadata().version

    def storage(self, tensor):
        return tensor.untyped_storage().data_ptr() if self.session is None else tensor.metadata().storage_id

    def observe(self, tensor, initial):
        gradient = tensor.grad
        return dict(data=self.raw(tensor), shape=list(tensor.shape), strides=list(tensor.stride()),
                    storage_offset=tensor.storage_offset(), requires_grad=tensor.requires_grad,
                    is_leaf=tensor.is_leaf, version_delta=self.version(tensor) - initial[0],
                    storage_preserved=self.storage(tensor) == initial[1],
                    gradient=None if gradient is None else self.raw(gradient))

    def parameter(self, layout):
        shapes = dict(scalar=(), vector=(7,), matrix=(4, 8), rank3=(2, 3, 4), rank4=(1, 2, 3, 4), empty=(0,))
        values = lambda n: [(i - 4) * .137 + 1 / 17 for i in range(n)]
        if layout in shapes:
            shape = shapes[layout]
            return self.tensor(values(math.prod(shape)), shape, requires_grad=True)
        if layout == "transpose":
            value = self.tensor(values(12), (3, 4)).transpose(0, 1)
        elif layout == "offset":
            value = self.tensor(values(12)).narrow(0, 2, 7)
        elif layout == "stride2":
            value = self.tensor(values(16)).as_strided((7,), (2,), 1)
        else:
            raise AssertionError(layout)
        return value.requires_grad_(True)

    def gradient(self, tensor, index=0):
        shape = tuple(tensor.shape)
        values = [((i + index) % 5 - 2) * .171 + 1 / 11 for i in range(math.prod(shape))]
        dtype = "float64" if tensor.dtype == self.module.float64 else "float32"
        return self.tensor(values, shape, dtype=dtype)


def exercise(b, case):
    kind = case["kind"]
    if kind == "trajectory":
        x = b.parameter(case["layout"])
        x.grad = b.gradient(x)
        initial = b.version(x), b.storage(x)
        optimizer = b.optimizer([x], lr=case["lr"])
        observations = [b.observe(x, initial)]
        for index in range(3):
            if index:
                x.grad = b.gradient(x, index)
            need(optimizer.step() is None, "ordinary step result")
            observations.append(b.observe(x, initial))
        need(optimizer.state == {}, "plain SGD has no per-parameter state")
        return observations
    if kind in ("mixed_groups", "mixed_single_group", "state_roundtrip", "add_group"):
        x = b.tensor([.5, -.25, .125], dtype="float32", requires_grad=True)
        y = b.tensor([1 / 17, .137, -.171], requires_grad=True)
        x.grad, y.grad = b.gradient(x), b.gradient(y)
        initials = [(b.version(t), b.storage(t)) for t in (x, y)]
        if kind == "mixed_single_group":
            optimizer = b.optimizer([x, y], lr=.125)
        elif kind == "add_group":
            optimizer = b.optimizer([x], lr=.125)
            optimizer.add_param_group(dict(params=[y], lr=.1))
        else:
            optimizer = b.optimizer([dict(params=[x], lr=.125), dict(params=[y], lr=.1)])
        observations = []
        for index in range(3):
            if kind == "state_roundtrip" and index == 1:
                saved = optimizer.state_dict()
                optimizer.param_groups[0]["lr"], optimizer.param_groups[1]["lr"] = .5, .75
                optimizer.load_state_dict(saved)
                need(optimizer.param_groups[0]["params"][0] is x and optimizer.param_groups[1]["params"][0] is y,
                     "state restore preserves parameters")
            if kind == "mixed_groups" and index == 1:
                optimizer.param_groups[1]["lr"] = 1e-3
            optimizer.step()
            observations.append([b.observe(t, initial) for t, initial in zip((x, y), initials)])
        return observations
    x = b.tensor([.75, -.5, .125], requires_grad=True)
    initial = b.version(x), b.storage(x)
    optimizer = b.optimizer([x], lr=.1)
    if kind == "missing_gradient":
        optimizer.step()
        first = b.observe(x, initial)
        x.grad = b.gradient(x)
        optimizer.step()
        optimizer.zero_grad()
        optimizer.step()
        return [first, b.observe(x, initial)]
    if kind == "disabled_leaf":
        x.grad = b.gradient(x)
        x.requires_grad_(False)
        optimizer.step()
        return b.observe(x, initial)
    if kind == "zero_modes":
        x.grad = b.gradient(x)
        held = x.grad
        optimizer.zero_grad(set_to_none=False)
        optimizer.step()
        first = b.observe(x, initial)
        optimizer.zero_grad(set_to_none=True)
        optimizer.step()
        optimizer.zero_grad(set_to_none=False)
        return dict(before_none=first, after_none=b.observe(x, initial), held=b.raw(held))
    if kind in ("closure", "training"):
        observations, calls = [], []
        def closure():
            optimizer.zero_grad()
            loss = (x * x).sum()
            loss.backward()
            calls.append(loss)
            return loss
        for index in range(3):
            if kind == "closure":
                result = optimizer.step(closure)
                need(result is calls[-1] and len(calls) == index + 1, "one closure and original loss")
            else:
                result = closure()
                optimizer.step()
            observations.append(dict(loss=b.raw(result), parameter=b.observe(x, initial)))
        return observations
    if kind == "invalid_group":
        y = b.tensor([1.], dtype="float32", requires_grad=True)
        x.grad, y.grad = b.gradient(x), b.gradient(y)
        optimizer = b.optimizer([dict(params=[x], lr=.1), dict(params=[y], lr=.125)])
        if b.session is not None:
            before = [b.raw(x), b.raw(y), b.version(x), b.version(y)]
            optimizer.param_groups[1]["lr"] = -1.
            try:
                optimizer.step()
            except ValueError:
                pass
            else:
                raise AssertionError("negative live group rate accepted")
            need(before == [b.raw(x), b.raw(y), b.version(x), b.version(y)], "invalid later group changed parameters")
            optimizer.param_groups[1]["lr"] = .125
        optimizer.step()
        return [b.raw(x), b.raw(y)]
    raise AssertionError(kind)


def check_trace(directory, native):
    terminal = json.loads((directory / "transport.json").read_text())
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
         and not terminal["cleanup_errors"], "clean native exit")
    need(terminal["binary_before"] == terminal["binary_after"] == native, "unchanged native image")
    events = [json.loads(line) for line in (directory / "frames.jsonl").read_text().splitlines()]
    for name, magic, key in (("requests.frames.bin", b"HTOWNR01", "request"),
                             ("responses.frames.bin", b"HTOWNS01", "response")):
        raw, offset = (directory / name).read_bytes(), 0
        for number, event in enumerate(events, 1):
            need(raw[offset:offset + 8] == magic, "recorded frame magic")
            size, = struct.unpack_from("<Q", raw, offset + 8)
            end = offset + 16 + size
            need(end <= len(raw) and event["frame"] == number and pin(raw[offset:end]) == event[key],
                 "complete recorded frame")
            offset = end
        need(offset == len(raw), "no trailing unrecorded bytes")
    need(len(events) == terminal["completed_frames"], "complete frame count")
    return len(events)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode", choices=("reference", "native"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--expected-sha256")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    cases, source = plan(), pin(Path(__file__).read_bytes())
    save(args.output / "plan.json", cases)
    if args.mode == "reference":
        import torch
        need(torch.__version__.split("+")[0] == "2.15.0", "pinned Torch version")
        torch.set_num_threads(1)
        identity = reference_identity(torch)
        rows = [dict(name=case["name"], observation=exercise(Backend(torch), case)) for case in cases]
        need(reference_identity(torch) == identity, "reference executable and libraries unchanged")
        save(args.output / "reference.json", dict(schema="heptatorch.public-sgd-f64.reference.v1",
             torch=torch.__version__, interpreter=sys.version, source=source, plan=cases, cases=rows,
             cpu_capability=torch.backends.cpu.get_cpu_capability(), runtime_identity=identity))
        print(json.dumps(dict(status="PASS", reference_cases=len(rows))))
        return
    need(args.binary and args.expected_sha256 and args.reference, "image SHA and independent reference required")
    reference = json.loads(args.reference.read_text())
    need(reference["source"] == source and reference["plan"] == cases and len(reference["cases"]) == len(cases),
         "entire fixed reference matches plan")
    native = pin(args.binary.read_bytes())
    need(native["sha256"] == args.expected_sha256, "selected native image")
    sys.path.insert(0, str(ROOT / "bindings/python"))
    import heptatorch as ht
    source_paths = sorted((ROOT / "bindings/python/heptatorch").glob("*.py"))
    bindings = {path.name: pin(path.read_bytes()) for path in source_paths}
    results = []
    for case, expected in zip(cases, reference["cases"]):
        row = dict(name=case["name"], status="FAIL")
        try:
            need(expected["name"] == case["name"], "reference ordering")
            with ht.TensorSession(args.binary, expected_sha256=args.expected_sha256,
                                  trace_directory=args.output / case["name"]) as session:
                actual = exercise(Backend(ht, session), case)
                row["observation"] = actual
                need(actual == expected["observation"], "exact native/reference values and behavior")
                need(session.audit(), "native ownership audit")
            row["frames"] = check_trace(args.output / case["name"], native)
            row["status"] = "PASS"
        except BaseException:
            row["error"] = traceback.format_exc()
        save(args.output / (case["name"] + ".json"), row)
        results.append(row)
        print(json.dumps({k: v for k, v in row.items() if k != "observation"}), flush=True)
    unchanged = bindings == {path.name: pin(path.read_bytes()) for path in source_paths}
    result = dict(schema="heptatorch.public-sgd-f64.native.v1",
                  status="PASS" if unchanged and all(row["status"] == "PASS" for row in results) else "FAIL",
                  source=source, bindings=bindings, bindings_unchanged=unchanged, native=native,
                  reference=pin(args.reference.read_bytes()), passed=sum(r["status"] == "PASS" for r in results),
                  total=len(cases), frames=sum(r.get("frames", 0) for r in results), cases=results,
                  tensor_arithmetic="HIA native commands", full_optimizer_contract_qualified=False)
    save(args.output / "report.json", result)
    need(result["status"] == "PASS", "complete F64 SGD differential")


if __name__ == "__main__":
    main()
