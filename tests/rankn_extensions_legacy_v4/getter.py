"""Reuse the frozen two-call grad_fn adapter for the exact original Sum32 parent."""
from pathlib import Path
import binding

base = binding.utility
PARENT = "52c3b3242a73fb412102c83c5ba47cf8d95a4eb3c01e56f41bfe593066506d05"
DIRECTORY = "explicit-gradfn-observer"


def adapter(bind=base.read):
    raw = bind(binding.GETTER_ADAPTER, binding.GETTER_ADAPTER_SHA)
    return base.module(raw, binding.GETTER_ADAPTER, "sum32_frozen_complete_getter_adapter")


def derive(original, bind=base.read):
    fixed = adapter(bind)
    base.need(fixed.PINS["support"] == ("replay_direct_view14.py", PARENT, 2),
              "the exact original support already covered by the frozen getter adapter")
    body, proof = fixed.derive("support", original)
    fixed.verify_generated("support", original, body, proof)
    base.need(proof["whole_file_byte_inverse"] is True
              and proof["assertions_or_expectations_modified"] is False
              and proof["raw_metadata_observer_modified"] is False
              and sum(row["count"] for row in proof["edits"]
                      if row["reason"] == "actual recorded grad_fn getter") == 2,
              "all and only the two actual grad_fn observations; full comparisons stay unchanged")
    return body, dict(schema="heptatorch.extensions2537.original-sum32.explicit-gradfn.v4",
                      whole_original_support_inverse=proof,
                      frozen_adapter=dict(path=str(binding.GETTER_ADAPTER), **base.identity(
                          bind(binding.GETTER_ADAPTER, binding.GETTER_ADAPTER_SHA))),
                      opcode=13, metadata_mode=0, grad_fn_mode=1, getter_calls=2,
                      original_SumCase_modified=False, original_expected_values_modified=False,
                      comparison_and_owner_predicates_modified=False,
                      native_executed=False, runtime_qualification_transferred=False)


def generated(parent_root, bind):
    path = Path(parent_root).resolve(strict=True) / "vendor/replay_direct_view14.py"
    original = bind(path, PARENT)
    body, inverse = derive(original, bind)
    return {"original-replay_direct_view14.py": original,
            "replay_direct_view14.py": body,
            "derivation.json": binding.image.json_bytes(inverse)}


def load_parent(parent_root, output, inputs):
    directory = Path(output).resolve(strict=True) / DIRECTORY
    directory.mkdir(exist_ok=False)
    rows = generated(parent_root, inputs.bind)
    for name, raw in rows.items():
        path = directory / name
        with path.open("xb") as stream:
            stream.write(raw)
        base.need(inputs.bind(path, base.sha(raw)) == raw, "whole actual executed getter producer")
    return base.module(rows["replay_direct_view14.py"], directory / "replay_direct_view14.py",
                       "current_sum32_original_case_explicit_gradfn")


def verify_parent(parent_root, native, inputs):
    directory = Path(native).resolve(strict=True) / DIRECTORY
    rows = generated(parent_root, inputs.bind)
    base.need({path.name for path in directory.iterdir()} == set(rows),
              "all and only the complete native getter derivative and original")
    for name, raw in rows.items():
        path = directory / name
        base.need(path.is_file() and not path.is_symlink()
                  and inputs.bind(path, base.sha(raw)) == raw,
                  "pure readback regenerates every byte of the actual native getter source")
    return True
