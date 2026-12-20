"""Apply or invert the exact published stage-result successor."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def transform(raw,inverse=False):
 spec=json.loads((ROOT/'source-change.json').read_bytes())
 before,after=('after','before') if inverse else ('before','after')
 if pin(raw)!=spec[before]:raise ValueError('complete input does not match the fixed source')
 changes=reversed(spec['changes']) if inverse else spec['changes']
 for c in changes:
  a,b=c[before].encode(),c[after].encode()
  if raw.count(a)!=1:raise ValueError('whole source edit occurrence differs')
  raw=raw.replace(a,b,1)
 if pin(raw)!=spec[after]:raise ValueError('complete output does not match the fixed source')
 return raw
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--inverse',action='store_true');a=p.parse_args()
 raw=transform(a.input.read_bytes(),a.inverse)
 with a.output.open('xb') as f:f.write(raw)
 print(json.dumps(dict(status='PASS_EXACT_STAGE_SOURCE_TRANSFORM',inverse=a.inverse,**pin(raw)),sort_keys=True))
if __name__=='__main__':main()
