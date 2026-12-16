#!/usr/bin/env python3
"""Run the original Current35 supervisor with explicit readonly2434 custody."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from rankn_extensions_current35_v1 import adapter

ORIGINAL = ROOT / "tests/triangle_write_views_current35_v1/supervise.py"
ORIGINAL_SHA = "feea08bf52ede1b3776270ce26e436aa3d313ef7f09cd7d84d2ca92fd1eeae33"
RECHECK_SHA = "50028e406961865846f2e6997861acbdd9add5d0ce0862fc4d518164252ce798"


def derive():
    u = adapter.utility
    raw = u.read(ORIGINAL, ORIGINAL_SHA)
    old_check = (
        b'    check_base = [sys.executable, "-I", "-S", "-B", str(checker), "--build-report", str(app / "report.json"), '
        b'"--source-sha256", adapter.image.SOURCE, "--native-sha256", adapter.image.IMAGE]')
    new_check = (
        b'    check_base = [sys.executable, "-I", "-S", "-B", str(checker),\n'
        b'        "--build-directory", str(app / "native"), "--build-repository", str(repository),\n'
        b'        "--source-admission", str(a.source_admission.resolve(strict=True)),\n'
        b'        "--parent-build-report", str(a.parent_build_report.resolve(strict=True))]')
    edits = [
        (b'from triangle_write_views_current35_v1 import adapter',
         b'from rankn_extensions_current35_v1 import adapter', 1, "explicit2434 admission adapter"),
        (b'("application", "build-repository", "reference-prefix", "reference-manifest", "output")',
         b'("application", "build-repository", "reference-prefix", "reference-manifest", "source-admission", "parent-build-report", "output")',
         1, "explicit current source inverse and exact2431 ancestry records"),
        (b'    derivations.mkdir()\n',
         b'    derivations.mkdir()\n'
         b'    (derivations / "supervisor-derived.py").write_bytes(EXECUTED_SUPERVISOR)\n'
         b'    (derivations / "supervisor-inverse.json").write_bytes(adapter.image.json_bytes(SUPERVISOR_INVERSE))\n',
         1, "retain the entire executed supervisor and whole inverse before custody and execution"),
        (b'    env = dict(os.environ)\n',
         b'    env = dict(os.environ)\n    env.pop("ATEN_CPU_CAPABILITY", None)\n', 1,
         "satisfy the original unchanged current35_live_runner no-override predicate"),
        (b'env.update(ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",',
         b'env.update(OMP_NUM_THREADS="1",', 1,
         "remove only the contradictory original supervisor ATEN override; preserve all thread settings"),
        (b'checker = repository / "tools/current_runtime/triangle_write_with_views_v1/recheck.py"',
         b'checker = HERE / "build_recheck.py"', 1, "whole current single2434 and paired2414 ancestry reader"),
        (b'cbbf0104cfa9f2474470d5b14d65e82d5c0fb3b382fe89c5ff5d3aa86708b905',
         RECHECK_SHA.encode(), 1, "pin the complete new build reader"),
        (b'app / "native-first"', b'app / "native"', 3, "actual single candidate native build directory"),
        (b'app / "native-first/build.json"', b'app / "native/build.json"', 2, "actual single candidate native build receipt"),
        (old_check, new_check, 1, "explicit independent same-run candidate and ancestry recheck"),
        (b'app / "report.json"', b'Path(app, "native", "build.json")', 3, "actual current native report instead of a nonexistent candidate pair"),
        (b'paired_build_report=pin(', b'current_native_build_report=pin(', 1, "truthful single candidate report metadata"),
        (b'2350', b'2434', 8, "name the actual newly qualified image in result labels"),
    ]
    body, proof = u.edited(raw, edits, allowed_functions={"main"})
    proof.update(schema="heptatorch.readonly2434.current35.supervisor-inverse.v1",
                 actual_cases=35, actual_frames=6344, original_numerical_expectations_changed=False,
                 original_private_reference_custody_predicates_changed=False,
                 original_before_after_source_build_and_reference_custody_retained=True,
                 original_ATEN_override="avx2", executed_ATEN_override=None,
                 reason="original current35_live_runner requires aten_cpu_capability_override is None",
                 original_contradictory_configuration_executed=False,
                 rankn_AVX2_oracle_profile_transferred=False,
                 candidate_paired_build_qualified=False)
    return body, proof


def main():
    body, proof = derive()
    module = adapter.utility.module(body, HERE / "supervise.py", "readonly2434_original_supervisor",
                                    dict(EXECUTED_SUPERVISOR=body, SUPERVISOR_INVERSE=proof))
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
