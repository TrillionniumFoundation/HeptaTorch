import ast,gzip,hashlib,itertools,json,math,struct,sys,types
from pathlib import Path
R=Path('/tmp/heptatorch-typed-overlap-viewbounds216-native2960-c10d-v1')
O=Path('/tmp/heptatorch-native2960-full216-empty-original-owner-diagnostic-c10d-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
O.mkdir(exist_ok=False);program=sys.stdin.buffer.read();(O/'executed.py').write_bytes(program)
fixture=R/'source/fixture/viewbounds216.py';source=fixture.read_bytes()
assert pin(source)==dict(bytes=28083,sha256='0463d9115d9000b9ba7e4eac6a3b5d935a4c980daf622121d59a8cc6a7ead4a4')
m=types.ModuleType('readonly_original_observer');m.__file__=str(fixture);exec(compile(source,str(fixture),'exec'),m.__dict__)
inputs=m.input_records();m.source_predicates();expected=m.plan('full216')[15]['expected']
assert expected['id']=='d5-pair_collision-different_rank_empty-positive_integers'
ep=R/'full216/actual/case-0015/events.json';events_raw=ep.read_bytes()
assert pin(events_raw)==dict(bytes=9549,sha256='e383c320f5215af6dfa985f42ae5ca359d77fd5a8d2015ff6c89e5a95a14abd9')
events=json.loads(events_raw);last=events[-1]['owner'];assert last['label']=='observe-value'and last['case']==15
tokens=[r['value']for r in events if r.get('command_label')=='gradient-0-0'];assert tokens==[8606711818]
op=R/'full216/actual/owners'/str(last['sha256']+'.bin.gz');packed=op.read_bytes();owner=gzip.decompress(packed)
assert pin(owner)=={k:last[k]for k in('bytes','sha256')}
decoder=m.load(R/'source/fixture/source/owner_memory.py','readonly_original_owner_memory')
tree=ast.parse(source);native=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='native')
tensor=next(n for n in ast.walk(native)if isinstance(n,ast.FunctionDef)and n.name=='tensor')
namespace=dict(m.__dict__,decoder=decoder);exec(compile(ast.Module(body=[tensor],type_ignores=[]),str(fixture),'exec'),namespace)
actual=namespace['tensor'](decoder.Memory(owner),tokens[0]);wanted=expected['steps'][0]['leaf']
equal=dict(dtype=actual['descriptor_words'][72]==expected['dtype'],shape=actual['shape']==wanted['shape'],strides=actual['strides']==wanted['stride'],offset=actual['physical_offset']==wanted['storage_offset'],logical_words=actual['hex']==m.words_hex(wanted['words']),physical_words=actual['full_storage_hex']==m.words_hex(wanted['physical_words']),storage_bytes=len(bytes.fromhex(actual['full_storage_hex']))==wanted['storage_bytes'],version=actual['version']==wanted['version'])
assert m.input_records()==inputs and fixture.read_bytes()==source and ep.read_bytes()==events_raw and op.read_bytes()==packed
report=dict(status='COMPLETE_ORIGINAL_EMPTY_VIEW_GRADIENT_DIFFERENCE_DECODED',case=expected['id'],actual=actual,expected=wanted,all_fields_equal=equal,only_version_differs=all(v for k,v in equal.items()if k!='version')and not equal['version'],actual_version=actual['version'],expected_version=wanted['version'],all_expected_leaf_versions=[s['leaf']['version']for s in expected['steps']],owner=pin(owner),compressed_owner=pin(packed),events=pin(events_raw),fixture=pin(source),all_fixed_inputs=inputs,program=pin(program),all_original_inputs_unchanged=True,native_executed=False,Torch_executed=False,original_failed_native_rerun=False)
(O/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:report[k]for k in('status','case','all_fields_equal','only_version_differs','actual_version','expected_version','all_expected_leaf_versions','owner')},sort_keys=True),flush=True)
