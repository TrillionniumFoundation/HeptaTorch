#!/usr/bin/env python3
"""Reapply the unchanged exact DP to a complete, checked refined dependency order."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat,time
W=Path(__file__).resolve().parent
BASIS=None  # Required explicit --basis argument supplies the immutable original package.
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--basis',type=Path,required=True);a=ap.parse_args();BASIS=a.basis;a.output.mkdir(parents=True,exist_ok=False)
 Bpath=BASIS/'frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py';Cpath=BASIS/'partition.py'
 assert pin(Bpath.read_bytes())==dict(bytes=18770,sha256='46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71')
 assert pin(Cpath.read_bytes())==dict(bytes=9154,sha256='a630e0770b048f593296d257bfe91cde8d15a758cfe3bcca0b2cf0f6051ab563')
 B=module(Bpath,'unchanged_B');C=module(Cpath,'unchanged_C');manifest_raw=(a.input/'manifest.json').read_bytes();manifest=json.loads(manifest_raw)
 inputs={}
 def read(p,expected=None):
  p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and not p.is_symlink()
  b=p.read_bytes();t=p.lstat();ident=lambda x:[x.st_dev,x.st_ino,x.st_size,stat.S_IMODE(x.st_mode),x.st_nlink,x.st_mtime_ns,x.st_ctime_ns]
  assert ident(s)==ident(t)
  if expected is not None:assert B.sha(b)==expected
  row={**pin(b),'mode':0o644,'physical_identity':ident(s)};key=str(p.resolve())
  assert key not in inputs or inputs[key]==row;inputs[key]=row;return b
 read(Bpath);read(Cpath);read(Path(__file__));read(a.input/'manifest.json')
 runtime,source_units,summary=B.check_sources(manifest,a.input,read);before=[(e['name'],raw)for e,raw,_ in source_units]
 assert len(before)==32 and summary['functions']==3641
 assert pin(runtime)==dict(bytes=11472102,sha256='89236da63b844f92deb6a35dcab1394e567f94bde591206e3d1364ccd1fbc955')
 prefix=before[1][0].rsplit('_',1)[0]
 def exact_refined_original(rng_runtime,rng,owners,wanted_prefix):
  assert rng_runtime==runtime and rng==before[0][1]and owners==before[-1][1]and wanted_prefix==prefix
  return before
 started=time.monotonic();after,capacity=C.pack(runtime,before[0][1],before[-1][1],prefix,B,exact_refined_original)
 out=a.output;(out/'units').mkdir();(out/'runtime.hepta').write_bytes(runtime)
 current={'schema':'heptatorch.complete-runtime-source.v1','name':'complete_dependency_refined_repacked3845_v1','runtime':manifest['runtime'],'units':[]}
 for name,raw in after:
  path='units/'+name+'.hepta';(out/path).write_bytes(raw);current['units'].append(dict(name=name,path=path,sha256=B.sha(raw)))
 (out/'manifest.json').write_bytes(B.json_bytes(current));_,_,checked=B.check_sources(current,out,B.read_file)
 core=B.parse_source(runtime)['definitions'];rng=B.parse_source(before[0][1],unit=True);external=set(rng['exports'])
 decl={n:re.sub(rb' entry\(\w+\)$',b' external()',(rng['definitions'][n]if n in external else core[n]).split(b'\n')[0])+b'\n'for n in set(core)|external}
 inverse={}
 for name,raw in before[1:-1]:
  parsed=B.parse_source(raw,unit=True);names=list(parsed['definitions']);imports=sorted(parsed['imports'])
  restored=f"hia-asm.v1 hepta.hia.program.v8 {name}\nexports({','.join(names)})\n".encode()+b''.join(decl[t]for t in imports)+b''.join(core[n]for n in names)
  assert restored==raw;inverse[name]=dict(original=pin(raw),original_complete_function_order=names,whole_original_unit_inverse=True)
 assert before[0]==after[0]and before[-1]==after[-1]
 for p,row in list(inputs.items()):read(Path(p),row['sha256'])
 (out/'input-manifest.json').write_bytes(manifest_raw)
 (out/'unchanged-capacity-algorithm-report.json').write_bytes(B.json_bytes(capacity))
 report=dict(schema='heptatorch.refined-order-repack3845.v1',status='PASS_ALL_ORIGINAL_SOURCE_LIMITS_AND_31_UNITS'if len(after)==31 else'SOURCE_VALID_TARGET_31_NOT_MET',source=pin(runtime),original_input_units=32,units=len(after),functions=len(core),external_calls=capacity['external_call_sites'],original_limits=B.LIMITS,additional_instruction_limit=7000,global_patch_capacity=32768,capacity_frontier=capacity['frontier'],complete_original_algorithm_source=pin(Cpath.read_bytes()),complete_original_builder_source=pin(Bpath.read_bytes()),original_algorithm_report=pin(B.json_bytes(capacity)),original_algorithm_topological_claim_is_relative_only_to_exact_refined_input=True,original_unmodified_partition_topological_order_preserved=False,all_current_aggregate_and_function_bytes_unchanged=True,whole_input_unit_inverse=inverse,source_check=checked,inputs=inputs,elapsed=time.monotonic()-started,native_executed=False,numerical_qualification_granted=False)
 (out/'report.json').write_bytes(js(report));print(json.dumps({k:report[k]for k in('status','source','original_input_units','units','functions','external_calls','elapsed')},sort_keys=True),flush=True)
 if len(after)!=31:raise SystemExit(2)
if __name__=='__main__':main()
