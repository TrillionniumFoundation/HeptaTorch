"""Compose the frozen unary runtime and one exact integral-gradient getter body."""
import argparse,hashlib,json,re
from pathlib import Path
BASIS='049e3e2570bd6379335be80c2a37f70291e920fe01f5afe9b643c829707b05d1'
ORIGINAL='108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e'
REQUEST='978c518fce777638c4405bddf4317b62b7257d05e8248c7455aa888242eb9d88'
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ['basis','getter-request','original-basis','unary-delta','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();raw=a.basis.read_bytes();original=a.original_basis.read_bytes();request=a.getter_request.read_bytes();assert sha(raw)==BASIS and sha(original)==ORIGINAL and sha(request)==REQUEST
 r=json.loads(request);assert r['basis_source_sha256']==ORIGINAL and len(r['changes'])==1 and r['helpers']==[];c=r['changes'][0];assert c['name']=='gradient_get_public';old=c['before'].encode();new=c['after'].encode()
 assert sha(old)==c['before_sha256']=='128a0219a48696c22b720e02589d7948852879989836ca93e1908221118f3872';assert sha(new)==c['after_sha256']=='df29f877dd6fe80c73337ddb538abc5ae8a9973c7bcac16f4241b8d60b01a6ed'
 assert raw.count(old)==original.count(old)==1;result=raw.replace(old,new);assert result.count(new)==1 and result.replace(new,old)==raw
 unary=json.loads((a.unary_delta/'source-change.json').read_bytes());assert unary['basis_source_sha256']==ORIGINAL and unary['result_source_sha256']==BASIS and len(unary['changes'])==5 and unary['additions']==[]
 forward=original;reverse_branch=original.replace(old,new);pairs=[]
 for u in unary['changes']:
  x=(a.unary_delta/u['before']['path']).read_bytes();y=(a.unary_delta/u['after']['path']).read_bytes();assert sha(x)==u['before']['sha256'] and sha(y)==u['after']['sha256'];assert forward.count(x)==reverse_branch.count(x)==1;forward=forward.replace(x,y);reverse_branch=reverse_branch.replace(x,y);pairs.append((x,y))
 assert forward==raw and reverse_branch==result;back=result.replace(new,old)
 for x,y in reversed(pairs):assert back.count(y)==1;back=back.replace(y,x)
 assert back==original
 functions=lambda b:{m.group(1):m.group() for m in re.finditer(rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',b,re.M|re.S)}
 prior=functions(raw);after=functions(result);assert len(prior)==len(after)==3757 and prior.keys()==after.keys();assert [k for k in prior if prior[k]!=after[k]]==[b'gradient_get_public']
 a.output.mkdir(parents=True,exist_ok=False);(a.output/'before').mkdir();(a.output/'after').mkdir();(a.output/'before/gradient_get_public.hepta').write_bytes(old);(a.output/'after/gradient_get_public.hepta').write_bytes(new)
 report=dict(schema='heptatorch.unary-integral-getter.delta.v1',basis_source_sha256=BASIS,result_source_sha256=sha(result),result_source_bytes=len(result),changes=[dict(function='gradient_get_public',before=dict(path='before/gradient_get_public.hepta',bytes=len(old),sha256=sha(old)),after=dict(path='after/gradient_get_public.hepta',bytes=len(new),sha256=sha(new)))],additions=[],added_functions=0,projected_functions=3757,complete_source_inverse=True,whole_six_body_composition_inverse=True,whole_composition_order_independent=True,original_basis_sha256=ORIGINAL,getter_branch_from_original_sha256=sha(original.replace(old,new)),unary_five_bodies_preserved=True,binary_four_bodies_and_five_helpers_unchanged=True,limits_changed=False,native_executed=False,source33_qualified=False,original35_qualified=False,default_qualified=False)
 (a.output/'source-change.json').write_bytes(enc(report));print(json.dumps({k:report[k] for k in ['basis_source_sha256','result_source_sha256','result_source_bytes','getter_branch_from_original_sha256','whole_composition_order_independent']}))
if __name__=='__main__':main()
