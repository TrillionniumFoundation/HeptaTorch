"""Restore every original archive member without executing the HIA application."""
from pathlib import Path,PurePosixPath
import argparse,base64,gzip,hashlib,io,json,tarfile
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(ok,why):
 if not ok:raise ValueError(why)
def relative(s):
 p=PurePosixPath(s);need(not p.is_absolute()and '..'not in p.parts and str(p)==s,'canonical relative path');return p
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--packet',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 mraw=(a.packet/'manifest.json').read_bytes();m=json.loads(mraw);need(m['archive_count']==len(m['archives'])==9,'all nine complete stages');rows=[]
 for record in m['archives']:
  parts=[];offset=0
  for part in record['parts']:
   encoded=(a.packet/relative(part['path'])).read_bytes();need(pin(encoded)==part['encoded'],'whole encoded part')
   raw=base64.b64decode(encoded,validate=True);need(base64.b64encode(raw)==encoded and pin(raw)==part['decoded']and part['offset']==offset,'whole decoded contiguous part');parts.append(raw);offset+=len(raw)
  archive=b''.join(parts);need(pin(archive)==record['archive'],'complete compressed original archive')
  iraw=(a.packet/relative(record['index']['path'])).read_bytes();rraw=(a.packet/relative(record['result']['path'])).read_bytes()
  need(pin(iraw)=={k:record['index'][k]for k in('bytes','sha256')}and pin(rraw)=={k:record['result'][k]for k in('bytes','sha256')},'complete original index and result')
  index=json.loads(iraw);result=json.loads(rraw);need(index['archive']==record['archive']==result['archive'],'original archive binding')
  need(index['complete_member_readback']and index['complete_population_unchanged']and result['status']==record['status'],'preserved original archive outcome')
  expanded=gzip.decompress(archive);out=a.output/record['name'];out.mkdir();seen=[];total=0;expected=index['members']
  with tarfile.open(fileobj=io.BytesIO(expanded),mode='r:')as tar:
   for member in tar:
    need(len(seen)<len(expected),'no extra original member');want=expected[len(seen)]
    need(member.isfile()and member.name==want['path']and member.mode==want['mode'],'original regular member order and mode')
    raw=tar.extractfile(member).read();need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'complete original member')
    target=out/relative(member.name);target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb')as f:f.write(raw)
    target.chmod(member.mode);need(target.read_bytes()==raw and target.stat().st_mode&0o777==member.mode,'complete restored bytes and mode')
    seen.append(member.name);total+=len(raw)
  need(len(set(seen))==len(seen)==index['member_count']==record['members']and total==index['original_bytes'],'entire original population')
  rows.append(dict(name=record['name'],archive=record['archive'],members=len(seen),original_bytes=total,status=record['status']))
 need(sum(r['archive']['bytes']for r in rows)==m['archive_bytes']and sum(r['members']for r in rows)==m['original_members'],'complete nine-stage census')
 report=dict(schema='heptatorch.f64-clone-parent-view.complete-archives-restored.v1',status='PASS_ALL_ORIGINAL_BYTES_AND_MODES',manifest=pin(mraw),archives=rows,original_bytes=sum(r['original_bytes']for r in rows),original_members=sum(r['members']for r in rows),archive_bytes=m['archive_bytes'],native_executed=False,Torch_executed=False,network_accessed=False,full_pytorch_rewrite_complete=False)
 (a.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
