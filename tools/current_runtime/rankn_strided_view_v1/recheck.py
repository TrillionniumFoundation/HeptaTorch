#!/usr/bin/env python3
"""Recheck the new complete cold builds through a whole original reader inverse."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_indices_v1/recheck.py"
ORIGINAL_SHA = "58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c"
EDITS = (
    ('    parser.add_argument("--output", type=Path, required=True)\n',
     '    parser.add_argument("--output", type=Path, required=True)\n    parser.add_argument("--native-sha256", required=True)\n', 1),
    ('    args = parser.parse_args()\n',
     '    args = parser.parse_args()\n    global NATIVE\n    NATIVE = args.native_sha256\n', 1),
    ('    need, identity, read = helper.need, helper.identity, helper.read\n',
     '    need, identity, read = helper.need, helper.identity, helper.read\n    need(len(NATIVE) == 64 and all(c in "0123456789abcdef" for c in NATIVE), "explicit complete expected native identity")\n', 1),
    ('42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450', '6888d5222a0a430a0a68a7aef3b3ba2f32dadaa2fac44406f593348cb0a7d545', 1),
    ('NATIVE = "fce4d606f4ce7e802fa6f20a8f3bf7bb40244b607c1179de6922f14772e4e0b9"', 'NATIVE = ""', 1),
    ('PASS_TRIANGLE_INDICES_PAIRED_COLD_BUILD_ONLY', 'PASS_STRIDED_VIEW_PAIRED_COLD_BUILD_ONLY', 1),
    (' == 2313', ' == 2326', 3),
    ('complete original paired indices build', 'complete original paired arbitrary-stride true-view build', 1),
    ('    bind(__file__)\n', '    bind(__file__)\n    bind(ORIGINAL)\n', 1),
    ('heptatorch.triangle-indices.complete-build-recheck.v1', 'heptatorch.strided-view.complete-build-recheck.v1', 1),
    ('PASS_COMPLETE_TRIANGLE_INDICES_BUILD_RECORD_RECHECK', 'PASS_COMPLETE_STRIDED_VIEW_BUILD_RECORD_RECHECK', 1),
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
    if top["parent_mode"] == "reconstructed_and_cold_built_2322":
        import subprocess
        parent_path = HERE.parent / "triangle_integrated_v1/recheck.py"
        bind(parent_path)
        parent_output = args.output.with_name(args.output.name + ".parent2322.json")
        need(not parent_output.exists(), "fresh complete parent recheck output")
        process = subprocess.run([sys.executable, "-I", "-S", "-B", str(parent_path),
            "--build-report", str(top_path.parent / "parent2322/report.json"),
            "--native-sha256", "e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d",
            "--output", str(parent_output)], stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1800, check=False)
        for label, raw in (("stdout", process.stdout), ("stderr", process.stderr)):
            path = args.output.with_name(args.output.name + ".parent2322." + label + ".bin")
            with path.open("xb") as stream:
                stream.write(raw)
            need(read(path) == raw, "complete pure parent-reader process stream retained")
        need(process.returncode == 0 and not process.stderr, "complete original common2322 reader process")
        # These fresh reader outputs are receipts, not original build inputs.
        # Keep the proof invariant across independent before/after readbacks.
        parent_result = json.loads(read(parent_output))
        need(parent_result["status"] == "PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK"
             and parent_result["source_sha256"] == "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"
             and parent_result["native_sha256"] == "e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d",
             "all original historical common2322 parent source/build records rechecked")
        for path, expected in parent_result["inputs"].items():
            bind(path, expected)
        for path, expected in parent_result["reports"].items():
            report(path, expected)
    else:
        need(top["parent_mode"] == "provided_exact_2322", "explicit original parent mode")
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


_namespace = {"__name__": "heptatorch_strided_view_derived_reader", "__file__": str(HERE / "recheck.py"),
              "ORIGINAL": ORIGINAL}
exec(compile(derive(), str(HERE / "derived-recheck.py"), "exec"), _namespace)
main = _namespace["main"]

if __name__ == "__main__":
    main()
