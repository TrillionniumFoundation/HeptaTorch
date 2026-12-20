#!/usr/bin/env python3
"""Actual ordinary autograd calls; all tensor and gradient math stays in HIA."""
import argparse
import gc
import importlib.util
import os
from pathlib import Path
import struct
import sys
import tempfile
import traceback
import weakref

HERE = Path(__file__).resolve().parent


def helper():
    path = HERE / "common.py"
    spec = importlib.util.spec_from_file_location("tensor_autograd_observer_common", path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def flat(value):
    if isinstance(value, list):
        return [item for child in value for item in flat(child)]
    if type(value) is not float:
        raise TypeError("ordinary native tolist must contain float leaves")
    return [value]


def binary(values):
    return struct.pack("<" + "f" * len(values), *values)


def expected_binary(expected):
    numeric = struct.pack("<" + "f" * len(expected["values"]), *expected["values"])
    if "values_binary32_hex" not in expected:
        return numeric
    encoded = expected["values_binary32_hex"]
    if type(encoded) is not str:
        raise ValueError("expected binary32 hex must be a string")
    explicit = bytes.fromhex(encoded)
    if explicit.hex() != encoded or len(explicit) != len(numeric):
        raise ValueError("expected binary32 hex must be canonical and complete")
    for offset in range(0, len(numeric), 4):
        numeric_word, = struct.unpack_from("<I", numeric, offset)
        explicit_word, = struct.unpack_from("<I", explicit, offset)
        if numeric_word != explicit_word and (
                numeric_word & 0x7fffffff or explicit_word & 0x7fffffff):
            raise ValueError("explicit expected bits may only specify the sign of zero")
    return explicit


def observe(args):
    c = helper()
    contract, installed, observed = c.installation(args.installation)
    c.need(__debug__ and sys.implementation.name == "cpython" and sys.flags.isolated
           and sys.flags.no_site and sys.dont_write_bytecode, "original isolated observer")
    output = args.output.absolute()
    c.need(output == output.resolve() and not output.exists(), "fresh actual autograd output")
    output.mkdir(parents=True)
    journals = output / "journals"
    journals.mkdir()
    tempfile.tempdir = str(journals)
    fixture_raw, fixture_fact = c.whole(HERE / "autograd-fixtures.json",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json"])
    fixture = c.decode(fixture_raw)
    package = Path(installed["package_root"])
    previous = list(sys.path)
    try:
        sys.path.insert(0, str(package))
        import heptatorch
        from heptatorch import tensors as api
    finally:
        sys.path[:] = previous
    c.need(Path(api.__file__).resolve() == package / "heptatorch/tensors.py"
           and Path(heptatorch.__file__).resolve() == package / "heptatorch/__init__.py"
           and "torch" not in sys.modules and "numpy" not in sys.modules,
           "ordinary installed API without a substitute numerical backend")
    dtype_runtime = installed["dtype_runtime_directories"][0 if args.side == "a" else 1]
    report = dict(schema="heptatorch.public.tensor-autograd-observation.v1",
        status="FAIL_INCOMPLETE_PUBLIC_TENSOR_AUTOGRAD", side=args.side,
        source=contract["source"], native=contract["native"], Owner=contract["Owner"],
        build=str(args.build.resolve()), installation=str(args.installation.resolve()),
        package_root=str(package), fixture=fixture_fact, output=str(output),
        actual_parent_pid=os.getpid(), original_argv=list(sys.orig_argv),
        sessions=[], cases=[], captures=[], host_rejections=[], returned=None,
        original_HIA_unchanged=False, native_variant="main3908-exp",
        old_image_qualification_transferred=False, original_Owner_unchanged=True, Python_gradient_math=False, Torch_imported=False,
        full_frontend_qualified=False, global_coverage_counts_changed=False)

    def save():
        c.dump(output / "report.json", report)

    def session(runtime, label):
        row = dict(label=label, pid=runtime._session.pid, side=runtime._side,
                   journal=str(runtime.journal), original_session_source_unchanged=True)
        report["sessions"].append(row)
        save()
        return row

    def finish(runtime, row):
        c.need(runtime.closed and runtime._session.exit_code == 0, "native EOF and clean process exit")
        row.update(closed=True, native_exit_code=0, native_frames=runtime._session.frames)
        save()

    def capture(value, label, expected):
        runtime = value._runtime
        first = runtime._session.frames + 1
        shape, strides = list(value.shape), list(value.stride())
        dtype, requires = value.dtype, value.requires_grad
        numel, values = value.numel(), flat(value.tolist())
        raw = binary(values)
        c.need(shape == expected["shape"] and numel == len(expected["values"])
               and requires is expected["requires_grad"] and dtype is runtime.dtypes.float32
               and raw == expected_binary(expected), "complete finite public autograd observation: " + label)
        if expected["strides"] is not None:
            c.need(strides == expected["strides"], "finite nonempty strides: " + label)
        if numel == 1:
            c.need(binary([value.item()]) == raw, "ordinary scalar item")
        path = output / "observations" / (label + ".f32")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        row = dict(label=label, handle=value._handle, pid=runtime._session.pid,
            first_frame=first, last_frame=runtime._session.frames, shape=shape,
            strides=strides, numel=numel, requires_grad=requires,
            dtype_is_original_native_float32=True, complete_values=c.whole(path, c.identity(raw))[1])
        report["captures"].append(row)
        save()
        return row

    def audit(runtime, label):
        first = runtime._session.frames + 1
        with runtime._lock:
            runtime._drain_locked()
            clean, = runtime._exchange_locked([(53,)])
            stats, = runtime._exchange_locked([(54,)])
        c.need(clean["value"] == 1 and not clean["payload"]
               and len(stats["payload"]) == 96, "original complete allocator/graph audit and statistics")
        words = list(struct.unpack("<12Q", stats["payload"]))
        c.need(all(words[index] == 0 for index in fixture["native_final_audit"]["zero_live_kind_indices"]),
               "no live Tensor, Version, Saved or Scratch after complete public cleanup")
        return dict(label=label, first_frame=first, last_frame=runtime._session.frames,
                    whole_statistics_words=words, original_audit_passed=True,
                    internal_Storage_and_Hold_not_assumed_zero=True)

    def host_refusal(name, call, kind, runtimes):
        before = [r._session.frames for r in runtimes]
        try:
            call()
        except kind as error:
            row = dict(name=name, type=type(error).__name__, message=str(error),
                native_frames_before=before, native_frames_after=[r._session.frames for r in runtimes])
        else:
            raise AssertionError("expected host boundary: " + name)
        c.need(row["native_frames_before"] == row["native_frames_after"], "host refusal sent no native request")
        report["host_rejections"].append(row)
        save()

    def trajectory(runtime, case):
        row = dict(name=case["name"], pid=runtime._session.pid, actions=[], final_audit=None)
        report["cases"].append(row)
        objects, tokens = {}, {}
        for ordinal, action in enumerate(case["actions"]):
            first = runtime._session.frames + 1
            event = dict(ordinal=ordinal, operation=action["op"], first_frame=first,
                         complete_fixture_action=action)
            row["actions"].append(event)
            save()
            op = action["op"]
            value = None
            if op == "create":
                value = runtime.tensor(action["values"], shape=action["shape"], requires_grad=action["requires_grad"])
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "add":
                value = objects[action["left"]] + objects[action["right"]]
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "sub":
                c.need(action["method"] in ("operator", "method"), "fixed public sub interface")
                value = (objects[action["left"]] - objects[action["right"]]
                         if action["method"] == "operator"
                         else objects[action["left"]].sub(objects[action["right"]]))
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "div":
                c.need(action["method"] in ("operator", "method"), "fixed public div interface")
                value = (objects[action["left"]] / objects[action["right"]]
                         if action["method"] == "operator"
                         else objects[action["left"]].div(objects[action["right"]]))
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "mul":
                c.need(action["method"] in ("operator", "method"), "fixed public mul interface")
                value = (objects[action["left"]] * objects[action["right"]]
                         if action["method"] == "operator"
                         else objects[action["left"]].mul(objects[action["right"]]))
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "neg":
                c.need(action["method"] in ("operator", "method"), "fixed public neg interface")
                value = (-objects[action["input"]] if action["method"] == "operator"
                         else objects[action["input"]].neg())
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "abs":
                c.need(action["method"] in ("operator", "method"), "fixed public abs interface")
                value = (abs(objects[action["input"]]) if action["method"] == "operator"
                         else objects[action["input"]].abs())
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "square":
                value = objects[action["input"]].square()
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "sqrt":
                value = objects[action["input"]].sqrt()
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "exp":
                value = objects[action["input"]].exp()
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "relu":
                value = objects[action["input"]].relu()
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "sub_refusal":
                c.need(action["native_status"] == 2 and action["complete_Owner_rollback"] is True,
                       "only the fixed incompatible-shape subtraction refusal")
                before = runtime._session.owner()
                before_path = output / "Owners" / (case["name"] + "-" + str(ordinal) + "-before.bin")
                before_path.parent.mkdir(parents=True, exist_ok=True)
                before_path.write_bytes(before["bytes"])
                event["Owner_before"] = dict(descriptor={k: before[k] for k in ("pointer", "length", "live")},
                                             complete_file=c.whole(before_path)[1])
                try:
                    unexpected = objects[action["left"]].sub(objects[action["right"]])
                except api.NativeError as error:
                    c.need(error.status == 2 and error.opcodes == (2,), "original native subtract shape error")
                    event["native_refusal"] = dict(status=error.status, opcodes=list(error.opcodes), message=str(error))
                else:
                    unexpected.close()
                    raise ValueError("incompatible subtraction unexpectedly succeeded")
                after = runtime._session.owner()
                after_path = output / "Owners" / (case["name"] + "-" + str(ordinal) + "-after.bin")
                after_path.write_bytes(after["bytes"])
                c.need(before == after, "whole committed Owner is unchanged by the shape refusal")
                event["Owner_after"] = dict(descriptor={k: after[k] for k in ("pointer", "length", "live")},
                                            complete_file=c.whole(after_path)[1])
                event["complete_Owner_equal"] = True
            elif op == "div_refusal":
                c.need(action["native_status"] == 2 and action["complete_Owner_rollback"] is True,
                       "only the fixed incompatible-shape division refusal")
                before = runtime._session.owner()
                before_path = output / "Owners" / (case["name"] + "-" + str(ordinal) + "-before.bin")
                before_path.parent.mkdir(parents=True, exist_ok=True)
                before_path.write_bytes(before["bytes"])
                event["Owner_before"] = dict(descriptor={k: before[k] for k in ("pointer", "length", "live")},
                                             complete_file=c.whole(before_path)[1])
                try:
                    unexpected = objects[action["left"]].div(objects[action["right"]])
                except api.NativeError as error:
                    c.need(error.status == 2 and error.opcodes == (2,), "original native divide shape error")
                    event["native_refusal"] = dict(status=error.status, opcodes=list(error.opcodes), message=str(error))
                else:
                    unexpected.close()
                    raise ValueError("incompatible division unexpectedly succeeded")
                after = runtime._session.owner()
                after_path = output / "Owners" / (case["name"] + "-" + str(ordinal) + "-after.bin")
                after_path.write_bytes(after["bytes"])
                c.need(before == after, "whole committed Owner is unchanged by the shape refusal")
                event["Owner_after"] = dict(descriptor={k: after[k] for k in ("pointer", "length", "live")},
                                            complete_file=c.whole(after_path)[1])
                event["complete_Owner_equal"] = True
            elif op == "mul_refusal":
                c.need(action["native_status"] == 2 and action["complete_Owner_rollback"] is True,
                       "only the fixed incompatible-shape multiplication refusal")
                before = runtime._session.owner()
                before_path = output / "Owners" / (case["name"] + "-" + str(ordinal) + "-before.bin")
                before_path.parent.mkdir(parents=True, exist_ok=True)
                before_path.write_bytes(before["bytes"])
                event["Owner_before"] = dict(descriptor={k: before[k] for k in ("pointer", "length", "live")},
                                             complete_file=c.whole(before_path)[1])
                try:
                    unexpected = objects[action["left"]].mul(objects[action["right"]])
                except api.NativeError as error:
                    c.need(error.status == 2 and error.opcodes == (2,), "original native multiply shape error")
                    event["native_refusal"] = dict(status=error.status, opcodes=list(error.opcodes), message=str(error))
                else:
                    unexpected.close()
                    raise ValueError("incompatible multiplication unexpectedly succeeded")
                after = runtime._session.owner()
                after_path = output / "Owners" / (case["name"] + "-" + str(ordinal) + "-after.bin")
                after_path.write_bytes(after["bytes"])
                c.need(before == after, "whole committed Owner is unchanged by the shape refusal")
                event["Owner_after"] = dict(descriptor={k: after[k] for k in ("pointer", "length", "live")},
                                            complete_file=c.whole(after_path)[1])
                event["complete_Owner_equal"] = True
            elif op == "matmul":
                value = objects[action["left"]] @ objects[action["right"]]
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "retain_grad":
                result = objects[action["target"]].retain_grad()
                c.need(result is None, "ordinary retained hook calls native public93")
                event["retain_grad_returned_None"] = True
            elif op == "sum":
                value = objects[action["input"]].sum()
                objects[action["id"]] = value
                tokens[action["id"]] = value._handle
            elif op == "backward":
                root = objects[action["root"]]
                seed = None if action["seed"] is None else objects[action["seed"]]
                before = runtime._session.owner() if action.get("complete_Owner_rollback") else None
                if before is not None:
                    before_path = output / "Owners" / (case["name"] + "-" + str(ordinal) + "-before.bin")
                    before_path.parent.mkdir(parents=True, exist_ok=True)
                    before_path.write_bytes(before["bytes"])
                    event["Owner_before"] = dict(descriptor={k: before[k] for k in ("pointer", "length", "live")},
                                                 complete_file=c.whole(before_path)[1])
                try:
                    result = root.backward(seed, retain_graph=action["retain_graph"])
                except api.NativeError as error:
                    c.need(action.get("native_status") == error.status and error.opcodes == (57,),
                           "unchanged original public57 refusal")
                    event["native_refusal"] = dict(status=error.status, opcodes=list(error.opcodes), message=str(error))
                else:
                    c.need("native_status" not in action and result is None, "actual successful native backward")
                    event["backward_returned_None"] = True
                if before is not None:
                    after = runtime._session.owner()
                    after_path = output / "Owners" / (case["name"] + "-" + str(ordinal) + "-after.bin")
                    after_path.write_bytes(after["bytes"])
                    c.need(before == after, "complete committed Owner survives this precisely scoped refusal")
                    event["Owner_after"] = dict(descriptor={k: after[k] for k in ("pointer", "length", "live")},
                                                complete_file=c.whole(after_path)[1])
                    event["complete_Owner_equal"] = True
            elif op == "grad":
                value = objects[action["target"]].grad
                if action["expected"] is None:
                    c.need(value is None, "native91 absent gradient")
                    event["gradient_is_none"] = True
                else:
                    c.need(value is not None, "actual native91 gradient")
                    if "native_new_generation_from" in action:
                        old = tokens[action["native_new_generation_from"]]
                        c.need(value._handle != old, "closed canonical publication is not a stale token")
                        event["prior_public_token"] = old
                        event["new_public_token"] = value._handle
                    if "distinct_gradient_from" in action:
                        old = objects[action["distinct_gradient_from"]]
                        c.need(not old._closed and value is not old and value._handle != old._handle,
                               "new retained binding has a distinct live public gradient")
                        event["prior_held_public_token"] = old._handle
                        event["new_binding_public_token"] = value._handle
                        del old
                    objects[action["id"]] = value
                    tokens[action["id"]] = value._handle
            elif op == "same_grad":
                got = objects[action["target"]].grad
                c.need(got is objects[action["existing"]], "one live wrapper after the exact native getter ownership is balanced")
                event.update(same_live_wrapper=True, handle=got._handle)
                del got
            elif op == "clear":
                if action["method"] == "assignment":
                    objects[action["target"]].grad = None
                else:
                    c.need(action["method"] == "zero_grad", "fixed clear method")
                    objects[action["target"]].zero_grad(set_to_none=True)
                event["binding_clear_returned"] = True
            elif op == "capture":
                value = objects[action["target"]]
            elif op == "close":
                closed = []
                for target in action["targets"]:
                    if target not in objects:
                        raise ValueError("unknown close target")
                    current = objects.pop(target)
                    begin = runtime._session.frames
                    current.close()
                    closed.append(dict(role=target, handle=current._handle,
                                       first_frame=begin + 1, last_frame=runtime._session.frames))
                    del current
                event["complete_closes"] = closed
            elif op == "forget":
                old = objects.pop(action["target"])
                token, weak = old._handle, weakref.ref(old)
                before = runtime._session.frames
                del old
                gc.collect()
                c.need(weak() is None and token in runtime._pending and runtime._session.frames == before,
                       "ordinary GC only queues a native handle; private Tape remains native")
                event.update(handle=token, finalizer_sent_no_frame=True)
            elif op == "collect":
                before = runtime._session.frames
                runtime.collect()
                c.need(runtime._session.frames == before + 1, "one queued public41 at a safe boundary")
                event["safe_collect_sent_one_frame"] = True
            else:
                raise ValueError("unknown source-owned fixture operation")
            event["operation_last_frame"] = runtime._session.frames
            if value is not None and action.get("expected") is not None:
                event["handle"] = value._handle
                event["capture"] = capture(value, case["name"] + "-" + str(ordinal), action["expected"])
            event["last_frame"] = runtime._session.frames
            del value
            save()
        c.need(not objects, "all fixture aliases were explicitly closed")
        gc.collect()
        runtime.collect()
        c.need(not runtime._handles, "no public wrappers remain after this trajectory")
        row["complete_role_tokens"] = tokens
        row["final_audit"] = audit(runtime, case["name"])
        save()

    save()
    try:
        controls = c.module(HERE / "ownership_controls.py", "public_matmul_explicit_non_native_controls",
            contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/ownership_controls.py"])
        report["non_native_ownership_controls"] = controls.run(api)
        save()
        runtime = api.Runtime(args.build, dtype_runtime=dtype_runtime, side=args.side)
        primary = session(runtime, "primary")
        with runtime:
            for case in fixture["cases"]:
                trajectory(runtime, case)
            x = runtime.tensor([1], requires_grad=True)
            seed = runtime.tensor([1])
            host_refusal("non_bool_retain", lambda: x.backward(retain_graph=1), TypeError, (runtime,))
            host_refusal("non_tensor_seed", lambda: x.backward([1]), TypeError, (runtime,))
            host_refusal("non_none_grad_assignment", lambda: setattr(x, "grad", seed), TypeError, (runtime,))
            host_refusal("zero_grad_without_none", lambda: x.zero_grad(set_to_none=False), NotImplementedError, (runtime,))
            seed.close()
            host_refusal("closed_seed", lambda: x.backward(seed), RuntimeError, (runtime,))
            other = api.Runtime(args.build, dtype_runtime=dtype_runtime, side="b" if args.side == "a" else "a")
            secondary = session(other, "secondary")
            with other:
                foreign = other.tensor([1])
                host_refusal("cross_Owner_seed", lambda: x.backward(foreign), ValueError, (runtime, other))
                host_refusal("non_tensor_mul", lambda: x.mul([1]), TypeError, (runtime,))
                host_refusal("closed_mul_operand", lambda: x.mul(seed), RuntimeError, (runtime,))
                host_refusal("closed_relu_input", lambda: seed.relu(), RuntimeError, (runtime,))
                host_refusal("cross_Owner_mul", lambda: x.mul(foreign), ValueError, (runtime, other))
                host_refusal("non_tensor_matmul", lambda: x.matmul([1]), TypeError, (runtime,))
                host_refusal("closed_matmul_operand", lambda: x.matmul(seed), RuntimeError, (runtime,))
                host_refusal("closed_retain_input", lambda: seed.retain_grad(), RuntimeError, (runtime,))
                host_refusal("cross_Owner_matmul", lambda: x.matmul(foreign), ValueError, (runtime, other))
                unselected = x + x
                host_refusal("unselected_matmul_operand", lambda: x.matmul(unselected), NotImplementedError, (runtime,))
                host_refusal("unselected_retain_input", lambda: unselected.retain_grad(), NotImplementedError, (runtime,))
                unselected.close()
                del unselected
                host_refusal("closed_neg_method", lambda: seed.neg(), RuntimeError, (runtime,))
                host_refusal("closed_neg_operator", lambda: -seed, RuntimeError, (runtime,))
                host_refusal("closed_abs_method", lambda: seed.abs(), RuntimeError, (runtime,))
                host_refusal("closed_abs_operator", lambda: abs(seed), RuntimeError, (runtime,))
                host_refusal("non_tensor_sub", lambda: x.sub([1]), TypeError, (runtime,))
                host_refusal("non_tensor_sub_operator", lambda: x - [1], TypeError, (runtime,))
                host_refusal("closed_sub_left", lambda: seed.sub(x), RuntimeError, (runtime,))
                host_refusal("closed_sub_right", lambda: x.sub(seed), RuntimeError, (runtime,))
                host_refusal("cross_Owner_sub", lambda: x.sub(foreign), ValueError, (runtime, other))
                host_refusal("closed_sub_operator", lambda: seed - x, RuntimeError, (runtime,))
                host_refusal("non_tensor_div", lambda: x.div([1]), TypeError, (runtime,))
                host_refusal("non_tensor_div_operator", lambda: x / [1], TypeError, (runtime,))
                host_refusal("closed_div_left", lambda: seed.div(x), RuntimeError, (runtime,))
                host_refusal("closed_div_right", lambda: x.div(seed), RuntimeError, (runtime,))
                host_refusal("cross_Owner_div", lambda: x.div(foreign), ValueError, (runtime, other))
                host_refusal("closed_div_operator", lambda: seed / x, RuntimeError, (runtime,))
                host_refusal("closed_square_method", lambda: seed.square(), RuntimeError, (runtime,))
                host_refusal("square_extra_argument", lambda: x.square(2), TypeError, (runtime,))
                host_refusal("square_out_keyword", lambda: x.square(out=x), TypeError, (runtime,))
                host_refusal("closed_sqrt_method", lambda: seed.sqrt(), RuntimeError, (runtime,))
                host_refusal("sqrt_extra_argument", lambda: x.sqrt(2), TypeError, (runtime,))
                host_refusal("sqrt_out_keyword", lambda: x.sqrt(out=x), TypeError, (runtime,))
                host_refusal("closed_exp_method", lambda: seed.exp(), RuntimeError, (runtime,))
                host_refusal("exp_extra_argument", lambda: x.exp(2), TypeError, (runtime,))
                host_refusal("exp_out_keyword", lambda: x.exp(out=x), TypeError, (runtime,))
                foreign.close()
                report["secondary_audit"] = audit(other, "secondary")
            finish(other, secondary)
            x.close()
            report["primary_terminal_audit"] = audit(runtime, "primary-terminal")
        finish(runtime, primary)
        # Remove closed objects as well: their Python lifetime still correctly
        # retains the Runtime object, even though its native process is closed.
        del x, seed, foreign, other, runtime
        gc.collect()

        def make_returned():
            current = api.Runtime(args.build, dtype_runtime=dtype_runtime, side=args.side)
            item = session(current, "returned")
            leaf = current.tensor(fixture["lifetime"]["returned_leaf_values"], requires_grad=True)
            intermediate = leaf + leaf
            loss = intermediate.sum()
            token = intermediate._handle
            weak = weakref.ref(intermediate)
            del intermediate
            gc.collect()
            c.need(weak() is None and token in current._pending, "intermediate has only native graph ownership")
            current.collect()
            return leaf, loss, weakref.ref(current), item, token

        leaf, loss, runtime_ref, returned, middle_token = make_returned()
        gc.collect()
        c.need(runtime_ref() is leaf._runtime is loss._runtime, "returned Tensors retain their real native Owner")
        loss.backward()
        gradient = leaf.grad
        c.need(gradient is not None and leaf.grad is gradient, "returned graph produces canonical gradient")
        returned_capture = capture(gradient, "returned-gradient",
            dict(shape=[2], values=fixture["lifetime"]["gradient_expected"], requires_grad=False, strides=[1]))
        native_dtype = gradient.dtype
        dtype_native_ref = weakref.ref(gradient._runtime._dtypes._native)
        del leaf, loss
        gc.collect()
        gradient._runtime.collect()
        c.need(runtime_ref() is gradient._runtime and not gradient._runtime.closed,
               "gradient alone retains Runtime after leaf and Tape public wrappers disappear")
        surviving = capture(gradient, "gradient-after-parent-GC",
            dict(shape=[2], values=fixture["lifetime"]["gradient_expected"], requires_grad=False, strides=[1]))
        gradient.close()
        del gradient
        gc.collect()
        c.need(runtime_ref() is None, "last gradient wrapper permits native Runtime finalization")
        final = c.decode(c.whole(Path(returned["journal"]) / "runtime.json")[0])
        c.need(final["status"] == "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
               and final["native_exit_code"] == 0 and final["tracked_public_handles"] == []
               and native_dtype.is_floating_point and dtype_native_ref() is not None,
               "Owner EOF and independent native dtype lifetime")
        returned.update(closed=True, native_exit_code=0, native_frames=final["native_frames"])
        del native_dtype
        gc.collect()
        c.need(dtype_native_ref() is None, "last native dtype object closes its backend")
        report["returned"] = dict(intermediate_public_token=middle_token,
            Tensor_retains_Runtime_across_return=True, native_Tape_keeps_released_intermediate=True,
            gradient_keeps_Runtime_without_parents=True, final_gradient_allows_native_EOF=True,
            native_dtype_survives_Runtime=True, final_dtype_backend_closed=True,
            captures=[returned_capture, surviving])
        for row in report["sessions"]:
            path = Path(row["journal"]) / "dtype/native-close.json"
            original = c.decode(c.whole(path)[0])
            c.need(original["status"] == "CLOSED_COMPLETE_REAL_NATIVE_DTYPE_HANDLE"
                   and original["actual_dlopen_calls"] == original["actual_dlclose_calls"] == 1,
                   "complete original dtype closure for every session")
            row["complete_native_dtype_close"] = c.whole(path)[1]
        c.need([r["name"] for r in report["cases"]] == [r["name"] for r in fixture["cases"]]
               and [r["name"] for r in report["host_rejections"]] == [r["name"] for r in fixture["host_rejections"]]
               and len({r["pid"] for r in report["sessions"]}) == 3
               and "torch" not in sys.modules and "numpy" not in sys.modules,
               "complete finite population and original backend")
        c.recheck(observed)
        report["status"] = "PASS_FINITE_PUBLIC_TENSOR_AUTOGRAD_NATIVE_OBSERVATION"
        save()
        print(report["status"], flush=True)
        return report
    except BaseException:
        report["traceback"] = traceback.format_exc()
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("installation", "build", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--side", choices=("a", "b"), required=True)
    return observe(parser.parse_args())


if __name__ == "__main__":
    main()
