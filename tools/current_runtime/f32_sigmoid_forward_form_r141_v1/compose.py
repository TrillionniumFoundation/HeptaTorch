#!/usr/bin/env python3
"""Match the fixed Torch scalar and vector sigmoid expression."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10930800,sha256="fb2aade9a5370e95e727689f5714fa0ba876cd49563a30314c0d7c2ea4edfd00")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary whole source")
 raw=p.read_bytes();b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input");return raw
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(name):
 p=HERE/name;sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source composition")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 indexraw=read(HERE/"source-index.json");index=json.loads(indexraw)
 need(set(x.name for x in HERE.iterdir())==set(index["files"])|{"source-index.json"},"whole package census")
 for name,want in index["files"].items():
  raw=read(HERE/name);need(pin(raw)==want,"whole source pin: "+name)
  if name.endswith(".py"):ast.parse(raw)
 S=module("basis-source-checker.py");C=module("basis-call-checker.py")
 parent=read(a.parent);need(pin(parent)==PARENT,"exact current3335 source");before=S.functions(parent);need(len(before)==3335,"whole parent population")
 old=read(HERE/"original-sigmoid.hepta");new=read(HERE/"sigmoid.hepta");inv=json.loads(read(HERE/"function-inverse.json"))
 need(before["sigmoidf"]==old and list(S.functions(new))==["sigmoidf"],"whole original and replacement bodies")
 need(inv["original"]==pin(old) and inv["derived"]==pin(new) and len(inv["edits"])==1,"one numeric block replacement")
 edit=inv["edits"][0];l=edit["before"].encode();r=edit["after"].encode();at=edit["offset"]
 need(old[at:at+len(l)]==l and old.count(l)==1 and old.replace(l,r,1)==new,"complete forward replacement")
 need(new.count(r)==1 and new.replace(r,l,1)==old,"complete original function inverse")
 official=read(HERE/"official-UnaryOpsKernel.cpp")
 need(b"return (static_cast<scalar_t>(1) / (static_cast<scalar_t>(1) + std::exp((-a))));" in official and b"a = (Vectorized<scalar_t>(static_cast<scalar_t>(1)) + a.neg().exp()).reciprocal();" in official,"complete official scalar and vector sigmoid form")
 need(parent.count(old)==1,"one whole original body");source=parent.replace(old,new,1)
 need(source.count(new)==1 and source.replace(new,old,1)==parent,"complete entire parent inverse")
 after=S.functions(source);need(set(after)==set(before) and [n for n in before if before[n]!=after[n]]==["sigmoidf"],"one whole changed function")
 for name,body in after.items():S.check_function(name,body)
 calls=C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in after.items()})
 need(S.external(before)==S.external(after),"no new external dependency")
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 inverse=dict(schema="heptatorch.f32-sigmoid-forward-form.complete-parent-inverse.r141.v1",parent=PARENT,source=pin(source),original_offset=parent.index(old),original=old.decode(),replacement=new.decode(),original_identity=pin(old),replacement_identity=pin(new),whole_parent_inverse=True)
 save(a.output/"parent-inverse.json",inverse)
 need(read(a.parent)==parent and read(HERE/"source-index.json")==indexraw,"whole parent and index unchanged")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"final whole source pin")
 result=dict(schema="heptatorch.f32-sigmoid-forward-form.complete-source.r141.v1",status="PASS_COMPLETE_SOURCE_ONLY",parent=PARENT,source=pin(source),functions=3335,changed=["sigmoidf"],added=[],all3334_unrelated_functions_unchanged=True,whole_parent_inverse=True,all3335_function_SSA_checked=True,complete_call_arities_and_DAG_checked=True,external_calls=calls,source_index=pin(indexraw),source_inputs=index["files"],official_source=pin(official),original_public_dispatch_and_ordinary57_unchanged=True,original_Saved_and_Owner_functions_unchanged=True,exact_scalar_and_vector_F32_order="1 / (1 + exp(-x))",F32_rounding_after_each_original_primitive=True,native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(a.output/"report.json",result);print(json.dumps({k:result[k] for k in ("status","source","functions","changed")}),flush=True)
if __name__=="__main__":main()
