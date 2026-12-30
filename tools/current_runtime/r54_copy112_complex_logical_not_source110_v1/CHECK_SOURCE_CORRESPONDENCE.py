"""Bind unchanged source-VM bodies to this merged source and replay112 literals."""
from pathlib import Path
import hashlib,importlib.util,json,sys,time

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'logical-not-complex-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(path):return json.loads(path.read_bytes())
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==raw,str(path)
 else:
  with path.open('xb')as f:f.write(raw)

def main():
 old_support=load(OLD/'prepared/SUPPORT_FUNCTIONS.json');new_support=load(HERE/'prepared/SUPPORT_FUNCTIONS.json')
 old_patch=load(OLD/'prepared/PATCH_WITH_WHOLE_INVERSES.json');new_patch=load(HERE/'prepared/PATCH_WITH_WHOLE_INVERSES.json')
 assert old_support['interpreted']==new_support['interpreted']and len(new_support['interpreted'])==49
 assert old_support['external_boundaries']==new_support['external_boundaries']and len(new_support['external_boundaries'])==10
 assert old_support['functions']==new_support['functions']and len(new_support['functions'])==59
 assert old_patch['functions']==new_patch['functions']
 old_dtype=load(OLD/'prepared/ACTUAL_DTYPE_IDENTITY.json');new_dtype=load(HERE/'prepared/ACTUAL_DTYPE_IDENTITY.json')
 assert old_dtype['client']==new_dtype['client']and old_dtype['complete_enum']==new_dtype['complete_enum']
 assert old_dtype['complex64']==new_dtype['complex64']==7 and old_dtype['complex128']==new_dtype['complex128']==8
 sys.path.insert(0,str(OLD))
 spec=importlib.util.spec_from_file_location('CHECK_COMPLEX_LOGICAL_NOT',OLD/'CHECK_COMPLEX_LOGICAL_NOT.py')
 C=importlib.util.module_from_spec(spec);sys.modules[spec.name]=C;spec.loader.exec_module(C)
 before_old,after_old,_,_=C.sources();C.HERE=HERE
 before_new,after_new,_,_=C.sources();assert before_new==before_old and after_new==after_old
 literal_spec=importlib.util.spec_from_file_location('actual112_original_literal_replay',OLD/'CHECK_API_LITERAL_CASES.py')
 A=importlib.util.module_from_spec(literal_spec);literal_spec.loader.exec_module(A);assert A.C is C
 started=time.monotonic();A.main();elapsed=time.monotonic()-started
 output=(HERE/'checks/COMPLETE_ORIGINAL112_LITERAL_REPLAY.json').read_bytes()
 assert output==(OLD/'checks/COMPLETE_ORIGINAL112_LITERAL_REPLAY.json').read_bytes()
 broad=(OLD/'checks/COMPLETE_RESULT.json').read_bytes()
 assert pin(broad)==dict(bytes=935703,sha256='91367b7a5ef85689db8a4339489ffcbabc5a6fe5e6cacaf32a8984e18b0a7d38')
 body_rows=[]
 for name in sorted(before_new):
  body_rows.append(dict(name=name,before=pin(before_new[name].encode()),after=pin(after_new[name].encode()),interpreted=name in new_support['interpreted'],boundary=name in new_support['external_boundaries']))
 out=dict(schema='r54.copy112-complex-logical-not.complete-source-vm-correspondence.v1',status='PASS_EXACT_BODY_CORRESPONDENCE_AND_FRESH112_LITERAL_VM_REPLAY',
   original_runtime=old_support['runtime'],actual_parent_runtime=new_support['runtime'],candidate=load(HERE/'prepared/BUILD_ACTUAL.json'),
   all59_before_bodies_equal=True,all59_after_bodies_equal=True,all49_interpreted_equal=True,all10_named_boundary_bodies_equal=True,
   all3_reviewed_function_derivations_equal=True,all28_client_bytes_unchanged=True,complete59_body_rows=body_rows,
   original_broad_vm_result=pin(broad),original_broad_vm_reexecuted=False,
   fresh112_literal_vm_replay=pin(output),fresh112_elapsed_seconds=elapsed,
   actual_original_native_report=pin((OLD/'original/API_V2_REPORT.json').read_bytes()),
   executed_checkers=[dict(path=str(p),**pin(p.read_bytes()))for p in [OLD/'CHECK_COMPLEX_LOGICAL_NOT.py',OLD/'CHECK_API_LITERAL_CASES.py',C.ORIGINAL_CHECK,C.ORIGINAL_CHECK.parent/'HIA_VM.py']],
   native_execution=False,Torch_execution=False,full_API_qualification=None,full_Owner_qualification=None,full_SOURCE_qualification=None,
   scope='The current59 complete bound bodies equal the previously checked ones. This run executes the unchanged112 literal checker again against the current merged support and three-body patch. The previous broad VM run is referenced only through exact body correspondence. Runtime allocator/descriptor/storage/Owner operations remain the original named cuts; no native qualification is claimed.')
 put(HERE/'checks/SOURCE_VM_CORRESPONDENCE.json',enc(out))
 print(json.dumps(dict(status=out['status'],body_population=len(body_rows),literal_population=112,elapsed_seconds=elapsed,native_execution=False)))

if __name__=='__main__':main()
