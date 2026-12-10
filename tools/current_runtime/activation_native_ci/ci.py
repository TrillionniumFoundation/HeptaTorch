#!/usr/bin/env python3
"""Fresh cold builds, one complete strict activation suite, and physical replay."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
DEFAULT_ROOT = HERE.parents[2]
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PARENT1020 = "241bdef757c0a1c7785c841ec648190a4d8f779bbb18f13231c55051b71234dc"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
PINS = {
    'tools/current_runtime/integrated_logsigmoid_f32/project.py': 'a377d2eaf48f0955835f3e0af5d1dda5f59f2d6c3d659c791285a515450d4e69',
    'tools/current_runtime/integrated_logsigmoid_f32/build_pair.py': '075ae148418b3f37e59c668a097e06a612a7fa3dff0aeda89d328f2f35d28053',
    'tools/current_runtime/integrated_logsigmoid_f32/make_specs.py': 'b4c28ac53dcb5cd65f6fc84fd08e3993d97fe2aeda5fb6fbcbdef6cb3d4768ce',
    'tools/current_runtime/integrated_logsigmoid_f32/run_matrices.py': 'c5cc2691bda54c95bc00a419851d542e647b9275a6b344119b60f5a0f71dedea',
    'tools/current_runtime/integrated_logsigmoid_f32/derive_main.py': '1f1ba3bd290abbfd4eea604b0e3b8b0f0da0c17572b65a2a012312aed0a56ab9',
    'tools/current_runtime/integrated_logsigmoid_f32/derive_composition.py': '1a2810c94c651a4ca4fa8b2badea72a5f709ebf15e6ba872c6ea0622ea0b7b36',
    'tools/current_runtime/integrated_logsigmoid_f32/derive_resources.py': '92cb60001de93940a6ef50c458d0ab2f286af1a4dcbb83931cffcd3ef673083b',
    'tools/current_runtime/integrated_logsigmoid_f32/qualify_softplus.py': '9c68627d0405b6a5c0add97816eecb9a143a0b3803303c79523b96018420d64f',
    'tools/current_runtime/integrated_logsigmoid_f32/qualify_silu.py': '8c931d0369a469f6423f9871908011ab18e64e3228717c2c45e5424e23c85e0a',
    'tools/current_runtime/integrated_logsigmoid_f32/qualify_logsigmoid.py': '2dabb311f528311e194ed9b87142c69b8230e169eec56f5bc97ce23877b0a858',
    'tools/current_runtime/integrated_logsigmoid_f32/qualify_composition.py': 'c0248818ce95cd77a301d8cee8a9185d5399b1e1400aa368f27f41b367f8a160',
    'tools/current_runtime/integrated_logsigmoid_f32/qualify_lifecycle.py': '95d5090258ff9edebb1d594216af83f51e3b9ccdd48d94c04fd2c6899d692ced',
    'tools/current_runtime/integrated_logsigmoid_f32/qualify_backward_resource.py': '0bd0dcb806b194e0c47d851151b6a2d9af12ca6132cde6153c6ecd6ca4b876f7',
    'tools/current_runtime/integrated_logsigmoid_f32/read_lifecycle.py': '2ef8a357967b818b9fc7b00d53f99474e9078ce8897bb462dd6d1b1e7a15aa11',
    'tools/current_runtime/integrated_logsigmoid_f32/read_backward_resource.py': '37bc98ea80c6a8319d8530f36a33a4f86007f86202cf67c653541045f887bc83',
    "tools/current_runtime/unified_autograd/prepare.py": "2a52dd633d3ab4b8b46952330120cb20e3676ebf8d81e641d69d6d7e37d91904",
    "tools/current_runtime/unified_cpu/qualify.py": "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b",
    "tools/current_runtime/build.py": "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d",
    "tools/current_runtime/softplus_cpu_f32/project.py": "e262028e3ad5aa888c46b46ad14f0db1dd425c0ac9725d5fde8558e58a173a11",
    "tools/current_runtime/integrated_activation_f32/project.py": "ef1eed66c574a5ba55185081c94b3fe208f03891aaf7d1e5e88c702abd2d41be",
    "tools/current_runtime/integrated_activation_f32/build_pair.py": "313367aaaf4ed6a7b6bd4932cb5eba805c064b9d7d6d3655a98c18e67b2764d3",
    "tools/current_runtime/integrated_activation_f32/make_specs.py": "3468133fc7547574fc5d2fcad5cde628764c959ef96cdf8371209ad76cdcb26a",
    "tools/current_runtime/integrated_activation_f32/read_composition.py": "137044abd1b12c64af5b35f1e82827d12b94edbe427de857c40beded4b10c74d",
    "tools/current_runtime/integrated_activation_f32/qualify_softplus.py": "1606c309ae88e121fb42a1886a388f72c530a1f25e9a1a5894c7ac99a721e03b",
    "tools/current_runtime/integrated_activation_f32/qualify_silu.py": "709cb3e709903302bc826a1bb23fb3506f168f9c6f9f4d26f0bb5e3427da8d11",
    "tools/current_runtime/integrated_activation_f32/qualify_composition.py": "0e204b89d09bbf3f6f3b2a3355dd15107a998f10026d02f26f06a37800a1c4c7",
    "tools/current_runtime/logsigmoid_f32/project.py": "09b799588944625382d0559aeca705d316bd15ae82f032dbbf85a7dbadddb25a",
    "tools/current_runtime/logsigmoid_f32/build_pair.py": "c68fa56fcbff6ef3faaf2ce5c3ef90b073baf0a1666efbb3ca930486e03733cb",
    "tools/current_runtime/logsigmoid_f32/make_spec.py": "3ff1d282e04d2622b96a11b35d7ccc78544d69b9c9c87883c2d234007d3f64d0",
    "tools/current_runtime/logsigmoid_f32/read_lifecycle.py": "e3fde9f1b9b9a138e6d61a7c3431152d5892df01b3cd56998b83c6ea3fb06d69",
    "tools/current_runtime/logsigmoid_f32/read_backward_resource.py": "43293ab78cb05d81f5d334e89b336646409954eb66042e610bab25cd422c95ff",
    "tools/current_runtime/logsigmoid_f32/qualify_main.py": "c8c7fd8d1e1dcc4085d387999a69d674ac0880f4c4cea86c87a586e4061f5c60",
    "tools/current_runtime/logsigmoid_f32/qualify_lifecycle.py": "a02fc244988c66ec40c82be9d91691be1432665f6217085124b5916f70ee57f4",
    "tools/current_runtime/logsigmoid_f32/qualify_backward_resource.py": "f3b02eb488601fc929dbbf1a78e72cab5d081ed96b0ac9eab67f1127c06551db",
    "tools/current_runtime/activation_matrix_execution/run.py": "4ec9151f1ee53648ef4216a8696bea1563a187b7a7536e4ee2312b4d81978b65",
    "tools/current_runtime/activation_matrix_execution/run_local.py": "bb4676f10376cd086a3e7342d520bbb8813da68ec9aa35f598a48066078cd394",
    "tools/current_runtime/activation_matrix_execution/read_main_local.py": "e2426da4ffff5659f4d0a15ad41e19135416818a52250d220731ec4c5b4ffb8a",
    "tools/current_runtime/activation_matrix_execution/verify_local_derivation.py": "e77b1658f3bdab57e5abe6acf788291103b40693edda8c450008fc6e8af8a7d3",
    "tools/current_runtime/activation_matrix_execution/controls.py": "e6fd56785b66086bb5c37fa0f1c5362996d1b90302e004c318652e35ab61480e",
    "tools/archive_evidence.py": "5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796",
    "tests/pinned_reference_custody.py": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e",
    "compatibility/pytorch-oracle-lock.json": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944",
    "compatibility/pytorch-reference-requirements.txt": "cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89",
}
CANDIDATES = {
    "integrated1027": dict(package="integrated_activation_f32", functions=1027,
        source="43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4",
        image="39a4f537c6f803f55ead4d2f22d3208d3f76497b4954e200c0205630d580ee62"),
    "logsigmoid1029": dict(package="logsigmoid_f32", functions=1029,
        source="f57a127a2dea80fbb9877dde2a5d7db9d04e7482c5bb33572ed63ca050091864",
        image="c3cf04c1670c1de8babe8e0a6b0bf2be2a16ce56fdd635987d4a6591d1af3527"),
    "integrated1036": dict(package="integrated_logsigmoid_f32", functions=1036,
        source="97fb2d9369920ee6f44755f1f1c5b819e1d8bd71a1c7531e39a60d07028f7105",
        image="f466f87ecf57820ea63a4573bfe0eb1a97b70e69454d79cdff88ac8501cc0e56"),
}
SUITES = {
    "integrated-softplus": dict(candidate="integrated1027", component="softplus", kind="main",
        expected=dict(status="PASS_STRICT_MAIN_MATRIX_ONLY", cases=2984, first_backwards=2216)),
    "integrated-silu": dict(candidate="integrated1027", component="silu", kind="main",
        expected=dict(status="PASS_STRICT_MAIN_MATRIX_ONLY", cases=820, first_backwards=772)),
    "integrated-composition": dict(candidate="integrated1027", component="composition", kind="main",
        expected=dict(status="PASS_STRICT_MAIN_MATRIX_ONLY", cases=450, first_backwards=450)),
    "logsigmoid-main": dict(candidate="logsigmoid1029", component="main", kind="main",
        expected=dict(status="PASS_STRICT_MAIN_MATRIX_ONLY", cases=2376, first_backwards=1192,
                      direct_leaf_cases=928)),
    "logsigmoid-lifecycle": dict(candidate="logsigmoid1029", component="lifecycle", kind="lifecycle",
        expected=dict(status="PASS_LIFECYCLE_DTYPE_AND_FORWARD_RESOURCE_ONLY",
                      lifecycle_cases=29, real_forward_resource_cases=1,
                      additional_transactional_saved_free_controls=3, partial_saved_free_controls=3)),
    "logsigmoid-backward-resource": dict(candidate="logsigmoid1029", component="backward-resource",
        kind="backward-resource", expected=dict(status="PASS_ACTUAL_TRANSACTIONAL_BACKWARD_OOM")),
    "unified-softplus": dict(candidate="integrated1036", component="softplus", kind="main",
        expected=dict(status="PASS_STRICT_MAIN_MATRIX_ONLY", cases=2984, first_backwards=2216)),
    "unified-silu": dict(candidate="integrated1036", component="silu", kind="main",
        expected=dict(status="PASS_STRICT_MAIN_MATRIX_ONLY", cases=820, first_backwards=772)),
    "unified-logsigmoid": dict(candidate="integrated1036", component="logsigmoid", kind="main",
        expected=dict(status="PASS_STRICT_MAIN_MATRIX_ONLY", cases=2376, first_backwards=1192,
                      direct_leaf_cases=928)),
    "unified-composition": dict(candidate="integrated1036", component="composition", kind="main",
        expected=dict(status="PASS_STRICT_MAIN_MATRIX_ONLY", cases=804, first_backwards=804,
                      original_exact_compositions=180, preserved_previous_cases=450, logsigmoid_cases=354)),
    "unified-lifecycle": dict(candidate="integrated1036", component="lifecycle", kind="lifecycle",
        expected=dict(status="PASS_LIFECYCLE_DTYPE_AND_FORWARD_RESOURCE_ONLY", lifecycle_cases=29,
                      additional_transactional_saved_free_controls=3, partial_saved_free_controls=3,
                      real_forward_resource_cases=1)),
    "unified-backward-resource": dict(candidate="integrated1036", component="backward-resource",
        kind="backward-resource", expected=dict(status="PASS_ACTUAL_TRANSACTIONAL_BACKWARD_OOM")),
}


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def complete_read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "canonical regular single-link input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda row: (row.st_dev, row.st_ino, row.st_size, row.st_mode, row.st_mtime_ns, row.st_ctime_ns)
    need(key(before) == key(after), "input changed during complete read: " + str(path))
    need(expected is None or sha(raw) == expected, "pinned complete input: " + str(path))
    return raw


def module(path, name, raw):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def source_inputs(repository, suite_name):
    """Bind existing producers/readers and their complete unchanged source closures."""
    watched = {repository / name: complete_read(repository / name, digest)
               for name, digest in PINS.items()}
    watched[Path(__file__).resolve()] = complete_read(Path(__file__).resolve())
    candidate = CANDIDATES[SUITES[suite_name]["candidate"]]
    path = repository / "tools/current_runtime" / candidate["package"] / "project.py"
    projector = module(path, "activation_ci_selected_projector", watched[path])
    for path, raw in projector.verify_inputs().items():
        need(path not in watched or watched[path] == raw, "one complete source identity")
        watched[path] = raw
    return watched


def freeze(output, watched):
    target = output / "source-inputs"
    target.mkdir()
    manifest = {}
    for path, raw in watched.items():
        digest = sha(raw)
        snapshot = target / (digest + ".bin")
        if snapshot.exists():
            need(snapshot.read_bytes() == raw, "complete duplicate source snapshot")
        else:
            snapshot.write_bytes(raw)
            snapshot.chmod(0o400)
        manifest[str(path)] = dict(bytes=len(raw), sha256=digest,
            mode=stat.S_IMODE(path.stat().st_mode), snapshot=str(snapshot.relative_to(output)))
    save(output / "source-input-manifest.json", manifest)
    return manifest


def stage(repository, output, processes, label, command, timeout):
    """Keep actual failures and streams; never turn an interrupted stage into PASS."""
    command = [str(value) for value in command]
    stdout = output / "logs" / (label + ".stdout")
    stderr = output / "logs" / (label + ".stderr")
    started = time.monotonic()
    print(json.dumps(dict(stage=label, status="RUNNING", timeout_seconds=timeout)), flush=True)
    row = dict(stage=label, argv=command, cwd=str(repository), timeout_seconds=timeout,
               started=False, timed_out=False)
    try:
        with stdout.open("xb") as out, stderr.open("xb") as err:
            child = subprocess.Popen(command, cwd=repository, stdin=subprocess.DEVNULL,
                stdout=out, stderr=err, start_new_session=True)
            row.update(started=True, pid=child.pid)
            try:
                child.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                row["timed_out"] = True
                os.killpg(child.pid, signal.SIGTERM)
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    child.wait()
            row["exit_code"] = child.returncode
    finally:
        row["seconds"] = time.monotonic() - started
        for channel, path in (("stdout", stdout), ("stderr", stderr)):
            if path.is_file():
                raw = path.read_bytes()
                row[channel + "_bytes"] = len(raw)
                row[channel + "_sha256"] = sha(raw)
        processes.append(row)
        save(output / "logs" / (label + ".process.json"), row)
    if row["timed_out"] or row.get("exit_code") != 0:
        if stderr.is_file():
            print(stderr.read_bytes()[-16000:].decode("utf-8", errors="replace"), file=sys.stderr)
        raise RuntimeError("actual stage failed; original evidence retained: " + label)
    print(json.dumps(dict(stage=label, status="EXITED", exit_code=0,
                          seconds=row["seconds"])), flush=True)


def prepared_parent(repository, prepared, output, watched, candidate_name):
    """Use the actual fixed858 paths produced by the pinned preparation driver."""
    report_path = prepared / "preparation.json"
    report_raw = complete_read(report_path)
    report = json.loads(report_raw)
    need(report["status"] == "PASS_NATIVE_BUILDS_ONLY" and report["profile"] == "fixed"
         and report["functions"] == 858 and report["source_sha256"] == FIXED858
         and report["two_candidate_cold_builds_match"] is True
         and report["all_parent_application_objects_cold_built"] is True
         and report["runtime_qualified"] is False, "actual complete fixed858 preparation")
    fixed_source = prepared / "candidate/aggregate.hepta"
    compiler = prepared / "inputs/stack-module-compiler"
    linker = prepared / "inputs/generator-session-linker"
    fixed = complete_read(fixed_source, FIXED858)
    watched.update({report_path: report_raw, fixed_source: fixed,
                    compiler: complete_read(compiler, COMPILER), linker: complete_read(linker, LINKER)})
    common_path = repository / "tools/current_runtime/unified_cpu/qualify.py"
    common = module(common_path, "activation_ci_original_build_admission", watched[common_path])
    builds = []
    for name in ("candidate", "second"):
        build, inputs = common.admit_build(repository, prepared / name / "native")
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["source_sha256"] == FIXED858
             and build["functions"] == 858 and build["native_sha256"] == report["native_sha256"]
             and build["objects_reused"] is False and build["all_inputs_unchanged"] is True,
             "original physical admission of each actual fixed858 cold build")
        for path, raw in inputs.items():
            need(path not in watched or watched[path] == raw, "same fixed858 physical input")
            watched[path] = raw
        builds.append(build)
    need(builds[0]["units"] == builds[1]["units"], "same complete two fixed858 source/object records")
    first, second = [prepared / name / "native/heptatorch" for name in ("candidate", "second")]
    need(complete_read(first) == complete_read(second), "entire two fixed858 native images equal")
    need((first.stat().st_dev, first.stat().st_ino) != (second.stat().st_dev, second.stat().st_ino),
         "two independent fixed858 output files")
    unified = candidate_name == "integrated1036"
    parent_package = "integrated_activation_f32" if unified else "softplus_cpu_f32"
    parent_source = CANDIDATES["integrated1027"]["source"] if unified else PARENT1020
    parent_functions = 1027 if unified else 1020
    parent_path = repository / "tools/current_runtime" / parent_package / "project.py"
    parent = module(parent_path, "activation_ci_exact_parent_projection", watched[parent_path])
    source = parent.project(fixed)
    need(sha(source) == parent_source, "entire exact declared parent source")
    proof = parent.verify_complete(fixed, source)
    need(proof["complete_source_inverse_chain_verified"] is True
         and proof["functions"] == parent_functions, "whole fixed858-to-exact-parent inverse")
    directory = output / ("parent" + str(parent_functions))
    directory.mkdir()
    (directory / "aggregate.hepta").write_bytes(source)
    save(directory / "source-proof.json", proof)
    return directory / "aggregate.hepta", fixed_source, compiler, linker


def reader_path(repository, suite):
    runtime = repository / "tools/current_runtime"
    if suite["component"] == "composition":
        return runtime / "integrated_activation_f32/read_composition.py"
    if suite["kind"] == "main":
        return runtime / "activation_matrix_execution/read_main_local.py"
    package = "integrated_logsigmoid_f32" if suite["candidate"] == "integrated1036" else "logsigmoid_f32"
    return runtime / package / ("read_" + suite["kind"].replace("-", "_") + ".py")


def execute(args, watched, processes):
    repository, output = args.repository, args.output
    runtime = repository / "tools/current_runtime"
    execution = runtime / "activation_matrix_execution"
    suite = SUITES[args.suite]
    candidate = CANDIDATES[suite["candidate"]]
    package = runtime / candidate["package"]
    core = [sys.executable, "-I", "-S", "-B"]
    parent, fixed, compiler, linker = prepared_parent(repository, args.prepared_runtime, output, watched,
                                                     suite["candidate"])
    manifest = freeze(output, watched)
    stage(repository, output, processes, "local-reader-source-inverse",
          [*core, execution / "verify_local_derivation.py"], 180)
    stage(repository, output, processes, "supervisor-corruption-controls",
          [*core, execution / "controls.py", "--expected-supervisor-sha256",
           PINS["tools/current_runtime/activation_matrix_execution/run.py"],
           "--output", output / "supervisor-controls"], 180)
    pair = output / "cold-pair"
    stage(repository, output, processes, "source-controls-and-two-cold-builds",
          [*core, package / "build_pair.py", "--parent-source", parent,
           "--fixed858-source", fixed, "--compiler", compiler, "--linker", linker,
           "--output", pair], 7500)
    cold = json.loads(complete_read(pair / "report.json"))
    need(cold["status"] == "PASS_TWO_COLD_BUILDS_ONLY" and cold["functions"] == candidate["functions"]
         and cold["source_sha256"] == candidate["source"] and cold["native_sha256"] == candidate["image"]
         and cold["objects_reused"] is False and cold["native_runtime_executed"] is False,
         "new actual cold pair has the exact declared source and ELF")
    matrices = output / "matrices"
    if suite["candidate"] in ("integrated1027", "integrated1036"):
        stage(repository, output, processes, "freeze-execution-spec",
              [*core, package / "make_specs.py", "--build-pair", pair,
               "--oracle-python", args.oracle_python, "--oracle-lock", args.oracle_lock,
               "--components", suite["component"], "--output", matrices], 180)
        spec_path = matrices / "specs" / (suite["component"] + ".json")
    else:
        spec_path = matrices / "specs" / (suite["component"] + ".json")
        stage(repository, output, processes, "freeze-execution-spec",
              [*core, package / "make_spec.py", "--kind", suite["component"], "--pair", pair,
               "--python", args.oracle_python, "--oracle-lock", args.oracle_lock,
               "--run-output", matrices / suite["component"], "--output", spec_path,
               "--timeout-seconds", "7200"], 180)
    spec_raw = complete_read(spec_path)
    spec = json.loads(spec_raw)
    live = matrices / suite["component"]
    outer = output / "outer-process"
    readback = output / "independent-readback"
    need(spec["functions"] == candidate["functions"] and spec["source_sha256"] == candidate["source"]
         and spec["native_sha256"] == candidate["image"] and spec["kind"] == suite["kind"]
         and all(spec["expected_report_fields"].get(key) == value for key, value in suite["expected"].items()),
         "unchanged full suite denominator and exact source/image")
    stage(repository, output, processes, "strict-native-and-pytorch-execution",
          [*core, execution / "run_local.py", "--spec", spec_path,
           "--expected-spec-sha256", sha(spec_raw), "--output", live, "--process-output", outer,
           "--expected-wrapper-sha256", PINS["tools/current_runtime/activation_matrix_execution/run_local.py"]],
          spec["timeout_seconds"] + 900)
    terminal_raw = complete_read(outer / "process.json")
    terminal = json.loads(terminal_raw)
    reader = reader_path(repository, suite)
    reader_raw = complete_read(reader, PINS[reader.relative_to(repository).as_posix()])
    stage(repository, output, processes, "independent-complete-physical-replay",
          [*core, reader, "--directory", live, "--spec", spec_path,
           "--expected-seal-sha256", sha(complete_read(live / "seal.json")),
           "--expected-reader-sha256", sha(reader_raw),
           "--outer-terminal-status", outer / "process.json",
           "--expected-outer-run-id", terminal["run_id"],
           "--expected-outer-terminal-sha256", sha(terminal_raw),
           "--outer-stdout", outer / "stdout.log", "--outer-stderr", outer / "stderr.log",
           "--expected-outer-stdout-sha256", sha(complete_read(outer / "stdout.log")),
           "--expected-outer-stderr-sha256", sha(complete_read(outer / "stderr.log")),
           "--output", readback], 7200)
    produced = json.loads(complete_read(live / "qualification/report.json"))
    replay = json.loads(complete_read(readback / "report.json"))
    need(all(produced.get(key) == value for key, value in suite["expected"].items()),
         "every declared original producer denominator passed")
    expected_replay = ("PASS_ORIGINAL_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY" if suite["kind"] == "main"
                       else "PASS_SAVED_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY")
    need(replay["status"] == expected_replay and replay["source_sha256"] == candidate["source"]
         and replay["native_sha256"] == candidate["image"] and replay["functions"] == candidate["functions"]
         and replay["all_original_requests_responses_and_owner_bytes_consumed"] is True
         and replay["complete_prespawn_source_and_terminal_evidence_census_verified"] is True
         and replay["native_executed_by_reader"] is False and replay["Torch_executed_by_reader"] is False,
         "independent reader consumed the entire successful original physical and numerical evidence")
    if suite["kind"] == "main":
        need(all(replay[key] == suite["expected"][key] for key in ("cases", "first_backwards")),
             "full original case and backward denominator independently replayed")
    need(all(complete_read(path) == raw for path, raw in watched.items()), "all original source/tool inputs unchanged")
    report = dict(schema="heptatorch.activation-native-ci.v1",
        status="PASS_DECLARED_ACTIVATION_SUITE_AND_INDEPENDENT_REPLAY",
        suite=args.suite, candidate=suite["candidate"], functions=candidate["functions"],
        source_sha256=candidate["source"], native_sha256=candidate["image"],
        expected_report_fields=suite["expected"], producer_status=produced["status"], reader_status=replay["status"],
        cold_report_sha256=sha(complete_read(pair / "report.json")), execution_spec_sha256=sha(spec_raw),
        producer_report_sha256=sha(complete_read(live / "qualification/report.json")),
        independent_report_sha256=sha(complete_read(readback / "report.json")),
        native_processes=replay["native_processes"], frames=replay["frames"],
        complete_source_inverse_and_two_actual_cold_builds_verified=True,
        strict_pinned_pytorch_reference_executed=True, complete_independent_physical_replay=True,
        source_inputs=manifest, all_source_inputs_unchanged=True, processes=processes,
        original_failures_reclassified=False, other_suite_qualification_transferred=False,
        canonical_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "suite", "source_sha256", "native_sha256",
                                                  "producer_status", "reader_status")}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--suite", choices=tuple(SUITES), required=True)
    for name in ("prepared-runtime", "oracle-python", "oracle-lock", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated unoptimized stdlib CI driver")
    args.repository = args.repository.resolve(strict=True)
    args.prepared_runtime = args.prepared_runtime.resolve(strict=True)
    # Retain the venv spelling: resolving its Python symlink would discard the venv.
    args.oracle_python = args.oracle_python.absolute()
    need(args.oracle_python.is_file() and args.oracle_python.parent.name == "bin"
         and (args.oracle_python.parent.parent / "pyvenv.cfg").is_file(), "actual strict oracle virtual environment")
    args.oracle_lock = args.oracle_lock.resolve()
    args.output = args.output.resolve()
    need(not args.output.exists() and not args.output.is_relative_to(args.repository)
         and not args.output.is_relative_to(args.prepared_runtime)
         and not args.prepared_runtime.is_relative_to(args.output), "fresh separate external CI evidence directory")
    args.output.mkdir(parents=True)
    (args.output / "logs").mkdir()
    processes = []
    try:
        watched = source_inputs(args.repository, args.suite)
        execute(args, watched, processes)
    except BaseException:
        save(args.output / "failure.json", dict(status="FAIL", suite=args.suite,
            traceback=traceback.format_exc(), processes=processes,
            original_failures_reclassified=False, full_pytorch_rewrite_complete=False))
        raise


if __name__ == "__main__":
    main()
