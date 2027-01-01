#!/usr/bin/env python3
"""Prepare one new exact legal native-prefix observation, not a cohort retry."""
import ast,hashlib,json
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175');H=B/'owner/adam-lowprecision-rankn-v1';OLD=B/'owner/adam-rankn-step2-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def derive(old,changes):
 new=old;edits=[]
 for a,b,n in changes:
  assert new.count(a)==n,(a,new.count(a),n);new=new.replace(a,b);edits.append(dict(before=a,after=b,occurrences=n))
 restored=new
 for e in reversed(edits):restored=restored.replace(e['after'],e['before'])
 assert restored==old;ast.parse(new);return new,edits
def main():
 out=H/'prefix-capture-controls-v1';assert not out.exists()
 old=(OLD/'CAPTURE_STEP2_LIFECYCLE.v2.py').read_text();assert pin(old.encode())['sha256']=='18826e58c089796c453630fbfca17c563079ed045d5f9263349b7cabdcf4539c'
 pins={
 'transport':B/'owner/native-sgd28-49ca-local-v1/frozen/observer-basis/original/owner_client.py',
 'capture':B/'owner/native-sgd28-49ca-local-v1/frozen/NATIVE_IO_CAPTURE.py',
 'VM':B/'ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py',
 'image':B/'source/adam-lowp-rankn-bcf7293-native65-machine64-v1/nativebcf7293-lowp-adam-rankn-local-v1/cold/heptatorch',
 'runtime':H/'actual-source-v2/result/package/source82/tools/current_runtime/source/runtime.hepta',
 'report':H/'actual-native12-rankn-v1/result/REPORT.json',
 'case':H/'actual-native12-rankn-v1/result/case-02.RESULT.json',
 'frames':H/'actual-native12-rankn-v1/result/case-02/frames.jsonl',
 'requests':H/'actual-native12-rankn-v1/result/case-02/requests.frames.bin',
 'responses':H/'actual-native12-rankn-v1/result/case-02/responses.frames.bin'}
 expected={'image':'5dc99a474065ced265ad861fff6f8201c23cce618569a467e86e1e0d809fafa9','runtime':'bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b','report':'9e80b9e70f4bd5f295d7d797b3666d3a9fb321b8857518296d0744c71f18fe37','case':'d8f10194bffcaa801f238c84f0b29f22c7ff69dd3fd5d1d681e88f5b1fd79919','frames':'157a04f3a4ec95155256a8cb8de53ab6f27b08992f381115bcaba195707bdcdd','requests':'660e147cf1a4a190f9087682ae7f81fa171ebc2e4b8dc048418b7b0c9a2c3c96','responses':'5c69aef0aa0dd56aa4d40df5dc4437d3e880b26fe29718854a5027750b80884e'}
 lines=[];fixed={}
 for k,p in pins.items():
  b=p.read_bytes();q=pin(b)
  if k in expected:assert q['sha256']==expected[k]
  fixed[k]=dict(path=str(p),content=q);lines.append(repr(k)+':(Path('+repr(str(p))+'),'+str(len(b))+','+repr(q['sha256'])+')')
 a=old.index('PINS={');e=old.index('\n}\n',a)+2
 changes=[(old[a:e],'PINS={\n'+',\n'.join(lines)+'\n}',1),('ROOT=Path(__file__).resolve().parent','ROOT=Path('+repr(str(H))+')',1),('out=ROOT/"diagnostic-v2"','out=ROOT/"legal-prefix-native-v1"',1),('len(rows)==223 and rows[218]["frame"]==219 and rows[218]["status"]==9','len(rows)==142 and rows[137]["frame"]==138 and rows[137]["status"]==9',1),('reqs[218]','reqs[137]',3),('resps[218]','resps[137]',1),(')[0]==77,"actual failing original mode5 command"',')[0]==72,"actual failing original public step command"',1),('range(219)','range(138)',1),('j==218','j==137',1),('j>=94','j>=134',1),('PINS["image"][2],219','PINS["image"][2],138',1),('==125,"complete frames95..219 owner census"','==4,"complete frames135..138 owner census"',1),('failed-bind','failed-step',4),('heptatorch.adam.step2.native-count-lifecycle-capture.v2','heptatorch.adam-lowp-rankn.first-step.legal-prefix-capture.v1',1),('PASS_CAPTURED_EXISTING_STEP2_LIFECYCLE_PREFIX','PASS_CAPTURED_EXISTING_LOWP_FIRST_STEP_PREFIX',2)]
 new,edits=derive(old,changes)
 sup=H/'native12-active-v1/PROC_EXIT_PIPE_SUPERVISOR.v3.py';sb=sup.read_bytes();assert(len(sb),pin(sb)['sha256'])==(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0')
 before=(OLD/'RUN_LIFECYCLE_CAPTURE_ONCE.v2.py').read_text();a=before.index('PINS={');e=before.index('\ndef main():',a)
 changes=[('W=R/"CAPTURE_STEP2_LIFECYCLE.v2.py"','W=R/"CAPTURE_LEGAL_PREFIX.v1.py"',1),('O=Path("/workspace/library-files/heptatorch-execution-cp175/owner/native-lowprecision-materialized42-v1/prepared-v1/RUN_NATIVE_SGD20_ONCE.v3.py")','O=Path('+repr(str(sup))+')',1),(before[a:e],'PINS={W:('+str(len(new.encode()))+','+repr(pin(new.encode())['sha256'])+'),O:(15445,"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0")}',1),('d=R/"lifecycle-process-v2"','d=Path('+repr(str(H/'legal-prefix-process-v1'))+')',1),('(R/"diagnostic-v2/REPORT.json")','(Path('+repr(str(H/'legal-prefix-native-v1/REPORT.json'))+'))',2),('PASS_CAPTURED_EXISTING_STEP2_LIFECYCLE_PREFIX','PASS_CAPTURED_EXISTING_LOWP_FIRST_STEP_PREFIX',1),('==219','==138',1),('==125','==4',1),('PASS_ADAM_STEP2_LIFECYCLE_CAPTURE_AND_TERMINAL','PASS_LOWP_FIRST_STEP_CAPTURE_AND_TERMINAL',2)]
 outer,oe=derive(before,changes)
 out.mkdir();put(out/'CAPTURE_LEGAL_PREFIX.v1.py',new.encode());put(out/'RUN_LEGAL_PREFIX_ONCE.v1.py',outer.encode())
 put(out/'COMPLETE_CONTROL_RELATION.json',enc(dict(worker=dict(before=old,after=new,edits=edits,complete_inverse=True),outer=dict(before=before,after=outer,edits=oe,complete_inverse=True),fixed_inputs=fixed,supervisor=pin(sb),limits=dict(CPU=90,alarm=120,outer=150,AS=2147483648),only_captured_legal_API_requests=True,damaged_owner=False,malformed_wire=False,executed=False)))
 print(json.dumps(dict(status='PASS_PREPARED_NEW_LEGAL_PREFIX_OBSERVER',worker=pin(new.encode()),outer=pin(outer.encode())),sort_keys=True))
if __name__=='__main__':main()
