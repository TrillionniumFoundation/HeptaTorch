#!/usr/bin/env python3
"""Compose both complete frozen successors, retaining every HIA body and whole inverse."""
import argparse,ast,hashlib,importlib.util,json,os,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=12464498,sha256="73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859")
METADATA=dict(bytes=12485885,sha256="0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1")
AD=dict(bytes=12496776,sha256="8299b017cee0cb67efb698e876da99ef4e6e5a12b27e20f73186f188dee9944a")
STEP=dict(bytes=12532492,sha256="bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406")
HEADER=b"hia-asm.v1 hepta.hia.program.v8 combined_scalar67_leafview_ad3836_v1\n"
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event=="import" and args and str(args[0]).split(".")[0]=="torch":
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("no Torch in source composition")
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("no process in source composition")
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns)
INPUTS={}
def read(p,want=None):
 p=Path(p);s=p.lstat()
 need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"ordinary complete0644 source "+str(p))
 b=p.read_bytes();need(ident(s)==ident(p.lstat()) and len(b)==s.st_size,"stable complete input")
 if want is not None:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"entire fixed input "+str(p))
 row=dict(**pin(b),mode=420,physical=list(ident(s)))
 key=str(p.resolve())
 if key in INPUTS:need(INPUTS[key]==row,"whole same input throughout")
 INPUTS[key]=row;return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==0o644,"entire written output")
def load(p,name):
 read(p);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def closed():
 lock=json.loads(read(HERE/"source-lock.json"))
 rows=lock["files"];need(len(rows)==len({r["path"]for r in rows}),"unique frozen members")
 need(not any(p.is_symlink()for p in HERE.rglob("*")),"no package symlinks")
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}=={r["path"]for r in rows}|{"source-lock.json"},"complete closed joint package")
 for row in rows:read(HERE/row["path"],row)
 return lock
def inverse(before,after,record,before_key="original",after_key="derived",changes_key="changes"):
 need(pin(before)==record[before_key] and pin(after)==record[after_key],"full file inverse pins")
 s=before
 for e in record[changes_key]:
  a=e["before"].encode();b=e["after"].encode();count=e.get("count",1)
  need(s.count(a)==count,"complete counted forward");s=s.replace(a,b)
 need(s==after,"entire forward file equality")
 for e in reversed(record[changes_key]):
  a=e["before"].encode();b=e["after"].encode();count=e.get("count",1)
  need(s.count(b)==count,"complete counted reverse");s=s.replace(b,a)
 need(s==before,"entire inverse file equality")
 return dict(before=pin(before),after=pin(after),changes=len(record[changes_key]),forward_and_reverse_whole_equal=True)
def exact_definitions(raw,D):
 parsed=D.parse_source(raw)["definitions"]
 need(len(parsed)==len(re.findall(rb"^fn ",raw,re.M)),"whole function census")
 header=raw[:raw.index(b"fn ")]
 need(header+b"".join(parsed.values())==raw,"entire source grammar and function ordering")
 return parsed,header
def checked_math(raw,D,C,S):
 parsed,header=exact_definitions(raw,D)
 for n,b in parsed.items():C.check_function(n,b)
 slots=S.inspect_source(raw,D)
 arities={n:len(m[1].split(b","))if m[1]else 0 for n,b in parsed.items()for m in [re.match(rb"^fn \w+\(([^)]*)\)",b)]}
 edges={n:[]for n in parsed};calls=0
 for n,b in parsed.items():
  for m in re.finditer(rb'call\(([^()]*)\) \{"function":"([^"]+)"\}',b):
   callee=m[2].decode();arity=len(m[1].split(b","))if m[1]else 0
   if callee in parsed:
    need(arity==arities[callee],"complete HIA call ABI "+n+" -> "+callee);edges[n].append(callee)
   calls+=1
 sys.setrecursionlimit(10000);grey=set();black=set()
 def visit(n):
  need(n not in grey,"whole call DAG")
  if n in black:return
  grey.add(n)
  for callee in edges[n]:visit(callee)
  grey.remove(n);black.add(n)
 for n in parsed:visit(n)
 return dict(functions=len(parsed),calls=calls,highest_ssa_slot=max(x["highest_ssa_slot"]for x in slots),complete_original_parser_and_all_function_checks=True,complete_call_DAG=True)
