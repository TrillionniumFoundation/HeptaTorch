from pathlib import Path
import gzip,hashlib,importlib.util,json,os,stat,sys,traceback
raw=sys.stdin.buffer.read();C=json.loads(raw);os.umask(0o022)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
inputs={}
def read(path,w=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'whole ordinary file '+str(p))
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable file '+str(p))
 if w is not None:need(pin(b)==w,'entire fixed file '+str(p))
 if str(p) in inputs:need(inputs[str(p)]==pin(b),'repeated unchanged whole file')
 inputs[str(p)]=pin(b);return b
def save(path,v):
 with Path(path).open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def module(path,name,w):
 before=read(path,w);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);need(read(path)==before,'unchanged whole imported module');return m
need(sys.argv==['-c'] and sys.orig_argv[-1]==C['driver_code'],'whole frozen inspection code')
R=Path(C['root']);R.mkdir(exist_ok=False);(R/'request.json').write_bytes(raw);(R/'driver.py').write_text(C['driver_code'])
result=dict(schema='heptatorch.combined3397.binary96.complete-protocol-inspection.r148.v1',status='FAIL_RETAINED',native_executed=False,Torch_executed=False,numerical_qualification=False)
try:
 old=module(C['old_module'],'binary3397_whole_original_protocol_parser',C['old_module_pin'])
 admission=module(C['current_admission'],'binary3397_whole_actual_cold_admission',C['current_admission_pin'])
 admitted=admission.admit(C['paired'],C['execution_lock'],C['execution_lock_pin']['sha256'])
 need(admitted['source']==C['current']['pin'] and admitted['units_per_build']==29 and admitted['products_per_build']==94,'whole actual3397 shared admission')
 save(R/'complete-current-admission.json',admitted)
 sources={'current3368':dict(path=C['old_bridge']['new_sources']['current3368']['path'],pin=C['old_bridge']['new_sources']['current3368']['identity'],functions=3368),'current3397':C['current']}
 for label in ('qualified3353','training3395','training_fma3395'):sources[label]=C['parents'][label]
 tables={name:old.parsed(read(row['path'],row['pin']),row['functions']) for name,row in sources.items()}
 provenance=json.loads(read(C['provenance']['path'],C['provenance']['pin']))
 need(provenance['source']==C['current']['pin'] and len(provenance['functions'])==3397,'whole current source provenance')
 roots=set(C['old_bridge']['original_four_contract'])|{'ranknmmad3128_previous_gradient_get_public'}
 closure={};external={}
 for label,table in tables.items():closure[label],external[label]=old.closure(table,roots)
 need(all(v==['rng_next64','rng_unit64'] for v in external.values()),'complete original external support boundary')
 before,current=tables['current3368'],tables['current3397'];public={};aliases={}
 for name in C['old_bridge']['original_four_contract']:
  need(current[name]==before[name],'whole actual current public protocol unchanged '+name);public[name]=dict(previous=old.pin(before[name]),current=old.pin(current[name]))
 for public_name,alias in C['old_bridge']['complete_training_aliases'].items():
  need(current[alias]==before[alias],'whole original training alias unchanged '+alias);aliases[public_name]=dict(alias=alias,pin=old.pin(current[alias]))
 oc,cc=closure['current3368'],closure['current3397'];need(set(oc)<=set(cc),'no original protocol dependency removed')
 changed=sorted(n for n in oc if oc[n]!=cc[n]);added=sorted(set(cc)-set(oc));complete={}
 for name in changed+added:
  parent_equal=[label for label in ('qualified3353','training3395','training_fma3395') if name in tables[label] and tables[label][name]==current[name]]
  need(parent_equal,'every whole new dependency is retained from at least one entire admitted parent '+name)
  complete[name]=dict(current3397=current[name].decode(),current3368=before[name].decode() if name in before else None,complete_equal_parents=parent_equal,parents={label:tables[label][name].decode() for label in ('qualified3353','training3395','training_fma3395') if name in tables[label]})
 save(R/'complete-closure-pins.json',closure);save(R/'complete-protocol-changes.json',complete)
 need(all(pin(read(path))==w for path,w in list(inputs.items())),'all complete physical source inputs unchanged')
 result.update(status='PASS_COMPLETE_PROTOCOL_INSPECTION_ONLY',source=C['current']['pin'],native=admitted['native'],sources=sources,closure_counts={k:len(v) for k,v in closure.items()},external_symbols=external,whole_public_protocols=public,whole_training_aliases=aliases,changed_inherited_closure=changed,added_inherited_closure=added,complete_closure_pins=pin(read(R/'complete-closure-pins.json')),complete_protocol_changes=pin(read(R/'complete-protocol-changes.json')),complete_current_admission=pin(read(R/'complete-current-admission.json')),provenance=C['provenance'],inputs=dict(inputs),all_complete_inputs_unchanged=True,original_protocol_populations_and_corruption_controls_executed_here=False)
except BaseException:result['error']=traceback.format_exc()
save(R/'report.json',result)
if result['status']=='PASS_COMPLETE_PROTOCOL_INSPECTION_ONLY':
 files=[]
 for name in ('report.json','complete-closure-pins.json','complete-protocol-changes.json','complete-current-admission.json'):
  data=read(R/name);files.append(dict(name=name,path=str(R/name),pin=pin(data),text=data.decode()))
 payload=(json.dumps(files,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();packed=gzip.compress(payload,mtime=0);need(gzip.decompress(packed)==payload,'complete transport roundtrip');(R/'complete-readback.json.gz').write_bytes(packed)
 transport=dict(path=str(R/'complete-readback.json.gz'),gzip=pin(packed),payload=pin(payload));save(R/'transport.json',transport)
else:transport=None
print(json.dumps({k:result.get(k) for k in ('status','closure_counts','changed_inherited_closure','added_inherited_closure','error')}),flush=True)
print(json.dumps(dict(transport=transport)),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_PROTOCOL_INSPECTION_ONLY'))
