"""Source-only whole inverses and actual CLI checks; executes no Torch or native."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_check_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--original-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated source checker")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    try:
        binding = c.load(HERE / "binding.py", "inplace_source_whole_binding")
        old = args.original_root.absolute() / binding.ORIGINAL
        inputs = {str(path): dict(c.identity(path), mode=path.stat().st_mode & 0o7777)
                  for path in set(c.source_paths()) | {old}}
        for path in HERE.glob("*.py"):
            compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0)
        _, derivation = binding.derive(old, c.ROOT, tuple(Path("/unexecuted-source-only") / name for name in binding.ANCESTORS))
        c.need(derivation["complete_original_file_inverse"], "entire unchanged cold artifact reader restored")
        review = c.read(HERE / "control-review-v2.json")
        actual = (HERE / "controls.py").read_text()
        added = review["new_allocator_source_domain_function"]
        c.need(actual.endswith(added), "one explicit new allocator source-domain predicate")
        inverse = actual[:-len(added)]
        for edit in reversed(review["changes"]):
            c.need(inverse.count(edit["after"]) == edit["occurrences"], "exact reviewed control inverse occurrence")
            inverse = inverse.replace(edit["after"], edit["before"])
        c.need(inverse == review["prior_complete_controls"],
               "complete pre-execution control draft restored; no failed native result relabeled")
        allocator = c.read(HERE / "allocator-inputs.json")
        for name, row in allocator["functions"].items():
            raw = row["complete_body"].encode()
            c.need(len(raw) == row["bytes"] and c.sha(raw) == row["sha256"]
                   and raw.startswith(("fn " + name + "(").encode()) and raw.endswith(b"\nend\n"),
                   (name, "complete fixed original allocator body"))
        modules = c.helpers()
        native = c.load(HERE / "native.py", "inplace_source_literal_predicates")
        producer = c.load(HERE / "discover_reference.py", "inplace_source_original_recipes")
        reader = c.load(HERE / "reference.py", "inplace_source_reference")
        c.need(c.identity(HERE / "discover_reference.py")["sha256"] == reader.PRODUCER,
               "complete original actual producer unchanged")
        recipes = producer.cases()
        c.need(len(recipes) == 289, "entire fixed recipe population")
        recipe_packets = []
        for recipe in recipes:
            wires = []
            for wire in (modules["wire"], modules["pure"]):
                # The old independent pure module names the request-local
                # helper ref; no original function is replaced.
                reference = wire.reference if hasattr(wire, "reference") else wire.ref
                commands = [native.creation(wire, recipe), native.alias(wire, reference(1), len(recipe["shape"])),
                            native.command(reference(1), 1), native.command(reference(2), 2)]
                wires.append(wire.packet(commands))
            c.need(wires[0] == wires[1], "complete original wire and pure packet construction agree")
            recipe_packets.append(dict(id=recipe["id"], bytes=len(wires[0]), sha256=c.sha(wires[0])))
        planned = native.population([dict(id=recipe["id"], operator=operator, original_recipe=recipe)
            for recipe in recipes for operator in reader.OPERATORS])
        c.need(len(planned) == 630 and sum(kind == "view" for _, kind in planned) == 52,
               "fixed full root/view source plan; not a numerical observation")
        helps = {}
        for name in ("run.py", "replay.py", "reference.py", "lock_reference.py", "observe_build.py", "resource.py"):
            argv = [sys.executable, "-I", "-S", "-B", str(HERE / name), "--help"]
            completed = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, timeout=30, check=False)
            (output / (name + ".stdout")).write_bytes(completed.stdout)
            (output / (name + ".stderr")).write_bytes(completed.stderr)
            c.need(completed.returncode == 0 and completed.stdout and not completed.stderr,
                   (name, "actual complete CLI help exit and streams"))
            helps[name] = dict(argv=argv, returncode=completed.returncode,
                stdout=c.identity(output / (name + ".stdout")), stderr=c.identity(output / (name + ".stderr")))
        resource = c.load(HERE / "resource.py", "inplace_source_original_resource")
        _, resource_inverse = resource.original_resource().derived_process()
        c.need(resource_inverse["complete_original_file_inverse"], "full original exact-PID supervisor inverse")
        c.need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
               "no Torch import or actual reference recapture in source checking")
        c.need(inputs == {path: dict(c.identity(path), mode=Path(path).stat().st_mode & 0o7777) for path in inputs},
               "all complete original and new source bytes/modes unchanged")
        report = dict(schema="heptatorch.inplace-not.source-only-check.v1",
            status="PASS_COMPLETE_SOURCE_INVERSES_ORIGINAL_READERS_AND_REAL_CLI_HELP",
            complete_cold_reader_inverse=derivation, complete_prior_control_file_inverse=True,
            pre_execution_control_correction=review, allocator_source_domain=allocator,
            full_original_resource_inverse=resource_inverse, full_original_helpers=c.PINS,
            all_inputs=inputs, real_cli_helps=helps, complete_original_recipe_packets=recipe_packets,
            planned_reference_recipes=289, planned_reference_calls=1156,
            planned_native_cases=630, planned_literal_calls=1260, planned_child_sessions=633,
            native_executed=False, Torch_executed=False, whole_build_admission_executed=False,
            numerical_qualification_granted=False)
        c.save(output / "report.json", report)
        print(json.dumps(dict(status=report["status"], sources=len(inputs), actual_cli_helps=len(helps),
                              complete_old_helpers=len(c.PINS), native_executed=False, Torch_executed=False), sort_keys=True))
    except BaseException:
        c.save(output / "failure.json", dict(status="FAIL_SOURCE_CHECK_RETAINED", traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
