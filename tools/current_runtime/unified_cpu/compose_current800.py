#!/usr/bin/env python3
"""Compose pinned current800 contributions with a bound spatial CPU candidate.

This file reconstructs a lost local composer. Its presence and source checks
grant no native-build, runtime, or historical-qualification credit.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re


BASE_SHA256 = "0b000b51288af20490162efd8e525b86359a32cdd6d2521df97ecd9cddbd7b43"
CURRENT800_SHA256 = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
SPATIAL_PREDICATE_SHA256 = "92a2a31f01692f7b95c6a50d931d7bd6175b2a54e8a14a7f70b521ab0e8d7957"
RECORDED_836_SOURCE_SHA256 = "19974aca83f1b0bbdcc1983be56296199faacf5253bbdb2b745921b02bf46c17"
RECORDED_836_ELF_SHA256 = "f420b1e83b85b76f3cbe54fef57aef11849ba06e0d2c742b6cd2def28fbb00f0"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n.*?^end\n", re.M | re.S)

COPIED = (
    b"linear", b"reduce_axis", b"softmax", b"layernorm", b"batchnorm_eval",
    b"matmul", b"index_select", b"gather", b"tensor_join", b"indexed_add",
    b"bind_alias", b"so_tensor_live", b"to_command", b"to_strided_view",
    b"f64_dtype_audit", b"predicate_bits",
)
CONFLICTS = (b"entry", b"conv2d", b"pool2d", b"predicate_command")
ADDED800 = (
    b"typed_index_select_previous", b"typed_index_select",
    b"typed_index_select_offset", b"indexed_gather_forward_source",
    b"indexed_add_forward_inputs", b"indexed_add_forward_location",
    b"matmul_forward_index", b"matmul_forward_point", b"softmax_forward_group",
    b"axis_source_forward", b"conv_term_forward", b"conv_no_grad_forward",
    b"pool_point_forward", b"pool_no_grad_forward", b"matmul_output_version",
    b"concat_forward_target", b"concat_forward_part", b"concat_forward_copy",
    b"concat_forward_layout", b"concat_forward", b"linear_bias_output_version",
    b"normalization_output_layout", b"public_f64_empty_strided_view",
    b"public_f64_empty_descriptor", b"so_f64_empty_offset_live",
)
SHARED = (b"pool_point_forward", b"pool_no_grad_forward")
SPATIAL_REQUIRED = (
    b"conv_direct_forward", b"conv_bias_first", b"conv_fma_gate_words",
    b"conv_fma_explicit", b"opt_in_square_f32", b"opt_in_square_f32_backward",
    b"opt_in_square_f32_gradient_word", b"opt_in_unsqueeze_command",
    b"opt_in_unsqueeze", b"opt_in_unsqueeze_geometry",
)

ENTRY_SIGNBIT = b"""  signbit_entry_opcode:u64 = const() {"value":126}
  signbit_entry_selected:bool = compare.eq(v139,signbit_entry_opcode)
  predicate_entry_admitted:bool = bool.or(v144,signbit_entry_selected)
"""
PREDICATE_SIGNBIT = b"""  signbit_opcode:u64 = const() {"value":126}
  signbit_selected:bool = compare.eq(v6,signbit_opcode)
  predicate_admitted:bool = bool.or(v11,signbit_selected)
