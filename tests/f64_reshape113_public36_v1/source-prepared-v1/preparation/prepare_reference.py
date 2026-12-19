#!/usr/bin/env python3
"""Derive new24 fixed-reference controllers from entire original84 controllers."""
from pathlib import Path
import argparse,ast,hashlib,json,os
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def between(s,a,b):
 need(s.count(a)==s.count(b)==1,'one full block');return s[s.index(a):s.index(b)]
def derive(before,edits):
 text=before.decode();rows=[]
 for a,b in edits:
  count=text.count(a);need(count>0,'present complete edit '+a);text=text.replace(a,b);rows.append(dict(before=a,after=b,count=count))
 after=text.encode();value=text
 for e in reversed(rows):need(value.count(e['after'])==e['count'],'full reverse occurrences');value=value.replace(e['after'],e['before'])
 need(value.encode()==before,'entire original recovered');return after,dict(original=pin(before),derived=pin(after),changes=rows)
def main():
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);base=HERE/'basis-reference';ix=json.loads((base/'source-index.json').read_bytes());need({x.name for x in base.iterdir()}==set(ix['files'])|{'source-index.json'},'whole original19 source package')
 files={}
 for name in ix['files']:
  b=(base/name).read_bytes();need(pin(b)==ix['files'][name],'whole original source '+name);files['basis-reference/'+name]=b
 files['basis-reference/source-index.json']=(base/'source-index.json').read_bytes()
 files['environment-identity.json']=files['basis-reference/environment-identity.json'];files['cases.json']=(HERE/'new-cases/cases.json').read_bytes();files['reference-plan.json']=(HERE/'new-cases/reference-plan.json').read_bytes();files['driver.py']=(HERE/'reference_driver.py').read_bytes();files['check_source.py']=(HERE/'reference_check_source.py').read_bytes()
 changes=[('Hold the original fixed Torch lock across complete custody and ordinary leaf-view autograd observations.','Hold the original fixed Torch lock across complete custody and new ordinary F64 reshape observations.'),('heptatorch.leaf-view-ad-public16.fixed-custody.v1','heptatorch.f64-reshape113-public24.fixed-custody.v1'),('PASS_LEAF_VIEW_AD_REFERENCE_SOURCE_ONLY','PASS_F64_RESHAPE113_REFERENCE_SOURCE_ONLY'),('leaf-view-ad-report.json','reshape113-report.json'),('OBSERVED_FIXED_TORCH_LEAF_VIEW_AD_PUBLIC84','OBSERVED_FIXED_TORCH_F64_RESHAPE113_PUBLIC24'),('PASS_FIXED_TORCH_LEAF_VIEW_AD_PUBLIC84_AND_FULL_CUSTODY','PASS_FIXED_TORCH_F64_RESHAPE113_PUBLIC24_AND_FULL_CUSTODY'),('plan["expected_case_count"]==84','plan["expected_case_count"]==24'),('plan["expected_backward_success"]==72','plan["expected_backward_success"]==0'),('plan["expected_saved_errors"]==12','plan["expected_saved_errors"]==0'),('plan["expected_snapshot_count"]==504','plan["expected_snapshot_count"]==160'),('complete actual ordinary leaf-view AD in the original proven process','complete actual ordinary F64 reshape in the original proven process'),('every complete declared real forward/backward/Saved trace','every complete declared real reshape/storage/version trace'),('cases=84,snapshots=data["snapshots"]','cases=24,snapshots=data["snapshots"]'),('actual_leaf_view_ad_report=pin(data_raw)','actual_reshape113_report=pin(data_raw)'),('parameter_dtypes=[0,4],original_references_resampled=False,all84_original_cases_unchanged=True','parameter_dtypes=[4],original_references_resampled=False,original84_reference_not_resampled=True,new24_reshape_cases_observed=True')]
 files['run.py'],d=derive(files['basis-reference/run.py'],changes);files['run-inverse.json']=enc(d)
 changes=[('Run the unchanged eleven predicates, then complete CPU ordinary leaf-view autograd observations.','Run the unchanged eleven predicates, then complete new CPU F64 reshape observations.'),('heptatorch.leaf-view-ad-public16.actual-fixed-reference.v1','heptatorch.f64-reshape113-public24.actual-fixed-reference.v1'),('OBSERVED_FIXED_TORCH_LEAF_VIEW_AD_PUBLIC84','OBSERVED_FIXED_TORCH_F64_RESHAPE113_PUBLIC24'),('leaf-view-ad-report.json','reshape113-report.json'),('plan["expected_case_count"]==84','plan["expected_case_count"]==24'),('all original84 complete actual leaf-view AD reference cases','all new24 complete actual F64 reshape reference cases'),('plan["expected_backward_success"]==72','plan["expected_backward_success"]==0'),('plan["expected_saved_errors"]==12','plan["expected_saved_errors"]==0'),('plan["expected_snapshot_count"]==504','plan["expected_snapshot_count"]==160'),('all real two-pass backward calls','no backward invocation in the declared untracked reshape scope'),('all real Saved version refusals','no Saved invocation in the declared untracked reshape scope')]
 files['collect.py'],d=derive(files['basis-reference/collect.py'],changes);files['collect-inverse.json']=enc(d)
 before=between(files['basis-reference/driver.py'].decode(),'    def snapshot(t):\n','    row=dict(');after=between(files['driver.py'].decode(),'    def snapshot(t):\n','    row=dict(')
 x="        need(t.dtype in (torch.float32,torch.float64) and t.device.type=='cpu' and bool(torch.isfinite(t).all()),'finite actual CPU F32/F64 parameter, gradient, or optimizer state')"
 y="        need(t.dtype==torch.float64 and t.device.type=='cpu','actual CPU F64 tensor with completely initialized storage; nonfinite values are observed by byte copy only')"
 made,d=derive(before.encode(),[(x,y)]);need(made==after.encode(),'entire original14 snapshot extends only the explicit raw-copy domain');files['snapshot-inverse.json']=enc(d)
 contract=json.loads(files['basis-reference/contract.json']);contract.update(schema='heptatorch.f64.reshape113.reference-contract.v1',original_case_source=pin(files['cases.json']),plan=pin(files['reference-plan.json']),comparison=dict(policy='exact_all14_fields_and_all_F64_raw_words',f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True,nan_payload_exact=True,complete_storage_exact=True),original84_reference_not_resampled=True,tracked_F64_reshape_qualification=False);files['contract.json']=enc(contract)
 files['README.md']=b'# Fixed ordinary F64 reshape reference\n\nThis independent24-case collection uses actual fixed generation3 Torch, all11 original predicates, complete before/after custody, the original lock and1200-second child/3600-second outer limits. The whole original84 source remains in basis-reference and its complete source gate executes again. No original84 reference is recollected.\n\nThe160 snapshots contain all14 fields, complete initialized Storage bytes and exact logical words. Four cases include nonfinite raw bit patterns by copy only. The one full snapshot guard extension is explicitly reversible; NaN payloads and signed zero are never normalized. The native12 refusal cases are a separate original public-protocol contract, not invented Torch behavior. Tracked F64 reshape, private Owner tables and original35 remain outside this qualification.\n'
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name)
 files['source-index.json']=enc(dict(schema='heptatorch.f64.reshape113.reference-source.v1',files={n:pin(b)for n,b in sorted(files.items())}))
 for name,b in files.items():
  q=a.output/name;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb')as f:f.write(b)
  q.chmod(0o644);need(q.read_bytes()==b,'whole output readback')
 print(json.dumps(dict(status='PREPARED_ONLY',files=len(files),source_manifest=pin(files['source-index.json'])),sort_keys=True))
if __name__=='__main__':main()
