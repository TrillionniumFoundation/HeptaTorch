#!/usr/bin/env python3
"""Compose full F64 input-DAG, Half/BFloat16 leaf matmul and Int64 rank-N native closures."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=9708168,sha256="f2f3aff34f2c672ead4c1addad55e99973ea55a7c62d7b8f2c8c562cc9136aa7")
INPUTS={"half3014/basis-2875-v2-compose.py":{"bytes":41770,"sha256":"a4047aa91d374ac0e99a1bc9456fdd7d018614eafe3402bb5606f4f3df9d07f5"},"half3014/basis-2875-v2-desktop-launcher.py":{"bytes":6254,"sha256":"e51af92d79f12a2fc5a729a05ef51b4307fe8e62cc5c7dfca09e8512ced3b301"},"half3014/basis-forward-kernels.hepta":{"bytes":32291,"sha256":"29dd0947df5b06aa13e77b35d96066228464ba076326d9a231ad805d541aba6e"},"half3014/basis-hia-dsl.py":{"bytes":50301,"sha256":"22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"},"half3014/basis-owned-accumulate.hepta":{"bytes":2446,"sha256":"a2443cd4bab0b15558e5a04d41dac53585a6a997839570a885b521198f1089e8"},"half3014/basis-paired2806.py":{"bytes":13997,"sha256":"a14402a858115c1e59d4447b2799ee923aece367f50f93dd70157b6dac52e8e3"},"half3014/build-dependencies.json":{"bytes":1987,"sha256":"c16163c562019d930d9f7c7f13bae02d6f63e7539ac3de69027df36e80a750a3"},"half3014/build.py":{"bytes":2873,"sha256":"294b707a8a6d97e2266fd3f9caff0c7df99b05194399f959a148a057c5979430"},"half3014/compose.py":{"bytes":45829,"sha256":"a9596e0f441c9679fd7f1c3594df03ea81c275f04ff0ff49f4f9c918759bb3d7"},"half3014/composer-inverse.json":{"bytes":7661,"sha256":"05f1ef8b22c666316691f9f689111eaebd7aebd123f86cbe302b31e4039f15f6"},"half3014/current-parent-dependencies.json":{"bytes":37934,"sha256":"8a5790c3615f2176d0963fcbe031a8cb6a6bc15e1db1774b71e0fe1efd28b71d"},"half3014/current-parent-entry-comparison.json":{"bytes":87616,"sha256":"3179643587e4d501297dc22e550896e098547049218113d07213874969c0d59e"},"half3014/desktop-launcher-inverse.json":{"bytes":3481,"sha256":"131c90afd50400f8e51db441716b660258212dd1ce8c124a6812270be5a4f918"},"half3014/desktop-launcher.py":{"bytes":6064,"sha256":"6ea6e53de9ce7b23860a7f2a0828ea35d42e26dfd32985f31b8c7eeb7bd435ec"},"half3014/local-complete-source-admission-terminal.json":{"bytes":614,"sha256":"e3ec3f84a480df2479ac733b56daea8e2e9ab07c33cdc2401a29b9147e3876d9"},"half3014/local-exact-byte-materialization.json":{"bytes":250,"sha256":"53c12d587e74caef21e8cb9ea4431912bc60629ab9edcf65429d040306ea372f"},"half3014/local-materialization-failed-attempt.json":{"bytes":863,"sha256":"fceb79b81131e150e2aa25338b75dcb8030f7b976dfad9c7278d9c8025614abc"},"half3014/paired-build-derived.py":{"bytes":14039,"sha256":"c3b21f09eb8b06e7b103fc857ad6aa935662afe1913940046994111903869c8f"},"half3014/paired-build-inverse.json":{"bytes":3342,"sha256":"4d1f222fe05ab2ff385244481b86ecb39f88b74eaa82188e9be37eb2a43aa3ea"},"half3014/process.py":{"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"half3014/source-manifest.json":{"bytes":4245,"sha256":"2188502d73e5c7606aaef862429c6811bbb282f029f59b9cd05fe3cc84eddb4e"},"int64/basis-hia-dsl.py":{"bytes":50301,"sha256":"22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"},"int64/basis-int64-v1-compose.py":{"bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},"int64/basis-unified2962-compose-v1.py":{"bytes":10038,"sha256":"bfadf7dc7eec5804334737868cf02592c663cd1bae52def55e432e557b60431f"},"int64/compose.py":{"bytes":10085,"sha256":"a42a02bbf6206dd884da7571cc3826ffee8df6a3b2f6de7435764a1acbebd92f"},"int64/original-functions.json":{"bytes":67737,"sha256":"cb2046bbf5fa8975a917d584e439f0c26c9a25f4da680297a5d7587a78a65458"},"int64/original-publish.hepta":{"bytes":10248,"sha256":"c46746ba55e70e85bec53c997bf0296d165cfba1e1c632a4028804447eff7273"},"int64/producer-count-inverse.json":{"bytes":1336,"sha256":"6aca0eaa387c5f075dfd7f84887b402dd3b9ed6ce4a6bff9103456b1ff30126b"},"int64/source-index.json":{"bytes":1098,"sha256":"0275c7314fe62fba98761e3892d455c5fe9c398505072b84cbce70e9a08780f1"},"half-graft.py":{"bytes":6325,"sha256":"e422f1d1cc57438e5b96b068cfc5b46f3511d28b21c380968f42e5013b838a1d"},"half-graft-contract.json":{"bytes":1465,"sha256":"490aa9138e7becffaff759e5156903632b8117cfc9f11b767ed010759e8294ab"},"basis-source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"}}
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(r'call\(([^\n]*)\) \{"function":"([^"]+)"\}')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode("ascii")
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete single-link source")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source");return b
def functions(t,count):
 ms=list(FUNCTION.finditer(t));out={m[1]:m[0] for m in ms}
 need(len(ms)==len(out)==len(re.findall(r"^fn ",t,re.M))==count,"whole unique function population");return out
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def apply_stage(text,old,new,replaced):
 need(not set(new)&set(old) and set(replaced)<=set(old),"fresh complete additions and existing replacement names")
 for n,b in {**new,**replaced}.items():need(b.startswith("fn "+n+"(") and b.endswith("end\n"),"complete named native function")
 emitted=text
 for name,body in replaced.items():
  need(emitted.count(old[name])==1,"single whole old function");emitted=emitted.replace(old[name],body,1)
 suffix="".join(new.values());emitted+=suffix
 inverse=emitted
 for body in reversed(list(new.values())):
  need(inverse.endswith(body),"whole stage suffix inverse");inverse=inverse[:-len(body)]
 for name,body in reversed(list(replaced.items())):
  need(inverse.count(body)==1,"single whole replacement inverse");inverse=inverse.replace(body,old[name],1)
 need(inverse==text,"every original stage source byte recovered")
 current=functions(emitted,len(old)+len(new))
 need(all(current[n]==body for n,body in old.items() if n not in replaced),"all other stage function bodies unchanged")
 need(FUNCTION.sub("",emitted)==FUNCTION.sub("",text),"all nonfunction source bytes preserved")
 return emitted,current,dict(parent=pin(text),source=pin(emitted),parent_functions=len(old),functions=len(current),added_functions=list(new),changed_functions=list(replaced),original_unchanged_functions=len(old)-len(replaced),whole_parent_inverse=True,whole_changed_original_bodies={n:old[n] for n in replaced})
def recover_stage(text,old,new,replaced):
 for body in reversed(list(new.values())):
  need(text.endswith(body),"whole final-to-stage suffix");text=text[:-len(body)]
 for name,body in reversed(list(replaced.items())):
  need(text.count(body)==1,"whole final-to-stage replacement");text=text.replace(body,old[name],1)
 return text
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source gate")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw=read(a.parent);need(pin(raw)==PARENT,"complete current F64 layout2970 parent");text=raw.decode("ascii");old=functions(text,2970)
 originals={}
 for name,want in INPUTS.items():
  b=read(HERE/name);need(pin(b)==want,"entire frozen producer dependency "+name);originals[name]=b
 H=module("typed3033_half_graft",HERE/"half-graft.py")
 hn,hr,hp=H.derive(old,HERE/"half3014");need(len(hn)==52 and len(hr)==7,"entire original Half increment")
 middle,mid,hs=apply_stage(text,old,hn,hr);need(len(mid)==3022,"whole Half successor population")
 I=module("typed3033_int64_graft",HERE/"int64/compose.py");B=I.basis()
 index=json.loads(originals["int64/source-index.json"])
 need(set(index["files"])=={q.name for q in (HERE/"int64").iterdir() if q.is_file() and q.name!="source-index.json"},"entire original Int64 package census")
 for name,want in index["files"].items():need(pin(read(HERE/"int64"/name))==want,"every complete Int64 source input")
 inn,ir,ip=I.derive(mid,B);need(len(inn)==11 and len(ir)==3,"entire original Int64 increment")
 emitted,current,ins=apply_stage(middle,mid,inn,ir);need(len(current)==3033,"whole final function population")
 recovered=recover_stage(recover_stage(emitted,mid,inn,ir),old,hn,hr)
 need(recovered.encode("ascii")==raw,"all original2970 bytes recovered through both ordered increments")
 changed=set(hr)|set(ir);need(len(changed)==8,"two public entries are wrapped in both ordered stages")
 need(all(current[n]==body for n,body in old.items() if n not in changed),"all2962 unaffected current2970 functions unchanged")
 need(all(current[n]==old[n] for n in ("f64mmad2806_right_contract","f64mmad2806_leaf_accumulate","f64mmad2806_input_backward","trainingf64_input_layout_step","trainingf64_owned_shared_sum","f64ad_seed")),"complete current F64 layout, ownership and seed implementations unchanged")
 external=B.check_calls(old,current)
 checker=module("typed3033_original_source_checker",HERE/"basis-source-checker.py")
 for name,body in current.items():checker.check_function(name,body.encode("ascii"))
 edges={n:{callee for _,callee in CALL.findall(body) if callee in current} for n,body in current.items()}
 readonly={}
 forbidden=('"function":"putw"','"function":"terror"','"function":"typed_store"','"function":"so_put"',"buffer.store(","buffer.store_bytes(","buffer.try_new(","owner.drop(")
 for suffix in ("leaf_valid","save_valid","shape_valid","node_valid","selected"):
  root="halfmmad2962_"+suffix;closure=set();todo=[root]
  while todo:
   n=todo.pop()
   if n in closure:continue
   closure.add(n);todo.extend(edges[n]-closure)
  for n in closure:
   need(not any(word in current[n] for word in forbidden),"whole readonly Half admission closure "+root+" -> "+n)
   need(all(callee in current for _,callee in CALL.findall(current[n])),"readonly admission cannot use an external call")
  readonly[root]=sorted(closure)
 for name,b in originals.items():need(read(HERE/name)==b,"every frozen input unchanged")
 need(read(a.parent)==raw,"complete current parent unchanged")
 report=dict(schema="heptatorch.typed-training3033.whole-ordered-source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=PARENT,source=pin(emitted),functions=3033,parent_functions=2970,added_functions=list(hn)+list(inn),changed_functions=sorted(changed),original_unchanged_functions=2962,whole_parent_inverse=True,complete_parent_inverse=True,ordered_stages=[dict(name="Half_BFloat16_leaf_matmul",source=hs,proof=hp),dict(name="Int64_rank1_through64_matmul",source=ins,proof=ip)],all_original_F64_layout_and_ownership_bodies_unchanged=True,all_native_call_arities_checked=True,native_call_arity_checked=True,native_call_DAG_checked=True,all_function_SSA_and_block_arities_checked=True,all_unchanged_original_bodies_checked=True,external_calls=external,readonly_admission_closures=readonly,inputs={str(HERE/name):pin(b) for name,b in originals.items()},native_executed=False,runtime_qualified=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(emitted.encode("ascii"))
 (a.output/"complete-delta.hepta").write_text("".join(current[n] for n in sorted(changed))+"".join(hn.values())+"".join(inn.values()))
 (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","parent","source","functions","changed_functions","original_unchanged_functions","whole_parent_inverse")}),flush=True)
if __name__=="__main__":main()
