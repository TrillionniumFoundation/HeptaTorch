#!/usr/bin/env python3
import ast,hashlib,json
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175');D=B/'source/frame-disp8-compiler-v1';R=D/'runtime-e15765-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 with (R/n).open('xb')as f:assert f.write(b)==len(b)
 assert (R/n).read_bytes()==b;return pin(b)
def main():
 old=(D/'runtime-controls-v1/ORIGINAL_E157_LOCAL65.py').read_text();assert pin(old.encode())['sha256']=='0a4c284a93b1c60faf823a40f631c567c24cb03b99b7f0ab68695bb845196191'
 new=old;edits=[]
 def edit(a,b):
  nonlocal new
  assert new.count(a)==1 and a!=b;edits.append({'before':a,'after':b,'occurrences':1});new=new.replace(a,b)
 p=D/'runtime-e157-binding-v1/package';expected={'bytes':38681,'sha256':'9e011b4591ddf7185a15fca11e118f493d03806fa6b1332d7f49bc8cb258442b'}
 assert {k:v for k,v in pin((p/'PROFILE.json').read_bytes()).items()if k!='git_blob_sha'}==expected
 edit(next(l for l in old.splitlines()if l.startswith('PACKAGE=')),'PACKAGE=Path('+repr(str(p))+')')
 edit(next(l for l in old.splitlines()if l.startswith('TOOLS=')),'TOOLS=Path('+repr(str(D/'runtime-e157-binding-v1/toolchain'))+')')
 edit(next(l for l in old.splitlines()if l.startswith('OUT=')),'OUT=Path(__file__).resolve().parent/"nativee157e693-disp8-local-v1"')
 edit(next(l for l in old.splitlines()if l.startswith('EXPECTED_PROFILE=')),'EXPECTED_PROFILE='+json.dumps(expected,separators=(',',':')))
 edit('heptatorch.currente157e693-lowprecision-adam-rankn.new-local-original65-diagnostic.v1','heptatorch.currente157e693-disp8-compiler.new-local-original65-diagnostic.v1')
 ot=ast.parse(old);nt=ast.parse(new)
 for n in [n for n in ot.body if isinstance(n,ast.FunctionDef)and n.name!='main']:
  other=next(x for x in nt.body if isinstance(x,ast.FunctionDef)and x.name==n.name);assert ast.dump(n,include_attributes=False)==ast.dump(other,include_attributes=False)
 back=new
 for e in reversed(edits):assert back.count(e['after'])==1;back=back.replace(e['after'],e['before'])
 assert back==old
 out=put('RUN_NATIVE65_ONCE.py',new.encode())
 relation={'schema':'heptatorch.e157-disp8.original65.complete-inverse.v1','before':pin(old.encode()),'after':out,'before_complete_utf8':old,'after_complete_utf8':new,'edits':edits,'source_and_all4634_bodies_unchanged':True,'all_original_native_algorithms_and_helpers_unchanged':True,'original600wall120pertool4GiB_and14caps_unchanged':True,'native_executed_by_derivation':False}
 rp=put('COMPLETE_NATIVE_CONTROLLER_INVERSE.json',enc(relation));print(json.dumps({'controller':out,'relation':rp},sort_keys=True))
if __name__=='__main__':main()
