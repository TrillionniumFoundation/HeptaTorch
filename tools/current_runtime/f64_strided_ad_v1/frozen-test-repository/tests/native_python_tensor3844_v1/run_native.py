"""Complete actual native exercise of the public Tensor object interface."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bindings/python"))
import heptatorch as ht

NATIVE = dict(bytes=13398016, sha256="918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def refuses(kind, operation, status=None):
    try:
        operation()
    except kind as error:
        if status is not None:
            need(error.status == status, "exact native refusal status")
        return
    raise ValueError("required refusal was not raised")


def factory(session):
    x = session.tensor([[1., 2., 3.], [4., 5., 6.]])
    m = x.metadata()
    need(m.shape == (2, 3) and m.strides == (3, 1) and m.dtype is ht.float32
         and m.numel == 6 and m.storage_bytes == 24 and m.version == 0
         and m.is_leaf and not m.requires_grad, "real factory metadata")
    need(x.tolist() == [[1., 2., 3.], [4., 5., 6.]], "logical values")
    need(x.size(-1) == 3 and x.stride(-2) == 3 and x.storage_offset() == 0,
         "actual shape, stride and offset")
    need(x.grad is None, "no gradient before backward")


def f64_raw(session):
    words = [0x8000000000000000, 1, 0x3ff4000000000000, 0x7ff8123456789abc]
    raw = struct.pack("<4Q", *words)
    x = session.from_bytes(raw, (2, 2), dtype=ht.float64)
    need(x.dtype is ht.float64 and x.to_bytes() == raw and x.shape == (2, 2),
         "all F64 payload bits including signed zero, subnormal and NaN")
    scalar = session.tensor(1.25, dtype=ht.float64)
    need(scalar.item() == 1.25 and scalar.shape == (), "actual F64 scalar")


def integral(session):
    values = [-(1 << 63), (1 << 53) + 1, (1 << 63) - 1]
    x = session.tensor(values)
    need(x.dtype is ht.int64 and x.tolist() == values, "full signed64 values")
    b = session.tensor([[False, True], [True, False]])
    need(b.dtype is ht.bool and b.tolist() == [[False, True], [True, False]],
         "native bool factory")
    need(session.tensor(7).item() == 7, "scalar integer inference")


def empty_scalar(session):
    x = session.tensor([[], []])
    need(x.shape == (2, 0) and x.numel() == 0 and x.tolist() == [[], []],
         "rectangular empty tensor")
    z = session.zeros((2, 0, 3))
    need(z.shape == (2, 0, 3) and z.tolist() == [[], []], "native empty fill")
    scalar = session.tensor(3.25)
    need(scalar.shape == () and scalar.item() == 3.25, "scalar value")
    refuses(TypeError, lambda: len(scalar))
    refuses(ValueError, lambda: x.item())


def scalar_graph(session):
    x = session.tensor([2., 3.], requires_grad=True)
    loss = (2 * x + 1).sum()
    need(loss.item() == 12., "native scalar/tensor composition")
    loss.backward()
    need(x.grad.tolist() == [2., 2.], "scalar temporary Saved lifetime")
    need((10 - x).tolist() == [8., 7.] and (6 / x).tolist() == [3., 2.],
         "reverse scalar subtraction and division")


def retained_backward(session):
    x = session.tensor([2., 3.], requires_grad=True)
    loss = (x * x).sum()
    loss.backward(retain_graph=True)
    loss.backward()
    grad = x.grad
    need(grad.tolist() == [8., 12.], "real gradient accumulation")
    before = grad.to_bytes()
    refuses(ht.NativeError, lambda: loss.backward(), 10)
    need(grad.to_bytes() == before, "released-Saved refusal preserves all gradients")


def seeded_backward(session):
    x = session.tensor([2., 3.], requires_grad=True)
    (x * x).backward(session.tensor([1., 2.]))
    need(x.grad.tolist() == [4., 12.], "explicit native cotangent")
    x.zero_grad()
    need(x.grad is None, "native gradient None")
    (x + x).backward(session.ones((2,)))
    need(x.grad.tolist() == [2., 2.], "new gradient after clearing")


def gradient_binding(session):
    x = session.tensor([1., 2.], requires_grad=True)
    supplied = session.tensor([9., 10.])
    x.grad = supplied
    observed = x.grad
    need(observed.tolist() == [9., 10.]
         and observed.metadata().storage_id == supplied.metadata().storage_id,
         "actual gradient storage binding")
    x.grad = None
    need(x.grad is None and observed.tolist() == [9., 10.],
         "public gradient survives clearing its leaf binding")


def matrix_backward(session):
    x = session.tensor([[1., 2., 3.], [4., 5., 6.]], requires_grad=True)
    w = session.tensor([[1., 2.], [3., 4.], [5., 6.]], requires_grad=True)
    y = x @ w
    need(y.tolist() == [[22., 28.], [49., 64.]], "native matrix product")
    y.sum().backward()
    need(x.grad.tolist() == [[3., 7., 11.], [3., 7., 11.]]
         and w.grad.tolist() == [[5., 5.], [7., 7.], [9., 9.]],
         "both real matrix gradients")


def f64_binary(session):
    x = session.tensor([[1., 2.], [3., 4.]], dtype=ht.float64)
    y = session.tensor([0.5, 1.], dtype=ht.float64)
    need((x + y).tolist() == [[1.5, 3.], [3.5, 5.]], "F64 broadcast")
    need((x * 2).tolist() == [[2., 4.], [6., 8.]], "F64 scalar construction and graph")


def f64_matrix(session):
    x = session.tensor([[1., 2.], [3., 4.]], dtype=ht.float64, requires_grad=True)
    w = session.tensor([[2.], [1.]], dtype=ht.float64)
    y = x @ w
    need(y.tolist() == [[4.], [10.]], "F64 forward")
    y.backward(session.ones((2, 1), dtype=ht.float64))
    need(x.grad.tolist() == [[2., 1.], [2., 1.]], "F64 native leaf gradient")


def views(session):
    x = session.tensor([[1., 2., 3.], [4., 5., 6.]], requires_grad=True)
    transposed = x.transpose(0, 1)
    a, b = x.metadata(), transposed.metadata()
    need(b.shape == (3, 2) and b.strides == (1, 3)
         and a.storage_id == b.storage_id and a.version_id == b.version_id,
         "native alias geometry and shared Version")
    need(transposed.tolist() == [[1., 4.], [2., 5.], [3., 6.]], "strided logical read")
    clone = transposed.clone()
    need(clone.tolist() == transposed.tolist() and clone.metadata().storage_id != b.storage_id,
         "independent cloned storage")
    detached = transposed.detach()
    need(not detached.requires_grad and detached.metadata().storage_id == b.storage_id,
         "real detached alias")
    need(x.view(6).tolist() == [1., 2., 3., 4., 5., 6.], "native contiguous view")
    before = x.to_bytes()
    refuses(ht.NativeError, lambda: transposed.view(6))
    need(x.to_bytes() == before, "failed native view leaves original bytes")


def reductions(session):
    x = session.tensor([[1., 2., 3.], [4., 5., 6.]])
    need(x.sum(-1, True).tolist() == [[6.], [15.]], "negative-axis sum")
    need(x.mean(0).tolist() == [2.5, 3.5, 4.5], "axis mean")
    need(x.sum(keepdim=True).tolist() == [[21.]] and x.mean().item() == 3.5,
         "full reductions and keepdim")


def unary(session):
    x = session.tensor([-1., 0., 1.], requires_grad=True)
    y = x.relu()
    need(y.tolist() == [0., 0., 1.], "native ReLU")
    y.backward(session.ones((3,)))
    need(x.grad.tolist() == [0., 0., 1.], "native ReLU derivative")
    need(session.tensor([1., 4., 9.]).sqrt().tolist() == [1., 2., 3.], "native sqrt")
    z = session.tensor(0.)
    need(z.exp().item() == 1. and z.exp().log().item() == 0., "native exp and log")


def modules(session):
    x = session.tensor([[1., 2.], [3., 4.]])
    w = session.tensor([[1., 2.]], requires_grad=True)
    bias = session.tensor([0.5], requires_grad=True)
    y = session.linear(x, w, bias)
    need(y.tolist() == [[5.5], [11.5]], "native linear")
    loss = session.mse_loss(y, session.tensor([[5.], [11.]]))
    need(loss.item() == 0.25, "native MSE")
    loss.backward()
    need(w.grad.tolist() == [[2., 3.]] and bias.grad.tolist() == [1.],
         "native module derivatives")


def sgd(session):
    x = session.tensor([2., 3.], requires_grad=True)
    (x * x).sum().backward()
    before = x.metadata().version
    x.sgd_(0.125)
    need(x.tolist() == [1.5, 2.25] and x.metadata().version == before + 1,
         "native SGD values and actual Version")
    x.zero_grad(set_to_none=False)
    need(x.grad.tolist() == [0., 0.], "real zero gradient")
    x.zero_grad()
    need(x.grad is None, "gradient clear")


def caller_refusals(session):
    controls = [
        (ValueError, lambda: session.tensor([[1.], [1., 2.]])),
        (TypeError, lambda: session.tensor([1.], dtype="float32")),
        (ValueError, lambda: session.tensor([1.], device="cuda")),
        (TypeError, lambda: session.tensor([1], requires_grad=True)),
        (ValueError, lambda: session.tensor([[[[[1.]]]]])),
        (ValueError, lambda: session.from_bytes(b"\0", (1,))),
        (ValueError, lambda: session.zeros((262145, 0))),
        (TypeError, lambda: session.tensor([1.], requires_grad=1)),
    ]
    before = session.native._attempted
    for kind, call in controls:
        refuses(kind, call)
    need(session.native._attempted == before, "all invalid caller inputs refused before wire effects")


def lifetime(session):
    x = session.tensor([2., 3.], requires_grad=True)
    (x * x).sum().backward()
    gradient = x.grad
    x.release()
    need(gradient.tolist() == [4., 6.], "gradient survives public leaf release")
    before = session.native._attempted
    refuses(ht.ProtocolError, lambda: x.tolist())
    refuses(ht.ProtocolError, lambda: x.release())
    need(session.native._attempted == before, "released wrapper has no further wire effects")


def multi_frame_read(session):
    count = 262130
    x = session.ones((count,))
    need(x.to_bytes() == struct.pack("<f", 1.) * count,
         "every logical byte across the response-size boundary")


def concurrent(session):
    x = session.tensor([1., 2., 3.])
    def operation(index):
        return (x + index).sum().item()
    with ThreadPoolExecutor(max_workers=4) as executor:
        actual = list(executor.map(operation, range(12)))
    need(actual == [6. + 3. * index for index in range(12)], "serialized Tensor transactions")


def cross_session(session):
    x = session.tensor([1., 2.], requires_grad=True)
    with ht.TensorSession(session.native.binary, expected_sha256=NATIVE["sha256"],
                          trace_directory=session.native._trace / "peer") as peer:
        y = peer.tensor([1., 2.])
        before = session.native._attempted
        peer_before = peer.native._attempted
        for call in (lambda: x + y, lambda: x @ y, lambda: x.backward(y),
                     lambda: session.linear(x, y), lambda: setattr(x, "grad", y)):
            refuses(ValueError, call)
        refuses(NotImplementedError, lambda: x.backward(create_graph=True))
        need(session.native._attempted == before and peer.native._attempted == peer_before,
             "cross-session and unsupported graph requests have no wire effects")
        need(peer.audit(), "independent peer audit")


CASES = [
    factory, f64_raw, integral, empty_scalar, scalar_graph, retained_backward,
    seeded_backward, gradient_binding, matrix_backward, f64_binary, f64_matrix,
    views, reductions, unary, modules, sgd, caller_refusals, lifetime,
    multi_frame_read, concurrent, cross_session,
]


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--admission-report", type=Path, required=True)
    parser.add_argument("--admission-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    build_raw = args.build_report.read_bytes()
    build = json.loads(build_raw)
    need(pin(build_raw) == dict(bytes=19573, sha256="97d449aa13451573aa93ce1c73057b08ff8e805aacfda30cde9df9c5b22c01af")
         and build["status"] == "PASS_COMPLETE_3844_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY"
         and build["native"] == NATIVE and build["all_parent_inputs_unchanged"], "actual complete3844 build")
    admission_path = args.admission_report
    admission_raw = admission_path.read_bytes()
    need(pin(admission_raw)["sha256"] == args.admission_sha256, "whole separately frozen physical admission")
    admission = json.loads(admission_raw)
    need(admission["status"] == "PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION"
         and admission["source"] == build["source"] and admission["native"] == NATIVE
         and admission["units"] == 31 and admission["products_per_side"] == 66 and admission["processes"] == 64
         and admission["external_call_sites"] == 30931 and admission["original_global_patch_capacity"] == 32768
         and admission["all_inputs_whole_bytes_and_identity_rechecked"]
         and admission["all_actual_modes_and_executable_bits_verified"]
         and admission["full_original_linker_frames_reconstructed"] and admission["whole_object_stack_recomputed"]
         and admission["audit"] == dict(process_attempts=0, Torch_import_attempts=0)
         and not admission["new_native_executed"] and not admission["Torch_executed"],
         "complete original source/capacity/physical/native predicates for the same3844 image")
    binary = Path(build["binary"])
    need(pin(binary.read_bytes()) == NATIVE, "whole actual native executable")
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    rows = []
    for test in CASES:
        record = dict(case=test.__name__, status="FAIL")
        try:
            with ht.TensorSession(binary, expected_sha256=NATIVE["sha256"],
                                  trace_directory=out / test.__name__, timeout=120) as session:
                test(session)
                need(session.audit(), "native audit after complete case")
            record["status"] = "PASS"
        except BaseException:
            record["error"] = traceback.format_exc()
        terminal_path = out / test.__name__ / "transport.json"
        if terminal_path.is_file():
            terminal_raw = terminal_path.read_bytes()
            terminal = json.loads(terminal_raw)
            record["transport"] = pin(terminal_raw)
            record["frames"] = terminal["completed_frames"]
            if record["status"] == "PASS":
                need(terminal["clean_eof"] and terminal["process_stopped"]
                     and terminal["exit_code"] == 0 and not terminal["cleanup_errors"]
                     and terminal["binary_before"] == terminal["binary_after"] == NATIVE,
                     "complete successful native terminal")
        save(out / (test.__name__ + ".json"), record)
        rows.append(record)
        print(json.dumps(record, sort_keys=True), flush=True)
    need(args.build_report.read_bytes() == build_raw
         and admission_path.read_bytes() == admission_raw
         and pin(binary.read_bytes()) == NATIVE, "all inputs unchanged")
    report = dict(status="PASS" if all(r["status"] == "PASS" for r in rows) else "FAIL",
                  cases=rows, passed=sum(r["status"] == "PASS" for r in rows),
                  total=len(rows), native=NATIVE, build_report=pin(build_raw),
                  complete_physical_admission=pin(admission_raw),
                  Torch_executed=False, full_PyTorch_frontend_qualified=False,
                  original84_qualified=False, original35_qualified=False)
    save(out / "report.json", report)
    need(report["status"] == "PASS", "all public Tensor cases")


if __name__ == "__main__":
    main()
