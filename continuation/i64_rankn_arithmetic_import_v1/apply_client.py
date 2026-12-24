#!/usr/bin/env python3
"""Apply one public Tensor rank-N arithmetic route over the fixed complete client14."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/i64_rankn_arithmetic_import_v1/"


def bootstrap(repository, input_path, digest):
    root, path = Path(repository).absolute(), Path(input_path).absolute()
    if path != root / PREFIX / "input.json":
        raise ValueError("fixed complete input path")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("caller-bound whole input SHA256")
    value = json.loads(raw)
    pin = value["common"]
    file = root / pin["path"]
    body = file.read_bytes()
    expected = dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(),
                    blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest())
    if {key: pin[key] for key in expected} != expected:
        raise ValueError("whole original public utility identity")
    A = types.ModuleType("fixed_i64_rankn_original_utility")
    A.__file__ = str(file)
    exec(compile(body, str(file), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and root.is_dir(), "canonical current repository")
    custody.read(file, pin, 1 << 20)
    A.need(A.same(A.decode(custody.read(path)), value), "strict whole current input")
    A.need(value["schema"] == "heptatorch.i64-rankn-arithmetic-client.input.v1", "fixed input schema")
    A.need(Path(__file__).absolute() == root / value["program"]["path"], "fixed current program path")
    custody.read(Path(__file__).absolute(), value["program"], 1 << 20)
    return A, custody, root, value


def derive_rankn_client(A, custody, repository, I, before14):
    root = Path(repository).absolute()
    delta = A.decode(custody.read(A.relative(root, I["delta"]["path"]), I["delta"], 1 << 20))
    A.need(delta["schema"] == "heptatorch.i64-rankn-arithmetic-client.literal-delta.v1"
           and delta["target"] == "heptatorch/_tensor.py", "fixed complete literal delta")
    A.need(type(before14) is dict and set(before14) == set(delta["before"]) == set(delta["after"])
           and len(before14) == 14, "complete fixed parent fourteen-file client")
    for name, raw in before14.items():
        A.need(type(raw) is bytes and A.same(A.identity(raw), delta["before"][name]),
               "whole original public client " + name)
    old, new = delta["literal_before"].encode(), delta["literal_after"].encode()
    target = delta["target"]
    A.need(before14[target].count(old) == 1, "one complete original rank-N Tensor refusal")
    after14 = dict(before14)
    after14[target] = before14[target].replace(old, new, 1)
    A.need(after14[target].count(new) == 1 and after14[target].replace(new, old, 1) == before14[target],
           "entire original byte inverse")
    carrier = custody.read(A.relative(root, I["candidate_tensor"]["path"]), I["candidate_tensor"], 1 << 20)
    A.need(carrier == after14[target], "entire derived Tensor source equals fixed candidate")
    A.need({name: A.identity(raw) for name, raw in after14.items()} == delta["after"],
           "all complete final client identities")
    A.need([name for name in before14 if before14[name] != after14[name]] == [target],
           "one changed whole file and thirteen unchanged files")
    pp, cp = I["parent_controls"], I["controls"]
    parent = A.load_module(custody.read(A.relative(root, pp["path"]), pp, 1 << 20),
                          A.relative(root, pp["path"]), "fixed_rankn_i64_parent_controls")
    controls = A.load_module(custody.read(A.relative(root, cp["path"]), cp, 1 << 20),
                            A.relative(root, cp["path"]), "fixed_rankn_i64_current_controls")
    source = controls.verify(parent, before14, after14, delta["literal_before"], delta["literal_after"])
    A.need(source["status"] == "PASS_COMPLETE_RANKN_I64_ARITHMETIC_SOURCE_ONLY"
           and source["legacy_eight_routes"]["all_controls"] == 396
           and source["actual_original_arithmetic_SOURCE"]["controls"] == 56
           and source["actual_candidate_arithmetic_SOURCE"]["controls"] == 101
           and len(source["rejected_mutations"]) == 4
           and source["all4_target_mutations_rejected"] is True,
           "complete original/current routing populations and targeted refusals")
    custody.stable()
    return after14, source


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for field in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + field, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("actual isolated CPython3.12 -I -S -B required")
    A, custody, root, I = bootstrap(args.repository, args.input, args.input_sha256)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),
           "fresh separate source output directory")
    A.need(root != output and root not in output.parents and output not in root.parents,
           "source output cannot overlap fixed repository")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-rankn-arithmetic-client.actual-source.v1",
                  status="ENTERED_ONCE", actual_CPython=True, actual_HIA=False,
                  actual_Torch=False, native_numeric_qualification=False,
                  full_PyTorch_qualification=False, current_source_only=True)
    failure = None
    try:
        A.need(type(I["source_files"]) is dict and len(I["source_files"]) == 14,
               "exact complete parent source carriers")
        before14 = {name: custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
                    for name, pin in I["source_files"].items()}
        after14, source = derive_rankn_client(A, custody, root, I, before14)
        output_pins = {name: A.put(A.relative(output / "client14", name), raw)
                       for name, raw in after14.items()}
        A.need(A.inventory(output / "client14") == sorted(after14), "exact emitted complete client14")
        reread = {name: custody.read(A.relative(output / "client14", name), pin, 1 << 20)
                  for name, pin in output_pins.items()}
        A.need(reread == after14, "complete written client source readback")
        custody.stable()
        report.update(status="PASS_ACTUAL_RANKN_I64_ARITHMETIC_CLIENT_SOURCE_ONLY",
                      complete_controls=source, complete_client14=output_pins,
                      all14_originals_and_candidates_compiled=True,
                      all13_other_files_identical=True, original_scalar_branch_unchanged=True,
                      original_low_rank_Tensor_branch_unchanged=True,
                      native_operation=dict(opcode=150, version=1, actions=[1, 2, 3]),
                      complete_input_custody=A.decode(A.encode(custody.files)))
    except BaseException as error:
        failure = error
        report.update(status="FAIL_ACTUAL_RANKN_I64_ARITHMETIC_CLIENT_SOURCE",
                      error=dict(type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc()))
    pin = A.put(output / "report.json", A.encode(report))
    print(json.dumps(dict(status=report["status"], report=pin, actual_HIA=False,
                          actual_Torch=False, native_numeric_qualification=False),
                     sort_keys=True, allow_nan=False), flush=True)
    if failure is not None:
        raise failure
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
