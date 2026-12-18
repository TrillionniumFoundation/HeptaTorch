"""Independently read the complete resource-observed class-index CE/NLL paired build.

The public entry accepts the OUTER root containing controller/, config.json,
and build/. It executes all four complete frozen read-only source admissions.
It never runs a compiler, linker, native application, or Torch collector.
"""
import hashlib
import importlib.util
import json
import stat
import sys
from pathlib import Path

SOURCE = dict(bytes=11225915, sha256="1377ada407c286f3d6057166dd2ec35c89e61dfdde56a180715821ba6ded1e3c")
TRIPLE_SOURCE = dict(bytes=11156613, sha256="b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60")
TRIPLE_NATIVE = dict(bytes=12562432, sha256="f859ef0cb65642e2ab6e680497ad68437ac751afe8d3a9369cde82d352d8d3d7")
DOUBLE_SOURCE = dict(bytes=11117974, sha256="efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890")
DOUBLE_NATIVE = dict(bytes=12525568, sha256="692ed27aea184b9ca3666d503ae72d0df2c34fd1166411837fb725ff993e10c3")
PARENT = dict(bytes=11117679, sha256="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9")
PARENT_NATIVE = dict(bytes=12525568, sha256="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7")
OLD_CONFIG = Path('/tmp/HeptaTorch-f32-triple3410-native-H-v1/config.json')
OLD_CONFIG_PIN = {'bytes': 7511, 'sha256': '39821b040cd8501fc22c2f862dbf44dcbf827ca88c881edd6fa49cfb2b3fd8ef'}
SUPERVISOR = dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
RESOURCE = dict(bytes=7709, sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3")
TRIPLE_COLD_FILES = {'triple_admission.py': {'bytes': 4940, 'sha256': 'f3fade2dad998f6d7c928cf3ae45674664b42bbdb7283117b6dc1abe2665e52a'}, 'source_admission.py': {'bytes': 5814, 'sha256': '09d3377467a9cb79e96fb872eee8a0044ad40e9707e8ac2b266f48a5960effa7'}, 'inputs-lock.json': {'bytes': 1001, 'sha256': '18b710e1275780a041b9e8c5e803f25c792358ba25dd9287ddb42705d9519c6c'}, 'double_admission.py': {'bytes': 12754, 'sha256': 'ed55a09a64ebafe0592506cdac129c53881052517ebf224fed84234d9737af0a'}, 'controller-inverse.json': {'bytes': 2996, 'sha256': '16163f26863ffc2806aecd7581fb6f7fccc2302c8235a26a1d4343a141627755'}, 'builder-lock.json': {'bytes': 2236, 'sha256': 'd1a84e6420dcc20395375d4b2be83de0c4c1f6c4a836b7a6dcda5459d00f09e7'}, 'basis-run-portable-double.py': {'bytes': 12995, 'sha256': '1ba1c2bed68b40d0745f352327f161880997fdf6cf651d005d63482d2e13d77c'}, 'run.py': {'bytes': 13619, 'sha256': '93e93a662a41b0e1ee03850987728ed9a44fab1681d79e001b827d8f413afc02'}}
COLD_FILES = {"basis-run-portable-double.py":{"bytes":12995,"sha256":"1ba1c2bed68b40d0745f352327f161880997fdf6cf651d005d63482d2e13d77c"},"builder-lock.json":{"bytes":2236,"sha256":"d1a84e6420dcc20395375d4b2be83de0c4c1f6c4a836b7a6dcda5459d00f09e7"},"source_admission.py":{"bytes":5814,"sha256":"09d3377467a9cb79e96fb872eee8a0044ad40e9707e8ac2b266f48a5960effa7"},"double_admission.py":{"bytes":12754,"sha256":"ed55a09a64ebafe0592506cdac129c53881052517ebf224fed84234d9737af0a"},"triple_admission.py":{"bytes":4940,"sha256":"f3fade2dad998f6d7c928cf3ae45674664b42bbdb7283117b6dc1abe2665e52a"},"basis-run-triple3410.py":{"bytes":13619,"sha256":"93e93a662a41b0e1ee03850987728ed9a44fab1681d79e001b827d8f413afc02"},"basis-controller-inverse-triple3410.json":{"bytes":2996,"sha256":"16163f26863ffc2806aecd7581fb6f7fccc2302c8235a26a1d4343a141627755"},"run.py":{"bytes":14409,"sha256":"9b9657851522ea15efa6403a06efbc3c69de400bc8a35f4407a9cbda447323c2"},"class_index_admission.py":{"bytes":6355,"sha256":"8c6f4a71bfd9e6bab90214e9c1d8cbc3591531372c6607197589ced32e64221b"},"controller-inverse.json":{"bytes":2795,"sha256":"5775f24084349f1b7703fa20d3456d147769fa3380fb9ca5b04f0c7035f46640"},"inputs-lock.json":{"bytes":1820,"sha256":"86802a7adb264c96e09cfd19756040bccfcf5c8e88f374369fbb0a53e6278fc3"},"basis-class-index-admission-v2.py":{"bytes":4708,"sha256":"d2b3460544e59bb9b631b0eed68648a1cac68f5b71bf164f080b7f6a8f537f2e"},"class-admission-inverse-v3.json":{"bytes":15238,"sha256":"7f4ce4d5136624ac561e8c2c6483288b87b1fcd3fa95ed9777c63c48a6fe98a0"}}
WRAPPER_FILES = {"basis-config.json":{"bytes":7511,"sha256":"39821b040cd8501fc22c2f862dbf44dcbf827ca88c881edd6fa49cfb2b3fd8ef"},"basis-bootstrap-triple3410.py":{"bytes":4885,"sha256":"0992de84b907a71048cff539ff8f60ede7ec452a5ca861ead03a1d6ed65d57c0"},"resource.py":{"bytes":7709,"sha256":"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"},"current_runtime_process.py":{"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"basis-run-triple3410-resource.py":{"bytes":10094,"sha256":"f51af87df81ce0849862f2404f13154ea6d246ff3cebedfc64f78650064e2cc4"},"basis-wrapper-inverse-triple3410.json":{"bytes":9924,"sha256":"30762948dc5b9f7df37a83334653e7502f0cc56572146d8dd363c9f27ecaec2a"},"class-config.json":{"bytes":3992,"sha256":"a6d6ac4c25d4c9ea3881d51b74ec9994ac45014f813621c7d85c18e7f225f117"},"run.py":{"bytes":11866,"sha256":"8cb0c6497ed614df6ff75d9585351f2f4df2f06c7f674d3098211c6f0e2facb5"},"wrapper-inverse.json":{"bytes":5429,"sha256":"e798d233de3d499d887f989c3ad7de7900160d7a08260ef7c418a3161e9e8fdb"},"inputs-lock.json":{"bytes":1371,"sha256":"da72868ba59d2c522ba10affabf0e24bd1eb937eba03c7f62692a5987469b281"}}
CLASS_CONFIG = {"class_source_root":"/tmp/HeptaTorch-class-index-ce-source-H-v3","class_source_package":"/tmp/HeptaTorch-class-index-ce-source-H-v3/repository","class_source_pin":{"bytes":11225915,"sha256":"1377ada407c286f3d6057166dd2ec35c89e61dfdde56a180715821ba6ded1e3c"},"class_source_proof_pin":{"bytes":39742,"sha256":"7fa249d6ad598802788f0cc843470d4166dfa843a2a069d5c7cac32dddbd3bb7"},"class_source_outer_pin":{"bytes":4422,"sha256":"0ab8f4c23d831d77eb891499d90b78cd64a2318fb40bdfc2e7af95a35d3d1cab"},"class_source_driver_pin":{"bytes":4706,"sha256":"44f416639d55978361c370795bf660297831bdd8b6212a507d183e34c99c4e6f"},"class_source_pins":{"basis-call-checker.py":{"bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},"basis-dense-builder.py":{"bytes":18770,"sha256":"46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"},"basis-hia-dsl.py":{"bytes":50301,"sha256":"22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"},"basis-source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},"basis-ssa-slot-checker.py":{"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},"compose.py":{"bytes":13504,"sha256":"7ac4b6af2712ba0af469ea7271d24c0369c3dea9d5c27064f4d43f7c2557866e"},"contract.json":{"bytes":1963,"sha256":"256e816c65c5124dfbf5c71a2fbb357eafe3951c0db9e479258a114830f2f6b8"},"emit.py":{"bytes":17712,"sha256":"fa28eb1b475e182df633ceb514c0ae72b1a45bbd29878ab869a1850358191e94"},"generator-derivation.json":{"bytes":90394,"sha256":"5ec8788d8a48ded858f356eae510507faff4f0fa61b6cd36f87fc24ee0207842"},"integrate.py":{"bytes":12005,"sha256":"89fcc127ef876df04b188a6c9846260dac326a16c61e7a748f5a2d78d7fbe07e"},"predecessor/basis-call-checker.py":{"bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},"predecessor/basis-dense-builder.py":{"bytes":18770,"sha256":"46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"},"predecessor/basis-hia-dsl.py":{"bytes":50301,"sha256":"22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"},"predecessor/basis-source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},"predecessor/basis-ssa-slot-checker.py":{"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},"predecessor/compose.py":{"bytes":10977,"sha256":"4b32532c7a8537dd25ec715fcd6ab88a554842a62e501aa38a6eb2e1f8990849"},"predecessor/contract.json":{"bytes":1764,"sha256":"65bf6743fc22efd73fa2f18f310cdaca67b3dfc9972b173485b33d19f7542bad"},"predecessor/emit.py":{"bytes":15944,"sha256":"6bbc3d0b29fe5bcc33f594550dafc81d740eaa54a17c3a37cab667e7f696cfa9"},"predecessor/integrate.py":{"bytes":8679,"sha256":"f8cc64e123d83a4eb279c726574dfaaa949494af76ea7d4a93001e26e98a89ed"},"predecessor/source-lock.json":{"bytes":1328,"sha256":"6b927a274b2d8274309967b3d5c283d5158de5bb390252c0781e1ff76773b2eb"},"source-lock.json":{"bytes":2976,"sha256":"abb14ccbf3b376f18231aa09d3992cdc82fc06eb262595fe21225d220cd0559b"}},"class_parent_native":"/tmp/HeptaTorch-f32-triple3410-native-H-v1/build/native-first/heptatorch","expected_triple_native":{"bytes":12562432,"sha256":"f859ef0cb65642e2ab6e680497ad68437ac751afe8d3a9369cde82d352d8d3d7"}}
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
RESOURCE_LIMITS = dict(schema="heptatorch.class-index-ce.paired-resource.v1",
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


def _triple_controller_inverse(files, pin, need):
    inverse = json.loads(files["controller-inverse.json"])
    original, current = files["basis-run-portable-double.py"], files["run.py"]
    need(pin(original) == inverse["original"] == TRIPLE_COLD_FILES["basis-run-portable-double.py"] and
         pin(current) == inverse["derived"] == TRIPLE_COLD_FILES["run.py"] and
         len(inverse["edits"]) == 8, "whole frozen eight-edit cold controller")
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
         inverse["all_original_process_timeouts_product_populations_and_limits_retained"] is True and
         inverse["all_original_source_admission_code_retained"] is True and
         inverse["known_old_native_identity_checked_as_parent"] is True and
         inverse["new_image_identity_requires_two_complete_equal_builds"] is True, "entire original cold controller restored")
    return inverse


def _controller_inverse(files, pin, need):
    spec=json.loads(files["controller-inverse.json"])
    original,current=files["basis-run-triple3410.py"],files["run.py"]
    need(pin(original)==spec["original"]==COLD_FILES["basis-run-triple3410.py"] and pin(current)==spec["derived"]==COLD_FILES["run.py"] and len(spec["edits"])==7,"whole seven-edit class-index cold controller")
    forward=original.decode()
    for e in spec["edits"]:
        need(forward.count(e["before"])==e["count"],"whole class controller forward cardinality")
        forward=forward.replace(e["before"],e["after"])
    restored=current.decode()
    for e in reversed(spec["edits"]):
        need(restored.count(e["after"])==e["count"],"whole class controller reverse cardinality")
        restored=restored.replace(e["after"],e["before"])
    need(forward.encode()==current and restored.encode()==original and spec["whole_original_inverse"] is True,"entire original triple controller recovered")
    previous=_triple_controller_inverse({"controller-inverse.json":files["basis-controller-inverse-triple3410.json"],
        "basis-run-portable-double.py":files["basis-run-portable-double.py"],"run.py":original},pin,need)
    return dict(class_index=spec,complete_original_triple=previous,all_original_cold_process_and_resource_gates_preserved=True)


def admit(paired_root, expected_native, read, pin, need, *, expected_pair):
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
    need(expected_native not in (PARENT_NATIVE, DOUBLE_NATIVE, TRIPLE_NATIVE), "new class-index image distinct from all three parents")
    need(isinstance(expected_pair, dict) and set(expected_pair) == {"bytes", "sha256"} and
         type(expected_pair["bytes"]) is int and expected_pair["bytes"] > 0 and
         isinstance(expected_pair["sha256"], str) and len(expected_pair["sha256"]) == 64 and
         all(c in "0123456789abcdef" for c in expected_pair["sha256"]),
         "independent complete actual resource-pair pin; no predecessor transfer")
    PAIR = expected_pair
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
         {p.name for p in package.iterdir()} == set(COLD_FILES), "all and only thirteen frozen class cold files")
    files = {name: bind(package / name, wanted) for name, wanted in COLD_FILES.items()}
    need(all(modes[str(package / name)] == 0o644 for name in COLD_FILES), "all original cold source modes")
    lock = json.loads(files["inputs-lock.json"])
    need(set(lock) == {"schema", "files"} and lock["schema"] == "heptatorch.class-index-ce.cold-inputs-lock.v1" and
         lock["files"] == {k: v for k, v in COLD_FILES.items() if k != "inputs-lock.json"},
         "entire exact thirteen-file class cold closure")
    controller_inverse = _controller_inverse(files, pin, need)
    # The fixed SOURCE and every complete actual report below bind the complete current class source, unit and product census.

    old = json.loads(bind(OLD_CONFIG, OLD_CONFIG_PIN))
    config_raw = bind(outer / "config.json")
    config = json.loads(config_raw)
    wanted_config = dict(old)
    wanted_config.update(output=str(paired))
    extension=json.loads(bind(outer/"resource-package/class-config.json",WRAPPER_FILES["class-config.json"]))
    need(extension==CLASS_CONFIG and not set(extension)&set(wanted_config),"entire explicit frozen actual class source extension")
    wanted_config.update(extension)
    need(config == wanted_config, "all original actual3410 config fields plus only the complete new class source extension")
    fixed = json.loads(files["builder-lock.json"])
    need(all(config[k] == fixed[k] for k in ("builder_pins", "tool_pins")) and
         len(config["builder_pins"]) == 8 and config["source_pin"] == PARENT and
         config["expected_native"] == PARENT_NATIVE, "entire same-byte original builder and native tools")
    need(all(isinstance(config[k], str) and Path(config[k]).is_absolute()
             for k in ("builder", "compiler", "linker", "supervisor", "source_repository")),
         "explicit complete physical source and tool paths")
    pair_raw = bind(paired / "report.json", PAIR)
    pair = json.loads(pair_raw)
    need(pair["schema"] == "heptatorch.class-index-ce.paired-cold.v1" and
         pair["status"] == "PASS_COMPLETE_PAIRED_COLD_BUILD" and pair["functions"] == 3432 and
         pair["source"] == SOURCE and pair["native"] == expected_native and
         pair["partition_units"] == 30 and pair["product_count"] == 97,
         "actual complete resource-observed triple pair and explicit new image")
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
    bind(config["double_completion_report"])
    source, source_proof_raw, double_custody = double.admit(config, parent, recorded, bind, pin, need)
    need(pin(source) == DOUBLE_SOURCE and double_custody == pair["double_source_admission"],
         "entire successful portable869 double source and every original source phase")
    path = package / "triple_admission.py"
    recorded[str(path)] = pin(bind(path, COLD_FILES[path.name]))
    triple = load("triple3410_reader_complete_triple_source", path)
    source, source_proof_raw, triple_custody = triple.admit(config, source, recorded, bind, pin, need)
    need(pin(source) == TRIPLE_SOURCE and triple_custody == pair["triple_source_admission"] and
         pin(source_proof_raw) == config["triple_source_proof_pin"],
         "entire actual triple source, whole3395 inverse, every3410 SSA and call, original source process")
    path = package / "class_index_admission.py"
    recorded[str(path)] = pin(bind(path, COLD_FILES[path.name]))
    class_source = load("class_index_complete_actual_source_reader", path)
    source, source_proof_raw, class_custody = class_source.admit(config, source, recorded, bind, pin, need)
    need(pin(source)==SOURCE and class_custody==pair["class_index_source_admission"] and pin(source_proof_raw)==pair["source_report"],"entire actual class source, full dense parser and fourteen current plus nine predecessor corruptions independently recomposed")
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
         partition["source_sha256"] == SOURCE["sha256"] and partition["functions"] == 3432 and
         partition["complete_core_bodies_matched"] == 3432 and partition["units_planned"] == 30 and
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
          "--owners", part / "owners.hepta", "--name", "class-index-ce3432-v1",
          "--prefix", "classce3432", "--output", partition_dir]),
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
             record["units"] == 30 and record["processes"] == 31 and record["product_count"] == 97 and
             record["stack"] == build["stack"], "complete recorded build and stack " + label)
        need(build["schema"] == "heptatorch.complete-runtime-build.v1" and
             build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["profile"] == "class-index-ce3432-v1" and
             build["functions"] == build["complete_core_bodies_matched"] == 3432 and
             build["source_sha256"] == SOURCE["sha256"] and build["native_sha256"] == expected_native["sha256"] and
             build["native_bytes"] == expected_native["bytes"] and
             build["units_planned"] == len(build["units"]) == 30 and len(build["processes"]) == 31 and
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
        need(len(set(names)) == 30 and names == ["rng03"] + ["classce3432_" + str(i).zfill(2) for i in range(28)] + ["owners"],
             "all actual compiler units in original dense order")
        need(build["units"][-1]["source_sha256"] ==
             config["builder_pins"]["tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]["sha256"],
             "whole diagnostic-preserving Owner source")
        required = {"heptatorch", "runtime.hepta", "manifest.json", "link.request.bin", "link.stderr",
                    "toolchain/stack-module-compiler", "toolchain/stack-linker-session"}
        for name in names:
            required.update(name + suffix for suffix in (".hepta", ".o", ".stderr"))
        actual = inventory(directory, exclude_report=True)
        need(len(actual) == len(products) == 97 and set(actual) == required and actual == products,
             "all and only ninety-seven complete actual products with original modes")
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
    need(outer_report["schema"] == "heptatorch.class-index-ce.resource-paired-build.v1" and
         outer_report["status"] == "PASS_COMPLETE_CLASS_INDEX_CE_RESOURCE_PAIRED_NATIVE_BUILD" and
         outer_report["source"] == SOURCE and outer_report["native"] == expected_native and
         outer_report["paired_report"] == PAIR and outer_report["functions"] == 3432 and
         outer_report["units"] == 30 and outer_report["products_per_build"] == 97 and
         all(outer_report[k] is True for k in ("all_inputs_unchanged", "all_original_resource_limits_preserved",
                                               "whole_original_cold_controller_inverse")) and
         all(outer_report[k] is False for k in FLAGS_FALSE[:4]), "whole actual outer controller success")
    outer_request_raw = bind(outer / "native-request.json")
    outer_request = json.loads(outer_request_raw)
    outer_argv = [sys.executable, "-I", "-S", "-B", str(package / "run.py"), "--config", str(outer / "config.json")]
    need(outer_request == dict(argv=outer_argv, cwd=str(outer / "sampler-repository"), timeout_seconds=3600),
         "complete original outer controller intent")
    process = outer_report["process"]
    need(process == json.loads(bind(outer / "control/runner.json")) and
         process["argv"] == outer_argv and process["timeout_seconds"] == 3600,
         "complete actual outer process receipt and intent")
    _process(process, need, "outer", pid=True)
    for channel in ("stdout", "stderr"):
        bind(outer / "control" / ("runner." + channel),
             dict(bytes=process[channel + "_bytes"], sha256=process[channel + "_sha256"]))
    resource_path = outer / "sampler-repository/tools/ci/common2699_original_groups_v1/resource.py"
    bind(resource_path, RESOURCE)
    bind(outer / "sampler-repository/tests/current_runtime_process.py", SUPERVISOR)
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
    expected_outer_inputs[str(outer / "sampler-repository/tests/current_runtime_process.py")] = SUPERVISOR
    expected_outer_inputs[str(OLD_CONFIG)] = OLD_CONFIG_PIN
    expected_outer_inputs[str(outer / "config.json")] = pin(config_raw)
    expected_outer_inputs[config["supervisor"]] = SUPERVISOR
    resource_package = outer / "resource-package"
    resource_request = json.loads(bind(outer / "request-config.json"))
    original_wrapper_package = Path(resource_request["resource_source"])
    need(original_wrapper_package.is_absolute() and ".." not in original_wrapper_package.parts,
         "explicit complete original executing resource package")
    for directory in (resource_package, original_wrapper_package):
        need(stat.S_ISDIR(directory.lstat().st_mode) and not directory.is_symlink() and
             {p.name for p in directory.iterdir()} == set(WRAPPER_FILES),
             "entire ten-file frozen class resource package")
        for name, wanted in WRAPPER_FILES.items():
            bind(directory / name, wanted)
            expected_mode=0o644 if directory==resource_package else 0o600
            need(modes[str(directory / name)] == expected_mode, "exact original tool-private source and explicit wrapper-copy modes")
            expected_outer_inputs[str(directory / name)] = wanted
    wrapper_lock = json.loads(bind(resource_package / "inputs-lock.json"))
    need(wrapper_lock["files"] == {k: v for k, v in WRAPPER_FILES.items() if k != "inputs-lock.json"} and
         resource_request == dict(output=str(outer), files={k: v.decode() for k, v in files.items()},
                                  pins=COLD_FILES, config=config, resource_source=str(original_wrapper_package),
                                  resource_pins=wrapper_lock["files"]), "entire actual resource request reconstructed")
    expected_outer_inputs[str(outer / "request-config.json")] = pin(bind(outer / "request-config.json"))
    need(bind(resource_package / "basis-config.json") == bind(OLD_CONFIG, OLD_CONFIG_PIN),
         "whole old physical config unchanged after new actual build")
    wrapper_inverse = json.loads(bind(resource_package / "wrapper-inverse.json"))
    wrapper = bind(resource_package / "run.py")
    restored = wrapper
    for edit in reversed(wrapper_inverse["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(restored.count(after) == edit["count"], "whole sampled outer wrapper inverse cardinality")
        restored = restored.replace(after, before)
    need(pin(wrapper) == wrapper_inverse["derived"] and pin(restored) == wrapper_inverse["original"] and
         restored == bind(resource_package / "basis-run-triple3410-resource.py") and
         wrapper_inverse["whole_original_inverse"] is True,"entire original triple resource wrapper recovered from class wrapper")
    previous_wrapper_inverse=json.loads(bind(resource_package/"basis-wrapper-inverse-triple3410.json"))
    need(pin(restored)==previous_wrapper_inverse["derived"],"whole previous sampled wrapper identity")
    for edit in reversed(previous_wrapper_inverse["edits"]):
        before,after=edit["before"].encode(),edit["after"].encode()
        need(restored.count(after)==edit["count"],"every original sampled wrapper inverse cardinality")
        restored=restored.replace(after,before)
    need(pin(restored)==previous_wrapper_inverse["original"] and
         restored == bind(resource_package / "basis-bootstrap-triple3410.py") and
         previous_wrapper_inverse["whole_original_inverse"] is True and
         bind(resource_package / "resource.py") == bind(resource_path, RESOURCE) and
         bind(resource_package / "current_runtime_process.py") ==
         bind(outer / "sampler-repository/tests/current_runtime_process.py", SUPERVISOR),
         "complete original wrapper and original resource/supervisor bytes")
    need(outer_report["whole_original_resource_wrapper_inverse"] is True and
         outer_report["resource_repository"] ==
         dict(original=config["source_repository"], current=str(outer / "sampler-repository"),
              whole_resource_bytes_unchanged=True, whole_supervisor_bytes_unchanged=True),
         "explicit same-byte resource ROOT relocation, unchanged global samples and full output accounting")
    need(outer_inputs == expected_outer_inputs, "entire independently reconstructed outer input population")
    for path, wanted in outer_inputs.items():
        bind(path, wanted)

    need(inventory(partition_dir) == partition_inventory, "entire partition inventory unchanged after complete reads")
    for build in builds:
        need(inventory(Path(build["path"]), exclude_report=True) == build["artifacts"],
             "all ninety-seven products and modes reread after both whole builds")
        bind(Path(build["path"]) / "build.json", build["report"])
    for path, wanted in list(ledger.items()):
        bind(path, wanted)
    return dict(schema="heptatorch.class-index-ce.complete-paired-admission.v1",
                status="PASS_COMPLETE_ACTUAL_CLASS_INDEX_CE_PAIRED_ADMISSION",
                report=pin(pair_raw), outer_report=pin(outer_raw), source=SOURCE, native=expected_native,
                functions=3432, units_per_build=30, products_per_build=97,
                inputs=ledger, input_modes=modes, cold_recorded_inputs=recorded,
                original_controller_inverse=controller_inverse,
                portable_source_custody=portable_custody, double_source_custody=double_custody,
                triple_source_custody=triple_custody, class_index_source_custody=class_custody,
                actual_phases=phase_records, partition_inventory=partition_inventory,
                comparison=dict(status="PASS_TWO_FRESH_BUILDS_ALL_BYTES_AND_MODES_IDENTICAL", builds=builds),
                resource_report=pin(bind(outer / "control/resource-report.json")),
                cold_builds_repeated=False, native_application_executed=False, Torch_executed=False,
                numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)

# The entire original 3432 reader above remains an independently executed gate.
import zlib
JOINT_SOURCE=dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f")
JOINT_NATIVE=dict(bytes=12734464,sha256="06c37b7cd5300cbd17e0b13b734ee9f2d98c6b367a11b93a650c093fbd745f6f")
JOINT_PAIR=dict(bytes=35298,sha256="5587640030643d50ce8296951293ea7dc0ce2443c13477ba2d9b62b3c18770e5")
JOINT_LOCK=dict(bytes=37829,sha256="9504cf162c12f5e0c476e2739e74376c9e52d4eada15f8ffd06348aa2675b047")
JOINT_RESOURCE_LIMITS=dict(schema="heptatorch.f32-triple3410.paired-resource.v1",
    startup_disk_bytes=8<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,
    group_output_cap_bytes=4<<30,stop_before_group_bytes=3584<<20,sample_interval_seconds=2,timeout_seconds=3600)
_original3432_admit=admit

def _joint_authority(authority,streams,launch,identity,need,pin):
    need(authority["job_id"]==streams["job_id"]==launch["job"]["id"]==identity and
         launch["job"]["host"]=="desktop" and launch["job"]["launch_state"]=="launched" and
         authority["state"]=="succeeded" and type(authority["exit_code"]) is int and authority["exit_code"]==0 and
         authority["audit_recorded"] is True and
         all(authority[k] is True for k in ("output_complete","output_durable","terminal_publication_confirmed")) and
         not any(authority.get(k) for k in ("cancelled","timed_out","automatic_retry")),
         "whole actual original authority and same unique launch")
    result={}
    for channel in ("stdout","stderr"):
        row=streams[channel];raw=bytes.fromhex(row["bytes_hex"])
        need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw) and row["eof"] is True and
             raw.decode()==row["text"] and authority["log_bytes"][channel]["seen"]==authority["log_bytes"][channel]["stored"]==len(raw) and
             authority["log_synced"][channel] is True and authority["log_truncated"][channel] is False and
             authority["log_errors"][channel] is None,"full original durable stream with exact EOF")
        if channel=="stderr":need(raw==b"","whole empty successful stderr")
        result[channel]=pin(raw)
    return dict(authority=authority,launch=launch,complete_streams=result)

def admit(paired_root,expected_native,read,pin,need,*,expected_pair):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original isolated complete paired reader")
    outer=Path(paired_root)
    need(expected_native==JOINT_NATIVE and expected_pair==JOINT_PAIR,"new actual3471 image and complete pair identity")
    ledger,modes,stable={},{},{}
    stat_fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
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
    here=Path(__file__).resolve().parent
    bind(Path(__file__).resolve())
    lock=json.loads(bind(here/"joint3471-complete-physical-lock.json",JOINT_LOCK))
    need(lock["schema"]=="heptatorch.class-index-ce.joint3471-physical-lock.v1" and
         lock["root"]=="/tmp/HeptaTorch-joint-training3471-H-v1" and
         outer==Path(lock["root"])/"native-sampled-v1","exact independently published current paired root")
    root=Path(lock["root"]);repository=root/"repository";source_work=root/"source-v1";package=repository/"tools/current_runtime/joint_training3471_v1"
    paired=outer/"build";builder=paired/"builder"
    predecessor=_original3432_admit(Path("/tmp/HeptaTorch-class-index-ce-native-H-v4/paired"),
        dict(bytes=12636160,sha256="cdf5d5547ff72d0a8d0d7723557c775d5f3bd300433bb3987d921d5c0144520c"),
        bind,pin,need,expected_pair=dict(bytes=274793,sha256="c6a58a6d8721150c9b3dedac1d0603dc89f107779745294bc3176bfa4f48da15"))
    need(predecessor["source"]==SOURCE and predecessor["functions"]==3432 and predecessor["numerical_qualification_transferred"] is False,
         "complete original3432 reader executed without transferring numerical qualification")
    need(len(lock["actual_source_reports"])==7 and len(lock["actual_paired_reports"])==25,
         "all original physical source and paired reports")
    for records in (lock["actual_source_reports"],lock["actual_paired_reports"]):
        for path,wanted in records.items():bind(Path(path),wanted)
    source_authority=_joint_authority(lock["source_authority"],lock["source_streams"],lock["source_launch"],"1a288eed119-774e-5203",need,pin)
    paired_authority=_joint_authority(lock["paired_authority"],lock["paired_streams"],lock["paired_launch"],"1a288f47cae-774e-523b",need,pin)
    source_config_raw=bind(root/"request-config.json",lock["source_request_config"])
    source_config=json.loads(source_config_raw);hydration=lock["source_hydration_pins"]
    need(len(hydration)==68 and source_config["pins"]==hydration and set(source_config["files"])==set(hydration) and
         {k:v for k,v in source_config.items() if k not in ("files","pins")}==lock["source_request_metadata"],
         "all original source configuration fields and entire68-file hydration")
    hydrated={}
    for relative,wanted in hydration.items():
        rel=Path(relative);need(not rel.is_absolute() and ".." not in rel.parts,"contained full source input")
        path=repository/rel;raw=bind(path,wanted)
        need(raw==source_config["files"][relative].encode() and modes[str(path)]==0o644,"whole original hydrated source and mode")
        hydrated[str(path)]=pin(raw)
    parent=Path(source_config["parent"]);supervisor=Path(source_config["supervisor"])
    bind(parent,source_config["parent_pin"]);bind(supervisor,SUPERVISOR)
    need(source_config["supervisor_pin"]==SUPERVISOR and source_config["source"]==JOINT_SOURCE,
         "whole actual source request source and supervisor")
    expected_source_inputs=dict(hydrated);expected_source_inputs[str(parent)]=source_config["parent_pin"];expected_source_inputs[str(supervisor)]=SUPERVISOR
    source_inputs_raw=bind(root/"complete-inputs.json");source_inputs=json.loads(source_inputs_raw)
    need(source_inputs==expected_source_inputs and len(source_inputs)==70,"complete independently reconstructed source70 inputs")
    source_raw=bind(source_work/"aggregate.hepta",JOINT_SOURCE)
    source_proof_raw=bind(source_work/"source-admission.json")
    source_proof=json.loads(source_proof_raw)
    composer=load("ce_joint3471_complete_original_source",package/"compose.py")
    need(composer.PARENT==source_config["parent_pin"] and composer.CE3==SOURCE,"complete source lineage identities")
    rebuilt,overlay,reproof=composer.compose(parent,repository)
    need(rebuilt.encode()==source_raw and reproof==source_proof and
         bind(source_work/"overlay.hepta")==overlay.encode(),"whole actual source, overlay and complete original producer proof reexecuted")
    producer_inputs=composer.source_inputs(repository);producer_inputs[str(parent.resolve())]=composer.PARENT
    need(len(producer_inputs)==55 and source_proof["input_files"]==producer_inputs,
         "all55 exact complete source derivation inputs")
    for path,wanted in producer_inputs.items():bind(Path(path),wanted)
    need(source_proof["schema"]=="heptatorch.joint-training3471.source.v1" and
         source_proof["status"]=="PASS_COMPLETE_JOINT_TRAINING_SOURCE_ONLY" and source_proof["source"]==JOINT_SOURCE and
         source_proof["functions"]==3471 and source_proof["original_SSA_ceiling"]==2047 and
         source_proof["highest_SSA_slot"]<=2047 and
         all(source_proof[k] is True for k in ("whole_candidate_to_joint3466_inverse","whole_candidate_to_class_index3432_inverse",
          "whole_previous_joint_producer_reexecuted","both_original_and_corrected_loss_producers_reexecuted",
          "complete_rankn_and_I64_implementations_retained","all3471_original_SSA_checks","all_inputs_unchanged")) and
         len(source_proof["corrected_loss_corruption_controls"])==14 and len(source_proof["joint_corruption_controls"])==3 and
         all(row["status"]=="REJECTED" for row in source_proof["corrected_loss_corruption_controls"]+source_proof["joint_corruption_controls"]) and
         all(source_proof[k] is False for k in ("native_application_executed","native_compilation_executed","fixed_torch_executed",
          "numerical_qualification_transferred","full_pytorch_rewrite_complete")),
         "entire original full-source inverses, ABI, SSA, call graph, corruption controls and source-only scope")
    source_outer_raw=bind(root/"report.json");source_outer=json.loads(source_outer_raw)
    need(source_outer["schema"]=="heptatorch.joint-training3471.actual-source.v1" and
         source_outer["status"]=="PASS_COMPLETE_JOINT_SOURCE_EXECUTION" and source_outer["functions"]==3471 and
         source_outer["source"]==JOINT_SOURCE and source_outer["source_proof"]==pin(source_proof_raw) and
         source_outer["overlay"]==pin(overlay.encode()) and source_outer["complete_input_count"]==70 and
         source_outer["complete_inputs"]==pin(source_inputs_raw) and source_outer["all_inputs_unchanged"] is True and
         source_outer["source_ref"]==source_config["source_ref"] and
         all(source_outer[k] is False for k in ("Torch_executed","native_application_executed","native_compilation_executed",
          "numerical_qualification_transferred","full_pytorch_rewrite_complete")),"complete actual source process outer receipt")
    compressed=bind(source_work/"source-admission.json.gz",source_outer["source_proof_gzip"])
    unzip=zlib.decompressobj(16+zlib.MAX_WBITS);plain=unzip.decompress(compressed)+unzip.flush()
    need(unzip.eof and not unzip.unused_data and not unzip.unconsumed_tail and plain==source_proof_raw,
         "entire source report gzip CRC, EOF and original bytes")
    source_argv=[sys.executable,"-I","-S","-B",str(package/"compose.py"),"--parent",str(parent),"--repository",str(repository),"--output",str(source_work)]
    need(json.loads(bind(root/"source-process/request.json"))==dict(argv=source_argv,cwd=str(root),timeout_seconds=600),
         "entire original600-second source request")
    source_terminal=json.loads(bind(root/"source-process/terminal.json"))
    need(source_terminal==source_outer["process"]==json.loads(bind(root/"source-process/runner.json")) and
         source_terminal["argv"]==source_argv and source_terminal["timeout_seconds"]==600,"whole actual source process records")
    _process(source_terminal,need,"joint3471 actual source",pid=True)
    for channel in ("stdout","stderr"):bind(root/"source-process"/("runner."+channel),dict(bytes=source_terminal[channel+"_bytes"],sha256=source_terminal[channel+"_sha256"]))
    resource_config_raw=bind(outer/"request-config.json");resource_config=json.loads(resource_config_raw)
    need(resource_config["source"]==JOINT_SOURCE and resource_config["source_proof"]==pin(source_proof_raw) and
         resource_config["repository"]==resource_config["builder"]==str(repository) and resource_config["output"]==str(outer) and
         resource_config["source_work"]==str(source_work) and resource_config["parent"]==str(parent) and
         resource_config["supervisor"]==str(supervisor) and resource_config["resource_limits"]==JOINT_RESOURCE_LIMITS and
         resource_config["source_ref"]==source_config["source_ref"],"entire independently frozen current resource configuration")
    fixed_raw=bind(package/"builder-lock.json",dict(bytes=2236,sha256="d1a84e6420dcc20395375d4b2be83de0c4c1f6c4a836b7a6dcda5459d00f09e7"))
    fixed=json.loads(fixed_raw)
    need(len(fixed["builder_pins"])==8 and set(fixed["tool_pins"])=={"compiler","linker"},"all original dense builders and tools")
    config=dict(compiler=resource_config["compiler"],linker=resource_config["linker"],
                tool_pins=fixed["tool_pins"],builder_pins=fixed["builder_pins"])
    for name in ("compiler","linker"):bind(Path(config[name]),config["tool_pins"][name])
    for relative,wanted in config["builder_pins"].items():
        original=bind(repository/relative,wanted);need(bind(builder/relative,wanted)==original and modes[str(builder/relative)]==0o644,
             "entire copied native builder and original mode")
    driver_raw=bind(package/"build.py",resource_config["builder_driver_pin"])
    driver_basis=bind(package/"basis-build.py");driver_inverse=json.loads(bind(package/"build-inverse.json"))
    need(pin(driver_basis)==driver_inverse["original"] and pin(driver_raw)==driver_inverse["successor"] and
         len(driver_inverse["edits"])==3 and driver_inverse["complete_original_file_inverse"] is True,"whole original joint builder inverse pins")
    forward=driver_basis.decode();back=driver_raw.decode()
    for e in driver_inverse["edits"]:
        need(forward.count(e["before"])==e["count"],"whole joint builder forward cardinality");forward=forward.replace(e["before"],e["after"])
    for e in reversed(driver_inverse["edits"]):
        need(back.count(e["after"])==e["count"],"whole joint builder inverse cardinality");back=back.replace(e["after"],e["before"])
    need(forward.encode()==driver_raw and back.encode()==driver_basis,"every original joint builder byte restored")
    pair_raw=bind(paired/"report.json",JOINT_PAIR);pair=json.loads(pair_raw)
    need(pair["schema"]=="heptatorch.joint-training3471.paired-native.v1" and pair["status"]=="PASS_COMPLETE_PAIRED_NATIVE_BUILD" and
         pair["source"]==JOINT_SOURCE and pair["native"]==JOINT_NATIVE and pair["functions"]==3471 and pair["units"]==30 and
         pair["products_per_build"]==97 and all(pair[k] is True for k in ("complete_products_identical","native_limits_unchanged","inputs_unchanged")) and
         all(pair[k] is False for k in ("Torch_executed","native_application_executed","numerical_qualification_transferred","full_pytorch_rewrite_complete")),
         "new actual source and both new full native builds; no old result transfer")
    expected_pair_inputs=dict(producer_inputs)
    for path in (package/"build.py",package/"builder-lock.json",source_work/"aggregate.hepta",source_work/"source-admission.json",supervisor):
        expected_pair_inputs[str(path)]=pin(bind(path))
    for name in ("compiler","linker"):expected_pair_inputs[config[name]]=config["tool_pins"][name]
    for relative,wanted in config["builder_pins"].items():
        expected_pair_inputs[str(repository/relative)]=wanted;expected_pair_inputs[str(builder/relative)]=wanted
    need(len(expected_pair_inputs)==78 and pair["inputs"]==expected_pair_inputs,"all78 independently reconstructed complete paired inputs")
    for path,wanted in expected_pair_inputs.items():bind(Path(path),wanted)
    partition_dir = paired / "partition"
    partition_raw = bind(partition_dir / "partition.json")
    partition = json.loads(partition_raw)
    need(partition["schema"] == "heptatorch.complete-runtime-partition.v1" and
         partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN" and
         partition["source_sha256"] == JOINT_SOURCE["sha256"] and partition["functions"] == 3471 and
         partition["complete_core_bodies_matched"] == 3471 and partition["units_planned"] == 30 and
         partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "complete actual source partition")
    part = builder / "tools/current_runtime/integrated_is_set_to1317_v1"
    part_expected = {str(source_work / "aggregate.hepta"): JOINT_SOURCE["sha256"]}
    for name in ("build_portable.py", "partition_portable.py", "rng03.hepta", "owners.hepta"):
        path = part / name
        part_expected[str(path)] = pin(bind(path))["sha256"]
    need(partition["inputs"] == part_expected, "all and only original partition inputs")
    manifest_pin = pin(bind(partition_dir / "manifest.json"))
    need(manifest_pin["sha256"] == partition["manifest_sha256"], "whole actual partition manifest")
    partition_inventory = inventory(partition_dir)
    need(pin(bind(partition_dir / "runtime.hepta")) == JOINT_SOURCE, "whole partition runtime")

    # The three actual process requests are reconstructed from the frozen driver.
    script = builder / "tools/current_runtime/linker_image16_v1/portable.py"
    phases = [
        ("partition", part / "partition_portable.py",
         ["--runtime", source_work / "aggregate.hepta", "--rng", part / "rng03.hepta",
          "--owners", part / "owners.hepta", "--name", "joint-owned-rankn-adam-corrected-class-index-ce-i64",
          "--prefix", "jointtraining3471", "--output", partition_dir]),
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
        need(request == dict(argv=expected_argv, cwd=str(paired), timeout_seconds=1200),
             "entire actual phase intent " + label)
        terminal_raw = bind(logs / "terminal.json")
        terminal = json.loads(terminal_raw)
        need(terminal == recorded_phase["terminal"] == json.loads(bind(logs / "runner.json")) and
             terminal["argv"] == expected_argv and terminal["timeout_seconds"] == 1200,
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
        build_raw = bind(directory / "build.json", record["report"])
        build = json.loads(build_raw)
        products_raw = bind(paired / (label + "-products.json"), lock["actual_paired_reports"][str(paired / (label + "-products.json"))])
        products = json.loads(products_raw)
        need(record == dict(native=expected_native,report=pin(build_raw),units=30,products=97),
             "complete recorded current build; full source/process/stack predicates retained below " + label)
        need(build["schema"] == "heptatorch.complete-runtime-build.v1" and
             build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["profile"] == "joint-owned-rankn-adam-corrected-class-index-ce-i64" and
             build["functions"] == build["complete_core_bodies_matched"] == 3471 and
             build["source_sha256"] == JOINT_SOURCE["sha256"] and build["native_sha256"] == expected_native["sha256"] and
             build["native_bytes"] == expected_native["bytes"] and
             build["units_planned"] == len(build["units"]) == 30 and len(build["processes"]) == 31 and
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
        need(len(set(names)) == 30 and names == ["rng03"] + ["jointtraining3471_" + str(i).zfill(2) for i in range(28)] + ["owners"],
             "all actual compiler units in original dense order")
        need(build["units"][-1]["source_sha256"] ==
             config["builder_pins"]["tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]["sha256"],
             "whole diagnostic-preserving Owner source")
        required = {"heptatorch", "runtime.hepta", "manifest.json", "link.request.bin", "link.stderr",
                    "toolchain/stack-module-compiler", "toolchain/stack-linker-session"}
        for name in names:
            required.update(name + suffix for suffix in (".hepta", ".o", ".stderr"))
        actual = inventory(directory, exclude_report=True)
        need(len(actual) == len(products) == 97 and set(actual) == required and actual == products,
             "all and only ninety-seven complete actual products with original modes")
        bind(directory / "heptatorch", expected_native)
        bind(directory / "runtime.hepta", JOINT_SOURCE)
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
        native_inputs[str(partition_dir / "runtime.hepta")] = JOINT_SOURCE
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

    outer_raw=bind(outer/"report.json");outer_report=json.loads(outer_raw)
    need(outer_report["schema"]=="heptatorch.joint-training3471.sampled-paired-native.v1" and
         outer_report["status"]=="PASS_COMPLETE_RESOURCE_OBSERVED_PAIRED_NATIVE_BUILD" and
         outer_report["source"]==JOINT_SOURCE and outer_report["native"]==JOINT_NATIVE and
         outer_report["paired_report"]==JOINT_PAIR and outer_report["functions"]==3471 and
         outer_report["units"]==30 and outer_report["products_per_build"]==97 and
         outer_report["complete_input_count"]==76 and
         all(outer_report[k] is True for k in ("all_inputs_unchanged","all_original_resource_limits_preserved",
          "whole_original_resource_implementation_unchanged","whole_original_supervisor_unchanged")) and
         all(outer_report[k] is False for k in ("native_application_executed","Torch_executed",
          "numerical_qualification_transferred","full_pytorch_rewrite_complete")),
         "whole actual resource-controlled joint native result")
    outer_argv=[sys.executable,"-I","-S","-B",str(package/"build.py"),"--source-work",str(source_work),
        "--parent",str(parent),"--builder",str(repository),"--compiler",config["compiler"],"--linker",config["linker"],
        "--supervisor",str(supervisor),"--output",str(paired)]
    need(json.loads(bind(outer/"native-request.json"))==
         dict(argv=outer_argv,cwd=str(outer/"sampler-repository"),timeout_seconds=3600),
         "entire unchanged3600-second actual outer native intent")
    process=outer_report["process"]
    need(process==json.loads(bind(outer/"control/terminal.json"))==json.loads(bind(outer/"control/runner.json")) and
         process["argv"]==outer_argv and process["timeout_seconds"]==3600,
         "whole actual sampled native child records")
    _process(process,need,"actual joint3471 resource controlled pair",pid=True)
    for channel in ("stdout","stderr"):
        bind(outer/"control"/("runner."+channel),dict(bytes=process[channel+"_bytes"],sha256=process[channel+"_sha256"]))
    sampler=outer/"sampler-repository"
    resource_path=sampler/"tools/ci/common2699_original_groups_v1/resource.py"
    resource_raw=bind(resource_path,RESOURCE)
    need(bind(package/"basis-resource.py",RESOURCE)==resource_raw and
         bind(sampler/"tests/current_runtime_process.py",SUPERVISOR)==bind(supervisor,SUPERVISOR),
         "whole original sampler and supervisor copies")
    resource=load("ce_joint3471_original_complete_resource",resource_path)
    need(resource.ROOT==sampler and resource.ORIGINAL==sampler/"tests/current_runtime_process.py",
         "original resource module relocated only through its complete source path")
    start=json.loads(bind(outer/"resource-start.json"))
    sampled_raw=bind(outer/"control/resource-report.json",outer_report["resource_report"])
    sampled=json.loads(sampled_raw)
    need(start["profile"]==sampled["profile"]==JOINT_RESOURCE_LIMITS and
         resource.violation(start["actual"],JOINT_RESOURCE_LIMITS,startup=True) is None and
         resource.violation(sampled["initial"],JOINT_RESOURCE_LIMITS) is None and
         resource.violation(sampled["final"],JOINT_RESOURCE_LIMITS) is None and
         resource.violation(outer_report["final_resource"],JOINT_RESOURCE_LIMITS) is None and
         sampled["final_resource_violation"] is None and sampled["actual_process_resource_violation"] is None and
         sampled["numerical_qualification_granted"] is False and sampled["sample_count"]==outer_report["sample_count"]==81,
         "all original actual startup,81 sample and final resource predicates")
    need(sampled["minima"]["disk_free_bytes"]>=JOINT_RESOURCE_LIMITS["disk_reserve_bytes"] and
         sampled["minima"]["memory_available_bytes"]>=JOINT_RESOURCE_LIMITS["memory_reserve_bytes"] and
         max(sampled["peaks"]["group_logical_bytes"],sampled["peaks"]["group_allocated_bytes"])<
         JOINT_RESOURCE_LIMITS["stop_before_group_bytes"],"complete original minima and maximum output limits")
    derived_process,process_inverse=resource.derived_process()
    need(pin(derived_process)==dict(bytes=9918,sha256="902188899df8ea30cf5a2448d5b0085c4e21f277b33fd7e85db07ed44a5172ce") and
         bind(outer/"control/complete-process-derived.py")==derived_process and
         json.loads(bind(outer/"control/complete-process-inverse.json"))==process_inverse==sampled["complete_original_process_inverse"] and
         process_inverse["complete_original_file_inverse"] is True and
         process_inverse["original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged"] is True,
         "every original complete PID,cleanup,EOF and resource insertion inverse")
    wrapper_raw=bind(package/"resource_build.py",resource_config["wrapper_pin"])
    expected_outer_inputs=dict(producer_inputs)
    for path in (package/"resource_build.py",package/"build.py",package/"builder-lock.json",package/"basis-resource.py",
                 outer/"request-config.json",source_work/"aggregate.hepta",source_work/"source-admission.json",supervisor,
                 resource_path,sampler/"tests/current_runtime_process.py",outer/"native-request.json"):
        expected_outer_inputs[str(path)]=pin(bind(path))
    for relative,wanted in config["builder_pins"].items():expected_outer_inputs[str(repository/relative)]=wanted
    for name in ("compiler","linker"):expected_outer_inputs[config[name]]=config["tool_pins"][name]
    outer_inputs=json.loads(bind(outer/"complete-inputs.json"))
    need(outer_inputs==expected_outer_inputs and len(outer_inputs)==76,
         "all76 independently reconstructed actual resource-controller inputs")
    for path,wanted in outer_inputs.items():bind(Path(path),wanted)
    need(inventory(partition_dir)==partition_inventory,"entire current partition stable after complete reads")
    for build in builds:
        need(inventory(Path(build["path"]),exclude_report=True)==build["artifacts"],
             "all97 products,whole bytes and modes reread after both complete builds")
        bind(Path(build["path"])/"build.json",build["report"])
    for path,wanted in list(ledger.items()):bind(Path(path),wanted)
    return dict(schema="heptatorch.class-index-ce.joint3471-complete-paired-admission.v1",
        status="PASS_COMPLETE_ACTUAL_JOINT3471_PAIRED_ADMISSION",source=JOINT_SOURCE,native=JOINT_NATIVE,
        report=pin(pair_raw),outer_report=pin(outer_raw),functions=3471,units_per_build=30,products_per_build=97,
        inputs=ledger,input_modes=modes,complete_original3432_admission=predecessor,
        complete_actual_source_authority=source_authority,complete_actual_paired_authority=paired_authority,
        complete_source_proof=source_proof,complete_source_outer=pin(source_outer_raw),complete_source_request=pin(source_config_raw),
        all70_actual_source_inputs=expected_source_inputs,all55_source_derivation_inputs=producer_inputs,
        all78_actual_cold_inputs=expected_pair_inputs,all76_actual_resource_inputs=expected_outer_inputs,
        whole_original_joint_build_inverse=driver_inverse,actual_source_process=source_terminal,
        actual_phases=phase_records,partition_inventory=partition_inventory,
        comparison=dict(status="PASS_TWO_FRESH_BUILDS_ALL_BYTES_AND_MODES_IDENTICAL",builds=builds),
        resource_report=pin(sampled_raw),actual_resource_samples=81,raw_per_sample_JSONL_available=False,
        all_original_resource_and_process_gates=True,cold_builds_repeated=False,native_application_executed=False,
        Torch_executed=False,numerical_qualification_transferred=False,numerical_qualification_granted=False,
        full_pytorch_rewrite_complete=False)
