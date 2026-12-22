"""Exercise Module behavior and actual HIA parameters, gradients and aliases."""
import argparse
from collections import OrderedDict
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback


def need(value, message):
    if not value:
        raise AssertionError(message)


def refuses(kind, callback):
    try:
        callback()
    except kind:
        return
    raise AssertionError("expected " + kind.__name__)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def readback(directory, native):
    """Read saved envelopes independently of the transport implementation."""
    report = json.loads((directory / "transport.json").read_bytes())
    need(report["clean_eof"] and report["process_stopped"] and report["exit_code"] == 0
         and not report["cleanup_errors"], "clean native termination")
    need(report["binary_before"] == report["binary_after"] == native,
         "entire unchanged native image")
    requests = (directory / "requests.frames.bin").read_bytes()
    responses = (directory / "responses.frames.bin").read_bytes()
    index = (directory / "frames.jsonl").read_bytes()
    for name, raw in (("requests.frames.bin", requests), ("responses.frames.bin", responses),
                      ("frames.jsonl", index)):
        need(pin(raw) == report[name], "complete trace file " + name)
    events = [json.loads(line) for line in index.splitlines()]
    need(len(events) == report["attempted_frames"] == report["completed_frames"],
         "complete paired frame population")
    request_offset = response_offset = commands = 0
    for ordinal, event in enumerate(events, 1):
        req_len, res_len = event["request"]["bytes"], event["response"]["bytes"]
        request = requests[request_offset:request_offset + req_len]
        response = responses[response_offset:response_offset + res_len]
        request_offset += req_len
        response_offset += res_len
        need(event["frame"] == ordinal and pin(request) == event["request"]
             and pin(response) == event["response"], "whole frame bytes and order")
        need(request[:8] == b"HTOWNR01" and response[:8] == b"HTOWNS01",
             "native session envelopes")
        need(struct.unpack_from("<Q", request, 8)[0] == req_len - 16
             and struct.unpack_from("<Q", response, 8)[0] == res_len - 16,
             "complete envelope extents")
        body, result = request[16:], response[16:]
        count, total, versioned = struct.unpack_from("<3Q", body, 8)
        need(total == len(body) and len(body) >= 32 + 64 * count, "request extent")
        need(body[:8] in (b"HTORCH03", b"HTINSP01", b"HTSTOR01", b"HTOPT066"),
             "known native application profile")
        magic, version, result_count, status = struct.unpack_from("<8s3Q", result)
        need(magic == b"HTORSP03" and version == 3 and status == event["status"],
             "native application result header")
        commands += count
        if status:
            need(result_count == 0 and len(result) == 32, "atomic refusal hides trial rows")
            continue
        need(result_count == count, "one result per submitted command")
        offset = 32
        for position in range(count):
            opcode, error, value, length = struct.unpack_from("<4Q", result, offset)
            requested = struct.unpack_from("<Q", body, 32 + 64 * position)[0]
            need(opcode == requested and error == 0, "ordered command/result pairing")
            offset += 32 + length
            need(offset <= len(result), "complete result payload")
        need(offset == len(result), "no unconsumed response bytes")
    need(request_offset == len(requests) and response_offset == len(responses),
         "no omitted traffic")
    need(not (directory / "stderr.bin").read_bytes()
         and not (directory / "stdout-after-responses.bin").read_bytes(), "no hidden output")
    return {"frames": len(events), "commands": commands,
            "transport": pin((directory / "transport.json").read_bytes())}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--bindings", type=Path,
                        default=Path(__file__).resolve().parents[2] / "bindings/python")
    args = parser.parse_args()
    bindings = args.bindings.resolve()
    sys.path.insert(0, str(bindings))
    import heptatorch as ht
    from heptatorch import nn
    binary = args.binary.resolve()
    native = pin(binary.read_bytes())
    need(native["sha256"] == args.sha256, "explicit native image identity")
    args.output.mkdir(parents=True, exist_ok=False)
    source_paths = sorted((bindings / "heptatorch").glob("*.py"))
    need(bool(source_paths), "complete public client source inventory")
    source_paths.append(Path(__file__).resolve())
    before = {str(path): pin(path.read_bytes()) for path in source_paths}
    source_copies = []
    for path in source_paths:
        relative = Path("runner/run.py") if path == Path(__file__).resolve() \
            else Path("bindings/python/heptatorch") / path.name
        destination = args.output / "source-snapshot" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        raw = path.read_bytes()
        need(pin(raw) == before[str(path)], "source remains frozen while copying")
        destination.write_bytes(raw)
        source_copies.append({"original": str(path), "path": str(Path("source-snapshot") / relative),
                              "identity": pin(raw)})
    cases = []

    def case(name):
        def register(function):
            cases.append((name, function))
            return function
        return register

    def parameter(session, values=(2.0, 3.0)):
        return nn.Parameter(session.tensor(list(values)))

    @case("parameter_shared_leaf_f32")
    def leaf(session):
        original = session.tensor([2.0, 3.0], requires_grad=True)
        intermediate = original * original
        param = nn.Parameter(intermediate)
        before, after = intermediate.metadata(), param.metadata()
        need(isinstance(param, ht.Tensor) and param.is_leaf and param.requires_grad,
             "Parameter is a real tracked native Tensor leaf")
        need(param._handle != intermediate._handle and before.storage_id == after.storage_id
             and before.version_id == after.version_id, "fresh handle with shared Storage/Version")
        (param * param).sum().backward()
        need(param.grad.tolist() == [8.0, 18.0] and original.grad is None,
             "Parameter graph is independent of the input graph")
        param.sgd_(0.125)
        need(param.tolist() == intermediate.tolist() == [3.0, 6.75], "native shared update")
        intermediate.release()
        need(param.tolist() == [3.0, 6.75], "Parameter outlives its input public handle")
        return {"gradient": [8.0, 18.0], "updated": param.tolist()}

    @case("parameter_shared_leaf_f64")
    def leaf_f64(session):
        original = session.tensor([2.0, 3.0], dtype=ht.float64, requires_grad=True)
        intermediate = original * original
        param = nn.Parameter(intermediate)
        need(param.dtype is ht.float64 and param.is_leaf and param.requires_grad,
             "F64 detached leaf may enable gradients")
        (param * param).sum().backward()
        need(param.grad.tolist() == [8.0, 18.0] and original.grad is None,
             "independent F64 Parameter gradients")
        need(param.metadata().storage_id == intermediate.metadata().storage_id,
             "F64 Parameter shares native Storage")
        return {"gradient": param.grad.tolist()}

    @case("parameter_flags_and_integral")
    def flags(session):
        original = session.tensor([1, 2], dtype=ht.int64)
        frozen = nn.Parameter(original, requires_grad=False)
        need(not frozen.requires_grad and frozen.tolist() == [1, 2], "frozen integral parameter")
        refuses(TypeError, lambda: nn.Parameter(original))
        refuses(TypeError, lambda: nn.Parameter([1.0, 2.0]))
        refuses(TypeError, lambda: nn.Parameter(original, requires_grad=1))
        p = parameter(session)
        refuses(RuntimeError, lambda: p.__init__(session.tensor([4.0])))
        m = nn.Module()
        m.weight = p
        need(m.requires_grad_(False) is m and not p.requires_grad, "freeze native parameters")
        need(m.requires_grad_(True) is m and p.requires_grad, "unfreeze native parameters")

    @case("parameter_rank5_and_native_scan")
    def rankn(session):
        original = session.from_bytes(struct.pack("<2f", 2.0, 3.0), (1, 1, 1, 1, 2))
        param = nn.Parameter(original)
        result = param.cumsum(-1)
        seed = session.ones((1, 1, 1, 1, 2))
        result.backward(seed)
        need(param.grad.to_bytes() == struct.pack("<2f", 2.0, 1.0), "rank5 scan derivative")
        need(param.shape == (1, 1, 1, 1, 2), "rank5 parameter geometry")
        return {"shape": param.shape, "gradient_bytes": param.grad.to_bytes().hex()}

    @case("registration_traversal_and_ties")
    def registration(session):
        root, child = nn.Module(), nn.Module()
        root.weight = parameter(session)
        root.tied = root.weight
        root.temporary = session.tensor([7.0])
        root.register_parameter("absent", None)
        root.register_buffer("running", session.tensor([4.0]))
        root.register_buffer("scratch", session.tensor([5.0]), persistent=False)
        root.register_buffer("empty", None)
        child.bias = parameter(session, (0.5,))
        root.block = child
        root.shared = child
        need([name for name, _ in root.named_parameters()] == ["weight", "block.bias"],
             "default parameter identity deduplication")
        need([name for name, _ in root.named_parameters(remove_duplicate=False)] ==
             ["weight", "tied", "block.bias", "shared.bias"], "all tied registration paths")
        need([name for name, _ in root.named_parameters(prefix="net", recurse=False)] ==
             ["net.weight"], "prefix and nonrecursive traversal")
        need([name for name, _ in root.named_buffers()] == ["running", "scratch"],
             "all non-None buffers are traversed")
        need([name for name, _ in root.named_modules()] == ["", "block"], "module identity dedup")
        need(list(root.children()) == [child] and root.get_submodule("block") is child
             and root.get_parameter("shared.bias") is child.bias
             and root.get_buffer("running") is root.running, "qualified state lookup")
        need("weight" in dir(root) and root.absent is None, "registered attribute access")

    @case("registration_replacement_and_deletion")
    def replacement(session):
        model = nn.Module()
        model.weight = parameter(session)
        model.weight = None
        need(list(model.parameters()) == [], "None parameter omitted")
        model.weight = parameter(session)
        model.register_buffer("cache", session.tensor([1.0]), persistent=False)
        model.cache = session.tensor([2.0])
        need("cache" in model._non_persistent_buffers_set, "buffer persistence survives replacement")
        model.child = nn.Module()
        model.child = None
        need(list(model.children()) == [], "None child omitted")
        del model.weight
        del model.cache
        del model.child
        need(list(model.parameters()) == [] and list(model.buffers()) == []
             and not model._non_persistent_buffers_set, "deletion removes all registration state")

    @case("registration_refusals_preserve_state")
    def refusals(session):
        model = nn.Module()
        p = parameter(session)
        model.weight = p
        refuses(KeyError, lambda: model.register_parameter("", p))
        refuses(KeyError, lambda: model.register_parameter("a.b", p))
        refuses(TypeError, lambda: model.register_parameter(3, p))
        refuses(KeyError, lambda: model.register_parameter("forward", p))
        refuses(TypeError, lambda: model.register_parameter("ordinary", session.tensor([2.0])))
        refuses(TypeError, lambda: setattr(model, "weight", session.tensor([2.0])))
        refuses(TypeError, lambda: model.register_buffer("bad", [1.0]))
        refuses(TypeError, lambda: model.register_buffer("bad", None, persistent=1))
        refuses(TypeError, lambda: model.add_module("bad", object()))
        refuses(AttributeError, lambda: model.get_parameter("missing"))
        refuses(AttributeError, lambda: model.get_submodule("weight"))
        need(model.weight is p and list(model.named_parameters()) == [("weight", p)],
             "rejected host registrations preserve the original tree")
        uninitialized = nn.Module.__new__(nn.Module)
        refuses(AttributeError, lambda: setattr(uninitialized, "weight", p))
        p.release()
        refuses(ht.ProtocolError, lambda: model.register_parameter("stale", p))

    @case("child_cycles_and_shared_children")
    def cycles(session):
        root, child = nn.Module(), nn.Module()
        root.left = child
        root.right = child
        refuses(ValueError, lambda: setattr(child, "parent", root))
        refuses(ValueError, lambda: root.add_module("self", root))
        need([name for name, _ in root.named_modules(remove_duplicate=False)] ==
             ["", "left", "right"], "acyclic shared child paths survive rejected cycles")

    @case("train_eval_does_not_disable_native_gradients")
    def modes(session):
        root = nn.Module()
        root.block = nn.Module()
        root.block.weight = parameter(session)
        need(root.eval() is root and not root.training and not root.block.training,
             "recursive evaluation state")
        p = root.block.weight
        (p * p).sum().backward()
        need(p.grad.tolist() == [4.0, 6.0], "eval preserves native autograd")
        need(root.train() is root and root.training and root.block.training,
             "recursive training state")
        refuses(ValueError, lambda: root.train(1))
        need(root.training and root.block.training, "invalid mode is not installed")

    @case("state_dict_native_aliases_and_persistence")
    def states(session):
        root = nn.Module()
        root.weight = parameter(session)
        root.tied = root.weight
        root.register_buffer("running", session.tensor([4], dtype=ht.int64))
        root.register_buffer("scratch", session.tensor([5.0]), persistent=False)
        root.register_parameter("absent", None)
        root.child = nn.Module()
        root.child.bias = parameter(session, (0.5,))
        state = root.state_dict()
        need(list(state) == ["weight", "tied", "running", "child.bias"],
             "all persistent registration paths in deterministic order")
        need(state._metadata == OrderedDict((("", {"version": 1}),
                                             ("child", {"version": 1}))), "module version metadata")
        for key in ("weight", "tied"):
            need(not state[key].requires_grad and state[key].is_leaf
                 and state[key]._handle != root.weight._handle
                 and state[key].metadata().storage_id == root.weight.metadata().storage_id,
                 "detached state is a separate native alias")
        (root.weight * root.weight).sum().backward()
        root.weight.sgd_(0.125)
        need(state["weight"].tolist() == state["tied"].tolist() == [1.5, 2.25],
             "state_dict is shallow shared state")
        for tensor in state.values():
            tensor.release()
        need(root.weight.tolist() == [1.5, 2.25] and root.running.tolist() == [4],
             "state alias release retains module storage")
        return {"keys": list(state), "updated_weight": root.weight.tolist()}

    @case("state_dict_keep_vars_and_destination")
    def keep_vars(session):
        root = nn.Module()
        root.weight = parameter(session)
        root.child = nn.Module()
        root.child.bias = parameter(session, (0.5,))
        root.register_buffer("scratch", session.tensor([1.0]), persistent=False)
        destination = {"existing": 7}
        state = root.state_dict(destination, prefix="model.", keep_vars=True)
        need(state is destination and list(state) == ["existing", "model.weight", "model.child.bias"],
             "destination and prefix")
        need(state["model.weight"] is root.weight and state["model.child.bias"] is root.child.bias,
             "keep_vars preserves actual Parameter identity")
        refuses(TypeError, lambda: root.state_dict(destination=[]))
        refuses(TypeError, lambda: root.state_dict(keep_vars=1))

    @case("module_zero_grad_none_and_zero")
    def zero_grad(session):
        model = nn.Module()
        model.weight = parameter(session)
        model.tied = model.weight
        model.unused = parameter(session, (7.0,))
        (model.weight * model.weight).sum().backward()
        grad = model.weight.grad
        need(grad.tolist() == [4.0, 6.0], "real native gradient before zeroing")
        model.zero_grad(set_to_none=False)
        need(model.weight.grad is grad and grad.tolist() == [0.0, 0.0]
             and model.unused.grad is None, "zero retains gradient identity and absent gradients")
        model.zero_grad()
        need(model.weight.grad is None and model.unused.grad is None, "clear native grad bindings")
        refuses(TypeError, lambda: model.zero_grad(set_to_none=1))

    @case("custom_affine_module_and_mse_backward")
    def affine(session):
        class Affine(nn.Module):
            def __init__(self):
                super().__init__()
                self.weight = nn.Parameter(session.tensor([[1.0, 2.0]]))
                self.bias = nn.Parameter(session.tensor([0.5]))

            def forward(self, input):
                return session.linear(input, self.weight, self.bias)

        model = Affine()
        output = model(session.tensor([[1.0, 2.0], [3.0, 4.0]]))
        need(output.tolist() == [[5.5], [11.5]], "native module forward")
        loss = nn.MSELoss()(output, session.tensor([[5.0], [11.0]]))
        need(loss.item() == 0.25, "native mean squared error")
        loss.backward()
        need(model.weight.grad.tolist() == [[2.0, 3.0]]
             and model.bias.grad.tolist() == [1.0], "native parameter derivatives")
        # The current native loss supports all three reduction modes. Exercise
        # their values and derivatives instead of preserving the obsolete
        # constructor refusal from the first Module frontend.
        sum_input = session.tensor([2.0, 4.0], requires_grad=True)
        sum_target = session.tensor([1.0, 1.0])
        sum_loss = nn.MSELoss(reduction="sum")(sum_input, sum_target)
        need(sum_loss.item() == 10.0, "native sum squared error")
        sum_loss.backward()
        need(sum_input.grad.tolist() == [2.0, 6.0], "native summed loss derivative")
        element_loss = nn.MSELoss(reduction="none")(
            session.tensor([2.0, 4.0]), sum_target)
        need(element_loss.tolist() == [1.0, 9.0], "native elementwise squared error")
        return {"output": output.tolist(), "loss": loss.item(),
                "weight_grad": model.weight.grad.tolist(), "bias_grad": model.bias.grad.tolist(),
                "sum_loss": sum_loss.item(), "sum_input_grad": sum_input.grad.tolist(),
                "element_loss": element_loss.tolist()}

    @case("sequential_native_forward_backward")
    def sequential(session):
        model = nn.Sequential(OrderedDict((("pass", nn.Identity()), ("activation", nn.ReLU()))))
        model.append(nn.Identity())
        need(len(model) == 3 and model[-1] is model[2]
             and list(model[:2]._modules) == ["pass", "activation"], "sequential indexing")
        x = session.tensor([-2.0, 0.0, 3.0], requires_grad=True)
        output = model(x)
        need(output.tolist() == [0.0, 0.0, 3.0], "native sequential ReLU")
        output.sum().backward()
        need(x.grad.tolist() == [0.0, 0.0, 1.0], "native sequential derivative")
        need(nn.Identity()(x) is x, "identity retains the actual handle")
        refuses(TypeError, lambda: nn.Sequential(object()))
        refuses(NotImplementedError, lambda: nn.Module()(x))

    @case("native_activation_modules")
    def activations(session):
        x = session.tensor([0.0])
        need(nn.Sigmoid()(x).tolist() == [0.5] and nn.Tanh()(x).tolist() == [0.0],
             "exact native activation values")

    @case("state_alias_outlives_parameter_handle")
    def lifetime(session):
        model = nn.Module()
        model.weight = parameter(session)
        state = model.state_dict()
        model.weight.release()
        del model.weight
        need(state["weight"].tolist() == [2.0, 3.0], "state independently retains native Storage")
        state["weight"].release()

    rows = []
    for name, function in cases:
        row = {"case": name, "status": "FAIL"}
        try:
            with ht.TensorSession(binary, expected_sha256=args.sha256,
                                  trace_directory=args.output / name) as session:
                result = function(session)
                need(session.audit(), "native ownership and graph audit")
            row.update(readback(args.output / name, native))
            row.update(status="PASS", result=result)
        except BaseException:
            row["error"] = traceback.format_exc()
        rows.append(row)
        print(json.dumps({"case": name, "status": row["status"]}), flush=True)
    after = {str(path): pin(path.read_bytes()) for path in source_paths}
    need(before == after, "every selected source file remained unchanged")
    report = {"schema": "heptatorch.python.nn.actual.v1",
              "status": "PASS" if all(row["status"] == "PASS" for row in rows) else "FAIL",
              "native": native, "cases": rows, "total": len(rows),
              "passed": sum(row["status"] == "PASS" for row in rows), "sources": before,
              "source_copies": source_copies,
              "total_frames": sum(row.get("frames", 0) for row in rows),
              "numerical_work_in_hia": True, "full_pytorch_rewrite_complete": False}
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "total", "passed", "total_frames")}))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
