#!/usr/bin/env python3
import argparse, hashlib, json, pathlib, re
HERE=pathlib.Path(__file__).resolve().parent
def pin(raw): return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def apply(raw, expected_sha, expected_count):
 if hashlib.sha256(raw).hexdigest()!=expected_sha: raise ValueError('complete parent SHA')
 names=re.findall(rb'^fn ([^(]+)\(',raw,re.M)
 if len(names)!=expected_count or len(set(names))!=len(names): raise ValueError('complete function census')
 before=(HERE/'lane-before.hepta').read_bytes();after=(HERE/'lane-after.hepta').read_bytes()
 inverse=json.loads((HERE/'lane-inverse.json').read_bytes())
 if pin(before)!=inverse['before'] or pin(after)!=inverse['after']: raise ValueError('complete function pins')
 old=inverse['edit']['old'].encode();new=inverse['edit']['new'].encode()
 if before.count(old)!=1 or after.count(new)!=1 or before.replace(old,new)!=after or after.replace(new,old)!=before: raise ValueError('whole function inverse')
 if raw.count(before)!=1: raise ValueError('complete original body')
 result=raw.replace(before,after)
 if result.count(after)!=1 or result.replace(after,before)!=raw: raise ValueError('whole parent inverse')
 if re.findall(rb'^fn ([^(]+)\(',result,re.M)!=names: raise ValueError('name/order census')
 return result,{'schema':'cumprod-final-product-complete-parent-inverse-v1','parent':pin(raw),'result':pin(result),'functions':len(names),'changed':['cumprodad3845_lane'],'unchanged':len(names)-1,'forward_and_reverse_exact':True,'native_validation':'pending'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--parent',required=True);p.add_argument('--parent-sha256',required=True);p.add_argument('--parent-functions',required=True,type=int);p.add_argument('--output',required=True);a=p.parse_args()
 raw=pathlib.Path(a.parent).read_bytes();result,report=apply(raw,a.parent_sha256,a.parent_functions);out=pathlib.Path(a.output);out.mkdir(parents=True,exist_ok=False)
 (out/'aggregate.hepta').write_bytes(result);(out/'inverse-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 if (out/'aggregate.hepta').read_bytes()!=result: raise ValueError('readback')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
