"""Freeze machine factory templates; actual65 and machine identities stay unbound."""
import ast,hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent;P=ROOT/'prepared-final';I=ROOT/'inputs'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
C=H+'/r54-smallint-machine-readback-controls-v1'
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,b):
 b=b if type(b)is bytes else enc(b);p=P/n
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b)
 return dict(name=n,**pin(b))
table=[('controller_template',P/'CURRENT_MACHINE_READBACK.unbound.py','MACHINE_TEMPLATE.unbound.py'),
       ('adaptation_template',P/'MACHINE_ADAPTATION.unbound.json','MACHINE_ADAPTATION.unbound.json'),
       ('direct_template',P/'MACHINE_DIRECT_INVERSE.unbound.json','WHOLE_TARGET_INVERSE.unbound.json'),
       ('legacy_controller',I/'ORIGINAL_MACHINE_READBACK.py','ORIGINAL_MACHINE_READBACK.py'),
       ('previous_controller',I/'CURRENT_MACHINE_READBACK.original.py','PREVIOUS_CURRENT_MACHINE_READBACK.py'),
       ('previous_readonly',I/'CURRENT_READONLY_MACHINE_BINDING.original.py','PREVIOUS_READONLY_MACHINE_BINDING.py'),
       ('previous_machine_request',I/'MACHINE_REQUEST.original.json','PREVIOUS_MACHINE_REQUEST.json'),
       ('previous_machine_launch',I/'MACHINE_LAUNCH.original.json','PREVIOUS_MACHINE_LAUNCH.json')]
assets={k:dict(path=C+'/'+n,**pin(p.read_bytes()))for k,p,n in table}
cold=json.loads((I/'COLD_REQUEST.ready.json').read_bytes())
assets['cold_request']=dict(path=H+'/r54-smallint-classify-supervised65-controls-v1/REQUEST.ready.json',**pin((I/'COLD_REQUEST.ready.json').read_bytes()))
assets['cold_launch']=dict(path=H+'/r54-smallint-classify-supervised65-controls-v1/LAUNCH.ready.json',**pin((I/'COLD_LAUNCH.ready.json').read_bytes()))
before=(ROOT/'MACHINE_BINDING_FACTORY.py').read_bytes();needle=b'FIXED_ASSETS = None\n';assert before.count(needle)==1
source=before.replace(needle,('FIXED_ASSETS = parse('+repr(json.dumps(assets,sort_keys=True,separators=(',',':')))+')\n').encode(),1)
ast.parse(source);namespace={'__name__':'machine_factory_prepared','__file__':C+'/MACHINE_BINDING_FACTORY.py'};exec(compile(source,namespace['__file__'],'exec'),namespace)
rows=[put('MACHINE_BINDING_FACTORY.py',source)]
packet=dict(schema='r54.smallint-classify.machine-binding-factory.request.v1',ready=False,actual_cold=None,assets=assets)
rows.append(put('FACTORY_REQUEST.unbound.json',packet))
bundle=[]
for key,path,name in table:bundle.append(dict(name=name,row=assets[key],whole_utf8=path.read_bytes().decode()))
bundle.append(dict(name='MACHINE_BINDING_FACTORY.py',row=dict(path=C+'/MACHINE_BINDING_FACTORY.py',**pin(source)),whole_utf8=source.decode()))
bundle.append(dict(name='FACTORY_REQUEST.unbound.json',row=dict(path=C+'/FACTORY_REQUEST.unbound.json',**pin(enc(packet))),whole_utf8=enc(packet).decode()))
rows.append(put('COMPLETE_PREPARED_CONTROL_BUNDLE.json',dict(schema='r54.smallint-classify.machine-prepared-control-bundle.v1',files=bundle,file_count=len(bundle),total_bytes=sum(x['row']['bytes']for x in bundle),actual65_bound=False,machine_executed=False)))
rows.append(put('INPUT_LOCATORS.json',dict(fixed_assets=assets,local_files={k:str(p)for k,p,n in table},cold_source_request=cold,actual_cold_expected_paths=dict(report=cold['output']+'/REPORT.json',build=cold['output']+'/cold/build.json',native=cold['output']+'/cold/heptatorch',product_readback=cold['output']+'/ORIGINAL65_PRODUCT_READBACK.json'),no_actual_native_or_ready_launch_created=True)))
print(json.dumps(dict(files=rows,asset_count=len(assets),ready=False),sort_keys=True))