def ad_original_controls(A,parent,kernels,current,lock):
 raw=read(HERE/"basis/ad3822/compose.py").decode();tree=ast.parse(raw)
 main=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main")
 start=next(i for i,n in enumerate(main.body)if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="controls")
 stop=next(i for i,n in enumerate(main.body)if i>start and isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and ast.unparse(n.value.func)=="a.output.mkdir")
 nodes=main.body[start:stop];need(len(nodes)==4,"exact original eight-control AST block")
 body=ast.Module(body=nodes,type_ignores=[]);scope=dict(parent=parent,kernels=kernels,current=current,lock=lock)
 exec(compile(ast.fix_missing_locations(body),str(HERE/"basis/ad3822/compose.py")+"::<unchanged-original-controls>","exec"),A.__dict__,scope)
 controls=scope["controls"];need(len(controls)==8 and all(x["rejected"]for x in controls),"all original AD source controls")
 text="\n".join(raw.splitlines()[nodes[0].lineno-1:nodes[-1].end_lineno])+"\n"
 return dict(controls=controls,original_complete_AST_block=pin(text.encode()),unchanged_original_control_code=True)
def verify_joint(candidate,parent,ad,step,D):
 a,ha=exact_definitions(parent,D);c,hc=exact_definitions(ad,D);b,hb=exact_definitions(step,D);d,hd=exact_definitions(candidate,D)
 need(pin(parent)==PARENT and pin(ad)==AD and pin(step)==STEP,"all whole frozen ancestor pins")
 roots={"entry","frame_valid"};c_added=set(c)-set(a);b_added=set(b)-set(a)
 c_changed={n for n in a if c[n]!=a[n]};b_changed={n for n in a if b[n]!=a[n]}
 need(len(a)==3811 and len(c)==3822 and len(b)==3825 and len(d)==3836,"complete four censuses")
 need(len(c_added)==11 and len(b_added)==14 and not(c_added&b_added),"disjoint complete25 helpers")
 need(len(c_changed)==8 and b_changed==roots and not(c_changed&roots),"disjoint exact old function changes")
 need(all(c[n]==a[n]for n in roots),"metadata/AD preserve complete root dispatchers")
 need(set(d)==set(c)|set(b) and hd==HEADER,"closed exact3836 source")
 for n,body in a.items():
  want=b[n]if n in roots else c[n]if n in c_changed else body
  need(d[n]==want,"whole original function selection "+n)
 for n in c_added:need(d[n]==c[n],"all metadata/AD helper bodies unchanged "+n)
 for n in b_added:need(d[n]==b[n],"all step67 helper bodies unchanged "+n)
 expected=HEADER+b"".join(b[n]if n in roots else body for n,body in c.items())+b"".join(body for n,body in b.items()if n in b_added)
 need(candidate==expected,"whole ordered combined source")
 back_ad=hc+b"".join(c[n]if n in roots else d[n]for n in c)
 back_step=hb+b"".join(a[n]if n in c_changed else d[n]for n in b)
 need(back_ad==ad and back_step==step,"both full-source projections exactly equal original successors")
 from_step=dict(b)
 for n in c_changed:from_step[n]=c[n]
 alternative=HEADER+b"".join(from_step[n]for n in a)+b"".join(c[n]for n in c if n in c_added)+b"".join(from_step[n]for n in b if n in b_added)
 need(alternative==candidate,"independent opposite-direction forward composition")
 return dict(parent=PARENT,ad_projection=pin(back_ad),step_projection=pin(back_step),joint=pin(candidate),functions=3836,metadata_and_AD_added=sorted(c_added),step_added=sorted(b_added),metadata_and_AD_changed=sorted(c_changed),step_changed=sorted(roots),old_unrelated_bodies_unchanged=3801,all25_added_functions_whole_equal=True,both_full_source_inverses=True,both_forward_compositions_whole_equal=True)
