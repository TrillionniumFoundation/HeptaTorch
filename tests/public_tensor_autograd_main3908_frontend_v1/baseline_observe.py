#!/usr/bin/env python3
"""Execute the finite public API against one admitted cold image, without Torch."""
import argparse
import gc
import importlib.util
import json
import os
from pathlib import Path
import pickle
import struct
import sys
import tempfile
import traceback
import weakref

HERE = Path(__file__).resolve().parent


def helper():
    path = HERE / "common.py"
    specification = importlib.util.spec_from_file_location("public_tensor_observation_support", path)
    value = importlib.util.module_from_spec(specification)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def count(shape):
    result = 1
    for size in shape:
        result *= size
    return result


def values(case, role):
    if "repeat" in case:
        return [case["repeat"][role]] * count(case["shape"])
    return list(case[role])


def nested(shape, flat):
    cursor = iter(flat)
    def one(axis):
        if axis == len(shape):
            return next(cursor)
        return [one(axis + 1) for unused in range(shape[axis])]
    result = one(0)
    assert next(cursor, None) is None
    return result


def flatten(value):
    if isinstance(value, list):
        result = []
        for child in value:
            result.extend(flatten(child))
        return result
    assert type(value) is float
    return [value]


def observe(args):
    c = helper()
    contract, installed, observed = c.installation(args.installation)
    c.need(__debug__ and sys.implementation.name == "cpython" and sys.flags.isolated
           and sys.flags.no_site and sys.dont_write_bytecode, "isolated unoptimized CPython observation")
    output = args.output.absolute()
    c.need(output == output.resolve() and not output.exists(), "fresh actual observation directory")
    output.mkdir(parents=True)
    journals = output / "journals"
    journals.mkdir()
    # The public API still receives no journal argument; its ordinary default
    # uses this process's dedicated standard temporary directory.
    tempfile.tempdir = str(journals)
    fixture_path = HERE / "baseline-fixtures.json"
    fixture_raw, fixture_fact = c.whole(fixture_path, contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/baseline-fixtures.json"])
    fixture = c.decode(fixture_raw)
    package = Path(installed["package_root"])
    before_path = list(sys.path)
    try:
        sys.path.insert(0, str(package))
        import heptatorch
        from heptatorch import tensors as api
    finally:
        sys.path[:] = before_path
    c.need(Path(heptatorch.__file__).resolve() == package / "heptatorch/__init__.py"
           and Path(api.__file__).resolve() == package / "heptatorch/tensors.py"
           and "torch" not in sys.modules and "numpy" not in sys.modules,
           "the real installed package and no numerical substitute")
    dtype_side = 0 if args.side == "a" else 1
    dtype_runtime = installed["dtype_runtime_directories"][dtype_side]
    report = dict(schema="heptatorch.public.tensor-actual-observation.v1",
        status="FAIL_INCOMPLETE_PUBLIC_TENSOR_OBSERVATION", side=args.side,
        build=str(args.build.resolve()), installation=str(args.installation.resolve()),
        fixture=fixture_fact, output=str(output), package_root=str(package),
        dtype_runtime=dtype_runtime, actual_parent_pid=os.getpid(), original_argv=list(sys.orig_argv),
        captures=[], cases=[], sessions=[], host_rejections=[], rollback=None, lifetime=None,
        native_numerical_kernels=True, Python_numerical_kernels=False, Torch_imported=False,
        source_or_image_modified=False, full_frontend_qualified=False,
        canonical_default_changed=False, global_coverage_counts_changed=False)

    def save():
        c.dump(output / "report.json", report)

    def native_session(runtime, label):
        item = dict(label=label, pid=runtime._session.pid, side=runtime._side,
            journal=str(runtime.journal), original_session_source_unchanged=True)
        report["sessions"].append(item)
        save()
        return item

    def close_fact(runtime, item):
        item.update(closed=runtime.closed, native_exit_code=runtime._session.exit_code,
                    native_frames=runtime._session.frames)
        c.need(runtime.closed and runtime._session.exit_code == 0, "original session complete EOF and exit")
        save()

    def capture(value, label, expected, shape, strides=None):
        runtime = value._runtime
        first = runtime._session.frames
        actual_shape, actual_stride = value.shape, value.stride()
        actual_dtype, actual_requires = value.dtype, value.requires_grad
        actual_count, actual_values = value.numel(), value.tolist()
        c.need(actual_shape == tuple(shape) and actual_count == len(expected)
               and actual_requires is False and actual_dtype is runtime.dtypes.float32,
               "native-backed public shape/dtype/count/autograd properties")
        if strides is not None:
            c.need(actual_stride == tuple(strides), "complete finite contiguous-stride oracle")
        flat = flatten(actual_values)
        raw = struct.pack("<" + "f" * len(flat), *flat)
        wanted = struct.pack("<" + "f" * len(expected), *expected)
        c.need(raw == wanted and len(flat) == actual_count, "every user-visible IEEE binary32 value")
        if actual_count == 1:
            c.need(struct.pack("<f", value.item()) == wanted, "public scalar item()")
        path = output / "observations" / (label + ".f32")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        item = dict(label=label, handle=value._handle, pid=runtime._session.pid,
            first_frame=first + 1, last_frame=runtime._session.frames,
            shape=list(actual_shape), strides=list(actual_stride), numel=actual_count,
            dtype_is_original_native_float32=True, requires_grad=False,
            complete_values=c.whole(path, c.identity(raw))[1])
        report["captures"].append(item)
        save()
        return item

    def host_refusal(name, call, kind, runtimes=()):
        before = [runtime._session.frames for runtime in runtimes]
        try:
            call()
        except kind as error:
            row = dict(name=name, type=type(error).__name__, message=str(error),
                native_frames_before=before, native_frames_after=[runtime._session.frames for runtime in runtimes])
        else:
            raise AssertionError("expected finite host rejection: " + name)
        c.need(row["native_frames_before"] == row["native_frames_after"], "host rejection sent no request")
        report["host_rejections"].append(row)
        save()

    save()
    try:
        host_refusal("missing_context", lambda: api.tensor([1]), RuntimeError)

        def primary():
            runtime = api.Runtime(args.build, dtype_runtime=dtype_runtime, side=args.side)
            item = native_session(runtime, "primary")
            c.need(runtime.journal.parent == journals
                   and runtime.journal.name.startswith("heptatorch-tensor-"),
                   "default internal journal, explicitly retained")
            with runtime:
                for case in fixture["cases"]:
                    expected_shape = case["shape"]
                    left_values, right_values, expected = [values(case, role) for role in ("left", "right", "expected")]
                    left = api.tensor(nested(expected_shape, left_values), dtype=runtime.dtypes.float32)
                    right = runtime.tensor(right_values, shape=expected_shape)
                    result = left + right
                    first = capture(left, case["name"] + "-left", left_values, expected_shape, case["strides"])
                    second = capture(right, case["name"] + "-right", right_values, expected_shape, case["strides"])
                    third = capture(result, case["name"] + "-add", expected, expected_shape, case["strides"])
                    c.need(first["handle"] != second["handle"] and third["handle"] not in (first["handle"], second["handle"]),
                           "native-created independent public result handle")
                    if case["name"] == "scalar":
                        with heptatorch.values.pickle_context(runtime.dtypes):
                            encoded = pickle.dumps(result.dtype, protocol=5)
                            c.need(pickle.loads(encoded) is runtime.dtypes.float32,
                                   "Tensor dtype retains the original explicit native pickle namespace")
                        c.need("torch" not in sys.modules, "the temporary pickle namespace was restored")
                    report["cases"].append(dict(name=case["name"], left=first["handle"],
                        right=second["handle"], result=third["handle"], native_pid=runtime._session.pid,
                        full_values_checked=len(left_values) + len(right_values) + len(expected)))
                    result.close()
                    left.close()
                    right.close()
                    if case["name"] == "scalar":
                        host_refusal("closed_tensor", lambda: result.tolist(), RuntimeError, (runtime,))
                    save()

                host_refusal("ragged_data", lambda: api.tensor([[1], [2, 3]]), ValueError, (runtime,))
                host_refusal("bool_data", lambda: api.tensor(True), TypeError, (runtime,))
                host_refusal("more_than_four_dimensions", lambda: api.tensor([[[[[1]]]]]), ValueError, (runtime,))
                host_refusal("requires_grad_non_bool", lambda: api.tensor([1], requires_grad=1), TypeError, (runtime,))
                host_refusal("foreign_dtype", lambda: api.tensor([1], dtype=runtime.dtypes.int64), TypeError, (runtime,))
                host_refusal("negative_explicit_shape", lambda: api.tensor([1], shape=[-1]), ValueError, (runtime,))
                host_refusal("mismatched_explicit_shape", lambda: api.tensor([1], shape=[2]), ValueError, (runtime,))
                host_refusal("oversized_creation_frame", lambda: api.tensor([0.0] * 262121), ValueError, (runtime,))

                doomed = api.tensor(fixture["lifetime"]["queued_gc_value"])
                doomed_handle, weak_value = doomed._handle, weakref.ref(doomed)
                frame = runtime._session.frames
                del doomed
                gc.collect()
                c.need(weak_value() is None and runtime._session.frames == frame
                       and doomed_handle in runtime._handles and doomed_handle in runtime._pending,
                       "GC queues the exact native handle without I/O")
                runtime.collect()
                c.need(doomed_handle not in runtime._handles and runtime._session.frames == frame + 1,
                       "explicit safe boundary performs exactly one native release")
                report["queued_gc"] = dict(handle=doomed_handle, frame_before=frame,
                    frame_after=runtime._session.frames, pid=runtime._session.pid,
                    finalizer_sent_no_frame=True, collect_sent_one_public41=True)
                bad = fixture["refusal"]
                left = api.tensor(bad["left"]["values"])
                right = api.tensor(bad["right"]["values"])
                before = runtime._session.owner()
                before_path = output / "owner-before-refusal.bin"
                before_path.write_bytes(before["bytes"])
                frame = runtime._session.frames
                try:
                    left.add(right)
                except api.NativeError as error:
                    c.need(error.status == bad["expected_status"] and error.opcodes == (bad["public_opcode"],),
                           "original native refusal code and opcode are preserved")
                    refused = dict(status=error.status, opcodes=list(error.opcodes), message=str(error))
                else:
                    raise AssertionError("native incompatible-shape request did not refuse")
                after = runtime._session.owner()
                after_path = output / "owner-after-refusal.bin"
                after_path.write_bytes(after["bytes"])
                c.need(before == after and runtime._session.frames == frame + 1,
                       "entire committed original Owner, pointer, length and bytes survive native refusal")
                report["rollback"] = dict(error=refused, pid=runtime._session.pid,
                    frame=runtime._session.frames, before={key: before[key] for key in ("pointer", "length", "live")},
                    after={key: after[key] for key in ("pointer", "length", "live")},
                    before_file=c.whole(before_path)[1], after_file=c.whole(after_path)[1],
                    complete_Owner_equal=True)
                capture(left, "left-after-native-refusal", bad["left"]["values"], bad["left"]["shape"], [1])
                capture(right, "right-after-native-refusal", bad["right"]["values"], bad["right"]["shape"], [1])
                other_side = "b" if args.side == "a" else "a"
                other = api.Runtime(args.build, dtype_runtime=dtype_runtime, side=other_side,
                                    journal=output / "secondary-journal")
                other_item = native_session(other, "secondary")
                with other:
                    foreign = api.tensor(fixture["lifetime"]["cross_owner_value"])
                    host_refusal("cross_owner_operand", lambda: left + foreign, ValueError, (runtime, other))
                    foreign.close()
                close_fact(other, other_item)
                # The inner ContextVar scope must restore the still-live outer Owner.
                resumed = api.tensor([8])
                c.need(resumed._runtime is runtime, "nested scope restores the actual outer native session")
                capture(resumed, "outer-context-restored", [8], [1], [1])
                resumed.close()
                right.close()
                left.close()
                c.need(not runtime._handles, "all finite public handles were released")
            close_fact(runtime, item)

        primary()
        gc.collect()

        def create_returned():
            runtime = api.Runtime(args.build, dtype_runtime=dtype_runtime, side=args.side)
            item = native_session(runtime, "returned")
            value = runtime.tensor(fixture["lifetime"]["returns_across_function"])
            return value, weakref.ref(runtime), item

        returned, runtime_ref, returned_item = create_returned()
        gc.collect()
        c.need(runtime_ref() is returned._runtime and not returned._runtime.closed,
               "Tensor strongly retains its original native Runtime across a function return")
        native_dtype = returned.dtype
        dtype_native_ref = weakref.ref(returned._runtime._dtypes._native)
        capture(returned, "returned-leaf", fixture["lifetime"]["returns_across_function"], [2], [1])
        doubled = returned + returned
        capture(doubled, "returned-add", fixture["lifetime"]["returns_add_expected"], [2], [1])
        del returned
        gc.collect()
        c.need(runtime_ref() is doubled._runtime, "another live Tensor continues to retain the same Owner")
        doubled._runtime.collect()
        doubled.close()
        del doubled
        gc.collect()
        c.need(runtime_ref() is None, "last Tensor release permits Runtime finalization")
        journal = Path(returned_item["journal"])
        closed = c.decode(c.whole(journal / "runtime.json")[0])
        c.need(closed["status"] == "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
               and closed["native_exit_code"] == 0 and closed["tracked_public_handles"] == []
               and native_dtype.is_floating_point is True and dtype_native_ref() is not None,
               "native Owner closes while an independently held native dtype remains live")
        returned_item.update(closed=True, native_exit_code=closed["native_exit_code"],
                             native_frames=closed["native_frames"])
        del native_dtype
        gc.collect()
        c.need(dtype_native_ref() is None, "original dtype context follows its own exact object lifetime")
        report["lifetime"] = dict(Tensor_retained_Runtime_across_return=True,
            other_Tensor_kept_original_Owner=True, last_Tensor_allowed_native_EOF=True,
            native_dtype_survived_Runtime=True, final_native_dtype_context_collected=True)
        for item in report["sessions"]:
            path = Path(item["journal"]) / "dtype/native-close.json"
            data = c.decode(c.whole(path)[0])
            c.need(data["status"] == "CLOSED_COMPLETE_REAL_NATIVE_DTYPE_HANDLE"
                   and data["actual_dlopen_calls"] == data["actual_dlclose_calls"] == 1,
                   "whole original dtype lifetime receipt for every public session")
            item["complete_native_dtype_close"] = c.whole(path)[1]
        c.need(len(report["sessions"]) == 3 and len({row["pid"] for row in report["sessions"]}) == 3
               and all(row["native_exit_code"] == 0 and row["closed"] for row in report["sessions"])
               and set(row["name"] for row in report["host_rejections"]) == set(fixture["host_rejections"])
               and len(report["host_rejections"]) == len(fixture["host_rejections"])
               and "torch" not in sys.modules and "numpy" not in sys.modules,
               "complete finite process/host-rejection population and no substitute backend")
        c.recheck(observed)
        report["status"] = "PASS_FINITE_PUBLIC_TENSOR_NATIVE_PROCESS_AND_OWNER_LIFETIME"
        save()
        print(json.dumps(dict(status=report["status"], side=args.side,
            native_sessions=3, complete_math_cases=len(fixture["cases"]),
            complete_public_observations=len(report["captures"]), native_refusals=1,
            full_frontend_qualified=False), sort_keys=True), flush=True)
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
