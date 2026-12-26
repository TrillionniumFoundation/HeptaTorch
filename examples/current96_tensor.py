"""Run the Tensor training example against the exact assembled current96 build."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

INDEX_SHA256 = "82f2352733c432a3ade02b552869e2d52712777e0febe1c8eac5712ebd14c87b"
INDEX_BYTES = 44281
NATIVE_SHA256 = "e3a90c3646de92b4b27627d6287452e1184cde053b02a7c9ff7e163a49cb7d6c"
NATIVE_BYTES = 16445440


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_file(path, expected):
    require(path.is_file() and not path.is_symlink(), "expected regular file: " + str(path))
    raw = path.read_bytes()
    require(len(raw) == expected["bytes"] and
            hashlib.sha256(raw).hexdigest() == expected["sha256"],
            "complete file identity: " + str(path))


def check_inputs(build, index):
    for group, count in (("source82", 82), ("client14", 14)):
        expected = index[group]
        root = build / group
        require(len(expected) == count, "complete " + group + " index")
        require(root.is_dir() and not root.is_symlink(), "expected directory: " + str(root))
        actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
        require(actual == set(expected), "complete " + group + " membership")
        for relative, pin in expected.items():
            require(not Path(relative).is_absolute() and ".." not in Path(relative).parts,
                    "relative input path")
            check_file(root / relative, pin)
    check_file(build / "cold" / "heptatorch",
               {"bytes": NATIVE_BYTES, "sha256": NATIVE_SHA256})


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--build", type=Path, required=True,
                        help="output of the current96 assembler with --compiler and --linker")
    parser.add_argument("--trace", type=Path, help="new directory for complete native wire traces")
    args = parser.parse_args()
    require(sys.version_info >= (3, 12), "CPython 3.12 or newer is required")
    build = args.build.resolve(strict=True)
    repository = Path(__file__).resolve().parents[1]
    index_path = repository / "tools/current_runtime/ordinary_hia_current96_entry_r46_v1/FINAL96.json"
    raw = index_path.read_bytes()
    require(len(raw) == INDEX_BYTES and hashlib.sha256(raw).hexdigest() == INDEX_SHA256,
            "published complete current96 index")
    index = json.loads(raw)
    report = json.loads((build / "REPORT.json").read_bytes())
    require(report["status"] == "PASS_CURRENT96_SOURCE_ASSEMBLY_AND_COLD64",
            "a successful current96 assembly and cold build is required")
    require(report["all96_expected_bytes_equal"] and report["all_inputs_and_outputs_unchanged"] and
            report["compiler_executed"] and report["linker_executed"] and
            report["actual_new_processes"] == 65 and report["objects_reused"] is False,
            "complete fresh current96 build record")
    check_inputs(build, index)
    sys.path.insert(0, str(build / "client14"))
    from heptatorch import TensorSession

    with TensorSession(build / "cold" / "heptatorch",
                       expected_sha256=NATIVE_SHA256,
                       trace_directory=args.trace) as session:
        x = session.tensor([2.0, 3.0], requires_grad=True)
        loss = (x * x).sum()
        loss.backward()
        result = dict(loss=loss.item(), gradient=x.grad.tolist())
        x.sgd_(0.125)
        result["after_sgd"] = x.tolist()
        result["native_object_audit"] = session.audit()
        require(result == {"loss": 13.0, "gradient": [4.0, 6.0],
                           "after_sgd": [1.5, 2.25], "native_object_audit": True},
                "native forward, backward and SGD example results")
    check_inputs(build, index)
    result.update(native_sha256=NATIVE_SHA256, client="current96-scalar-v6",
                  source_files=82, client_files=14,
                  scope="single native training example")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
