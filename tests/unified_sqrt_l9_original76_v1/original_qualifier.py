"""The complete unedited original76 aggregate qualifier, extracted without its unrelated imports."""
import ast,hashlib
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
SOURCE_SHA='ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618'
def require(condition, message):
    if not condition:
        raise ValueError(message)

def qualify_legacy(report, build_sha):
    require(report["schema"] == "heptatorch.current-runtime.original76.v1" and report["status"] == "PASS",
            "original76 native report did not pass")
    require(report["expected_cases"] == report["cases"] == report["passed_cases"] == 76
            and report["failed_cases"] == 0, "all 76 original cases must pass")
    require(report["native_executed"] is True and report["all_inputs_unchanged"] is True
            and report["actual_build_sha256"] == build_sha, "original76 execution or build binding incomplete")
    suites = report["native_suites"]
    require([(r["name"], r["expected_cases"]) for r in suites] ==
            [("view26", 26), ("scalar32", 32), ("view14", 14), ("input4", 4)],
            "original suite order or count changed")
    require(all(r["status"] == "PASS" and r["qualified"] is True and r["exit_code"] == 0
            and r["stdout_EOF"] is True and r["stderr_EOF"] is True
            and r["cases"] == r["passed_cases"] == r["expected_cases"] for r in suites),
            "all original suites must finish with complete streams")
    require(report["old_pass_transferred"] is False and report["whole_pytorch_rewrite_complete"] is False,
            "old qualification must not transfer to this image or project")
    return {"cases": 76, "frames": report["frames"], "assertions": report["assertions"]}

def verify_original_qualifier():
    source=ROOT/"tests/qualify_current_runtime.py"
    raw=source.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SOURCE_SHA
    source_text=raw.decode();own_text=Path(__file__).read_text()
    original=ast.parse(source_text);current=ast.parse(own_text)
    for name in ("require","qualify_legacy"):
        old=[n for n in original.body if isinstance(n,ast.FunctionDef) and n.name==name]
        new=[n for n in current.body if isinstance(n,ast.FunctionDef) and n.name==name]
        assert len(old)==len(new)==1
        assert ast.get_source_segment(source_text,old[0])==ast.get_source_segment(own_text,new[0])
        assert ast.dump(old[0],include_attributes=False)==ast.dump(new[0],include_attributes=False)
    return dict(status="PASS_COMPLETE_ORIGINAL76_AGGREGATE_QUALIFIER_SOURCE_INVERSE",
                source_sha256=SOURCE_SHA,whole_functions_unchanged=["require","qualify_legacy"],
                native_executed=False)
