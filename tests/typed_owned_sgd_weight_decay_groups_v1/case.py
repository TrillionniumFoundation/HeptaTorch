from pathlib import Path
import importlib.util,struct,json,hashlib,gzip,sys

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('owned_smoke_wire',ROOT/'tests/typed_view_vjp_common_v1/original/wire/protocol.py')
w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
binary=Path(sys.argv[1]);output=Path(sys.argv[2]);output.mkdir(parents=True)
dtype=int(sys.argv[3]) if len(sys.argv)>3 else 5
count=int(sys.argv[4]) if len(sys.argv)>4 else 1
rank=int(sys.argv[5]) if len(sys.argv)>5 else 5
session=w.Session(binary,directory=output/'transport')
rows=[]
def q(values): return struct.pack('<'+'Q'*len(values),*values)
def call(label,commands,readonly=False,error=0):
 before=session.owner() if session.frames else None
 request=w.packet(commands);response=session.exchange(request);status,records=w.parse(response)
 after=session.owner();(output/(label+'.owner.gz')).write_bytes(gzip.compress(after['bytes'],mtime=0))
 row=dict(label=label,status=status,records=[dict(opcode=x['opcode'],value=x['value'],payload=x['payload'].hex()) for x in records],owner_unchanged=before is not None and before['bytes']==after['bytes'])
 rows.append(row);(output/'calls.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps({'label':label,'status':status,'owner_unchanged':row['owner_unchanged']}),flush=True)
 assert status==error,(label,status,error)
 if error: assert not records and before==after,(label,'exact complete Owner rollback')
 if readonly: assert row['owner_unchanged'],label
 return records
def raw_values(value):
 word=struct.pack('<e',value) if dtype==5 else struct.pack('<H',w.bits(value)>>16)
 return word*count
def geometry(): return q([dtype,rank,0,count,count,*([1]*(rank-1)),*([1]*rank)])
def create(label,value):
 raw=raw_values(value);geo=geometry()
 return call(label,[(147,1,1,w.Payload(geo),len(geo),w.Payload(raw),len(raw),0)])[0]['value']
reference=Path(sys.argv[6])
selected_native_sha=sys.argv[7]
assert hashlib.sha256(binary.read_bytes()).hexdigest()==selected_native_sha
reference_files=[reference/name for name in ("report.json","observations.json","installed-before.json","installed-after.json","capture-process.json","capture.stdout","capture.stderr")]
reference_pins={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in reference_files}
rr=json.loads((reference/"report.json").read_text())
assert rr["status"]=="PASS_ACTUAL_TORCH_GROUPED_DUPLICATE_REFERENCE" and rr["cases"]==6 and rr["actual_torch_executed"] and not rr["arithmetic_model_executed"]
assert rr["torch_version"]=="2.15.0+cpu" and rr["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and rr["cpu_capability"]=="AVX2"
assert rr["exact_official_wheel_and_installed_members_verified"] and rr["immutable_members_before_after_equal"] and rr["immutable_installed_members"]==12567
assert (reference/"installed-before.json").read_bytes()==(reference/"installed-after.json").read_bytes()
raw=(reference/"observations.json").read_bytes()
assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==rr["observations"]
capture=json.loads((reference/"capture-process.json").read_text())
reference_source=Path(__file__).with_name("reference.py").read_bytes()
assert capture["producer"]==dict(bytes=len(reference_source),sha256=hashlib.sha256(reference_source).hexdigest())
assert capture["started"] and capture["exit_code"]==0 and capture["stdout_EOF"] and capture["stderr_EOF"] and not capture["timed_out"]
for kind in ("stdout","stderr"):
 raw=(reference/("capture."+kind)).read_bytes()
 assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==capture[kind]
record,=[x for x in json.loads((reference/"observations.json").read_text()) if (x["dtype"],x["count"],x["rank"])==(dtype,count,rank)]
path=ROOT/"tests/typed_backward_branching_v1/run.py"
assert hashlib.sha256(path.read_bytes()).hexdigest()=="1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58"
spec=importlib.util.spec_from_file_location("wd_groups_complete_decoder",path)
decoder=importlib.util.module_from_spec(spec);spec.loader.exec_module(decoder)
_,obs,dependency_pins=decoder.dependencies(ROOT)
producer_paths=[Path(__file__).absolute(),path,ROOT/'tests/typed_backward_branching_v1/scenarios.py']+[Path(x['path']) for x in dependency_pins.values()]
producer_pins={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in producer_paths}
observations=[];mom=None

def audit(label):
 expected,=[x for x in record["events"] if x["label"]==label]
 named={"pa":pa,"pb":pb,"pn":pn,"va":va,"vb":vb,"seed":seed,**{"g"+str(i):g for i,g in enumerate(gradients)}}
 if mom is not None:named["momentum"]=mom
 commands=[]
 for name,token in named.items():
  op,query,read=(220,4,5) if name.startswith("g") else (147,2,3) if name in ("seed","momentum") else (211,2,3)
  commands.extend([(op,1,query,token,0,0,0,0),(op,1,read,token,0,0,0,0)])
 replies=call(label+"-complete-read",commands,readonly=True)
 memory=obs.Memory(session.owner()["bytes"])
 physical={name:decoder.decode(memory,token,True,obs) for name,token in named.items()}
 images={}
 for index,(name,value) in enumerate(physical.items()):
  n,v=value["descriptor"],value["image"]
  assert v["dtype"]==dtype
  images[name]=dict(raw16=v["logical_hex"],version=v["version"],shape=v["shape"],strides=v["strides"],
   offset=v["storage_offset_elements"],numel=v["numel"],storage_bytes=len(value["data"]),
   requires_grad=bool(n[4]),is_leaf=n[5]==0,is_view=bool(n[51]),has_base=bool(n[83]))
  query,read=replies[2*index:2*index+2]
  required=[1,dtype,rank,v["numel"],v["storage_offset_elements"],v["storage_elements"],n[27],n[28],v["version"],n[4],n[51],n[83],n[13],n[14],*v["shape"],*v["strides"]]
  assert query["payload"]==q(required) and read["payload"].hex()==v["logical_hex"]
  assert query["value"]==read["value"]==(1 if query["opcode"]==220 else named[name])
  strong=sum(x["descriptor"][27]==n[27] for x in physical.values())
  versions=sum(x["descriptor"][28]==n[28] for x in physical.values())
  assert value["storage"][5:8]==(strong,1,0) and value["version"][3]==versions
 actual=dict(parameters=[images[x] for x in ("pa","pb","pn")],gradients=[images["g"+str(i)] for i in range(2)],momentum=images.get("momentum"))
 wanted={k:expected[k] for k in actual}
 observations.append(dict(label=label,actual=actual,expected=wanted,equal=actual==wanted))
 (output/"audit-events.json").write_text(json.dumps(observations,indent=2)+"\n")
 assert actual==wanted,(label,"complete actual Torch images differ")
 assert memory.live_tensor_count()==len(named)
 assert memory.geometry_holds()=={x["descriptor"][13]:x["node"] for x in physical.values()}
 arena=obs.arena.inspect(memory)
 opt_holds=set() if opt is None else {memory.row(8,opt)[2]}
 holds={x["descriptor"][13] for x in physical.values()}|{x["hold_token"] for x in arena["descriptor_pages"]}|opt_holds
 storages={x["descriptor"][27] for x in physical.values()}|{memory.row(6,h)[2] for h in holds}
 wanted_tables={"1":set(named.values()),"2":storages,"3":{x["descriptor"][28] for x in physical.values()},"4":set(),"5":set(),"6":holds,"7":set(),"8":set() if opt is None else {opt}}
 tables=obs.arena.live_tables(memory)
 assert all(set(tables[k])==v for k,v in wanted_tables.items()),(label,"complete eight-table census")

try:
 call('init',[])
 pa=create('parameter-a',1.);pb=create('parameter-b',1.);pn=create('parameter-none',1.)
 call('requires-grad',[(202,1,1,p,0,0,0,0) for p in (pa,pb,pn)])
 defaults_words=[w.bits(.25),w.bits(1.),0,0,0,0]
 defaults=q(defaults_words)
 def group(tokens,overrides):
  vals=[0]*6
  for i,value in overrides.items(): vals[i]=value
  return [len(tokens),sum(1<<i for i in overrides),*vals,*tokens]
 ga=group([pa,pa],{3:w.bits(1.)})
 gn=group([pn],{3:0x7f7fffff})
 initial=q([2,*ga,*gn])
 for label,value in [('negative',0xbf800000),('infinite',0x7f800000),('nan',0x7fc00000),('upper-word',0x100000000)]:
  bad=list(defaults_words);bad[3]=value
  call('reject-default-'+label,[(71,3,w.Payload(q(bad)),w.Payload(initial),0,0,0,0)],error=7)
 for label,index,value in [('negative',3,0xbf800000),('infinite',3,0x7f800000),('nan',3,0x7fc00000),('upper-word',3,0x100000000),('dampening',2,w.bits(.25)),('nesterov',4,1),('boolean',5,2)]:
  bad=q([1,*group([pa],{index:value})])
  call('reject-group-'+label,[(71,3,w.Payload(defaults),w.Payload(bad),0,0,0,0)],error=7)
 opt=call('optimizer',[(71,3,w.Payload(defaults),w.Payload(initial),0,0,0,0)])[0]['value']
 call('all-none-step',[(72,opt)],readonly=True)
 bad_add=q(group([pb],{3:0xbf800000}))
 call('reject-add-group',[(79,opt,w.Payload(bad_add),0,0,0,0,0)],error=7)
 gb=group([pb],{1:0,3:w.bits(.5),5:1})
 call('add-group',[(79,opt,w.Payload(q(gb)),0,0,0,0,0)])
 expected_configs=[
  [w.bits(.25),w.bits(1.),0,w.bits(1.),0,0],
  [w.bits(.25),w.bits(1.),0,0x7f7fffff,0,0],
  [w.bits(.25),0,0,w.bits(.5),0,1]]
 for index,config in enumerate(expected_configs):
  row=call('group-inventory-'+str(index),[(74,opt,index,0,0,0,0,0)],readonly=True)[0]
  vals=list(struct.unpack('<'+'Q'*(len(row['payload'])//8),row['payload']))
  assert vals[:8]==[index,2 if index==0 else 1,*config]
 seed=create('seed',.25);geo=geometry()
 va=call('view-a',[(211,1,1,pa,w.Payload(geo),len(geo),0,0)])[0]['value']
 vb=call('view-b',[(211,1,1,pb,w.Payload(geo),len(geo),0,0)])[0]['value']
 call('backward-a',[(220,1,1,va,seed,1,0,0)])
 call('backward-b',[(220,1,1,vb,seed,1,0,0)])
 published=call('publish-gradients',[(220,1,2,p,0,0,0,0) for p in (pa,pb)])
 gradients=[row['value'] for row in published]
 grad_commands=[cmd for g in gradients for cmd in [(220,1,4,g,0,0,0,0),(220,1,5,g,0,0,0,0)]]
 snapshot=call('gradient-before',grad_commands,readonly=True)
 audit('bound')
 call('late-duplicate-step-rollback',[(72,opt),(229,1,99,pa,0,0,0,0)],error=7)
 call('duplicate-and-mixed-step',[(72,opt)])
 mom=call('publish-momentum',[(77,opt,0,0)])[0]['value']
 same=call('same-state-for-duplicate',[(77,opt,0,1)],readonly=True)[0]['value'];assert same==mom
 none=call('no-states-for-none-and-plain',[(77,opt,1,0),(77,opt,2,0)],readonly=True)
 assert all(row['value']==0 and not row['payload'] for row in none)
 audit('step-1')
 call('late-existing-duplicate-step-rollback',[(72,opt),(229,1,99,pa,0,0,0,0)],error=7)
 call('duplicate-and-mixed-second-step',[(72,opt)])
 audit('step-2')
 assert call('gradient-after',grad_commands,readonly=True)==snapshot
 call('clear',[(73,opt,1)])
 call('later-none-step',[(72,opt)],readonly=True)
 audit('later-none-step')
 call('drop',[(78,opt)]);opt=None
 call('retained-momentum',[(147,1,3,mom,0,0,0,0)],readonly=True)
 audit('retained-after-drop')
 release=[(220,1,6,g,0,0,0,0) for g in gradients]+[(147,1,5,p,0,0,0,0) for p in (mom,seed)]+[(211,1,4,p,0,0,0,0) for p in (va,vb,pa,pb,pn)]
 call('reclaim',release)
 spec=importlib.util.spec_from_file_location('wd_groups_observer',ROOT/'tests/typed_view_vjp_common_v1/original/observer.py')
 obs=importlib.util.module_from_spec(spec);spec.loader.exec_module(obs)
 spec=importlib.util.spec_from_file_location('wd_groups_arena',ROOT/'tests/typed_view_vjp_common_v1/original/arena.py')
 arena=importlib.util.module_from_spec(spec);spec.loader.exec_module(arena)
 census=arena.inspect(obs.Memory(session.owner()['bytes']),reclaimed=True)
 (output/'reclamation.json').write_text(json.dumps(census,indent=2)+'\n')
 report=dict(status='PASS_ACTUAL_REFERENCE_WEIGHT_DECAY_GROUPS_DUPLICATE_AND_REFUSALS',dtype=dtype,count=count,rank=rank,
  actual_torch_executed=False,actual_reference_compared=True,actual_torch_events_compared=len(observations),reference_files=reference_pins,producer_files=producer_pins,frames=session.frames,binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
  exact_owner_refusals=sum(row['status']!=0 for row in rows),all_eight_tables_reclaimed=True,
  duplicate_parameter_updates=4,plain_parameter_updates=2,none_parameter_updates=0,shared_lazy_momentum_version=4)
 for p,pin in reference_pins.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==pin
 assert hashlib.sha256(binary.read_bytes()).hexdigest()==selected_native_sha
 for p,pin in producer_pins.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==pin
 (output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
 print('GROUPS_COMPLETE_ACTUAL_REFERENCE',flush=True)
finally: session.finish()
