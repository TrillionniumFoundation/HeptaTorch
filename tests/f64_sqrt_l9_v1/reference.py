#!/usr/bin/env python3
"""Collect all frozen F64 inputs through the complete fixed real Torch wheel."""
import argparse
import json
import os
from pathlib import Path
import runpy
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding
import population

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "private-prefix", "population", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    repo, prefix = args.repository.resolve(strict=True), args.private_prefix.resolve(strict=True)
    output = args.output.absolute()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.no_site,
                 "private interpreter with isolated imports and original assertions")
    binding.need(Path.cwd().resolve() == repo and Path(sys.executable).resolve() == prefix / "bin/python3.12",
                 "explicit private CPython and original repository cwd")
    output.mkdir(parents=True, exist_ok=False)
    (output / "blobs").mkdir()
    inputs = binding.Inputs()
    result = dict(schema="heptatorch.f64-sqrt-runtime2475.actual-reference.v1", status="FAIL_INCOMPLETE",
        Torch_executed=False, native_executed=False, host_expected_values_computed=False,
        rows=[], failures=[], actual_process=dict(pid=os.getpid(), argv=list(sys.orig_argv),
            python=dict(path=str(Path(sys.executable).resolve()), **binding.identity(Path(sys.executable).read_bytes()))))
    try:
        binding.bind_sources(repo, inputs)
        raw = inputs.bind(args.population, binding.POPULATION)
        binding.need(raw == population.json_bytes(population.make()), "complete pre-frozen literal population")
        fixed = json.loads(raw)
        with (output / "population.json").open("xb") as stream:
            stream.write(raw)
        result["population"] = population.summary(fixed)
        os.environ.update(ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        sys.path.insert(0, str(repo / "tests"))
        from numeric_predicates.reference import tensor
        original = sys.argv
        try:
            sys.argv = [str(repo / "tests/pytorch_oracle.py"), str(output / "NO_NATIVE_EXECUTION"),
                str(output / "oracle-provenance.json"), str(repo / "compatibility/pytorch-oracle-lock.json")]
            context = runpy.run_path(str(repo / "tests/pytorch_oracle.py"), run_name="f64_wide_reference_only")
        finally:
            sys.argv = original
        torch, provenance = context["torch"], context["PROVENANCE"]
        binding.need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
            and all(x is True for x in provenance["checks"].values()), "eleven original Torch provenance checks")
        binding.need(Path(torch.__file__).resolve().is_relative_to(prefix), "actual Torch from private prefix")
        binding.need(torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1,
                     "actual AVX2 and one thread")
        result.update(Torch_executed=True, oracle_provenance=provenance, cpu_capability="AVX2",
            torch_threads=1, requested_cpu_capability="avx2", private_prefix=str(prefix),
            torch_module=str(Path(torch.__file__).resolve()))
        (output / "maps-before.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        rng = bytes(torch.get_rng_state().tolist())
        (output / "rng-before.bin").write_bytes(rng)
        for spec in fixed["cases"]:
            index = spec["index"]
            row = dict(index=index, spec=spec, accepted=False)
            try:
                source_bytes = struct.pack("<%dQ" % len(spec["storage_words"]), *spec["storage_words"])
                backing = (torch.frombuffer(bytearray(source_bytes), dtype=torch.float64).clone() if source_bytes else torch.empty((0,), dtype=torch.float64))
                source = (backing.reshape(spec["shape"]).clone(memory_format=torch.contiguous_format)
                    if spec["strides"] is None else backing.as_strided(spec["shape"], spec["strides"], spec["offset"]))
                before = tensor(torch, source, output)
                observed = getattr(torch, spec["operation"])(source)
                row.update(input=before, result=tensor(torch, observed, output), accepted=True,
                    fresh_tensor=source._cdata != observed._cdata,
                    fresh_storage=source.untyped_storage()._cdata != observed.untyped_storage()._cdata,
                    input_unchanged=tensor(torch, source, output) == before,
                    rng_unchanged=bytes(torch.get_rng_state().tolist()) == rng)
                binding.need(all(row[k] is True for k in ("fresh_tensor", "fresh_storage", "input_unchanged", "rng_unchanged")),
                    "complete source ownership and Generator preservation")
            except BaseException as error:
                row.update(accepted=False, error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
                result["failures"].append(index)
            binding.save(output / ("case-%04d.json" % index), row)
            result["rows"].append(row)
        (output / "maps-after.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        rng_after = bytes(torch.get_rng_state().tolist())
        (output / "rng-after.bin").write_bytes(rng_after)
        binding.need(rng_after == rng, "complete Torch RNG unchanged")
        inputs.recheck()
        result.update(cases=len(result["rows"]), all_inputs_unchanged=True, rng_unchanged=True)
        if len(result["rows"]) == 51 and not result["failures"]:
            result["status"] = "OBSERVED_COMPLETE_FIXED_TORCH_F64_SQRT51"
    except BaseException as error:
        result.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    result["inputs"] = inputs.records
    binding.save(output / "report.json", result)
    print(json.dumps({k: result.get(k) for k in ("status", "cases", "failures", "error")}), flush=True)
    return 0 if result["status"] == "OBSERVED_COMPLETE_FIXED_TORCH_F64_SQRT51" else 1

if __name__ == "__main__":
    raise SystemExit(main())
