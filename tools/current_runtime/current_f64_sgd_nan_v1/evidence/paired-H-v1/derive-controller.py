import ast,hashlib,json
from pathlib import Path
OLD=Path('/tmp/HeptaTorch-current-f64-zero-grad-v1')
D=Path('/tmp/HeptaTorch-current-f64-sgd-nan-v1')
pin=lambda b:{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def dump(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
parent_packet=json.loads((OLD/'paired-input-packet.json').read_bytes())
candidate=json.loads((D/'candidate-pin.json').read_bytes())['source']
basis=(OLD/'controller.py').read_text();current=basis;edits=[]
need(pin(basis.encode())=={'bytes':6163,'sha256':'88bb6c6d4f13e78e2a1f6836900579b1e27a62d4b747527d95bd9b8945631405'},'whole3146 controller')
def change(before,after,count=1):
 global current
 need(current.count(before)==count and after not in current,'exact controller/bootstrap edit '+before)
 current=current.replace(before,after);edits.append(dict(before=before,after=after,count=count))
change('/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/repository','/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/repository')
change('/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold','/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/paired-cold')
change('PARENT=Path("/tmp/HeptaTorch-current-f64-clone3143-paired-H-v1/paired-cold/build/composed/aggregate.hepta")',
       'PARENT=Path("/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/composed/aggregate.hepta")\nPARENT3143=Path("/tmp/HeptaTorch-current-f64-clone3143-paired-H-v1/paired-cold/build/composed/aggregate.hepta")')
change('paths += [PARENT,PARENT3131,','paths += [PARENT,PARENT3143,PARENT3131,')
change('"current_f64_zero3146_complete_resource"','"current_f64_sgd_nan3147_complete_resource"')
change('heptatorch.current-f64-zero3146.','heptatorch.current-f64-sgd-nan3147.',2)
change('tools/current_runtime/current_f64_zero_grad_v1/build.py','tools/current_runtime/current_f64_sgd_nan_v1/build.py')
change('"--project",str(ROOT),"--parent",str(PARENT),"--parent3131"','"--project",str(ROOT),"--parent",str(PARENT),"--parent3143",str(PARENT3143),"--parent3131"')
change('"PASS_CURRENT_F64_ZERO3146_PAIRED_COLD_BUILD_ONLY" and build["functions"]==3146',
       '"PASS_CURRENT_F64_SGD_NAN3147_PAIRED_COLD_BUILD_ONLY" and build["functions"]==3147')
change('dict(bytes=10296955,sha256="f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824")',
       'dict(bytes='+str(candidate['bytes'])+',sha256="'+candidate['sha256']+'")')
change('functions=3146,source=build["source"]','functions=3147,source=build["source"]')
inverse=current
for e in reversed(edits):
 need(inverse.count(e['after'])==e['count'],'complete controller inverse cardinality')
 inverse=inverse.replace(e['after'],e['before'])
need(inverse==basis,'entire original3146 controller inverse')
controller=current
(D/'controller.py').write_text(controller);(D/'basis-controller3146.py').write_text(basis)
dump(D/'controller-inverse.json',{'schema':'heptatorch.current-f64-sgd-nan3147.whole-controller-inverse.v1','basis':pin(basis.encode()),'derived':pin(controller.encode()),'edits':edits,'complete_inverse':True})
new_files=json.loads((D/'build-source-files.json').read_bytes())
original_files=[{k:r[k] for k in ('path','bytes','sha256')} for r in parent_packet['original_files']+parent_packet['new_files']]
need(len(original_files)==len({r['path'] for r in original_files})==199,'whole199 previous source inputs')
payload={'schema':'heptatorch.current-f64-sgd-nan3147.frozen-complete-build-inputs.v1',
 'source_repository':'/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/repository',
 'original_files':original_files,'new_files':new_files,'controller':dict(content=controller,**pin(controller.encode()))}
payload_raw=json.dumps(payload,sort_keys=True,separators=(',',':')).encode();need(len(payload_raw)<1<<20,'whole bounded input packet')
(D/'paired-input-packet.json').write_bytes(payload_raw)
basis=(OLD/'bootstrap.py').read_text();current=basis;edits=[]
change('D=Path("/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1")','D=Path("/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1")')
change('{"bytes":200790,"sha256":"6fae455c339050a65722a6797d783b8289c0dbabee7dc6135796696e6eef0400"}',json.dumps(pin(payload_raw),separators=(',',':')))
change('"heptatorch.current-f64-zero3146.frozen-complete-build-inputs.v1" and len(payload["original_files"])==180 and len(payload["new_files"])==19',
       '"heptatorch.current-f64-sgd-nan3147.frozen-complete-build-inputs.v1" and len(payload["original_files"])==199 and len(payload["new_files"])=='+str(len(new_files)))
change('str(source)=="/tmp/HeptaTorch-current-f64-clone3143-paired-H-v1/repository"','str(source)=="/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/repository"')
change('entry=R/"tools/current_runtime/current_f64_zero_grad_v1"','entry=R/"tools/current_runtime/current_f64_sgd_nan_v1"')
change('"complete whole original3143 wrapper recovered"','"complete whole original3146 wrapper recovered"')
change('{"bytes":6163,"sha256":"88bb6c6d4f13e78e2a1f6836900579b1e27a62d4b747527d95bd9b8945631405"}',json.dumps(pin(controller.encode()),separators=(',',':')))
change('parents={\n','parents={\n "/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/composed/aggregate.hepta":dict(bytes=10296955,sha256="f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824"),\n')
change('and b"--parent3131" in run.stdout','and b"--parent3143" in run.stdout and b"--parent3131" in run.stdout')
change('schema="heptatorch.current-f64-zero3146.actual-input-admission.v1"','schema="heptatorch.current-f64-sgd-nan3147.actual-input-admission.v1"')
inverse=current
for e in reversed(edits):
 need(inverse.count(e['after'])==e['count'],'complete bootstrap inverse cardinality')
 inverse=inverse.replace(e['after'],e['before'])
need(inverse==basis,'entire original3146 bootstrap inverse')
(D/'bootstrap.py').write_text(current);(D/'basis-bootstrap3146.py').write_text(basis)
dump(D/'bootstrap-inverse.json',{'schema':'heptatorch.current-f64-sgd-nan3147.whole-bootstrap-inverse.v1','basis':pin(basis.encode()),'derived':pin(current.encode()),'edits':edits,'complete_inverse':True})
for name in ('bootstrap.py','controller.py'):ast.parse((D/name).read_bytes(),filename=name)
request={'host':'desktop','executable':'/usr/bin/python3','args':['-I','-S','-B','-c',current],
 'cwd':'/tmp','stdin':payload_raw.decode(),'idempotency_key':'heptatorch-current-f64-sgd-nan3147-paired-H-v1-3fa8d7224fb9223b',
 'cpu_quota_percent':100,'memory_max_bytes':2147483648,'nice':10,'timeout_seconds':900}
dump(D/'paired-request.json',request)
print(json.dumps({'files':len(new_files),'original':len(original_files),'packet':pin(payload_raw),
 'controller':pin(controller.encode()),'bootstrap':pin(current.encode()),'request':pin((D/'paired-request.json').read_bytes()),'candidate':candidate}))
