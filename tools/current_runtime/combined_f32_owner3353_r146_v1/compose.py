#!/usr/bin/env python3
"""Compose the disjoint complete F32 native and legacy/Owner source deltas."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=dict(bytes=10930800,sha256="07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad")
NATIVE=dict(bytes=10970697,sha256="2cc0ba052eac24f2438af023d54e08897d3cf2134efdbd2b56c4a8bba8ed3cef")
LEGACY=dict(bytes=10949847,sha256="c73697f62e5353eabbcce6ca222cab97d7463a4c719c8af42c7a63ba72772693")
CHANGED=("back_unary","sigmoidf","tanhf")
ADDED=("partialempty58_r142_unretained_freed","partialempty58_r142_valid")
SHARED=("ranknf32nonleafmath_q60mul","ranknf32nonleafmath_q60ratio","ranknf32nonleafmath_tanh_word")
READONLY_OPS=set("bit.and bit.or buffer.load buffer.len call compare.eq compare.ge compare.gt compare.lt compare.le compare.ne const int.add.wrap int.cast int.mul.wrap int.shl.checked int.shr.checked int.sub.wrap select bool.and bool.or".split())
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 return b
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(name):
 p=HERE/name;s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated producer with assertions")
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("parent","base","legacy","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();indexraw=read(HERE/"source-index.json");index=json.loads(indexraw)
 need(set(x.name for x in HERE.iterdir())==set(index["files"])|{"source-index.json"},"complete producer package")
 for n,w in index["files"].items():
  raw=read(HERE/n);need(pin(raw)==w,"complete package identity "+n)
  if n.endswith(".py"):ast.parse(raw)
 S=module("basis-source-checker.py");C=module("basis-call-checker.py");V=module("basis-ssa-slot-checker.py")
 base=read(a.base);parent=read(a.parent);legacy=read(a.legacy)
 need(pin(base)==BASE and pin(parent)==NATIVE and pin(legacy)==LEGACY,"three complete admitted parent sources")
 b=S.functions(base);n=S.functions(parent);l=S.functions(legacy)
 need(len(b)==3335 and len(n)==3351 and len(l)==3340 and set(b)<=set(n)&set(l),"complete source populations")
 nc={k for k in b if b[k]!=n[k]};lc={k for k in b if b[k]!=l[k]}
 need(tuple(sorted(lc))==CHANGED and len(nc)==12 and not nc&lc,"disjoint existing-function changes")
 na=set(n)-set(b);la=set(l)-set(b)
 need(len(na)==16 and la==set(SHARED)|set(ADDED) and na&la==set(SHARED),"complete disjoint additive inventories")
 need(all(n[k]==l[k] for k in SHARED),"all shared new Q60 bodies byte-identical")
 need(all(n[k]==b[k] for k in CHANGED) and not set(ADDED)&set(n),"legacy original bodies unchanged in native parent")
 source=parent;inverse=[]
 for name in CHANGED:
  need(source.count(n[name])==1,"one complete legacy replacement")
  source=source.replace(n[name],l[name],1)
  inverse.append(dict(name=name,original=n[name].decode(),replacement=l[name].decode(),original_identity=pin(n[name]),replacement_identity=pin(l[name])))
 suffix=b"".join(l[k] for k in ADDED);source+=suffix
 recovered=source[:-len(suffix)];need(source.endswith(suffix),"complete appended helper inverse")
 for e in reversed(inverse):
  old=e["original"].encode();new=e["replacement"].encode();need(recovered.count(new)==1,"one inverse body");recovered=recovered.replace(new,old,1)
 need(recovered==parent,"every native3351 parent byte recovered")
 current=S.functions(source);need(len(current)==3353 and set(current)==set(n)|set(ADDED),"exact combined function census")
 need(all(current[k]==v for k,v in n.items() if k not in CHANGED),"all3348 other native functions byte-identical")
 need(all(current[k]==l[k] for k in (*CHANGED,*SHARED,*ADDED)),"all original legacy contributions retained")
 for name,body in current.items():S.check_function(name,body)
 external=C.check_calls({k:v.decode() for k,v in n.items()},{k:v.decode() for k,v in current.items()})
 need(S.external(n)==S.external(current),"unchanged external runtime dependencies")
 slots={k:V.highest_slot(v) for k,v in current.items()};need(max(slots.values())<=2047,"unchanged native SSA slot ceiling")
 ro=json.loads(read(HERE/"readonly-basis.json"));se=json.loads(read(HERE/"semantic-basis.json"))
 for group in (ro,se):
  for name,e in group["functions"].items():
   want=dict(bytes=e["bytes"],sha256=e["sha256"]);body=e["body"].encode()
   need(n[name]==l[name]==current[name]==body and pin(body)==want,"whole original Owner dependency "+name)
 closure={};pending=list(ADDED)
 while pending:
  name=pending.pop()
  if name in closure:continue
  body=current[name];closure[name]=body;targets=[m[1].decode() for m in S.CALL.finditer(body)]
  need(set(targets)<=set(current),"closed Owner read-only dependency graph");pending.extend(targets)
 need(set(closure)==set(ro["functions"])|set(ADDED),"exact original read-only closure")
 ops={}
 for name,body in closure.items():
  defs=re.findall(rb"^  [^=\n]+ = ",body,re.M);seen=re.findall(rb"^  [^=\n]+ = ([A-Za-z_][A-Za-z0-9_.]*)\(",body,re.M)
  names={x.decode() for x in seen};need(len(defs)==len(seen) and names<=READONLY_OPS,"all selected-helper operations remain read-only");ops[name]=sorted(names)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 delta=b"".join(current[k] for k in (*CHANGED,*ADDED));(a.output/"complete-delta.hepta").write_bytes(delta)
 inverse_report=dict(schema="heptatorch.combined-f32-owner3353.whole-parent-inverse.r146.v1",parent=NATIVE,source=pin(source),replacements=inverse,appended_suffix=suffix.decode(),whole_parent_inverse=True)
 save(a.output/"parent-inverse.json",inverse_report)
 need(read(a.base)==base and read(a.parent)==parent and read(a.legacy)==legacy,"all three complete sources unchanged")
 for name,want in index["files"].items():need(pin(read(HERE/name))==want,"all producer dependencies unchanged")
 need(read(HERE/"source-index.json")==indexraw,"complete source index unchanged")
 result=dict(schema="heptatorch.combined-f32-owner3353.source.r146.v1",status="PASS_COMPLETE_SOURCE_ONLY",source=pin(source),parent=NATIVE,base=BASE,legacy=LEGACY,functions=3353,changed=list(CHANGED),added=list(ADDED),shared_added_identical=list(SHARED),native_changed_from_base=sorted(nc),disjoint_existing_function_changes=True,all3348_native_functions_unchanged=True,whole_parent_inverse=True,all3353_function_SSA_checked=True,highest_ssa_slot=max(slots.values()),native_SSA_slot_limit=2047,complete_call_arities_and_DAG_checked=True,external_calls=external,source_index=pin(indexraw),source_inputs=index["files"],readonly_closure_complete=True,readonly_operations=ops,semantic_witnesses_unchanged=sorted(se["functions"]),all_legacy_contributions_byte_identical=True,factor_and_outer_multiply_have_separate_rounding=True,native_executed=False,numerical_qualification_transferred=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False)
 save(a.output/"report.json",result);print(json.dumps({k:result[k] for k in ("status","source","functions","changed","added")}),flush=True)
if __name__=="__main__":main()
