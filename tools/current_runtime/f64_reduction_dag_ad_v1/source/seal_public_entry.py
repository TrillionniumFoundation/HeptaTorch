"""Preserve all actual public-entry files using existing originals plus new bytes."""
import argparse,base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encode(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ['packet','manifest','entry','control','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 base=json.loads(a.manifest.read_bytes());known={}
 for r in base['files']:known.setdefault((r['sha256'],r['bytes'],r['mode']),r['member'])
 rows=[];atoms={}
 for label,root in [('entry',a.entry),('control',a.control)]:
  for path in sorted(root.rglob('*')):
   if not path.is_file():continue
   before=physical(path);raw=path.read_bytes();assert before==physical(path);h=pin(raw);mode=stat.S_IMODE(path.stat().st_mode);key=(h['sha256'],h['bytes'],mode)
   if key in known:backing={'kind':'main-archive','member':known[key]}
   else:
    member='new/'+h['sha256']+'.'+str(mode);backing={'kind':'new','member':member}
    if member in atoms:assert atoms[member]['raw']==raw
    else:atoms[member]={'raw':raw,'mode':mode}
   rows.append({'member':label+'/'+str(path.relative_to(root)),'path':str(path),'mode':mode,**h,'physical':before,'backing':backing})
 manifest={'schema':'heptatorch.complete-public-entry-files.v1','files':rows,'files_count':len(rows),'file_bytes':sum(r['bytes'] for r in rows),'new_atoms':len(atoms),'main_manifest':pin(a.manifest.read_bytes()),'original_physical_identity_inherited':False}
 mr=encode(manifest);archive_path=a.output/'public-entry-evidence.tar.xz'
 with archive_path.open('xb') as output:
  with lzma.LZMAFile(output,'w',preset=1) as zipped:
   with tarfile.open(fileobj=zipped,mode='w|',format=tarfile.PAX_FORMAT) as tar:
    def add(name,raw,mode):
     i=tarfile.TarInfo(name);i.size=len(raw);i.mode=mode;i.mtime=0;tar.addfile(i,io.BytesIO(raw))
    add('manifest.json',mr,0o644)
    for name,item in sorted(atoms.items()):add(name,item['raw'],item['mode'])
  output.flush();os.fsync(output.fileno())
 parts=[];h=hashlib.sha256()
 with archive_path.open('rb') as f:
  while b:=f.read(120000):
   h.update(b);name='public-entry/parts/'+str(len(parts)).zfill(4)+'.xz.b64';raw=base64.b64encode(b)+b'\n';write(a.packet/name,raw);parts.append({'path':name,**pin(raw),'decoded_bytes':len(b)})
 index={'archive':{'bytes':archive_path.stat().st_size,'sha256':h.hexdigest()},'manifest':pin(mr),'files_count':len(rows),'file_bytes':manifest['file_bytes'],'new_atoms':len(atoms),'parts':parts,'main_manifest':manifest['main_manifest']}
 write(a.packet/'public-entry/index.json',encode(index));write(a.output/'manifest.json',mr)
 write(a.packet/'public-entry/report.json',(a.entry/'report.json').read_bytes());write(a.packet/'public-entry/terminal.json',(a.control/'terminal.json').read_bytes())
 for r in rows:
  q=Path(r['path']);assert physical(q)==r['physical'];assert pin(q.read_bytes())=={k:r[k] for k in ('bytes','sha256')}
 report={'status':'PASS_COMPLETE_PUBLIC_ENTRY_CUSTODY_SEAL','files':len(rows),'bytes':manifest['file_bytes'],'new_atoms':len(atoms),'archive':index['archive'],'parts':len(parts),'all_original_inputs_unchanged':True,'runtime_reexecuted':False}
 write(a.output/'report.json',encode(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
