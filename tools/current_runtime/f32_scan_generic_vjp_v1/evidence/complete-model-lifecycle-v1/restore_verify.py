from pathlib import Path, PurePosixPath
import argparse,base64,hashlib,io,json,os,tarfile
ROOT=Path(__file__).resolve().parent
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def main():
 if not __debug__:raise RuntimeError('assertions must remain enabled')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path);args=p.parse_args()
 transfer=json.loads((ROOT/'transfer-index.json').read_bytes())
 chunks=[]
 for row in transfer['parts']:
  part=(ROOT/row['path']).read_bytes();assert pin(part)=={k:row[k] for k in ('bytes','sha256')};chunks.append(part)
 encoded=b''.join(chunks);assert pin(encoded)==transfer['base64'];archive=base64.b64decode(encoded,validate=True)
 assert base64.b64encode(archive)==encoded and pin(archive)==transfer['archive']
 index_raw=(ROOT/'archive-index.json').read_bytes();assert pin(index_raw)==transfer['archive_index'];index=json.loads(index_raw)
 expected={r['path']:r for r in index['members']};assert len(expected)==transfer['source_members'];seen=set();total=0
 if args.output:args.output.mkdir(parents=True,exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(archive),mode='r:xz') as tar:
  for member in tar:
   path=PurePosixPath(member.name)
   assert member.isfile() and not path.is_absolute() and '..' not in path.parts and member.name not in seen
   seen.add(member.name);stream=tar.extractfile(member);assert stream is not None;raw=stream.read()
   if member.name=='archive-index.json':assert raw==index_raw and member.mode==0o644
   else:
    row=expected[member.name];assert member.mode==row['mode'] and pin(raw)=={k:row[k] for k in ('bytes','sha256')};total+=len(raw)
   if args.output:
    target=args.output.joinpath(*path.parts);target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb') as output:output.write(raw)
    os.chmod(target,member.mode)
 assert seen==set(expected)|{'archive-index.json'} and len(seen)==transfer['archive_members']
 assert total==transfer['complete_source_bytes']==index['total_member_bytes']
 print(json.dumps({'status':'PASS_COMPLETE_EVIDENCE_ARCHIVE_BYTES_AND_MODES','members':len(seen),'source_bytes':total,'archive':transfer['archive'],'native_runs_replayed':False,'restored':args.output is not None},sort_keys=True))
if __name__=='__main__':main()
