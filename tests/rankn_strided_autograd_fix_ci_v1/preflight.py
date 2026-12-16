#!/usr/bin/env python3
"""Check complete Python, Bash, inline bodies and all three custody inverses."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGES = (
    'tools/current_runtime/rankn_strided_autograd_fix_v1',
    'tools/current_runtime/rankn_strided_autograd_v1',
    'tools/current_runtime/triangle_write_with_views_v1',
    'tools/current_runtime/rankn_triangle_write_overlap_v1',
    'tests/rankn_strided_autograd_fix_ci_v1',
    'tests/rankn_strided_autograd_fix_v1',
    'tests/rankn_strided_autograd_fix_build_v1',
    'tests/rankn_strided_autograd_v1',
    'tests/rankn_strided_leaf_layout_v1',
    'tests/rankn_strided_version_v1',
    'tests/rankn_strided_autograd_resources_v4',
    'tests/rankn_strided_autograd_resources_v5',
)


def pin(path):
    data = path.read_bytes()
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--workflow', type=Path, default=ROOT / '.github/workflows/hia-strided-autograd-fix.yml')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError('isolated assertion-enabled source preflight')
    inputs, files = {}, []
    for package in PACKAGES:
        directory = ROOT / package
        if not directory.is_dir():
            raise ValueError('complete source package absent: ' + package)
        found = sorted(directory.glob('*.py'))
        if not found:
            raise ValueError('empty source package: ' + package)
        files.extend(found)
    for path in files:
        inputs[str(path)] = pin(path)
        compile(ast.parse(path.read_bytes(), filename=str(path)), str(path), 'exec', dont_inherit=True, optimize=0)
    workflow = args.workflow.resolve(strict=True)
    inputs[str(workflow)] = pin(workflow)
    data = json.loads(workflow.read_bytes())
    shells, inline_count = 0, 0
    for job in data['jobs'].values():
        for step in job['steps']:
            if 'run' not in step:
                continue
            # This workflow has no command or inline expression that starts with '+'.
            # A patch marker is valid Bash syntax but becomes an unintended argv token.
            if re.search(r'(?m)^\s*\+', step['run']):
                raise ValueError('literal patch-prefix command/argument in workflow: ' + step['name'])
            result = subprocess.run(['bash', '-n'], input=step['run'].encode(),
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
            if result.returncode or result.stdout or result.stderr:
                raise ValueError(('whole Bash body', step['name'], result.stderr.decode()))
            shells += 1
            for inline in re.finditer(r"python3\.12 -I -S -B - <<'([A-Z_]+)'\n(.*?)^\1$", step['run'], re.S | re.M):
                compile(ast.parse(inline.group(2), filename=step['name']), step['name'], 'exec',
                    dont_inherit=True, optimize=0)
                inline_count += 1
    path = HERE / 'reference_custody.py'
    spec = importlib.util.spec_from_file_location('preflight2398_whole_custody_inverse', path)
    custody = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(custody)
    proofs = {}
    for population in custody.POPULATIONS:
        source, proof = custody.derive(population)
        compile(ast.parse(source, filename=population), population, 'exec', dont_inherit=True, optimize=0)
        proofs[population] = proof
        inputs.update(proof['inputs'])
    if any(pin(Path(path)) != expected for path, expected in inputs.items()):
        raise ValueError('entire preflight source changed')
    result = dict(schema='heptatorch.strided2398.ci-source-preflight.v1',
        status='PASS_COMPLETE_PYTHON_BASH_INLINE_AND_THREE_CUSTODY_INVERSES_ONLY',
        python_files=len(files), shells=shells, inline_python=inline_count, custody_inverses=proofs,
        inputs=inputs, all_complete_inputs_unchanged=True,
        no_literal_patch_prefix_commands_or_arguments=True,
        native_executed=False, actual_Torch_executed=False, native_qualification_claimed=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key: result[key] for key in ('status', 'python_files', 'shells', 'inline_python')}))


if __name__ == '__main__':
    main()
