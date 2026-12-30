import base64, hashlib, json, os, pathlib, stat, zlib
ROOT = pathlib.Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2/machine-actual-v1')
OUT = pathlib.Path('/tmp/heptatorch-root-copy-phase64-machine-actual-v1')
REMOTE = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-machine-readback-actual-v1/'
EXPECTED = {
 'REPORT.json': (252468, '95430ac2b61bb083123ac14688cc16dccd06ac6115a6bf7b8a1b8c6e040ebb10', 'REPORT.json'),
 'HANDOFF.json': (1442, '86f07d33659aabc449d8e1187bcbd6b423d1ace163cb342e5d6de89ea35263e6', 'HANDOFF.json'),
 'COMPLETE64_MACHINE_STACK_PROOF.json.zlib': (396605, '3314bec4efeb81a209ea0f8470653c13e10bfeab9005ba6050a49e1b716dc21c', 'PROOF'),
}
WATCH = {}
FIELDS = ('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def need(ok, label):
 if not ok: raise AssertionError(label)
def pin(b):
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def unique(pairs):
 d={}
 for k,v in pairs:
  need(k not in d, 'duplicate JSON key')
  d[k]=v
 return d
def obj(b):
 return json.loads(b.decode('utf-8'), object_pairs_hook=unique, parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
def read(path):
 s=path.lstat(); need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not any(x.is_symlink() for x in (path,*path.parents)), 'regular input')
 before=tuple(getattr(s,k) for k in FIELDS); b=path.read_bytes()
 need(before==tuple(getattr(path.lstat(),k) for k in FIELDS),'stable complete local read')
 row={'pin':pin(b),'version':before}
 need(str(path) not in WATCH or WATCH[str(path)]==row,'unchanged local input')
 WATCH[str(path)]=row
 return b
def put(name,b):
 p=OUT/name; p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f: f.write(b); f.flush(); os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback')
 return {'name':name,'path':str(p),**pin(b)}
def enc(v):
 return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
need(not OUT.exists() and not OUT.is_symlink(),'fresh custody output')
files={p.relative_to(ROOT).as_posix():read(p) for p in sorted(ROOT.rglob('*')) if p.is_file()}
need(len(files)==21,'complete original actual file population')
page_checks=[]
for name,(length,digest,prefix) in EXPECTED.items():
 data=files[name]; need(pin(data)=={'bytes':length,'sha256':digest},'actual whole file '+name)
 before=obj(files['raw/'+prefix+'.info.before.MCP.json'])
 after=obj(files['raw/'+prefix+'.info.after.MCP.json'])
 need(before==after and before['path']==REMOTE+name and before['size']==length and before['sha256']==digest,'full stable remote information')
 chunks=[]
 for i,offset in enumerate(range(0,length,65536)):
  key='raw/'+prefix+'.page'+str(i).zfill(3)+'.MCP.json'
  page=obj(files[key]); b=base64.b64decode(page['data_base64'],validate=True)
  need(page['path']==REMOTE+name and page['size']==length and page['version']==before['version'],'fixed page identity')
  need(page['offset']==offset and len(b)==min(65536,length-offset) and page['next_offset']==offset+len(b),'complete page range')
  need(page['eof'] is (offset+len(b)==length) and hashlib.sha256(b).hexdigest()==page['chunk_sha256'],'page EOF and SHA256')
  chunks.append(b)
 need(b''.join(chunks)==data,'all original page bytes')
 page_checks.append({'file':name,'pages':len(chunks),'version':before['version'],**pin(data)})
compressed=files['COMPLETE64_MACHINE_STACK_PROOF.json.zlib']
z=zlib.decompressobj()
decoded=z.decompress(compressed,3912207)
need(len(decoded)<=3912206 and not z.unconsumed_tail,'bounded full zlib')
decoded+=z.flush()
need(z.eof and not z.unused_data and not z.unconsumed_tail,'single complete zlib stream')
need(pin(decoded)=={'bytes':3912206,'sha256':'742480d5a9f68024bee287adacf0eba611d3d34bfd57bcd0249e4019215faf8d'},'full decoded proof')
need(zlib.adler32(decoded)==int.from_bytes(compressed[-4:],'big'),'exact Adler32')
proof=obj(decoded); report=obj(files['REPORT.json']); handoff=obj(files['HANDOFF.json'])
need(report['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and report['units_decoded']==64,'actual machine status')
need(len(proof['units'])==64 and len(proof['original_processes'])==65,'whole unit/process populations')
need(report['native']==proof['native'] and report['source_index']==proof['source_index'] and report['original_limits']==proof['original_limits'],'full endpoint identities')
need(report['native']['bytes']==16773120 and report['native']['sha256']=='a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b','actual image')
need(report['source_index']['bytes']==42021 and report['source_index']['sha256']=='7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f','actual source')
need(len(report['original_limits'])==14 and report['original_limits']['image_bytes']==16777216,'original limits')
need(report['stack']=={'maximum_path_bytes':464224,'required_stack_bytes':468320,'reserved_helper_and_startup_bytes':4096,'sum_all_frames_bytes':9072160},'actual stack quantities')
need(report['stack']['required_stack_bytes']<=report['original_limits']['stack_bytes'],'original stack limit')
for key in ('all64_call_matrices_recomputed','all64_machine_frames_decoded','original65_child_argv_cwd_env_runtime_observed'):
 need(report[key] is True and proof[key] is True,'original actual computation flag '+key)
need(report['native_executed'] is False and proof['native_executed'] is False and report['full_SOURCE_admission'] is None and proof['full_SOURCE_admission'] is None,'scope retained')
for name in files: read(ROOT/name)
OUT.mkdir(mode=0o700)
written=[]
for name,b in files.items():
 if name.endswith('.zlib'): continue
 written.append(put(name,b))
envelope={'schema':'heptatorch.exact-binary-envelope.v1','name':'COMPLETE64_MACHINE_STACK_PROOF.json.zlib','original':pin(compressed),'decoded':pin(decoded),'encoding':'base64','data_base64':base64.b64encode(compressed).decode()}
written.append(put('COMPLETE64_MACHINE_STACK_PROOF.zlib.envelope.json',enc(envelope)))
check={'schema':'heptatorch.root.copy-phase64-machine-actual-custody.v1','status':'PASS_COMPLETE_ACTUAL_BYTES_ONLY','source_input_files':len(files),'all_input_local_versions_unchanged':True,'complete_remote_pages':sum(x['pages'] for x in page_checks),'page_checks':page_checks,'strict_single_zlib_SHA256_length_Adler32_UTF8_unique_JSON':True,'units':64,'original_processes':65,'stack':report['stack'],'image':report['native'],'native_executed_by_checker':False,'compiler_executed_by_checker':False,'semantic_model_rerun':False,'original_saved_MCP_files_preserved':True,'saved_MCP_format_note':'Agent persistence appended one LF to each original content.text; these complete saved bytes are retained, including unmodified numeric lexemes. The original root process response strings are published separately.','full_SOURCE_admission':None}
written.append(put('ROOT_COMPLETE_CUSTODY_CHECK.json',enc(check)))
written.append(put('BUILD_MACHINE_ACTUAL_CUSTODY.py',pathlib.Path(__file__).read_bytes()))
ledger={'schema':'heptatorch.root.complete-copy-phase64-machine-actual.local.v1','files':written,'count':len(written),'total_bytes':sum(x['bytes'] for x in written),'original_root_process_records_separate':True}
put('DELIVERY_LEDGER.local.json',enc(ledger))
print(json.dumps({'status':check['status'],'files':len(written),'bytes':ledger['total_bytes'],'pages':check['complete_remote_pages'],'report':pin(files['REPORT.json'])},sort_keys=True))

