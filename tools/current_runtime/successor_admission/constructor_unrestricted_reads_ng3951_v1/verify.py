"""Restore every complete original and optionally re-run the unchanged theorem."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,json,lzma,os,re,subprocess,sys,tarfile,time

HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def safe(name):
 p=PurePosixPath(name);assert not p.is_absolute()and '..'not in p.parts and p.as_posix()==name
 return p
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--replay',action='store_true');args=p.parse_args()
 assert __debug__;started=time.monotonic();out=args.output;out.mkdir(parents=True,exist_ok=False)
 config=json.loads((HERE/'container.json').read_text());assert config['schema']=='heptatorch.ng-constructor-unrestricted-complete-container.v1'
 archive=out/'complete-originals.tar.xz';h=hashlib.sha256();n=0
 with archive.open('xb')as f:
  for row in config['parts']:
   safe(row['path']);encoded=(HERE/row['path']).read_bytes();assert pin(encoded)==row['encoded'];raw=base64.b64decode(encoded,validate=True);assert pin(raw)==row['decoded'];f.write(raw);h.update(raw);n+=len(raw)
 assert dict(bytes=n,sha256=h.hexdigest())==config['archive']
 # Independently require exactly one complete CRC64 XZ stream; trailing bytes
 # and concatenated streams are rejected even if a tar reader would stop early.
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw_h=hashlib.sha256();raw_n=0
 with archive.open('rb')as f:
  while chunk:=f.read(65536):
   assert not dec.eof
   clear=dec.decompress(chunk);raw_h.update(clear);raw_n+=len(clear)
   assert not dec.unused_data
 assert dec.eof and dec.check==lzma.CHECK_CRC64
 restored=out/'restored';restored.mkdir();index=None;seen=set();total=0
 with tarfile.open(archive,'r|xz')as t:
  for member in t:
   assert member.isfile();raw=t.extractfile(member).read()
   if index is None:
    assert member.name=='index.json'and pin(raw)==config['index'];index=json.loads(raw);(out/'index.json').write_bytes(raw)
    assert index['schema']=='heptatorch.ng-constructor-unrestricted-complete-originals.v1'
    paths=[x['path']for x in index['members']];assert len(paths)==len(set(paths))==config['members']
    objects={}
    for row in index['members']:
     safe(row['path']);objects.setdefault(row['sha256'],[]).append(row)
    assert len(objects)==config['unique_objects']
    continue
   assert member.name.startswith('objects/');digest=member.name[8:];assert re.fullmatch('[0-9a-f]{64}',digest)and digest in objects and digest not in seen
   assert hashlib.sha256(raw).hexdigest()==digest;seen.add(digest)
   for row in objects[digest]:
    assert pin(raw)=={k:row[k]for k in('bytes','sha256')};dst=restored/row['path'];dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.open('xb')as f:f.write(raw)
    os.chmod(dst,row['mode']);assert dst.read_bytes()==raw and dst.stat().st_mode&511==row['mode'];total+=len(raw)
 assert index is not None and seen==set(objects)and total==config['logical_bytes']==index['logical_bytes']
 aliases={}
 for row in index['members']:
  for name in row['original_paths']:
   identity={k:row[k]for k in('bytes','sha256','mode')};assert name not in aliases or aliases[name]==identity;aliases[name]=identity
 original=json.loads((restored/'evidence/formal/report.json').read_text())
 assert len(original['inputs'])==config['registered_inputs']==101
 for name,identity in original['inputs'].items():assert aliases[name]==identity
 for path in sorted((HERE/'source').rglob('*')):
  if path.is_file():assert path.read_bytes()==(restored/path.relative_to(HERE)).read_bytes()
 assert (HERE/'run.py').read_bytes()==(restored/'run.py').read_bytes()
 replay=None
 if args.replay:
  argv=[sys.executable,'-I','-B',str(restored/'run.py'),'--basis',str(restored/'inputs/basis'),'--artifact',str(restored/'inputs/native'),'--modules',str(restored/'source/modules'),'--population',str(restored/'inputs/population'),'--projection',str(restored/'source/projection'),'--previous-proof',str(restored/'inputs/previous-constructor-proof.json'),'--output',str(out/'replay')]
  dump(out/'replay-request.json',dict(argv=argv,timeout_seconds=1200,native_executed=False));t=time.monotonic()
  with (out/'replay.stdout').open('xb')as o,(out/'replay.stderr').open('xb')as e:
   result=subprocess.run(argv,stdout=o,stderr=e,timeout=1200)
  replay=dict(exit_code=result.returncode,elapsed_seconds=time.monotonic()-t,stdout=pin((out/'replay.stdout').read_bytes()),stderr=pin((out/'replay.stderr').read_bytes()))
  dump(out/'replay-terminal.json',replay);assert result.returncode==0 and not(out/'replay.stderr').read_bytes()
  for row in original['files']:
   raw=(out/'replay'/row['path']).read_bytes();assert pin(raw)=={k:row[k]for k in('bytes','sha256')}and raw==(restored/'evidence/formal'/row['path']).read_bytes()
  replay['all_four_complete_proof_control_outputs_byte_identical']=True
 report=dict(status='PASS_COMPLETE_CUSTODY_AND_UNCHANGED_PROOF_REPLAY'if replay else'PASS_COMPLETE_CUSTODY',members=len(index['members']),logical_bytes=total,unique_objects=len(objects),registered_inputs=101,archive=config['archive'],raw_tar=dict(bytes=raw_n,sha256=raw_h.hexdigest()),single_crc64_xz=True,replay=replay,native_executed=False,source33_qualified=False,elapsed_seconds=time.monotonic()-started)
 dump(out/'report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
