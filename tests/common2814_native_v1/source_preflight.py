#!/usr/bin/env python3
"""Source-only complete inverse, actual path wiring, and fixed-original refusal controls."""
import argparse
import copy
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding as b


def main():
    b.c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
             "isolated full source preflight")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    b.arguments(parser)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    own = {name: b.c.identity(HERE / name) for name in b.OWN}
    for name in b.OWN:
        if name.endswith(".py"):
            compile((HERE / name).read_bytes(), str(HERE / name), "exec", dont_inherit=True, optimize=0)
    context = b.configure(args)
    before = {str(p): b.c.identity(p) for p in b.source_paths()}
    templates = {name: b.routines(profile)[1] for name, profile in b.profiles().items()}
    controls = []
    current = context.current
    for label, field, value in (
        ("wrong-source", "source_sha256", "0" * 64),
        ("wrong-unit-count", "units", current.profile["units"] + 1),
        ("wrong-parent", "parent_sha256", "0" * 64),
    ):
        bad = copy.deepcopy(current.profile)
        bad[field] = value
        rejected = False
        try:
            b.stage(bad, current.args.build_report, current.args.binary, current.predecessor_source,
                    current.ancestors, context.baseline_root)
        except (AssertionError, ValueError) as error:
            rejected = True
            message = str(error)
        b.c.need(rejected, (label, "actual whole-artifact refusal control"))
        controls.append(dict(label=label, changed_field=field, original=current.profile[field],
                             invalid=value, rejected=True, message=message))
    original = context.baseline_root / context.base.original().ORIGINAL
    raw = original.read_bytes()
    corrupt = args.output / "corrupt-original-native-reader.py"
    changed = raw.replace(b"report[\"objects_reused\"] is False", b"report[\"objects_reused\"] is True", 1)
    b.c.need(changed != raw, "negative original-source control changes a real predicate")
    corrupt.write_bytes(changed)
    rejected = False
    try:
        current.template.derive(corrupt, current.root, current.ancestors)
    except (AssertionError, ValueError) as error:
        rejected = True
        message = str(error)
    b.c.need(rejected, "changed original cold-reader predicate explicitly rejected")
    controls.append(dict(label="changed-original-object-reuse-predicate", original=b.c.identity(original),
                         actual_negative=b.c.identity(corrupt), rejected=True, message=message))
    helps = []
    for name in ("observe_build.py", "source_preflight.py"):
        argv = [sys.executable, "-I", "-S", "-B", str(HERE / name), "--help"]
        process = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=False)
        (args.output / (name + ".stdout")).write_bytes(process.stdout)
        (args.output / (name + ".stderr")).write_bytes(process.stderr)
        b.c.need(process.returncode == 0 and not process.stderr and b"--candidate-kind" in process.stdout,
                 (name, "actual complete command line"))
        helps.append(dict(argv=argv, exit_code=process.returncode, stdout=b.c.identity(args.output / (name + ".stdout")),
                          stderr=b.c.identity(args.output / (name + ".stderr")), stdout_EOF=True, stderr_EOF=True))
    after = {str(p): b.c.identity(p) for p in b.source_paths()}
    b.c.need(before == after and own == {name: b.c.identity(HERE / name) for name in b.OWN},
             "all complete actual original and new producers unchanged")
    report = dict(schema="heptatorch.f64-seed-singleton15.source-preflight.v1", status="PASS_SOURCE_ONLY",
        actual_profile=b.execution(), all_physical_sources=before, own_sources=own,
        complete_template_inverses=templates,
        complete_original_native_reader_inverses=[s.reader_inverse for s in context.stages],
        negative_controls=controls, real_command_line_checks=helps,
        complete_absolute_capture_map=b.capture_map(), all_sources_unchanged=True,
        full_ancestry_admission_executed=False, native_or_Torch_executed=False,
        numerical_or_backward_qualification_transferred=False)
    b.c.save(args.output / "report.json", report)
    print(json.dumps(dict(status=report["status"], sources=len(before), actual_help=len(helps),
        negative_controls=len(controls), report=b.c.identity(args.output / "report.json")), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
