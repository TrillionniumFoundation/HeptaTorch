"""Freeze exact source-only materialization with the original resource limits."""
import ast, hashlib, json, runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'numeric-recovery-v2/logical-not-source110-v1'
LOCAL_PARENT = Path('/tmp/heptatorch-copy112-logical-not-parent-v1')
LOCAL_NEW = Path('/tmp/heptatorch-copy112-logical-not-combined-v1')
H = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)


def main():
    original = (OLD / 'prepared/MATERIALIZE_LOGICAL_NOT_SOURCE110.py').read_bytes()
    need(pin(original) == {'bytes':48140, 'sha256':'0c1564f086d7ae6e52bd27eb606884459e4a03715d735944f093421c7b793b23'}, 'exact actual parent materializer')
    patch_raw = (HERE / 'prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes()
    prepared_raw = (HERE / 'prepared/COMPLETE110_RELATION.json').read_bytes()
    patch, prepared = json.loads(patch_raw), json.loads(prepared_raw)
    report_raw = (HERE / 'inputs/LOGICAL_NOT_REPORT.actual.json').read_bytes()
    report = json.loads(report_raw)
    old = json.loads((LOCAL_PARENT / 'SOURCE_INDEX.json').read_bytes())
    q = dict(schema='r54.copy112-autograd.complete110-materialization-request.v1', parent=H,
        output=H+'/r54-copy112-autograd-source110-v1', staging=H+'/r54-copy112-autograd-source110-v1.staging',
        source_index=report['source_index'], origin_index=report['origin_index'], member_map=report['member_path_map'],
        parent_materialization=dict(path=H+'/r54-logical-not-source110-v1/REPORT.json', **pin(report_raw)),
        parent_source_relation=report['derivation'], index_keys=sorted(old), limits=old['limits'],
        counts={k:old[k]for k in ('functions','blocks','instructions','unit_count','external_calls')},
        after_counts={k:prepared['candidate'][k]for k in ('functions','blocks','instructions')},
        after_external_calls=prepared['after_external_calls'], builder=prepared['original_builder'],
        patch=pin(patch_raw), prepared_relation=pin(prepared_raw), changed_members=sorted(patch['files']),
        source_file_edit_counts={n:len(e['edits'])for n,e in patch['files'].items()if 'edits'in e},
        before_member_bytes=sum(r['before']['bytes']for r in prepared['members']),
        after_member_bytes=sum(r['after']['bytes']for r in prepared['members']))
    packet = dict(request=q, patch_utf8=patch_raw.decode(), prepared_relation_utf8=prepared_raw.decode())
    packet_raw = enc(packet)
    need(len(packet_raw) <= 1048576, 'original one-MiB stdin bound')
    put(HERE/'prepared/REQUEST.json',enc(q)); put(HERE/'prepared/PACKET.json',packet_raw)
    source = original
    steps = []
    def edit(a,b):
        nonlocal source
        if isinstance(a,str): a=a.encode()
        if isinstance(b,str): b=b.encode()
        need(a!=b and source.count(a)==1,'one whole controller edit')
        at=source.index(a);before=source;source=source[:at]+b+source[at+len(a):]
        steps.append(dict(offset=at,before=a.decode(),after=b.decode(),whole_before=pin(before),whole_after=pin(source)))
    text = source.decode()
    body = text[text.index('def derive('):text.index('\nclass Reader:')]
    edit(body,(HERE/'COPY112_DERIVE.py').read_text())
    edit('r54.logical-not.complete110-materialization-handoff.v1','r54.copy112-autograd.complete110-materialization-handoff.v1')
    edit('source_members=110,changed_members=3,full_SOURCE_admission=None','source_members=110,changed_members=6,full_SOURCE_admission=None')
    line=next(x for x in source.decode().splitlines(keepends=True)if x.startswith('FROZEN='))
    edit(line,'FROZEN=json.loads('+repr(json.dumps(q,separators=(',',':'),sort_keys=True))+')\n')
    line=next(x for x in source.decode().splitlines(keepends=True)if x.startswith('PACKET_PIN='))
    edit(line,'PACKET_PIN='+repr(pin(packet_raw))+'\n')
    ns={'__name__':'copy112_materializer_local_derivation'}
    exec(compile(source,'MATERIALIZE_COPY112_SOURCE110.py','exec'),ns)
    mapping={}
    parent_root=Path(q['source_index']['path']).parent
    for key in ('source_index','origin_index','member_map','parent_materialization','parent_source_relation'):
        e=q[key];mapping[e['path']]=LOCAL_PARENT/Path(e['path']).relative_to(parent_root)
    for group,d,count in ns['GROUPS']:
        need(len(old[group])==count,'whole current actual index group')
        for n,e in old[group].items():mapping[e['path']]=LOCAL_PARENT/'candidate'/d/n
    reads=[]
    def read(e):
        b=mapping[e['path']].read_bytes();need(pin(b)=={k:e[k]for k in ('bytes','sha256')},'complete current fixed input')
        reads.append(e);return b
    files,proof=ns['derive'](read,packet)
    need(len(files)==121 and len(mapping)==115 and len(reads)==230,'exact original materialization input/output/read populations')
    for n,b in files.items():
        if n.startswith('candidate/'):
            need((LOCAL_NEW/n).read_bytes()==b,'complete independent candidate agreement')
        else:put(HERE/'prepared/expected'/n,b)
    outputs={n:pin(b)for n,b in sorted(files.items())}
    line=next(x for x in source.decode().splitlines(keepends=True)if x.startswith('EXPECTED_OUTPUTS='))
    edit(line,'EXPECTED_OUTPUTS=json.loads('+repr(json.dumps(outputs,separators=(',',':'),sort_keys=True))+')\n')
    ast.parse(source);compile(source,'MATERIALIZE_COPY112_SOURCE110.py','exec')
    inverse=dict(schema='r54.copy112-autograd.materializer-whole-inverse.v1',before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(source),whole_utf8=source.decode()),edits=steps)
    need(ns['inverse'](inverse,source)['edits']==6,'complete six controller inverse edits')
    helpers=['need','pin','unique','parse','ordinary','fsync_dir','ident','whole','inverse','encoded','row','relative','metadata_inverse','Reader','write','publish','closed_tree']
    def bodies(b):
        s=b.decode();return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    aa,bb=bodies(original),bodies(source)
    need(all(aa[n]==bb[n]for n in helpers),'all17 safety/read/publish helpers exact original source')
    put(HERE/'prepared/MATERIALIZE_COPY112_SOURCE110.py',source)
    put(HERE/'prepared/MATERIALIZER_WHOLE_INVERSE.json',enc(inverse))
    put(HERE/'prepared/LOCAL_DERIVATION.json',enc(dict(status='PASS_LOCAL_ALL110_ORIGINAL64_14_SOURCE_DERIVATION_ONLY',controller=pin(source),packet=pin(packet_raw),complete_output_rows=outputs,proof=proof,local_fixture_map={k:str(v)for k,v in mapping.items()},helpers_equal=helpers,H_operations=0,native_executed=False)))
    old_launch_raw=(OLD/'prepared/MATERIALIZATION_LAUNCH.json').read_bytes();old_launch=json.loads(old_launch_raw)
    need(old_launch['args'][:4]==['-I','-S','-B','-c']and old_launch['args'][4].encode()==original and old_launch['timeout_seconds']==35 and old_launch['memory_max_bytes']==268435456,'entire original launch and resource envelope')
    launch=dict(old_launch,args=old_launch['args'][:4]+[source.decode()],stdin=packet_raw.decode(),idempotency_key='r54-copy112-autograd-source110-materialization-v1')
    launch_raw=enc(launch)
    li=ns['metadata_inverse'](old_launch_raw,launch_raw)
    need({tuple(e['path'])for e in li['edits']}=={('args',),('stdin',),('idempotency_key',)},'only three complete launcher data changes')
    put(HERE/'prepared/MATERIALIZATION_LAUNCH.json',launch_raw);put(HERE/'prepared/LAUNCH_WHOLE_INVERSE.json',enc(li))
    contract=dict(schema='r54.copy112-autograd.source-only-producer.v1',controller=pin(source),packet=pin(packet_raw),launch=pin(launch_raw),source_index=proof['source_index'],origin_index=proof['origin_index'],member_map=proof['member_path_map'],continuation=proof['unbound_continuation'],input_population=115,source_population=110,payload_outputs=121,actual_outputs=124,changed_members=6,unchanged_members=104,changed_functions=7,unchanged_functions=4463,preserved_logical_not_functions=patch['preserved_logical_not_functions'],before_counts=q['counts'],after_counts=dict(q['after_counts'],external_calls=q['after_external_calls'],unit_count=64),original14_limits=q['limits'],materialization_budget=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=268435456,nice=19),native_image=None,original112_actual=None,full_SOURCE=None,qualification_inherited=False)
    put(HERE/'prepared/PRODUCER_CONTRACT.json',enc(contract))
    print(json.dumps(dict(status='PASS_LOCAL_COMPLETE_COPY112_SOURCE_PRODUCER',controller=pin(source),packet=pin(packet_raw),launch=pin(launch_raw),source_index=proof['source_index'],counts=q['after_counts'],imports=q['after_external_calls']),sort_keys=True),flush=True)


if __name__=='__main__':main()
