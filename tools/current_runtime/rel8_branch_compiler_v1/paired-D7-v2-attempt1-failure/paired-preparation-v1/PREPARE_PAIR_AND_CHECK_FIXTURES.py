#!/usr/bin/env python3
"""Freeze exact full paired-reader dependencies, prove its narrow branch relation, and prepare one request."""
import ast,hashlib,json,os,sys
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2')
OLD=Path('/workspace/library-files/heptatorch-execution-cp175/source/frame-disp8-compiler-v1/paired-e157-controls-v1')
HERE=ROOT/'paired-controls-v1'
R=Path('/workspace/library-files/heptatorch-execution-cp175/root-240d-recovery-v3')
def need(v,t):
 if not v:raise AssertionError(t)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def encode(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only')
 need(p.read_bytes()==b,'whole write')
def functions(raw,names,extra):
 t=ast.parse(raw);nodes=[]
 for name in names:
  n=[x for x in t.body if isinstance(x,ast.FunctionDef)and x.name==name];need(len(n)==1,'one whole function '+name);nodes.append(n[0])
 env=dict(extra);exec(compile(ast.Module(body=nodes,type_ignores=[]),'<fixed-complete-function-check>','exec',dont_inherit=True),env);return env
def main():
 raw=(HERE/'READ_COMPLETE_REL8_RELATION.py').read_bytes()
 need(pin(raw)==dict(bytes=62023,sha256='4d97c5e324ebb54e2a37af62e1a031947ec2dc328d0247a564700615beab4f35',git_blob_sha='89c499366997cf37d9da1c5b14349294d92eb174'),'fixed entire new reader')
 tree=ast.parse(raw);compile(tree,str(HERE/'READ_COMPLETE_REL8_RELATION.py'),'exec',dont_inherit=True)
 depnode=next(x for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='DEPENDENCIES'for t in x.targets))
 dependencies=ast.literal_eval(depnode.value);copies=[]
 for name,want in dependencies.items():
  b=(OLD/name).read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==want,'fixed unchanged full dependency')
  if name.endswith('.py'):ast.parse(b);compile(b,str(HERE/name),'exec',dont_inherit=True)
  write(HERE/name,b);copies.append(dict(path=str(HERE/name),content=pin(b),source=str(OLD/name)))
 oldwrapper=(OLD/'RUN_READONLY_MACHINE_ONCE.py').read_bytes();wrapper=oldwrapper
 edits=[(b'heptatorch.disp8.one-readonly-machine-process.v1',b'heptatorch.rel8v2.one-readonly-machine-process.v1'),(b'PASS_COMPLETE_PAIRED_DISP8_OBJECT_AND_IMAGE_RELATION_ONLY',b'PASS_COMPLETE_PAIRED_REL8_OBJECT_AND_IMAGE_RELATION_ONLY')]
 for a,b in edits:need(wrapper.count(a)==1,'one wrapper identity edit');wrapper=wrapper.replace(a,b,1)
 back=wrapper
 for a,b in reversed(edits):need(back.count(b)==1,'one inverse wrapper edit');back=back.replace(b,a,1)
 need(back==oldwrapper,'whole unchanged actual pipe/wait/resource/cleanup algorithm')
 ast.parse(wrapper);compile(wrapper,str(HERE/'RUN_READONLY_MACHINE_ONCE.py'),'exec',dont_inherit=True)
 write(HERE/'RUN_READONLY_MACHINE_ONCE.py',wrapper)
 write(HERE/'COMPLETE_SUPERVISOR_INVERSE.json',encode(dict(original=dict(content=pin(oldwrapper),text=oldwrapper.decode()),candidate=dict(content=pin(wrapper),text=wrapper.decode()),edits=[dict(before=a.decode(),after=b.decode())for a,b in edits],whole_forward_and_reverse_equal=True,original_resource_and_pipe_algorithms_unchanged=True)))
 decoder=functions((HERE/'ORIGINAL_ABI3_DECODER.txt').read_bytes(),('stack_modrm_size','stack_instruction'),dict(readbuf=bytes,u64=int,byte=lambda b,i:b[i]))
 env=functions(raw,('need','pin','instruction_operands','decoded_function','call_target','exact_rel8_equivalence','compare_unit'),dict(hashlib=hashlib))
 compare=env['compare_unit'];exact=env['exact_rel8_equivalence']
 class Proof:
  def __init__(self):self.rows=[]
  def add(self,row):self.rows.append(row)
 def view(code):
  rec=dict(name='fixed_body',offset=0,size=len(code),decoded_frame=0,imported=False,ordinal=0,calls_from_source=[],symbol=0,slots=0)
  return dict(name='independent_fixture',text=code,raw=code,source=b'whole-fixed-source',interface=b'unchanged',stack_header=[0],stack_matrix=b'',records=[rec],symbols=[],helpers={},relocations={})
 rows=[]
 for kind in ('jmp','je'):
  for forward in (True,False):
   for n in (0,1,2,7,31,63,125,126):
    longop=b'\xe9'if kind=='jmp'else b'\x0f\x84';shortop=b'\xeb'if kind=='jmp'else b'\x74'
    oldsize=len(longop)+4
    if forward:
     old=b'\x55\x48\x89\xe5'+longop+n.to_bytes(4,'little',signed=True)+b'\x90'*n+b'\xc9\xc3'
     new=b'\x55\x48\x89\xe5'+shortop+n.to_bytes(1,'little',signed=True)+b'\x90'*n+b'\xc9\xc3'
    else:
     old=b'\x55\x48\x89\xe5'+b'\x90'*n+longop+(-(n+oldsize)).to_bytes(4,'little',signed=True)+b'\xc9\xc3'
     new=b'\x55\x48\x89\xe5'+b'\x90'*n+shortop+(-(n+2)).to_bytes(1,'little',signed=True)+b'\xc9\xc3'
    proof=Proof();r=compare(view(old),view(new),decoder,{},proof,{})
    need(r['counts']['rel8_replacements']==1 and r['counts']['branch_bytes_saved']==(3 if kind=='jmp'else 4),'entire exact finite CFG fixture')
    rows.append(dict(kind=kind,forward=forward,padding=n,old_hex=old.hex(),new_hex=new.hex(),full_proof=proof.rows,counts=r['counts']))
  # The forward +127 endpoint, separately from backward -128 (n=126) above.
  lo=b'\xe9'if kind=='jmp'else b'\x0f\x84';so=b'\xeb'if kind=='jmp'else b'\x74'
  old=b'\x55\x48\x89\xe5'+lo+(127).to_bytes(4,'little',signed=True)+b'\x90'*127+b'\xc9\xc3'
  new=b'\x55\x48\x89\xe5'+so+b'\x7f'+b'\x90'*127+b'\xc9\xc3';proof=Proof();r=compare(view(old),view(new),decoder,{},proof,{})
  rows.append(dict(kind=kind,forward=True,padding=127,old_hex=old.hex(),new_hex=new.hex(),full_proof=proof.rows,counts=r['counts']))
 byte_cases=[]
 for op in ('jmp','je'):
  for d in range(-128,128):
   old=(b'\xe9'if op=='jmp'else b'\x0f\x84')+(d+1000).to_bytes(4,'little',signed=True)
   new=(b'\xeb'if op=='jmp'else b'\x74')+d.to_bytes(1,'little',signed=True)
   k,n=exact(old,new);need(k==op and n==(3 if op=='jmp'else 4),'whole signed-byte instruction encoding')
   byte_cases.append(dict(kind=op,signed_disp8=d,old_hex=old.hex(),new_hex=new.hex(),saved=n,target_index_checked_by_full_comparator_not_this_helper=True))
 rejects=[]
 for label,old,new in [
  ('wrong-jcc-condition',bytes.fromhex('554889e50f8400000000c9c3'),bytes.fromhex('554889e57500c9c3')),
  ('wrong-target-instruction',bytes.fromhex('554889e5e90100000090c9c3'),bytes.fromhex('554889e5eb0090c9c3')),
  ('target-mid-instruction',bytes.fromhex('554889e5e900000000c9c3'),bytes.fromhex('554889e5ebffc9c3')),
  ('overflow-forward128-wraps-negative',b'\x55\x48\x89\xe5\xe9'+(128).to_bytes(4,'little',signed=True)+b'\x90'*128+b'\xc9\xc3',b'\x55\x48\x89\xe5\xeb\x80'+b'\x90'*128+b'\xc9\xc3'),
  ('overflow-backward129-wraps-positive',b'\x55\x48\x89\xe5'+b'\x90'*127+b'\xe9'+(-132).to_bytes(4,'little',signed=True)+b'\xc9\xc3',b'\x55\x48\x89\xe5'+b'\x90'*127+b'\xeb\x7f\xc9\xc3'),
  ('nonbranch-register-write-changed',bytes.fromhex('554889e5b801000000e900000000c9c3'),bytes.fromhex('554889e5b802000000eb00c9c3')),
  ('branch-expansion-not-admitted',bytes.fromhex('554889e5eb00c9c3'),bytes.fromhex('554889e5e900000000c9c3')),
 ]:
  try:compare(view(old),view(new),decoder,{},Proof(),{})
  except AssertionError as e:rejects.append(dict(label=label,error=str(e),old_hex=old.hex(),new_hex=new.hex()))
  else:raise AssertionError('substantive mutant accepted '+label)
 proof_raw=encode(dict(schema='heptatorch.rel8v2.whole-function-cfg-fixtures.v1',whole_function_cases=rows,all512_signed_rel8_encodings=byte_cases,rejections=rejects,scope='Pure actual reader functions and fixed decoder; synthetic function envelopes only, no native/model/application qualification.'))
 write(HERE/'COMPLETE_REL8_COMPARATOR_FIXTURES.json',proof_raw)
 controls=[dict(path=str(HERE/'READ_COMPLETE_REL8_RELATION.py'),content=pin(raw)),dict(path=str(HERE/'RUN_READONLY_MACHINE_ONCE.py'),content=pin(wrapper))]+[dict(path=x['path'],content=x['content'])for x in copies]
 result=ROOT/'paired-machine-v1/result'
 arguments=['--old-cold',str(R/'native-restored/originals/cold'),'--new-cold',str(ROOT/'runtime65-v1/cold'),'--old-report',str(R/'native-restored/originals/REPORT.json'),'--new-report',str(ROOT/'runtime65-v1/REPORT.json'),'--old-recovery-binding',str(R/'controls/RECOVERED_NATIVE_IMAGE_BINDING.json'),'--new-machine-report',str(ROOT/'machine64-v3/controls/result/REPORT.json'),'--new-machine-terminal',str(ROOT/'machine-process-v1/TERMINAL.json'),'--output',str(result)]
 request=dict(schema='heptatorch.rel8v2.exact-D7.complete-machine-request.v1',limits=dict(wall=600,AS=4294967296,CPU=None,nice=19),read_only=True,native_execution=False,output=str(result),worker=str(HERE/'READ_COMPLETE_REL8_RELATION.py'),argv=[sys.executable,'-I','-S','-B',str(HERE/'READ_COMPLETE_REL8_RELATION.py')]+arguments,arguments=arguments,controls=controls,original14_limits=ast.literal_eval(next(x.value for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='LIMITS'for t in x.targets))),old_physical_identity_inherited=False,models_native_executed=False)
 write(HERE/'REQUEST.json',encode(request))
 report=dict(schema='heptatorch.rel8v2.paired-preflight.v1',status='PASS_EXACT_READER_AST_COMPLETE_DEPENDENCIES_AND_FINITE_CFG_CONTROLS',reader=pin(raw),supervisor=pin(wrapper),fixture_proof=pin(proof_raw),whole_function_positive_cases=len(rows),signed_encoding_cases=len(byte_cases),substantive_rejections=len(rejects),request=pin(encode(request)),all_dependencies_copied_exactly=copies,native_model_executed=False,paired_actual_execution_started=False)
 write(HERE/'PREFLIGHT_REPORT.json',encode(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
