"""Derive the original supervised65 control for the exact six-file source.

This generator only writes local preparation files. Actual source preparation
REPORT and HANDOFF bytes are mandatory; a predicted report is never accepted.
The produced H launch retains the original 600 seconds and 4 GiB authority.
"""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path

BASE = Path('/tmp/heptatorch-copy-original65-base')
MAT = Path('/tmp/heptatorch-copy-materialization-prepared-v2')
H = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
C = H + '/r54-smallint-copy-phase64-supervised65-controls-v1'
A = H + '/r54-smallint-copy-phase64-supervised65-actual-v1'
S = H + '/r54-smallint-copy-phase64-source-v2'


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def parse(raw):
    def unique(pairs):
        out = {}
        for key, value in pairs:
            assert key not in out
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=unique)


def gitsha(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


class Edits:
    def __init__(self, raw):
        self.before = raw
        self.raw = raw
        self.rows = []

    def change(self, label, before, after):
        if isinstance(before, str):
            before = before.encode()
        if isinstance(after, str):
            after = after.encode()
        assert before != after and self.raw.count(before) == 1, label
        offset = self.raw.index(before)
        new = self.raw[:offset] + after + self.raw[offset + len(before):]
        self.rows.append(dict(label=label, offset=offset,
                             before_utf8=before.decode(), after_utf8=after.decode(),
                             input=pin(self.raw), output=pin(new)))
        self.raw = new

    def inverse(self, schema):
        restored = self.raw
        for row in reversed(self.rows):
            before, after = row['before_utf8'].encode(), row['after_utf8'].encode()
            offset = row['offset']
            assert pin(restored) == row['output']
            assert restored[offset:offset + len(after)] == after
            restored = restored[:offset] + before + restored[offset + len(after):]
            assert pin(restored) == row['input']
        assert restored == self.before
        forward = self.before
        for row in self.rows:
            before, after = row['before_utf8'].encode(), row['after_utf8'].encode()
            assert pin(forward) == row['input'] and forward.count(before) == 1
            assert forward.index(before) == row['offset']
            forward = forward.replace(before, after, 1)
            assert pin(forward) == row['output']
        assert forward == self.raw
        return dict(schema=schema, before=dict(**pin(self.before), whole_utf8=self.before.decode()),
                    after=dict(**pin(self.raw), whole_utf8=self.raw.decode()),
                    edits=self.rows, whole_forward_equal=True, whole_inverse_equal=True)


def json_inverse(before, after):
    a, b = parse(before), parse(after)
    rows = []
    def walk(x, y, path):
        if isinstance(x, dict) and isinstance(y, dict) and x.keys() == y.keys():
            for key in sorted(x):
                walk(x[key], y[key], path + [key])
        elif x != y:
            rows.append(dict(path=path, before=x, after=y))
    walk(a, b, [])
    def apply(value, reverse=False):
        value = copy.deepcopy(value)
        for row in reversed(rows) if reverse else rows:
            old, new = (row['after'], row['before']) if reverse else (row['before'], row['after'])
            if not row['path']:
                assert value == old
                value = copy.deepcopy(new)
            else:
                node = value
                for key in row['path'][:-1]:
                    node = node[key]
                assert node[row['path'][-1]] == old
                node[row['path'][-1]] = copy.deepcopy(new)
        return value
    assert apply(a) == b and apply(b, True) == a
    return dict(before=dict(**pin(before), whole_utf8=before.decode()),
                after=dict(**pin(after), whole_utf8=after.decode()), edits=rows,
                whole_text_inverse=dict(offset=0, input=pin(before), output=pin(after)),
                whole_forward_equal=True, whole_inverse_equal=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--actual-report', type=Path, required=True)
    ap.add_argument('--actual-handoff', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    report_raw, handoff_raw = args.actual_report.read_bytes(), args.actual_handoff.read_bytes()
    actual, handoff = parse(report_raw), parse(handoff_raw)
    expected = parse((MAT / 'LOCAL_COMPLETE_PROOF.json').read_bytes())
    extras = {'materialization_resource', 'runtime_input_readback', 'all_outputs_whole_readback', 'output_rows'}
    assert set(actual) == set(expected) | extras
    assert {key: actual[key] for key in expected} == expected
    assert actual['materialization_resource'] == dict(cpu_seconds=15, alarm_seconds=30,
                                                      timeout_seconds=35, memory_max_bytes=268435456)
    assert actual['all_outputs_whole_readback'] is True
    expected_reads = [r['input'] for r in expected['ordered_whole_reads']] + expected['whole_input_rows']
    assert len(actual['runtime_input_readback']) == len(expected_reads) == 342
    versions = {}
    for expected_row, read_row in zip(expected_reads, actual['runtime_input_readback']):
        assert set(read_row) == {'input', 'result', 'version'} and read_row['input'] == expected_row
        assert read_row['result'] == {k: expected_row[k] for k in ('bytes', 'sha256')}
        version = read_row['version']
        assert set(version) == {'st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_ctime_ns'}
        assert all(type(v) is int and v >= 0 for v in version.values())
        assert version['st_size'] == expected_row['bytes']
        assert expected_row['path'] not in versions or versions[expected_row['path']] == version
        versions[expected_row['path']] = version
    assert len(versions) == 114
    expected_outputs = parse((MAT / 'EXPECTED_OUTPUTS.json').read_bytes())
    assert actual['output_rows'] == {n: dict(path=S + '/' + n, **p) for n, p in expected_outputs.items()}
    report_row = dict(path=S + '/REPORT.json', **pin(report_raw))
    handoff_row = dict(path=S + '/HANDOFF.json', **pin(handoff_raw))
    assert handoff == dict(schema='r54.copy-entry-phase64.complete110-materialization-handoff.v1',
                           status=expected['status'], report=report_row, source_index=expected['source_index'],
                           continuation=expected['unbound_continuation'], ready_for_SOURCE_execution=False,
                           full_SOURCE_admission=None, full3043_qualification=None)

    materializer = (MAT / 'MATERIALIZE_SOURCE110.py').read_bytes()
    packet = (MAT / 'PACKET.json').read_bytes()
    index = parse((MAT / 'expected/SOURCE_INDEX.json').read_bytes())
    old_q_raw = (BASE / 'REQUEST.ready.json').read_bytes()
    old_q = parse(old_q_raw)
    fixed = dict(candidate=S + '/candidate', source_index=expected['source_index'],
                 origin_index=expected['origin_index'], member_path_map=expected['member_path_map'],
                 composition_index=expected['composition_index'], complete_source_custody=expected['derivation'],
                 expected_source_counts={k: index[k] for k in ('functions', 'blocks', 'instructions', 'external_calls', 'unit_count')},
                 limits=index['limits'], source_preparation_report=report_row, source_preparation_handoff=handoff_row,
                 materializer=dict(path=C + '/MATERIALIZE_SOURCE110.py', **pin(materializer)),
                 materializer_packet=dict(path=C + '/MATERIALIZER_PACKET.json', **pin(packet)))
    binding_old = (BASE / 'SMALLINT_SOURCE_BINDING.py').read_bytes()
    binding = Edits(binding_old)
    replacements = [
        ('scope', 'the entire smallint source preparation', 'the entire copy-entry and phase64 source preparation'),
        ('actual-resources', 'cpu_seconds=60,alarm_seconds=90,timeout_seconds=95,memory_max_bytes=2147483648',
         'cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456'),
        ('all-actual-reads', 'len(expected_reads)==339,"all339 real preparation reads"',
         'len(expected_reads)==342,"all342 real preparation reads"'),
        ('all-actual-inputs', 'len(versions)==113,"all113 actual immutable inputs"',
         'len(versions)==114,"all114 actual immutable inputs"'),
        ('actual-count-result', 'input_files=113,ordered_reads=339,source_outputs=120',
         'input_files=114,ordered_reads=342,source_outputs=120'),
        ('complete-population', 'proof["changed_members"]==4 and proof["unchanged_members"]==106 and proof["whole_reads"]==226',
         'proof["changed_members"]==6 and proof["unchanged_members"]==104 and proof["whole_reads"]==228'),
        ('handoff-schema', 'schema="r54.smallint-classify.complete110-materialization-handoff.v1"',
         'schema="r54.copy-entry-phase64.complete110-materialization-handoff.v1"'),
        ('exact-two-body-relation', 'relation["actual_changed_functions"]==["rankn_typed_classify_common_tensor","rankn_typed_classify_layout"]and relation["all110_reverse_equal"]is True and relation["all106_unchanged"]is True',
         'relation["actual_changed_functions"]==["hardswish_inplace_phase64_r46_v1","rankn_to_copy_command"]and relation["all110_reverse_equal"]is True and relation["all104_unchanged"]is True'),
    ]
    for label, before, after in replacements:
        binding.change(label, before, after)
    fixed_before = binding.raw[binding.raw.index(b'FROZEN=parse('):]
    binding.change('full-fixed-current-endpoint', fixed_before,
                   b'FROZEN=parse(' + repr(json.dumps(fixed, sort_keys=True, separators=(',', ':'))).encode() + b')\n')

    original = (BASE / 'ORIGINAL_PAGE_CURSOR_SUPERVISED65.py').read_bytes()
    prior_controller = (BASE / 'SUPERVISED_ORIGINAL65.py').read_bytes()
    prior_inverse = parse((BASE / 'COMPLETE_CONTROLLER_INVERSE.json').read_bytes())
    controller = Edits(prior_controller)
    controller.change('scope', 'after the smallint classifier HIA change', 'after the copy-entry and phase64 HIA changes')
    controller.change('request-schema', 'r54.smallint-classify.complete110.supervised-original65-request.v1',
                      'r54.copy-entry-phase64.complete110.supervised-original65-request.v1')
    controller.change('inverse-schema', 'r54.smallint-classify.original65.whole-controller-inverse.v1',
                      'r54.copy-entry-phase64.original65.whole-controller-inverse.v1')
    controller.change('whole-source-binding-code', repr(pin(binding_old)), repr(pin(binding.raw)))
    controller.change('source-relation-output-schema', 'r54.smallint-classify.supervised65.complete-input-binding.v1',
                      'r54.copy-entry-phase64.supervised65.complete-input-binding.v1')
    controller.change('all-six-source-changes', 'all4_source_changes_and106_unchanged_checked=True',
                      'all6_source_changes_and104_unchanged_checked=True')
    controller.change('exact-current-counters', 'dict(functions=4470,blocks=44363,instructions=211358)',
                      'dict(functions=4470,blocks=44359,instructions=211317)')
    controller.change('exact-current-import-occurrences', 'q["expected_source_counts"]["external_calls"]==26480',
                      'q["expected_source_counts"]["external_calls"]==26477')
    controller.change('complete-build-counts', 'J["instructions"]==211358 and J["blocks"]==44363',
                      'J["instructions"]==211317 and J["blocks"]==44359')
    controller.change('actual-client-byte-difference', 'changed_client_files=0,unchanged_client_files=28',
                      'changed_client_files=2,unchanged_client_files=26')
    controller.change('report-schema', 'r54.smallint-classify.supervised-original65-build.v1',
                      'r54.copy-entry-phase64.supervised-original65-build.v1')
    full_edits = prior_inverse['edits'] + controller.rows
    transformed = original
    for row in full_edits:
        before, after = row['before_utf8'].encode(), row['after_utf8'].encode()
        assert pin(transformed) == row['input'] and transformed.count(before) == 1
        assert transformed.index(before) == row['offset']
        transformed = transformed.replace(before, after, 1)
        assert pin(transformed) == row['output']
    assert transformed == controller.raw
    for row in reversed(full_edits):
        before, after = row['before_utf8'].encode(), row['after_utf8'].encode()
        offset = row['offset']; assert transformed[offset:offset+len(after)] == after
        transformed = transformed[:offset] + before + transformed[offset+len(after):]
        assert pin(transformed) == row['input']
    assert transformed == original
    preserved = []
    for row in prior_inverse['preserved_blocks']:
        block = row['whole_utf8'].encode()
        assert original.count(block) == controller.raw.count(block) == 1 and pin(block) == row['identity']
        preserved.append(dict(row, current_offset=controller.raw.index(block)))
    cumulative = dict(prior_inverse, schema='r54.copy-entry-phase64.original65.whole-controller-inverse.v1',
                      after=pin(controller.raw), edits=full_edits, preserved_blocks=preserved,
                      source_binding_scope='Full current six-file/two-body/114-input/342-read actual source derivation; no prior native or SOURCE qualification.')
    controls = {'ORIGINAL_PAGE_CURSOR_SUPERVISED65.py': original,
                'SUPERVISED_ORIGINAL65.py': controller.raw,
                'SMALLINT_SOURCE_BINDING.py': binding.raw,
                'MATERIALIZE_SOURCE110.py': materializer, 'MATERIALIZER_PACKET.json': packet,
                'COMPLETE_CONTROLLER_INVERSE.json': enc(cumulative)}
    rows = {name: dict(path=C + '/' + name, **pin(raw)) for name, raw in controls.items()}
    q = dict(old_q, schema='r54.copy-entry-phase64.complete110.supervised-original65-request.v1',
             controller=rows['SUPERVISED_ORIGINAL65.py'], original_controller=rows['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'],
             controller_adaptation=rows['COMPLETE_CONTROLLER_INVERSE.json'], source_binding=rows['SMALLINT_SOURCE_BINDING.py'],
             output=A, **fixed)
    qraw = enc(q)
    old_launch_raw = (BASE / 'LAUNCH.ready.json').read_bytes()
    launch = dict(parse(old_launch_raw), args=['-I', '-S', '-B', q['controller']['path']], stdin=qraw.decode(),
                  idempotency_key='r54-smallint-copy-phase64-supervised-original65-v1')
    lraw = enc(launch)
    assert q['resource'] == old_q['resource'] == dict(timeout_seconds=600, memory_max_bytes=4294967296)
    assert {k:v for k,v in launch.items() if k not in ('args','stdin','idempotency_key')} == {
        k:v for k,v in parse(old_launch_raw).items() if k not in ('args','stdin','idempotency_key')}
    controls.update({'REQUEST.ready.json': qraw, 'LAUNCH.ready.json': lraw})
    rows = {name: dict(path=C + '/' + name, **pin(raw)) for name, raw in controls.items()}
    files = dict(controls)
    files.update({'SOURCE_BINDING_WHOLE_INVERSE.json': enc(binding.inverse('r54.copy-phase64.source-binding-whole-inverse.v1')),
                  'CONTROLLER_CURRENT_WHOLE_INVERSE.json': enc(controller.inverse('r54.copy-phase64.current-controller-whole-inverse.v1')),
                  'REQUEST_WHOLE_INVERSE.json': enc(json_inverse(old_q_raw, qraw)),
                  'LAUNCH_WHOLE_INVERSE.json': enc(json_inverse(old_launch_raw, lraw)),
                  'ACTUAL_SOURCE_REPORT.json': report_raw, 'ACTUAL_SOURCE_HANDOFF.json': handoff_raw})
    for name in ('SMALLINT_SOURCE_BINDING.py','SUPERVISED_ORIGINAL65.py','REQUEST.ready.json','LAUNCH.ready.json','COMPLETE_CONTROLLER_INVERSE.json'):
        files['before/' + name] = (BASE / name).read_bytes()
    files['COMPLETE_CONTROL_BUNDLE.json'] = enc(dict(schema='r54.copy-phase64.original65.exact-control-bundle.v1', root=C,
        files=[dict(name=name, **rows[name], git_blob=gitsha(raw), whole_utf8=raw.decode()) for name, raw in sorted(controls.items())]))
    for name, raw in files.items():
        if name.endswith('.py'):
            ast.parse(raw, filename=name); compile(raw,name,'exec')
        else:
            parse(raw)
    summary = dict(status='PREPARED_ACTUAL_CURRENT_SOURCE_ORIGINAL65_NO_BUILD_EXECUTION',
                   actual_source_report=report_row, actual_source_handoff=handoff_row,
                   actual_source_input_files=114, actual_source_input_reads=342, actual_source_output_files=123,
                   controls=rows, previous_controller_edits=len(prior_inverse['edits']),
                   controller_new_edits=len(controller.rows), controller_total_edits=len(full_edits),
                   source_binding_edits=len(binding.rows), preserved_original_blocks=[dict(name=x['name'],identity=x['identity']) for x in preserved],
                   resources=q['resource'], nice=launch['nice'], all14_limits=q['limits'], current_counts=fixed['expected_source_counts'],
                   compiler=q['compiler'], linker=q['linker'], source_admission=None, native=None, machine_stack=None)
    files['PREPARED_REPORT.json'] = enc(summary)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, raw in files.items():
        path=args.output/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    print(json.dumps(dict(status=summary['status'],files=len(files),launch=pin(lraw),controller=pin(controller.raw),
                          source_binding=pin(binding.raw),new_controller_edits=len(controller.rows),new_binding_edits=len(binding.rows)),sort_keys=True))


if __name__ == '__main__':
    main()
