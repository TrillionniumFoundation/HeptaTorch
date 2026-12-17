from pathlib import Path
import hashlib,json,stat,os
os.umask(0o022)
R=Path('/data/heptatorch-r128-complete-component-overlap-audit-v1')
specs=json.loads("{\"formal3216\":[\"/data/heptatorch-root-shared-profiles-r126-v1/avx2_ha3216-v2/aggregate.hepta\",10611564,\"8cbdcc8d759421c2fbcda323c527674aa37f6b98c68bf7b329975b1d65394fb2\",3216],\"base3227\":[\"/data/heptatorch-root-shared-profiles-r126-v1/r126-avx2_ha3227-paired-v1/composed/aggregate.hepta\",10640117,\"629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39\",3227],\"shared3236\":[\"/data/heptatorch-root-rankn-shared3236-r128-v2/composed/aggregate.hepta\",10659424,\"5c27228d380057008f0a40e9202bbb089b6dc1953c772a6de351b6332e3e40cf\",3236],\"detach3232\":[\"/data/heptatorch-rankn-detach-r128-v1/component3232-v1/composed/aggregate.hepta\",10648133,\"24e809918852cf2a3374bf31710e521aff52c25a77848782bfd782a729535111\",3232],\"native3268\":[\"/data/heptatorch-native-gap-r5-double3268-r126-v1/source3268/aggregate.hepta\",10759185,\"727df5263050ec299956620eca9e93886770858b26c3e236bd3c91cbffad65f4\",3268]}")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 b=p.read_bytes();z=p.lstat()
 assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 assert len(b)==a.st_size;return b
def parse(b):
 header=[];items={};name=None;current=[]
 for line in b.splitlines(keepends=True):
  if line.startswith(b'fn '):
   if name is not None:items[name]=b''.join(current)
   name=line.split(b'(',1)[0][3:].decode();assert name not in items;current=[line]
  elif name is None:header.append(line)
  else:current.append(line)
 assert name is not None;items[name]=b''.join(current);h=b''.join(header)
 assert h+b''.join(items.values())==b
 return h,items
def calls(b):
 found=[]
 for line in b.decode().splitlines():
  if '= call(' not in line:continue
  at=line.find(' {');assert at>=0;attrs=json.loads(line[at+1:]);assert set(attrs)=={'function'};found.append(attrs['function'])
 return sorted(set(found))
raws={};maps={};sources={}
for key,(path,size,digest,count) in specs.items():
 b=read(path);assert pin(b)==dict(bytes=size,sha256=digest),(key,pin(b))
 h,fs=parse(b);assert len(fs)==count
 raws[key]=b;maps[key]=fs;sources[key]=dict(path=path,**pin(b),functions=len(fs),header=pin(h),whole_parse_inverse=True)
def delta(parent,candidate):
 p=maps[parent];c=maps[candidate];added=[n for n in c if n not in p];changed=[n for n in p if n in c and p[n]!=c[n]];removed=[n for n in p if n not in c];assert not removed
 unchanged=[n for n in p if n in c and p[n]==c[n]]
 return dict(parent=parent,candidate=candidate,added=added,changed=changed,removed=removed,unchanged_count=len(unchanged),functions={n:dict(current=pin(c[n]),original=pin(p[n]) if n in p else None) for n in [*changed,*added]})
comparisons={name:delta(a,b) for name,a,b in [('3227_vs3216','formal3216','base3227'),('3236_vs3227','base3227','shared3236'),('3232_vs3227','base3227','detach3232'),('3268_vs3216','formal3216','native3268')]}
assert len(comparisons['3227_vs3216']['added'])==11 and set(comparisons['3227_vs3216']['changed'])=={'partial_command','u1524_rankn_fill_lookup','u1524_rankn_fill_admit'}
for key,a,c in [('3236_vs3227',9,5),('3232_vs3227',5,3),('3268_vs3216',52,13)]:assert len(comparisons[key]['added'])==a and len(comparisons[key]['changed'])==c
base=maps['base3227'];readonly=set();todo=['f64ranknfill3219_candidate','f64ranknfill3219_readonly_ranknmmad3128_any']
while todo:
 n=todo.pop()
 if n in readonly:continue
 assert n in base,n
 readonly.add(n);todo.extend(calls(base[n]))
extra=['ranknmmad3128_leaf','ranknmmad3128_plain','ranknmmad3128_gradient','ranknmmad3128_binding','ranknmmad3128_basic','ranknmmad3128_input','ranknmmad3128_any','ranknmmad3128_node','ranknmmad3128_partial_backward','ranknmmad3128_partial_execute','ranknmmad3128_accumulate','ranknmmad3128_accumulate_pair','ranknmmad3128_gradient_retain','ranknmmad3128_gradient_release','ranknmmad3128_unbind','ranknmmad3128_audit_private','ranknmmad3128_audit_shape','u1524_rankn_leaf_enable','ranknmmad3128_publish','ranknmmad3128_matmul_publish','ranknmmad3128_selected','ranknmmad3128_binding_node','ranknmmad3128_saved_side','stridedchain2414_incoming_valid']
selected=set(readonly)|{n for n in extra if n in base}
for cmp in comparisons.values():selected.update(n for n in cmp['changed'] if n in base)
selected.update(comparisons['3227_vs3216']['added'])
bodies={'base3227':{n:base[n].decode() for n in sorted(selected)},'shared3236':{n:maps['shared3236'][n].decode() for n in [*comparisons['3236_vs3227']['changed'],*comparisons['3236_vs3227']['added']]}}
changed_closure={key:{n:dict(original=pin(base[n]),current=pin(maps[key][n]),current_calls=calls(maps[key][n])) for n in readonly if n in maps[key] and maps[key][n]!=base[n]} for key in ('shared3236','detach3232','native3268')}
census_calls={key:{n:calls(fs[n]) for n in sorted(set(readonly)|{x for x in selected if x in fs}) if n in fs} for key,fs in maps.items()}
report=dict(schema='heptatorch.complete-function-integration-readonly-audit.r128.v1',sources=sources,comparisons=comparisons,readonly_closure=sorted(readonly),readonly_closure_changes=changed_closure,calls=census_calls,source_mutated=False,combined_source_created=False,native_executed=False,qualifications_transferred=False)
assert not R.exists();R.mkdir()
for name,value in [('bodies.json',dict(schema='heptatorch.complete-function-integration-readonly-bodies.r128.v1',sources=sources,bodies=bodies)),('report.json',report)]:
 b=(json.dumps(value,indent=2,sort_keys=True)+'\n').encode();(R/name).write_bytes(b)
for key,(path,_,_,_) in specs.items():assert read(path)==raws[key]
outputs={n:dict(path=str(R/n),**pin((R/n).read_bytes())) for n in ('bodies.json','report.json')}
print(json.dumps(dict(status='PASS_READONLY_COMPLETE_SOURCE_DIFF',outputs=outputs,comparisons={k:{n:v[n] for n in ('added','changed','unchanged_count')} for k,v in comparisons.items()},readonly_closure_count=len(readonly),readonly_closure_changes=changed_closure),sort_keys=True),flush=True)
