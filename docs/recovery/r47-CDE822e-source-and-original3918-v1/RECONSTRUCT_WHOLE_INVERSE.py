"""Reconstruct the exact original full82/two14 inverse from an existing CDE parent assembly."""
import argparse,hashlib,importlib.util,json,pathlib,sys,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 a=argparse.ArgumentParser();a.add_argument("--parent-assembly",type=pathlib.Path,required=True);a.add_argument("--output",type=pathlib.Path,required=True);q=a.parse_args()
 h=pathlib.Path(__file__).resolve().parent;facts=json.loads((h/"SOURCE82_ENDPOINTS_AND_INVERSE.json").read_bytes())
 s=importlib.util.spec_from_file_location("exact_four_instruction_transform",h/"SOURCE_TRANSFORM.py");T=importlib.util.module_from_spec(s);s.loader.exec_module(T)
 def group(folder,pins):
  d={}
  for name,e in pins.items():
   p=q.parent_assembly/folder/name;assert not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();assert pin(b)==e;d[name]=b
  return d
 before=group("source82",facts["source_before82"]);canonical=group("canonical-client14",facts["canonical_before14"]);matching=group("client14",facts["matching_before14"])
 after=T.forward(before);assert T.inverse(after)==before
 for k,b in after.items():assert pin(b)==facts["source_after82"][k]
 pm=lambda d:{k:pin(b)for k,b in sorted(d.items())}
 changed=[k for k in before if before[k]!=after[k]]
 assert set(changed)==set(facts["changed_source_files"])and len(changed)==3 and len(before)==82 and len(canonical)==len(matching)==14
 inverse=dict(schema="r47.none-DE-normalization-row-retention.complete82-client28-inverse.v1",parent_index=facts["frozen_parent"],before82=pm(before),after82=pm(after),canonical14=pm(canonical),matching14=pm(matching),changed={k:dict(before=before[k].decode(),after=after[k].decode(),before_pin=pin(before[k]),after_pin=pin(after[k]))for k in changed},unchanged_source_files=[k for k in sorted(before)if k not in changed],clients_unchanged=True)
 b=enc(inverse);assert pin(b)==facts["original_full_inverse"]["decoded"]
 q.output.mkdir(parents=True,exist_ok=False);p=q.output/"COMPLETE_SOURCE82_CLIENT28_FORWARD_INVERSE.json"
 with p.open("xb")as f:f.write(b)
 assert p.read_bytes()==b
 print(json.dumps(dict(status="PASS_EXACT_ORIGINAL_COMPLETE82_CLIENT28_INVERSE_RECONSTRUCTION",recorded_original_pin=pin(b),native_executed=False,compiler_executed=False),sort_keys=True))
if __name__=="__main__":main()
