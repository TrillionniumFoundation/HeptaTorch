"""Explicit full-file inverses for current2019 admission of the original logical192 group.

The frozen nine files, original reference, all192 cases and all196 native sessions
are unchanged. Build/source custody is supplied by the complete current reader.
"""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = json.loads("{\"cases.py\":\"e689699b519e57eec44edac5d4c319d3ea718a3777056d1514d1f0e43a08bef3\",\"common.py\":\"29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a\",\"native.py\":\"cc48760e9dad13dfdd834dca5086bc5fb96803dc29914d43b20f29cfb239320e\",\"qualify.py\":\"98b150d9295451c3be9ff4209d9f42350430e46ec0c3cd42ab3e84eab91b84f2\",\"reference.py\":\"2531920b4b13c991b33a3608ea2c168b184e4e7d6891b870ae874e95b1c9e296\",\"run.py\":\"a155cea27556e7c8647835f11641b4732557dd882d3ec024820a06cd96aeab5f\",\"derive736.py\":\"62051d7c5778bd7cbbb2b1d45e194e72fd5c3faf47acb984e76da7ebf5bf71b3\",\"run736.py\":\"b3af0484128e6b33e295c414e972236405fc9038c15e6705d377c0f37685fb54\",\"qualify736.py\":\"347550d93205e72ee6e33435b6ec8b2b5b83172ca82febf4c6b1520b51846ed9\"}")
COORDINATOR_GIT_BLOB = "77113141aeeeca1348613ca0b968bbb306f8aa71"
SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
NEW_ADMIT = "def admit(args, inputs):\n    import admission as current_admission\n    return current_admission.admit(args, inputs, sys.modules[__name__])"
NEW_FROZEN = "@contextmanager\ndef frozen_reader(repository, inputs):\n    \"\"\"Run the original nine-file derivation before loading the explicit current bridge.\"\"\"\n    here = repository / 'tests/common2019_public_f64_logical192_v2'\n    with _original_frozen_reader(repository, inputs):\n        selected = ('derive_current192', 'admission', 'run2019', '_current_public192_reader')\n        missing = object()\n        saved = {name: sys.modules.get(name, missing) for name in selected}\n        prior_path = sys.path[:]\n        try:\n            sys.path.insert(0, str(here))\n            modules = {}\n            for name, filename in zip(selected, ('derive.py', 'admission.py', 'run2019.py', 'qualify2019.py')):\n                raw = inputs.bind(here / filename)\n                spec = importlib.util.spec_from_file_location(name, here / filename)\n                module = importlib.util.module_from_spec(spec)\n                sys.modules[name] = module\n                exec(compile(raw, str(here / filename), 'exec', dont_inherit=True, optimize=0), module.__dict__)\n                modules[name] = module\n            modules['derive_current192'].verify(repository, inputs)\n            require(modules['run2019'].ROOT == repository\n                    and Path(modules['run2019'].native.__file__).resolve() == repository / 'tests/public_f64_logical/native.py'\n                    and Path(modules['run2019'].cases.__file__).resolve() == repository / 'tests/public_f64_logical/cases.py',\n                    'exact frozen numerical observer and literal inputs in this current checkout')\n            yield modules['_current_public192_reader']\n        finally:\n            sys.path[:] = prior_path\n            for name, module in saved.items():\n                if module is missing:\n                    sys.modules.pop(name, None)\n                else:\n                    sys.modules[name] = module\n\n"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def definition(raw, name):
    lines = raw.splitlines(keepends=True)
    found = [node for node in ast.parse(raw).body if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name==name]
    require(len(found)==1, "one entire definition: "+name)
    node=found[0]
    return b"".join(lines[node.lineno-1:node.end_lineno])

