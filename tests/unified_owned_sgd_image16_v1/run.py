#!/usr/bin/env python3
"""Run the unchanged original F32 owned-SGD21 gate with pinned image16 admission."""
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/unified_owned_sgd_v1"
COORDINATOR_SHA = "a54ee99d63a56e5ddc144e428bd1b99e5bcc4566477114d75397ad8cb32e4a77"
SUPPORT_SHA = "1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"
READER_SHA = "e9f701389222e79d4eca3a2b142ec18339a02e94933496f2aff806867308dc18"
COMPARISON_ADAPTER_SHA = "c2447684be5d0d4b2a1b965c7a67fb8873427b600a556fce056a66c83cf6f280"
COMPARATOR_SHA = "7297282189848561aa37a85fc73570f712cd042fabbb9a4b2bcd0fa6d70b6d6e"
STREAM_SHA = "b8480f442020e00f0a8ac00119b42a685f8182b30daf3bfc5b79e7f85f28a5d9"
OLD_LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
NEW_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


def prepare():
    import hashlib
    def sha(raw):
        return hashlib.sha256(raw).hexdigest()
    wrapper_raw = Path(__file__).read_bytes()
    wrapper_pin = dict(bytes=len(wrapper_raw), sha256=sha(wrapper_raw))
    support_path = ORIGINAL / "gate_support.py"
    support_raw = support_path.read_bytes()
    if sha(support_raw) != SUPPORT_SHA:
        raise ValueError("complete unchanged original gate support")
    sys.path.insert(0, str(ORIGINAL))
    spec = importlib.util.spec_from_file_location("gate_support", support_path)
    support = importlib.util.module_from_spec(spec)
    sys.modules["gate_support"] = support
    exec(compile(support_raw, str(support_path), "exec", dont_inherit=True, optimize=0), support.__dict__)
    need = support.need
    coordinator_raw = support.Inputs().read(ORIGINAL / "run.py", COORDINATOR_SHA)
    original_bind = support.bind_build
    original_supervise = support.supervise
    selected = {}

    def bind_image16(inputs, binary, source_sha, native_sha):
        inputs.read(Path(__file__).absolute(), wrapper_pin)
        inputs.read(support_path, SUPPORT_SHA)
        inputs.read(ORIGINAL / "run.py", COORDINATOR_SHA)
        inputs.read(HERE / "compare.py", COMPARISON_ADAPTER_SHA)
        inputs.read(ORIGINAL / "compare.py", COMPARATOR_SHA)
        inputs.read(ORIGINAL / "stream_store.py", STREAM_SHA)
        build = inputs.json(binary.parent / "build.json")
        proof = build["linker_image16_derivation"]
        need(build["linker_sha256"] == NEW_LINKER and build["limits"]["image_bytes"] == 16777216
             and build["limits"]["link_bytes"] == 33554432 and build["limits"]["stack_bytes"] == 8388608
             and proof["selected_linker_sha256"] == NEW_LINKER and proof["selected_image_bytes"] == 16777216
             and proof["unchanged_input_bytes"] == 33554432 and proof["unchanged_stack_bytes"] == 8388608
             and proof["complete_original_source_inverse"]
             and proof["all_original_compiler_object_module_stack_abi_and_process_predicates_preserved"],
             "exact independent image16 tool and complete original build-gate inverse")
        original_module = support.module
        changed = []
        expected_path = ROOT / "tests/unified_autograd_recorded_v1/run.py"

        def load_reader(path, name, reader_inputs, expected=None):
            result = original_module(path, name, reader_inputs, expected)
            if Path(path).absolute() == expected_path.absolute():
                need(name == "sgd_current_build_reader" and expected == READER_SHA
                     and reader_inputs is inputs and result.LINKER_SHA == OLD_LINKER,
                     "one exact original source-verified build reader")
                # Only select the independently pinned tool identity. The full
                # original source/object/link/process and ownership gates execute.
                result.LINKER_SHA = NEW_LINKER
                changed.append(name)
            return result

        support.module = load_reader
        try:
            value = original_bind(inputs, binary, source_sha, native_sha)
        finally:
            support.module = original_module
        need(changed == ["sgd_current_build_reader"], "exactly one linker-identity selection")
        selected.update(schema="heptatorch.original-f32-owned-sgd.image16-admission.v1",
            status="PASS_PINNED_IMAGE16_BUILD_ADMISSION", source_sha256=source_sha,
            native_sha256=native_sha, original_coordinator_sha256=COORDINATOR_SHA,
            original_support_sha256=SUPPORT_SHA, original_build_reader_sha256=READER_SHA,
            adapter=wrapper_pin, previous_linker_sha256=OLD_LINKER, selected_linker_sha256=NEW_LINKER,
            all_original_22_source_predicates_preserved=True,
            original16_and_complete_long5_populations_unchanged=True,
            original_12_owner_role_checks_preserved=True,
            actual_torch_executed=False, original_f32_gate_complete=False,
            typed_optimizer_support_claimed=False)
        return value

    def supervise_complete_comparison(python, script, arguments, output):
        need(Path(script).absolute() == (ORIGINAL / "compare.py").absolute(),
             "only the original actual numerical comparison uses the streaming adapter")
        proof_inputs = support.Inputs()
        proof_inputs.read(HERE / "compare.py", COMPARISON_ADAPTER_SHA)
        proof_inputs.read(ORIGINAL / "compare.py", COMPARATOR_SHA)
        proof_inputs.read(ORIGINAL / "stream_store.py", STREAM_SHA)
        receipt = original_supervise(python, HERE / "compare.py", arguments, output)
        proof_path = Path(output) / "streamed-recheck-admission.json"
        proof = proof_inputs.json(proof_path)
        need(proof["status"] == "PASS_COMPLETE_STREAMED_INPUT_RECHECK"
             and proof["actual_torch_comparison_complete"] is True
             and proof["adapter"]["sha256"] == COMPARISON_ADAPTER_SHA
             and proof["original_comparator_sha256"] == COMPARATOR_SHA
             and proof["original_stream_store_sha256"] == STREAM_SHA,
             "complete unchanged actual comparator and complete streamed input recheck")
        proof_inputs.recheck()
        receipt["complete_streamed_input_recheck"] = support.identity(proof_inputs.read(proof_path))
        selected["complete_streamed_input_recheck"] = receipt["complete_streamed_input_recheck"]
        return receipt

    support.bind_build = bind_image16
    support.supervise = supervise_complete_comparison
    spec = importlib.util.spec_from_file_location("image16_original_owned_sgd_coordinator", ORIGINAL / "run.py")
    coordinator = importlib.util.module_from_spec(spec)
    exec(compile(coordinator_raw, str(ORIGINAL / "run.py"), "exec", dont_inherit=True, optimize=0), coordinator.__dict__)
    return support, coordinator, selected, wrapper_pin


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("use unoptimized isolated Python -I -S -B")
    support, coordinator, selected, wrapper_pin = prepare()
    try:
        coordinator.main()
    finally:
        if selected:
            output = Path(sys.argv[sys.argv.index("--output") + 1]).absolute()
            support.dump(output / "image16-admission.json", selected)
    support.need(support.identity(Path(__file__).read_bytes()) == wrapper_pin,
                 "complete adapter unchanged")


if __name__ == "__main__":
    main()

