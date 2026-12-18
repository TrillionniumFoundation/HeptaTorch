"""Use the shared actual a38 cold reader and reread both complete product trees."""
import json
import stat
import types
from pathlib import Path

SOURCE = dict(bytes=11127081, sha256="a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569")
IMAGE = dict(bytes=12533760, sha256="37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3")
PARENT = dict(bytes=11126583, sha256="dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a")
COLD = Path("/data/heptatorch-int64-lowrank-a38-portable-h-r150-v1/paired/cold")

def admit(config, read, pin, need):
    root = Path(__file__).resolve().parents[2]
    inputs = {}
    def bind(path, digest=None):
        path = Path(path)
        raw = read(path)
        actual = pin(raw)
        need(digest is None or actual["sha256"] == digest, "whole common cold-reader input " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == actual, "stable common cold-reader input " + str(path))
        inputs[str(path)] = actual
        return raw
    def fixed(path, wanted):
        raw = bind(path, wanted["sha256"])
        need(pin(raw) == wanted, "complete actual file size and digest " + str(path))
        return raw
    need(config["source"] == SOURCE and config["image"] == IMAGE and config["functions"] == 3397
         and config["units_planned"] == 29 and config["products_per_build"] == 94
         and Path(config["build_directory"]) == COLD / "native-first"
         and Path(config["paired_report_path"]) == COLD / "report.json",
         "one exact a38/37a candidate; no inherited numerical qualification")
    need(config["shared_cold_reader_main"] == "42e0159b3fd3f915ba1f6878dd70328875e74ada"
         and len(config["shared_cold_reader_files"]) == 7,
         "one whole established shared cold-reader capsule")
    for name, wanted in config["shared_cold_reader_files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts, "bounded shared reader member")
        fixed(root / name, wanted)
    path = root / "tools/current_runtime/qualification.py"
    qualification = bind(path)
    proof = json.loads(bind(root / "tools/current_runtime/successor_admission/qualification-a38-inverse.json"))
    basis = bind(root / "tools/current_runtime/successor_admission/qualification-basis3335.py")
    need(pin(qualification) == proof["derived"] and pin(basis) == proof["original"]
         and proof["all_original_object_link_EOF_stack_and_source_predicates_retained"] is True,
         "whole original shared cold-reader predicate provenance")
    inverse = qualification.decode()
    for edit in reversed(proof["edits"]):
        need(inverse.count(edit["after"]) == edit["count"], "shared cold-reader inverse cardinality")
        inverse = inverse.replace(edit["after"], edit["before"])
    need(inverse.encode() == basis, "every original shared qualification byte restored")
    module = types.ModuleType("int64_original94_actual_a38_shared_qualification")
    module.__file__ = str(path)
    exec(compile(qualification, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    pair_raw = fixed(COLD / "report.json", config["paired_report"])
    pair = json.loads(pair_raw)
    need(pair["schema"] == "heptatorch.original-native-block-current-source.r150.v1"
         and pair["status"] == "PASS_COMPLETE_SOURCE_BOUND_PAIRED_NATIVE_PRODUCTS"
         and pair["functions"] == 3397 and pair["partition_units"] == 29 and pair["product_count"] == 94
         and pair["source"] == SOURCE and pair["native"] == IMAGE
         and pair["source_report"] == config["source_admission"]
         and pair["source_admission_scheme"] == "complete one-function inverse plus original whole-source static gates",
         "entire actual paired build schema, identities and current source admission")
    for field in ("all_inputs_unchanged", "complete_frozen_builder_copies",
                  "complete_products_and_reports_reread_after_both_builds",
                  "complete_products_identical", "original_native_block_unmodified"):
        need(pair[field] is True, "complete actual paired cold predicate " + field)
    for field in ("Torch_executed", "native_application_executed", "previous_numerical_qualification_transferred",
                  "original_full_controller_source_prefix_executed", "parent_producers_regenerated_here",
                  "earlier_ancestor_source_producers_reexecuted"):
        need(pair[field] is False, "explicit actual paired cold scope " + field)
    admission_raw = fixed(COLD / "composed/source-admission.json", config["source_admission"])
    admission = json.loads(admission_raw)
    need(admission["status"] == "PASS_INT64_LOWRANK_SOURCE_INVERSE_AND_ORIGINAL_STATIC_GATES"
         and admission["schema"] == "heptatorch.int64-lowrank-argument-source-admission.r150.v1"
         and admission["source"] == SOURCE and admission["parent"] == PARENT
         and admission["functions"] == 3397 and admission["unchanged_whole_function_bodies"] == 3396
         and admission["changed_function"] == "ranknmm_restore_v1_previous_argument",
         "whole original current one-function source admission")
    for field in ("whole_parent_inverse_exact", "whole_edit_roundtrip_exact", "all3397_original_SSA_checks",
                  "original_call_ABI_and_DAG_checked", "original_dense_parser_checked",
                  "kernel_all170_admission_functions_unchanged",
                  "actual_kernel_both_admissions_dominate_first_allocation", "all_inputs_unchanged"):
        need(admission[field] is True, "entire actual current source predicate " + field)
    for field in ("native_built", "native_executed", "Torch_executed",
                  "numerical_qualification_transferred", "default_runtime_promoted", "full_pytorch_rewrite_complete"):
        need(admission[field] is False, "no source-only result promoted " + field)
    need(admission["audit"] == dict(network_attempts=0, process_attempts=0),
         "original source producer had no process or network execution")
    for filename, wanted in pair["inputs"].items():
        fixed(Path(filename), wanted)
    need([item["phase"] for item in pair["processes"]] == ["partition", "native-first", "native-second"],
         "complete original paired process census")
    for item in pair["processes"]:
        receipt = item["terminal"]
        need(receipt["started"] is True and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True and receipt["stderr_bytes"] == 0
             and not any(receipt.get(key) for key in ("timed_out", "forced_cleanup", "execution_error",
                 "cleanup_errors", "running_descendants_after_cleanup", "terminated_process_groups")),
             "original complete paired stage terminal " + item["phase"])
    products = {}
    builds = {}
    for name in ("native-first", "native-second"):
        directory = COLD / name
        wanted = config["both_build_reports"][name]
        need(pair["builds"][name]["build"] == wanted and pair["builds"][name]["source"] == SOURCE
             and pair["builds"][name]["native"] == IMAGE and pair["builds"][name]["units"] == 29
             and pair["builds"][name]["processes"] == 30 and pair["builds"][name]["product_count"] == 94,
             "whole actual named build receipt " + name)
        built = module.admit_build(directory, bind, wanted["sha256"])
        need(pin(bind(directory / "build.json")) == wanted and built["functions"] == 3397,
             "shared reader bound the exact complete build " + name)
        product_raw = fixed(COLD / (name + "-products.json"), config["product_inventory"])
        inventory = json.loads(product_raw)
        need(len(inventory) == 94 and pair["builds"][name]["products"] == config["product_inventory"],
             "all original94 actual cold products " + name)
        census = {path.relative_to(directory).as_posix() for path in directory.rglob("*") if path.is_file()}
        need(census == set(inventory) | {"build.json"}, "entire actual build-file census " + name)
        for relative, record in inventory.items():
            need(not Path(relative).is_absolute() and ".." not in Path(relative).parts,
                 "bounded complete product member")
            product = directory / relative
            raw = fixed(product, {key: record[key] for key in ("bytes", "sha256")})
            need(stat.S_IMODE(product.lstat().st_mode) == record["mode"], "actual complete product mode " + relative)
        products[name] = inventory
        builds[name] = dict(build=wanted, products=pin(product_raw), units=len(built["units"]),
                            processes=len(built["processes"]), native_bytes=built["native_bytes"],
                            native_sha256=built["native_sha256"])
    need(products["native-first"] == products["native-second"], "both whole94 product bytes and modes identical")
    for filename, wanted in inputs.items():
        need(pin(read(Path(filename))) == wanted, "all actual source/build/reader inputs unchanged")
    return dict(status="PASS_SHARED_A38_ORIGINAL_COLD_READER_AND_BOTH94_PRODUCTS",
                source=SOURCE, native=IMAGE, paired_report=pin(pair_raw), source_admission=pin(admission_raw),
                shared_reader=pin(qualification), shared_reader_inverse=proof, inputs=inputs, builds=builds,
                original_shared_object_link_stack_process_predicates_executed=True,
                complete_products_and_modes_identical=True, all_inputs_unchanged=True,
                native_tools_executed=False, native_application_executed=False, Torch_executed=False,
                numerical_qualification_transferred=False)
