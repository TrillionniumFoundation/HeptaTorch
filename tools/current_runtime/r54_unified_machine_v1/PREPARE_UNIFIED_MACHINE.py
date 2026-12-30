"""Prepare a fresh complete64 machine recheck for genuine unified110 cold records.

This local preparer never launches a process or touches H. Template mode keeps
every actual-cold field unbound. Bound mode requires whole genuine report,
build, products and three original durable MCP responses. Four complete
original machine algorithms and all fourteen limits remain byte-identical.
"""
import argparse
import ast
import copy
import hashlib
import json
import types
from pathlib import Path

W = Path(__file__).resolve().parent
O = W / 'original'
C = W.parent / 'unified-acceptance-next-v1/prepared'
H = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
CONTROL = H + '/r54-unified-page-stack-machine-readback-controls-v1'
OUTPUT = H + '/r54-unified-page-stack-machine-readback-actual-v1'


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def need(value, message):
    if not value:
        raise AssertionError(message)


def helper():
    p = W.parent / 'machine-original/prepared/prepared-final/MACHINE_BINDING_FACTORY.py'
    raw = p.read_bytes()
    need(pin(raw) == dict(bytes=19499, sha256='f19588d1384eef9e3cfa4265aa85faacbd428237d05d611ccc8904da2ed3be81'),
         'whole unmodified original inverse helper')
    m = types.ModuleType('_unified_machine_original_inverse_helpers')
    m.__file__ = str(p)
    exec(compile(raw, str(p), 'exec'), m.__dict__)
    return m


