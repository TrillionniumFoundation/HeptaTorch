import hashlib,json,os,resource,runpy,signal,struct,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parent;O=R/'two-unit-native-diagnostic';assert not O.exists();O.mkdir();T=Path('/tmp/heptatorch-scalar-bulk-link-diagnosis-recovery-v1');P=T/'restored-combined-source/package';S=P/'source82/tools/current_runtime/source';start=time.monotonic()
resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));os.nice(19)
signal.signal(signal.SIGALRM,lambda a,b:(_ for _ in()).throw(TimeoutError('diagnostic150second wall limit')));signal.alarm(150)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(n,b):(O/n).write_bytes(b)
builder=(P/'tools/current_runtime/build.py').read_bytes();need(pin(builder)==dict(bytes=18797,sha256='e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c'),'whole original builder');M=runpy.run_path(str(P/'tools/current_runtime/build.py'),run_name='_unaltered_original_source_checker')
manifest_raw=(S/'manifest.json').read_bytes();manifest=json.loads(manifest_raw);before=(S/manifest['runtime']['path']).read_bytes();need(pin(before)==dict(bytes=15711461,sha256='6ef7a8977ae72f4526a3303e6fa81ffbcf94858198c84e7668385688a43d6258'),'entire fixed combined runtime')
runtime=before;overrides={};changes=[]
for name,a,b in [('scan3920v1_00','BEFORE_SO_UGET.hepta','AFTER_SO_UGET.hepta'),('scan3920v1_25','BEFORE_VIEW.hepta','AFTER_VIEW.hepta')]:
 entry=next(e for e in manifest['units']if e['name']==name);original=(S/entry['path']).read_bytes();need(hashlib.sha256(original).hexdigest()==entry['sha256'],'whole original unit');old=(R/'source'/a).read_bytes();new=(R/'source'/b).read_bytes();need(original.count(old)==1 and runtime.count(old)==1,'whole exact source substitution');changed=original.replace(old,new);runtime=runtime.replace(old,new);overrides[S/entry['path']]=changed;entry['sha256']=pin(changed)['sha256'];save(name+'.before.hepta',original);save(name+'.after.hepta',changed);changes.append((name,original,changed))
need(pin(runtime)==dict(bytes=15710565,sha256='b330b8fbf71267d1a5b033584a2f65d6badfeb49b0d703ba0ee69abd690df4c7'),'whole preoffline candidate runtime reproduced')
parsed=M['parse_source'](runtime);original=M['parse_source'](before);need(set(parsed['definitions'])==set(original['definitions'])and sorted(n for n in parsed['definitions']if parsed['definitions'][n]!=original['definitions'][n])==['so_uget','to_view_sync_requires'],'only two out of4482 complete bodies change')
overrides[S/manifest['runtime']['path']]=runtime
for key in('functions','blocks','instructions'):manifest['runtime'][key]=parsed[key]
manifest['runtime']['sha256']=pin(runtime)['sha256'];manifest['name']='current110-scalar-result-physical-u8-bulk-io-cursor-elision-two-body-v1'
def bind(path,expected):
 b=overrides[path]if path in overrides else path.read_bytes();need(pin(b)['sha256']==expected,'whole original source checker input');return b
_,units,summary=M['check_sources'](manifest,S,bind);save('CANDIDATE.manifest.json',enc(manifest));save('CANDIDATE.runtime.hepta',runtime)
compiler=(T/'tools/stack-module-compiler').read_bytes();need(pin(compiler)==dict(bytes=729088,sha256=M['COMPILER']),'whole original compiler');(O/'stack-module-compiler').write_bytes(compiler);(O/'stack-module-compiler').chmod(0o500)
def sections(raw):
 need(raw[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',raw,16)[0]==1 and struct.unpack_from('<H',raw,18)[0]==62,'complete relocatable x86_64 ELF')
 at=struct.unpack_from('<Q',raw,40)[0];size,count,names=struct.unpack_from('<HHH',raw,58);need(size==64 and at+size*count<=len(raw)and names<count,'complete section bounds');all=[struct.unpack_from('<IIQQQQIIQQ',raw,at+i*size)for i in range(count)];h=all[names];strings=raw[h[4]:h[4]+h[5]];out=[]
 for i,s in enumerate(all):
  need(s[0]<len(strings),'section name offset');end=strings.find(b'\0',s[0]);need(end>=s[0],'whole section name');name=strings[s[0]:end].decode()
  if s[1]!=8:need(s[4]+s[5]<=len(raw),'complete section file bounds')
  out.append(dict(index=i,name=name,type=s[1],flags=s[2],offset=s[4],bytes=s[5],alignment=s[8]))
 return out
records=[]
for name,old,new in changes:
 old_object=(T/'recovered/objects'/(name+'.o')).read_bytes();old_sections=sections(old_object);started=time.monotonic()
 process=subprocess.run([str(O/'stack-module-compiler')],input=new,capture_output=True,cwd=O,env={'PATH':''},timeout=120);elapsed=time.monotonic()-started;save(name+'.o',process.stdout);save(name+'.stderr',process.stderr)
 row=dict(name=name,source_before=pin(old),source_after=pin(new),old_object=pin(old_object),compiler_exit=process.returncode,elapsed_seconds=elapsed,stdout=pin(process.stdout),stderr=pin(process.stderr),stdout_EOF=True,stderr_EOF=True,original_tool_timeout_seconds=120)
 records.append(row);save('PROCESS_PROGRESS.json',enc(records));need(process.returncode==0 and not process.stderr,'native compiler accepts actual changed unit');need(len(process.stdout)<=M['LIMITS']['object_bytes'],'original object size limit');new_sections=sections(process.stdout);row['before_sections']=old_sections;row['after_sections']=new_sections;row['text_bytes_before']=sum(s['bytes']for s in old_sections if s['flags']&6==6);row['text_bytes_after']=sum(s['bytes']for s in new_sections if s['flags']&6==6);row['text_bytes_removed']=row['text_bytes_before']-row['text_bytes_after'];save('PROCESS_PROGRESS.json',enc(records))
need((O/'stack-module-compiler').read_bytes()==compiler,'tool snapshot unchanged');need((S/'runtime.hepta').read_bytes()==before and (S/'manifest.json').read_bytes()==manifest_raw,'original source remains unchanged')
report=dict(schema='heptatorch.cursor-elision-two-unit.actual-native-diagnostic.v1',status='PASS_TWO_CHANGED_UNITS_COMPILED',elapsed_seconds=time.monotonic()-start,original_builder=pin(builder),compiler=pin(compiler),original14limits=M['LIMITS'],full_original_source_checker=summary,whole_runtime_before=pin(before),whole_runtime_after=pin(runtime),all4480_other_bodies_unchanged=True,changed_units=records,total_text_bytes_removed=sum(r['text_bytes_removed']for r in records),native_compiler_processes=2,linker_executed=False,application_executed=False,fresh65_qualification=False,runtime_qualified=False)
save('REPORT.json',enc(report));signal.alarm(0);print(json.dumps({k:v for k,v in report.items()if k not in('changed_units','full_original_source_checker')},sort_keys=True),flush=True)
