"""Derive the entire original2323 two-cold builder with one complete2326 source extension."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "rankn_triidx32_v1/derive.py"
PREVIOUS_SHA = "2a8420f92c8acfea68fc04706ce86eaf19021be63fe83efdb87476fb7a161115"
ORIGINAL_SHA = "5cac13ab9faa601535b66f124e372bb47ac07d6d0f9f4df61980d862846773b6"
DERIVED_SHA = "43b0b6d497c3497ed94a0841888dae4a8a6452eacc5994dff17f2fba51963874"
EDITS = [
    [
        "\"\"\"Reconstruct the complete I64 parent and cold-build native Int32 triangular indices twice.\"\"\"",
        "\"\"\"Reconstruct the complete I64 and Int32 sources and cold-build native2326 twice.\"\"\""
    ],
    [
        "\"schema\": \"heptatorch.triidx32.paired-build.v1\",",
        "\"schema\": \"heptatorch.triidx32-fill.paired-build.v1\","
    ],
    [
        "admission[\"functions\"] == count and count == 2323",
        "admission[\"functions\"] == count and count == 2326"
    ],
    [
        "\"rankn-int32-triangle-indices2323-v1\"",
        "\"rankn-int32-triangle-indices2326-v1\""
    ],
    [
        "\"--prefix\", \"hiatriidx32\",",
        "\"--prefix\", \"hiatriidx32fill\","
    ],
    [
        "report.update(status=\"PASS_INT32_TRIANGLE_INDICES_PAIRED_COLD_BUILD_ONLY\",",
        "report.update(status=\"PASS_INT32_FILL_TRIANGLE_INDICES_PAIRED_COLD_BUILD_ONLY\","
    ],
    [
        "report.update(status=\"FAIL_INT32_TRIANGLE_INDICES_BUILD\",",
        "report.update(status=\"FAIL_INT32_FILL_TRIANGLE_INDICES_BUILD\","
    ],
    [
        "        bind(HERE / \"derive.py\")\n",
        "        bind(HERE / \"derive.py\")\n        bind(CURRENT / \"rankn_triidx32_v1/derive.py\", \"2a8420f92c8acfea68fc04706ce86eaf19021be63fe83efdb87476fb7a161115\")\n"
    ]
]


def derive():
    raw = PREVIOUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PREVIOUS_SHA
    spec = importlib.util.spec_from_file_location("int32_fill_original_cold_builder", PREVIOUS)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, prior_proof = previous.derive()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    body, offsets = original, []
    for before, after in EDITS:
        a, b = before.encode(), after.encode()
        assert body.count(a) == 1
        at = body.index(a)
        body = body[:at] + b + body[at+len(a):]
        offsets.append((at,a,b))
    inverse = body
    for at,a,b in reversed(offsets):
        assert inverse[at:at+len(b)] == b
        inverse = inverse[:at] + a + inverse[at+len(b):]
    assert inverse == original and hashlib.sha256(body).hexdigest() == DERIVED_SHA
    assert PREVIOUS.read_bytes() == raw
    return body, dict(schema="heptatorch.triidx32-fill.complete-builder-derivation.v1",
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        previous_adapter_sha256=PREVIOUS_SHA, previous_complete_builder_derivation=prior_proof,
        whole_original_source_inverse=True,
        edits=[dict(before=a,after=b,count=1) for a,b in EDITS],
        complete_original_two_cold_build_and_input_predicates_preserved=True,
        original_I64_and_Int32_sources_reconstructed=True, runtime_qualified=False)