def template():
    F = helper()
    before = (O / 'CURRENT_MACHINE_READBACK.py').read_bytes()
    original = (O / 'ORIGINAL_MACHINE_READBACK.py').read_bytes()
    adaptation = F.parse((O / 'MACHINE_ADAPTATION.json').read_bytes())
    need(pin(before) == dict(bytes=52010, sha256='82c85a25bb71f0a82764521dc1e710e521ddfc4a062dc09a7ea7722bc3b726bb'),
         'complete actual page-stack parent controller')
    need(len(adaptation['replacements']) == 78, 'all78 original machine adaptations')
    F.replay_adaptation(original, before, adaptation)
    cold_raw = (C / 'REQUEST.ready.json').read_bytes()
    cold_launch_raw = (C / 'LAUNCH.ready.json').read_bytes()
    cold = F.parse(cold_raw)
    cold_launch = F.parse(cold_launch_raw)
    need(pin(cold_raw) == dict(bytes=10787, sha256='da34a606ee0724252f101ad4786cdcdca158af1ce89e7d8dd42734fab8aea106')
         and cold_launch['stdin'].encode() == cold_raw,
         'entire reviewed genuine unified110 cold request and launch')
    need(cold['schema'] == 'r54.unified-page-stack.complete110.supervised-original65-request.v1'
         and cold['resource'] == dict(timeout_seconds=600, memory_max_bytes=4294967296),
         'new cold scope retains original resource limits')
    current = before
    steps = []

    def change(a, b, label):
        nonlocal current
        a = a.encode() if isinstance(a, str) else a
        b = b.encode() if isinstance(b, str) else b
        current, edit = F.replacement(current, a, b, label)
        steps.append(edit)

    def line(prefix, new, label):
        rows = [r for r in current.splitlines(keepends=True) if r.startswith(prefix.encode())]
        need(len(rows) == 1, 'one complete fixed line: ' + prefix)
        change(rows[0], new, label)

    change('Read all smallint complete110 source/object bytes and decode all64 machine frames.',
           'Read genuine unified110 source/object bytes and decode every original64 machine frame.',
           'explicit independent unified source and cold execution scope')
    line('CURRENT_NATIVE = ', 'CURRENT_NATIVE = None\n', 'fresh unified native remains unbound')
    line('SMALLINT_COLD_REQUEST = ',
         'SMALLINT_COLD_REQUEST = parse(' + repr(json.dumps(cold, separators=(',', ':'))) + ')\n',
         'whole actual unified110 cold request')
    line('SMALLINT_COLD_REQUEST_PIN = ', 'SMALLINT_COLD_REQUEST_PIN = ' + repr(pin(cold_raw)) + '\n',
         'complete frozen unified110 cold request identity')
    change('{"bytes": 20481, "sha256": "1971fbc54ae766746193185804252348595e5598c5c066f96250361e63b88148"}',
           repr(F.ident(cold['tool_authority_module'])), 'complete tool authority with independent prior-byte relation')
    change('CR["schema"] == "r54.page-stack.supervised-original65-build.v1"',
           'CR["schema"] == "r54.unified-page-stack.supervised-original65-build.v1"',
           'genuine unified65 actual report scope')
    change('"original65_child_argv_cwd_env_runtime_observed", "new_native_identity_observed"):',
           '"original65_child_argv_cwd_env_runtime_observed", "new_native_identity_observed",\n'
           '                "all82_physical_members_byte_identical", "unified_matching_client_changed_and109_unchanged",\n'
           '                "fresh64_objects_all_byte_equal", "whole_prior_native_byte_equal"):',
           'all original positive cold properties plus complete unified source and product properties')
    change("{'bytes': 13096, 'sha256': 'a81d8a097ac8ff2a813cc18872af33b68647640c5ae72887e26ac0bb3eb0dbf9'}",
           repr(F.ident(cold['controller'])), 'actual complete unified65 controller identity')
    change("'r54-page-stack-supervised-original65-v1'", repr(cold_launch['idempotency_key']),
           'exact new fresh cold launch identity')
    change('request["schema"] == "r54.page-stack.complete110.supervised-original65-request.v1"',
           'request["schema"] == "r54.unified-page-stack.complete110.supervised-original65-request.v1"',
           'entire actual unified request schema')
    change('len(adaptation["edits"]) == 26, "entire original supervised65 and twenty-six exact adaptations"',
           'len(adaptation["edits"]) == 36, "entire original supervised65 and thirty-six exact adaptations"',
           'retain26 prior and all10 complete unified controller edits')
    change('{"bytes": 10216, "sha256": "6eb55fa28e6784667bd40b35cf80b3c8a979a45829e1e23934a749d8a377fe2a"}',
           repr(F.ident(cold['source_binding'])), 'whole source verifier retains original10216 prefix and recomputes unified110')
    change('schema="r54.copy-entry-phase64.supervised65.complete-input-binding.v1"',
           'schema="r54.unified-page-stack.supervised65.complete-input-binding.v1"',
           'explicit current complete input-read relationship schema')
    change('"all239 whole inputs and592 ordered binding reads equal original65 actual bytes"',
           '"all366 whole inputs and1316 ordered binding reads equal original65 actual bytes"',
           'all old and new actual source read roles retained')
    change('len(prepared["watched_inputs"]) == 239 and len(prepared["ordered_readback"]) == 592',
           'len(prepared["watched_inputs"]) == 366 and len(prepared["ordered_readback"]) == 1316',
           'whole actual two-layer source population; no original input omitted')
    change('    source_inverse = {"complete_source_relation": expected_relation, "source_binding": request["source_binding"],\n',
           '    numeric_preparation = {"path": str(source_root / "COMPLETE_NUMERIC_PARENT_PREPARATION.json"),\n'
           '                           **pin(encode(prepared["numeric_parent_actual_preparation"]))}\n'
           '    need(CR["complete_numeric_parent_actual_preparation"] == numeric_preparation\n'
           '         and read(numeric_preparation) == encode(prepared["numeric_parent_actual_preparation"]),\n'
           '         "entire original numeric actual preparation remains independently present")\n'
           '    unified_relation = prepared["source_relation"]\n'
           '    need(unified_relation["all82_physical_inputs_byte_identical"] is True\n'
           '         and unified_relation["all14_canonical_clients_byte_identical"] is True\n'
           '         and unified_relation["other13_matching_clients_byte_identical"] is True\n'
           '         and unified_relation["new_matching_client_bytes"] == 199374\n'
           '         and unified_relation["numeric_parent_source_relation"]["current_summary"] == checked_summary\n'
           '         and len(unified_relation["complete110_relations"]) == 110,\n'
           '         "entire original numeric source and explicit one-file unified client relation")\n'
           '    source_inverse = {"complete_source_relation": expected_relation, "source_binding": request["source_binding"],\n',
           'independent full numeric parent actual record and complete unified relation')
    change('    page_stack_authority = verify_page_stack_authority(Q, CR, J, I)\n',
           '    source_inverse["complete_unified110_relation"] = {\n'
           '        "numeric_parent_actual_preparation": numeric_preparation,\n'
           '        "all115_unified_preparation_inputs_rechecked": True,\n'
           '        "all345_unified_preparation_reads_rechecked": True,\n'
           '        "all120_unified_derived_outputs_rechecked": True,\n'
           '        "all110_current_and_parent_bytes_checked": True,\n'
           '        "one_matching_client_changed_and109_unchanged": True,\n'
           '        "prior_SOURCE_or_native_qualification_inherited": False}\n'
           '    page_stack_authority = verify_page_stack_authority(Q, CR, J, I)\n',
           'publish all current source scope separately from retained numeric parent')
    start = 'def verify_h_cold(Q, CR, J, I, M):\n'
    new_helper = (W / 'UNIFIED_MACHINE_BYTE_RELATION.py').read_bytes()
    change(start, new_helper + start.encode(), 'complete new relation after real64 machine decoding')
    change('    raw = encode(proof)\n',
           '    proof["unified_fresh65_byte_relation"] = verify_unified_page_stack_bytes(\n'
           '        Q, CR, J, objects, link, image)\n'
           '    raw = encode(proof)\n',
           'whole previous objects and native byte comparison after unchanged original machine core')
    change('             original_source_semantic_admission_inherited=False, all14_limits_unchanged=True,\n',
           '             original_source_semantic_admission_inherited=False, all14_limits_unchanged=True,\n'
           '             unified_fresh65_byte_relation=proof["unified_fresh65_byte_relation"],\n',
           'whole recomputed current relationship retained in actual report')
    for old, new in [
        ('r54.page-stack.h-original65-all64-diagnostic-machine-readback.v1',
         'r54.unified-page-stack.h-original65-all64-diagnostic-machine-readback.v1'),
        ('r54.page-stack.h-original65-all64-diagnostic-machine-request.v1',
         'r54.unified-page-stack.h-original65-all64-diagnostic-machine-request.v1'),
        ('r54.page-stack.h-original65-complete64-decoded-machine-stack.v1',
         'r54.unified-page-stack.h-original65-complete64-decoded-machine-stack.v1')]:
        change(old, new, 'explicit ' + new)
    ast.parse(current)
    compile(current, 'UNIFIED_MACHINE_TEMPLATE.unbound.py', 'exec', dont_inherit=True, optimize=0)
    direct = F.source_inverse(before, current, steps, 'r54.unified-page-stack.machine-current-target-whole-inverse.v1')
    cumulative = copy.deepcopy(adaptation)
    cumulative['after'] = pin(current)
    cumulative['replacements'] += [{k: e[k] for k in ('before_utf8', 'after_utf8')} for e in steps]
    F.replay_adaptation(original, current, cumulative)
    return dict(original=original, before=before, template=current, direct=direct,
                adaptation=cumulative, cold=cold, cold_raw=cold_raw,
                cold_launch=cold_launch, cold_launch_raw=cold_launch_raw)


