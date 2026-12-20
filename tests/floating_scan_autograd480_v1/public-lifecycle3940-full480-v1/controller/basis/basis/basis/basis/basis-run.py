#!/usr/bin/env python3
"""Actual fixed480 diagnostic on the explicitly unqualified32-unit scan image."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-scan3920-native-H-v1')
PACKAGE=Path('/tmp/HeptaTorch-scan480-native-observer-source-H-v1/package')
OUTPUT=Path('/tmp/HeptaTorch-scan3920-public480-diagnostic-H-v2')
IMAGE=dict(bytes=13627392,sha256='eee7ed71d1dd98d8fed0b1f127cb56f972352bad4ce4d8c30dfb3dc8645bf694')
BUILD=dict(bytes=49109,sha256='9da1e4bbfccad3640a740f780467dd1ef3fc485cf5fc0ac81efae918d24838f1')
PROOF=dict(bytes=30715,sha256='951fd23db341ffee476c91f343e132f05b355f87c1f5da6796d653b1f6332760')
LIMITS=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
INPUTS={}
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary physical input')
 b=p.read_bytes();need(identity(s)==identity(p.lstat())and len(b)==s.st_size,'whole stable input')
 q=pin(b)
 if want is not None:need(q=={k:want[k]for k in('bytes','sha256')},'whole actual pin '+str(p))
 row=dict(**q,mode=stat.S_IMODE(s.st_mode),identity=identity(s));key=str(p.resolve())
 need(key not in INPUTS or INPUTS[key]==row,'unchanged whole physical input');INPUTS[key]=row;return b
def module(name,p):
 raw=read(p);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,p));sys.modules[name]=m;exec(compile(raw,str(p),'exec'),m.__dict__);return m
def main():
 os.umask(0o022);need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated Python')
 OUTPUT.mkdir(parents=True,exist_ok=False);original=OUTPUT/'original';original.mkdir()
 lock=read(PACKAGE/'source-lock.json',dict(bytes=2952,sha256='c6a4e4758dc970cbd7b0104ced4f5e3ed1f6b2472978f0e200d5fc197642dbf0'))
 for row in json.loads(lock)['files']:read(PACKAGE/row['path'],row)
 C=module('scan480_observer_source_check',PACKAGE/'source_check.py');source=C.validate(PACKAGE)
 buildraw=read(ROOT/'diagnostic32-native/build.json',BUILD);build=json.loads(buildraw)
 need(build['status']=='PASS_NATIVE_BUILD_ONLY'and build['units_planned']==32 and len(build['units'])==32 and len(build['processes'])==33 and build['link_exit']==0 and build['limits']==LIMITS,'complete diagnostic32 build keeps all14 limits')
 for p in build['processes']:
  need(p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0 and 0<=p['elapsed_seconds']<=1200,'all33 original process outcomes and budgets')
 need(build['all_inputs_unchanged']and not build['objects_reused']and not build['torch_executed']and not build['runtime_qualified'],'original diagnostic scope')
 for path,want in build['inputs'].items():read(path,want)
 for unit in build['units']:
  candidates=[p for p in (ROOT/'diagnostic32-native').rglob(unit['name']+'.o')if p.is_file()]
  need(len(candidates)==1,'exact compiled object identity')
  read(candidates[0],dict(bytes=unit['object_bytes'],sha256=unit['object_sha256']))
 link=build['processes'][-1];need(link['name']=='link','original last link receipt')
 read(ROOT/'diagnostic32-native/link.request.bin',dict(bytes=link['input_bytes'],sha256=link['input_sha256']))
 binary=ROOT/'diagnostic32-native/heptatorch';read(binary,IMAGE)
 need(build['native_bytes']==IMAGE['bytes']and build['native_sha256']==IMAGE['sha256'],'actual executed build image')
 proofs=[p for p in ROOT.rglob('*.json')if p.is_file()and p.stat().st_size==PROOF['bytes']and pin(p.read_bytes())==PROOF]
 need(len(proofs)==1,'one complete strict source proof')
 proofraw=read(proofs[0],PROOF);proof=json.loads(proofraw)
 (original/'build.json').write_bytes(buildraw);(original/'source-checks.json').write_bytes(proofraw)
 (original/'observer-source-check.json').write_bytes(encode(source));(OUTPUT/'physical-before.json').write_bytes(encode(INPUTS))
 module('expand',PACKAGE/'expand.py');module('wire',PACKAGE/'wire.py');O=module('observe',PACKAGE/'observe.py')
 matrix=json.loads(read(PACKAGE/'cases.json'));observed=O.observe_all(binary,OUTPUT/'native',matrix)
 for path,row in list(INPUTS.items()):read(path,row)
 report=dict(schema='scan3920.complete480.diagnostic32.v1',status=observed['status'],native=IMAGE,build=BUILD,source_proof=PROOF,source_observer=pin(encode(source)),cases=480,snapshots=observed['snapshots'],successful_backward=observed['successful_backward'],Saved_errors=observed['Saved_errors'],frames=observed['frames'],native_report=pin((OUTPUT/'native/report.json').read_bytes()),inputs=INPUTS,all_inputs_unchanged=True,diagnostic_only=True,public31_gate_passed=False,production_native_qualified=False,numerical_comparison_performed=False,Torch_executed=False,original_reference_reexecuted=False,original35_qualified=False)
 (OUTPUT/'report.json').write_bytes(encode(report));print(json.dumps({k:report[k]for k in('status','cases','snapshots','frames','diagnostic_only','public31_gate_passed')},sort_keys=True))
 return int(report['status']!='PASS')
if __name__=='__main__':raise SystemExit(main())
