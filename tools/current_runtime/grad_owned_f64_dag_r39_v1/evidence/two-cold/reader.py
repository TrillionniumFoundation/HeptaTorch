import json,os,sys,stat,hashlib
from pathlib import Path
D=json.load(sys.stdin);R=Path(D['root']);assert R.is_absolute() and not R.exists();R.mkdir(mode=0o700)
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');seen={}
def h(b):return hashlib.sha256(b).hexdigest()
def jb(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,pin=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not any(q.is_symlink() for q in (p,*p.parents));a={k:str(getattr(s,k)) for k in FIELDS};b=p.read_bytes();z={k:str(getattr(p.lstat(),k)) for k in FIELDS};assert a==z
 item={'path':str(p),'bytes':len(b),'sha256':h(b),'physical9':a}
 if pin:assert len(b)==pin['bytes'] and h(b)==pin['sha256']
 if str(p)in seen:assert seen[str(p)]==item
 seen[str(p)]=item;return b
cols=[]
for pin in D['builds']:cols.append(json.loads(read(pin['path'],pin)))
a,b=cols;assert a['units']==b['units'] and len(a['units'])==34
for B in cols:
 assert B['functions']==3878 and B['units_planned']==34 and B['status']=='PASS_NATIVE_BUILD_ONLY' and B['limits']==D['limits'] and B['objects_reused']is False
 assert len(B['processes'])==35 and all(p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0 for p in B['processes'])
 assert B['source_sha256']==D['source']['sha256'] and B['manifest_sha256']==D['manifest']['sha256'] and B['native_sha256']==D['image_sha256']
read(D['source']['path'],D['source']);read(D['manifest']['path'],D['manifest'])
pairs=[]
for u in a['units']:
 pp=[]
 for root in D['native_roots']:pp.append(read(Path(root)/(u['name']+'.o'),{'bytes':u['object_bytes'],'sha256':u['object_sha256']}))
 assert pp[0]==pp[1];pairs.append({'name':u['name'],'bytes':len(pp[0]),'sha256':h(pp[0]),'byte_equal':True})
for name in ['link.request.bin','heptatorch','toolchain/stack-module-compiler','toolchain/stack-linker-session']:
 pp=[read(Path(r)/name) for r in D['native_roots']];assert pp[0]==pp[1],name
 if name=='heptatorch':assert h(pp[0])==D['image_sha256']
 pairs.append({'name':name,'bytes':len(pp[0]),'sha256':h(pp[0]),'byte_equal':True})
for p,pin in list(seen.items()):read(p,pin)
report={'schema':'heptatorch.owned-gradient-f64-dag-two-cold.r39.v1','status':'PASS','native_sha256':D['image_sha256'],'source':D['source'],'manifest':D['manifest'],'builds':D['builds'],'all34_objects_link_request_image_and_tools_byte_equal':True,'functions':3878,'units':34,'independent_processes_per_cold':35,'objects_reused':False,'all14_original_limits_unchanged':True,'limits':D['limits'],'actual_pairs':pairs,'all_input_bytes_and_current9_unchanged':True,'input_evidence':list(seen.values()),'native_executed_by_this_reader':False,'numerical_qualification':False,'full_PyTorch_rewrite_complete':False,'all17_global_gates':'HOLD'}
for name,raw in [('report.json',jb(report)),('request.json',jb(D)),('reader.py',D['reader_source'].encode())]:
 with (R/name).open('xb')as f:assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())
 (R/name).chmod(0o600)
print(json.dumps({'status':'PASS','pairs':len(pairs),'objects':34,'native_sha256':D['image_sha256'],'report_sha256':h(jb(report))}))