def joint_controls(candidate,parent,ad,step,D):
 defs,_=exact_definitions(candidate,D);original,_=exact_definitions(parent,D)
 controls=[];mutants=[]
 for label,n in [("metadata-leaf-requires-restored","leaf_requires_grad"),("metadata-release-restored","typedclone2711_previous_tensor_row_release"),("AD-node-valid-restored","f64ad_node_valid"),("AD-audit-restored","f64_dtype_audit"),("new-dispatch-removed","entry"),("new-frame-validation-removed","frame_valid")]:
  mutants.append((label,candidate.replace(defs[n],original[n],1)))
 valid=defs["adam_scalar67_exponent_word_valid"]
 mutants.append(("checked-shift-trap-effect-removed",candidate.replace(valid,valid.replace(b"effects(trap)",b"effects()",1),1)))
 power=defs["adam_scalar67_power_word"]
 mutants.append(("word-power-call-changed",candidate.replace(power,power.replace(b'"function":"adam_scalar67_exponent_word_valid"',b'"function":"integer_i64_to_f64"',1),1)))
 mutants.append(("whole-step-helper-removed",candidate.replace(defs["adam_scalar67_step_word"],b"",1)))
 mutants.append(("whole-AD-helper-removed",candidate.replace(defs["f64leafviewad_requires_v1"],b"",1)))
 for label,bad in mutants:
  need(bad!=candidate,"actual whole source mutation "+label)
  try:verify_joint(bad,parent,ad,step,D)
  except Exception as e:controls.append(dict(name=label,rejected=True,error=str(e)))
  else:raise ValueError("accepted changed joint source "+label)
 need(len(controls)==10,"all10 independent composition rejection controls");return controls
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete source composition")
 os.umask(0o022);ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in("parent","actual-step","output"):ap.add_argument("--"+name,type=Path,required=True)
 args=ap.parse_args();closed();parent=read(args.parent,PARENT);actual_step=read(args.actual_step,STEP)
 need(not args.output.exists()and not args.output.is_symlink(),"fresh independent joint output");args.output.mkdir(parents=True)
 mr=HERE/"basis/metadata3815";ar=HERE/"basis/ad3822";sr=HERE/"basis/step67"
 metadata_inverse=inverse(read(mr/"basis-compose.py"),read(mr/"compose.py"),json.loads(read(mr/"composer-inverse.json")),"basis","derived","edits")
 step_effect_inverse=inverse(read(sr/"previous-compose.py"),read(sr/"compose.py"),json.loads(read(sr/"compose-effect-inverse.json")))
 M=load(mr/"compose.py","joint3836_complete_metadata3815");A=load(ar/"compose.py","joint3836_complete_AD3822");T=load(sr/"compose.py","joint3836_complete_step67")
 D=M.module(mr/"checkers/basis-dense-builder.py","joint3836_original_dense")
 C=M.module(mr/"checkers/basis-source-checker.py","joint3836_original_source")
 S=M.module(mr/"checkers/basis-ssa-slot-checker.py","joint3836_original_slots")
 old_argv=sys.argv[:]
 try:
  sys.argv=[str(mr/"compose.py"),"--parent",str(args.parent),"--checkers",str(mr/"checkers"),"--output",str(args.output/"metadata3815")]
  M.main()
 finally:sys.argv=old_argv
 metadata=read(args.output/"metadata3815/aggregate.hepta",METADATA)
 A.closed();kernels=read(ar/"kernels.hepta");adlock=json.loads(read(ar/"graft-lock.json"))
 ad,meta_definitions,ad_definitions=A.derive(metadata,kernels,adlock);need(pin(ad)==AD,"complete actual3822 source reproduced")
 ad_controls=ad_original_controls(A,metadata,kernels,ad_definitions,adlock)
 ad_checks=checked_math(ad,D,C,S)
 step_text,step_parent,step_new,step_inverses=T.build(parent.decode());step=step_text.encode()
 need(step==actual_step and pin(step)==STEP,"entire actual3825 source reproduced")
 need(step_inverses==json.loads(read(sr/"function-inverses.json")),"all original step function inverses exactly reproduced")
 semantics=T.fixed_semantics(sr/"fixed-torch")
 proof=json.loads(read(sr/"source-proof.json"))
 need(proof["source"]==STEP and proof["whole_inverse"]==step_inverses and proof["fixed_torch_semantics"]==semantics,"complete original step proof critical structures")
 need(proof["complete_parent_function_index"]==[dict(name=n,**pin(v.encode()))for n,v in step_parent.items()] and proof["complete_new_function_index"]==[dict(name=n,**pin(v.encode()))for n,v in step_new.items()],"entire original step parent and new-function indices")
 step_checks=checked_math(step,D,C,S)
 addef,_=exact_definitions(ad,D);stepdef,_=exact_definitions(step,D);parentdef,_=exact_definitions(parent,D)
 candidate=HEADER+b"".join(stepdef[n]if n in("entry","frame_valid")else v for n,v in addef.items())+b"".join(v for n,v in stepdef.items()if n not in parentdef)
 projections=verify_joint(candidate,parent,ad,step,D)
 checks=checked_math(candidate,D,C,S)
 controls=joint_controls(candidate,parent,ad,step,D)
 save(args.output/"ad3822/aggregate.hepta",ad);save(args.output/"step3825/aggregate.hepta",step)
 save(args.output/"aggregate.hepta",candidate)
 current,_=exact_definitions(candidate,D);changes=[]
 for n in parentdef:
  if current[n]!=parentdef[n]:
   save(args.output/"originals"/(n+".hepta"),parentdef[n]);save(args.output/"functions"/(n+".hepta"),current[n])
   changes.append(dict(name=n,before=pin(parentdef[n]),after=pin(current[n]),whole_line_inverse=M.diff(parentdef[n],current[n])))
 for n in current:
  if n not in parentdef:save(args.output/"functions"/(n+".hepta"),current[n])
 save(args.output/"whole-projections.json",encode(projections))
 save(args.output/"changed-original-functions.json",encode(changes))
 save(args.output/"complete-function-index.json",encode([dict(name=n,**pin(v))for n,v in current.items()]))
 save(args.output/"ad3822/source-checks.json",encode(dict(derive_original_whole_inverse=True,previous3821_inverse=adlock["previous_candidate"],grammar=ad_checks,original_controls=ad_controls)))
 save(args.output/"step3825/source-checks.json",encode(dict(whole_actual_source_equal=True,original_whole_function_inverses=True,grammar=step_checks,fixed_torch_semantics=semantics)))
 A.closed();closed()
 for path,w in list(INPUTS.items()):read(Path(path),w)
 need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"pure source composition no backend execution")
 report=dict(schema="heptatorch.scalar67-leafview-ad3836.complete-source.v1",status="PASS_BOTH_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_GRAMMAR_ONLY",parent=PARENT,metadata=METADATA,ad=AD,step=STEP,source=pin(candidate),functions=len(current),whole_projections=projections,original_metadata_composer_whole_file_inverse=metadata_inverse,original_step_composer_effect_inverse=step_effect_inverse,original_metadata_main_executed=True,original_AD_closed_and_derive_executed=True,original_AD_eight_negative_controls=ad_controls,original_step_build_and_complete_proof_reproduced=True,original_checks=checks,joint_negative_controls=controls,source_inputs=INPUTS,all_inputs_whole_bytes_mode_and_identity_rechecked=True,old064_065_066_functions_unchanged=True,all14_step_functions_whole_equal=True,all11_metadata_AD_added_functions_whole_equal=True,protocol="HTOPT067",version=1,audit=AUDIT,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,original14_qualified=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
 save(args.output/"source-admission.json",encode(report))
 print(json.dumps({k:report[k]for k in("status","source","functions","original_checks","audit")}),flush=True)
if __name__=="__main__":main()
