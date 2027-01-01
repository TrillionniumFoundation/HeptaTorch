#!/usr/bin/env python3
"""Lossless custody of complete named actual roots; no native or model execution."""
import base64,binascii,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
H=Path(__file__).resolve().parent;S=H/'metadata-rebind-second-refusal-v1';OUT=H/'custody-rebind-native12-v2'
ROOTS={'actual-native12-rebind-v1':H/'actual-native12-rebind-v1',**{'diagnostic/'+n:S/n for n in('legal-prefix-native-v1','legal-prefix-process-v1','original-VM-v1','original-VM-process-v1','candidate-VM-v1','candidate-VM-process-v1','owner-difference-v1','portable-restoration-v1')}}
REQUIRED={
 'actual-native12-rebind-v1/result/REPORT.json':(1908788,'6a994c8b149e7b0b10b7f9522e51d30fe70ca52b69cb13f746bd07e908baa276'),
 'actual-native12-rebind-v1/TERMINAL.json':(9195,'dc16a36d42b21216fe77517e4a715a7faa986b3c856422912a5b3d6102385c9e'),
 'diagnostic/candidate-VM-v1/REPORT.json':(12294,'5d574a5449ab8192c9189e29ef1a4a3413190c9d29dd542867f1d0373e534f36'),
 'diagnostic/candidate-VM-process-v1/TERMINAL.json':(2296,'4a6899d277490cce02cc9e945c7db286fb23daebc02d8e232e37eec3a6af21fa'),
 'diagnostic/original-VM-v1/REPORT.json':(16070,'8cf851d02928afc04da9dba0048e00a1ca82a145ba9aecbe9b6830e8f6a1827c'),
 'diagnostic/owner-difference-v1/REPORT.json':(82869,'1fbdb85efc9df43d57868e714457c4b39ac284117b355f1099f3c557605c6198')}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 x=p.lstat();return{k:getattr(x,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def read(p):
 before=physical(p);need(stat.S_ISREG(before['st_mode'])and not p.is_symlink(),'regular original member')
 with p.open('rb')as f:b=f.read();need(f.read()==b'','whole original EOF')
 need(physical(p)==before,'same original physical identity');return b,before
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only output')
 need(p.read_bytes()==b,'whole output close/readback')
def inner_gzip(raw):
 d=zlib.decompressobj(31);sha=hashlib.sha256();count=0
 for offset in range(0,len(raw),65536):
  pending=raw[offset:offset+65536]
  while pending:
   value=d.decompress(pending,1048576);sha.update(value);count+=len(value);pending=d.unconsumed_tail
  need(not d.unused_data,'no trailing nested gzip bytes')
 last=d.flush();sha.update(last);count+=len(last);need(d.eof and not d.unused_data and not d.unconsumed_tail,'complete original gzip CRC/ISIZE/EOF')
 return dict(bytes=count,sha256=sha.hexdigest())
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();start=time.monotonic()
 need(not OUT.exists(),'fresh custody identity');OUT.mkdir();members={};census=[];populations={}
 for prefix,root in ROOTS.items():
  need(root.is_dir()and not root.is_symlink(),'fixed completed original root');files=sorted(p for p in root.rglob('*')if p.is_file());populations[prefix]=sorted(str(p.relative_to(root))for p in files)
  need(files and not any(p.is_symlink()for p in root.rglob('*')),'all complete members without symlink')
  for p in files:
   name=prefix+'/'+str(p.relative_to(root));q=PurePosixPath(name);need(not q.is_absolute()and '..'not in q.parts and '\\'not in name and name not in members,'unique normalized member');raw,ph=read(p);members[name]=raw
   if name in REQUIRED:need((len(raw),hashlib.sha256(raw).hexdigest())==REQUIRED[name],'fixed raw execution record')
   row=dict(path=name,original_path=str(p),content=pin(raw),physical=ph)
   if name.endswith('.gz'):row['whole_nested_gzip_decoded']=inner_gzip(raw)
   census.append(row)
 need(set(REQUIRED)<=set(members),'all complete required original execution records');archive=OUT/'COMPLETE_ORIGINAL_RECORDS.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  for row in census:
   info=zipfile.ZipInfo(row['path'],(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=(stat.S_IMODE(row['physical']['st_mode'])|stat.S_IFREG)<<16;z.writestr(info,members[row['path']],compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 zipraw=archive.read_bytes();need(zipraw[-22:-18]==b'PK\x05\x06'and struct.unpack_from('<H',zipraw,len(zipraw)-2)[0]==0,'complete no-comment archive EOF');restore=OUT/'restored';restore.mkdir()
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();need([x.filename for x in infos]==[r['path']for r in census],'exact complete central population');local_end=0
  for info,row in zip(infos,census):
   need(info.header_offset==local_end and not info.flag_bits and info.compress_type==8,'contiguous exact ZIP carrier entries');at=info.header_offset;need(zipraw[at:at+4]==b'PK\x03\x04','complete local header');nl,el=struct.unpack_from('<HH',zipraw,at+26);body=at+30+nl+el;end=body+info.compress_size;need(zipraw[at+30:at+30+nl].decode()==row['path'],'same complete local/central name')
   d=zlib.decompressobj(-15);raw=d.decompress(zipraw[body:end])+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'complete raw DEFLATE EOF');need(raw==z.read(info)==members[row['path']]and pin(raw)==row['content']and len(raw)==info.file_size and binascii.crc32(raw)&0xffffffff==info.CRC,'complete archive CRC/SHA/Git/body')
   target=restore/row['path'];put(target,raw);os.chmod(target,stat.S_IMODE(row['physical']['st_mode']));os.utime(target,ns=(row['physical']['st_mtime_ns'],row['physical']['st_mtime_ns']));need(target.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==stat.S_IMODE(row['physical']['st_mode'])and target.stat().st_mtime_ns==row['physical']['st_mtime_ns'],'independent restored body/mode/mtime');local_end=end
  need(local_end==z.start_dir,'local bodies end at central table');need(z.testzip()is None,'independent ZipFile CRC')
 parts=[]
 for i,offset in enumerate(range(0,len(zipraw),65536)):
  raw=zipraw[offset:offset+65536];b=enc(dict(schema='heptatorch.complete-custody.transport-part.v1',index=i,offset=offset,**pin(raw),base64=base64.b64encode(raw).decode()));name='parts/part-%04d.json'%i;put(OUT/name,b);parts.append(dict(path=name,index=i,offset=offset,content=pin(b),decoded=pin(raw)))
 need(b''.join(base64.b64decode(json.loads((OUT/r['path']).read_bytes())['base64'],validate=True)for r in parts)==zipraw,'whole transport inverse')
 for prefix,root in ROOTS.items():need(sorted(str(p.relative_to(root))for p in root.rglob('*')if p.is_file())==populations[prefix],'same complete original population')
 for row in census:
  raw,ph=read(Path(row['original_path']));need(raw==members[row['path']]and ph==row['physical'],'all original bytes and nine physical fields unchanged')
 used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=10 and elapsed<15,'original pure custody limits')
 index=dict(schema='heptatorch.scoped-rebind.complete-original-custody.v1',roots={k:str(v)for k,v in ROOTS.items()},archive=pin(zipraw),complete_members=len(census),expanded_bytes=sum(len(v)for v in members.values()),members=census,parts=parts,all_original_roots_complete=True,all_nine_original_fields_unchanged=True,independent_restore_complete=True,physical_identities_not_inherited=True,original_failures_not_relabelled=True)
 put(OUT/'INDEX.json',enc(index));report=dict(status='PASS_COMPLETE_SELECTED_ROOTS_ARCHIVE_TRANSPORT_AND_RESTORE',archive=pin(zipraw),members=len(census),expanded_bytes=index['expanded_bytes'],parts=len(parts),whole_nested_gzip_count=sum('whole_nested_gzip_decoded'in x for x in census),index=pin(enc(index)),original_files_mutated=False,source_VM_native_Torch_executed=False,CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU=10,wall=15,AS=268435456));put(OUT/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
