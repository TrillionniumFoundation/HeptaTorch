import ast,hashlib,json
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-current-f64-sgd-nan-v1')
data=json.loads((ROOT/'derive3150-input.json').read_text())
oldreq=data['old_request'];oldpacket=json.loads(oldreq['stdin'])
oldcontroller=oldpacket['controller']['content'];controller=oldcontroller;edits=[]
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def ch(before,after,count=1):
 global controller
 need(controller.count(before)==count and after not in controller,'controller exact edit '+before)
 controller=controller.replace(before,after);edits.append(dict(before=before,after=after,count=count))
ch('ROOT=Path("/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/repository")','ROOT=Path("/tmp/HeptaTorch-current-f64-retained3150-paired-H-v1/repository")')
ch('OUT=Path("/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/paired-cold")','OUT=Path("/tmp/HeptaTorch-current-f64-retained3150-paired-H-v1/paired-cold")')
ch('PARENT=Path("/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/composed/aggregate.hepta")','PARENT=Path("/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/paired-cold/build/composed/aggregate.hepta")\nPARENT3146=Path("/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/composed/aggregate.hepta")')
ch('paths += [PARENT,PARENT3143','paths += [PARENT,PARENT3146,PARENT3143')
ch('"current_f64_sgd_nan3147_complete_resource"','"current_f64_retained3150_complete_resource"')
ch('heptatorch.current-f64-sgd-nan3147.','heptatorch.current-f64-retained3150.',2)
ch('tools/current_runtime/current_f64_sgd_nan_v1/build.py','tools/current_runtime/current_f64_retained_optimizer_v1/build.py')
ch('"--parent",str(PARENT),"--parent3143"','"--parent",str(PARENT),"--parent3146",str(PARENT3146),"--parent3143"')
ch('"PASS_CURRENT_F64_SGD_NAN3147_PAIRED_COLD_BUILD_ONLY" and build["functions"]==3147','"PASS_CURRENT_F64_RETAINED_OPTIMIZER3150_PAIRED_COLD_BUILD_ONLY" and build["functions"]==3150')
ch('dict(bytes=10297811,sha256="3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0")','dict(bytes=10302012,sha256="c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3")')
ch('functions=3147,source=build["source"]','functions=3150,source=build["source"]')
inv=controller
for e in reversed(edits):
 need(inv.count(e['after'])==e['count'],'controller inverse count');inv=inv.replace(e['after'],e['before'])
need(inv==oldcontroller,'whole original3147 controller inverse')
packet=dict(schema='heptatorch.current-f64-retained3150.frozen-complete-build-inputs.v1',
 source_repository='/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/repository',
 original_files=data['original_files'],new_files=data['new_files'],
 controller=dict(content=controller,**pin(controller.encode())))
raw=json.dumps(packet,sort_keys=True,separators=(',',':')).encode()
need(len(raw)<1<<20,'actual process packet below one MiB')
bootstrap=oldreq['args'][-1];be=[]
def bc(before,after,count=1):
 global bootstrap
 need(bootstrap.count(before)==count and after not in bootstrap,'bootstrap exact edit '+before)
 bootstrap=bootstrap.replace(before,after);be.append(dict(before=before,after=after,count=count))
bc('D=Path("/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1")','D=Path("/tmp/HeptaTorch-current-f64-retained3150-paired-H-v1")')
oldpin=pin(oldreq['stdin'].encode());newpin=pin(raw)
bc(json.dumps(oldpin,separators=(',',':')),json.dumps(newpin,separators=(',',':')))
bc('heptatorch.current-f64-sgd-nan3147.frozen-complete-build-inputs.v1','heptatorch.current-f64-retained3150.frozen-complete-build-inputs.v1')
bc('len(payload["original_files"])==199 and len(payload["new_files"])==21','len(payload["original_files"])==220 and len(payload["new_files"])==23')
bc('/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/repository','/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/repository')
bc('entry=R/"tools/current_runtime/current_f64_sgd_nan_v1"','entry=R/"tools/current_runtime/current_f64_retained_optimizer_v1"')
bc('complete whole original3146 wrapper recovered','complete whole original3147 wrapper recovered')
bc(json.dumps(pin(oldcontroller.encode()),separators=(',',':')),json.dumps(pin(controller.encode()),separators=(',',':')))
bc('parents={\n','parents={\n "/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/paired-cold/build/composed/aggregate.hepta":dict(bytes=10297811,sha256="3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0"),\n')
bc('and b"--parent3143" in run.stdout','and b"--parent3146" in run.stdout and b"--parent3143" in run.stdout')
bc('heptatorch.current-f64-sgd-nan3147.actual-input-admission.v1','heptatorch.current-f64-retained3150.actual-input-admission.v1')
inv=bootstrap
for e in reversed(be):
 need(inv.count(e['after'])==e['count'],'bootstrap inverse count');inv=inv.replace(e['after'],e['before'])
need(inv==oldreq['args'][-1],'whole bootstrap inverse')
ast.parse(controller);ast.parse(bootstrap)
request=dict(oldreq);request.update(args=['-I','-S','-B','-c',bootstrap],stdin=raw.decode(),idempotency_key='heptatorch-current-f64-retained3150-paired-H-v1-c10a6fbb')
out=ROOT/'retained3150-H';out.mkdir(exist_ok=False)
dump(out/'request.json',request);(out/'controller.py').write_text(controller);(out/'basis-controller3147.py').write_text(oldcontroller);(out/'bootstrap.py').write_text(bootstrap);(out/'basis-bootstrap3147.py').write_text(oldreq['args'][-1])
dump(out/'controller-inverse.json',dict(schema='heptatorch.current3150.complete-controller-inverse.v1',original=pin(oldcontroller.encode()),derived=pin(controller.encode()),edits=edits,whole_original_controller_inverse=True,original_resources_and_process_logic_unchanged=True))
dump(out/'bootstrap-inverse.json',dict(schema='heptatorch.current3150.complete-bootstrap-inverse.v1',original=pin(oldreq['args'][-1].encode()),derived=pin(bootstrap.encode()),edits=be,whole_original_bootstrap_inverse=True))
print(json.dumps(dict(packet=pin(raw),controller=pin(controller.encode()),bootstrap=pin(bootstrap.encode()),request_bytes=(out/'request.json').stat().st_size,controller_edits=len(edits),bootstrap_edits=len(be))))