def change(raw, edits):
    after=raw
    for old,new in edits:
        old,new=old.encode(),new.encode()
        require(after.count(old)==1, "one complete forward source span")
        after=after.replace(old,new,1)
    restored=after
    for old,new in reversed(edits):
        old,new=old.encode(),new.encode()
        require(restored.count(new)==1, "one complete reverse source span")
        restored=restored.replace(new,old,1)
    require(restored==raw, "whole frozen source inverse, without omitted text")
    ast.parse(after)
    return after,dict(before_bytes=len(raw),before_sha256=sha(raw),
        after_bytes=len(after),after_sha256=sha(after),edits=edits,whole_file_inverse_exact=True)

def derive(repository, bind):
    repository=Path(repository).resolve(strict=True)
    old=repository/"tests/public_f64_logical"
    original={name:bind(old/name,pin)for name,pin in PINS.items()}
    coordinator=bind(repository/"tests/current_runtime_public_f64_logical192.py")
    require(hashlib.sha1(b"blob "+str(len(coordinator)).encode()+b"\0"+coordinator).hexdigest()==COORDINATOR_GIT_BLOB,
            "the entire original required-group coordinator Git entity")
    legacy=bind(repository/"tests/f64_view/legacy_binding.py")
    outputs,proof={},{}
    old_admit=definition(original["run736.py"],"admit").decode()
    outputs["run2019.py"],proof["run2019.py"]=change(original["run736.py"],[
        ("HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[1]\n",
         "CURRENT_HERE = Path(__file__).resolve().parent\nHERE = CURRENT_HERE.parent / 'public_f64_logical'\nROOT = HERE.parents[1]\nsys.path.insert(0, str(CURRENT_HERE))\n"),
        ("SOURCE_SHA = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'","SOURCE_SHA = '"+SOURCE+"'"),
        ("IMAGE_SHA = '083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5'","IMAGE_SHA = '"+IMAGE+"'"),
        (old_admit,NEW_ADMIT)])
    outputs["qualify2019.py"],proof["qualify2019.py"]=change(original["qualify736.py"],[
        ("HERE = Path(__file__).resolve().parent\nsys.path.insert(0, str(HERE))",
         "CURRENT_HERE = Path(__file__).resolve().parent\nHERE = CURRENT_HERE.parent / 'public_f64_logical'\nsys.path.insert(0, str(HERE))\nsys.path.insert(0, str(CURRENT_HERE))"),
        ("import run736 as run\n","import run2019 as run\n"),
        ("str(HERE / 'run736.py')","str(CURRENT_HERE / 'run2019.py')"),
        ("len(result['cold_admission_inputs']) == 73","len(result['cold_admission_inputs']) == len(cold_inputs)"),
        ("native observer omitted one of the 73 physical cold-admission inputs",
         "native observer omitted an independently admitted complete current2019 physical input")])
    outputs["reader2019.py"],proof["reader2019.py"]=change(coordinator,[
        ("def frozen_reader(repository, inputs):","def _original_frozen_reader(repository, inputs):"),
        ("def reader_arguments(repository, build, build_sha, output, reference, public_f64_view):",
         NEW_FROZEN+"def reader_arguments(repository, build, build_sha, output, reference, public_f64_view):"),
        ("    here = repository / 'tests/public_f64_logical'\n    outer, outer_streams",
         "    here = repository / 'tests/public_f64_logical'\n    current_here = repository / 'tests/common2019_public_f64_logical192_v2'\n    outer, outer_streams"),
        ("str(here / 'qualify736.py')","str(current_here / 'qualify2019.py')"),
        ("str(here / 'run736.py')","str(current_here / 'run2019.py')"),
        ("and report['cold_admission_inputs'] == cold_inputs and len(cold_inputs) == 73,",
         "and report['cold_admission_inputs'] == cold_inputs and len(cold_inputs) == len(report['cold_admission_inputs']),")])
    start=legacy.decode().index("    profile_path = repository / 'tools/current_runtime/qualification.py'")
    end=legacy.decode().index("    for path in sorted((repository / 'tests/f64_view').glob('*.py')):",start)
    old_profile=legacy.decode()[start:end]
    new_profile=("    built = json.loads(inputs.bind(build / 'build.json', build_sha))\n"
                 "    require(built == admitted_build and built['source_sha256'] == '"+SOURCE+"'\n"
                 "            and built['native_sha256'] == '"+IMAGE+"',\n"
                 "            'the exact unmodified actual build previously admitted by the full current reader')\n")
    outputs["legacy_binding2019.py"],proof["legacy_binding2019.py"]=change(legacy,[
        ("import importlib\n","import importlib\nimport json\n"),
        ("from .legacy_successors import Successor, EntryOverlay, require",
         "from f64_view.legacy_successors import Successor, EntryOverlay, require"),
        ("def strict_successor(repository, build, build_sha, reference, execution, inputs):",
         "def strict_successor(repository, build, build_sha, reference, execution, inputs, admitted_build):"),
        (old_profile,new_profile),
        ("Path(__file__).with_name('legacy_successors.py')","repository / 'tests/f64_view/legacy_successors.py'"),
        ("                            args.f64_view_reference, args.f64_view_reference_execution, inputs)",
         "                            args.f64_view_reference, args.f64_view_reference_execution, inputs, args.current_actual_build)"),
        ("    return strict_successor(args.repository, args.build_directory, args.expected_build_sha256,",
         "    return strict_successor(args.reference_repository, args.build_directory, args.expected_build_sha256,")])
    preserved={}
    for name,base,changed in (
        ("run2019.py",original["run736.py"],{"admit"}),
        ("qualify2019.py",original["qualify736.py"],{"read_back","main"}),
        ("reader2019.py",coordinator,{"frozen_reader","qualify_public192"}),
        ("legacy_binding2019.py",legacy,{"strict_successor","from_arguments"})):
        records={}
        for node in ast.parse(base).body:
            if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name not in changed:
                before=definition(base,node.name)
                require(before==definition(outputs[name],node.name),"all other original definitions unchanged: "+node.name)
                records[node.name]=dict(bytes=len(before),sha256=sha(before))
        preserved[name]=records
    require(definition(outputs["run2019.py"],"main")==definition(original["run736.py"],"main"),
            "all192 native cases,18 packet controls,2 allocation controls,2 scope controls retained")
    proof.update(schema="heptatorch.common2019.public-f64-logical192.explicit-source-inverse.v2",
        source_sha256=SOURCE,native_sha256=IMAGE,original_files=PINS,
        whole_original_coordinator_git_blob=COORDINATOR_GIT_BLOB,
        untouched_original_definitions=preserved,original192_cases=192,native_sessions=196,
        packet_controls=18,allocation_controls=2,native_boundary_controls=2,
        original_reference_and_cases_and_numerical_Owner_transport_predicates_unchanged=True,
        original_inner900_and_outer1200_second_deadlines_unchanged=True,
        original_f64_view_scope_successor_and_retained_AD_refusal_unchanged=True,
        complete_actual117_native_artifacts_and_recursive_ancestry_required=True,
        old_cold73_count_replaced_by_exact_full_independently_admitted_input_set=True,
        original_six_files_and_three_wrappers_modified=False,
        original_required_group="public_f64_logical192",not_extra_f64_noAD1124_group=True,
        numeric_qualification_transferred=False,native_executed=False,Torch_executed=False)
    return outputs,proof

def verify(repository, inputs):
    outputs,proof=derive(repository,inputs.bind)
    for name,raw in outputs.items():
        require(inputs.bind(Path(repository)/"tests/common2019_public_f64_logical192_v2"/name)==raw,
                "complete independently derived current file: "+name)
    inputs.bind(Path(__file__).resolve())
    inputs.bind(Path(repository)/"tests/common2019_public_f64_logical192_v2/admission.py")
    inputs.bind(Path(repository)/"tests/common2019_public_f64_logical192_v2/reference_context.py")
    return proof
