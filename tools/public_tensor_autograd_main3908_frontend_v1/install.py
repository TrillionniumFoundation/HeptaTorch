#!/usr/bin/env python3
"""Add the finite native Tensor entry to one already qualified dtype package."""
import argparse
import importlib.util
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def helper():
    path = ROOT / "tests/public_tensor_autograd_main3908_frontend_v1/common.py"
    specification = importlib.util.spec_from_file_location("public_tensor_install_support", path)
    result = importlib.util.module_from_spec(specification)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def install(args):
    c = helper()
    c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "isolated unoptimized CPython source installer")
    contract, observed = c.sources()
    legacy = args.legacy_root.resolve(strict=True)
    frontend = args.dtype_frontend.resolve(strict=True)
    output = args.output.absolute()
    c.need(output == output.resolve() and not output.exists(), "fresh installation receipt directory")
    original = {}
    for name, pin in contract["complete_original_dtype_files"].items():
        unused, fact = c.whole(frontend / name, pin)
        original[str(frontend / name)] = fact
    observed.update(original)
    old = c.module(frontend / "tests/public_dtype_frontend_v1/common.py",
        "tensor_fixed_original_dtype_join",
        contract["complete_original_dtype_files"]["tests/public_dtype_frontend_v1/common.py"])
    ctx = old.context(legacy, args.dtype_installation)
    before = {name: c.whole(legacy / name, fact["identity"])[1]
              for name, fact in ctx["installation"]["installed_package"].items()}
    c.need(len(before) == 4, "all four original installed dtype files")
    pure_raw, pure_fact = c.whole(args.dtype_qualification)
    pure = c.decode(pure_raw)
    c.need(pure["schema"] == "heptatorch.public.dtype-complete-readback.v1"
           and pure["status"] == "PASS_COMPLETE_ORIGINAL_DTYPE_PUBLIC_ENTRY_TWO_COLD_AND_SCOPED_PICKLE_READBACK"
           and pure["actual_public_entry_receipts_received"] is True
           and pure["all_original_semantic_assertions_retained"] is True
           and pure["all_complete_inputs_unchanged"] is True
           and pure["complete_two_cold_join"]["actual_public_argument_rows"] == 60372
           and pure["complete_two_cold_join"]["actual_property_observations"] == 658
           and pure["complete_two_cold_join"]["actual_object_controls"] == 2504
           and pure["complete_two_cold_join"]["actual_surviving_owner_modes"] == 8
           and pure["complete_two_cold_join"]["actual_pickle_value_protocol_pairs"] == 684
           and pure["complete_two_cold_join"]["actual_pickle_type_protocol_pairs"] == 12,
           "the complete original public dtype regression remains a prerequisite")
    admission = [pure_fact, c.whole(args.dtype_installation)[1]]
    for path, pin in pure["inputs"].items():
        ctx["inputs"].read(path, pin)
    producer = pure["original_producer"]
    producer_raw, producer_fact = c.whole(producer["path"], {key: producer[key] for key in ("bytes", "sha256")})
    c.need(c.decode(producer_raw)["complete_two_cold_join"] == pure["complete_two_cold_join"],
           "the unchanged original six-process producer agrees in full")
    admission.append(producer_fact)
    # Import no Tensor source and execute no native image during installation.
    installed = {}
    for name, pin in contract["installed_package"].items():
        source = HERE / "package" / name
        raw, source_fact = c.whole(source, pin)
        destination = legacy / name
        c.need(destination.resolve() == destination and not destination.exists(),
               "install only new regular public Tensor files")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(raw)
        installed[name] = c.whole(destination, pin)[1]
        observed[str(source)] = source_fact
    c.need(len(installed) == 15 and not set(installed) & set(before),
           "fifteen explicit Tensor files including four new Exp source helpers; no original dtype replacement")
    for name, fact in before.items():
        c.need(c.whole(legacy / name, fact["identity"])[1] == fact, "original dtype file unchanged")
    original_input_readback = old.finish(ctx)
    c.recheck(observed)
    result = dict(schema="heptatorch.public.tensor-autograd-installation.v1",
        status="PASS_PUBLIC_TENSOR_AUTOGRAD_SOURCE_INSTALLATION_UNEXECUTED",
        source_root=str(ROOT), package_root=str(legacy),
        source_contract=observed[str(ROOT / "tools/public_tensor_autograd_main3908_frontend_v1/contract.json")],
        source=contract["source"], native=contract["native"],
        dtype_installation=str(args.dtype_installation.resolve()),
        dtype_qualification=str(args.dtype_qualification.resolve()),
        dtype_runtime_directories=[row["directory"] for row in ctx["installation"]["cold"]],
        installed_files=installed, unchanged_dtype_files=before,
        complete_admission_inputs=admission, complete_source_custody=observed,
        original_dtype_complete_two_cold_join=pure["complete_two_cold_join"],
        original_dtype_complete_input_readback=original_input_readback,
        original_dtype_sources_changed=False, native_dtype_table_added=False,
        native_executed=False, public_Tensor_API_executed=False,
        full_frontend_qualified=False, canonical_default_changed=False,
        global_coverage_counts_changed=False)
    output.mkdir(parents=True)
    c.dump(output / "installation.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("legacy-root", "dtype-frontend", "dtype-installation", "dtype-qualification", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        result = install(args)
        print(result["status"], flush=True)
        return result
    except BaseException:
        helper().dump(args.output / "failure.json",
            dict(status="FAIL_PUBLIC_TENSOR_INSTALLATION", traceback=traceback.format_exc(),
                 public_Tensor_API_executed=False, native_executed=False))
        raise


if __name__ == "__main__":
    main()
