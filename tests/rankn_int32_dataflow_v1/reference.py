#!/usr/bin/env python3
"""Run real pinned PyTorch independently of the native implementation."""
import argparse
import gzip
import weakref
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--wheel", type=Path, required=True)
    args = ap.parse_args()
    if not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize:
        raise RuntimeError("run reference with Python -I -B, without -O")
    if sys.version_info[:2] != (3, 12) or platform.machine() != "x86_64" or sys.platform != "linux":
        raise RuntimeError("reference requires Linux x86-64 CPython 3.12")
    spec = importlib.util.spec_from_file_location("rankn_independent_inputs", Path(__file__).with_name("cases.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    if torch.__version__ != "2.15.0+cpu" or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e":
        raise RuntimeError("reference does not match the fixed official 2.15.0 CPU build")
    if any(getattr(torch.version, k, None) is not None for k in ("cuda", "hip", "xpu")):
        raise RuntimeError("reference must use the fixed CPU backend")
    torch.set_num_threads(1)
    custody_path = Path(__file__).resolve().parents[1] / "unified_owned_sgd_v1/gate_support.py"
    assert hashlib.sha256(custody_path.read_bytes()).hexdigest() == "1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"
    custody_spec = importlib.util.spec_from_file_location("int32_factory_actual_reference_custody", custody_path)
    custody = importlib.util.module_from_spec(custody_spec)
    custody_spec.loader.exec_module(custody)
    inputs = custody.Inputs()
    sources = custody.module(Path(__file__).with_name("sources.py"), "int32_factory_complete_recipe_sources", inputs)
    _, source_proof = sources.proof()
    for path, pin in source_proof["complete_inputs"].items():
        inputs.read(path, pin)
    inputs.read(Path(__file__).resolve())
    inputs.read(custody_path)
    checked_torch, helper, anchor, installed_before = custody.actual_torch(inputs, args.wheel.absolute())
    assert checked_torch is torch
    rows = module.cases()
    assert len(rows) == 1940 and sum(row['dtype'] == 7 for row in rows) == 284
    args.output.mkdir(parents=True, exist_ok=False)
    custody.dump(args.output / "installed-before.json", installed_before)
    started = time.monotonic()

    def snapshot(x):
        logical = x.clone(memory_format=torch.contiguous_format)
        assert logical.storage_offset() == 0
        raw = bytes(logical.untyped_storage())
        assert len(raw) == x.numel() * x.element_size()
        return dict(shape=list(x.shape), strides=list(x.stride()), offset=x.storage_offset(),
                    numel=x.numel(), dtype=str(x.dtype), width=x.element_size(),
                    logical_hex=raw.hex(), contiguous_strides=list(logical.stride()),
                    storage_bytes=len(bytes(x.untyped_storage())), requires_grad=x.requires_grad,
                    is_view=bool(x._is_view()), version=x._version)

    with (args.output / "observations.jsonl").open("x") as out:
        for index, row in enumerate(rows):
            raw = bytearray.fromhex(row["physical_hex"])
            root = torch.frombuffer(raw, dtype=getattr(torch, row["dtype_name"]))
            x = torch.as_strided(root, row["shape"], row["strides"], row["offset"]).detach()
            alias_row = module.alias_recipe(row)
            alias = torch.as_strided(x, alias_row["shape"], alias_row["strides"], alias_row["offset"]).detach()
            copy = x.clone(memory_format=torch.contiguous_format)
            source_before = bytes(x.untyped_storage())
            observed = snapshot(x)
            alias_observed = snapshot(alias)
            copy_observed = snapshot(copy)
            assert bytes(x.untyped_storage()) == source_before == bytes.fromhex(row["physical_hex"])
            assert alias.untyped_storage()._cdata == x.untyped_storage()._cdata
            assert copy.untyped_storage()._cdata != x.untyped_storage()._cdata
            mutation = None
            if row["dtype"] == 7:
                def physical_snapshot(tensor):
                    return dict(snapshot(tensor), physical_hex=bytes(tensor.untyped_storage()).hex())
                def states(**tensors):
                    return {name: physical_snapshot(tensor) for name, tensor in tensors.items()}
                word_indices = (index % 8, (index + 3) % 8, (index + 5) % 8)
                scalar_words = [module.BITS[7][i] for i in word_indices]
                scalar_values = [word if word < (1 << 31) else word - (1 << 32) for word in scalar_words]
                before_mutation = states(source=x, alias=alias, copy=copy)
                alias.fill_(scalar_values[0])
                after_first = states(source=x, alias=alias, copy=copy)
                assert x._version == alias._version == 1 and copy._version == 0
                copy_after = alias.clone(memory_format=torch.contiguous_format)
                copied_after_first = physical_snapshot(copy_after)
                assert copy_after._version == 0 and copy_after.untyped_storage()._cdata not in (
                    alias.untyped_storage()._cdata, copy.untyped_storage()._cdata)
                old_source = weakref.ref(x)
                del x
                assert old_source() is None
                alias.fill_(scalar_values[1])
                after_second = states(alias=alias, copy=copy, copy_after=copy_after)
                assert alias._version == 2 and copy._version == copy_after._version == 0
                copy.fill_(scalar_values[2])
                after_third = states(alias=alias, copy=copy, copy_after=copy_after)
                assert alias._version == 2 and copy._version == 1 and copy_after._version == 0
                assert after_first["copy"] == before_mutation["copy"] == after_second["copy"]
                assert after_second["copy_after"] == after_third["copy_after"] == copied_after_first
                assert after_second["alias"] == after_third["alias"]
                mutation = dict(scalar_words=scalar_words, scalar_values=scalar_values,
                    initial=before_mutation, after_first=after_first, copied_after_first=copied_after_first,
                    after_second=after_second, after_third=after_third, source_object_reclaimed=True,
                    actual_successful_fill_calls=3, shared_alias_version=True,
                    independent_copies_after_original_release=True)
            out.write(json.dumps(dict(input=row, source=observed, alias=alias_observed, copy=copy_observed,
                                      shared_alias_storage=True, independent_copy_storage=True,
                                      **({"mutation": mutation} if mutation is not None else {})), sort_keys=True)+"\n")
            if (index + 1) % 100 == 0:
                out.flush()
                print(json.dumps(dict(stage="torch-reference", completed=index+1, total=len(rows))), flush=True)
    original = (args.output / "observations.jsonl").read_bytes()
    packed = gzip.compress(original, compresslevel=9, mtime=0)
    (args.output / "observations.jsonl.gz").write_bytes(packed)
    installed_after = helper.installed_members(torch, anchor)
    assert installed_before == installed_after
    custody.dump(args.output / "installed-after.json", installed_after)
    assert sources.proof()[1] == source_proof
    inputs.recheck()
    producer_sources = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__), Path(__file__).with_name("cases.py"))}
    report = dict(schema="heptatorch.int32-dataflow.reference.v1", status="PASS_INT32_FACTORY_PINNED_TORCH_REFERENCE", cases=len(rows),
                  full_matrix=len(rows) == 1940, original_six_dtype_cases=1656, added_Int32_cases=284,
                  mutation_cases=284, actual_successful_fill_calls=852, cases_sha256=module.digest(rows),
                  observations_sha256=hashlib.sha256(original).hexdigest(), sources=producer_sources,
                  observations=custody.identity(original), observations_archive=custody.identity(packed),
                  complete_original_recipe_derivation=source_proof,
                  official_wheel=custody.WHEEL, installed_members=installed_before["count"],
                  complete_installed_members_unchanged=True, inputs=inputs.records,
                  full_pytorch_rewrite_complete=False, runtime_qualified=False,
                  torch_version=torch.__version__, torch_git=torch.version.git_version,
                  python_version=sys.version, executable=sys.executable, process_id=os.getpid(),
                  cpu_capability=torch.backends.cpu.get_cpu_capability(), native_executed=False,
                  elapsed_seconds=time.monotonic()-started)
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
