#!/usr/bin/env python3
"""Recheck the new complete cold builds through a whole original reader inverse."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_indices_v1/recheck.py"
ORIGINAL_SHA = "58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c"
EDITS = (
    ("    parser.add_argument(\"--output\", type=Path, required=True)\n", "    parser.add_argument(\"--output\", type=Path, required=True)\n    parser.add_argument(\"--native-sha256\", required=True)\n    parser.add_argument(\"--source-sha256\", required=True)\n", 1),
    ("    args = parser.parse_args()\n", "    args = parser.parse_args()\n    global NATIVE, SOURCE\n    NATIVE = args.native_sha256\n    SOURCE = args.source_sha256\n", 1),
    ("    need, identity, read = helper.need, helper.identity, helper.read\n", "    need, identity, read = helper.need, helper.identity, helper.read\n    need(all(len(v) == 64 and all(c in \"0123456789abcdef\" for c in v) for v in (NATIVE, SOURCE)), \"explicit complete source and native identities\")\n", 1),
    ("SOURCE = \"42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450\"", "SOURCE = \"\"", 1),
    ("NATIVE = \"fce4d606f4ce7e802fa6f20a8f3bf7bb40244b607c1179de6922f14772e4e0b9\"", "NATIVE = \"\"", 1),
    ("PASS_TRIANGLE_INDICES_PAIRED_COLD_BUILD_ONLY", "PASS_STRIDED_CHAINED_AUTOGRAD_FIX_PAIRED_COLD_BUILD_ONLY", 1),
    (" == 2313", " == 2414", 3),
    (" == 42", " == 43", 1),
    (" == 133", " == 136", 1),
    ("complete original paired indices build", "complete original paired bounded chained AsStrided autograd build", 1),
    ("    bind(__file__)\n", "    bind(__file__)\n    bind(ORIGINAL)\n", 1),
    ("heptatorch.triangle-indices.complete-build-recheck.v1", "heptatorch.strided-chained-autograd-fix.complete-build-recheck.v1", 1),
    ("PASS_COMPLETE_TRIANGLE_INDICES_BUILD_RECORD_RECHECK", "PASS_COMPLETE_STRIDED_CHAINED_AUTOGRAD_FIX_BUILD_RECORD_RECHECK", 1),
)
PARENT_BEFORE = '''    parent_result = None
    if top["parent_mode"] == "reconstructed_and_cold_built_2305":
        parent_path = HERE.parent / "triangle_captured_training_v1/recheck.py"
        parent_reader = load(parent_path, "complete_indices_parent_reader")
        bind(parent_path)
        parent_result = parent_reader.recheck([top_path.parent / "parent2305/report.json"])
        need(parent_result["status"] == "PASS_COMPLETE_TRIANGLE_CAPTURED_BUILD_RECORD_RECHECK",
             "all original historical parent source/build records rechecked")
    else:
        need(top["parent_mode"] == "provided_exact_2305", "explicit original parent mode")
'''
PARENT_AFTER = '''    parent_result = None
    if top["parent_mode"] == "reconstructed_and_cold_built_2409":
        import subprocess
        parent_path = HERE.parent / "rankn_strided_chained_autograd_v1/recheck.py"
        bind(parent_path)
        parent_output = args.output.with_name(args.output.name + ".parent2409.json")
        need(not parent_output.exists(), "fresh complete parent recheck output")
        process = subprocess.run([sys.executable, "-I", "-S", "-B", str(parent_path),
            "--build-report", str(top_path.parent / "parent2409/report.json"),
            "--native-sha256", "0b6da32e72b22dff27b4251e06e5cbefc0301090546748c08956d0ee6517f531",
            "--source-sha256", "ac218a0df6566a5c494a69177b67f2ba8577a3afc87cf0de744500f639d0396e",
            "--output", str(parent_output)], stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1800, check=False)
        for label, raw in (("stdout", process.stdout), ("stderr", process.stderr)):
            path = args.output.with_name(args.output.name + ".parent2409." + label + ".bin")
            with path.open("xb") as stream:
                stream.write(raw)
            need(read(path) == raw, "complete pure parent-reader process stream retained")
        need(process.returncode == 0 and not process.stderr, "complete original write2409 reader process")
        # These fresh reader outputs are receipts, not original build inputs.
        # Keep the proof invariant across independent before/after readbacks.
        parent_result = json.loads(read(parent_output))
        need(parent_result["status"] == "PASS_COMPLETE_STRIDED_CHAINED_AUTOGRAD_BUILD_RECORD_RECHECK"
             and parent_result["source_sha256"] == "ac218a0df6566a5c494a69177b67f2ba8577a3afc87cf0de744500f639d0396e"
             and parent_result["native_sha256"] == "0b6da32e72b22dff27b4251e06e5cbefc0301090546748c08956d0ee6517f531",
             "all original historical write2409 parent source/build records rechecked")
        for path, expected in parent_result["inputs"].items():
            bind(path, expected)
        for path, expected in parent_result["reports"].items():
            report(path, expected)
    else:
        need(top["parent_mode"] == "provided_exact_2409", "explicit original parent mode")
'''


def derive():
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA:
        raise ValueError("exact complete original build reader")
    edits = (*EDITS, (PARENT_BEFORE, PARENT_AFTER, 1))
    source = original
    for old, new, count in edits:
        before, after = old.encode(), new.encode()
        if source.count(before) != count or after in source:
            raise ValueError("complete counted reader derivation")
        source = source.replace(before, after)
    inverse = source
    for old, new, count in reversed(edits):
        before, after = old.encode(), new.encode()
        if inverse.count(after) != count:
            raise ValueError("complete counted reader inverse")
        inverse = inverse.replace(after, before)
    if inverse != original or ORIGINAL.read_bytes() != original:
        raise ValueError("complete original build reader recovered unchanged")
    return source


_namespace = {"__name__": "heptatorch_strided_chained_autograd_fix_derived_reader", "__file__": str(HERE / "recheck.py"),
              "ORIGINAL": ORIGINAL}
exec(compile(derive(), str(HERE / "derived-recheck.py"), "exec"), _namespace)
main = _namespace["main"]

if __name__ == "__main__":
    main()
