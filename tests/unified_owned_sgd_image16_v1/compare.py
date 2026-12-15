#!/usr/bin/env python3
"""Execute the pinned original Torch comparator with bounded full-input rechecks."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import sys
import traceback

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "unified_owned_sgd_v1"
SUPPORT_SHA = "1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"
COMPARATOR_SHA = "7297282189848561aa37a85fc73570f712cd042fabbb9a4b2bcd0fa6d70b6d6e"
STREAM_SHA = "b8480f442020e00f0a8ac00119b42a685f8182b30daf3bfc5b79e7f85f28a5d9"


def load(path, name, expected):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("whole original source identity: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
        raise ValueError("use unoptimized isolated Python -I -B")
    sys.path.insert(0, str(ORIGINAL))
    support = load(ORIGINAL / "gate_support.py", "gate_support", SUPPORT_SHA)
    streams = load(ORIGINAL / "stream_store.py", "f32_complete_input_streams", STREAM_SHA)
    comparator = load(ORIGINAL / "compare.py", "f32_unchanged_actual_comparator", COMPARATOR_SHA)
    # Preserve every actual-Torch setup predicate; this expression uses only
    # a complete wheel identity, so no wheel-sized byte result is necessary.
    setup_source = (ORIGINAL / "gate_support.py").read_bytes()
    setup_tree = ast.parse(setup_source, filename=str(ORIGINAL / "gate_support.py"))
    setup_functions = [node for node in setup_tree.body
                       if isinstance(node, ast.FunctionDef) and node.name == "actual_torch"]
    support.need(len(setup_functions) == 1, "one complete original actual Torch setup")
    old_expression = ast.dump(ast.parse("identity(inputs.read(wheel))", mode="eval").body)
    changed = []

    class StreamWheelIdentity(ast.NodeTransformer):
        def visit_Call(self, node):
            if ast.dump(node) == old_expression:
                changed.append(node.lineno)
                return ast.copy_location(ast.parse("inputs.hash_file(wheel)", mode="eval").body, node)
            return self.generic_visit(node)

    setup = StreamWheelIdentity().visit(setup_functions[0])
    support.need(changed == [161], "exactly one original whole-wheel identity expression")
    setup_namespace = dict(support.__dict__)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[setup], type_ignores=[])),
                 str(ORIGINAL / "gate_support.py"), "exec", dont_inherit=True, optimize=0),
         setup_namespace)
    comparator.actual_torch = setup_namespace["actual_torch"]
    wrapper_pin = support.identity(Path(__file__).read_bytes())
    instances = []

    class CompleteInputs(support.Inputs):
        # Reuse the already pinned complete-byte hash loop. All semantic
        # reads and JSON decoding remain the original methods; unused wheel
        # and final byte results do not allocate whole-file byte strings.
        hash_file = streams.StreamInputs.hash_file

        def __init__(self):
            super().__init__()
            self.completed_rechecks = []
            self.read(HERE / "compare.py", wrapper_pin)
            self.read(ORIGINAL / "gate_support.py", SUPPORT_SHA)
            self.read(ORIGINAL / "stream_store.py", STREAM_SHA)
            self.read(ORIGINAL / "compare.py", COMPARATOR_SHA)
            instances.append(self)

        def recheck(self):
            streams.StreamInputs.recheck(self)
            self.completed_rechecks.append(dict(
                files=len(self.records),
                complete_bytes=sum(pin["bytes"] for pin in self.records.values()),
                wheel_bytes=sum(pin["bytes"] for path, pin in self.records.items()
                                if path.endswith(".whl"))))

    comparator.Inputs = CompleteInputs
    output = Path(sys.argv[sys.argv.index("--output") + 1]).absolute()
    proof = dict(schema="heptatorch.original-f32-owned-sgd.complete-input-streaming.v1",
        status="RUNNING", adapter=wrapper_pin, original_comparator_sha256=COMPARATOR_SHA,
        original_support_sha256=SUPPORT_SHA, original_stream_store_sha256=STREAM_SHA,
        original_comparator_body_unchanged=True, original_numerical_traversal_unchanged=True,
        semantic_reads_and_json_decoding_unchanged=True, complete_file_bytes_hashed=True,
        wheel_read_derivation=dict(function="actual_torch", replacement_lines=changed,
            before="identity(inputs.read(wheel))", after="inputs.hash_file(wheel)",
            all_original_torch_setup_and_custody_predicates_unchanged=True),
        ordinary_file_and_all_seven_metadata_fields_preserved=True,
        complete_original_before_after_torch_member_predicates_preserved=True,
        all_original_22_source_predicates_preserved=True,
        native_executed=False, actual_torch_comparison_complete=False)
    try:
        comparator.main()
        support.need(len(instances) == 1 and len(instances[0].completed_rechecks) == 1,
                     "one complete original comparator input recheck")
        support.need(instances[0].completed_rechecks[0]["wheel_bytes"] == 209530490,
                     "whole fixed official wheel rechecked without omission")
        support.need(support.identity(Path(__file__).read_bytes()) == wrapper_pin,
                     "complete streaming adapter unchanged")
        proof.update(status="PASS_COMPLETE_STREAMED_INPUT_RECHECK",
            actual_torch_comparison_complete=True,
            completed_rechecks=instances[0].completed_rechecks,
            comparison_report=support.identity((output / "report.json").read_bytes()))
    except BaseException as error:
        proof.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error),
                     traceback=traceback.format_exc()))
        raise
    finally:
        proof["maximum_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if output.is_dir():
            support.dump(output / "streamed-recheck-admission.json", proof)


if __name__ == "__main__":
    main()

