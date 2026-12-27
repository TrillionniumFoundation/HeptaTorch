"""Run native training and storage operations with a verified development build."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    sys.dont_write_bytecode = True
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--trace", type=Path,
                        help="new directory for complete native request/response traces")
    parser.add_argument("--output", type=Path, help="new file for the execution result")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(
        "heptatorch_development", root / "tools/current_runtime/development.py"
    )
    development = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(development)
    build = args.build.absolute()
    before = development.validate_build(build)
    native = before["native"]
    sys.path.insert(0, str(build / "assembly/client14"))
    import heptatorch as ht

    with ht.TensorSession(build / native["path"], expected_sha256=native["sha256"],
                          trace_directory=args.trace) as session:
        x = session.tensor([2.0, 3.0], requires_grad=True)
        loss = (x * x).sum()
        loss.backward()
        training = {"loss": loss.item(), "gradient": x.grad.tolist()}
        x.sgd_(0.125)
        training["after_sgd"] = x.tolist()
        require(training == {"loss": 13.0, "gradient": [4.0, 6.0],
                             "after_sgd": [1.5, 2.25]},
                "native forward/backward/SGD mismatch")

        signed = session.full((2, 2), -7, dtype=ht.int16)
        require(signed.tolist() == [[-7, -7], [-7, -7]], "int16 construction mismatch")
        signed.fill_(3)
        signed_result = signed.tolist()
        require(signed_result == [[3, 3], [3, 3]], "native int16 fill mismatch")

        half = session.full((2,), 1.5, dtype=ht.float16)
        require(half.tolist() == [1.5, 1.5], "float16 construction mismatch")
        half.fill_(0.25)
        half_result = half.tolist()
        require(half_result == [0.25, 0.25], "native float16 fill mismatch")

        retained = None
        if before["profile"] in (development.UNIFIED_PROFILE, development.CAST_INT64_PROFILE):
            parent = session.from_bytes(struct.pack("<6d", 0, 1, 2, 3, 4, 5),
                                        (2, 1, 1, 1, 1, 3), dtype=ht.float64,
                                        requires_grad=True)
            view = parent.as_strided((3,), (1,), 3)
            view.retain_grad()
            seed = session.tensor([1.0, 2.0, 3.0], dtype=ht.float64)
            view.backward(seed, retain_graph=True)
            root_gradient = parent.grad
            require(root_gradient.to_bytes() == struct.pack("<6d", 0, 0, 0, 1, 2, 3),
                    "native retained-rank gradient mismatch")
            parent.release()
            view.backward(seed)
            retained_gradient = view.grad
            retained = {"source_rank": 6, "view_values": view.tolist(),
                        "view_gradient_after_parent_release": retained_gradient.tolist()}
            require(retained["view_values"] == [3.0, 4.0, 5.0]
                    and retained["view_gradient_after_parent_release"] == [2.0, 4.0, 6.0],
                    "native retained view lifetime mismatch")
            root_gradient.release()
            retained_gradient.release()
            view.release()
            seed.release()

        cast = integer_rank = None
        if before["profile"] == development.CAST_INT64_PROFILE:
            cast_parent = session.from_bytes(struct.pack("<6f", 1, 2, 3, 4, 5, 6),
                                             (2, 3), dtype=ht.float32, requires_grad=True)
            cast_view = cast_parent.transpose(0, 1)
            converted = cast_view.to(ht.float64, copy=True)
            cast_view.release()
            cast_seed = session.from_bytes(struct.pack("<6d", 1, 2, 3, 4, 5, 6),
                                           (3, 2), dtype=ht.float64)
            converted.backward(cast_seed)
            cast_gradient = cast_parent.grad
            require(converted.dtype is ht.float64
                    and converted.to_bytes() == struct.pack("<6d", 1, 4, 2, 5, 3, 6)
                    and cast_gradient.dtype is ht.float32
                    and cast_gradient.to_bytes() == struct.pack("<6f", 1, 3, 5, 2, 4, 6),
                    "native cast forward or adjoint mismatch")
            cast = {"source_dtype": "float32", "destination_dtype": "float64",
                    "values": converted.tolist(), "gradient": cast_gradient.tolist(),
                    "source_view_released_before_backward": True,
                    "grad_node": type(converted.grad_fn).__name__}
            require(cast["grad_node"] == "ToCopyBackward0", "native cast node mismatch")
            cast_gradient.release()
            converted.release()
            cast_seed.release()
            cast_parent.release()

            integers = session.from_bytes(struct.pack("<3q", 5, -2, 9),
                                          (1, 1, 1, 1, 3), dtype=ht.int64)
            integer_sum = integers + 7
            integers.release()
            require(integer_sum.dtype is ht.int64
                    and integer_sum.shape == (1, 1, 1, 1, 3)
                    and integer_sum.to_bytes() == struct.pack("<3q", 12, 5, 16),
                    "native rank-five int64 arithmetic mismatch")
            integer_rank = {"rank": 5, "shape": integer_sum.shape,
                            "values": list(struct.unpack("<3q", integer_sum.to_bytes()))}
            integer_sum.release()
        require(session.audit() is True, "native object audit failed")

        retained_rank5 = None
        if before["profile"] in (development.UNIFIED_PROFILE, development.CAST_INT64_PROFILE):
            parent = session.from_bytes(struct.pack("<6d", 0, 1, 2, 3, 4, 5),
                                        (2, 1, 1, 1, 3), dtype=ht.float64,
                                        requires_grad=True)
            intermediate = parent.as_strided((1, 1, 1, 3), (3, 3, 3, 1), 0)
            final = intermediate.as_strided((3,), (1,), 0)
            final.retain_grad()
            intermediate.release()
            parent.release()
            require(final.tolist() == [0.0, 1.0, 2.0],
                    "retained view lost its released parent storage")
            seed = session.from_bytes(struct.pack("<3d", 1, 2, 3), (3,), dtype=ht.float64)
            final.backward(seed, retain_graph=True)
            first = final.grad
            require(first is not None, "first retained derivative missing")
            first_values = first.tolist()
            final.backward(seed)
            second = final.grad
            require(second is not None, "accumulated retained derivative missing")
            second_values = second.tolist()
            require(first_values == [1.0, 2.0, 3.0] and second_values == [2.0, 4.0, 6.0],
                    "retained rank-five chain gradient mismatch")
            released = set()
            for tensor in (first, second, seed, final):
                if id(tensor) not in released:
                    tensor.release()
                    released.add(id(tensor))
            require(session.audit() is True, "audit failed after retained chain release")
            retained_rank5 = {
                "dtype": "float64", "source_shape": [2, 1, 1, 1, 3],
                "parent_released_before_backward": True,
                "first_gradient": first_values, "second_gradient": second_values,
                "audit_after_release": True,
            }

    after = development.validate_build(build)
    require(after == before, "build manifest changed during native execution")
    result = {
        "schema": "heptatorch.development-example.v1", "status": "PASS",
        "profile": before["profile"], "native": native,
        "training": training, "int16_fill": signed_result, "float16_fill": half_result,
        "native_object_audit": True, "scope": "native training, storage, retained view lifetime, cast and int64 smoke test",
        "full_pytorch_rewrite_complete": False,
    }
    if retained is not None:
        result["retained_rank_view"] = retained
    if cast is not None:
        result["cast_adjoint"] = cast
        result["int64_rank_arithmetic"] = integer_rank
    if retained_rank5 is not None:
        result["retained_rank5"] = retained_rank5
    encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(encoded)
    print(encoded, end="")


if __name__ == "__main__":
    main()
