import argparse,base64,hashlib,json,os,pathlib,stat,time,zipfile,zlib

B=pathlib.Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'precision/public-cat-stack-f32-v1'
M=D/'microbatch-accumulation-v1'
S=pathlib.Path(__file__).resolve().parent
ROOTS={
 'original-preparation-and-failures':(M,62),
 'local-reference-controls':(pathlib.Path('/tmp/heptatorch-microbatch-local-v3-preparation'),19),
 'actual-reference86873':(pathlib.Path('/tmp/heptatorch-cat-stack-microbatch-reference4-local-v3'),9),
 'native39340-controls':(pathlib.Path('/tmp/heptatorch-precision-microbatch-native-v3-preparation'),17),
 'actual-native39340':(pathlib.Path('/tmp/heptatorch-cat-stack-microbatch-native4-restored-v1'),34),
 'native39340-preparation-process':(pathlib.Path('/tmp/heptatorch-precision-microbatch-native-v3-preparation-process'),4),
 'physical-recovery-preparation-process':(pathlib.Path('/tmp/heptatorch-precision-d690-physical-preparation-process-v1'),4),
 'client14':(D/'variable-parents-v3/client/heptatorch',14),
}
R=pathlib.Path('/tmp/heptatorch-precision-d690-physical-recovery-v1')
SPECIAL={
 'original-bindings/NATIVE_IMAGE_BINDING.json':D/'variable-parents-v3/native-binding-v1/NATIVE_IMAGE_BINDING.json',
 'original-bindings/NATIVE_REQUEST.v1.json':D/'variable-parents-v3/NATIVE_REQUEST.v1.json',
 'original-bindings/CLIENT14_MANIFEST.json':D/'variable-parents-v3/CLIENT14_MANIFEST.json',
 'recovery/PREPARATION_REPORT.json':R/'PREPARATION_REPORT.json',
 'recovery/FETCH_ROWS.json':R/'FETCH_ROWS.json',
 'recovery/RESTORE_COMPLETE_ORIGINALS.py':R/'controls/RESTORE_COMPLETE_ORIGINALS.py',
 'recovery/COMPLETE_INVERSE_REPORT.json':R/'restoration-v1/REPORT.json',
 'recovery/process/REQUEST.json':R/'restore-process-v1/REQUEST.json',
 'recovery/process/TERMINAL.json':R/'restore-process-v1/TERMINAL.json',
 'recovery/process/stdout':R/'restore-process-v1/stdout',
 'recovery/process/stderr':R/'restore-process-v1/stderr',
 'controls/PREPARE_PRECISION_D690_RECOVERY.py':pathlib.Path('/tmp/PREPARE_PRECISION_D690_RECOVERY.py'),
 'controls/PREPARE_MICROBATCH_NATIVE_v3.py':pathlib.Path('/tmp/PREPARE_MICROBATCH_NATIVE_v3.py'),
 'controls/PREPARE_MICROBATCH_NATIVE_v3b.py':pathlib.Path('/tmp/PREPARE_MICROBATCH_NATIVE_v3b.py'),
 'controls/PREPARE_MICROBATCH_NATIVE_v3b_RELATION.json':pathlib.Path('/tmp/PREPARE_MICROBATCH_NATIVE_v3b_RELATION.json'),
 'controls/CAPTURE_COMPLETE.py':pathlib.Path(__file__).resolve(),
 'controls/RUN_BOUNDED.py':B/'precision/adam-live-phase-readonly-v1/RUN_BOUNDED.py',
 'parent-ledgers/D690_COMPLETE_DELIVERY.json':B/'source/public-cat-stack-parents-d690c378-native65-machine64-v1/complete-delivery-v1/COMPLETE_DELIVERY.json',
 'parent-ledgers/LOCALIZED_SITE_INSTALL_LEDGER.json':pathlib.Path('/tmp/heptatorch-fixed-torch215-site-local-v1/INSTALL_LEDGER.json'),
}

