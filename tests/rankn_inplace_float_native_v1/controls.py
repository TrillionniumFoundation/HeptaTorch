"""Explicit noAD float successors of four old dtype refusals; all old pressure rules remain."""
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "rankn_inplace_not_v1"
PRESSURE = HERE.parent / "rankn_inplace_not_pressure_v2"
spec = importlib.util.spec_from_file_location("inplace_float_controls_common", OLD / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def logical_zero2(run, handle, dtype, live_handles, rows, n):
    """Keep the exact old zero2 request, using the recorded scalar+0 result word."""
    names = {0: "f32-scalar-00", 4: "f64-scalar-00", 5: "f16-scalar-00", 6: "bf16-scalar-00"}
    matching = [row for row in rows if row["id"] == names[dtype] and row["operator"] == "logical_not_"
                and row["original_recipe"]["mode"] == "noad"]
    c.need(len(matching) == 1, "one complete actual positive-zero scalar witness for each dtype")
    row = matching[0]
    c.need(row["initial"]["logical_words"] == ["00" * n.WIDTH[dtype]]
           and row["events"][0]["status"] == "success"
           and len(row["events"][0]["after"]["logical_words"]) == 1,
           "actual original scalar +0-to-one word and successful first invocation")
    word = row["events"][0]["after"]["logical_words"][0]
    before = run.owner(f"float-successor-{dtype}-entire-before")
    memory = run.observer.Memory(before["bytes"])
    population = memory.population(live_handles, live_handles)
    value = population[handle]
    c.need(value["dtype"] == dtype and value["shape"] == [2] and value["strides"] == [1]
           and value["offset"] == value["version"] == 0 and value["numel"] == 2
           and value["physical_hex"] == "00" * (2 * n.WIDTH[dtype])
           and not value["requires_grad"] and not value["is_view"],
           "the entire original unsupported-zero2 factory request remains exactly the same")
    expected = dict(dtype=row["initial"]["dtype"], shape=[2], strides=[1], offset=0,
        numel=2, element_bytes=n.WIDTH[dtype], logical_words=[word, word], physical_hex=word + word, version=1)
    replies = run.call([n.command(handle, 1)], label=f"float-logical-successor-{dtype}")
    c.need(replies == [dict(opcode=60028, value=handle, payload=b"")], "exact existing canonical self handle")
    query = run.call([(147, 1, 2, handle), (147, 1, 3, handle)], label=f"float-successor-{dtype}-complete-query", readonly=True)
    after = run.owner(f"float-successor-{dtype}-entire-after")
    after_memory = run.observer.Memory(after["bytes"])
    after_memory.population(live_handles, live_handles)
    n.inspect(after_memory, handle, expected, *query, is_view=False, base_handle=0)
    witness = n.mutation(before, after, run.observer, handle, expected, True)
    return dict(dtype=dtype, source=handle, original_zero2_request_retained=True,
        old_expected_dtype_refusal=7, explicit_new_expected_status=0,
        actual_scalar_reference_id=row["id"], actual_scalar_result_word=word,
        zero2_expected_storage_is_two_copies_of_observed_scalar_word=True,
        zero2_was_not_a_separate_original_Torch_recipe=True,
        complete_mutation=witness, status="PASS_EXPLICIT_ZERO2_LOGICAL_SUCCESSOR_AND_ENTIRE_OWNER")


def derive(source_sha256):
    binding = c.load(HERE / "binding.py", "float_control_whole_source_inverse")
    pressure = c.load(PRESSURE / "adapter.py", "float_control_complete_original_pressure")
    lock = c.read(HERE / "original-inputs.json")
    c.need(c.identity(PRESSURE / "adapter.py") == lock["files"]["tests/rankn_inplace_not_pressure_v2/adapter.py"],
           "complete frozen pressure-v2 adapter")
    unused, pressure_proof = pressure.controls()
    raw = (OLD / "controls.py").read_bytes()
    edits = [(e["before"], e["after"], e["occurrences"])
             for e in pressure_proof["whole_original_controls_inverse"]["edits"]]
    complete, reproduced = binding.apply(raw, edits, "complete original pressure-v2 controls")
    c.need(reproduced["effective_sha256"] == pressure_proof["whole_original_controls_inverse"]["effective_sha256"],
           "whole previous pressure module reproduced byte for byte")
    new_edits = [
        ("    refusals = []\n", "    refusals = []\n    promoted_float_successes = []\n", 1),
        ('            reject(n.command(handle, action), 7, f"unsupported-dtype-{action}-{dtype}")',
         '            if action == 1:\n                promoted_float_successes.append(_FLOAT_ZERO2_SUCCESS(run, handle, dtype, [root, alias_handle, handle], rows, n))\n            else:\n                reject(n.command(handle, action), 7, f"unsupported-dtype-{action}-{dtype}")', 1),
        ('f"unsupported-F32-grad-dtype-{action}"', 'f"retained-public-F32-grad-refusal-{action}"', 1),
        ('complete_F32_AD_flag_witness=True, unsupported_F32_dtype_precedes_AD_check=True,',
         'complete_F32_AD_flag_witness=True, original_public_F32_AD_request_still_refused=True,\n        floating_tensor_internal_AD5_branch_actual_coverage=False, promoted_float_successes=promoted_float_successes,', 1),
        ('    return dict(status="PASS_COMPLETE_PROTOCOL_AND_MUTATION_ROLLBACK_CONTROLS", individual_refusals=refusals,',
         '    c.need(len(promoted_float_successes) == 4, "all four old logical dtype-refusal requests explicitly succeed")\n    return dict(status="PASS_COMPLETE_PROTOCOL_AND_MUTATION_ROLLBACK_CONTROLS", individual_refusals=refusals,', 1),
        ('c.sha(raw) == "a260dead4cf21196c1badbc7e080c33c835e5250692ad7256f9605d52d0b5d7d"',
         'c.sha(raw) == _ACTUAL_FLOAT_SOURCE_SHA', 1),
    ]
    text, inverse = binding.apply(complete.encode(), new_edits, "entire floating noAD control successor")
    module = types.ModuleType("float_noad_complete_original_protocol_and_pressure")
    module.__file__ = str(OLD / "controls.py")
    module.__dict__.update(_FLOAT_ZERO2_SUCCESS=logical_zero2, _ACTUAL_FLOAT_SOURCE_SHA=source_sha256)
    exec(compile(text, str(OLD / "controls.py") + ":explicit-float-noad-successor", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, dict(complete_previous_pressure_controls=pressure_proof, whole_successor_inverse=inverse,
        original_Bool_I64_numerical_rollback_OOM_limits_and_EOF_predicates_unchanged=True,
        all_four_original_logical_zero2_requests_retained=True,
        original_four_logical_dtype_refusals_replaced_by_explicit_complete_success_controls=True,
        original_float_bitwise_and_public_grad_refusals_retained=True,
        grad_qualification_granted=False)
