"""Complete fixed source, transport, lifecycle and route binding."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent


def need(value, rule):
    if not value:
        raise ValueError(rule)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, sha=None):
    path = Path(path)
    raw = path.read_bytes()
    need(sha is None or hashlib.sha256(raw).hexdigest() == sha, 'whole frozen source: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    need(path.read_bytes() == raw, 'whole imported source remains unchanged')
    return module


def save(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + '\n')


def configure():
    profile = load(HERE / 'profile.py', 'retained_boundaries_fixed_profile')
    for name, sha in profile.PINS.items():
        need(identity(profile.ORIGINAL / name)['sha256'] == sha, 'all six complete fixed lifecycle sources')
    replay = load(profile.ORIGINAL / 'replay.py', 'retained_boundaries_original_shared_replay', profile.PINS['replay.py'])
    original = replay.native
    source, native_inverse = original.derived.derive() if hasattr(original, 'derived') else load(
        profile.ORIGINAL / 'derive.py', 'retained_boundaries_original_native_derivation', profile.PINS['derive.py']).derive()
    definitions = {node.name: ast.get_source_segment(source, node) for node in ast.parse(source).body
                   if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    names = ('command', 'view_command', 'prefix')
    need(all(name in definitions for name in names), 'all complete original route definitions')
    route_source = '\n\n'.join(definitions[name] for name in names) + '\n'
    route_scope = dict(OPCODE=profile.RETAINED, BAD_HEADER=(profile.RETAINED, 2, 0, 0, 0, 0, 0, 0),
                       s=original.s, need=original.need, struct=struct)
    exec(compile(route_source, str(HERE / 'unchanged-route-functions.py'), 'exec'), route_scope)
    adapter = types.SimpleNamespace(**{k: v for k, v in vars(original).items() if not k.startswith('__')})
    for name in names:
        setattr(adapter, name, route_scope[name])
    adapter.OPCODE = profile.RETAINED
    adapter.BAD_HEADER = route_scope['BAD_HEADER']

    raw = (profile.ORIGINAL / 'controls.py').read_bytes()
    control_source = raw.decode()
    edits = [
        ('native=load(HERE/"native.py","retained2478_lifetime_native")\n', 'native=ADAPTER\n'),
        ('opcode=60017 if index==1 else 60018', 'opcode=LAYOUT if index==1 else RETAINED'),
    ]
    for before, after in edits:
        need(control_source.count(before) == 1 and after not in control_source, 'exact complete control source edit')
        control_source = control_source.replace(before, after)
    inverse = control_source
    for before, after in reversed(edits):
        need(inverse.count(after) == 1, 'exact complete control inverse cardinality')
        inverse = inverse.replace(after, before)
    need(inverse.encode() == raw, 'all original lifecycle functions and numerical predicates recovered')
    control_scope = dict(__name__='retained_boundaries_original_lifecycle', __file__=str(HERE / 'controls.py'),
                         ADAPTER=adapter, LAYOUT=profile.LAYOUT, RETAINED=profile.RETAINED)
    exec(compile(control_source, str(HERE / 'derived-original-controls.py'), 'exec'), control_scope)
    controls = types.SimpleNamespace(**control_scope)
    paths = set(original.producer_paths()) | {profile.ORIGINAL / n for n in profile.PINS}
    paths |= {profile.ORIGINAL / 'baseline_replay.py', replay.BASELINE_WRAPPER,
              replay.BASELINE_REPLAY_SOURCE, replay.DERIVATION_SPECIFICATION,
              replay.ORIGINAL, profile.ORIGINAL.parent / 'rankn_views/owner_cas.py'}
    paths |= {p for p in HERE.iterdir() if p.is_file()}
    need(all(p.is_file() and not p.is_symlink() for p in paths), 'complete regular source census')
    sources = {str(p.resolve()): identity(p) for p in sorted(paths)}
    proof = dict(original_native=native_inverse, original_transport=replay.DERIVATION,
        complete_original_transport_definitions=replay.TRANSPORT,
        route_functions={name: dict(bytes=len(definitions[name].encode()),
            sha256=hashlib.sha256(definitions[name].encode()).hexdigest()) for name in names},
        complete_route_definitions_unchanged=True, route_constants=dict(retained=profile.RETAINED, layout=profile.LAYOUT),
        original_controls=identity(profile.ORIGINAL / 'controls.py'),
        derived_controls=dict(bytes=len(control_source.encode()), sha256=hashlib.sha256(control_source.encode()).hexdigest()),
        complete_original_control_inverse=True, edits=[dict(before=a, after=b, count=1) for a, b in edits],
        numerical_predicates_changed=False, original_population_changed=False,
        one_shared_original_transport_module=True)
    return profile, adapter, replay, controls, proof, sources


def recheck(profile, directory):
    directory.mkdir(parents=True, exist_ok=False)
    command = [sys.executable, '-I', '-S', '-B', str(HERE / 'read_build.py'), '--output', str(directory / 'proof.json')]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    (directory / 'stdout').write_bytes(result.stdout)
    (directory / 'stderr').write_bytes(result.stderr)
    save(directory / 'process.json', dict(argv=command, returncode=result.returncode,
        stdout_EOF=True, stderr_EOF=True, stdout=identity(directory / 'stdout'), stderr=identity(directory / 'stderr')))
    need(result.returncode == 0 and result.stderr == b'', 'isolated whole original image reader completed without errors')
    proof = json.loads((directory / 'proof.json').read_bytes())
    need(proof['source_sha256'] == profile.SOURCE and proof['native_sha256'] == profile.NATIVE,
         'exact selected source and machine image')
    need(identity(profile.BINARY)['sha256'] == profile.NATIVE, 'complete actual ELF bytes')
    return dict(binary=str(profile.BINARY), build_report=dict(path=str(profile.BUILD_REPORT), **identity(profile.BUILD_REPORT)),
        source_sha256=profile.SOURCE, native_sha256=profile.NATIVE, complete_build_recheck=proof,
        profile=profile.PROFILE, routes=dict(retained=profile.RETAINED, layout=profile.LAYOUT),
        whole_reader=dict(path=str(profile.READER), **identity(profile.READER)))