def write_files(output, files):
    path = Path(output)
    need(not path.exists(), 'fresh isolated local prepared output')
    path.mkdir(parents=True)
    for name, raw in files.items():
        p = path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open('xb') as f:
            f.write(raw)
        need(p.read_bytes() == raw, 'whole prepared output ' + name)


def write_template(output):
    data = template()
    files = {'MACHINE_TEMPLATE.unbound.py': data['template'],
             'MACHINE_ADAPTATION.unbound.json': enc(data['adaptation']),
             'WHOLE_TARGET_INVERSE.unbound.json': enc(data['direct']),
             'ORIGINAL_MACHINE_READBACK.py': data['original'],
             'PREVIOUS_MACHINE_READBACK.py': data['before'],
             'CURRENT_COLD_REQUEST.json': data['cold_raw'],
             'CURRENT_COLD_LAUNCH.json': data['cold_launch_raw']}
    report = dict(schema='r54.unified-page-stack.machine-template.prepared.v1',
                  status='PREPARED_UNBOUND_NO_NATIVE_INHERITANCE',
                  original=pin(data['original']), previous=pin(data['before']),
                  new_machine=pin(data['template']), direct_edits=len(data['direct']['edits']),
                  cumulative_edits=len(data['adaptation']['replacements']),
                  four_original_blocks_unchanged=True, limits=data['cold']['limits'],
                  current_source_index=data['cold']['source_index'],
                  native=None, actual65=None, machine_execution=None,
                  SOURCE_qualification=None, original32_qualification=None,
                  full3043_qualification=None, outputs={n: pin(b) for n, b in files.items()})
    files['TEMPLATE_REPORT.json'] = enc(report)
    write_files(output, files)
    return report


