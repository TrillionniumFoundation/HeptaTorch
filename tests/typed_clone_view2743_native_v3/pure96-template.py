#!/usr/bin/env python3
"""Replay every normal directview96 predicate and all exact2743 raw transport without children."""
import ast,hashlib,json,sys
from pathlib import Path
ROOT=Path('__NATIVE_ROOT__')
HERE=Path(__file__).resolve().parent
OUTPUT=HERE.parent/'pure96-v1'
blocked=[]
def audit(event,args):
    if event=='subprocess.Popen' or event in ('os.system','os.exec') or event.startswith(('os.posix_spawn','os.spawn','os.fork')):
        blocked.append(event);raise RuntimeError('complete pure replay cannot start any child')
    if event=='import' and str(args[0]).split('.')[0]=='torch':raise RuntimeError('pure replay cannot import Torch')
sys.addaudithook(audit)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(value,rule):
    if not value:raise ValueError(rule)
path=ROOT/'source/run.py';raw=path.read_bytes()
original=json.loads((ROOT/'native96-v1/report.json').read_bytes())
need(original['status']=='PASS_TYPED_DIRECT_VIEW_CLONE2743_NORMAL96_NATIVE' and not original['failures'] and len(original['rows'])==len(original['sessions'])==96,'all96 exact2743 normal native successes')
need(original['source']=='f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6'
    and original['native']=='55765e6f65aea7623bdff022ef848e4a3283d74a64011cba8fad3b04b26a8706','whole exact current2743 source and ELF')
need(pin(raw)==original['sources'][str(path)],'entire actual native producer source')
sys.path.insert(0,str(ROOT/'source'))
edits=[
("old,transport,sources=binding.configure_transport()","old,transport,sources=PURE_CONFIGURE()"),
("output=HERE.parent/'native96-v1';output.mkdir(parents=True,exist_ok=False)","output=PURE_OUTPUT;output.mkdir(parents=True,exist_ok=False)"),
("run=old.Runner(profile.BINARY,directory,owner_cas=True)","run=PURE_REPLAY(ORIGINAL_NATIVE/directory.name,dict(native_sha256=profile.NATIVE))"),
("            run.finish()\n","            run.finish(ORIGINAL_REPORT['sessions'][index])\n"),
("exit_code=run.session.exit_code","exit_code=run.transport['exit_code']"),
("owner_storage=run.cas.report()","owner_storage=PURE_OWNER_STORAGE(run)"),
("schema='heptatorch.typed-directview2743.normal96-native.v1'","schema='heptatorch.typed-directview2743.normal96-pure.v1'"),
("'PASS_TYPED_DIRECT_VIEW_CLONE2743_NORMAL96_NATIVE' if len(rows)==96 and not failures else 'FAIL_TYPED_DIRECT_VIEW_CLONE2743_NORMAL96_NATIVE'",
 "'PASS_TYPED_DIRECT_VIEW_CLONE2743_NORMAL96_RAW_REPLAY' if len(rows)==96 and not failures else 'FAIL_TYPED_DIRECT_VIEW_CLONE2743_NORMAL96_RAW_REPLAY'"),
("native_executed=True,actual_torch_executed=False","native_executed=False,actual_torch_executed=False")
]
derived=raw.decode()
for before,after in edits:
    need(derived.count(before)==1 and after not in derived,'complete counted pure source adaptation')
    derived=derived.replace(before,after)
inverse=derived
for before,after in reversed(edits):
    need(inverse.count(after)==1,'complete pure adaptation inverse cardinality')
    inverse=inverse.replace(after,before)
need(inverse.encode()==raw,'all complete original numerical/publication/lifetime predicates recovered')
ast.parse(derived)
scope=dict(__name__='current2743_complete_directview96_pure_native_producer',__file__=str(path),PURE_OUTPUT=OUTPUT,
    ORIGINAL_NATIVE=ROOT/'native96-v1',ORIGINAL_REPORT=original)
exec(compile(derived,str(HERE/'derived-full-native-producer.py'),'exec'),scope)
binding=scope['binding'];configured=binding.configure_transport()
old,transport,sources=configured
replay=sys.modules['retained_boundaries_original_shared_replay']
need(replay.Replay.call.__globals__['s'] is old.s,'one complete original Payload and protocol binding')
scope['PURE_CONFIGURE']=lambda:configured
need(transport==original['original_transport_proof'],'every unchanged whole original transport derivation')
before=binding.inventory(ROOT);cold=scope['full_build']()
need(cold==json.loads((ROOT/'native96-v1/cold-products-before.json').read_bytes())==json.loads((ROOT/'native96-v1/cold-products-after.json').read_bytes()),'all current complete cold products equal native before and after')
def storage(run):
    owners={p.stem for p in (run.output/'owner-cas/owners').glob('*.json')}
    blocks={p.stem for p in (run.output/'owner-cas/blocks').glob('*.gz')}
    need(run.reader.used_owners==owners and run.reader.used_blocks==blocks,'every original Owner manifest and compressed block read')
    return dict(schema='heptatorch.whole-owner-cas.v1',block_bytes=65536,actual_observations=run.owners,
        cumulative_raw_bytes=run.logical_owner_bytes,stored_compressed_block_bytes=sum(binding.identity(p)['bytes'] for p in (run.output/'owner-cas/blocks').glob('*.gz')),
        unique_blocks=len(blocks),unique_owners=len(owners),full_raw_owner_bytes_retained=True)
scope['PURE_REPLAY']=replay.Replay;scope['PURE_OWNER_STORAGE']=storage
scope['main']()
current=json.loads((OUTPUT/'report.json').read_bytes())
for field in ('rows','sessions','failures','source','native','sources','actual_reference','original_transport_proof'):
    need(current[field]==original[field],'all complete original native '+field+' exactly reconstructed')
need(binding.inventory(ROOT)==before and scope['full_build']()==cold,'every original capture/source/cold input unchanged')
need(not blocked and not any(n=='torch' or n.startswith('torch.') for n in sys.modules),'no child/native/Torch execution')
proof=dict(original_source=pin(raw),derived_source=pin(derived.encode()),complete_original_source_inverse=True,
    edits=[dict(before=a,after=b,count=1) for a,b in edits],all_numeric_owner_and_public_lifetime_predicates_unchanged=True)
(HERE/'basis-complete-native-producer.py').write_bytes(raw)
(HERE/'derived-complete-pure-producer.py').write_text(derived)
(HERE/'whole-native-source-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
summary=dict(status='PASS_COMPLETE2743_TYPED_DIRECT_VIEW_CLONE96_RAW_REPLAY',cases=96,source=original['source'],native=original['native'],
    frames=sum(s['frames'] for s in original['sessions']),owners=sum(s['owner_observations'] for s in original['sessions']),
    complete_logical_owner_bytes=sum(s['owner_storage']['cumulative_raw_bytes'] for s in original['sessions']),
    complete_original_files=len(before),complete_original_bytes=sum(v['bytes'] for v in before.values()),original_files=before,
    source_inverse=proof,all_original_owners_and_blocks_consumed=True,complete_original_frame_EOF=True,
    all_original_normal_outcomes_identical=True,native_executed=False,Torch_executed=False,children_started=0,
    original_evidence_modified=False,original_desktop48_matrix_qualification_transferred=False)
(OUTPUT/'complete-readback.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:summary[k] for k in ('status','cases','frames','owners','complete_logical_owner_bytes','complete_original_files')},sort_keys=True))

