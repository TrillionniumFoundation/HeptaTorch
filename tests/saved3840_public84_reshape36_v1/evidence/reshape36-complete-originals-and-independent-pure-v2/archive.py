#!/usr/bin/env python3
"""Archive complete original public AD84/reshape36 results without running a producer."""
from pathlib import Path
import argparse,base64,gzip,hashlib,json,lzma,os,stat,sys
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in('ad84','reshape36','ad-stage','reshape-stage','ad-reference','reshape-reference','output'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--expected-outers',type=Path,required=True)
 p.add_argument('--only',choices=('ad84','reshape36'))
 for k in('pure','pure-stage'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();out=a.output.absolute();need(not out.exists(),'new immutable archive directory');os.umask(0o022)
 expected=json.loads(a.expected_outers.read_bytes());records=[];seen=set();physical={};sources=[]
 def read(path):
  s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1,'whole regular one-link original')
  b=path.read_bytes();need(len(b)==s.st_size and ident(s)==ident(path.lstat()),'whole stable original')
  q=dict(**pin(b),mode=stat.S_IMODE(s.st_mode),physical=ident(s));key=str(path.resolve())
  if key in physical:need(physical[key]==q,'same physical original on repeated read')
  physical[key]=q;return b,q
 def add(path,name):
  rel=Path(name);need(not rel.is_absolute()and'..'not in rel.parts and rel.as_posix()==name and name not in seen,'unique bounded archive member');seen.add(name)
  b,q=read(path);records.append(dict(path=name,**q,base64=base64.b64encode(b).decode()));sources.append((path,q))
 def tree(root,prefix):
  root=root.resolve(strict=True);need(root.is_dir()and not root.is_symlink(),'existing original root')
  children=sorted(root.rglob('*'))
  need(not any(x.is_symlink()for x in children),'no source/output symlinks')
  for path in children:
   if path.is_file():add(path,prefix+'/'+path.relative_to(root).as_posix())
 outcomes={}
 for label,root,stage,reference,cases in(('ad84',a.ad84,a.ad_stage,a.ad_reference,84),('reshape36',a.reshape36,a.reshape_stage,a.reshape_reference,36)):
  if a.only is not None and label!=a.only:continue
  raw,_=read(root/'report.json');need(pin(raw)==expected[label]['outer'],'entire actual immutable outer before archive')
  outer=json.loads(raw);outcomes[label]=dict(status=outer['status'],outer=pin(raw),cases=outer.get('cases'),differences=outer.get('differences'),native_report=outer.get('native_report'),strict_report=outer.get('strict_report'))
  need(outer['original_phase_seconds']==1200 and outer['original_outer_seconds']==3600 and outer['all_stage_inputs_rechecked'],'preserved original guards and input recheck')
  for row in outer['phases']:
   need(row['name']in('source','native','strict')and row['process']['timeout_seconds']==1200,'all original phase identities and budgets')
  if 'native_report'in outer:
   b,_=read(root/'native/report.json');need(pin(b)==outer['native_report']and json.loads(b)['cases']==cases,'full native population and identity')
  if 'strict_report'in outer:
   b,_=read(root/'strict/report.json');need(pin(b)==outer['strict_report']and json.loads(b)['cases']==cases,'full strict population and identity')
  tree(root,label+'/actual');tree(stage,label+'/package');add(reference,label+'/fixed-reference-complete-originals.tar.gz')
 need(a.only=='reshape36','explicit original36 and its pure successor only')
 pure_raw,_=read(a.pure/'report.json');need(pin(pure_raw)==dict(bytes=2737,sha256='cb65d2d2603faa9c55c28d41fcc15957a79d61855c9563c04ec7e54bf67b95b1'),'whole immutable9779 pure result')
 pure=json.loads(pure_raw);native_raw,_=read(a.reshape36/'native/report.json');strict_raw,_=read(a.pure/'strict/report.json')
 need(pure['status']=='PASS_WHOLE_ORIGINAL36_AFTER_EXACT3840_SOURCE_BINDING'and pure['actual']==pin(native_raw)==dict(bytes=15179957,sha256='3ea919497b549a9b9dd3ec5f2a73919f52fb6c302205034fad315836886f3c17')and pure['strict_report']==pin(strict_raw),'same original native and new pure complete records')
 need(pure['cases']==pure['passed']==36 and pure['failed']==0 and pure['fields']==2240 and pure['snapshots']==179 and pure['frames']==942 and pure['exact_refusals']==12 and not pure['native_executed']and not pure['Torch_executed']and not pure['reference_reexecuted'],'actual original whole36 strict success without repeated producer')
 tree(a.pure,'reshape36/pure-v2/actual');tree(a.pure_stage,'reshape36/pure-v2/package')
 outcomes['reshape36']['pure_successor']=dict(outer=pin(pure_raw),actual=pin(native_raw),strict=pin(strict_raw),status=pure['status'],prior_failure_preserved=True)
 add(a.expected_outers,'expected-outers.json')
 payload=enc(dict(schema='heptatorch.saved3840.original84-and36.complete-public-records.v1',files=records));compressed=gzip.compress(payload,compresslevel=9,mtime=0);xz=lzma.compress(payload,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
 for path,want in sources:
  _,actual=read(path);need(actual==want,'every entire original reread unchanged')
 out.mkdir()
 with(out/'complete-records.json.gz').open('xb')as f:f.write(compressed)
 need((out/'complete-records.json.gz').read_bytes()==compressed,'whole gzip readback')
 with(out/'complete-records.json.xz').open('xb')as f:f.write(xz)
 need((out/'complete-records.json.xz').read_bytes()==xz and lzma.decompress(xz)==payload,'whole XZ CRC64 and original payload')
 summary=dict(status='PASS_COMPLETE_ORIGINAL_PUBLIC_RECORDS_ARCHIVED',files=len(records),gzip=pin(compressed),xz=pin(xz),uncompressed=pin(payload),outcomes=outcomes,files_manifest=[{k:v for k,v in r.items()if k!='base64'}for r in records],all_original_files_reread_whole=True,archive_scope='complete original9645 failed chain including all36 actual native cases, original120 source stage, complete fixed24 reference archive, and complete9779 pure-success outputs with its immutable18 source stage',native_or_Torch_executed=False,new_numeric_qualification_granted=False)
 with(out/'report.json').open('xb')as f:f.write(enc(summary))
 print(json.dumps({k:v for k,v in summary.items()if k!='files_manifest'},sort_keys=True),flush=True)
if __name__=='__main__':main()
