#!/usr/bin/env python3
"""Reassemble all fixed original Half records and verify every member without running their code."""
import argparse,gzip,hashlib,io,json,lzma,stat,zipfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--input',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 transport=json.loads((args.input/'archive-transport.json').read_bytes())
 need(transport['status']=='PASS_COMPLETE_ARCHIVE_BOUNDED_GIT_BLOB_TRANSPORT_NO_REF_CHANGE'and len(transport['chunks'])==6,'original transport population')
 pieces=[];offset=0
 for index,row in enumerate(transport['chunks']):
  need(row['offset']==offset and row['name']=='complete.zip.xz.%03d'%index and row['complete_remote_readback'],'all original ordered intervals')
  data=(args.input/'archive'/row['name']).read_bytes();need(pin(data)=={k:row[k]for k in ('bytes','sha256')}and git(data)==row['git_sha'],'all complete fixed Git blob bytes')
  pieces.append(data);offset+=len(data)
 packed=b''.join(pieces);need(pin(packed)==transport['transport']==dict(bytes=5420320,sha256='10bf4ae07459b4e57beb8ac9fd523772bf9f7653afa3bf3c5142d37ca546af07'),'whole original transport envelope')
 decoder=lzma.LZMADecompressor();raw=decoder.decompress(packed);need(decoder.eof and not decoder.unused_data and pin(raw)==transport['original']==dict(bytes=9111290,sha256='f122f1cd31e95699c82e441dce562eef1e302dda107334d9fcc9e56358226516'),'complete original ZIP and strict XZ EOF')
 need(not args.output.exists(),'fresh restore destination');args.output.mkdir(parents=True)
 (args.output/'complete.zip').write_bytes(raw)
 owner_count=0;owner_bytes=0;total=0;owner_pins={}
 with zipfile.ZipFile(io.BytesIO(raw))as archive:
  manifest_raw=archive.read('manifest.json');need(pin(manifest_raw)==dict(bytes=3421256,sha256='021a24038fd8226cf131af7da031882583012f0101c2d077c570d33bd7c75262'),'entire original manifest')
  manifest=json.loads(manifest_raw);files=manifest['files'];names=archive.namelist()
  need(len(files)==7284 and len(names)==len(set(names))==7285 and set(names)=={'manifest.json',*('files/'+name for name in files)},'entire original member population')
  (args.output/'manifest.json').write_bytes(manifest_raw)
  for name,row in files.items():
   path=PurePosixPath(name);need(not path.is_absolute()and '..'not in path.parts and str(path)==name,'ordinary relative archive member')
   info=archive.getinfo('files/'+name);need(not info.is_dir()and stat.S_ISREG(info.external_attr>>16),'regular member without symlink')
   data=archive.read(info);need(pin(data)=={k:row[k]for k in ('bytes','sha256')}and stat.S_IMODE(info.external_attr>>16)==row['mode'],'every member CRC, EOF, SHA, and mode')
   target=args.output/'files'/name;target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb')as stream:stream.write(data)
   target.chmod(row['mode']);need(target.read_bytes()==data,'every restored byte')
   total+=len(data)
   if '/actual/owners/'in name:
    payload=gzip.decompress(data);need(hashlib.sha256(payload).hexdigest()==path.name.removesuffix('.bin.gz'),'every entire original Owner payload and gzip EOF')
    owner_count+=1;owner_bytes+=len(payload);owner_pins[name]=pin(payload)
  need(total==56868138 and owner_count==5346 and owner_bytes==3735584256,'complete retained payload counts')
 root=args.output/'files';reference=json.loads((root/'reference/report.json').read_bytes())
 need(reference['status']=='PASS_FIXED_TORCH_F16_EMPTY348_OBSERVATIONS_ONLY'and reference['cases_count']==len(reference['cases'])==348,'entire original actual Torch reference')
 populations={}
 for label,count,frames,snapshots,report_sha in (
  ('debug24',24,456,1224,'e55536cc84f2aed96e7f84c40568ab67d14d4084b6c75864f96ab776f19410d8'),
  ('full348',348,6612,17748,'a21dc972fb1187145e743978192a469850e2ca6fd6fcc57d666d219a1f22957d')):
  path=root/'native'/label;report_raw=(path/'actual/report.json').read_bytes();report=json.loads(report_raw)
  need(hashlib.sha256(report_raw).hexdigest()==report_sha and report['cases']==report['planned_cases']==len(report['results'])==count and report['frames']==frames and report['owner_snapshots']==snapshots and not report['failures'],'all original finite native results')
  need((path/'binding-before.json').read_bytes()==(path/'binding-after.json').read_bytes()and hashlib.sha256((path/'binding-before.json').read_bytes()).hexdigest()=='c4ba4a1614427d79a666483bb8ef31cf712f869966882639de96d9cc7826b5de','same complete original cold binding')
  observed=json.loads((path/'actual/owner-snapshots.json').read_bytes());need(len(observed)==snapshots,'all original Owner observations')
  for row in observed:
   name='native/'+label+'/actual/owners/'+row['sha256']+'.bin.gz';need(owner_pins[name]=={k:row[k]for k in ('bytes','sha256')},'every original Owner observation binds full payload')
  for row in report['results']:
   original_index=row['original_reference_row']+(228 if row['population']==120 else 0)
   need(row['reference']==reference['cases'][original_index],'whole actual reference row remains unchanged')
  populations[label]=dict(cases=count,frames=frames,owner_snapshots=snapshots)
 result=dict(status='PASS_COMPLETE_HALF348_ORIGINAL_ARCHIVE_RESTORE_AND_READBACK',files=7284,total_original_bytes=total,unique_owner_files=owner_count,complete_unique_owner_payload_bytes=owner_bytes,populations=populations,numerical_reexecution=False,independent_physical_protocol_replay_performed=False,full_pytorch_rewrite_complete=False)
 (args.output/'readback.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
