#!/usr/bin/env python3
"""Qualify the explicit FMA small-normal successor on a bound common image.

The original PR120 matrix is executed with identity and wire bindings only.
The separate PR117 successor changes exactly the two batch-specific domain-1
controls into actual Torch bit comparisons. Original frozen failures are
mandatory inputs and remain unchanged.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
REPLAY_SHA256 = "136a02b3bfa15601d94791c6b97470b0fe3507f8c22b5da38b87be3365ab6a51"
PROJECT_SHA256 = "4b645aae2b1c56b62a489c2d661288e6392cf38f9188661c87ee7a09c3577c14"
ORIGINAL = "tools/current_runtime/opt_in_conv2d_fma_small_normal/qualify.py"
ORIGINAL_SHA256 = "21b6335762348268e627e74220b9c7fb5f78fbd3d4e892289904f745ef6e61c0"
ORIGINAL_PROJECT = "tools/current_runtime/opt_in_conv2d_fma_small_normal/project.py"
ORIGINAL_PROJECT_SHA256 = "82deb723dbb8988f59072ad5e327d51822a7c9596474c2b7704a1f1c4cdf4968"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def module(name, path):
    import types
    result = types.ModuleType(name)
    result.__file__ = str(path.resolve())
    exec(compile(path.read_bytes(), str(path), "exec"), result.__dict__)
    return result


def replay_module():
    path = HERE / "replay_spatial_bound.py"
    require(sha(path.read_bytes()) == REPLAY_SHA256, "bound replay source changed")
    return module("bound_spatial_replay_for_small_fma", path)


def bind_successor(args, replay):
    repository, bound, candidate_build = replay.bind_inputs(args)
    extra = {
        HERE / "extend_fma_small_normal.py": PROJECT_SHA256,
        repository / ORIGINAL: ORIGINAL_SHA256,
        repository / ORIGINAL_PROJECT: ORIGINAL_PROJECT_SHA256,
    }
    for path, digest in extra.items():
        require(replay.file_sha(path) == digest, "successor tool input changed: " + str(path))
        bound[path.resolve()] = digest
    for name in ("before", "before_source", "before_build_report", "before_qualification"):
        path = getattr(args, name).resolve(strict=True)
        require(path.is_file(), "regular before input required")
        bound[path] = replay.file_sha(path)
    require(replay.file_sha(args.before) == args.before_elf_sha256,
            "wrong immediate-parent executable")
    require(replay.file_sha(args.before_source) == args.before_source_sha256,
            "wrong immediate-parent source")
    before_build = json.loads(args.before_build_report.read_bytes())
    require(before_build["status"] == "PASS_NATIVE_BUILD_ONLY"
            and before_build["source_sha256"] == args.before_source_sha256
            and before_build["native_sha256"] == args.before_elf_sha256,
            "before build receipt does not bind the actual source and executable")
    for key in ("compiler_sha256", "linker_sha256", "functions"):
        require(before_build[key] == candidate_build[key],
                "before/candidate build attribute differs: " + key)
    before_qualification = json.loads(args.before_qualification.read_bytes())
    require(before_qualification["status"] == "PASS_ORIGINAL_ASSERTIONS_WITH_EXPLICIT_BINDINGS"
            and before_qualification["source_sha256"] == args.before_source_sha256
            and before_qualification["native_sha256"] == args.before_elf_sha256
            and before_qualification["mode"] == args.mode
            and before_qualification["inputs_unchanged"]
            and before_qualification["build_receipt_sha256"] == replay.file_sha(args.before_build_report),
            "before image lacks the matching actual original spatial qualification")
    projector = module("explicit_common_small_fma_projector", HERE / "extend_fma_small_normal.py")
    expected, source_delta = projector.project(
        args.before_source.read_bytes(), args.before_source_sha256)
    require(expected == args.source.read_bytes(),
            "candidate is not exactly the declared lower-bound extension")
    bound[Path(__file__).resolve()] = replay.file_sha(__file__)
    return repository, bound, source_delta


def environment():
    return {"python": sys.version, **{key: os.environ.get(key) for key in
            ("ATEN_CPU_CAPABILITY", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "ONEDNN_MAX_CPU_ISA", "DNNL_MAX_CPU_ISA", "MKL_CBWR")}}


def run_expanded(args, replay, repository, bound, source_delta):
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    retained = output / "retained"
    retained.mkdir()
    mapping = replay.load_mapping()
    scope = mapping.MappingScope(output / "physical-wire.jsonl.gz",
                                 (args.elf_sha256, args.before_elf_sha256))
    report = {
        "schema": "heptatorch.bound-common-fma-small-normal.v1",
        "status": "RUNNING", "mode": args.mode,
        "source_sha256": args.source_sha256, "native_sha256": args.elf_sha256,
        "before_source_sha256": args.before_source_sha256,
        "before_native_sha256": args.before_elf_sha256,
        "build_receipt_sha256": replay.file_sha(args.build_report),
        "before_build_receipt_sha256": replay.file_sha(args.before_build_report),
        "before_qualification_sha256": replay.file_sha(args.before_qualification),
        "original_qualifier_sha256": ORIGINAL_SHA256,
        "source_delta": source_delta,
        "frozen_source_elf_gate_claimed": False,
        "historical_qualification_transferred": False,
        "full_pytorch_qualification": False,
    }
    original = replay.module_from_source("original_small_fma_bound", repository / ORIGINAL)
    original.SOURCE, original.ELF = args.source_sha256, args.elf_sha256
    original.parent.ELF = args.before_elf_sha256
    import types
    original.tempfile = types.SimpleNamespace(
        TemporaryDirectory=lambda **kwargs: replay.RetainedTemporaryDirectory(retained, **kwargs))
    prior_measure = original.parent.prior.measure
    journal = (output / "measurements.jsonl").open("x")
    count = 0

    def measure(executable, geometry, raw, target, **options):
        nonlocal count
        count += 1
        row = {"measurement": count, "native_sha256": scope.image(executable),
               "geometry": replay.json_value(geometry),
               "input_hex": [item.hex() for item in raw],
               "target": replay.json_value(target), "options": replay.json_value(options)}
        try:
            actual = prior_measure(executable, geometry, raw, target, **options)
        except Exception as error:
            row.update(error_type=type(error).__name__, error=str(error))
            report["measure_failure"] = row
            journal.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
            journal.flush()
            raise
        row["result"] = replay.json_value(actual)
        journal.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
        return actual

    original.parent.prior.measure = measure
    try:
        with scope:
            scope.install_adaptive(original.parent.wire)
            actual = original.run(args.binary.resolve(), args.before.resolve(),
                                  args.source.resolve(), args.wheel.resolve(),
                                  args.install.resolve(), args.mode)
        replay.write_json(output / "actual-original-pr120.json", actual)
        require(actual["status"] == "PASS_SCOPED"
                and actual["old_cases"] == 90 and actual["old_words"] == 1800
                and actual["new_cases"] == 76 and actual["new_words"] == 1520,
                "original PR120 numerical census changed")
        guards = actual["guards_and_regressions"]
        require(len(guards) == 22, "original PR120 guard census changed")
        edges = [(row["n"], row["raw"]) for row in guards
                 if row.get("raw") in ("2f7fffff", "af7fffff")]
        require(sorted(edges) == [(2, "2f7fffff"), (2, "af7fffff"),
                                  (3, "2f7fffff"), (3, "af7fffff")],
                "missing signed lower-neighbor refusals")
        require(count == 376 and scope.mapped_records == 4,
                "original PR120 measure or physical mapping census changed")
        report.update(status="PASS_ORIGINAL_PR120_WITH_EXPLICIT_BINDINGS",
                      actual=actual, original_assertions_unchanged=True,
                      signed_lower_neighbor_controls=edges)
        return report
    except Exception as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error))
        (output / "failure.txt").write_text(traceback.format_exc())
        raise
    finally:
        original.parent.prior.measure = prior_measure
        scope.close()
        journal.close()
        report["mapping"] = scope.summary()
        report["measurement_count"] = count
        report["measurements_sha256"] = replay.file_sha(output / "measurements.jsonl")
        report["environment"] = environment()
        report["inputs_unchanged"] = all(replay.file_sha(path) == digest for path, digest in bound.items())
        report["bound_input_sha256"] = {str(path): digest for path, digest in bound.items()}
        if not report["inputs_unchanged"]:
            report["status"] = "FAIL_INPUT_CHANGED"
        replay.write_json(output / "qualification.json", report)
        require(report["inputs_unchanged"], "successor input changed during qualification")


def bind_original_failure(args, replay, bound):
    require(args.original_failure is not None, "original frozen failure is mandatory")
    path = args.original_failure.resolve(strict=True)
    failure = json.loads(path.read_bytes())
    require(failure["status"] == "FAIL" and failure["error"] == "missing native refusal"
            and failure["mode"] == args.mode
            and failure["source_sha256"] == args.source_sha256
            and failure["native_sha256"] == args.elf_sha256
            and failure["build_receipt_sha256"] == replay.file_sha(args.build_report)
            and failure["inputs_unchanged"], "wrong original frozen failure")
    first = failure["measure_failure"]
    require(first["options"] == {"op": 128, "refusal": 10}
            and first["target"] is None and first["geometry"][0] == [2, 2, 4, 4]
            and first["input_hex"][0].startswith("ffff7f33")
            and first["native_sha256"] == args.elf_sha256,
            "frozen failure is not the original domain-1 boundary")
    paths = {
        path: replay.file_sha(path),
        path.parent / "physical-wire.jsonl.gz":
            failure["mapping"]["physical_request_response_journal_sha256"],
        path.parent / "measurements.jsonl": failure["measurements_sha256"],
    }
    for input_path, digest in paths.items():
        require(replay.file_sha(input_path) == digest, "original frozen failure raw evidence changed")
        bound[input_path] = digest
    return failure


def run_successor(args, replay, repository, bound, source_delta):
    failure = bind_original_failure(args, replay, bound)
    domain_rows = {}
    deltas = []
    before = args.before.resolve()

    def customize(outer, actual_args, output, report):
        source = (repository / replay.FMA).read_bytes()
        old = b"item=prior.measure(elf,(*geometry,mode),raw,None,op=128,refusal=10)"
        new = b"item=domain_control(elf,geometry,mode,index,word,raw)"
        source = replay.once(source, old, new)
        fma = replay.module_from_source("explicit_small_fma_domain_successor",
                                       repository / replay.FMA, source)
        outer.fma = fma
        report.update(
            semantic_successor="PR117 domain-1 becomes actual Torch success in batches 2 and 3",
            original_frozen_gate_status="FAIL",
            original_frozen_failure_sha256=replay.file_sha(args.original_failure),
            original_frozen_failure_error=failure["error"],
            before_source_sha256=args.before_source_sha256,
            before_native_sha256=args.before_elf_sha256,
            before_qualification_sha256=replay.file_sha(args.before_qualification),
            source_delta=source_delta,
            successor_fma_executed_source_sha256=sha(source),
            original_domain_assertions_claimed=False)

        def domain_control(elf, geometry, mode, index, word, raw):
            if index != 1:
                return fma.prior.measure(elf, (*geometry, mode), raw, None,
                                         op=128, refusal=10)
            import torch
            n = geometry[0][0]
            require(n in (2, 3) and mode == args.mode and word == "ffff7f33"
                    and raw[0][:4] == bytes.fromhex(word), "unexpected successor boundary")
            require(geometry == ((n, 2, 4, 4), (2, 2, 3, 3), (1, 1), (0, 0), (1, 1)),
                    "unexpected successor geometry")
            if n == 2:
                require([item.hex() for item in raw] == failure["measure_failure"]["input_hex"],
                        "successor inputs differ from the retained original failure")
            require(n not in domain_rows, "duplicate successor boundary")
            shapes = (geometry[0], geometry[1], (2,))
            tensors = tuple(torch.frombuffer(bytearray(data), dtype=torch.float32).reshape(shape)
                            for data, shape in zip(raw, shapes, strict=True))
            expected, kernel = fma.rounding.observe(torch, *tensors)
            require(kernel == "aten::mkldnn_convolution", "successor reference did not run oneDNN")
            wanted = fma.custody.values(expected)
            old_result = fma.prior.measure(before, (*geometry, mode), raw, None, op=128, refusal=10)
            native = fma.prior.measure(elf, (*geometry, mode), raw, (n, 2, 2, 2), op=128)
            require(native["output"] == wanted, "successor native/Torch output differs")
            require(tuple(fma.custody.values(tensor) for tensor in tensors) == raw,
                    "successor Torch inputs mutated")
            require(old_result["status"] == 10 and native["status"] == 0,
                    "successor did not distinguish parent refusal and candidate success")
            item = {key: value for key, value in native.items() if key != "output"}
            item.update(successor="actual-torch-domain-1", words=n * 8,
                        output_sha256=sha(native["output"]), oracle_sha256=sha(wanted))
            row = {
                "batch": n, "control": "domain-1", "raw_word": word,
                "input_hex": [data.hex() for data in raw],
                "input_sha256": [sha(data) for data in raw],
                "oracle_hex": wanted.hex(), "native_hex": native["output"].hex(),
                "oracle_kernel": kernel, "parent_refusal": old_result,
                "result": item, "words": n * 8,
            }
            domain_rows[n] = row
            replay.write_json(output / ("domain-1-batch%d.json" % n), row)
            return item

        fma.domain_control = domain_control

        def receipt_hook(kind, observed, expected):
            if kind != "fma":
                return
            actual_rows, original_rows = observed["negative_controls"], expected["negative_controls"]
            require(len(actual_rows) == len(original_rows), "negative-control census changed")
            changed = []
            for index, (actual, original) in enumerate(zip(actual_rows, original_rows, strict=True)):
                if original["control"] != "domain-1":
                    continue
                n = original["batch"]
                require(n in domain_rows and original["raw_word"] == "ffff7f33"
                        and original["status"] == 10, "unexpected original domain-1 receipt")
                computed = dict(batch=n, control="domain-1", raw_word="ffff7f33",
                                **domain_rows[n]["result"])
                require(actual == computed, "successor report differs from actual Torch/native measurement")
                deltas.append({"index": index, "original": copy.deepcopy(original),
                               "successor": copy.deepcopy(actual),
                               "input_sha256": domain_rows[n]["input_sha256"]})
                actual_rows[index] = copy.deepcopy(original)
                changed.append(n)
            require(sorted(changed) == [2, 3], "must account for exactly two domain-1 controls")
            replay.write_json(output / "explicit-semantic-delta.json", deltas)

        return receipt_hook

    try:
        report = replay.run_bound(args, customize=customize)
        require(sorted(domain_rows) == [2, 3] and len(deltas) == 2,
                "missing actual successor comparisons")
        require(sum(row["words"] for row in domain_rows.values()) == 40
                and report["measurement_count"] == 212,
                "successor comparison census changed")
        report["status"] = "PASS_EXPLICIT_FMA_DOMAIN_SUCCESSOR"
        report["original_frozen_gate_status"] = "FAIL"
        report["original_domain_assertions_claimed"] = False
        report["all_other_original_assertions_retained"] = True
        report["domain_successor_words"] = 40
        report["semantic_delta"] = deltas
        return report
    except Exception as error:
        path = args.output.resolve() / "qualification.json"
        if path.is_file():
            report = json.loads(path.read_bytes())
            report.update(status="FAIL", error_type=type(error).__name__, error=str(error))
            (args.output.resolve() / "successor-failure.txt").write_text(traceback.format_exc())
        raise
    finally:
        output = args.output.resolve()
        path = output / "qualification.json"
        if path.is_file():
            # run_bound serializes in its finally clause. Reopen that real report,
            # then add the separately declared successor result without hiding
            # any earlier failed replay.
            stored = json.loads(path.read_bytes())
            if "report" in locals():
                stored.update(report)
            stored["successor_bound_input_sha256"] = {
                str(path): digest for path, digest in bound.items()}
            stored["successor_inputs_unchanged"] = all(
                replay.file_sha(path) == digest for path, digest in bound.items())
            if not stored["successor_inputs_unchanged"]:
                stored["status"] = "FAIL_INPUT_CHANGED"
            replay.write_json(path, stored)
            require(stored["successor_inputs_unchanged"], "successor evidence changed")


def main():
    replay = replay_module()
    parser = replay.parser()
    parser.description = __doc__
    parser.add_argument("--action", choices=("expanded", "successor"), required=True)
    for name in ("before", "before-source", "before-build-report", "before-qualification"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--before-source-sha256", required=True)
    parser.add_argument("--before-elf-sha256", required=True)
    parser.add_argument("--original-failure", type=Path)
    args = parser.parse_args()
    repository, bound, delta = bind_successor(args, replay)
    if args.action == "expanded":
        report = run_expanded(args, replay, repository, bound, delta)
    else:
        report = run_successor(args, replay, repository, bound, delta)
    print(json.dumps({key: report[key] for key in
                      ("status", "mode", "source_sha256", "native_sha256")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
