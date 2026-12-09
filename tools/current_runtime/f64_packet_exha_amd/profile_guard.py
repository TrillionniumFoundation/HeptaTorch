#!/usr/bin/env python3
"""Refuse an unmeasured host/dispatch and verify its complete RSQRT primitive."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent.parent / "f64_sqrt_exha_amd"


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for raw in iter(lambda: stream.read(1 << 20), b""):
            digest.update(raw)
    return digest.hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError("unqualified EXHA AMD profile: " + message)


def observe(output):
    import torch
    contract = json.loads((Path(__file__).resolve().parent / "measured-profile-contract.json").read_bytes())
    expected = contract["profile"]
    output.mkdir(parents=True, exist_ok=False)
    cpu = dict(line.split(":", 1) for line in Path("/proc/cpuinfo").read_text().split("\n\n", 1)[0].splitlines() if ":" in line)
    cpu = {key.strip(): value.strip() for key, value in cpu.items()}
    need(cpu.get("vendor_id") == expected["vendor_id"], "CPU vendor differs")
    need(cpu.get("model name") == expected["model_name"], "CPU model differs")
    for key in ("ATEN_CPU_CAPABILITY", "MKL_ENABLE_INSTRUCTIONS", "MKL_CBWR"):
        need(os.environ.get(key) == expected[key], key + " differs")
    for key in ("MKL_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        need(os.environ.get(key) == "1", key + " must be one")
    need(torch.__version__ == expected["torch_version"], "Torch version differs")
    need(torch.backends.cpu.get_cpu_capability() == "AVX2", "ATen dispatch differs")
    need(torch.get_num_threads() == 1, "Torch thread count differs")
    need(expected["mkl_version"] in torch.__config__.show(), "MKL build differs")
    library_path = Path(torch.__file__).resolve().parent / "lib/libtorch_cpu.so"
    library_hash = sha(library_path)
    need(library_hash == expected["libtorch_cpu_sha256"], "MKL-containing library differs")
    library = ctypes.CDLL(str(library_path))
    detector = library.mkl_vml_serv_cpu_detect
    detector.argtypes, detector.restype = (), ctypes.c_int
    index_function = library.mkl_vml_kernel_GetTTableIndexM
    index_function.argtypes = (ctypes.c_int, ctypes.c_int)
    index_function.restype = ctypes.c_int
    detected = detector()
    index = index_function(detected, 2)
    need(detected == expected["dispatch_cpu_value"] and index == expected["ha_table_index"], "VM dispatch index differs")
    table = (ctypes.c_void_p * 18).in_dll(library, "mkl_vml_kernel_dSqrt_ttab")
    selected = ctypes.cast(getattr(library, expected["selected_table_symbol"]), ctypes.c_void_p).value
    need(table[index] == selected, "VM table function differs")
    compiler = shutil.which("gcc")
    need(compiler is not None, "gcc is required for the independent primitive probe")
    executable = output / "seed-probe"
    argv = [compiler, "-std=c11", "-O2", "-fno-fast-math", "-ffp-contract=off", "-msse2",
            str(HERE / "seed_probe.c"), "-o", str(executable)]
    compiled = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    (output / "compile.stdout").write_bytes(compiled.stdout)
    (output / "compile.stderr").write_bytes(compiled.stderr)
    need(compiled.returncode == 0, "independent primitive probe failed to compile")
    observed = subprocess.run([str(executable)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    (output / "rsqrt-seeds.bin").write_bytes(observed.stdout)
    (output / "probe.stderr").write_bytes(observed.stderr)
    need(observed.returncode == 0, "hardware seed buckets are not uniform")
    primitive_report = json.loads(observed.stderr)
    need(primitive_report == {"independent_rsqrt_inputs": 16777216, "buckets": 8192,
                             "bucket_width": 2048, "all_bucket_members_equal": True,
                             "torch_sqrt_called": False}, "complete primitive proof absent")
    need(observed.stdout == (HERE / "rsqrt-seeds.bin").read_bytes(), "hardware RSQRT seed profile differs")
    need(sha(output / "rsqrt-seeds.bin") == contract["primitive_sha256"], "pinned RSQRT primitive differs")
    packed_executable = output / "packed-seed-probe"
    packed_argv = [compiler, "-std=c11", "-O2", "-fno-fast-math", "-ffp-contract=off", "-msse2",
                   str(HERE / "packed_seed_probe.c"), "-o", str(packed_executable)]
    packed_compilation = subprocess.run(packed_argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    (output / "packed-compile.stdout").write_bytes(packed_compilation.stdout)
    (output / "packed-compile.stderr").write_bytes(packed_compilation.stderr)
    need(packed_compilation.returncode == 0, "packed primitive probe failed to compile")
    packed = subprocess.run([str(packed_executable)], input=observed.stdout,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    (output / "packed-probe.stdout").write_bytes(packed.stdout)
    (output / "packed-probe.stderr").write_bytes(packed.stderr)
    need(packed.returncode == 0, "packed RSQRT differs from the measured scalar primitive")
    packed_report = json.loads(packed.stdout)
    need(packed_report == {"instruction": "RSQRTPS", "independent_rsqrt_inputs": 16777216,
                          "buckets": 8192, "all_words_equal_scalar_table": True,
                          "torch_sqrt_called": False}, "complete packed primitive proof absent")
    report = {"schema": "heptatorch.f64-sqrt-exha-amd-profile.v1", "status": "PROFILE_VERIFIED",
              "cpu": {key: cpu[key] for key in ("vendor_id", "model name", "cpu family", "model", "stepping", "flags")},
              "environment": {key: os.environ.get(key) for key in
                              ("ATEN_CPU_CAPABILITY", "MKL_ENABLE_INSTRUCTIONS", "MKL_CBWR", "MKL_NUM_THREADS",
                               "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS")},
              "torch_version": torch.__version__, "torch_git_version": torch.version.git_version,
              "torch_config": torch.__config__.show(), "library_sha256": library_hash,
              "dispatch_cpu_value": detected, "ha_table_index": index,
              "selected_table_symbol": expected["selected_table_symbol"],
              "primitive": primitive_report, "primitive_sha256": contract["primitive_sha256"],
              "probe_source_sha256": sha(HERE / "seed_probe.c"), "probe_executable_sha256": sha(executable),
              "compiler_argv": argv, "compiler_sha256": sha(Path(compiler).resolve()),
              "compiler_version": subprocess.run([compiler, "--version"], check=True, stdout=subprocess.PIPE).stdout.decode(),
              "compile_exit_code": compiled.returncode, "probe_exit_code": observed.returncode,
              "packed_primitive": packed_report, "packed_compiler_argv": packed_argv,
              "packed_source_sha256": sha(HERE / "packed_seed_probe.c"),
              "packed_executable_sha256": sha(packed_executable),
              "packed_compile_exit_code": packed_compilation.returncode, "packed_probe_exit_code": packed.returncode,
              "library_modified": False, "oracle_environment_replaced": False,
              "native_hia_execution_performed_here": False, "canonical_credit": False}
    (output / "profile.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = observe(args.output)
    print(json.dumps({key: report[key] for key in ("status", "dispatch_cpu_value", "selected_table_symbol", "primitive_sha256")}))
