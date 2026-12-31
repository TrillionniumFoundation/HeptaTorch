"""Prepare exact new Scalar+bulk diagnostic inputs; execute no native tools."""
from pathlib import Path
import hashlib, json, os, stat
ROOT=Path('/workspace/heptatorch-scalar-bulk-fresh65-v1')
BASE=Path('/tmp/heptatorch-scalar-bulk-fresh65-v1')
PARENT=Path('/tmp/heptatorch-root-scalar-bulk-restore-check-v1/package')
OLD_ENTRY=Path('/workspace/heptatorch-physical-cursor-u8-bulk-ci-v3/precommitted-endpoint-v3/tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io.py')
TOOLS=Path('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1/restored/native-build')
PROFILE={'bytes':28507,'sha256':'2912211b1212907b186c805b4b81752284fd0a810a56ed6751bbeb753007fe59'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ver(s):return{k:getattr(s,'st_'+k)for k in('dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns')}
watched=[]
def read(p,want):
 need(not p.is_symlink(),'ordinary input')
 with p.open('rb')as f:
  before=ver(os.fstat(f.fileno()));b=f.read();after=ver(os.fstat(f.fileno()))
 need(before==after and stat.S_ISREG(before['mode'])and pin(b)==want,'whole exact input '+str(p))
 watched.append((p,b,before));return b
def put(p,b,mode=None):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete new input')
 if mode is not None:p.chmod(mode)
def main():
 ROOT.mkdir(parents=True,exist_ok=True);need(not BASE.exists(),'fresh diagnostic base');BASE.mkdir()
 pr=read(PARENT/'PROFILE.json',PROFILE);p=json.loads(pr);need(len(p['files'])==110,'complete110')
 need(p['source_counts']=={'functions':4482,'blocks':44494,'instructions':210563,'units_planned':64},'new complete source counts')
 need(len(p['original14_limits'])==14 and p['original14_limits']['image_bytes']==16777216,'all original14 caps')
 package=BASE/'package';rows=[]
 for name,want in p['files'].items():
  b=read(PARENT/name,want);put(package/name,b);rows.append({'name':name,**pin(b)})
 put(package/'PROFILE.json',pr);rows.append({'name':'PROFILE.json',**PROFILE})
 a=p['builder'];b=read(PARENT/a['path'],{k:a[k]for k in('bytes','sha256')});put(package/a['path'],b);rows.append({'name':a['path'],**pin(b)})
 inspector=p['stack_inspector'];ip=PARENT/'source82'/inspector['path'];ir=read(ip,{k:inspector[k]for k in('bytes','sha256')})
 put(package/inspector['path'],ir);rows.append({'name':inspector['path'],**pin(ir)})
 need(len(rows)==113 and len({r['name']for r in rows})==113,'original113 complete build inputs')
 tools={}
 for role,name in(('compiler','inputs/stack-module-compiler'),('linker','stack-linker-session')):
  b=read(TOOLS/role,p['toolchain'][role]);target=BASE/'toolchain'/name;put(target,b,0o500);tools[role]={'path':str(target),**pin(b)}
 old=read(OLD_ENTRY,{'bytes':11424,'sha256':'7bc1307f494267d7a8331b8d1cbfacb251fbd0da4311e769ba05827b8cd5e336'})
 before=b"EXPECTED_PROFILE = {'bytes': 28635, 'sha256': '1ad8afb0c5d8c41fd9d8b4b39b6d671ff8e4158aa641a393c78fc4692571b263'}"
 after=b"EXPECTED_PROFILE = {'bytes': 28507, 'sha256': '2912211b1212907b186c805b4b81752284fd0a810a56ed6751bbeb753007fe59'}"
 need(old.count(before)==1 and after not in old,'one complete strict profile binding')
 new=old.replace(before,after,1);need(new.count(after)==1 and new.replace(after,before,1)==old,'whole strict entry inverse')
 put(ROOT/'ORIGINAL_ENTRY.py',old);put(ROOT/'ENTRY.py',new)
 relation={'schema':'heptatorch.scalar-bulk-fresh65.complete-entry-inverse.v1','before':{'whole_utf8':old.decode(),**pin(old)},'after':{'whole_utf8':new.decode(),**pin(new)},'edits':[{'offset':old.index(before),'before_utf8':before.decode(),'after_utf8':after.decode()}],'complete_forward_equal':True,'complete_reverse_equal':True,'all_original_entry_code_otherwise_identical':True}
 put(ROOT/'ENTRY_COMPLETE_INVERSE.json',enc(relation))
 for path,raw,v in watched:
  need(path.read_bytes()==raw and ver(path.stat())==v,'all parent inputs unchanged')
 report={'schema':'heptatorch.scalar-bulk-fresh65.input-preparation.v1','status':'PASS_COMPLETE113_INPUTS_EXACT_ORIGINAL_TOOLS_AND_SINGLE_STRICT_ENTRY_BINDING','package':str(package),'profile':PROFILE,'source_counts':p['source_counts'],'original14_limits':p['original14_limits'],'entry':{'path':str(ROOT/'ENTRY.py'),**pin(new)},'tools':tools,'package_files':rows,'package_file_count':113,'parent_transport_logical_files':112,'additional_exact_original_stack_inspector_alias':{'from':'source82/'+inspector['path'],'to':inspector['path'],**pin(ir)},'parent_versions':[{'path':str(path),**pin(raw),'version':v}for path,raw,v in watched],'native_tools_executed':False,'qualification_transfer':False}
 put(ROOT/'PREPARATION_REPORT.json',enc(report));print(json.dumps({'status':report['status'],'files':113,'entry':report['entry'],'package':str(package)},sort_keys=True))
if __name__=='__main__':main()
