"""Publish only the predeclared exact pure configuration from existing whole frozen sources."""
import base64,gzip,hashlib,json,os,pathlib,stat,sys
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def get(path,want):
 p=pathlib.Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o600,'ordinary600 frozen file')
 raw=p.read_bytes();b=p.lstat()
 need(pin(raw)==want and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable full file pin')
 return raw
def unpack(encoded,want,plain):
 z=base64.b64decode(encoded,validate=True);need(pin(z)==want and want['bytes']<1048576,'whole bounded gzip')
 raw=gzip.decompress(z);need(pin(raw)==plain and len(raw)<4194304,'whole bounded plain')
 return json.loads(raw)
def reconstruct(old_raw,seed_raw,P):
 need(pin(old_raw)==P['old'] and pin(seed_raw)==P['seed'],'two entire original configurations')
 old=json.loads(old_raw);seed=json.loads(seed_raw)
 files=unpack(old['capsule_base64'],old['capsule'],old['capsule_plain'])
 current=unpack(seed['source_capsule_base64'],seed['source_capsule'],seed['source_capsule_plain'])
 need(len(files)==295 and len(current)==268,'complete old295/current268 sources')
 removed=[n for n in files if n.startswith('source/execution-source/')]
 need(len(removed)==247,'entire previous producer source population')
 for n in removed:del files[n]
 for n,v in current.items():
  need('source/execution-source/'+n not in files,'no overwritten source')
  files['source/execution-source/'+n]=v
 rows=unpack(P['overlay_base64'],P['overlay'],P['overlay_plain'])
 need(len(rows)==9 and len({x['path'] for x in rows})==9,'complete nine-file explicit overlay')
 for row in rows:
  name=row['path'];need(name.startswith('source/') and not name.startswith('source/execution-source/'),'only declared pure adapter files')
  need(pin(files[name].encode())==row['before'] and pin(row['content'].encode())==row['after'],'entire before and after files')
  files[name]=row['content']
 need(len(files)==316,'complete307 sources and9 wrappers')
 plain=(json.dumps(files,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
 need(pin(plain)==P['capsule_plain'],'entire prepublished4133546 source capsule')
 packed=gzip.compress(plain,mtime=0);need(pin(packed)==P['capsule'],'exact prepublished gzip bytes')
 need(P['template'].count('@@EXACT_CAPSULE_BASE64@@')==1,'one exact template placeholder')
 output=P['template'].replace('@@EXACT_CAPSULE_BASE64@@',base64.b64encode(packed).decode()).encode()
 need(pin(output)==P['target_pin'],'entire prepublished configuration byte identity')
 return output
def main():
 P=json.loads(sys.stdin.buffer.read())
 need(P['schema']=='heptatorch.exact-existing-capsule-configuration-stage.v1','exact stage scope')
 need(P['old_path']=='/tmp/HeptaTorch-class-index-nd3613-public192-pure-config-v1.json' and P['seed_path']=='/tmp/HeptaTorch-class-index-nd3618-public192-admission-config-v2.json' and P['target']=='/tmp/HeptaTorch-class-index-nd3618-public192-pure-config-v3.json','frozen only source and target paths')
 def audit(event,args):
  if event.startswith('subprocess.') or event in ('os.system','os.exec','os.fork','os.posix_spawn','socket.__new__','ctypes.dlopen'):raise RuntimeError('no subprocess or network in exact artifact stage')
 sys.addaudithook(audit)
 receipt=pathlib.Path('/tmp/HeptaTorch-nd3618-pure-config-artifact-stage-v4');receipt.mkdir(mode=0o700,exist_ok=False)
 (receipt/'exact-payload.json').write_text(json.dumps(P,sort_keys=True,indent=2)+'\n')
 old=get(P['old_path'],P['old']);seed=get(P['seed_path'],P['seed']);output=reconstruct(old,seed,P)
 reused=False
 try:
  fd=os.open(P['target'],os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 except FileExistsError:
  need(get(P['target'],P['target_pin'])==output,'existing target must be byte exact');reused=True
 else:
  with os.fdopen(fd,'wb') as f:f.write(output);f.flush();os.fsync(f.fileno())
 need(get(P['target'],P['target_pin'])==output and get(P['old_path'],P['old'])==old and get(P['seed_path'],P['seed'])==seed,'whole final file and original source reread')
 result=dict(status='PASS_EXACT_PREDECLARED_CONFIG_FILE_ONLY',target=P['target'],config=pin(output),capsule=P['capsule'],capsule_plain=P['capsule_plain'],source_files=307,wrapper_files=9,reused_identical_file=reused,original_files_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
 (receipt/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result),flush=True)
if __name__=='__main__':main()
