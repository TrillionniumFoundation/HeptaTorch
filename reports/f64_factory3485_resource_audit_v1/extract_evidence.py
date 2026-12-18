"""Recover and verify the complete recorded source-only evidence."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,lzma,tarfile
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError('resource audit evidence: '+m)
def extract(output):
 manifest=json.loads((HERE/'evidence-manifest.json').read_bytes())
 need(manifest['schema']=='heptatorch.final3485.resource-audit-evidence-archive.v1','complete schema')
 need(output.is_absolute() and output.parent.resolve(strict=True)==output.parent and not output.exists(),'fresh canonical destination')
 fragments=[]
 for row in manifest['chunks']:
  p=PurePosixPath(row['name']);need(len(p.parts)==1,'one direct encoded chunk')
  raw=(HERE/p.name).read_bytes();need(pin(raw)==row['encoded'],'entire encoded fragment')
  decoded=base64.b64decode(raw,validate=True);need(pin(decoded)==row['decoded'],'entire decoded fragment')
  fragments.append(decoded)
 packed=b''.join(fragments);need(pin(packed)==manifest['archive'],'complete ordered archive')
 output.mkdir()
 expected=manifest['members'];seen=set();results={}
 with tarfile.open(fileobj=io.BytesIO(packed),mode='r:xz') as archive:
  for member in archive:
   name=member.name;p=PurePosixPath(name)
   need(member.isfile() and not p.is_absolute() and '..' not in p.parts and name not in seen and name in expected,'one safe complete regular member')
   need(member.mode==0o644 and member.size==expected[name]['bytes'],'complete recorded member mode and size')
   raw=archive.extractfile(member).read();need(pin(raw)==expected[name],'whole member bytes')
   path=output.joinpath(*p.parts);path.parent.mkdir(parents=True,exist_ok=True)
   with path.open('xb') as f:f.write(raw)
   path.chmod(0o644);need(path.read_bytes()==raw,'complete extracted member readback')
   seen.add(name);results[name]=pin(raw)
 need(seen==set(expected),'complete archive member population')
 return dict(status='PASS_COMPLETE_RECORDED_EVIDENCE_RECOVERY_ONLY',archive=manifest['archive'],
  recovered_members=len(results),recovered_bytes=sum(r['bytes'] for r in results.values()),
  complete_member_readback=results,native_execution_performed=False,new_source_or_numeric_qualification_granted=False)
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True)
 args=p.parse_args();need(not args.receipt.exists(),'fresh receipt')
 result=extract(args.output);args.receipt.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k!='complete_member_readback'},sort_keys=True))
if __name__=='__main__':main()

