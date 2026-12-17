import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
  AUDIT['process_attempts']+=1;raise RuntimeError(event)
 if event=='import' and args and str(args[0]).split('.')[0]=='torch':
  AUDIT['Torch_import_attempts']+=1;raise RuntimeError(event)
sys.addaudithook(audit)
import hashlib,json,re,stat
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'actual isolated pure read')
R=Path('/data/heptatorch-halfmatmul2875-vm-gradient-diagnosis-v1');R.mkdir(exist_ok=False)
case=Path('/data/heptatorch-native-lowrank-half-matmul2875-normal192-v1/native192/012-dtype5-vm-requires11-retain0/report.json')
frame=case.with_name('frames.json')
source=Path('/data/heptatorch-native-lowrank-half-matmul2875-candidate-v1/paired/composed/aggregate.hepta')
plan=Path('/data/heptatorch-native-lowrank-half-matmul2875-normal192-v1/source/cases.json')
inputs={}
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary whole input')
 b=p.read_bytes();z=p.lstat();fields=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
 need(fields(a)==fields(z) and len(b)==z.st_size,'whole unchanged physical file')
 inputs[str(p)]=dict(**pin(b),identity=fields(z));return b
raw=read(case);need(len(raw)==565430 and pin(raw[:65536])['sha256']=='9c8a012d263b56635414b42f24f5bd099ed7b4348dbe583b201ba6bdf5fdc3b8','same actual pinned first complete case')
c=json.loads(raw);fr=json.loads(read(frame));s=read(source)
need(pin(s)==dict(bytes=9539564,sha256='8075db4272be71d6b19b00b35deeb9753b65a78b4a38f4645535a2abe2a91816'),'whole exact current HIA')
p=read(plan);need(pin(p)==dict(bytes=276528,sha256='67452f0146553f6a6870faba91a9dbadcb524a0c343400a5321d87e31a59a7d4'),'whole fixed192 literal')
need(c['spec']==json.loads(p)['cases'][12] and len(fr)==c['frames']==186,'same literal and entire frame population')
funcs={}
for name in ('halfmmad2833_term','halfmmad2833_partial','halfmmad2833_point','halfmmad2833_fill_side','halfmmad2833_vjp'):
 m=re.search(r'^fn '+name+r'\([^\n]*\n[\s\S]*?^end\n',s.decode(),re.M);need(m is not None,'whole exact function');funcs[name]=m[0]
for p0,binding in list(inputs.items()):
 raw2=read(Path(p0));need(inputs[p0]==binding,'complete input reread unchanged')
out=dict(status='PASS_COMPLETE_CASE12_AND_HIA_READ_ONLY',actual_native_case_status=c['status'],case_index=12,case_spec=c['spec'],case_error=c['error'],complete_differences=c['differences'],frames=c['frames'],owners=c['owners'],all_frames_status_zero=all(f['status']==0 for f in fr),inputs=inputs,audit=AUDIT,children_started=0,Torch_executed=False)
(R/'complete-hia-functions.json').write_text(json.dumps(funcs,sort_keys=True,indent=2)+'\n')
(R/'diagnosis.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=out['status'],case_status=c['status'],fields=sorted({d['field'] for d in c['differences']}),differences=len(c['differences']),all_frames_status_zero=out['all_frames_status_zero'],report=pin((R/'diagnosis.json').read_bytes()),functions=pin((R/'complete-hia-functions.json').read_bytes()),audit=AUDIT)),flush=True)
