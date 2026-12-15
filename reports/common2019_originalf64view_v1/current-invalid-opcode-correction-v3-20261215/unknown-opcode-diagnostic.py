import hashlib,json,sys,types,traceback,struct
from pathlib import Path
ROOT=Path('/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2')
BUILD=Path('/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native')
OUT=Path('/home/qian-qi/heptatorch-1b03-f64-evidence-v1/current-unknown-opcode-diagnostic-v1')
payload=json.load(sys.stdin);OUT.mkdir(exist_ok=False);(OUT/'probe.py').write_text(payload['code'])
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def module(p,name):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
 exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
R=module(ROOT/'tests/f64_view/run.py','unknown_opcode_original_runner')
inputs=R.Inputs();inputs.bind(OUT/'probe.py')
for name,pin in (('runtime.hepta','0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6'),('heptatorch','babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c'),('build.json','1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae')):inputs.bind(BUILD/name,pin)
wire=R.native.load_wire(ROOT,inputs.bind)
def compare(n):
 generator,rng=n.begin();rows=[]
 for dtype in (4,5,6):
  root=n.create(dtype,[1],b'\0'*(8 if dtype==4 else 2))
  view=R.native.view_packet(n.wire,root,dict(shape=[1],strides=[1],offset=0))
  status,records,_,_=n.issue(view);n.check('same legal prefix actually succeeds',status,0)
  n.check('one real typed view published',[r['opcode']for r in records],[111]);h=records[0]['value']
  n.check('view has distinct actual handle',h!=root,True);n.one(41,h)
  before=n.s.owner();maps=n.s.maps()
  packet=n.wire.packet([(111,root,n.wire.Payload(R.native.view_config(dict(shape=[1],strides=[1],offset=0))),80),(65535,root)])
  status,records,_,_=n.issue(packet)
  n.check('current unassigned opcode keeps original error4',status,4);n.check('failed suffix publishes nothing',records,[])
  n.check('entire actual Owner restored after allocated view and unknown suffix',n.s.owner(),before)
  n.check('entire actual mapping census restored',n.s.maps(),maps)
  old_status,old_records,_,_=n.issue(n.wire.packet([(125,root)]))
  n.check('125 now reaches a typed rejection instead of unknown-opcode4',old_status,7)
  n.check('old125 rejected response empty',old_records,[])
  rows.append(dict(dtype=dtype,legal_prefix_status=0,current_unknown_opcode=65535,actual_suffix_status=status,actual125_status=old_status,whole_Owner_rollback=True,whole_maps_rollback=True))
  n.one(41,root)
 n.end(generator,rng)
 return dict(rows=rows,all3_dtype_prefixes_actually_executed=True)
report=dict(status='FAIL',runtime_qualified=False,Torch_executed=False,native_executed=False,original_frozen_files_changed=False)
try:
 native=OUT/'native';native.mkdir();plan=('unknown-opcode',compare,(),{})
 live=R.execute_plan(BUILD,native,plan,wire,inputs,False);dump(OUT/'live.json',live)
 report['native_executed']=live['original_native_process_observed'];assert live['status']=='PASS',live.get('error')
 replay=R.execute_plan(BUILD,native,plan,wire,inputs,True);dump(OUT/'replay.json',replay)
 assert replay==live
 inputs.recheck();report.update(status='PASS_CURRENT_UNKNOWN_OPCODE_SEAM_DIAGNOSTIC',live=live,whole_record_replayed=True,inputs=inputs.records)
except BaseException as e:report['error']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:dump(OUT/'report.json',report)
print(json.dumps({k:v for k,v in report.items()if k!='inputs'},sort_keys=True),flush=True)
raise SystemExit(0 if report['status']=='PASS_CURRENT_UNKNOWN_OPCODE_SEAM_DIAGNOSTIC'else 1)
