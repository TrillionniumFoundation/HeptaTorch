"""Restore the complete recorded H run. This decoder executes no native program."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,json,lzma,os,stat,sys,tarfile,time
SPECS={
 'originals':dict(bytes=5467400,sha256='2480aa96f750de56d76589a505cb19af7439ad8c502fccf894fa2184f6189d3b'),
 'independent':dict(bytes=239516,sha256='2b75ef5d9a72b849ac6d7297e4d56ed41d77c2a50a7ef41ca76cddd9edc6e67c'),
}
RAW=dict(bytes=272885760,sha256='78bd0e4d7670d1c203ec14f415f7cfecd2973764545fb6882281090f95db1b0c')
MANIFEST=dict(bytes=1398728,sha256='b24325bacde8bca4ba8c3248c70f73a19266de6f6967e133c971b470c6b3922d')
IMAGE=dict(bytes=13774848,sha256='393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91')
def need(v,m):
 if not v:raise ValueError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def rel(n):
 p=PurePosixPath(n);need(type(n)is str and n and not p.is_absolute()and'..'not in p.parts and'.'not in p.parts and p.as_posix()==n,'closed relative path');return p
def read(p,max_bytes=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'regular complete input')
 if max_bytes is not None:need(s.st_size<=max_bytes,'bounded input')
 b=p.read_bytes();need(identity(s)==identity(p.lstat()),'unchanged complete input');return b
def save(p,b,mode=0o644):
 need(type(mode)is int and 0<=mode<=0o777,'ordinary restored mode');p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);need(read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode,'complete restored bytes and mode')
def transport(packet,out,kind):
 root=packet/kind;spec=SPECS[kind];idx=json.loads(read(root/'transport-index.json',200000))
 need(idx['schema']=='heptatorch.fixed3924.complete-H-transport.v1'and idx['kind']==kind and idx['archive']==spec and idx['chunk_bytes']==49152,'fixed whole transport contract')
 need(len(idx['parts'])==(spec['bytes']+49151)//49152,'all transport parts')
 target=out/(kind+'.tar.xz');at=0;h=hashlib.sha256()
 with target.open('xb')as dst:
  for n,row in enumerate(idx['parts']):
   name='parts/part-%04d.json'%n;need(row['path']==name,'complete ordinal part names')
   raw=read(root/rel(name),100000);need(pin(raw)==row['encoded'],'whole encoded part')
   q=json.loads(raw);b=base64.b64decode(q['data_base64'],validate=True)
   need(q['schema']=='heptatorch.fixed3924.complete-H-part.v1'and q['kind']==kind and q['index']==n and q['offset']==at and q['raw']==pin(b),'complete exact part binding')
   need(len(b)==min(49152,spec['bytes']-at),'entire expected raw part');dst.write(b);h.update(b);at+=len(b)
  dst.flush();os.fsync(dst.fileno())
 need(dict(bytes=at,sha256=h.hexdigest())==spec and pin(read(target))==spec,'whole decoded transport')
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);rh=hashlib.sha256();rn=0
 with target.open('rb')as src:
  for c in iter(lambda:src.read(65536),b''):
   b=decoder.decompress(c);rh.update(b);rn+=len(b);need(rn<=(RAW['bytes']if kind=='originals'else 4000000),'bounded complete raw tar')
   if decoder.eof:need(not decoder.unused_data and not src.read(1),'only one exact XZ stream');break
 need(decoder.eof and decoder.check==lzma.CHECK_CRC64,'strict complete XZ checksum and EOF')
 if kind=='originals':need(dict(bytes=rn,sha256=rh.hexdigest())==RAW,'entire original raw tar')
 return target
def restore_originals(xz,out):
 cas=out/'cas';cas.mkdir();restored=out/'originals';restored.mkdir();seen=set();manifest=None;rows=None;blobs={}
 with tarfile.open(xz,'r|xz')as tar:
  for m in tar:
   need(m.isfile()and m.mode==0o644 and m.mtime==0 and m.name not in seen,'ordinary unique original CAS');seen.add(m.name);b=tar.extractfile(m).read();need(len(b)==m.size,'whole member')
   if m.name=='manifest.json':
    need(manifest is None and len(seen)==1 and pin(b)==MANIFEST,'exact first whole manifest');manifest=json.loads(b);rows=manifest['files'];save(out/'original-manifest.json',b)
    need(manifest['logical_files']==len(rows)==3544 and manifest['logical_bytes']==390521208 and manifest['unique_blobs']==2244,'complete original inventory')
   else:
    need(manifest is not None and m.name.startswith('blobs/'),'manifest then CAS');digest=m.name[6:];need(len(digest)==64 and all(c in'0123456789abcdef'for c in digest)and hashlib.sha256(b).hexdigest()==digest,'whole addressed original')
    blobs[digest]=pin(b);save(cas/digest,b,0o444)
 need(rows is not None and len(blobs)==2244 and seen=={'manifest.json'}|{'blobs/'+r['sha256']for r in rows},'complete closed CAS membership')
 need(len({r['path']for r in rows})==3544 and sum(r['bytes']for r in rows)==390521208,'complete original paths and byte population')
 ledger=[]
 for r in rows:
  name=rel(r['path']);b=read(cas/r['sha256']);need(blobs[r['sha256']]==pin(b)=={k:r[k]for k in('bytes','sha256')},'complete original bytes')
  target=restored/name;save(target,b,r['mode']);new=identity(target.stat());need(new!=r['physical'],'new restored identity')
  ledger.append(dict(path=r['path'],bytes=r['bytes'],sha256=r['sha256'],mode=r['mode'],recorded_original_physical=r['physical'],new_physical=new))
 save(out/'restoration-ledger.json',enc(dict(files=ledger,logical_files=3544,logical_bytes=390521208,qualification_transferred=False)))
 public=json.loads(read(restored/'actual/build/report.json'))
 need(public['status']=='PASS_SOURCE_NATIVE_COLD_PAIR_AND_363_CASES'and public['numerical_cases']==363 and public['tool_processes']==64 and public['units_per_build']==31 and public['compared_native_products']==34 and public['native']==IMAGE,'complete original public result')
 need(public['all_inputs_unchanged']and not public['old_physical_qualification_transferred']and not public['default_runtime_promoted']and not public['full_pytorch_rewrite_complete'],'original finite scope preserved')
 need(pin(read(restored/'actual/build/paired-readback.json'))==public['paired_report'],'whole original paired report')
 first=read(restored/'actual/build/native-first/heptatorch');second=read(restored/'actual/build/native-second/heptatorch');need(first==second and pin(first)==IMAGE,'complete two original images')
 return ledger
def restore_metadata(xz,out):
 root=out/'independent';root.mkdir();seen=set()
 with tarfile.open(xz,'r:xz')as tar:
  members=tar.getmembers();need(len(members)==9,'complete independent metadata archive')
  for m in members:
   name=rel(m.name);need(m.isfile()and m.name not in seen and m.mtime==0,'ordinary unique metadata member');seen.add(m.name);b=tar.extractfile(m).read();need(len(b)==m.size,'whole independent metadata');save(root/name,b,m.mode)
 meta=json.loads(read(root/'metadata-manifest.json'));need(meta['logical_files']==len(meta['files'])==8 and meta['logical_bytes']==3446231,'whole independent inventory')
 need(seen=={'metadata-manifest.json'}|{r['path']for r in meta['files']},'closed independent membership')
 for r in meta['files']:
  p=root/rel(r['path']);need(pin(read(p))=={k:r[k]for k in('bytes','sha256')}and stat.S_IMODE(p.stat().st_mode)==r['mode'],'whole independent bytes and modes')
 report=json.loads(read(root/'independent-restoration/report.json'));need(report['status']=='PASS_COMPLETE_LOSSLESS_TRANSPORT_AND_INDEPENDENT_RESTORATION'and report['original_files']==3544 and not report['native_or_Torch_or_network_executed']and not report['new_physical_qualification_transferred'],'preserved independent result')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use python3 -I -S -B')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--packet',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 os.umask(0o022);packet=a.packet.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 originals=transport(packet,out,'originals');metadata=transport(packet,out,'independent');ledger=restore_originals(originals,out);restore_metadata(metadata,out)
 for r in ledger:
  q=out/'originals'/r['path'];need(identity(q.stat())==r['new_physical']and pin(read(q))=={k:r[k]for k in('bytes','sha256')}and stat.S_IMODE(q.stat().st_mode)==r['mode'],'every restored original unchanged')
 report=dict(schema='heptatorch.fixed3924.complete-H-portable-restoration.v1',status='PASS_COMPLETE_PORTABLE_ORIGINAL_AND_INDEPENDENT_RESTORATION',original_files=3544,original_logical_bytes=390521208,unique_blobs=2244,independent_metadata_files=8,recorded_actual_public_cases=363,recorded_actual_native_tools=64,recorded_units_per_build=31,recorded_paired_products=34,all_restored_bytes_and_modes_checked=True,native_or_Torch_or_network_executed=False,restored_physical_qualification_transferred=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
 save(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

