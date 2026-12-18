#!/usr/bin/env python3
"""Rebind unchanged frozen108/216 observers to one exact whole2960 image."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def derive(text,edits):
 before=text;log=[]
 for old,new in edits:
  assert text.count(old)==1,(old,text.count(old));at=text.index(old);text=text[:at]+new+text[at+len(old):];log.append(dict(offset=at,before=old,after=new))
 ast.parse(text);inverse=text
 for e in reversed(log):
  at=e['offset'];assert inverse[at:at+len(e['after'])]==e['after'];inverse=inverse[:at]+e['before']+inverse[at+len(e['after']):]
 assert inverse==before
 return text,dict(before=pin(before.encode()),after=pin(text.encode()),edits=log,entire_original_inverse=True)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--native-sha',required=True);p.add_argument('--native-bytes',type=int,required=True);p.add_argument('--binder-sha',required=True);p.add_argument('--binder-bytes',type=int,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert all(len(x)==64 and set(x)<=set('0123456789abcdef') and x!='0'*64 for x in(a.native_sha,a.binder_sha));assert a.native_bytes>0 and a.binder_bytes>0;a.output.mkdir(exist_ok=False)
 summary={}
 for population,source,fixture_name,fixture_pin,wrapper_pin in[(108,R/'runtime108','overlap108.py',dict(bytes=26355,sha256='be6903b9add3b51620a49685ec17088ce237abdbc4427e441f85cfa248025424'),dict(bytes=4855,sha256='6f53b52c09b48189c8aad486fd85468567687cac1da310598c6658cf64589730')),(216,R/'native216-source-v1','viewbounds216.py',dict(bytes=28083,sha256='72f8fde4f5ecfe2d31eba6c7a435d7b4359cf59fc53c56e2cade2105cdbba1f3'),dict(bytes=4855,sha256='043d07abf4345b1117292023f09466a1171eb4ffa664054c3e89bb76a17cc06a'))]:
  out=a.output/('full%d'%population);out.mkdir();shutil.copytree(source/'fixture',out/'fixture');(out/'basis').mkdir();old_fixture=(source/'fixture'/fixture_name).read_text();old_wrapper=(source/'run_bound.py').read_text();assert pin(old_fixture.encode())==fixture_pin and pin(old_wrapper.encode())==wrapper_pin
  updated,fixture_proof=derive(old_fixture,[("NATIVE_SHA256='4120fc46c8aa96fc169df094816772f863b03703f1cdf5cbf78c2431c7599531'",'NATIVE_SHA256='+repr(a.native_sha)),('dict(bytes=11182080,sha256=NATIVE_SHA256)','dict(bytes='+str(a.native_bytes)+',sha256=NATIVE_SHA256)')])
  wrapper,wrapper_proof=derive(old_wrapper,[("whole actual2954 cold build","whole actual2960 cold build"),("BINDER_SHA='c26b32ee27d3c4856b2e9ed967610157fe7d70277a9e3b73797ef965b10f0e54'",'BINDER_SHA='+repr(a.binder_sha)),("NATIVE_SHA='4120fc46c8aa96fc169df094816772f863b03703f1cdf5cbf78c2431c7599531'",'NATIVE_SHA='+repr(a.native_sha)),('dict(bytes=10936,sha256=BINDER_SHA)and pin(binary)==dict(bytes=11182080,sha256=NATIVE_SHA)','dict(bytes='+str(a.binder_bytes)+',sha256=BINDER_SHA)and pin(binary)==dict(bytes='+str(a.native_bytes)+',sha256=NATIVE_SHA)'),("before['status']=='PASS_COMPLETE_TYPED_LEAF_OVERLAP2954_BUILD_BINDING'","before['status']=='PASS_COMPLETE_TYPED_LEAF_OVERLAP2960_BUILD_BINDING'"),('dict(bytes=10936,sha256=BINDER_SHA),\'whole binder unchanged\'','dict(bytes='+str(a.binder_bytes)+',sha256=BINDER_SHA),\'whole binder unchanged\''),('report[\'native\']==dict(bytes=11182080,sha256=NATIVE_SHA)','report[\'native\']==dict(bytes='+str(a.native_bytes)+',sha256=NATIVE_SHA)')])
  (out/'fixture'/fixture_name).write_text(updated);(out/'run_bound.py').write_text(wrapper);(out/'basis'/('actual2954-'+fixture_name)).write_text(old_fixture);(out/'basis/run_bound2954.py').write_text(old_wrapper)
  proof=dict(status='PASS_EXACT_IMAGE_AND_BINDER_REBIND_SOURCE_INVERSE_ONLY',population=population,fixture=fixture_proof,wrapper=wrapper_proof,original_reference_and_numerical_expectations_unchanged=True,original_owner_and_cleanup_predicates_unchanged=True,original_child_timeout_seconds=3600,original_free_floor_bytes=20*(1<<30),native= dict(bytes=a.native_bytes,sha256=a.native_sha),binder=dict(bytes=a.binder_bytes,sha256=a.binder_sha),native_executed=False,Torch_executed=False,parent_native_qualification_transferred=False)
  (out/'rebind-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');summary[str(population)]={k:proof[k]for k in('status','population','native','binder')}
 (a.output/'summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary))
if __name__=='__main__':main()