def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
 p=pathlib.Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary whole original')
 fields=lambda x:[str(getattr(x,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
 before=fields(s);b=p.read_bytes();need(before==fields(p.lstat())and len(b)==s.st_size,'whole stable source EOF')
 return b,{'path':str(p),'content':pin(b),'physical_decimal_strings':before,'mode':stat.S_IMODE(s.st_mode)}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only output')
 need(p.read_bytes()==b,'whole output bytes')
def inventory():
 result={}
 for role,(root,count)in ROOTS.items():
  files=sorted(p for p in root.rglob('*')if p.is_file()or p.is_symlink());need(len(files)==count,'complete root population '+role)
  for p in files:
   name=role+'/'+p.relative_to(root).as_posix();need(name not in result,'unique complete original');result[name]=p
 for name,p in SPECIAL.items():need(name not in result,'unique special original');result[name]=p
 return result
def declare():
 rows=[]
 for name,p in inventory().items():
  raw,row=read(p);rows.append({'name':name,**row})
 q={'schema':'heptatorch.microbatch4.complete-custody.predeclared.v1','files':rows,'files_count':len(rows),'bytes':sum(x['content']['bytes']for x in rows),
    'roles':{k:{'root':str(v[0]),'files':v[1]}for k,v in ROOTS.items()},'original_reference46327_resource_FAIL_preserved':True,
    'original_reference30609_outer_terminal_UNKNOWN_preserved':True,'reference86873_and_native39340_not_reexecuted':True,
    'original_native48631_and_machine59835_not_reexecuted':True,'physical_recovery51557_is_separate':True,
    'native_source_and_site_payloads_in_exact_parent_ledgers':True,'all_task_originals_in_declared_roots_selected':True}
 put(S/'REQUEST.json',enc(q));print(json.dumps({'status':'PREDECLARED_COMPLETE_ORIGINALS','files':len(rows),'bytes':q['bytes'],'request':pin(enc(q))}))
def capture(a):
 start=time.monotonic();rawq=a.request.read_bytes();need(hashlib.sha256(rawq).hexdigest()==a.request_sha256,'fixed complete declaration');q=json.loads(rawq)
 need(q['schema']=='heptatorch.microbatch4.complete-custody.predeclared.v1','schema')
 need(set(inventory())=={r['name']for r in q['files']}and len(q['files'])==q['files_count'],'exact complete population')
 out=a.output;out.mkdir(parents=True,exist_ok=False);parts=out/'parts';parts.mkdir()
 manifest={'schema':'heptatorch.microbatch4.complete-custody.manifest.v1','declaration':pin(rawq),'files_count':q['files_count'],'bytes':q['bytes'],'files':{r['name']:r for r in q['files']},'original_physical_identities_not_inherited':True}
 mr=enc(manifest);put(out/'MANIFEST.json',mr)
 archive=out/'COMPLETE_ORIGINALS.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for name,body,mode in [('MANIFEST.json',mr,0o644)]:
   i=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|mode)<<16;i.compress_type=8;z.writestr(i,body)
  for row in q['files']:
   body,got=read(row['path']);need(got=={k:row[k]for k in ['path','content','physical_decimal_strings','mode']},'actual full declared original')
   i=zipfile.ZipInfo('originals/'+row['name'],date_time=(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|row['mode'])<<16;i.compress_type=8;z.writestr(i,body)
 with zipfile.ZipFile(archive)as z:
  need(len(z.infolist())==len(set(z.namelist()))==q['files_count']+1 and z.read('MANIFEST.json')==mr,'whole complete distinct archive')
  for row in q['files']:
   raw,got=read(row['path']);decoded=z.read('originals/'+row['name']);need(decoded==raw and pin(decoded)==row['content'],'whole every member original/CRC readback')
   need(got=={k:row[k]for k in ['path','content','physical_decimal_strings','mode']},'whole source identity after')
 need(set(inventory())=={r['name']for r in q['files']},'final exact population')
 raw=archive.read_bytes();need(len(raw)<=16777216 and q['bytes']<=67108864,'bounded complete custody')
 pr=[]
 for off in range(0,len(raw),196608):
  block=raw[off:off+196608];name='part-%03d.json'%(off//196608);v={'schema':'heptatorch.exact-base64-transport.v1','offset':off,'content':pin(block),'base64':base64.b64encode(block).decode()};b=enc(v);put(parts/name,b);pr.append({'path':'parts/'+name,**pin(b),'decoded':pin(block)})
 index={'schema':'heptatorch.microbatch4.complete-custody.index.v1','archive':pin(raw),'manifest':pin(mr),'parts':pr,'members':q['files_count']+1,'original_files':q['files_count'],'original_bytes':q['bytes'],
        'whole_all_members_originals_and_physical_after_equal':True,'native_reexecuted':False,'Torch_reexecuted':False,'source_VM_executed':False,'elapsed_seconds':time.monotonic()-start}
 put(out/'INDEX.json',enc(index));print(json.dumps({'status':'PASS_COMPLETE_MICROBATCH_ORIGINALS_CAPTURE','index':pin(enc(index)),'archive':pin(raw),'files':q['files_count'],'members':index['members'],'parts':len(pr)}))
if __name__=='__main__':
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--declare',action='store_true');ap.add_argument('--request',type=pathlib.Path);ap.add_argument('--request-sha256');ap.add_argument('--output',type=pathlib.Path);a=ap.parse_args()
 if a.declare:declare()
 else:need(a.request is not None and a.request_sha256 is not None and a.output is not None,'complete capture arguments');capture(a)
