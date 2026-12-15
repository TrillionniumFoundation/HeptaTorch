#!/usr/bin/env python3
"""Reconstruct fixed main689bc 2394 from the complete retained main2313 parent. Source text only."""
import argparse, hashlib, importlib.util, json
from pathlib import Path
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b)
 return pin(b)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--repository',type=Path,required=True);ap.add_argument('--parent',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 a.output.mkdir(parents=True,exist_ok=False); current=a.repository/'tools/current_runtime'
 idx=module(current/'rankn_triangle_indices_v1/compose.py','audit_fixed_index_helper')
 b=a.parent.read_bytes();assert pin(b)=={'bytes':7203447,'sha256':'42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450','git_blob_sha1':'49030de85dd3831220a6e6bb1dd408f78176fc95'}
 fs=idx.functions(b);assert len(fs)==2313
 extra=(*idx.NAMES,idx.FALLBACK);tail=b''.join(fs[n]for n in extra);assert b.endswith(tail)
 old_command=idx.once(fs[idx.FALLBACK],('fn '+idx.FALLBACK+'(').encode(),b'fn command(')
 restored=idx.once(b[:-len(tail)],fs['command'],old_command);assert idx.sha(restored)==idx.PARENT_SHA256 and len(idx.functions(restored))==2305
 p=a.output/'main2305.hepta';out={'main2305':save(p,restored)}
 regenerated,origin=idx.compose(p);assert regenerated==b
 out['main2313_original_regenerated']=True
 stages=[
 ('main2322','triangle_integrated_v1','c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e',2322),
 ('main2330','rankn_triangle_write_v1','b7115fe28db4ded7c49e9af18fd78dfde6f8aed69c6598d6fa968528bcbe21dc',2330),
 ('main2350','triangle_write_with_views_v1','2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a',2350),
 ('main2394','rankn_strided_autograd_v1','896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3',2394)]
 for label,directory,digest,count in stages:
  m=module(current/directory/'compose.py','audit_original_'+label);raw,report=m.compose(p)
  assert idx.sha(raw)==digest and len(idx.functions(raw))==count
  p=a.output/(label+'.hepta');out[label]=save(p,raw)
  save(a.output/(label+'-original-report.json'),(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
  print(json.dumps({'stage':label,'pin':out[label],'functions':count},sort_keys=True),flush=True)
 out['status']='PASS_ORIGINAL_SOURCE_RECONSTRUCTION_ONLY';out['main_commit']='689bc38ec08b911f6a2d8569a60ce26cd173d7ca'
 out['product_executed']=False;out['cold_executed']=False;out['prior_qualification_transferred']=False
 save(a.output/'result.json',(json.dumps(out,sort_keys=True,indent=2)+'\n').encode())
if __name__=='__main__':main()
