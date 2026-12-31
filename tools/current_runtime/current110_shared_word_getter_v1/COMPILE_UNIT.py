import hashlib,json,os,resource,runpy,signal,struct,subprocess,time
from pathlib import Path
R=Path(__file__).resolve().parent;O=R/'native-diagnostic';assert not O.exists();O.mkdir();start=time.monotonic()
resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));os.nice(19)
def alarm(a,b):raise TimeoutError('150second diagnostic wall bound')
signal.signal(signal.SIGALRM,alarm);signal.alarm(150)
T=Path('/tmp/heptatorch-scalar-bulk-link-diagnosis-recovery-v1');P=T/'restored-combined-source/package';S=P/'source82/tools/current_runtime/source';Q=Path('/tmp/heptatorch-root-cursor-elision-v2/two-unit-native-diagnostic')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def save(n,b):(O/n).write_bytes(b)
builder=(P/'tools/current_runtime/build.py').read_bytes();need(pin(builder)==dict(bytes=18797,sha256='e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c'),'whole original builder');M=runpy.run_path(str(P/'tools/current_runtime/build.py'),run_name='_original_builder')
prior=json.loads((Q/'REPORT.json').read_bytes());manifest=json.loads((Q/'CANDIDATE.manifest.json').read_bytes());before_runtime=(Q/'CANDIDATE.runtime.hepta').read_bytes();need(pin(before_runtime)==prior['whole_runtime_after'],'complete parent runtime')
old=(R/'source/BEFORE_GETW.hepta').read_bytes();new=(R/'source/AFTER_GETW.hepta').read_bytes();need(before_runtime.count(old)==1,'one original getw');runtime=before_runtime.replace(old,new)
entry=next(e for e in manifest['units']if e['name']=='scan3920v1_00');unit=(Q/'scan3920v1_00.after.hepta').read_bytes();need(pin(unit)['sha256']==entry['sha256']and unit.count(old)==1,'whole original unit');changed=unit.replace(old,new);entry['sha256']=pin(changed)['sha256']
other=next(e for e in manifest['units']if e['name']=='scan3920v1_25');overrides={S/'runtime.hepta':runtime,S/entry['path']:changed,S/other['path']:(Q/'scan3920v1_25.after.hepta').read_bytes()}
before=M['parse_source'](before_runtime);after=M['parse_source'](runtime);need(len(after['definitions'])==4482 and sorted(n for n in before['definitions']if before['definitions'][n]!=after['definitions'][n])==['getw'],'only one complete function changes')
for k in('functions','blocks','instructions'):manifest['runtime'][k]=after[k]
manifest['runtime']['sha256']=pin(runtime)['sha256'];manifest['name']='current110-cursor-shared-word-getter-v1'
def bind(path,sha):
 b=overrides[path]if path in overrides else path.read_bytes();need(pin(b)['sha256']==sha,'whole source binding');return b
_,_,summary=M['check_sources'](manifest,S,bind);save('CANDIDATE.runtime.hepta',runtime);save('CANDIDATE.manifest.json',enc(manifest));save('scan3920v1_00.hepta',changed)
compiler=(T/'tools/stack-module-compiler').read_bytes();need(pin(compiler)==dict(bytes=729088,sha256=M['COMPILER']),'fixed compiler');save('stack-module-compiler',compiler);(O/'stack-module-compiler').chmod(0o500)
oldobj=(Q/'scan3920v1_00.o').read_bytes();need(pin(oldobj)==next(r for r in prior['changed_units']if r['name']=='scan3920v1_00')['stdout'],'entire prior object')
begin=time.monotonic();p=subprocess.run([str(O/'stack-module-compiler')],input=changed,capture_output=True,env={'PATH':''},cwd=O,timeout=120);save('scan3920v1_00.o',p.stdout);save('compiler.stderr',p.stderr)
process=dict(elapsed_seconds=time.monotonic()-begin,returncode=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True,source=pin(changed),original_timeout_seconds=120);save('PROCESS.json',enc(process));need(p.returncode==0 and not p.stderr and len(p.stdout)<=M['LIMITS']['object_bytes'],'native whole unit accepted')
def sections(b):
 need(b[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',b,16)==(1,62),'full ELF');off=struct.unpack_from('<Q',b,40)[0];size,count,strings=struct.unpack_from('<HHH',b,58);need(size==64 and off+size*count<=len(b)and strings<count,'whole section headers');raw=[struct.unpack_from('<IIQQQQIIQQ',b,off+size*i)for i in range(count)];n=raw[strings];names=b[n[4]:n[4]+n[5]];rows=[]
 for i,s in enumerate(raw):
  end=names.find(b'\0',s[0]);need(end>=s[0],'whole section name')
  if s[1]!=8:need(s[4]+s[5]<=len(b),'whole section bytes')
  rows.append(dict(index=i,name=names[s[0]:end].decode(),type=s[1],flags=s[2],offset=s[4],bytes=s[5],alignment=s[8]))
 return rows
a,b=sections(oldobj),sections(p.stdout);x=sum(s['bytes']for s in a if s['flags']&6==6);y=sum(s['bytes']for s in b if s['flags']&6==6)
need((O/'stack-module-compiler').read_bytes()==compiler and (Q/'CANDIDATE.runtime.hepta').read_bytes()==before_runtime,'original inputs unchanged')
report=dict(schema='heptatorch.shared-word-getter.actual-native-unit-diagnostic.v1',status='PASS_ONE_FULL_UNIT_COMPILED',elapsed_seconds=time.monotonic()-start,source_before=pin(unit),source_after=pin(changed),runtime_before=pin(before_runtime),runtime_after=pin(runtime),full_original_source_checker=summary,original14_limits=M['LIMITS'],compiler=pin(compiler),process=process,old_object=pin(oldobj),new_object=pin(p.stdout),before_sections=a,after_sections=b,text_before=x,text_after=y,actual_text_bytes_removed=x-y,all4481_other_runtime_bodies_unchanged=True,linker_executed=False,application_executed=False,native_speedup_measured=False,fresh65_qualification=False,runtime_qualified=False)
save('REPORT.json',enc(report));signal.alarm(0);print(json.dumps({k:v for k,v in report.items()if k not in('before_sections','after_sections','full_original_source_checker')},sort_keys=True),flush=True)
