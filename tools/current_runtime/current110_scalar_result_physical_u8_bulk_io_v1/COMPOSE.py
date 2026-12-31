"""Compose disjoint frozen Scalar and bulk-I/O HIA changes; execute no native code."""
import hashlib,json,re,resource,runpy,signal,time
from pathlib import Path
R=Path(__file__).resolve().parent
A=Path('/tmp/heptatorch-scalar-runtime52999943024-capture-v1/artifact')
ROOTS={'baseline':A/'restored','scalar':A/'preparation/package','bulk':R/'v5-source/package'}
O=R/'composed-source'
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
started=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def need(v,m):
 if not v:raise ValueError(m)
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole output readback')
profiles={k:json.loads((p/'PROFILE.json').read_bytes())for k,p in ROOTS.items()}
files={}
for k,p in ROOTS.items():
 rows=profiles[k]['files'];need(len(rows)==110,'whole source population')
 files[k]={n:(p/n).read_bytes()for n in rows}
 for n,b in files[k].items():need(pin(b)==rows[n],'whole fixed source '+k+':'+n)
need(all(set(x)==set(files['baseline'])for x in files.values()),'same110 names')
F='source82/tools/current_runtime/source/'
builder=ROOTS['bulk']/'source82/tools/current_runtime/build.py'
ns=runpy.run_path(str(builder));parse=ns['parse_source']
need(ns['LIMITS']==profiles['bulk']['original14_limits']==profiles['scalar']['original14_limits']==profiles['baseline']['original14_limits'],'all14 exact original limits')
raw={k:v[F+'runtime.hepta']for k,v in files.items()};parsed={k:parse(v)for k,v in raw.items()};base=parsed['baseline']['definitions']
changes={}
for k in ('scalar','bulk'):
 current=parsed[k]['definitions'];need(base.keys()<=current.keys(),'no deleted original function')
 names=[n for n in base if base[n]!=current[n]]
 added=[n for n in current if n not in base]
 changes[k]=dict(changed=[dict(name=n,before_utf8=base[n].decode(),after_utf8=current[n].decode())for n in names],added=[dict(name=n,whole_utf8=current[n].decode())for n in added])
need(len(changes['scalar']['changed'])==3 and len(changes['scalar']['added'])==12 and len(changes['bulk']['changed'])==3 and not changes['bulk']['added'],'complete known function deltas')
need(not({x['name']for x in changes['scalar']['changed']}&{x['name']for x in changes['bulk']['changed']}),'disjoint changed functions')
def apply(b,delta):
 for row in delta['changed']:
  old,new=row['before_utf8'].encode(),row['after_utf8'].encode();need(b.count(old)==1,'one entire original function');b=b.replace(old,new,1)
 return b+b''.join(row['whole_utf8'].encode()for row in delta['added'])
for k in ('scalar','bulk'):need(apply(raw['baseline'],changes[k])==raw[k],'complete original '+k+' delta')
first=apply(raw['bulk'],changes['scalar']);second=apply(raw['scalar'],changes['bulk']);need(first==second,'both complete composition orders')
merged=dict(files['bulk']);selected=[]
for n,b in files['scalar'].items():
 if n in (F+'runtime.hepta',F+'manifest.json')or b==files['baseline'][n]:continue
 need(files['bulk'][n]==files['baseline'][n],'whole unit conflict: '+n);merged[n]=b;selected.append(n)
need(len(selected)==3 and all('/units/'in n for n in selected),'exact three disjoint Scalar units')
merged[F+'runtime.hepta']=first
manifest=json.loads(files['bulk'][F+'manifest.json']);manifest['name']='current110-scalar-result-physical-u8-bulk-io-v1'
counts=parse(first)
manifest['runtime']={**manifest['runtime'],'sha256':pin(first)['sha256'],**{k:counts[k]for k in ('functions','blocks','instructions')}}
for unit in manifest['units']:
 need(set(unit)=={'name','path','sha256'},'no inherited object identity')
 unit['sha256']=pin(merged[F+unit['path']])['sha256']
merged[F+'manifest.json']=enc(manifest)
need(len(merged)==110,'complete candidate files')
for n,b in merged.items():write(O/n,b)
watched=[]
def bind(path,expected=None):
 b=ns['read_file'](path,expected);watched.append(dict(path=path.relative_to(O).as_posix(),**pin(b)));return b
_,units,summary=ns['check_sources'](manifest,O/F,bind)
need(summary['functions']==4482 and summary['complete_core_bodies_matched']==4482 and summary['units_planned']==64,'complete same-limit source gate')
profile=dict(profiles['bulk']);profile.update(name=manifest['name'],files={n:pin(b)for n,b in merged.items()},source_counts={k:summary[k]for k in ('functions','blocks','instructions','units_planned')},source_origin_index=None,expected_native_sha256=None,runtime_qualified=False,full_pytorch_rewrite_complete=False)
write(O/'PROFILE.json',enc(profile))
for k,d in changes.items():write(R/(k.upper()+'_DELTA.json'),enc(d))
for name,b in merged.items():need((O/name).read_bytes()==b,'all final complete bytes')
reverse=first
for row in reversed(changes['scalar']['added']):
 suffix=row['whole_utf8'].encode();need(reverse.endswith(suffix),'complete appended inverse');reverse=reverse[:-len(suffix)]
for k in ('scalar','bulk'):
 for row in reversed(changes[k]['changed']):
  new,old=row['after_utf8'].encode(),row['before_utf8'].encode();need(reverse.count(new)==1,'one complete inverse body');reverse=reverse.replace(new,old,1)
need(reverse==raw['baseline'],'complete combined inverse')
unit_details=[dict(name=e['name'],bytes=len(b),functions=u['functions'],signatures=len(u['signatures']),blocks=u['blocks'],instructions=u['instructions'],external_call_instructions=sum(len(re.findall(rb'\{"function"\s*:\s*"'+re.escape(n.encode())+rb'"\}',body))for body in u['definitions'].values()for n in u['imports']))for e,b,u in units]
report=dict(schema='heptatorch.root.scalar-bulk-complete110-source-composition.v1',status='PASS_BOTH_COMPOSITION_ORDERS_COMPLETE_INVERSE_AND_ORIGINAL_SOURCE_GATE',parents={k:pin(v)for k,v in raw.items()},whole_composed_runtime=pin(first),profile=pin(enc(profile)),builder=pin(builder.read_bytes()),all14_limits=ns['LIMITS'],complete_source_summary=summary,complete_units=unit_details,source_files=110,source_bytes=sum(len(b)for b in merged.values()),changed_original_functions=6,added_functions=12,unchanged_original_functions=4464,disjoint_Scalar_units=selected,whole_bulk_Owner_retained=pin(merged[F+'units/owners.hepta']),all28_clients_unchanged=all(merged[n]==files['baseline'][n]for n in merged if n.startswith(('client14/','canonical-client14/'))),both_complete_orders_equal=True,complete_inverse_equal=True,watched=watched,elapsed_seconds=time.monotonic()-started,native_executed=False,model_executed=False,fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None,Scalar_runtime_qualification=None,full_pytorch_rewrite_complete=False)
write(R/'COMPOSITION_REPORT.json',enc(report))
print(json.dumps({k:report[k]for k in ('status','whole_composed_runtime','source_files','source_bytes','changed_original_functions','added_functions','both_complete_orders_equal','complete_inverse_equal','elapsed_seconds')}))