"""


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse(raw):
    require(isinstance(raw, bytes), "source must be bytes")
    spans = list(FUNCTION.finditer(raw))
    require(bool(spans), "no HIA functions")
    bodies = {match[1]: match[0] for match in spans}
    require(len(bodies) == len(spans), "duplicate HIA function")
    header = raw[:spans[0].start()]
    require(header + b"".join(bodies.values()) == raw,
            "unparsed bytes between or after HIA functions")
    return header, bodies


def once(raw, old, new):
    require(raw.count(old) == 1, "absent or ambiguous source anchor: " + repr(old))
    return raw.replace(old, new, 1)


def normalized_predicate(name, body):
    return once(body, b"fn " + name + b"(", b"fn predicate_command(")


def compose(base775, current800, candidate, candidate_sha256):
    """Return aggregate bytes and an explicit source-only reconstruction record."""
    require(re.fullmatch(r"[0-9a-f]{64}", candidate_sha256) is not None,
            "candidate digest must be lowercase SHA-256 hexadecimal")
    require(sha(base775) == BASE_SHA256, "wrong frozen775 source")
    require(sha(current800) == CURRENT800_SHA256, "wrong canonical800 source")
    require(sha(candidate) == candidate_sha256, "candidate source digest mismatch")
    bh, b = parse(base775)
    ch, c = parse(current800)
    ph, p = parse(candidate)
    require(bh == ch == ph, "source headers differ")
    require(len(b) == 775 and len(c) == 800, "wrong fixed parent inventory")
    require(set(b) <= set(c) and set(b) <= set(p), "base functions were removed")
    require({name for name in b if b[name] != c[name]}
            == set(COPIED) | set(CONFLICTS), "unexpected current800 changes")
    require(tuple(name for name in c if name not in b) == ADDED800,
            "unexpected current800 helper inventory or order")
    require(set(SPATIAL_REQUIRED) <= set(p), "candidate lacks spatial/AD functions")

    # Prove the exact current800 signbit edits before applying the same selection
    # to the spatial entry and its innermost predicate dispatcher.
    expected_entry = once(b[b"entry"], b"  branch v144 b13(",
                          ENTRY_SIGNBIT + b"  branch predicate_entry_admitted b13(")
    expected_predicate = once(b[b"predicate_command"], b"  branch v11 b1(",
                              PREDICATE_SIGNBIT + b"  branch predicate_admitted b1(")
    require(c[b"entry"] == expected_entry, "current800 entry has another change")
    require(c[b"predicate_command"] == expected_predicate,
            "current800 predicate has another change")

    for name in COPIED:
        require(p[name] == b[name], "competing current800 contribution: " + name.decode())
    shared = set(ADDED800) & set(p)
    require(shared == set(SHARED), "unexpected competing current800 helper")
    require(all(p[name] == c[name] for name in SHARED),
            "shared pool helpers are not byte identical")

    # Axis projectors rename the original spatial predicate and append a wrapper.
    # Locate that original by complete normalized bytes, never by a guessed
    # wrapper name, and leave every surrounding wrapper body unchanged.
    inner = [name for name, body in p.items()
             if sha(normalized_predicate(name, body)) == SPATIAL_PREDICATE_SHA256]
    require(len(inner) == 1, "expected exactly one unchanged spatial predicate")
    inner_name = inner[0]
    prior_predicate = p[inner_name]
    predicate_anchor = b"  v11:bool = bool.and(v8,v10)\n"
    predicate = once(prior_predicate, predicate_anchor,
                     predicate_anchor + PREDICATE_SIGNBIT)
    predicate = once(predicate, b"previous(v0,v1,v2,v3,v4,v5,v6,v11)",
                     b"previous(v0,v1,v2,v3,v4,v5,v6,predicate_admitted)")

    # Preserve the spatial129 route and any axis selection already folded into
    # v144. Only signbit126 receives the extra top-level predicate route.
    entry = p[b"entry"]
    entry_anchor = b"  branch abi_route b13("
    require(b"signbit_entry_opcode:" not in entry, "signbit already projected")
    entry = once(entry, entry_anchor,
                 ENTRY_SIGNBIT.replace(b"bool.or(v144,", b"bool.or(abi_route,")
                 + b"  branch predicate_entry_admitted b13(")

    # The bias-first operation has two selectors inside command. Both move to
    # 133; the generic response writer continues to echo the actual opcode.
    command = p[b"command"]
    require(command.count(b'{"value":126}') == 2,
            "expected exactly two bias-first command selectors")
    for label in (b"first_opcode", b"pre_code"):
        old = b"  " + label + b':u64 = const() {"value":126}\n'
        new = b"  " + label + b':u64 = const() {"value":133}\n'
        command = once(command, old, new)
    require(b'{"value":126}' not in command, "unmapped bias-first selector")

    replacements = {name: c[name] for name in COPIED}
    replacements.update({b"entry": entry, b"command": command, inner_name: predicate})
    out = candidate
    for name, body in replacements.items():
        out = once(out, p[name], body)
    added = [name for name in c if name not in p]
    require(len(added) == 23, "expected 23 new current800 helpers")
    out += b"".join(c[name] for name in added)
    oh, f = parse(out)
    require(oh == ph and tuple(f) == (*p, *added),
            "candidate definition order or header changed")
    require({name for name in p if p[name] != f[name]} == set(replacements),
            "composition changed an unrelated candidate function")
    require(all(f[name] == c[name] for name in (*COPIED, *ADDED800)),
            "current800 contribution was not retained byte for byte")
    require(all(f[name] == p[name] for name in (b"conv2d", b"pool2d", *SPATIAL_REQUIRED)),
            "spatial convolution, pooling, or AD body changed")
    require(f[inner_name] == predicate and f[b"command"] == command and f[b"entry"] == entry,
            "dispatcher composition differs")

    # Invert the exact edited functions, remove only appended helper bodies,
    # and require every original byte including function order to be restored.
    restored = out
    for name in reversed(added):
        require(restored.endswith(c[name]), "appended helper order changed")
        restored = restored[:-len(c[name])]
    for name in reversed(tuple(replacements)):
        restored = once(restored, replacements[name], p[name])
    require(restored == candidate, "whole-source inverse differs")
    source_sha256 = sha(out)
    changed_current = [name.decode("ascii") for name in c if c[name] != f[name]]
    return out, {
        "schema": "heptatorch.current800-spatial-source-reconstruction.v1",
        "status": "SOURCE_RECONSTRUCTED_NOT_EXECUTED",
        "base_source_sha256": BASE_SHA256,
        "current800_source_sha256": CURRENT800_SHA256,
        "candidate_source_sha256": candidate_sha256,
        "source_sha256": source_sha256,
        "candidate_functions": len(p),
        "functions": len(f),
        "copied_current800_functions": [name.decode("ascii") for name in COPIED],
        "shared_current800_helpers": [name.decode("ascii") for name in SHARED],
        "added_current800_helpers": [name.decode("ascii") for name in added],
        "changed_candidate_functions": [name.decode("ascii") for name in p
                                        if p[name] != f[name]],
        "changed_current800_functions": changed_current,
        "current800_functions_byte_identical": 800 - len(changed_current),
        "inner_spatial_predicate": inner_name.decode("ascii"),
        "inner_spatial_predicate_normalized_sha256": SPATIAL_PREDICATE_SHA256,
        "candidate_definition_order_preserved": True,
        "whole_source_inverse_byte_identical": True,
        "spatial_conv_pool_and_ad_bodies_byte_identical": True,
        "wire": {"signbit": 126, "spatial_bias_first_previous": 126,
                 "spatial_bias_first": 133, "bias_first_selectors_changed": 2,
                 "reserved_unknown_controls": [134, 135],
                 "reserved_unknown_controls_runtime_verified": False},
        "recorded_lost_host_836": {
            "source_sha256": RECORDED_836_SOURCE_SHA256,
            "native_sha256": RECORDED_836_ELF_SHA256,
            "source_bytes_match": source_sha256 == RECORDED_836_SOURCE_SHA256,
            "runtime_qualification_transferred": False,
            "native_reproduced_by_this_projection": False,
        },
        "compiler_executed": False,
        "runtime_executed": False,
        "historical_qualification_transferred": False,
        "canonical_credit": False,
        "full_pytorch_qualification": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base-source", "current800-source", "candidate-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--candidate-sha256", required=True)
    args = parser.parse_args()
    paths = [args.base_source.resolve(strict=True),
             args.current800_source.resolve(strict=True),
             args.candidate_source.resolve(strict=True)]
    inputs = {path: path.read_bytes() for path in paths}
    raw, details = compose(*(inputs[path] for path in paths), args.candidate_sha256)
    program = Path(__file__).resolve(strict=True)
    program_raw = program.read_bytes()
    require(all(path.read_bytes() == body for path, body in inputs.items()),
            "composition input changed")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "aggregate.hepta").write_bytes(raw)
    require(all(path.read_bytes() == body for path, body in inputs.items())
            and program.read_bytes() == program_raw, "input changed during publication")
    details.update(inputs={str(path): sha(body) for path, body in inputs.items()},
                   projector_sha256=sha(program_raw))
    (output / "projection.json").write_text(
        json.dumps(details, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({key: details[key] for key in
                      ("status", "source_sha256", "functions", "inner_spatial_predicate")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
