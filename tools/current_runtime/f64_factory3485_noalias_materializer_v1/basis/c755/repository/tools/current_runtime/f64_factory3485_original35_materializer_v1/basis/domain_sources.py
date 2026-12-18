"""Derive explicit actual2831 source-domain entry points with full inverses."""
import ast
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("actual2831 source entry derivation: " + message)


def definition(raw, name):
    text = raw.decode()
    nodes = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one whole original definition: " + name)
    return ast.get_source_segment(text, nodes[0])


def adapt(raw, changes, rewrite):
    current = raw
    rows = []
    for label, before, after in changes:
        need(current.count(before.encode()) == 1 and after.encode() not in current,
             "one complete source anchor: " + label)
        current = current.replace(before.encode(), after.encode(), 1)
        rows.append(dict(label=label, before=before, after=after, count=1))
    old, new = rewrite.definitions(raw), rewrite.definitions(current)
    need(old.keys() == new.keys(), "all original definitions remain in the independent entry")
    changed = sorted(name for name in old if old[name] != new[name])
    emitted, proof = rewrite.derive(raw, rows, changed)
    need(emitted == current and proof["whole_file_inverse_exact"], "entire source forward and inverse")
    return emitted, proof


def parameter_policy(raw, rewrite):
    before = '    command = functions["command"]\n'
    after = '''    domain_path = repository / "tools/current_runtime/successor_image16_v1/parameter_domain.py"
    domain_raw = bind(domain_path)
    domain = types.ModuleType("actual2831_parameter_source_domain")
    domain.__file__ = str(domain_path)
    sys.modules[domain.__name__] = domain
    exec(compile(domain_raw, str(domain_path), "exec", dont_inherit=True, optimize=0), domain.__dict__)
    for dependency in domain.source_paths():
        bind(dependency)
    canonical, actual_source_inverse = runtime.restore_canonical(source, bind)
    actual_parameter_routes = domain.prove(source, canonical, raw)
    command = functions["softmin_protocol_previous_command"]
    retained_header = b"fn softmin_protocol_previous_command("
    need(command.startswith(retained_header) and command.count(retained_header) == 1,
         "one complete retained dispatcher header, independently admitted by actual outer routes")
    command = b"fn command(" + command[len(retained_header):]
'''
    return adapt(raw, [
        ("complete actual125/127 routing before retained whole-policy body", before, after),
        ("outer and retained command subjects remain distinct",
         '        actual_command_sha256=sha(command), original_command_sha256=sha(restored),\n',
         '        actual_command_sha256=sha(functions["command"]), original_command_sha256=sha(restored),\n'
         '        normalized_retained_command_sha256=sha(command),\n'
         '        actual_retained_command_sha256=sha(functions["softmin_protocol_previous_command"]),\n'
         '        actual_parameter_route_source_proof=actual_parameter_routes,\n'
         '        actual_complete_source_inverse=actual_source_inverse,\n'),
        ("changed-opcode statement applies to its retained body only",
         '        only_changed_command_opcode=3, original_parameter_admission_opcodes=[125, 127],\n',
         '        only_changed_retained_command_opcode=3, original_parameter_admission_opcodes=[125, 127],\n'),
    ], rewrite)


def fe_owner(raw, rewrite, units=54):
    need(units == 54, "the complete actually admitted image16 object population")
    old = definition(raw, "prove_bodies")
    new = '''def prove_bodies(source, canonical, support, contract, tombstone, names):
    """Check all99 original subjects through the explicit actual source domains."""
    path = HERE.parent / 'successor_image16_v1/fe_domain.py'
    raw = path.read_bytes()
    module = types.ModuleType('original35_actual2831_complete_FE_domain')
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    result = module.prove_bodies(source, canonical, support, contract, tombstone, names)
    need(path.read_bytes() == raw, 'entire actual FE source-domain implementation unchanged')
    return result'''
    bind_before = '    result = prove_bodies(source, canonical, actual_support, contract, tombstone, names)\n'
    bind_after = '''    domain_path = HERE.parent / 'successor_image16_v1/fe_domain.py'
    domain_raw = rt.read(domain_path, bind=bind)
    domain = types.ModuleType('original35_actual2831_complete_FE_dependencies')
    domain.__file__ = str(domain_path)
    exec(compile(domain_raw, str(domain_path), 'exec', dont_inherit=True, optimize=0), domain.__dict__)
    for dependency in domain.source_paths():
        rt.read(dependency, bind=bind)
    result = prove_bodies(source, canonical, actual_support, contract, tombstone, names)
'''
    return adapt(raw, [
        ("all99 requested functions with explicit actual nine-body domains", old, new),
        ("all complete domain producers are bound before admission", bind_before, bind_after),
        ("actual complete54-unit build denominator",
         "and profile['units'] == len(built['units']) == 17",
         "and profile['units'] == len(built['units']) == 54"),
        ("actual complete object population description", "complete17-object build", "complete54-object build"),
        ("explicit actual support binding population", "functions=18, complete17_object_build_and_link_admitted=True)",
         "functions=18, complete_current_build_and_link_admitted=True, actual_object_count=54)"),
        ("separate historical FE equality from the new actual nine-body proof",
         "cold build's object/link chain.  Every selected aggregate body remains byte\nidentical to canonical800.  This is source/build admission only; the original\n",
         "cold build's object/link chain. The explicit domain reader preserves the full\nhistorical800 proof and separately proves every actual changed body. The original\n"),
    ], rewrite)
