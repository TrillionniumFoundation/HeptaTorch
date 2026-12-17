"""Complete physical source/cold bindings for explicit2492 activation boundary execution and pure replay."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
def need(ok, reason):
    if not ok:
        raise AssertionError(reason)

def load(path,name,expected):
    raw=Path(path).read_bytes()
    need(hashlib.sha256(raw).hexdigest() == expected, "complete physical module pin: " + str(path))
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(Path(path).read_bytes() == raw, "whole physical module unchanged during import")
    return module

ADMISSION=load(HERE / "admission.py","coexist_full_four_cold_admission","d00832ff49a28ab5ccb0cd2f1fea6aadcaa6f613a00d14c404f13d555c255973")
PROGRAM_PATH=ROOT / "tests/typed_triangle_scoped_complete2487_v1/program.py"
program=load(PROGRAM_PATH,"coexist_original_complete_typed3104_program",
    "e3e193791540fba96bd92612e5dff66f48a1b3fedb21b5f512e363e616d92ae5")
cases=load(HERE / "cases.py","coexist_actual_activation_cases","56b8627446d6dc07badac602a3220dd14eacca1bbf0d256570aa769acccc33fb")
companion=load(ROOT / "tools/current_runtime/typed_view_coexistence_v1/companion.py",
    "coexist_whole_short_callers","133a253290803162ead42af2c8e62ab9f4e862c3499ff458fdf6cbbb3cd562c5")
canonical=program.canonical
identity=program.admission.reference.identity
byte_identity=ADMISSION.identity
Inputs=ADMISSION.common.Inputs
inventory=ADMISSION.common.inventory
write_json=ADMISSION.common.write_json
OWN_TESTS=("admission.py","common.py","cases.py","native.py","replay.py","isolation_replay.py",
           "launch.py","qualify.py","check.py","runtime-edits.json","README.md")
OWN_TOOLS=("build.py","short32.hepta","short63.hepta","short_portable.py","companion.py")


def sources():
    previous=program.admission.reference.Inputs()
    result=program.admission.source_inventory(previous)
    previous.recheck()
    own=[HERE/name for name in OWN_TESTS]
    own += [ROOT / "tools/current_runtime/typed_view_coexistence_v1" / name for name in OWN_TOOLS]
    own += [ROOT / "tests/typed_backward_branching_v1" / name for name in ("run.py","scenarios.py")]
    own += [ROOT / "tests/unified_autograd_isolation_v1/run.py"]
    own += [ROOT / ".github/workflows/hia-typed-view-coexistence2492.yml",
            ROOT / "reports/explicit_legacy_coexist2492_v1/runtime-workflow-edits.json"]
    own += [ROOT / "tests/typed_view_vjp_common_v1/original" / name for name in
            ("wire/protocol.py","wire/owner_client.py","observer.py","arena.py")]
    for path in own:
        result[path.relative_to(ROOT).as_posix()]=identity(path)
    for relative,pin in ADMISSION.BUILDER.PINS.items():
        need(identity(ROOT/relative) == pin, "every whole new constructor/cold support input")
        result[relative]=pin
    return dict(sorted(result.items()))


def census(current_module=None):
    result=dict(original_complete_typed_program=program.predicate_census(program),
                actual_cases=program.predicates.assert_actual_module(cases),
                actual_four_cold_admission=program.predicates.assert_actual_module(ADMISSION),
                actual_short_caller_admission=program.predicates.assert_actual_module(companion))
    if current_module is not None:
        result["actual_entry"]=program.predicates.assert_actual_module(current_module)
    return result


def builds(parent,candidate,short):
    paired=ADMISSION.admit(parent,candidate)
    separate=companion.read(short,parent,candidate)
    need(separate["complete_paired_build_admission"] == paired,
         "whole local physical four-cold receipt agrees across companion and production admissions")
    return dict(paired=paired,short_callers=separate)


def binaries(parent,candidate,short):
    paths=dict(parent=Path(parent)/"cold-a/heptatorch",candidate=Path(candidate)/"cold-a/heptatorch",
               short32=Path(short)/"short32/cold/heptatorch",short63=Path(short)/"short63/cold/heptatorch")
    return {key:path.resolve(strict=True) for key,path in paths.items()}


def snapshot(output, records):
    for relative,pin in records.items():
        raw=Inputs().read(ROOT/relative,pin)
        path=output/"producer"/relative
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(raw)
        path.chmod(0o400)
        need(Inputs().read(path,pin) == raw, "every complete actual producer retained")


def retained_sources(root, expected):
    need(sources() == expected, "entire original and receiving source closure unchanged")
    actual={}
    for path in sorted((root/"producer").rglob("*"),key=lambda p:p.as_posix()):
        need(not path.is_symlink(), "ordinary whole producer archive")
        if path.is_file():
            relative=path.relative_to(root/"producer").as_posix()
            need(relative in expected and identity(path) == identity(ROOT/relative) == expected[relative],
                 "complete archived/current source bytes match exact source census")
            actual[relative]=expected[relative]
    need(actual == expected, "no missing or unlisted complete producer file")
    return actual
