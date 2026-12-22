"""Materialize the exact qualified 13-module client into a fresh directory."""
import argparse,hashlib,json,os,stat
from pathlib import Path
CONTRACT_SHA256 = "72fc3ddeba37fa0902d501e04750f58d230016d5fff0d9a18ec744da32357f58"
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
 if not __debug__:
  raise SystemExit('optimized Python is unsupported; omit -O and -OO')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--main-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 root=Path(__file__).resolve().parent;assert not a.output.exists();seen={}
 def read(path,w):
  s=path.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  ph={k:str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')};b=path.read_bytes();assert ph=={k:str(getattr(path.lstat(),k))for k in ph}
  assert pin(b)=={k:w[k]for k in('bytes','sha256')},str(path);seen[str(path)]={'pin':pin(b),'physical':ph};return b
 cb=(root/'client-merge.json').read_bytes();assert pin(cb)['sha256']==CONTRACT_SHA256
 contract=json.loads(read(root/'client-merge.json',pin(cb)))
 selfbytes=Path(__file__).read_bytes();read(Path(__file__),pin(selfbytes))
 assert {p.name for p in a.main_root.glob('*.py')}==set(contract['main_modules'])
 original={n:read(a.main_root/n,w)for n,w in contract['main_modules'].items()};outputs={};inverses=[]
 for name,w in contract['qualified_modules'].items():
  assert Path(name).name==name and name.endswith('.py')
  if name in contract['patches']:
   spec=contract['patches'][name];patch=json.loads(read(root/spec['path'],spec));old=original[name];aa=old.decode().splitlines(keepends=True)
   assert patch['original']==pin(old)and patch['merged']=={k:w[k]for k in('bytes','sha256')}
   for edit in reversed(patch['edits']):
    assert aa[edit['old_start']:edit['old_end']]==edit['old'];aa[edit['old_start']:edit['old_end']]=edit['new']
   b=''.join(aa).encode();inverse=b.decode().splitlines(keepends=True)
   for edit in reversed(patch['edits']):
    assert inverse[edit['new_start']:edit['new_end']]==edit['new'];inverse[edit['new_start']:edit['new_end']]=edit['old']
   assert ''.join(inverse).encode()==old;inverses.append({'module':name,'full_inverse_exact':True,'old':pin(old),'new':pin(b)})
  elif name in original:b=original[name]
  else:
   spec=contract['additions'][name];b=read(root/spec['path'],spec);inverses.append({'module':name,'inverse':'delete_added_file','old_absent':True,'new':pin(b)})
  assert pin(b)=={k:w[k]for k in('bytes','sha256')};outputs[name]=b
 assert len(original)==12 and len(outputs)==13 and len(contract['patches'])==4 and len(contract['additions'])==1
 for path,row in seen.items():
  q=Path(path);assert row['pin']==pin(q.read_bytes())and row['physical']=={k:str(getattr(q.lstat(),k))for k in row['physical']}
 a.output.mkdir(parents=True,exist_ok=False)
 def write(rel,b):
  q=a.output/rel;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
  q.chmod(0o444)
 for name,b in outputs.items():write('client/heptatorch/'+name,b)
 for name,b in original.items():write('inverse/main12/'+name,b)
 report={'status':'PASS_EXACT_QUALIFIED13_SOURCE_MATERIALIZATION','main_ref':contract['main_ref'],'main_modules':contract['main_modules'],'qualified_modules':contract['qualified_modules'],'changed_modules':sorted(contract['patches']),'added_modules':sorted(contract['additions']),'all13_match_existing_310f_qualified_client':True,'full_inverse_records':inverses,'all12_main_originals_preserved':True,'all_input_bytes_and_current9_unchanged':True,'native_executed':False,'Torch_executed':False,'new_runtime_qualification_claimed':False,'default_changed':False,'Git_refs_changed':False}
 write('report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
 print(json.dumps({'status':report['status'],'client':str(a.output/'client/heptatorch'),'changed_modules':report['changed_modules'],'added_modules':report['added_modules'],'default_changed':False},sort_keys=True))
if __name__=='__main__':main()
