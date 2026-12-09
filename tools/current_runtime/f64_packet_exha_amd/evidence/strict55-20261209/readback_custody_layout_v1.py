#!/usr/bin/env python3
"""Pure physical readback of the original55 comparisons on the new EXHA profile.

This reader does not run HIA, Torch, a compiler, a hardware probe or the worker.
It reconstructs every original strict comparison from the saved process bytes,
then independently checks the separate integer-RNE annotation without changing
the outcome of the old RNE or CPython qualification.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import runpy
import struct
import sys
import types

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import builder

WORKER = "d6e86c0c108d7440d8aa72ebd501f0af00b457973bce9035705de15a346cd50b"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
INTEGER = "24fca49ddf6a4a93a3c81e6e69ed969b69512ae072c58697da09140a77e5b375"
OLD_READER = "e9e57e88fccf63130cd11e925610230cf23c82c4ebca7ad43f59b48d74816025"
need = builder.need
sha = builder.sha


def load_json(path, inputs):
    return json.loads(inputs.bind(path))


def environment(out):
    return dict(PATH="/bin:/usr/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8",
                ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                TORCHINDUCTOR_CACHE_DIR=str(out / "reference-custody/torchinductor-cache"))


def read_profile(out, result, actual, inputs, worker, old):
    """Bind the recorded hardware profile and both complete probe outputs."""
    profile_dir = out / "measured-profile"
    need(result["profile"]["path"] == "measured-profile/profile.json",
         "exact recorded hardware profile role")
    raw = inputs.bind(profile_dir / "profile.json", result["profile"]["sha256"])
    profile = json.loads(raw)
    need(profile == result["profile"]["report"], "complete recorded profile equality")
    source_dir = ROOT / "tools/current_runtime/f64_sqrt_exha_amd"
    original_guard = inputs.bind(source_dir / "profile_guard.py",
        "a270eafba00ab7498e9092d4a9cf301204eb27711ea755b768d1332427582a80")
    selected_guard = inputs.bind(HERE / "profile_guard.py", worker.PROFILE_GUARD)
    original_contract = inputs.bind(source_dir / "source-contract.json",
        "a62949d84eca866e6b82e54d9dedbd249ac0a5e6e952aa1fa59d4daab901e1fc")
    selected_contract = inputs.bind(HERE / "measured-profile-contract.json",
        "feede39370b9563575d8fa971ec33e6fbcb0479da53ce99f8c55d4be79aa27b1")
    need(original_contract.count(b"AMD EPYC 9V74 80-Core Processor") == 1
         and selected_contract == original_contract.replace(
             b"AMD EPYC 9V74 80-Core Processor", b"AMD RYZEN AI MAX+ 395 w/ Radeon 8060S", 1),
         "whole original contract differs only at the explicit observed CPU model")
    expected_guard = original_guard
    for before, after in (
        (b'HERE = Path(__file__).resolve().parent',
         b'HERE = Path(__file__).resolve().parent.parent / "f64_sqrt_exha_amd"'),
        (b'contract = json.loads((HERE / "source-contract.json").read_bytes())',
         b'contract = json.loads((Path(__file__).resolve().parent / "measured-profile-contract.json").read_bytes())'),
    ):
        need(expected_guard.count(before) == 1, "unique original hardware guard path binding")
        expected_guard = expected_guard.replace(before, after, 1)
    need(selected_guard == expected_guard, "all original hardware and dispatch refusal predicates retained")
    transition = worker.profile_source_admission()
    need(transition == result["measured_profile_source_admission"]
         and transition["validation_predicates_removed"] == 0
         and transition["native_numerical_source_changed"] is False
         and transition["original_profile_refusal_reclassified"] is False,
         "complete explicit new-host profile derivation without transferred qualification")
    contract = json.loads(selected_contract)
    expected = contract["profile"]
    need(profile["schema"] == "heptatorch.f64-sqrt-exha-amd-profile.v1"
         and profile["status"] == "PROFILE_VERIFIED", "successful recorded profile")
    need(profile["cpu"]["vendor_id"] == expected["vendor_id"]
         and profile["cpu"]["model name"] == expected["model_name"],
         "exact recorded AMD CPU profile")
    wanted_environment = {key: actual["environment"].get(key) for key in
        ("ATEN_CPU_CAPABILITY", "MKL_ENABLE_INSTRUCTIONS", "MKL_CBWR",
         "MKL_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS")}
    need(profile["environment"] == wanted_environment
         and all(wanted_environment[key] == expected[key] for key in
                 ("ATEN_CPU_CAPABILITY", "MKL_ENABLE_INSTRUCTIONS", "MKL_CBWR"))
         and all(wanted_environment[key] == "1" for key in
                 ("MKL_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS")),
         "actual supervised dispatch environment matches the recorded profile")
    need(profile["torch_version"] == expected["torch_version"]
         and profile["torch_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and expected["mkl_version"] in profile["torch_config"]
         and profile["library_sha256"] == expected["libtorch_cpu_sha256"],
         "pinned recorded Torch and MKL code profile")
    for key in ("dispatch_cpu_value", "ha_table_index", "selected_table_symbol"):
        need(profile[key] == expected[key], "recorded MKL dispatch selection: " + key)
    scalar = dict(independent_rsqrt_inputs=16777216, buckets=8192,
                  bucket_width=2048, all_bucket_members_equal=True,
                  torch_sqrt_called=False)
    packed = dict(instruction="RSQRTPS", independent_rsqrt_inputs=16777216,
                  buckets=8192, all_words_equal_scalar_table=True,
                  torch_sqrt_called=False)
    need(profile["primitive"] == scalar
         and json.loads(inputs.bind(profile_dir / "probe.stderr")) == scalar,
         "complete recorded scalar hardware bucket proof")
    need(profile["packed_primitive"] == packed
         and json.loads(inputs.bind(profile_dir / "packed-probe.stdout")) == packed,
         "complete recorded packed hardware bucket proof")
    seeds = inputs.bind(profile_dir / "rsqrt-seeds.bin", contract["primitive_sha256"])
    need(seeds == inputs.bind(source_dir / "rsqrt-seeds.bin", contract["primitive_sha256"])
         and profile["primitive_sha256"] == contract["primitive_sha256"],
         "all actual primitive bytes equal the fixed source profile")
    flags = ["-std=c11", "-O2", "-fno-fast-math", "-ffp-contract=off", "-msse2"]
    compiler = Path(profile["compiler_argv"][0])
    need(compiler.is_absolute(), "absolute recorded primitive compiler")
    inputs.bind(compiler.resolve(strict=True), profile["compiler_sha256"])
    for prefix, source, executable, argv_key, source_key, executable_key, exit_key in (
        ("", "seed_probe.c", "seed-probe", "compiler_argv",
         "probe_source_sha256", "probe_executable_sha256", "compile_exit_code"),
        ("packed-", "packed_seed_probe.c", "packed-seed-probe", "packed_compiler_argv",
         "packed_source_sha256", "packed_executable_sha256", "packed_compile_exit_code"),
    ):
        wanted = [str(compiler), *flags, str(source_dir / source), "-o", str(profile_dir / executable)]
        need(profile[argv_key] == wanted and profile[exit_key] == 0,
             "complete recorded primitive compiler command and success")
        inputs.bind(source_dir / source, profile[source_key])
        inputs.bind(profile_dir / executable, profile[executable_key])
        for channel in ("stdout", "stderr"):
            inputs.bind(profile_dir / (prefix + "compile." + channel))
    inputs.bind(profile_dir / "packed-probe.stderr")
    need(profile["probe_exit_code"] == profile["packed_probe_exit_code"] == 0
         and profile["library_modified"] is profile["oracle_environment_replaced"] is False
         and profile["native_hia_execution_performed_here"] is profile["canonical_credit"] is False,
         "recorded primitive outcomes and bounded profile scope")
    need(isinstance(profile["compiler_version"], str) and profile["compiler_version"],
         "recorded compiler version text is present")
    return dict(profile_sha256=sha(raw), primitive_sha256=sha(seeds),
                source_admission=transition,
                scalar_inputs=16777216, packed_inputs=16777216,
                recorded_profile_and_probe_bytes_verified=True,
                profile_or_hardware_probes_executed_by_reader=False)


def recompute_rne(out, native_rows, references, inputs):
    """Independently reconstruct the JSONL in its original batch/word order."""
    path = ROOT / "tests/f64_sqrt_integer.py"
    inputs.bind(path, INTEGER)
    integer = runpy.run_path(str(path), run_name="packet_exha_readback_integer_only")
    controls = integer["self_check"]()
    native_index = {row["name"]: row for row in native_rows}
    need(len(native_index) == len(native_rows), "unique native annotation sources")
    values = positive = deviations = other = 0
    target = out / "observed-rne-deviations.jsonl"
    saved = inputs.bind(target)
    saved_lines = saved.splitlines(keepends=True)
    expected_hash = hashlib.sha256()
    expected_bytes = 0
    for reference in references:
        if reference["mode"] != 4:
            continue
        name = reference["native_name"]
        need(name in native_index, "RNE annotation uses a verified actual native request")
        request = inputs.bind(out / (name + ".request.bin"))
        response = inputs.bind(out / (name + ".stdout.bin"))
        wanted_raw = inputs.bind(out / (reference["name"] + ".bin"), reference["sha256"])
        need(len(request) >= 8, "complete recorded sqrt header")
        mode, count = struct.unpack_from("<II", request)
        need(mode == 4 and len(request) == 8 + count * 8
             and len(response) == 8 + count * 8 and response[:8] == bytes(8)
             and len(wanted_raw) == count * 8, "complete actual sqrt annotation bytes")
        for index in range(count):
            word = struct.unpack_from("<Q", request, 8 + index * 8)[0]
            actual = struct.unpack_from("<Q", response, 8 + index * 8)[0]
            wanted = struct.unpack_from("<Q", wanted_raw, index * 8)[0]
            values += 1
            if not 0 < word < integer["INF"]:
                other += 1
                continue
            positive += 1
            exact = integer["sqrt_rne_bits"](word)
            need(integer["in_rne_cell"](word, exact), "independent exact integer RNE cell")
            if not integer["in_rne_cell"](word, actual):
                record = dict(native_name=name, index=index, input=hex(word),
                    native=hex(actual), reference=hex(wanted), exact_rne=hex(exact),
                    strict_non_nan_equal=actual == wanted,
                    native_strict_less_than_one_ulp=integer["within_one_ulp"](word, actual))
                line = (json.dumps(record, sort_keys=True) + "\n").encode()
                need(deviations < len(saved_lines) and saved_lines[deviations] == line,
                     "each independent RNE deviation and exact JSONL order")
                deviations += 1
                expected_hash.update(line)
                expected_bytes += len(line)
    need(deviations == len(saved_lines) and expected_bytes == len(saved)
         and expected_hash.hexdigest() == sha(saved), "complete RNE JSONL bytes and EOF")
    return dict(schema="heptatorch.f64-packet-exha-rne-observations.v1",
        integer_checker_sha256=INTEGER, integer_boundary_controls=controls,
        observed_sqrt_values=values, observed_positive_finite_values=positive,
        other_input_values=other, non_rne_values=deviations,
        deviation_file=target.name, deviation_bytes=expected_bytes,
        deviation_sha256=expected_hash.hexdigest(),
        observed_positive_sqrt_rne_status="FAIL" if deviations else "PASS_FOR_OBSERVED_VALUES",
        original_RNE_implementation_modified=False, original_failures_reclassified=False,
        mathematical_full_dtype_qualification=False)


def qualify(directory):
    need(__debug__ and not sys.flags.optimize, "all independent reader predicates enabled")
    old, support = builder.original_helpers()
    inputs = old.Inputs()
    inputs.bind(Path(__file__).resolve())
    worker = builder.module(HERE / "run.py", WORKER, "packet_exha_original_actual_worker", inputs.bind)
    need(worker.INTEGER == INTEGER, "same original integer annotation checker")
    implementation = worker.scripts()
    out = directory / "execution"
    report_raw = inputs.bind(out / "report.json")
    result = json.loads(report_raw)
    need(result["schema"] == "heptatorch.f64-packet-exha-strict55.v1"
         and result["reference"] == "pytorch" and result["cases"] == len(result["rows"]) == 55
         and result["status"] in ("PASS", "FAIL"), "complete explicitly selected strict55 result")
    consumer = Path(result["consumer_build_directory"])
    need(consumer.is_absolute() and consumer.resolve(strict=True) == consumer,
         "exact physical consumer build directory")
    built = builder.read_build(consumer)
    need(result["consumer_build_sha256"] == sha(inputs.bind(consumer / "build.json"))
         and result["native_sha256"] == built["native_sha256"]
         and result["base_source_sha256"] == built["current_source_sha256"] == builder.SOURCE
         and result["base_native_sha256"] == built["current_native_sha256"] == builder.IMAGE
         and result["backend_profile_source_sha256"] == built["backend_profile_source_sha256"]
         and result["adapter_source_sha256"] == built["adapter_source_sha256"]
         and result["linked_objects"] == built["linked_objects"],
         "actual linked profile, adapter and complete933 predecessor identity")

    intent = load_json(directory / "reference-process.intent.json", inputs)
    process = load_json(directory / "reference-process.json", inputs)
    need(set(intent) == {"argv", "cwd", "environment", "interpreter", "interpreter_realpath",
                         "implementation", "supervisor_pid", "timeout_seconds", "started"},
         "complete exact original reference supervisor intent")
    need(all(process.get(key) == value for key, value in intent.items() if key != "started"),
         "actual process matches every prebound intent field")
    argv = process["argv"]
    need(isinstance(argv, list) and len(argv) == 7 and Path(argv[0]).is_absolute(),
         "complete actual reference argv")
    wanted_argv = [argv[0], "-B", str(HERE / "run.py"),
                   "--consumer-build", str(consumer), "--output", str(out)]
    need(argv == wanted_argv and process["cwd"] == str(ROOT)
         and process["timeout_seconds"] == 900
         and process["environment"] == environment(out),
         "exact worker command, current repository, timeout and dispatch environment")
    need(intent["started"] is False and process["started"] is True
         and type(process["pid"]) is int and process["pid"] > 0
         and type(process["supervisor_pid"]) is int and process["supervisor_pid"] > 0
         and process["pid"] == result["reference_inputs"]["reference_pid"]
         and process["exit_code"] == (0 if result["status"] == "PASS" else 1)
         and process["timed_out"] is False
         and process["stdout_EOF"] is process["stderr_EOF"] is True
         and isinstance(process["seconds"], (int, float))
         and math.isfinite(process["seconds"]) and process["seconds"] >= 0,
         "actual reference incarnation, outcome and both complete EOFs")
    interpreter = Path(argv[0]).resolve(strict=True)
    need(process["interpreter_realpath"] == str(interpreter)
         and process["interpreter"] == old.identity(interpreter) == result["reference_inputs"]["python"],
         "actual interpreter path and byte identity")
    inputs.bind(interpreter, process["interpreter"]["sha256"])
    need(process["implementation"] == result["implementation_inputs"] == implementation,
         "all worker, builder, reader, coordinator and custody source identities")
    for name, identity in implementation.items():
        path = ROOT / "tests/pinned_reference_custody.py" if name == "reference_custody_helper" else HERE / name
        need(old.identity(path) == identity, "complete physical implementation input")
        inputs.bind(path, identity["sha256"])
    for channel in ("stdout", "stderr"):
        raw = inputs.bind(directory / ("reference-process." + channel))
        need(len(raw) == process[channel + "_bytes"] and sha(raw) == process[channel + "_sha256"],
             "complete actual reference output bytes")
        if channel == "stderr":
            need(raw == b"", "empty strict reference stderr")
    expected_stdout = (json.dumps({key: result[key] for key in
        ("status", "cases", "failed_cases", "exact_non_nan", "nan_classification")},
        sort_keys=True) + "\n").encode()
    need(inputs.bind(directory / "reference-process.stdout") == expected_stdout,
         "exact worker numerical output")
    reference_inputs = load_json(out / "reference-inputs.json", inputs)
    need(reference_inputs == result["reference_inputs"]
         and reference_inputs["reference_mode"] == "pytorch"
         and reference_inputs["python_implementation"] == "cpython",
         "complete actual reference input receipt")
    for key, relative in (("original_oracle", "tests/f64_oracle.py"),
                          ("reference_support", "tests/pytorch_oracle.py"),
                          ("custody_helper", "tests/pinned_reference_custody.py")):
        need(reference_inputs[key] == old.identity(ROOT / relative), "original reference source identity")
        inputs.bind(ROOT / relative, reference_inputs[key]["sha256"])

    provenance = result["oracle_provenance"]
    need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
         and all(value is True for value in provenance["checks"].values()),
         "all original eleven strict reference predicates")
    need(load_json(out / "reference-custody/reference-inputs.json", inputs)["original_provenance"] == provenance,
         "same actual original provenance report")
    custody_path = ROOT / "tests/pinned_reference_custody.py"
    custody = builder.module(custody_path, CUSTODY, "packet_exha_independent_custody", inputs.bind)
    capsule = out / "reference-custody"
    receipt_raw = inputs.bind(capsule / "reference-inputs.json", result["reference_custody"])
    receipt = json.loads(receipt_raw)
    actual = receipt["actual_process"]
    need(actual["pid"] == process["pid"] and actual["ppid"] == process["supervisor_pid"]
         and actual["argv"] == argv and actual["cwd"] == process["cwd"]
         and actual["environment"] == process["environment"]
         and actual["python"] == dict(path=str(interpreter), **process["interpreter"])
         and actual["script"] == dict(path=str(HERE / "run.py"), **old.identity(HERE / "run.py"))
         and actual["flags"] == dict(isolated=0, no_site=0, no_user_site=0,
              ignore_environment=0, dont_write_bytecode=1, optimize=0),
         "raw captured reference process equals the supervised process")
    need(actual["python_runtime"]["full_version"] == reference_inputs["python_version"]
         and actual["python_runtime"]["implementation"] == reference_inputs["python_implementation"],
         "complete original Python runtime observation")

    def read(relative, expected=None):
        if relative.startswith("pytorch76/"):
            path = capsule / relative.removeprefix("pytorch76/")
        elif relative == "inputs/runtime/python.bin":
            path = capsule / "reference-inputs/python.bin"
        elif relative.startswith("inputs/repository/"):
            role = relative.removeprefix("inputs/repository/")
            aliases = {"build/pytorch-install.json": "pip-install.json",
                       "build/pytorch-reference-support-install.json": "numpy-pip-install.json"}
            path = capsule / "reference-inputs" / aliases[role] if role in aliases else ROOT / role
        else:
            raise ValueError("unknown original reference evidence role: " + relative)
        return inputs.bind(path, expected)

    reference_proof = custody.read_reference(read,
        dict(oracle_provenance=provenance, allow_unverified_local=False),
        dict(local_observed_oracle=False, paths=dict(repository=str(ROOT))), actual)
    installed_proof = custody.read_wheel_entities(ROOT, capsule, inputs.bind, actual)
    profile_proof = read_profile(out, result, actual, inputs, worker, old)

    index = reference_index = 0
    actual_processes = []

    def invoke(request):
        nonlocal index
        need(index < len(result["native_processes"]), "no missing native invocation")
        name = "native-" + str(index).zfill(4)
        for suffix in ("intent.json", "process.json", "request.bin", "stdout.bin", "stderr.bin"):
            inputs.bind(out / (name + "." + suffix))
        response = inputs.bind(out / (name + ".stdout.bin"))
        observed = support.read_process(out, name, consumer / "f64-native",
                                        request, response, timeout=30)
        need(observed == result["native_processes"][index]
             and observed["supervisor_pid"] == process["pid"],
             "original native request/process order and actual reference parent")
        actual_processes.append(observed)
        index += 1
        return response

    def reference(mode, pairs):
        nonlocal reference_index
        need(reference_index < len(result["references"]) and actual_processes,
             "no missing or pre-native reference batch")
        row = result["references"][reference_index]
        name = "reference-" + str(reference_index).zfill(4)
        raw = inputs.bind(out / (name + ".bin"))
        request = struct.pack("<II", mode, len(pairs)) + b"".join(
            struct.pack("<QQ", x, y) if mode < 4 else struct.pack("<Q", x) for x, y in pairs)
        native_name = actual_processes[-1]["name"]
        need(actual_processes[-1]["request_sha256"] == sha(request),
             "strict reference follows the exact same actual native request")
        need(row == dict(name=name, mode=mode, values=len(pairs), stage="strict55",
                native_name=native_name, request_sha256=sha(request), bytes=len(raw),
                sha256=sha(raw), actual_reference_pid=process["pid"])
             and len(raw) == len(pairs) * 8, "complete original reference batch order and bytes")
        reference_index += 1
        return list(struct.unpack("<" + "Q" * len(pairs), raw))

    rows, comparison = support.comparisons(ROOT, invoke, reference)
    need(len(rows) == 55 and comparison["original_expected_cases"] == 55
         and comparison["original_bad_packet_cases"] == 16
         and comparison["original_comparison_unmodified"] is True,
         "all original55 cases and sixteen malformed-packet assertions replayed")
    need(support.comparable_rows(rows) == support.comparable_rows(result["rows"])
         and comparison == result["original_comparison"]
         and all(("error" in a) == ("error" in b) for a, b in zip(rows, result["rows"])),
         "every original numerical field and exception outcome reconstructed")
    _, reference_function_proof = worker.reference_function({})
    need(reference_function_proof == result["original_reference_function"],
         "whole original Torch reference-function extraction proof")
    need(index == len(result["native_processes"])
         and reference_index == len(result["references"])
         and len({row["pid"] for row in actual_processes}) == index,
         "complete native/reference denominator and distinct actual child identities")
    expected_names = {"native-" + str(i).zfill(4) for i in range(index)}
    for suffix in ("intent.json", "process.json", "request.bin", "stdout.bin", "stderr.bin"):
        need({path.name.removesuffix("." + suffix) for path in out.glob("native-*." + suffix)}
             == expected_names, "complete physical native file inventory")
    need({path.name for path in out.glob("reference-*.bin")}
         == {"reference-" + str(i).zfill(4) + ".bin" for i in range(reference_index)},
         "complete physical reference batch inventory")
    observations = recompute_rne(out, actual_processes, result["references"], inputs)
    need(observations == result["rne_observations"],
         "all independent RNE counts, exact deviations and original failure classification")
    passed = all(row["status"] == "PASS" for row in rows)
    need(result["status"] == ("PASS" if passed else "FAIL")
         and result["failed_cases"] == sum(row["status"] != "PASS" for row in rows)
         and result["exact_non_nan"] == sum(row.get("exact_non_nan", 0) for row in rows)
         and result["nan_classification"] == sum(row.get("nan_classification", 0) for row in rows),
         "exact original strict outcome without RNE reclassification")
    need(result["all_inputs_rechecked"] is result["actual_new_profile_executed"] is True
         and result["original_failed_reports_modified"] is result["original_RNE_implementation_modified"] is False
         and result["standalone46_image_executed"] is result["full_current933_image_executed"] is False
         and result["canonical_credit"] is result["full_pytorch_rewrite_complete"] is False,
         "honest new-profile scope and preserved historical failures")
    need(worker.scripts() == implementation and builder.read_build(consumer) == built,
         "complete source/object/tool chain unchanged after physical replay")
    inputs.recheck()
    return dict(schema="heptatorch.f64-packet-exha-strict55-physical-readback.v1",
        status="PASS" if passed else "FAIL", reference="pytorch", cases=55,
        original_malformed_packet_cases=16, native_processes=index,
        reference_batches=reference_index, report_sha256=sha(report_raw),
        consumer_build_sha256=result["consumer_build_sha256"],
        current_source_sha256=built["current_source_sha256"],
        current_native_sha256=built["current_native_sha256"],
        backend_profile_source_sha256=built["backend_profile_source_sha256"],
        adapter_source_sha256=built["adapter_source_sha256"],
        native_sha256=built["native_sha256"], linked_objects=built["linked_objects"],
        current_objects_verified=len(built["current_units"]),
        complete_original_strict_comparison_replayed=True,
        all_actual_native_request_response_and_EOF_bytes_verified=True,
        original_reference_function=reference_function_proof,
        original_physical_reader_contract_sha256=OLD_READER,
        failed_cases=result["failed_cases"], exact_non_nan=result["exact_non_nan"],
        nan_classification=result["nan_classification"], actual_reference_pid=process["pid"],
        reference_custody=reference_proof, installed_entities=installed_proof,
        measured_profile=profile_proof, rne_observations=observations,
        independent_RNE_JSONL_recomputed=True, original_failures_reclassified=False,
        old_coupled_RNE_or_CPython_qualification_transferred=False,
        all_reader_inputs_unchanged=True, checked_inputs=inputs.records,
        native_or_reference_execution_by_reader=False, compiler_execution_by_reader=False,
        hardware_probe_execution_by_reader=False, canonical_credit=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and not sys.flags.optimize, "original assertions required")
    result = qualify(args.directory.resolve(strict=True))
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(json.dumps({key: result[key] for key in
        ("status", "cases", "failed_cases", "native_processes", "reference_batches",
         "exact_non_nan", "nan_classification", "linked_objects")}, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
