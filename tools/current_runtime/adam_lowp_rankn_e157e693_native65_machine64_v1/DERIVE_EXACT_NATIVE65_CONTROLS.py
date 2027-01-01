#!/usr/bin/env python3
"""Derive only the exact new e157 source/profile/count/path bindings for original65."""
from pathlib import Path
import ast,hashlib,json
B=Path('/workspace/library-files/heptatorch-execution-cp175')
OLD=B/'source/adam-lowp-rankn-d42bfcd2-native65-machine64-v1'
R=B/'source/adam-lowp-rankn-e157e693-native65-machine64-v1'
P=B/'owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;return pin(b)
def exact(p,n,h):
 b=p.read_bytes();assert len(b)==n and hashlib.sha256(b).hexdigest()==h;return b
def derive(before,edits):
 after=before;rows=[]
 for a,b,n in edits:
  assert after.count(a)==n and b not in after,(a,after.count(a));after=after.replace(a,b);rows.append({'before':a,'after':b,'occurrences':n})
 inverse=after
 for a,b,n in reversed(edits):assert inverse.count(b)==n;inverse=inverse.replace(b,a)
 assert inverse==before;ast.parse(after);return after,rows
old=exact(OLD/'RUN_LOWP_RANKN_NATIVE65_ONCE.py',12285,'86eade7b9aef373fbc84b695374934e6566cbbadf78668e6bc6dec71b7b85a97')
edits=[
('/owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result/package','/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result/package',1),
('natived42bfcd2-lowp-adam-rankn-local-v1','nativee157e693-lowp-adam-rankn-local-v1',1),
('{"bytes":36380,"sha256":"b415729c28f54fa75e26812672b8bb45d9ebd56d94d22e40dc860915b47ffc34"}','{"bytes":38681,"sha256":"7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8"}',1),
('{"bytes":16105630,"sha256":"d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395"}','{"bytes":16107085,"sha256":"e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719"}',1),
('{"blocks":45024,"functions":4633,"instructions":213059,"units_planned":64}','{"blocks":45030,"functions":4634,"instructions":213070,"units_planned":64}',2),
('build["complete_core_bodies_matched"]==4633','build["complete_core_bodies_matched"]==4634',1),
('exactd42bfcd2 scoped-metadata low-precision Adam runtime','exacte157e693 scoped-view-root low-precision Adam runtime',1),
('heptatorch.currentd42bfcd2-lowprecision-adam-rankn.new-local-original65-diagnostic.v1','heptatorch.currente157e693-lowprecision-adam-rankn.new-local-original65-diagnostic.v1',1)]
native,rows=derive(old.decode(),edits);np=put(R/'RUN_LOWP_RANKN_NATIVE65_ONCE.py',native.encode())
put(R/'ORIGINAL_D42_NATIVE65_CONTROLLER.py',old)
put(R/'COMPLETE_NATIVE_CONTROLLER_INVERSE.json',enc({'schema':'heptatorch.e157.native65-complete-binding-inverse.v1','before':{'text':old.decode(),**pin(old)},'after':{'text':native,**np},'edits':rows,'whole_forward_inverse':True,'whole_reverse_inverse':True,'original_algorithms_and14caps_unchanged':True,'original_compiler_MOV32_unchanged':True,'original_overall_wall':600,'original_per_tool_wall':120,'original_AS_bytes':4294967296,'native_executed':False,'prior_VM_or_application_failure_not_upgraded':True}))
oldpre=(OLD/'PREPARE_NATIVE_INPUTS.py').read_bytes()
assert len(oldpre)==4203 and pin(oldpre)['sha256']=='d991a50ae2a98d07534956c13b709cc4ff51b96ce092d709defcff0f5199dac5'
pe=[
(str(OLD),str(R),1),
('/owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result','/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result',1),
("assert len(b)==12285 and hashlib.sha256(b).hexdigest()=='86eade7b9aef373fbc84b695374934e6566cbbadf78668e6bc6dec71b7b85a97'",f"assert len(b)=={np['bytes']} and hashlib.sha256(b).hexdigest()=={np['sha256']!r}",1),
("{'bytes':2495,'sha256':'b37a2da013608e63c1c6db0ade34a8b4c8d80df1735cc446b4054872469d2584'}","{'bytes':2086,'sha256':'ce3441609ec090b0ac54f83794f502800202e61d226f44ece7ebc87c13f18baa'}",1),
('PASS_COMPLETE113_SCOPED_METADATA_SOURCE_ONLY','PASS_COMPLETE113_SCOPED_VIEW_ROOT_SOURCE_ONLY',1),
('a9ba5b98b48bbd8ff4a0288a349b63c9afb2fd88e4bec9d647420a5ebfe9fc73','63cd81bd40c44fb05d85e4c8957b1ef59f4f660e3334dc606892ccf5a2006bda',1),
("{'bytes':734,'sha256':'6386b6306e1fc90445abfe5b3f3468a2aa20e2d9c7d1c19fa166c84a3c9aa9af'}","{'bytes':744,'sha256':'d2ef89ec6947322db41a7de5de549bc03d3358a775f7a8b1586b75d0a3d5ba88'}",1),
("{'bytes':1185,'sha256':'a33088ea6df831d2356f86c4442e629b89c42d0f8df80f00b67c692e3b23ab1f'}","{'bytes':1236,'sha256':'f778e5c764d95477ba1f94d570d9cd1d7a6410adade833f5029c667c531f2ed4'}",1),
('heptatorch.lowp-rankn-d42bfcd2.native-input-admission.v1','heptatorch.lowp-rankn-e157e693.native-input-admission.v1',1)]
pre,prows=derive(oldpre.decode(),pe);pp=put(R/'PREPARE_NATIVE_INPUTS.py',pre.encode())
put(R/'COMPLETE_PREFLIGHT_INVERSE.json',enc({'schema':'heptatorch.e157.preflight-complete-binding-inverse.v1','before':{'text':oldpre.decode(),**pin(oldpre)},'after':{'text':pre,**pp},'edits':prows,'whole_forward_inverse':True,'whole_reverse_inverse':True,'all_original_predicates_and_resources_retained':True,'native_started':False}))
wrapper=(OLD/'RUN_BOUNDED.py').read_bytes();put(R/'RUN_BOUNDED.py',wrapper)
put(R/'COMPLETE_ACTUAL_MATERIALIZATION.json',enc({'status':'PASS_EXACT_NEW_NATIVE65_BINDINGS_ONLY','native':np,'preflight':pp,'wrapper':pin(wrapper),'source_package':str(P/'package'),'source_counts':{'functions':4634,'blocks':45030,'instructions':213070,'units_planned':64},'native_started':False,'prior_failed_or_UNKNOWN_identities_replayed':False}))
print(json.dumps({'status':'PASS_EXACT_NATIVE_BINDINGS_DERIVED','native':np,'preflight':pp},sort_keys=True))
