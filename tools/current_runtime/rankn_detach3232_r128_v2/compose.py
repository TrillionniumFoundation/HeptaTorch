#!/usr/bin/env python3
"""Emit rank5..64 F32/F64 detach aliases on the exact current3227 HIA source."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREFIX="rankndetach3227_"
PARENT=dict(bytes=10640117,sha256="629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39")
FIXED={
 "basis-hia-dsl.py":dict(bytes=50301,sha256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"),
 "basis-source-checker.py":dict(bytes=9493,sha256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
 "basis-call-checker.py":dict(bytes=12760,sha256="2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"),
 "basis-build-portable.py":dict(bytes=18770,sha256="6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
}
WRAPPED=("command_argument","detach","int64mm2962_publish")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary whole source");b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"stable whole source")
 return b
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def derive(old,dsl):
 tree=ast.parse(dsl);names={"need","args","Function","result","error"};nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 need({n.name for n in nodes}==names and len(nodes)==5,"entire fixed DSL implementation")
 env=dict(json=json,PREFIX=PREFIX);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(HERE/"basis-hia-dsl.py"),"exec"),env)
 F,args,result,error=(env[n] for n in ("Function","args","result","error"))
 added,replaced,inverses={},{},{}
 def add(f):need(f.name not in old and f.name not in added,"new function");added[f.name]=f.done()
 def replace(name,f):
  body=f.done();a="fn "+f.name+"(";b="fn "+name+"(";need(body.count(a)==1,"exact wrapper declaration");replaced[name]=body.replace(a,b,1)
 def eq(f,a,b):return f.op("compare.eq",a,f.const(b))
 # Read-only admission checks live nodes before touching their full geometry.
 f=F("candidate",args("s","node"));s,node=f.start
 live=f.call("f64ranknfill3219_readonly_rankn_previous_valid",s,node)
 f.branch(eq(f,live,1),"rank",[s,node],"no",[])
 s,node=f.block("rank",args("s","node"));p=f.call("dptr",s,node);rank=f.load(s,p)
 selected=f.op("bool.and",f.op("compare.ge",rank,f.const(5)),f.op("compare.le",rank,f.const(64)))
 f.branch(selected,"family",[s,node],"no",[])
 s,node=f.block("family",args("s","node"));f.ret(f.call("f64ranknfill3219_readonly_ranknmmad3128_any",s,node))
 result(f,"no",0);add(f)
 # Both original bodies survive byte for byte except their fresh declaration.
 for name in WRAPPED:
  alias=PREFIX+"previous_"+name;a="fn "+name+"(";b="fn "+alias+"(";need(old[name].count(a)==1,"whole fallback declaration")
  body=old[name].replace(a,b,1);need(body.replace(b,a,1)==old[name],"whole original fallback inverse")
  added[alias]=body;inverses[name]=dict(original=pin(old[name]),alias=alias,derived=pin(body),before=a,after=b,complete_original_inverse=True)
 f=F("command_argument",args("s","opcode","position","raw"));s,opcode,position,raw=f.start
 selected=f.op("bool.and",eq(f,opcode,19),eq(f,position,1))
 f.branch(selected,"lookup",[s,opcode,position,raw],"previous",[s,opcode,position,raw])
 s,opcode,position,raw=f.block("lookup",args("s","opcode","position","raw"));node=f.call("rankn_previous_public_node",s,raw)
 f.branch(eq(f,node,0),"zero",[],"candidate",[s,opcode,position,raw,node])
 s,opcode,position,raw,node=f.block("candidate",args("s","opcode","position","raw","node"))
 valid=f.own("candidate",s,node);f.branch(eq(f,valid,1),"done",[node],"previous",[s,opcode,position,raw])
 node,=f.block("done",args("node"));f.ret(node)
 s,opcode,position,raw=f.block("previous",args("s","opcode","position","raw"));f.ret(f.own("previous_command_argument",s,opcode,position,raw))
 result(f,"zero",0);replace("command_argument",f)
 # New geometry has its own hold. Data and logical Version use the original
 # bind_alias primitive; no graph edge, view root or gradient binding is copied.
 f=F("make",args("s","node"));s,node=f.start;p=f.call("dptr",s,node)
 rank=f.load(s,p);count=f.load(s,p,8);dtype=f.load(s,p,576);width=f.call("dtype_width",dtype)
 storage=f.call("so_storage_live",s,f.load(s,p,216));storage_bytes=f.call("so_uget",s,f.at(storage,24))
 elements=f.op("int.div.checked",storage_bytes,width);offset=f.op("int.div.checked",f.load(s,p,232),width)
 geometry=f.call("alloc",s,f.op("int.add.wrap",f.const(64),f.op("int.mul.wrap",rank,f.const(16))))
 status=f.call("getw",s,f.const(0));ok=f.op("bool.and",eq(f,status,0),f.op("compare.ne",geometry,f.const(0)))
 f.branch(ok,"geometry",[s,node,rank,count,dtype,elements,offset,geometry],"zero",[])
 s,node,rank,count,dtype,elements,offset,geometry=f.block("geometry",args("s","node","rank","count","dtype","elements","offset","geometry"))
 hold=f.call("getw",s,f.const(80));dimension_bytes=f.op("int.mul.wrap",rank,f.const(8));shape=f.at(geometry,64);strides=f.op("int.add.wrap",shape,dimension_bytes)
 source_shape=f.call("rankn_shape_base",s,node);source_strides=f.call("rankn_stride_base",s,node)
 f.call("rankn_copy_same_buffer_bytes",s,source_shape,shape,dimension_bytes);f.call("rankn_copy_same_buffer_bytes",s,source_strides,strides,dimension_bytes)
 created=f.call("rankn_make_descriptor",s,dtype,rank,count,elements,offset,geometry,hold,node)
 f.branch(f.op("compare.ne",created,f.const(0)),"validate",[s,created],"zero",[])
 s,node=f.block("validate",args("s","node"));valid=f.call("ranknmmad3128_plain",s,node)
 f.branch(eq(f,valid,1),"done",[node],"corrupt",[s])
 node,=f.block("done",args("node"));f.ret(node)
 result(f,"zero",0);error(f,"corrupt",9);add(f)
 f=F("detach",args("s","node"));s,node=f.start;valid=f.own("candidate",s,node)
 f.branch(eq(f,valid,1),"selected",[s,node],"previous",[s,node])
 s,node=f.block("selected",args("s","node"));f.ret(f.own("make",s,node))
 s,node=f.block("previous",args("s","node"));f.ret(f.own("previous_detach",s,node));replace("detach",f)
 # The generic legacy dispatcher publishes opcode19 after detach returns.
 # Preserve its complete old publisher, and admit only this clean new result
 # to the unchanged full rank-N retained/public-handle implementation.
 f=F("int64mm2962_publish",args("s","node","opcode"));s,node,opcode=f.start
 f.branch(eq(f,opcode,19),"candidate",[s,node,opcode],"previous",[s,node,opcode])
 s,node,opcode=f.block("candidate",args("s","node","opcode"));valid=f.own("candidate",s,node)
 f.branch(eq(f,valid,1),"plain",[s,node,opcode],"previous",[s,node,opcode])
 s,node,opcode=f.block("plain",args("s","node","opcode"));valid=f.call("ranknmmad3128_plain",s,node)
 f.branch(eq(f,valid,1),"fresh",[s,node,opcode],"previous",[s,node,opcode])
 s,node,opcode=f.block("fresh",args("s","node","opcode"));p=f.call("dptr",s,node)
 clean=f.op("bit.or",f.load(s,p,208),f.load(s,p,400))
 f.branch(eq(f,clean,0),"publish",[s,node],"previous",[s,node,opcode])
 s,node=f.block("publish",args("s","node"));f.ret(f.call("ranknmmad3128_publish",s,node))
 s,node,opcode=f.block("previous",args("s","node","opcode"));f.ret(f.own("previous_int64mm2962_publish",s,node,opcode));replace("int64mm2962_publish",f)
 need(len(added)==5 and set(replaced)==set(WRAPPED),"exact five new helpers/aliases and three wrappers")
 return added,replaced,inverses
def closure(functions,roots):
 found=set();todo=list(roots);external=set()
 while todo:
  name=todo.pop()
  if name in found:continue
  if name not in functions:external.add(name);continue
  found.add(name);todo.extend(re.findall(r'"function":"([^"]+)"',functions[name]))
 return sorted(found),sorted(external)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unoptimized source producer")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 inputs={};raw=read(a.parent);need(pin(raw)==PARENT,"exact complete3227 parent");inputs[str(a.parent.absolute())]=PARENT
 for name,want in FIXED.items():need(pin(read(HERE/name))==want,"complete original source dependency");inputs[str(HERE/name)]=want
 inputs[str(Path(__file__).resolve())]=pin(read(__file__))
 S=module(HERE/"basis-source-checker.py","rankndetach_complete_source_checks");C=module(HERE/"basis-call-checker.py","rankndetach_complete_call_checks");P=module(HERE/"basis-build-portable.py","rankndetach_complete_parser")
 before_bytes=S.functions(raw);before={n:b.decode() for n,b in before_bytes.items()};need(len(before)==3227 and PREFIX not in raw.decode(),"complete parent census/fresh prefix")
 added,replaced,inverses=derive(before,read(HERE/"basis-hia-dsl.py"));source=raw.decode()
 for name,body in replaced.items():need(source.count(before[name])==1,"one complete replacement");source=source.replace(before[name],body,1)
 suffix="".join(added[n] for n in sorted(added));source+=suffix;restored=source[:-len(suffix)]
 for name in reversed(WRAPPED):need(restored.count(replaced[name])==1,"one complete inverse replacement");restored=restored.replace(replaced[name],before[name],1)
 need(restored.encode()==raw,"whole current3227 parent inverse")
 after_bytes=S.functions(source.encode());after={n:b.decode() for n,b in after_bytes.items()}
 need(len(after)==3232 and set(after)==set(before)|set(added),"complete3232 census")
 need(all(after[n]==body for n,body in before.items() if n not in WRAPPED),"all3224 other complete bodies unchanged")
 for name,body in after_bytes.items():S.check_function(name,body)
 parsed=P.parse_source(source.encode());need(parsed["definitions"]==after_bytes and not parsed["imports"] and not parsed["exports"],"complete original strict production envelopes")
 external=C.check_calls(before,after);pure,px=closure(after,[PREFIX+"candidate"])
 forbidden=('"function":"putw"','"function":"terror"','"function":"typed_store"','"function":"so_put"','buffer.store(','buffer.store_bytes(','buffer.try_new(','owner.drop(')
 need(not px and all(not any(t in after[n] for t in forbidden) for n in pure),"complete candidate closure is read-only/no error publication/no allocation")
 needed,ex=closure(after,[*WRAPPED,*added])
 need(all(pin(read(p))==w for p,w in inputs.items()),"all complete source inputs unchanged")
 report=dict(schema="heptatorch.rankn-detach.complete-source.r128.v2",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(source),parent_functions=3227,functions=3232,changed_functions=list(WRAPPED),added_functions=sorted(added),unchanged_parent_functions=3224,whole_parent_inverse=True,complete_parent_inverse=True,whole_function_inverses=inverses,all_function_SSA_checked=True,native_call_arity_checked=True,native_call_DAG_checked=True,exact_external_calls=external,strict_source_parser={k:parsed[k] for k in ("functions","blocks","instructions")},readonly_candidate_closure=pure,complete_dependency_closure=needed,complete_external_dependency_closure=ex,original_bodies={n:before[n] for n in WRAPPED},inputs=inputs,all_complete_inputs_unchanged=True,dtypes=[0,4],ranks=[5,64],public_opcode=19,shared_Storage=True,shared_Version=True,independent_geometry=True,gradient_parent_not_retained=True,old_requires_grad_entry_unchanged=True,GC_audit_backward_gradient_assignment_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source.encode());(a.output/"complete-delta.hepta").write_text("".join(replaced.values())+suffix);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions","changed_functions","added_functions")}),flush=True)
if __name__=="__main__":main()
