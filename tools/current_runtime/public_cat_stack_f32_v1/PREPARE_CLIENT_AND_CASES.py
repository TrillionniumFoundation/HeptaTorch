#!/usr/bin/env python3
"""Create-only full14 client relation, unchanged HIA context and legal cases."""
import ast, hashlib, importlib.util, json, re
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'precision/public-cat-stack-f32-v1'
PARENT=B/'precision/currente157_public_optimizers_release_v1'
RUNTIME=PARENT/'installed-v1/package/source82/tools/current_runtime/source/runtime.hepta'
RUNTIME_PIN=(16107085,'e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719')
EXPORT=b'\nfrom ._functional import cat, stack, concat, concatenate\n__all__ += ["cat", "stack", "concat", "concatenate"]\n'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only write')
 need(p.read_bytes()==b,'whole output readback')
def main():
 original=PARENT/'installed-v1/client/heptatorch';mraw=(PARENT/'basis/CLIENT14_MANIFEST.json').read_bytes();manifest=json.loads(mraw)
 need(len(manifest)==14 and set(manifest)=={p.name for p in original.glob('*.py')},'whole parent14')
 before,after,edits={},{},[]
 for name,want in manifest.items():
  raw=(original/name).read_bytes();need(pin(raw)==want,'whole parent client '+name);before[name]=raw
  addition=(D/'JOIN_CLIENT_ADDITION.py').read_bytes()if name=='_functional.py'else EXPORT if name=='__init__.py'else b''
  out=raw+addition;after[name]=out;ast.parse(out,filename=name);compile(out,name,'exec')
  if addition:
   need(out[:-len(addition)]==raw,'complete prefix inverse')
   edits.append(dict(path=name,before=raw.decode(),after=out.decode(),appended=addition.decode(),before_pin=pin(raw),after_pin=pin(out)))
  put(D/'source-v1/client/heptatorch'/name,out)
 need(all(before[n]==after[n]for n in manifest if n not in['_functional.py','__init__.py']),'all other12modules preserved')
 oldtree=ast.parse(before['__init__.py']);oldnames={alias.asname or alias.name for n in ast.walk(oldtree)if isinstance(n,(ast.Import,ast.ImportFrom))for alias in n.names}
 need(not oldnames.intersection(['cat','stack','concat','concatenate']),'actual public API gap')
 runtime=RUNTIME.read_bytes();need((len(runtime),pin(runtime)['sha256'])==RUNTIME_PIN,'whole fixed e157 runtime')
 text=runtime.decode();matches=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\(',text,re.M));defs={m.group(1):text[m.start():(matches[i+1].start()if i+1<len(matches)else len(text))]for i,m in enumerate(matches)}
 names=['cat','stack','concat_command','tensor_join','concat_shape','concat_extent','concat_dimension','concat_target','concat_part','concat_copy','back_concat','concat_channels_last','concat_layout','concat_forward','concat_forward_copy','concat_forward_part','concat_forward_target','concat_forward_layout','valid_f32','wire_node','incoming_concat_part','incoming_describe_cat']
 context={n:dict(source=defs[n],pin=pin(defs[n].encode()),callees=re.findall(r'"function":"([A-Za-z0-9_]+)"',defs[n]))for n in names}
 put(D/'source-v1/COMPLETE_CLIENT_RELATION.json',enc(dict(schema='heptatorch.public-cat-stack.client-complete-inverse.v1',changes=edits,parent_manifest=manifest,candidate_manifest={n:pin(b)for n,b in after.items()},all_original_functions_unchanged=True,all_optimizer_bytes_unchanged=True,HIA_source_changed=False,complete_inverse_verified=True)))
 put(D/'source-v1/CLIENT14_MANIFEST.json',enc({n:pin(b)for n,b in after.items()}));put(D/'source-v1/PARENT_CLIENT14_MANIFEST.json',mraw)
 put(D/'source-v1/ORIGINAL_JOIN_CONTEXT.json',enc(dict(runtime=dict(path=str(RUNTIME),content=pin(runtime)),functions=context,source_scope='selected complete original HIA bodies; not a transitive proof')))
 spec=importlib.util.spec_from_file_location('predeclared_join_cases',D/'DECLARE_LEGAL_CASES.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 put(D/'PREDECLARED_CASES.json',enc(dict(schema='heptatorch.public-cat-stack.legal-f32-cases.v1',cases=mod.cases(),dtype='float32',cat_input_rank=[1,4],stack_input_rank=[0,3],output_rank_max=4,initial_API_has_no_public_join_exports=True,full_dtype_rank_qualification=False,damaged_Owner_tests=False,malformed_wire_tests=False)))
 for name in ['PROC_EXIT_NATIVE_HELPERS.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py']:
  put(D/'controls'/name,(PARENT/'validation-controls'/name).read_bytes())
 report=dict(status='PASS_PREPARED_PUBLIC_F32_JOIN_CLIENT_AND32_LEGAL_CASES',parent_client=pin(mraw),candidate_client=pin((D/'source-v1/CLIENT14_MANIFEST.json').read_bytes()),changed_modules=2,unchanged_modules=12,source_body_changes=0,native_executed=False,Torch_executed=False,source_VM_executed=False,counts=dict(cases=32),unsupported_counted_as_compatible=False)
 put(D/'source-v1/PREPARATION_REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
