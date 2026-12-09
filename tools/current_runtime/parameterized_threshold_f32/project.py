#!/usr/bin/env python3
"""Project native F32 threshold over the exact repaired complete933 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = RUNTIME.parents[1]
PARENT = '6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PREDECESSOR = '54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10'
FUNCTIONS = 938
CHANGED = {'command', 'partial_apply_node', 'record_body', 'gradient_direct',
           'to_original_incoming_describe'}
ADDED = {'native_parameterized_threshold_unary', 'native_parameterized_threshold',
         'native_parameterized_threshold_word', 'native_parameterized_threshold_backward',
         'parameterized_threshold_previous_apply_node'}
KERNELS = ('unary_bridge.hepta', 'forward.hepta', 'backward.hepta')
OPERATIONS = {'threshold': {'wire': 65542, 'graph': 63,
                            'threshold_format': 'binary64', 'value_format': 'binary64'}}
PARENT_PROJECT = 'tools/current_runtime/parameterized_leaky_relu_integration/project.py'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def pinned_file(root, relative, digest):
    need(isinstance(relative, str) and '\\' not in relative, 'canonical source path required')
    parsed = PurePosixPath(relative)
    need(not parsed.is_absolute() and parsed.parts and str(parsed) == relative
         and not {'.', '..'} & set(parsed.parts), 'canonical source path required')
    need(root.is_absolute() and root.is_dir() and not root.is_symlink()
         and root.resolve() == root, 'canonical source root required')
    path = root
    for part in parsed.parts:
        path /= part
        need(not path.is_symlink(), 'symlink source input refused: ' + relative)
    need(path.is_file(), 'regular source input required: ' + relative)
    raw = path.read_bytes()
    need(sha(raw) == digest, 'threshold source input changed: ' + relative)
    return path, raw


def contract():
    path = HERE / 'source-contract.json'
    need(path.is_file() and not path.is_symlink(), 'regular threshold source contract required')
    value = json.loads(path.read_bytes())
    need(value['schema'] == 'heptatorch.parameterized-threshold-f32-source-contract.v1'
         and value['parent_sha256'] == PARENT and value['predecessor_sha256'] == PREDECESSOR
         and value['predecessor_functions'] == 933 and value['candidate_functions'] == FUNCTIONS,
         'the complete repaired933 threshold lineage is required')
    need(value['operations'] == OPERATIONS and value['saved_parameter_offsets'] == [176, 184],
         'full binary64 threshold/value operation and saved node layout are fixed')
    need(set(value['kernel_files']) == set(KERNELS), 'all native threshold files are pinned')
    need(PARENT_PROJECT in value['predecessor_inputs'], 'the complete repaired933 projector is pinned')
    return value


def base_module():
    locked = contract()
    path, raw = pinned_file(REPOSITORY, PARENT_PROJECT, locked['predecessor_inputs'][PARENT_PROJECT])
    spec = importlib.util.spec_from_file_location('threshold_complete_repaired933_parent', path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def verify_inputs(repository):
    need(repository == REPOSITORY and not sys.flags.optimize,
         'the exact repository and unoptimized source verifier are required')
    locked = contract()
    result = {}
    for root, field in ((REPOSITORY, 'predecessor_inputs'), (REPOSITORY, 'repository_inputs'),
                        (HERE, 'local_inputs'), (HERE, 'kernel_files')):
        for relative, digest in locked[field].items():
            path, raw = pinned_file(root, relative, digest)
            result[path] = raw
    observed = {Path(path).relative_to(REPOSITORY).as_posix(): digest
                for path, digest in base_module().input_inventory().items()}
    need(observed == locked['predecessor_inputs'], 'the complete repaired933 source closure is unchanged')
    return result


def bodies(raw):
    result = {}
    for match in re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(', raw):
        name = match[1].decode('ascii')
        end = raw.find(b'\nend\n', match.start())
        need(name not in result and end >= 0, 'duplicate or unterminated HIA function: ' + name)
        result[name] = raw[match.start():end + 5]
    return result


def replace(raw, before, after):
    need(before and raw.count(before) == 1, 'one exact threshold source-transition anchor required')
    return raw.replace(before, after, 1)


def predecessor(parent):
    need(sha(parent) == PARENT, 'the exact complete fixed858 parent is required')
    verify_inputs(REPOSITORY)
    module = base_module()
    source = module.project(parent)
    proof = module.verify(parent, source)
    need(sha(source) == PREDECESSOR and len(bodies(source)) == proof['functions'] == 933
         and proof['complete_source_inverse_chain_verified'] is True,
         'the actual repaired933 predecessor retains its entire verified source chain')
    return source


def construct(parent):
    need(not sys.flags.optimize and sha(parent) == PREDECESSOR,
         'the exact unextended repaired933 source is required')
    verify_inputs(REPOSITORY)
    locked, old = contract(), bodies(parent)
    need(len(old) == 933 and not old.keys() & ADDED, 'unextended complete933 function inventory required')
    for name, digest in locked['native_dependencies'].items():
        need(name in old and sha(old[name]) == digest, 'native threshold dependency changed: ' + name)
    need(b'{"value":65542}' not in parent, 'threshold wire selector was already assigned')
    for name, body in old.items():
        code_names = {match[1] for match in re.finditer(
            rb'^  ([A-Za-z_][A-Za-z0-9_]*):u64 = const\(\) \{"value":63\}$', body, re.M)}
        for call in re.finditer(rb'call\(([^\n]*)\) \{"function":"record"\}', body):
            arguments = call[1].split(b',')
            need(len(arguments) != 5 or arguments[2] not in code_names,
                 'threshold graph operation63 was already recorded by ' + name)
    kernels = b''.join((HERE / name).read_bytes() for name in KERNELS)
    need(set(bodies(kernels)) == {'partial_apply_node'} | (ADDED - {
        'parameterized_threshold_previous_apply_node'}), 'complete native threshold kernel inventory required')
    changes = {
        'command': replace(old['command'],
            b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_leaky_unary"}\n',
            b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_threshold_unary"}\n'),
        'partial_apply_node': replace(old['partial_apply_node'], b'fn partial_apply_node(',
                                     b'fn parameterized_threshold_previous_apply_node('),
    }
    hooks = (
        ('record_body', b'  v378:u64 = select(binary64_leaky_or_previous,v377,v363)\n', 'v357',
         b'  v378:u64 = select(threshold_or_previous,v377,v363)\n'),
        ('gradient_direct', b'  direct_edge:bool = bool.or(v11,binary64_leaky_or_previous)\n', 'v6',
         b'  direct_edge:bool = bool.or(v11,threshold_or_previous)\n'),
        ('to_original_incoming_describe',
         b'  owned_contribution:bool = bool.or(v352,binary64_leaky_or_previous)\n', 'v311',
         b'  owned_contribution:bool = bool.or(v352,threshold_or_previous)\n'),
    )
    for name, anchor, operation, ending in hooks:
        addition = (
            '  threshold_graph:u64 = const() {"value":63}\n'
            f'  threshold_selected:bool = compare.eq({operation},threshold_graph)\n'
            '  threshold_or_previous:bool = bool.or(binary64_leaky_or_previous,threshold_selected)\n'
        ).encode() + ending
        changes[name] = replace(old[name], anchor, addition)
    source = parent
    for name, body in changes.items():
        source = replace(source, old[name], body)
    source += kernels
    new = bodies(source)
    need(len(new) == FUNCTIONS and new.keys() == old.keys() | ADDED,
         'the exact complete938 function inventory is required')
    need({name for name in old if old[name] != new[name]} == CHANGED,
         'an unrelated repaired933 function changed')
    inverse = source[:-len(kernels)]
    for name, body in changes.items():
        inverse = replace(inverse, body, old[name])
    need(inverse == parent, 'the whole-source938-to933 inverse must restore every byte')
    return source


def apply_extension(parent):
    source = construct(parent)
    need(sha(source) == contract()['candidate_sha256'], 'complete threshold candidate identity changed')
    return source


def project(parent):
    return apply_extension(predecessor(parent))


def verify(parent, candidate):
    baseline = predecessor(parent)
    need(candidate == apply_extension(baseline), 'complete threshold candidate differs')
    return dict(schema='heptatorch.parameterized-threshold-f32-source.v1',
        status='SOURCE_CHECKED_NATIVE_NOT_RUN', parent_sha256=sha(parent),
        predecessor_sha256=sha(baseline), source_sha256=sha(candidate), functions=FUNCTIONS,
        changed_functions=sorted(CHANGED), added_functions=sorted(ADDED),
        unchanged_predecessor_functions=933 - len(CHANGED),
        whole_source_inverse_verified=True, operations=OPERATIONS,
        saved_parameter_offsets=[176, 184], saved_parameter_format='binary64',
        dtype='F32', rank=[0, 4], derivative_order=1,
        kernel_sha256=contract()['kernel_files'],
        source_contract_sha256=sha((HERE / 'source-contract.json').read_bytes()),
        native_execution_performed=False, canonical_credit=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent-source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--expected-build', type=Path)
    parser.add_argument('--predecessor', action='store_true')
    args = parser.parse_args()
    parent = args.parent_source.read_bytes()
    source = predecessor(parent) if args.predecessor else project(parent)
    report = (dict(status='SOURCE_CHECKED_NATIVE_NOT_RUN', source_sha256=sha(source), functions=933,
                   native_execution_performed=False) if args.predecessor else verify(parent, source))
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / 'aggregate.hepta'
    aggregate.write_bytes(source)
    (args.output / 'projection.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    command = [sys.executable, '-I', '-S', '-B', str(RUNTIME / 'partition.py'),
               '--runtime', str(aggregate), '--name', 'native-f32-parameterized-threshold',
               '--prefix', 'parameterizedthreshold', '--output', str(args.output / 'source')]
    if args.expected_build:
        command += ['--expected-build', str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
