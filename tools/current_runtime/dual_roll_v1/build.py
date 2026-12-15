#!/usr/bin/env python3
"""Cold-build the complete dual-AD plus roll source with the fixed image16 linker."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from compose import FOUNDATION, FOUNDATION_SHA, DONOR_SHA, identity, load, need

TOOLS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
}
POPULATION_SHA = "c254082feb64c23ca68264249eb4f7ab8caa490c9242244441f18d45d12288be"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "common", "donor", "donor-validation", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated cold builder with assertions enabled")
    need(identity(FOUNDATION.read_bytes())["sha256"] == FOUNDATION_SHA, "complete source-reader pin")
    read = load(FOUNDATION, "dual_roll_build_fixed_reader").read
    before = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected)
        before[str(path)] = identity(raw)
        return raw

    for name, pin in TOOLS.items():
        capture(getattr(args, name), pin)
    donor_validation = json.loads(capture(args.donor_validation))
    need(donor_validation["status"] in
         ("PASS_NATIVE_ROLL_ANALYTIC_CASES", "PASS_NATIVE_ROLL_ACTUAL_DIFFERENTIAL")
         and donor_validation["native_executed"] is True and donor_validation["smoke"] is False
         and donor_validation["cases"] == donor_validation["planned_cases"] == 4602
         and donor_validation["population_sha256"] == POPULATION_SHA
         and donor_validation["build"]["source_sha256"] == DONOR_SHA
         and donor_validation["build"]["functions"] == 2122
         and donor_validation["native_oom_recovery_executed"] is True,
         "frozen donor must have completed its entire own population and resource gate")
    for name, pin in donor_validation["sources"].items():
        capture(ROOT / name, pin)
    portable = ROOT / "tools/current_runtime/linker_image16_v1/portable.py"
    partition = ROOT / "tools/current_runtime/integrated_is_set_to1317_v1"
    for path in (args.parent, args.common, args.donor, HERE / "build.py", HERE / "compose.py", FOUNDATION,
                 portable, portable.with_name("native-lock.json"), partition / "partition_portable.py",
                 partition / "rng03.hepta", partition / "owners.hepta"):
        capture(path)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    processes = []

    def run(label, script, *arguments):
        command = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        started = time.monotonic()
        timed_out = False
        try:
            result = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=1200)
            code, stdout, stderr = result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired as error:
            timed_out = True
            code, stdout, stderr = None, error.stdout or b"", error.stderr or b""
        (output / "processes" / (label + ".stdout")).write_bytes(stdout)
        (output / "processes" / (label + ".stderr")).write_bytes(stderr)
        processes.append(dict(stage=label, argv=command, exit_code=code, timed_out=timed_out,
            seconds=time.monotonic() - started, stdout=identity(stdout), stderr=identity(stderr),
            stdout_eof=not timed_out, stderr_eof=not timed_out))
        (output / "processes.json").write_text(json.dumps(processes, indent=2, sort_keys=True) + "\n")
        if code != 0:
            sys.stderr.buffer.write(stderr)
        need(code == 0 and not timed_out, "actual cold-build stage failed: " + label)
        print(json.dumps(dict(stage=label, exit_code=0, stdout=stdout.decode()), sort_keys=True), flush=True)

    run("compose", HERE / "compose.py", "--parent", args.parent.resolve(), "--common", args.common.resolve(),
        "--donor", args.donor.resolve(), "--output", output / "composed")
    run("partition", partition / "partition_portable.py", "--runtime", output / "composed/aggregate.hepta",
        "--rng", partition / "rng03.hepta", "--owners", partition / "owners.hepta",
        "--name", "dual-roll228-v1", "--prefix", "hiadualroll", "--output", output / "source")
    run("native", portable, "--manifest", output / "source/manifest.json", "--source-root", output / "source",
        "--compiler", args.compiler.resolve(), "--linker", args.linker.resolve(), "--output", output / "native")
    admission = json.loads(read(output / "composed/source-admission.json"))
    build = json.loads(read(output / "native/build.json"))
    elf = read(output / "native/heptatorch")
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == admission["functions"]
         and build["source_sha256"] == admission["source_sha256"]
         and build["objects_reused"] is False and build["all_inputs_unchanged"] is True
         and build["native_sha256"] == identity(elf)["sha256"]
         and all(build[name + "_sha256"] == pin for name, pin in TOOLS.items()),
         "complete actual fresh native build with the independent linker pin")
    need(len(elf) <= 16 << 20 and build["limits"]["image_bytes"] == 16 << 20,
         "explicit 16 MiB application image profile")
    need(all(identity(read(path)) == pin for path, pin in before.items()),
         "all complete input bytes unchanged after actual cold build")
    result = dict(schema="heptatorch.dual-roll.cold-build.v1", status="PASS_NATIVE_BUILD_ONLY",
        functions=build["functions"], units=build["units_planned"], prefix="hiadualroll",
        source_sha256=build["source_sha256"], native_sha256=build["native_sha256"], native_bytes=len(elf),
        application_maximum_bytes=16 << 20, compiler_sha256=TOOLS["compiler"], linker_sha256=TOOLS["linker"],
        complete_parent_donor_and_common_inverses=True,
        source_admission=identity(read(output / "composed/source-admission.json")),
        actual_build=identity(read(output / "native/build.json")), donor_validation=identity(read(args.donor_validation)),
        processes=processes, inputs=before, objects_reused=False, all_inputs_unchanged=True,
        native_toolchain_rebuilt_by_this_command=False, native_application_built=True,
        native_application_executed=False, old_native_qualification_transferred=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    (output / "candidate.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "functions", "units", "source_sha256",
        "native_sha256", "native_bytes")}, sort_keys=True))


if __name__ == "__main__":
    main()
