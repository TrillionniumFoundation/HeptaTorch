"""Exact whole-source derivation of the complete two-cold-build indices producer."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_indices_v1/build.py"
ORIGINAL_SHA = "549508e11f4fc523a0ff6dfd2ff15f4eda682d646f5967ed1928e1b45f944e37"
DERIVED_SHA = "ff41c9fac5912fd4efb2fde8292adee7481bf20fb179c801b321ce1d00169207"
EDITS = [
    [
        "\"\"\"Compose the fixed shared 2305 parent and cold-build native triangular indices twice.\"\"\"",
        "\"\"\"Reconstruct the complete I64 parent and cold-build native Int32 triangular indices twice.\"\"\""
    ],
    [
        "PARENT_SHA = \"9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572\"",
        "PARENT_SHA = \"42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450\""
    ],
    [
        "PARENT_NATIVE_SHA = \"58478b2688ca0da187cd27c4539fe87021173aae0ad96ffc0066b61cd78c9521\"",
        "PARENT_NATIVE_SHA = \"fce4d606f4ce7e802fa6f20a8f3bf7bb40244b607c1179de6922f14772e4e0b9\""
    ],
    [
        "\"schema\": \"heptatorch.rankn-triangle-indices.paired-build.v1\",",
        "\"schema\": \"heptatorch.triidx32.paired-build.v1\","
    ],
    [
        "            run(\"parent2305\", CURRENT / \"triangle_captured_training_v1/build.py\", [",
        "            run(\"parent2313\", CURRENT / \"rankn_triangle_indices_v1/build.py\", ["
    ],
    [
        "\"--linker-image16\", tool_paths[\"linker_image16\"], \"--output\", output / \"parent2305\",",
        "\"--linker-image16\", tool_paths[\"linker_image16\"], \"--output\", output / \"parent2313\","
    ],
    [
        "            previous = child(\"parent2305\", output / \"parent2305/report.json\",\n                             \"PASS_TRIANGLE_CAPTURED_PAIRED_COLD_BUILD_ONLY\")",
        "            previous = child(\"parent2313\", output / \"parent2313/report.json\",\n                             \"PASS_TRIANGLE_INDICES_PAIRED_COLD_BUILD_ONLY\")"
    ],
    [
        "previous[\"functions\"] == 2305",
        "previous[\"functions\"] == 2313"
    ],
    [
        "parent = bind(output / \"parent2305/native-first/runtime.hepta\", PARENT_SHA)",
        "parent = bind(output / \"parent2313/native-first/runtime.hepta\", PARENT_SHA)"
    ],
    [
        "len(re.findall(rb\"^fn \", parent_raw, re.M)) == 2305, \"complete 2305 parent function census\"",
        "len(re.findall(rb\"^fn \", parent_raw, re.M)) == 2313, \"complete2313 parent function census\""
    ],
    [
        "report[\"parent\"] = {\"path\": str(parent), **identity(parent), \"functions\": 2305}",
        "report[\"parent\"] = {\"path\": str(parent), **identity(parent), \"functions\": 2313}"
    ],
    [
        "admission[\"functions\"] == count and count > 2305",
        "admission[\"functions\"] == count and count == 2320"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"rankn-triangle-indices2305-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"rankn-int32-triangle-indices2320-v1\","
    ],
    [
        "\"--prefix\", \"hiatriidx\",",
        "\"--prefix\", \"hiatriidx32\","
    ],
    [
        "report.update(status=\"PASS_TRIANGLE_INDICES_PAIRED_COLD_BUILD_ONLY\",",
        "report.update(status=\"PASS_INT32_TRIANGLE_INDICES_PAIRED_COLD_BUILD_ONLY\","
    ],
    [
        "report.update(status=\"FAIL_TRIANGLE_INDICES_BUILD\",",
        "report.update(status=\"FAIL_INT32_TRIANGLE_INDICES_BUILD\","
    ],
    [
        "        bind(__file__)\n",
        "        bind(__file__)\n        bind(CURRENT / \"rankn_triangle_indices_v1/build.py\", \"549508e11f4fc523a0ff6dfd2ff15f4eda682d646f5967ed1928e1b45f944e37\")\n        bind(HERE / \"derive.py\")\n"
    ],
    [
        "\"Exact complete 2305 source; otherwise reconstruct and build it.\"",
        "\"Exact complete2313 source; otherwise reconstruct and build it.\""
    ],
    [
        "\"parent_mode\": \"provided_exact_2305\" if args.parent else \"reconstructed_and_cold_built_2305\",",
        "\"parent_mode\": \"provided_exact_2313\" if args.parent else \"reconstructed_and_cold_built_2313\","
    ]
]


def derive():
    original = ORIGINAL.read_bytes()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    body = original
    for before, after in EDITS:
        a, b = before.encode(), after.encode()
        assert body.count(a) == 1 and b not in body
        body = body.replace(a, b, 1)
    inverse = body
    for before, after in reversed(EDITS):
        a, b = before.encode(), after.encode()
        assert inverse.count(b) == 1
        inverse = inverse.replace(b, a, 1)
    assert inverse == original and hashlib.sha256(body).hexdigest() == DERIVED_SHA
    assert ORIGINAL.read_bytes() == original
    return body, dict(original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA,
        whole_original_source_inverse=True,
        edits=[dict(before=a,after=b,count=1) for a,b in EDITS],
        complete_original_two_cold_build_and_input_predicates_preserved=True,
        original_I64_constructor_reconstructed=True, runtime_qualified=False)
