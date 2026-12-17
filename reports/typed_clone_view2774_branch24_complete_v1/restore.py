"""Restore all1826 branch24 originals from the fixed archive without reading original roots or starting a child."""
import argparse,hashlib,json,lzma,os,stat,sys,tarfile
from pathlib import Path
DENIED=('/workspace/scratch/26f138161a0c/HeptaTorch-native-branch24-cloud-v12-v1','/workspace/scratch/26f138161a0c/HeptaTorch-native-branch24-cloud-v12-pure-v1','/workspace/scratch/26f138161a0c/HeptaTorch-native-branch24-cloud-v12-pure-v2','/workspace/scratch/26f138161a0c/HeptaTorch-native-branch24-cloud-v12-pure-pristine-v1')
audit_counts=dict(process=0,Torch=0,original_payload=0)
def audit(event,args):
 if event=='subprocess.Popen' or event in ('os.system','os.exec') or event.startswith(('os.spawn','os.posix_spawn','os.fork')):
  audit_counts['process']+=1;raise RuntimeError('independent restore cannot start processes')
 if event=='import' and str(args[0]).split('.')[0]=='torch':
  audit_counts['Torch']+=1;raise RuntimeError('restore cannot import Torch')
 if event=='open' and isinstance(args[0],(str,bytes)):
  p=os.path.abspath(os.fsdecode(args[0]))
  if any(p==x or p.startswith(x+'/') for x in DENIED):
   audit_counts['original_payload']+=1;raise RuntimeError('restore cannot read old originals')
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def hash_file(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
p=argparse.ArgumentParser();p.add_argument('--packet',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
arc=a.packet/'complete.tar.xz';idx=a.packet/'archive-index.json'
need(hash_file(arc)==dict(bytes=1710832,sha256='f9f194c64308c02ff370f8dbdec9f055dd66ae3bc7c7d2e8b6302b7f1818a5b3'),'whole fixed compressed archive')
need(hash_file(idx)==dict(bytes=822062,sha256='342d30ba87b52dbea764bb750fd3af3c67f49eb8addebebcbcd59a3c729d1979'),'whole fixed original index')
index=json.loads(idx.read_bytes());need(index['file_count']==len(index['files'])==1826 and index['whole_bytes']==sum(x['bytes'] for x in index['files'].values())==77661276,'complete original census')
members={}
for original,row in index['files'].items():
 need(row['member'] not in members and row['member'].startswith('files/') and len(Path(row['member']).parts)==2,'unique full payload member')
 members[row['member']]=(original,row)
a.output.mkdir(parents=True,exist_ok=False);out=a.output/'originals';out.mkdir()
seen=set();restored={};embedded=False
with lzma.LZMAFile(arc,'rb') as decoded:
 with tarfile.open(fileobj=decoded,mode='r|') as tar:
  for item in tar:
   need(item.isfile() and item.name not in seen,'exact ordinary unique member');seen.add(item.name)
   if item.name=='archive-index.json':
    raw=tar.extractfile(item).read();need(raw==idx.read_bytes() and item.mode==0o644,'complete embedded index bytes and mode');embedded=True;continue
   need(item.name in members,'indexed original only')
   original,row=members[item.name];need(item.size==row['bytes'] and item.mode==row['mode'],'exact archived original bytes and mode')
   target=out/Path(item.name).name;h=hashlib.sha256();n=0
   with tar.extractfile(item) as source,target.open('xb') as dest:
    while True:
     b=source.read(1048576)
     if not b:break
     n+=len(b);h.update(b);dest.write(b)
   target.chmod(row['mode'])
   need(n==row['bytes'] and h.hexdigest()==row['sha256'] and hash_file(target)==dict(bytes=n,sha256=h.hexdigest()) and stat.S_IMODE(target.stat().st_mode)==row['mode'],'every restored original byte and mode')
   restored[original]=dict(row,restored_path=str(target))
  need(not decoded.read().strip(b'\0'),'TAR padding through full XZ EOF')
need(embedded and seen==set(members)|{'archive-index.json'} and len(restored)==1826,'complete archive fully consumed')
need(all(v==0 for v in audit_counts.values()),'zero original payload/process/Torch audit')
report=dict(schema='heptatorch.branch24.independent-all1826-restore.v1',status='PASS_COMPLETE1826_ORIGINAL_BYTES_AND_MODES',files=1826,whole_bytes=77661276,archive=hash_file(arc),index=hash_file(idx),originals=restored,audit=audit_counts,compressed_EOF=True,old_original_payload_read=False,original_failed_pure_and_foreign_pyc_preserved=True)
(a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('status','files','whole_bytes','audit','compressed_EOF')},sort_keys=True))

