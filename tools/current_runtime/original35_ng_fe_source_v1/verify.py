"""Restore and verify every complete original in this source-only packet."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,lzma,tarfile
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def restore(destination):
 destination=Path(destination);destination.mkdir(parents=True,exist_ok=False)
 index=json.loads((HERE/'archive-index.json').read_bytes());chunks=[]
 for row in index['parts']:
  raw=(HERE/row['path']).read_bytes();need(identity(raw)==row['text'],'whole encoded part');chunks.append(base64.b64decode(raw,validate=True))
 packed=b''.join(chunks);need(identity(packed)==index['container'],'whole XZ container')
 dec=lzma.LZMADecompressor();raw=dec.decompress(packed);need(dec.eof and not dec.unused_data,'complete XZ EOF');need(identity(raw)==index['tar'],'whole tar bytes')
 expected={r['path']:r for r in index['members']};seen=set()
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as archive:
  for member in archive:
   name=member.name;p=PurePosixPath(name);need(member.isfile()and not p.is_absolute()and '..'not in p.parts and name not in seen and name in expected,'safe unique regular member')
   b=archive.extractfile(member).read();row=expected[name];need(identity(b)==row['identity']and member.mode==row['mode'],'complete original bytes/mode '+name)
   out=destination.joinpath(*p.parts);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b);out.chmod(member.mode);need(out.read_bytes()==b,'whole restored readback');seen.add(name)
 need(seen==set(expected),'all complete originals');return dict(status='PASS_COMPLETE_FE_SOURCE_PACKET_RESTORATION',members=len(seen),original_bytes=sum(r['identity']['bytes']for r in expected.values()),native_executed=False,source_admission_reexecuted=False)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--restore',required=True);a.add_argument('--report',required=True);args=a.parse_args();report=restore(args.restore);Path(args.report).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
