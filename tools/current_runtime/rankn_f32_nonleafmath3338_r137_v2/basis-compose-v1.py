#!/usr/bin/env python3
"""Append three F32 nonleaf numerical helpers to exact 3335, without changing graph entry."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10930800,sha256="07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad")
NAMES=("ranknf32nonleafmath_forward_word","ranknf32nonleafmath_vjp_word","ranknf32nonleafmath_words")
SOURCE_CHECKER=dict(bytes=9493,sha256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7")
CALL_CHECKER=dict(bytes=12760,sha256="2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary whole input")
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete read")
 return raw
def module(name):
 p=HERE/name;s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def block(body,name):
 m=re.search(r"^block "+re.escape(name)+r"\([^\n]*\)\n([\s\S]*?)(?=^block |^end\n)",body,re.M)
 need(m is not None,"complete numerical block: "+name);return m[1]
def expression(body,name,bindings,load=None,jump=False):
 env=dict(bindings);trace=[];result=None
 for line in block(body,name).splitlines():
  c=re.fullmatch(r'  (\w+):u64 = const\(\) (\{.*\})',line)
  if c:env[c[1]]=("word",json.loads(c[2])["value"]);continue
  c=re.fullmatch(r'  (\w+):u64 = call\(([^)]*)\) \{"function":"(\w+)"\}',line)
  if c:
   args=c[2].split(",") if c[2] else []
   if c[3]=="tget":
    need(load is not None and args==load,"exact saved output read");env[c[1]]=("input","saved_output");continue
   need(c[3] in ("mulf","subf") and all(x in env for x in args),"only known F32 numerical word calls")
   value=("call",c[3],tuple(env[x] for x in args));env[c[1]]=value;trace.append(value);continue
  c=re.fullmatch(r"  ret\((\w+)\)",line)
  if c:need(not jump and result is None,"single result");result=env[c[1]];continue
  c=re.fullmatch(r"  jump \w+\(([^)]*)\)",line)
  if c:need(jump and result is None,"single inherited numerical result");result=env[c[1].split(",")[-1]];continue
  raise ValueError("unparsed complete numerical instruction: "+line)
 need(result is not None,"whole numerical result");return result,trace
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source gate")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 ir=read(HERE/"source-index.json");idx=json.loads(ir)
 need(set(x.name for x in HERE.iterdir())==set(idx["files"])|{"source-index.json"},"complete package census")
 for name,w in idx["files"].items():
  raw=read(HERE/name);need(pin(raw)==w,"whole source dependency: "+name)
  if name.endswith(".py"):ast.parse(raw)
 need(pin(read(HERE/"basis-source-checker.py"))==SOURCE_CHECKER and pin(read(HERE/"basis-call-checker.py"))==CALL_CHECKER,"unchanged original validators")
 S=module("basis-source-checker.py");C=module("basis-call-checker.py")
 parent=read(a.parent);need(pin(parent)==PARENT,"exact complete 3335 parent")
 before=S.functions(parent);need(len(before)==3335,"complete parent function population")
 need(not set(NAMES)&set(before),"new namespace unassigned")
 raw=read(HERE/"kernels.hepta");new=S.functions(raw)
 need(tuple(new)==NAMES and b"".join(new.values())==raw,"all authored bytes are exactly three complete functions")
 protected=json.loads(read(HERE/"protected-parent-functions.json"))
 for name,w in protected.items():need(pin(before[name])==w,"complete unchanged numerical basis: "+name)
 inv=json.loads(read(HERE/"specialization-inverses.json"));need(inv["parent"]==PARENT,"same exact specialization parent")
 for d in inv["specializations"]:
  old=before[d["basis"]];out=old.decode()
  need(pin(old)==d["basis_pin"],"whole specialization basis")
  for x,y in d["edits"]:
   need(out.count(x)==1 and y not in out,"one complete specialization context")
   out=out.replace(x,y,1)
  need(out.encode()==new[d["name"]] and pin(out.encode())==d["new_pin"],"exact specialized function body")
  recovered=out
  for x,y in reversed(d["edits"]):
   need(recovered.count(y)==1,"unique inverse context");recovered=recovered.replace(y,x,1)
  need(recovered.encode()==old,"complete original function recovered")
 basis_map={"basis-forward-word.hepta":"ranknf64suffix_forward_word","basis-words.hepta":"ranknf64partialversion_words","basis-back-unary.hepta":"back_unary"}
 for filename,name in basis_map.items():need(read(HERE/filename)==before[name],"whole supplied basis matches current parent")
 vjp=new["ranknf32nonleafmath_vjp_word"].decode();back=before["back_unary"].decode()
 sig_old=expression(back,"b18",{"v196":("input","gradient")},["v189","v190","v195"],True)
 sig_new=expression(vjp,"sigmoid",{"sigmoid_gradient":("input","gradient"),"sigmoid_saved_output":("input","saved_output")})
 tan_old=expression(back,"b21",{"v227":("input","gradient")},["v220","v221","v226"],True)
 tan_new=expression(vjp,"tanh",{"tanh_gradient":("input","gradient"),"tanh_saved_output":("input","saved_output")})
 need(sig_old==sig_new and tan_old==tan_new,"exact F32 saved-output expression trees and ordered primitive calls")
 need(inv["vjp"]["basis_pin"]==pin(before["back_unary"]) and inv["vjp"]["operations"]==[14,15],"fixed inherited VJP domain")
 need(S.external(new)=={"addf","mulf","subf","sigmoidf","tanhf","ranknmmad3128_shape_equal","tensor_dtype","dptr","getw","ranknmmad3128_linear_word","ranknmm_restore_v1_store","terror"},"exact complete new direct dependency set")
 source=parent+raw;after=S.functions(source)
 need(len(after)==3338 and tuple(after)==tuple(before)+NAMES,"exact full successor function census and order")
 need(source[:-len(raw)]==parent and source[len(parent):]==raw,"entire prefix and suffix byte inverse")
 need(all(after[name]==body for name,body in before.items()),"all 3335 original functions byte-identical")
 for name,body in after.items():S.check_function(name,body)
 external=C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in after.items()})
 need(S.external(before)==S.external(after),"no new external calls")
 need(not re.search(rb'"function":"(?:add64|mul64|sub64|fma64|f64[^"]*|.*to64[^"]*|.*from64[^"]*)"',raw),"no F64 numerical operation or cast in new helpers")
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(source)
 def save(name,q):(a.output/name).write_text(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+"\n")
 parent_inverse=dict(schema="heptatorch.rankn-f32-nonleafmath.entire-parent-inverse.r137.v1",parent=PARENT,source=pin(source),appended=pin(raw),appended_offset=len(parent),append_order=list(NAMES),restored_parent=pin(source[:-len(raw)]),complete_parent_inverse=True,changed_parent_functions=[])
 save("inverse.json",parent_inverse)
 need(read(a.parent)==parent and read(HERE/"source-index.json")==ir,"whole parent and index remain unchanged")
 for name,w in idx["files"].items():need(pin(read(HERE/name))==w,"final complete source dependency: "+name)
 report=dict(schema="heptatorch.rankn-f32-nonleafmath.source.r137.v1",status="PASS_COMPLETE_SOURCE_ONLY",parent=PARENT,source=pin(source),functions=3338,parent_functions=3335,added=list(NAMES),changed=[],whole_delta=pin(raw),complete_parent_inverse=True,all3335_original_functions_unchanged=True,complete_specialization_inverses=True,ordered_F32_VJP_expression_trees_and_calls_match_original=True,all3338_function_SSA_checked=True,complete_call_arities_and_DAG_checked=True,original_graph_admission_allocator_Owner_and_entry_unchanged=True,new_external_dependencies=False,F64_math_or_final_cast_used=False,word_dtype=0,operation_domain=[14,15],protected_functions=protected,external_calls=external,source_index=pin(ir),source_inputs=idx,all_inputs_unchanged=True,native_executed=False,numerically_qualified=False,global_registry_changed=False,full_pytorch_rewrite_complete=False)
 save("report.json",report);print(json.dumps({k:report[k] for k in ("status","source","functions","added","changed")}),flush=True)
if __name__=="__main__":main()
