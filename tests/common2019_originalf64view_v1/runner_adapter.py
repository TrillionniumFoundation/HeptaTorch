"""Derive only current build/source admission from the exact complete original F64 runner."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

ORIGINAL_RUN_SHA = "663758824eecdc0ce6a1013cd723b61f5600db7020ab64fbbe99c5563e7a6217"
ORIGINAL_SOURCE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
ORIGINAL_IMAGE = "083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5"
IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
PROFILE = "def profile(repository, build, build_sha, inputs):\n    repository, build = Path(repository).resolve(strict=True), Path(build).resolve(strict=True)\n    require(repository == ROOT and not sys.flags.optimize, 'actual source repository and enabled predicates')\n    inputs.bind(Path(sys.executable).resolve(strict=True))\n    package = ROOT / 'tools/current_runtime/f64_view_common2019_v1'\n    for path in sorted(package.iterdir()):\n        if path.is_file():\n            inputs.bind(path)\n    adapter = module(ROOT / 'tests/common2019_originalf64view_v1/runner_adapter.py',\n                     'original_f64_complete_runner_inverse', inputs.bind)\n    runner_relation = adapter.verify(\n        inputs.bind(ROOT / 'tests/common2019_originalf64view_v1/original_run.py', adapter.ORIGINAL_RUN_SHA),\n        inputs.bind(ROOT / 'tests/f64_view/run.py'))\n    manifest = json.loads(inputs.bind(package / 'original-file-manifest.json'))\n    require(len(manifest) == 35, 'all35 original source and provenance files')\n    for name, identity in sorted(manifest.items()):\n        if name == 'tests/f64_view/run.py':\n            continue\n        raw = inputs.bind(ROOT / name, identity['sha256'])\n        require(len(raw) == identity['bytes'] and stat.S_IMODE((ROOT / name).stat().st_mode) == identity['mode'],\n                'complete unchanged original input: ' + name)\n    for folder in ('f64_view', 'numeric_predicates', 'half_logical'):\n        for path in sorted((ROOT / 'tests' / folder).iterdir()):\n            if path.is_file() and path.suffix in ('.py', '.json'):\n                inputs.bind(path)\n    bridge = module(package / 'build_binding.py', 'f64_complete_actual2019_admission', inputs.bind)\n    built = bridge.admit(build, build_sha, inputs.bind)\n    source_paths = module(package / 'source_paths.py', 'f64_actual2019_source_relations', inputs.bind)\n    source = inputs.bind(build / 'runtime.hepta', SOURCE)\n    original = inputs.bind(ROOT / 'original800/runtime.hepta', source_paths.ORIGINAL)\n    proof = source_paths.prove(source, original, inputs.bind, build)\n    require(built['functions'] == 2019 and built['units'] == 37\n            and len(built['complete_native_artifacts']['artifacts']) == 117,\n            'complete current source/image/tool/process admission, without inherited numeric PASS')\n    return built, dict(complete_current_build=built, complete_source_inverse=proof, complete_original_runner_inverse=runner_relation,\n                       physical_observer_source_relations=family_native.source_relations())\n"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def old_profile(original):
    text = original.decode()
    start, end = text.index("def profile("), text.index("\n\ndef references(")
    return text[start:end]

def adapt(original):
    require(type(original) is bytes and sha(original) == ORIGINAL_RUN_SHA, "exact entire original F64 runner")
    text = original.decode()
    previous = old_profile(original)
    require(text.count(previous) == 1, "one complete original profile")
    text = text.replace(previous, PROFILE.rstrip("\n"), 1)
    for before,after in ((ORIGINAL_SOURCE,SOURCE),(ORIGINAL_IMAGE,IMAGE)):
        require(text.count("'" + before + "'") == 1, "one exact original runtime constant")
        text = text.replace("'" + before + "'", "'" + after + "'", 1)
    ast.parse(text)
    return text.encode()

def verify(original, actual):
    require(actual == adapt(original), "complete generated runner, with exactly the three declared edits")
    text = actual.decode()
    for before,after in ((ORIGINAL_SOURCE,SOURCE),(ORIGINAL_IMAGE,IMAGE)):
        require(text.count("'" + after + "'") == 1, "one exact new runtime constant")
        text = text.replace("'" + after + "'", "'" + before + "'", 1)
    require(text.count(PROFILE.rstrip("\n")) == 1, "one exact complete current profile")
    text = text.replace(PROFILE.rstrip("\n"), old_profile(original), 1)
    require(text.encode() == original, "whole original runner inverse; every other byte retained")
    a,b = ast.parse(original), ast.parse(actual)
    originals={n.name:ast.get_source_segment(original.decode(),n) for n in a.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    currents={n.name:ast.get_source_segment(actual.decode(),n) for n in b.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    require(set(originals)==set(currents) and all(originals[n]==currents[n] for n in originals if n!="profile"),
            "every original execute, reference, main, numerical and pure-replay function unchanged")
    return dict(schema="heptatorch.common2019.original-f64-noad.runner-inverse.v1",
        original_sha256=sha(original),actual_sha256=sha(actual),whole_original_inverse_exact=True,
        unchanged_functions=sorted(n for n in originals if n!="profile"),declared_edits=3,
        original1124_cases_unchanged=True,original1175_sessions_unchanged=True,
        original19_protocol_expectations_unchanged=True,
        original_numerical_Owner_process_and_replay_predicates_unchanged=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--original",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--proof",type=Path,required=True)
    args=parser.parse_args()
    old=args.original.read_bytes()
    actual=adapt(old)
    if args.output.exists():
        require(args.output.read_bytes() in (old,actual), "only an exact staged original or same generated copy")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes(actual)
    args.proof.write_text(json.dumps(verify(old,actual),sort_keys=True,indent=2)+"\n")

if __name__=="__main__":
    main()