def prepare_bound(output, actual_directory):
    F = helper()
    data = template()
    cold = data['cold']
    A = Path(actual_directory)
    actual = F.parse((A / 'ACTUAL_BINDINGS.json').read_bytes())
    need(set(actual) == {'job_id', 'report', 'build', 'product_readback', 'start', 'status', 'streams'}
         and type(actual['job_id']) is str and actual['job_id'], 'exact genuine unified65 record contract')
    names = {'report': 'REPORT.json', 'build': 'build.json', 'product_readback': 'ORIGINAL65_PRODUCT_READBACK.json',
             'start': 'START.raw.json', 'status': 'STATUS.raw.json', 'streams': 'STREAMS.raw.json'}
    observed = {}
    for key, name in names.items():
        F.exact_row(actual[key])
        raw = (A / name).read_bytes()
        need(pin(raw) == F.ident(actual[key]), 'entire actual unified65 original: ' + key)
        observed[key] = raw
    for key, suffix in [('report', '/REPORT.json'), ('build', '/cold/build.json'),
                        ('product_readback', '/ORIGINAL65_PRODUCT_READBACK.json')]:
        F.exact_row(actual[key], cold['output'] + suffix)
    cr, build, product = (F.parse(observed[k]) for k in ('report', 'build', 'product_readback'))
    need(cr.get('schema') == 'r54.unified-page-stack.supervised-original65-build.v1'
         and cr.get('status') == 'PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD' and cr.get('error') is None,
         'genuine new unified65 must pass; prior numeric65 cannot bind this request')
    native = cr.get('native')
    F.exact_row(native, cold['output'] + '/cold/heptatorch')
    need(build['status'] == 'PASS_NATIVE_BUILD_ONLY' and build['objects_reused'] is False
         and build['all_inputs_unchanged'] is True and len(build['units']) == 64
         and len(build['processes']) == 65 and len(build['inputs']) == 70,
         'all new original65 build metadata and input population')
    need(cr['native'] == product['native']
         and F.ident(native) == dict(bytes=build['native_bytes'], sha256=build['native_sha256'])
         == F.ident(cold['previous_page_stack']['native'])
         and build['limits'] == cold['limits'] and cr['source_index'] == cold['source_index']
         and cr['build'] == actual['build'] and cr['product_readback'] == actual['product_readback'],
         'whole observed new source/build/native tuple and explicitly expected prior bytes')
    current, native_edit = F.replacement(data['template'], b'CURRENT_NATIVE = None\n',
                                        ('CURRENT_NATIVE = ' + repr(native) + '\n').encode(),
                                        'genuine fresh unified65 native observed, never inherited')
    ast.parse(current)
    direct = F.source_inverse(data['before'], current, data['direct']['edits'] + [native_edit],
                              'r54.unified-page-stack.machine-current-target-whole-inverse.v1')
    adaptation = copy.deepcopy(data['adaptation'])
    adaptation['after'] = pin(current)
    adaptation['replacements'].append({k: native_edit[k] for k in ('before_utf8', 'after_utf8')})
    F.replay_adaptation(data['original'], current, adaptation)
    files, rows = {}, {}

    def add(name, raw):
        need(name not in files, 'unique prepared member')
        files[name] = raw
        rows[name] = dict(path=CONTROL + '/' + name, **pin(raw))
        return rows[name]

    original_row = add('ORIGINAL_MACHINE_READBACK.py', data['original'])
    current_row = add('CURRENT_MACHINE_READBACK.py', current)
    adaptation_row = add('MACHINE_ADAPTATION.json', enc(adaptation))
    add('WHOLE_TARGET_INVERSE.json', enc(direct))
    receipts = {k: add('SUPERVISED65_' + k.upper() + '.raw.json', observed[k])
                for k in ('start', 'status', 'streams')}
    old_request = (O / 'REQUEST.ready.json').read_bytes()
    q = F.parse(old_request)
    q.update(schema='r54.unified-page-stack.h-original65-all64-diagnostic-machine-request.v1',
             ready=True, source_index=cold['source_index'], composition=cold['composition_index'],
             expected_source_counts=cold['expected_source_counts'], native=native,
             compiler=cold['compiler'], linker=cold['linker'], limits=cold['limits'],
             build=actual['build'], cold_report=actual['report'], product_readback=actual['product_readback'],
             cold_request=dict(path=str(Path(cold['controller']['path']).parent / 'REQUEST.ready.json'),
                               **pin(data['cold_raw'])), original_readback_controller=original_row,
             readback_controller=current_row, controller_adaptation=adaptation_row, output=OUTPUT,
             cold_execution=dict(controller=cold['controller'],
                 launch=dict(path=str(Path(cold['controller']['path']).parent / 'LAUNCH.ready.json'),
                             **pin(data['cold_launch_raw'])), job_id=actual['job_id'], **receipts))
    need(q['execution'] == dict(cwd=H, environment=dict(LC_ALL='C', PATH=''), wall_limit_seconds=600)
         and q['full_SOURCE_admission'] is None and q['numerical_qualification'] is None,
         'all original readback resources and qualification boundaries')
    known = {q['cold_request']['path']: data['cold_raw'],
             q['cold_execution']['launch']['path']: data['cold_launch_raw'],
             cold['controller']['path']: (C / 'SUPERVISED_ORIGINAL65.py').read_bytes(),
             actual['product_readback']['path']: observed['product_readback']}
    for name, raw in files.items():
        known[rows[name]['path']] = raw
    index_raw = (O / 'UNIFIED_SOURCE_INDEX.actual.json').read_bytes()
    need(pin(index_raw) == F.ident(cold['source_index']), 'whole actual current source index')
    index = F.parse(index_raw)
    known[cold['source_index']['path']] = index_raw
    builder_raw = (O / 'SOURCE_ORIGINAL_BUILDER.py').read_bytes()
    known[index['source82']['tools/current_runtime/build.py']['path']] = builder_raw
    reads = []

    def read(row):
        need(row['path'] in known, 'actual metadata prefix uses only complete held originals')
        raw = known[row['path']]
        need(pin(raw) == F.ident(row), 'whole original metadata input')
        reads.append(dict(input=row, result=pin(raw)))
        return raw

    prefix = current[:current.index(b'need(sys.flags.isolated and sys.flags.no_site')]
    ns = {'__name__': '_genuine_unified65_metadata_only', '__file__': current_row['path']}
    exec(compile(prefix, current_row['path'], 'exec'), ns)
    ns['read'] = read
    M = ns['module']('_unchanged_original_builder_metadata',
                     index['source82']['tools/current_runtime/build.py'], cold['builder'])
    start = prefix.index(b'def verify_h_cold(Q, CR, J, I, M):\n')
    stop = prefix.index(b'    adaptation = parse(read(request["controller_adaptation"]))\n', start)
    cut = prefix[start:stop] + (
        b'    return {"job_id": job_id, "all65_metadata_pairs": len(children), '
        b'"complete_stdout": pin(complete_streams["stdout"]), '
        b'"complete_stderr": pin(complete_streams["stderr"])}\n')
    exec(compile(cut, current_row['path'] + '#complete-actual-metadata-prefix', 'exec'), ns)
    fact = ns['verify_h_cold'](q, cr, build, index, M)
    need(fact['all65_metadata_pairs'] == 65, 'all actual65 pairs and raw H terminal/streams checked')
    add('REQUEST.ready.json', enc(q))
    add('REQUEST_WHOLE_INVERSE.json', enc(F.metadata_inverse(
        old_request, enc(q), 'r54.unified-page-stack.machine-request.whole-inverse.v1')))
    launch_before = (O / 'LAUNCH.ready.json').read_bytes()
    launch = F.parse(launch_before)
    need(launch['timeout_seconds'] == 600 and launch['memory_max_bytes'] == 4294967296
         and launch['nice'] == 19 and launch['args'][:4] == ['-I', '-S', '-B', '-c']
         and launch['env'] == {} and 'cpu_quota_percent' not in launch,
         'all original machine launch resources')
    launch.update(stdin=enc(q).decode(), idempotency_key='r54-unified-page-stack-original64-machine-readback-v1')
    launch['args'][-1] = current.decode()
    add('LAUNCH.ready.json', enc(launch))
    add('LAUNCH_WHOLE_INVERSE.json', enc(F.metadata_inverse(
        launch_before, enc(launch), 'r54.unified-page-stack.machine-launch.whole-inverse.v1')))
    report = dict(schema='r54.unified-page-stack.machine.prepared.v1',
                  status='PREPARED_GENUINE_COLD_BOUND_MACHINE_NOT_EXECUTED',
                  original_machine=pin(data['original']), previous_machine=pin(data['before']),
                  current_machine=pin(current), actual_cold_report=actual['report'],
                  actual65_metadata_fact=fact, complete_metadata_prefix_reads=reads,
                  current_target_edits=len(direct['edits']),
                  cumulative_original_machine_edits=len(adaptation['replacements']),
                  four_original_computational_blocks_unchanged=True,
                  whole_cold_record_replay_pending=True, all14_limits=cold['limits'],
                  current_source=cold['source_index'], actual_native=native,
                  source_index=cold['source_index'], native=native,
                  full_SOURCE_admission=None, original32_qualification=None,
                  full3043_qualification=None, machine_execution=None,
                  native_execution=None, full_SOURCE=None,
                  outputs={n: pin(b) for n, b in files.items()})
    files['PREPARATION.json'] = enc(report)
    write_files(output, files)
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', required=True)
    p.add_argument('--actual-directory')
    args = p.parse_args()
    result = prepare_bound(args.output, args.actual_directory) if args.actual_directory else write_template(args.output)
    print(json.dumps({k: v for k, v in result.items() if k != 'outputs'}, sort_keys=True))
