#!/usr/bin/env python3
"""Execute the complete original coordinator on the full48 case implementation."""
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding
import derive

ORIGINAL = "tests/f64_clone_autograd_smoke_v1/run.py"
ORIGINAL_SHA = "0ff7820f230d4141099690a94a90418e4aa156b451c141bff19c70335852af73"

CAPTURE = '''def capture_sources(output):
    result = {}
    for name, path in binding.capture_map().items():
        raw = binding.read(path)
        target = output / "producer" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        result[name] = dict(path=str(path), bytes=len(raw), sha256=binding.sha(raw))
    return result'''

CHECK = '''def check_sources(output, records):
    paths = binding.capture_map()
    binding.need(set(records) == set(paths), "whole unchanged absolute producer mapping")
    for name, row in records.items():
        pin = {key: row[key] for key in ("bytes", "sha256")}
        binding.need(row["path"] == str(paths[name]) and binding.identity(paths[name]) == pin
                     == binding.identity(output / "producer" / name), "every complete original source before/after")'''


def effective():
    raw = binding.read(binding.ROOT / ORIGINAL, ORIGINAL_SHA)
    text = raw.decode()
    old_capture = text[text.index("def capture_sources(output):"):text.index("\n\ndef check_sources")]
    old_check = text[text.index("def check_sources(output,records):"):text.index("\n\ndef transport")]
    changes = [
        (old_capture, CAPTURE, 1), (old_check, CHECK, 1),
        ("import cases\n", "import reference as cases\n", 1),
        ("import reader\n", "import reference as reader\n", 1),
        ('for name in ("binary","build-report","parent-source","reference","output"):',
         'for name in ("binary","build-report","parent-source","build-repository","reference","output"):', 1),
        ('a=p.parse_args()\n', 'a=p.parse_args()\n    binding.configure(a)\n', 1),
        ('binding.bind(a.binary,a.build_report,a.parent_source)', 'binding.bind(a)', 2),
        ('expected["status"]=="PASS_TWO_NATIVE_F64_CLONE_DIAGNOSTICS"',
         'expected["status"] in ("PASS_ALL48_" + "NATIVE_AD_CASES", "FAIL_COMPLETE_" + "AD48_CASES_RETAINED")', 1),
        ('expected["cases"]==expected["sessions"]==2 and expected["failed_cases"]==0',
         'expected["cases"]==expected["sessions"]==48 and expected["failed_cases"]==sum(r["result"]["status"]=="FAIL_COMPLETE_AD48_CASE_RETAINED" for r in expected["results"])', 1),
        ('status="FAIL_NATIVE_F64_CLONE_DIAGNOSTIC"', 'status="FAIL_COMPLETE_AD48_CASE_RETAINED"', 1),
        ('binding.need(len(results)==len(finished)==2,"both actual diagnostic sessions completed")',
         'binding.need(len(results)==len(finished)==48,"all48 actual complete sessions finished")', 1),
        ('"FAIL_NATIVE_F64_CLONE_DIAGNOSTICS_RETAINED"', '"FAIL_COMPLETE_AD48_CASES_RETAINED"', 1),
        ('"PASS_TWO_NATIVE_F64_CLONE_DIAGNOSTICS_FULL_RAW_REPLAY"', '"PASS_ALL48_NATIVE_AD_CASES_FULL_RAW_REPLAY"', 1),
        ('"PASS_TWO_NATIVE_F64_CLONE_DIAGNOSTICS"', '"PASS_ALL48_NATIVE_AD_CASES"', 1),
        ('schema="heptatorch.f64-clone-smoke."', 'schema="heptatorch.typed2990.complete-original-ad48."', 1),
        ('cases=2,sessions=len(finished)', 'cases=48,sessions=len(finished)', 1),
        ('first_clone_forward_graph_metadata_observed=True,', 'all_original48_graph_alias_gradient_fields_observed=True,', 1),
        ('actual_backward_calls=0 if failures else 6,prefix_rollbacks=0 if failures else 16,',
         'actual_backward_calls=0 if failures else 384,genuine_Saved_errors=0 if failures else 96,\n            actual_graph_constructions=0 if failures else 288,actual_inplace_calls=0 if failures else 96,\n            prefix_rollbacks=sum(sum(c["status"]==4 for c in r["result"].get("controls",[])) for r in results),', 1),
        ('"FAIL_DIAGNOSTIC_ATTEMPT_PRESERVED"', '"FAIL_COMPLETE_AD48_ATTEMPT_PRESERVED"', 1),
    ]
    return derive.apply(raw, changes, "whole original native and all-Owner replay coordinator")


def main():
    text, proof = effective()
    module = types.ModuleType("complete_ad48_original_coordinator")
    module.__file__ = str(Path(__file__))
    exec(compile(text, str(Path(__file__)), "exec"), module.__dict__)
    # The full effective file imports the same frozen modules and calls the
    # original transport.finish in every case, including retained failures.
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
