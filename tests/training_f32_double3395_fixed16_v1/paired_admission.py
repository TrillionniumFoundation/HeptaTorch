"""Independently read the complete, actual double3395 paired build.

The public entry accepts the OUTER root containing controller/, config.json,
and build/. It executes only the two frozen read-only source admissions.
It never runs a compiler, linker, native application, or Torch collector.
"""
import hashlib
import importlib.util
import json
import stat
import sys
from pathlib import Path

SOURCE = dict(bytes=11117974, sha256="efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890")
PARENT = dict(bytes=11117679, sha256="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9")
PARENT_NATIVE = dict(bytes=12525568, sha256="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7")
PAIR = dict(bytes=256970, sha256="4ebfd77448a5220e2d1d289e1601745cfee07ab1b84001a6bff464870fd62d6e")
COMPLETION = dict(bytes=229891, sha256="d7c6f8807e65bca9626bcab101771cb23f357a5460d3cd8bc6edaf96e109edd1")
OLD_CONFIG = Path("/tmp/HeptaTorch-portable-f32-tanh-vjp-native-H-v1/native/config.json")
OLD_CONFIG_PIN = dict(bytes=5067, sha256="1e577cab12711c31a5d162ed3d9e8cc72d486a938c0f8e8b0f46e441f62ddcd2")
SUPERVISOR = dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
RESOURCE = dict(bytes=7709, sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3")
COLD_FILES = {
    "README.md": {
        "bytes": 1344,
        "sha256": "572bd701998d1d00ab93d6798c0eeeca5e057de95c4053e8c35b8e6cf3c7f364"
    },
    "basis-run-fma.py": {
        "bytes": 12163,
        "sha256": "2d52bc4e5f3d9927561df98a96d89a6037966d0da5ee00216df4ee1951a2c881"
    },
    "builder-lock.json": {
        "bytes": 2236,
        "sha256": "d1a84e6420dcc20395375d4b2be83de0c4c1f6c4a836b7a6dcda5459d00f09e7"
    },
    "controller-inverse.json": {
        "bytes": 2099,
        "sha256": "5435791295e03aabc793a4d0184af5e9b47e8ad56645fd33e5db25cfaa99397c"
    },
    "double_admission.py": {
        "bytes": 7353,
        "sha256": "81d51e426b469b8bb1a57e5f48eb45251395940fc03b85bdc75e9c8fb08d01ea"
    },
    "inputs-lock.json": {
        "bytes": 1165,
        "sha256": "fbb6752d8dbed16522bc025fd7829139589d7ee74af57ee89b36439ed86aa214"
    },
    "policy.json": {
        "bytes": 657,
        "sha256": "c27aaa24b0dffd7adac11875d8ef821d4dbc86befe936c6747a82fd6d5cb0da0"
    },
    "run.py": {
        "bytes": 12839,
        "sha256": "12c64ea63b79f75ecd1a7b5a5254a1b7806c98c1e2925d96bc843a27f667e502"
    },
    "source_admission.py": {
        "bytes": 5814,
        "sha256": "09d3377467a9cb79e96fb872eee8a0044ad40e9707e8ac2b266f48a5960effa7"
    }
}
FLAGS_FALSE = ("native_application_executed", "Torch_executed",
               "numerical_qualification_transferred", "full_pytorch_rewrite_complete",
               "parent_producers_regenerated_here", "previous_numerical_qualification_transferred")
FLAGS_TRUE = ("new_native_identity_from_two_complete_builds", "old_FMA_exact_image_checked_as_parent",
              "complete_products_identical", "complete_products_and_reports_reread_after_both_builds",
              "complete_frozen_builder_copies", "all_inputs_unchanged",
              "complete841_checkout_source_inputs_checked", "complete825_checkout_source_inputs_checked",
              "all_original759_source_inputs_preserved", "all_four_actual_source_processes_and_streams_checked",
              "both_actual_successor_source_processes_and_streams_checked")
BAD_PROCESS = ("timed_out", "error", "execution_error", "resource_violation", "forced_cleanup",
               "cleanup_errors", "terminated_process_groups", "running_descendants_after_cleanup")
LIMITS = dict(blocks=2560, blocks_per_function=256, functions=256, image_bytes=16777216,
              instructions=8192, link_bytes=33554432, object_bytes=1048576, objects=64,
              parameters=16, results=3, source_bytes=1048576, stack_bytes=8388608,
              stack_path_bytes=8384512, stack_reserve_bytes=4096)
RESOURCE_LIMITS = dict(schema="heptatorch.f32-double3395.paired-resource.v1",
                      startup_disk_bytes=8 << 30, disk_reserve_bytes=2 << 30,
                      startup_memory_bytes=3 << 30, memory_reserve_bytes=2 << 30,
                      group_output_cap_bytes=4 << 30, stop_before_group_bytes=3584 << 20,
                      sample_interval_seconds=2, timeout_seconds=3600)


def _process(row, need, label, pid=False):
    need(row["started"] is True and type(row["exit_code"]) is int and row["exit_code"] == 0 and
         row["stdout_EOF"] is True and row["stderr_EOF"] is True and row["stderr_bytes"] == 0 and
         not any(row.get(name) for name in BAD_PROCESS), "complete original process: " + label)
    if pid:
        need(type(row["pid"]) is int and row["pid"] > 0, "actual positive PID: " + label)


def _controller_inverse(files, pin, need):
    inverse = json.loads(files["controller-inverse.json"])
    original, current = files["basis-run-fma.py"], files["run.py"]
    need(pin(original) == inverse["original"] == COLD_FILES["basis-run-fma.py"] and
         pin(current) == inverse["derived"] == COLD_FILES["run.py"] and
         len(inverse["edits"]) == 4, "whole frozen four-edit cold controller")
    forward = original
    for edit in inverse["edits"]:
        old, new = edit["before"].encode(), edit["after"].encode()
        need(forward.count(old) == edit["count"], "whole controller forward cardinality")
        forward = forward.replace(old, new)
    restored = current
    for edit in reversed(inverse["edits"]):
        old, new = edit["before"].encode(), edit["after"].encode()
        need(restored.count(new) == edit["count"], "whole controller inverse cardinality")
        restored = restored.replace(new, old)
    need(forward == current and restored == original and inverse["whole_original_inverse"] is True and
         inverse["original_process_tool_SSA_partition_Owner_product_and_resource_limits_preserved"] is True and
         inverse["new_native_identity_requires_two_complete_independent_builds"] is True and
         inverse["numerical_qualification_transferred"] is False, "entire original cold controller restored")
    return inverse


def admit(paired_root, expected_native, read, pin, need):
    """Return a deterministic complete record suitable for before/after comparison.

    paired_root is the OUTER directory, not its build/ child. expected_native
    is the complete {bytes, sha256} identity from the actual completed pair.
    The caller's read/pin/need remain active for every complete file read.
    """
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated, checked, no-bytecode complete paired reader")
    outer = Path(paired_root)
    need(outer.is_absolute() and ".." not in outer.parts, "absolute actual paired root")
    need(isinstance(expected_native, dict) and set(expected_native) == {"bytes", "sha256"} and
         type(expected_native["bytes"]) is int and expected_native["bytes"] > 0 and
         isinstance(expected_native["sha256"], str) and len(expected_native["sha256"]) == 64 and
         all(c in "0123456789abcdef" for c in expected_native["sha256"]),
         "complete explicitly observed new native identity")
    need(expected_native != PARENT_NATIVE, "new double image is distinct from the FMA parent")
    paired, package = outer / "build", outer / "controller"
    ledger, modes, stable = {}, {}, {}
    stat_fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

    def bind(path, wanted=None):
        path = Path(path)
        need(path.is_absolute() and ".." not in path.parts, "absolute complete physical input")
        first = path.lstat()
        need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1 and not path.is_symlink(),
             "ordinary single-link complete file " + str(path))
        raw = read(path)
        last = path.lstat()
        need(isinstance(raw, bytes) and len(raw) == first.st_size and
             all(getattr(first, k) == getattr(last, k) for k in stat_fields),
             "stable complete file read " + str(path))
        identity = pin(raw)
        need(identity == dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()),
             "independent complete-byte identity " + str(path))
        if wanted is not None:
            need(identity == {k: wanted[k] for k in ("bytes", "sha256")},
                 "entire expected file " + str(path))
        key = str(path)
        physical = tuple(getattr(last, k) for k in stat_fields)
        need(ledger.setdefault(key, identity) == identity and
             modes.setdefault(key, stat.S_IMODE(last.st_mode)) == stat.S_IMODE(last.st_mode) and
             stable.setdefault(key, physical) == physical, "unchanged complete physical input " + key)
        return raw

    def load(name, path):
        raw = bind(path)
        spec = importlib.util.spec_from_file_location(name, path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[name] = value
        spec.loader.exec_module(value)
        need(bind(path) == raw, "whole frozen reader unchanged after import")
        return value

    def inventory(directory, exclude_report=False):
        d = Path(directory)
        need(stat.S_ISDIR(d.lstat().st_mode) and not d.is_symlink(), "ordinary complete inventory root")
        result = {}
        for path in sorted(d.rglob("*")):
            item = path.lstat()
            need(not path.is_symlink(), "no indirect product or directory")
            if stat.S_ISDIR(item.st_mode):
                continue
            need(stat.S_ISREG(item.st_mode) and item.st_nlink == 1, "only complete regular single-link products")
            raw = bind(path)
            if not (exclude_report and path == d / "build.json"):
                result[path.relative_to(d).as_posix()] = dict(mode=stat.S_IMODE(item.st_mode), **pin(raw))
        return result

    bind(Path(__file__).resolve())
    need(stat.S_ISDIR(package.lstat().st_mode) and not package.is_symlink() and
         {p.name for p in package.iterdir()} == set(COLD_FILES), "all and only nine frozen cold files")
    files = {name: bind(package / name, wanted) for name, wanted in COLD_FILES.items()}
    need(all(modes[str(package / name)] == 0o644 for name in COLD_FILES), "all original cold source modes")
    lock = json.loads(files["inputs-lock.json"])
    need(lock["schema"] == "heptatorch.f32-double3395.cold-inputs.v1" and
         lock["files"] == {k: v for k, v in COLD_FILES.items() if k != "inputs-lock.json"},
         "entire exact nine-file cold closure")
    controller_inverse = _controller_inverse(files, pin, need)
    policy = json.loads(files["policy.json"])
    need(policy["source"] == SOURCE and policy["parent_source"] == PARENT and
         policy["parent_native"] == PARENT_NATIVE and policy["functions"] == 3395 and
         policy["units"] == 29 and policy["products_per_build"] == 94 and
         policy["numerical_qualification_transferred"] is False and
         policy["full_pytorch_rewrite_complete"] is False, "fixed source and complete cold population")

    old = json.loads(bind(OLD_CONFIG, OLD_CONFIG_PIN))
    config_raw = bind(outer / "config.json")
    config = json.loads(config_raw)
    wanted_config = dict(old)
    wanted_config.update(output=str(paired),
                         double_source_root="/tmp/HeptaTorch-f32-double3395-source-H-v1",
                         double_completion_report="/tmp/HeptaTorch-f32-double3395-source-completion-H-v1/report.json",
                         parent_native="/tmp/HeptaTorch-portable-f32-tanh-vjp-native-H-v1/native/build/native-first/heptatorch")
    need(config == wanted_config, "all original config fields retained with only four explicit path updates")
    fixed = json.loads(files["builder-lock.json"])
    need(all(config[k] == fixed[k] for k in ("builder_pins", "tool_pins")) and
         len(config["builder_pins"]) == 8 and config["source_pin"] == PARENT and
         config["expected_native"] == PARENT_NATIVE, "entire same-byte original builder and native tools")
    need(all(isinstance(config[k], str) and Path(config[k]).is_absolute()
             for k in ("builder", "compiler", "linker", "supervisor", "source_repository")),
         "explicit complete physical source and tool paths")
    pair_raw = bind(paired / "report.json", PAIR)
    pair = json.loads(pair_raw)
    need(pair["schema"] == "heptatorch.f32-double3395.paired-cold.v1" and
         pair["status"] == "PASS_COMPLETE_PAIRED_COLD_BUILD" and pair["functions"] == 3395 and
         pair["source"] == SOURCE and pair["native"] == expected_native and
         pair["partition_units"] == 29 and pair["product_count"] == 94,
         "actual complete double pair and explicit new image")
    need(all(pair[k] is True for k in FLAGS_TRUE) and all(pair[k] is False for k in FLAGS_FALSE),
         "every original complete cold and qualification-scope predicate")

    # Reconstruct the original driver's entire input set; extra/missing entries fail.
    recorded = {str(outer / "config.json"): pin(config_raw),
                str(package / "run.py"): COLD_FILES["run.py"],
                str(package / "builder-lock.json"): COLD_FILES["builder-lock.json"]}
    parent = bind(config["source"], PARENT)
    parent_proof_raw = bind(config["source_report"], config["source_report_pin"])
    parent_proof = json.loads(parent_proof_raw)
    need(parent_proof["status"] == "PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY" and
         parent_proof["functions"] == 3395 and parent_proof["source"] == PARENT and
         parent_proof["all_complete_inputs_unchanged"] is True, "complete actual original FMA source")
    graft = parent_proof["graft"]
    need(all(graft[k] is True for k in ("whole_parent_inverse", "all3394_other_functions_unchanged",
                                       "whole_original_vjp_inverse", "sigmoid_block_unchanged",
                                       "outer_gradient_multiply_unchanged")) and
         parent_proof["complete_existing_fmaf_closure"] and
         len(parent_proof["corruption_controls"]) == 8 and
         all(x["status"] == "PASS_EXPECTED_REJECTION" for x in parent_proof["corruption_controls"]),
         "whole parent inverse, scalar closure, and eight genuine source controls")
    recorded[config["source"]] = pin(parent)
    recorded[config["source_report"]] = pin(parent_proof_raw)
    path = package / "source_admission.py"
    recorded[str(path)] = pin(bind(path, COLD_FILES[path.name]))
    portable = load("double3395_reader_complete_portable_source", path)
    portable_custody = portable.admit(config, parent_proof, parent, recorded, bind, pin, need)
    need(portable_custody == pair["portable_custody"], "whole original portable custody independently reproduced")
    need(len(config["source_producer_inputs"]) == 9, "all nine actual FMA source files")
    for relative, wanted in config["source_producer_inputs"].items():
        rel = Path(relative)
        need(not rel.is_absolute() and ".." not in rel.parts, "safe complete source-producer path")
        path = Path(config["source_repository"]) / rel
        bind(path, wanted)
        recorded[str(path)] = wanted
    for mapping in ("inputs", "parents"):
        for path, wanted in parent_proof[mapping].items():
            bind(path, wanted)
            recorded[path] = wanted
    path = package / "double_admission.py"
    recorded[str(path)] = pin(bind(path, COLD_FILES[path.name]))
    double = load("double3395_reader_complete_double_source", path)
    bind(config["double_completion_report"], COMPLETION)
    source, source_proof_raw, double_custody = double.admit(config, parent, recorded, bind, pin, need)
    need(pin(source) == SOURCE and double_custody == pair["double_source_admission"] and
         pin(source_proof_raw) == pair["source_report"],
         "entire original double source, twenty-file provenance, and corrected 1189-byte fused VJP")
    recorded[config["supervisor"]] = pin(bind(config["supervisor"], SUPERVISOR))
    for name in ("compiler", "linker"):
        recorded[config[name]] = pin(bind(config[name], config["tool_pins"][name]))
    builder = paired / "builder"
    for relative, wanted in config["builder_pins"].items():
        rel = Path(relative)
        need(not rel.is_absolute() and ".." not in rel.parts, "safe complete original builder path")
        for base in (Path(config["builder"]), builder):
            path = base / rel
            recorded[str(path)] = pin(bind(path, wanted))
        need(modes[str(builder / rel)] == 0o644, "actual complete copied builder mode")
    for name, raw in (("aggregate.hepta", source), ("source-admission.json", source_proof_raw)):
        path = paired / "composed" / name
        need(bind(path, pin(raw)) == raw, "entire source proof copied without projection")
        recorded[str(path)] = pin(raw)
    need(pair["inputs"] == recorded == json.loads(bind(paired / "inputs.json")),
         "exact independently reconstructed complete cold input set and every physical path")
    need(pair["builder_pins"] == config["builder_pins"] and
         pair["explicit_same_byte_path_relocations"] ==
         {key: dict(original=fixed[key], current=config[key])
          for key in ("builder", "compiler", "linker", "supervisor")},
         "all original frozen builder identities and explicit same-byte relocations")

    partition_dir = paired / "partition"
    partition_raw = bind(partition_dir / "partition.json", pair["partition"])
    partition = json.loads(partition_raw)
    need(partition["schema"] == "heptatorch.complete-runtime-partition.v1" and
         partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN" and
         partition["source_sha256"] == SOURCE["sha256"] and partition["functions"] == 3395 and
         partition["complete_core_bodies_matched"] == 3395 and partition["units_planned"] == 29 and
         partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "complete actual source partition")
    part = builder / "tools/current_runtime/integrated_is_set_to1317_v1"
    part_expected = {str(paired / "composed/aggregate.hepta"): SOURCE["sha256"]}
    for name in ("build_portable.py", "partition_portable.py", "rng03.hepta", "owners.hepta"):
        path = part / name
        part_expected[str(path)] = pin(bind(path))["sha256"]
    need(partition["inputs"] == part_expected, "all and only original partition inputs")
    manifest_pin = pin(bind(partition_dir / "manifest.json"))
    need(manifest_pin["sha256"] == partition["manifest_sha256"], "whole actual partition manifest")
    partition_inventory = inventory(partition_dir)
    need(pin(bind(partition_dir / "runtime.hepta")) == SOURCE, "whole partition runtime")

    # The three actual process requests are reconstructed from the frozen driver.
    script = builder / "tools/current_runtime/linker_image16_v1/portable.py"
    phases = [
        ("partition", part / "partition_portable.py",
         ["--runtime", paired / "composed/aggregate.hepta", "--rng", part / "rng03.hepta",
          "--owners", part / "owners.hepta", "--name", "f32-double3395-v1",
          "--prefix", "doublef323395", "--output", partition_dir]),
    ]
    for label in ("native-first", "native-second"):
        phases.append((label, script,
                       ["--manifest", partition_dir / "manifest.json", "--source-root", partition_dir,
                        "--compiler", config["compiler"], "--linker", config["linker"],
                        "--output", paired / label]))
    need([p["phase"] for p in pair["processes"]] == [p[0] for p in phases],
         "all three original cold stages in exact order")
    phase_records = {}
    for (label, script_path, arguments), recorded_phase in zip(phases, pair["processes"]):
        logs = paired / "processes" / label
        request_raw = bind(logs / "request.json")
        request = json.loads(request_raw)
        expected_argv = [sys.executable, "-I", "-S", "-B", str(script_path), *map(str, arguments)]
        need(request == dict(argv=expected_argv, cwd=str(paired), timeout_seconds=2400),
             "entire actual phase intent " + label)
        terminal_raw = bind(logs / "terminal.json")
        terminal = json.loads(terminal_raw)
        need(terminal == recorded_phase["terminal"] == json.loads(bind(logs / "runner.json")) and
             terminal["argv"] == expected_argv and terminal["timeout_seconds"] == 2400,
             "all actual request, runner, embedded and terminal fields " + label)
        _process(terminal, need, label, pid=True)
        streams = {}
        for channel in ("stdout", "stderr"):
            wanted = dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"])
            streams[channel] = pin(bind(logs / ("runner." + channel), wanted))
        phase_records[label] = dict(request=pin(request_raw), terminal=pin(terminal_raw), streams=streams)

    builds = []
    need(set(pair["builds"]) == {"native-first", "native-second"}, "two complete actual build records")
    for label in ("native-first", "native-second"):
        directory = paired / label
        record = pair["builds"][label]
        build_raw = bind(directory / "build.json", record["build"])
        build = json.loads(build_raw)
        products_raw = bind(paired / (label + "-products.json"), record["products"])
        products = json.loads(products_raw)
        need(record["native"] == expected_native and record["source"] == SOURCE and
             record["units"] == 29 and record["processes"] == 30 and record["product_count"] == 94 and
             record["stack"] == build["stack"], "complete recorded build and stack " + label)
        need(build["schema"] == "heptatorch.complete-runtime-build.v1" and
             build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["profile"] == "f32-double3395-v1" and
             build["functions"] == build["complete_core_bodies_matched"] == 3395 and
             build["source_sha256"] == SOURCE["sha256"] and build["native_sha256"] == expected_native["sha256"] and
             build["native_bytes"] == expected_native["bytes"] and
             build["units_planned"] == len(build["units"]) == 29 and len(build["processes"]) == 30 and
             build["objects_reused"] is False and build["all_inputs_unchanged"] is True and build["link_exit"] == 0,
             "entire actual fresh native build " + label)
        need(all(build[k] is False for k in ("full_pytorch_rewrite_complete", "historical_runtime_executed",
                                             "result_executable_executed", "runtime_qualified", "torch_executed")),
             "original native-build-only qualification boundaries")
        need(build["limits"] == LIMITS, "every original native size, SSA, object, ABI, and stack limit")
        derivation = build["linker_image16_derivation"]
        need(derivation["complete_original_source_inverse"] is True and
             derivation["all_original_compiler_object_module_stack_abi_and_process_predicates_preserved"] is True and
             derivation["new_image_size_check_tightens_old_outer_input_size_check"] is True and
             derivation["original_sha256"] == "1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e" and
             derivation["derived_sha256"] == "f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e" and
             derivation["selected_image_bytes"] == LIMITS["image_bytes"] and
             derivation["unchanged_input_bytes"] == LIMITS["link_bytes"] and
             derivation["unchanged_stack_bytes"] == LIMITS["stack_bytes"],
             "entire original input32-to-image16 source inverse")
        need(build["compiler_sha256"] == config["tool_pins"]["compiler"]["sha256"] and
             build["linker_sha256"] == config["tool_pins"]["linker"]["sha256"] ==
             derivation["selected_linker_sha256"] and build["manifest_sha256"] == manifest_pin["sha256"] and
             build["stack_inspector_sha256"] ==
             config["builder_pins"]["tools/stack_budget/inspect_stack.py"]["sha256"] and
             build["module_dependencies"] == partition["module_dependencies"],
             "entire actual compiler/linker/manifest/stack-inspector/dependency identities")
        stack = build["stack"]
        need(stack["reserved_helper_and_startup_bytes"] == LIMITS["stack_reserve_bytes"] and
             stack["required_stack_bytes"] == stack["maximum_path_bytes"] + LIMITS["stack_reserve_bytes"] and
             0 <= stack["maximum_path_bytes"] <= LIMITS["stack_path_bytes"] and
             stack["required_stack_bytes"] <= LIMITS["stack_bytes"],
             "complete original maximum-path stack plus reserve")
        names = [u["name"] for u in build["units"]]
        need(len(set(names)) == 29 and names == ["rng03"] + ["doublef323395_" + str(i).zfill(2) for i in range(27)] + ["owners"],
             "all actual compiler units in original dense order")
        need(build["units"][-1]["source_sha256"] ==
             config["builder_pins"]["tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]["sha256"],
             "whole diagnostic-preserving Owner source")
        required = {"heptatorch", "runtime.hepta", "manifest.json", "link.request.bin", "link.stderr",
                    "toolchain/stack-module-compiler", "toolchain/stack-linker-session"}
        for name in names:
            required.update(name + suffix for suffix in (".hepta", ".o", ".stderr"))
        actual = inventory(directory, exclude_report=True)
        need(len(actual) == len(products) == 94 and set(actual) == required and actual == products,
             "all and only ninety-four complete actual products with original modes")
        bind(directory / "heptatorch", expected_native)
        bind(directory / "runtime.hepta", SOURCE)
        bind(directory / "manifest.json", manifest_pin)
        for tool in ("compiler", "linker"):
            basename = "stack-module-compiler" if tool == "compiler" else "stack-linker-session"
            bind(directory / "toolchain" / basename, config["tool_pins"][tool])
        native_inputs = {config[name]: config["tool_pins"][name] for name in ("compiler", "linker")}
        for relative in ("tools/current_runtime/linker_image16_v1/native-lock.json",
                         "tools/current_runtime/linker_image16_v1/portable.py",
                         "tools/current_runtime/linker_input32_v1/portable.py", "tools/stack_budget/inspect_stack.py"):
            native_inputs[str(builder / relative)] = config["builder_pins"][relative]
        native_inputs[str(partition_dir / "manifest.json")] = manifest_pin
        native_inputs[str(partition_dir / "runtime.hepta")] = SOURCE
        for unit, process in zip(build["units"], build["processes"][:-1]):
            name = unit["name"]
            need(unit["compiler_exit"] == 0 and unit["compiler_stderr_bytes"] == 0 and process["name"] == name,
                 "one successful original compiler process for each whole unit")
            _process(process, need, label + ":" + name)
            source_identity = pin(bind(directory / (name + ".hepta")))
            object_identity = pin(bind(directory / (name + ".o")))
            need(unit["source_sha256"] == source_identity["sha256"] and
                 dict(bytes=unit["object_bytes"], sha256=unit["object_sha256"]) == object_identity,
                 "every whole compile unit and object")
            for channel, wanted in (("input", source_identity), ("stdout", object_identity),
                                    ("stderr", pin(bind(directory / (name + ".stderr"))))):
                need(dict(bytes=process[channel + "_bytes"], sha256=process[channel + "_sha256"]) == wanted,
                     "complete compiler input/output/error stream " + label + ":" + name)
            original_unit = partition_dir / "units" / (name + ".hepta")
            native_inputs[str(original_unit)] = pin(bind(original_unit, source_identity))
        link = build["processes"][-1]
        need(link["name"] == "link", "final whole linker receipt")
        _process(link, need, label + ":link")
        for channel, path in (("input", directory / "link.request.bin"), ("stdout", directory / "heptatorch"),
                              ("stderr", directory / "link.stderr")):
            need(pin(bind(path)) == dict(bytes=link[channel + "_bytes"], sha256=link[channel + "_sha256"]),
                 "complete linker input/output/error stream")
        need(build["inputs"] == native_inputs, "exact complete native input population without missing or extra paths")
        for path, wanted in build["inputs"].items():
            bind(path, wanted)
        builds.append(dict(path=str(directory), report=pin(build_raw), products=pin(products_raw),
                           artifacts=actual, stack=stack, complete_native_inputs=native_inputs))
    need(builds[0]["artifacts"] == builds[1]["artifacts"], "every byte and mode equal across independent fresh cold builds")

    # Bind the actual outer resource controller as well as the three inner phases.
    outer_raw = bind(outer / "report.json")
    outer_report = json.loads(outer_raw)
    need(outer_report["schema"] == "heptatorch.f32-double3395.resource-paired-build.v1" and
         outer_report["status"] == "PASS_COMPLETE_DOUBLE3395_PAIRED_NATIVE_BUILD" and
         outer_report["source"] == SOURCE and outer_report["native"] == expected_native and
         outer_report["paired_report"] == PAIR and outer_report["functions"] == 3395 and
         outer_report["units"] == 29 and outer_report["products_per_build"] == 94 and
         all(outer_report[k] is True for k in ("all_inputs_unchanged", "all_original_resource_limits_preserved",
                                               "whole_original_cold_controller_inverse")) and
         all(outer_report[k] is False for k in FLAGS_FALSE[:4]), "whole actual outer controller success")
    outer_request_raw = bind(outer / "native-request.json")
    outer_request = json.loads(outer_request_raw)
    outer_argv = [sys.executable, "-I", "-S", "-B", str(package / "run.py"), "--config", str(outer / "config.json")]
    need(outer_request == dict(argv=outer_argv, cwd=config["source_repository"], timeout_seconds=3600),
         "complete original outer controller intent")
    process = outer_report["process"]
    need(process == json.loads(bind(outer / "control/runner.json")) and
         process["argv"] == outer_argv and process["timeout_seconds"] == 3600,
         "complete actual outer process receipt and intent")
    _process(process, need, "outer", pid=True)
    for channel in ("stdout", "stderr"):
        bind(outer / "control" / ("runner." + channel),
             dict(bytes=process[channel + "_bytes"], sha256=process[channel + "_sha256"]))
    resource_path = Path(config["source_repository"]) / "tools/ci/common2699_original_groups_v1/resource.py"
    bind(resource_path, RESOURCE)
    bind(Path(config["source_repository"]) / "tests/current_runtime_process.py", SUPERVISOR)
    resource = load("double3395_reader_complete_resource_predicates", resource_path)
    start = json.loads(bind(outer / "resource-start.json"))
    resource_report = json.loads(bind(outer / "control/resource-report.json"))
    need(start["profile"] == RESOURCE_LIMITS == resource_report["profile"] and
         resource.violation(start["actual"], RESOURCE_LIMITS, startup=True) is None and
         resource.violation(resource_report["initial"], RESOURCE_LIMITS) is None and
         resource.violation(resource_report["final"], RESOURCE_LIMITS) is None and
         resource.violation(outer_report["final_resource"], RESOURCE_LIMITS) is None and
         resource_report["final_resource_violation"] is None and
         resource_report["actual_process_resource_violation"] is None and
         resource_report["numerical_qualification_granted"] is False and resource_report["sample_count"] > 0 and
         resource_report["minima"]["disk_free_bytes"] >= RESOURCE_LIMITS["disk_reserve_bytes"] and
         resource_report["minima"]["memory_available_bytes"] >= RESOURCE_LIMITS["memory_reserve_bytes"] and
         max(resource_report["peaks"]["group_logical_bytes"], resource_report["peaks"]["group_allocated_bytes"]) <
         RESOURCE_LIMITS["stop_before_group_bytes"], "all original startup, sampled, and final resource predicates")
    derived_process, process_inverse = resource.derived_process()
    need(derived_process == bind(outer / "control/complete-process-derived.py") and
         process_inverse == resource_report["complete_original_process_inverse"] ==
         json.loads(bind(outer / "control/complete-process-inverse.json")),
         "entire original process and exact-PID/EOF logic restored with resource sampling only")
    outer_inputs = json.loads(bind(outer / "controller-inputs.json"))
    expected_outer_inputs = {str(package / name): wanted for name, wanted in COLD_FILES.items()}
    expected_outer_inputs[str(resource_path)] = RESOURCE
    expected_outer_inputs[str(Path(config["source_repository"]) / "tests/current_runtime_process.py")] = SUPERVISOR
    expected_outer_inputs[str(OLD_CONFIG)] = OLD_CONFIG_PIN
    expected_outer_inputs[str(outer / "config.json")] = pin(config_raw)
    need(outer_inputs == expected_outer_inputs, "entire independently reconstructed outer input population")
    for path, wanted in outer_inputs.items():
        bind(path, wanted)

    need(inventory(partition_dir) == partition_inventory, "entire partition inventory unchanged after complete reads")
    for build in builds:
        need(inventory(Path(build["path"]), exclude_report=True) == build["artifacts"],
             "all ninety-four products and modes reread after both whole builds")
        bind(Path(build["path"]) / "build.json", build["report"])
    for path, wanted in list(ledger.items()):
        bind(path, wanted)
    return dict(schema="heptatorch.f32-double3395.complete-paired-admission.v1",
                status="PASS_COMPLETE_ACTUAL_DOUBLE3395_PAIRED_ADMISSION",
                report=pin(pair_raw), outer_report=pin(outer_raw), source=SOURCE, native=expected_native,
                functions=3395, units_per_build=29, products_per_build=94,
                inputs=ledger, input_modes=modes, cold_recorded_inputs=recorded,
                original_controller_inverse=controller_inverse,
                portable_source_custody=portable_custody, double_source_custody=double_custody,
                actual_phases=phase_records, partition_inventory=partition_inventory,
                comparison=dict(status="PASS_TWO_FRESH_BUILDS_ALL_BYTES_AND_MODES_IDENTICAL", builds=builds),
                resource_report=pin(bind(outer / "control/resource-report.json")),
                cold_builds_repeated=False, native_application_executed=False, Torch_executed=False,
                numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
