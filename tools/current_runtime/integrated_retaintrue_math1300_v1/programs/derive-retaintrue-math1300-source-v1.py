#!/usr/bin/env python3
"""Narrow retained-hook Saved-error commit eligibility for retain_graph=True."""
import ast,hashlib,importlib.util,json,re,stat,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";C=B/"continuation-inputs"
E=B/"targeted-grad-retaintrue-saved-errors-draft-v1";P=B/"softmax-nonlast-avx21300-draft-v1/source-v1";O=B/"integrated-retaintrue-math1300-draft-v1/source-v1"
PARENT="f72d34c17c40737d243a61c7165932598bb04ca00e6f370461ef3f86790bbad9"
FRAMEWORK=C/"derive-targeted-retained1271-source-v1.py";FRAMEWORK_SHA="8d584282d7146f3adef591c7650d7f3ed5d9550478b64f9474c6449fe7befec1"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
raw=FRAMEWORK.read_bytes();need(sha(raw)==FRAMEWORK_SHA,"whole original source framework")
spec=importlib.util.spec_from_file_location("frozen_retained_source_framework",FRAMEWORK);g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;exec(compile(raw,str(FRAMEWORK),"exec",dont_inherit=True,optimize=0),g.__dict__);g.O=O
read,emit,js,module,rows,once=g.read,g.emit,g.js,g.module,g.rows,g.once
def authority(path,pin,job):
 r=json.loads(read(path,pin));s=json.loads(r["status"]["content"][0]["text"]);o=json.loads(r["output"]["content"][0]["text"])
 need(s["job_id"]==o["job_id"]==job and s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]is True and s["output_durable"]is True and s["timed_out"]is False,"whole actual authority")
 for key in("stdout","stderr"):
  q=o[key];b=bytes.fromhex(q["bytes_hex"]);need(q["offset"]==0 and q["eof"]is True and q["size"]==q["next_offset"]==len(b)and b==q["text"].encode()and s["log_bytes"][key]["seen"]==s["log_bytes"][key]["stored"]==len(b),"complete authority stream")
 need(o["stderr"]["size"]==0,"actual empty stderr");return o["stdout"]["text"]
def retention_guard_proof(body):
 text=body.decode();blocks={m[1]:[x.split(":")[0]for x in m[2].split(",")if x]for m in re.finditer(r"^block (\w+)\(([^)]*)\)",text,re.M)};incoming={}
 for line in text.splitlines():
  if line.strip().startswith(("branch ","jump ")):
   for m in re.finditer(r"(\w+)\(([^)]*)\)",line):
    need(m[1]in blocks,"actual branch target");args=m[2].split(",")if m[2]else[];need(len(args)==len(blocks[m[1]]),"whole edge arity")
    for formal,actual in zip(blocks[m[1]],args):incoming.setdefault(formal,set()).add(actual)
 def origins(v,seen=frozenset()):
  if v in seen:return set()
  if v not in incoming:return {v}
  result=set()
  for u in incoming[v]:result|=origins(u,seen|{v})
  return result
 need(origins("v926")=={"v5"},"release guard is exact original retain argument")
 anchors=[
  'v965:u64 = const() {"value":0}',
  'v966:bool = compare.eq(v926,v965)',
  'jump b52(v921,v923,v926,v927,v928,v929,v931,v932,v933,v934,v938,v939,v940,v941,v966)',
  'branch v964 b53(v943,v945,v948,v949,v950,v951,v953,v954,v955,v956,v960,v961,v962,v963) b55(v943,v945,v948,v949,v950,v951,v953,v954,v955,v956,v960,v961,v962,v963)',
  'v1009:u64 = call(v967,v987,v969) {"function":"native_targeted_grad_release_saved"}']
 need(all(text.count(x)==1 for x in anchors)and text.count('"function":"native_targeted_grad_release_saved"')==1,"complete original release Saved gate")
 return dict(whole_execute_sha256=sha(body),retain_entry_parameter="v5",release_guard_value="v926",actual_parameter_origins=sorted(origins("v926")),exact_anchors=anchors,retained_apply_precedes_saved_check=text.index('"function":"native_targeted_grad_retained_apply"')<text.index('"function":"native_targeted_grad_check_node"'),body_unchanged=True,scope="actual retained marker is independent of Saved release; Saved release guarded by retain == 0")

def verify_complete_ancestry(candidate,reader=None):
 bind=reader or read
 guard="native_targeted_grad_error_single_request"
 before=bind(E/"source-v1/before"/(guard+".hepta"),"0ddbd93fa9abe94b5f4c97a9c1b58d9d6f68238bf4a00573aa7f0a6848c6b91b")
 after=bind(E/"source-v1/after"/(guard+".hepta"),"cc577a4d34c7e7d1fcd426d107c55fc9f7bf8dc5a7d264c57f81e15c8732f828")
 physical=bind(P/"aggregate.hepta",PARENT)
 need(candidate==once(physical,before,after),"complete final1300 exactly one full retained guard")
 recovered=once(candidate,after,before)
 need(recovered==physical,"complete f72 parent recovered")
 proof_raw=bind(P/"whole-source-derivation.json","49bc646d3a0734fa899c5b23e65eec816bf754f5d1b1f4f9c9dd45c4cba49273")
 proof=json.loads(proof_raw)
 serial=B/"softmax-serial-avx21299-draft-v1/source-v1"
 serial_sha="bc06ba3f54873be59d2158de0b899fa2854197db5597a798a9b7ef02d0cd3c1c"
 serial_proof_sha="edb56a153896cc00521d67efe221f6a44059ba0661399fd2f8c5258d7999f14f"
 order=B/"softmax-vector-order1296-draft-v1/source-v1"
 order_sha="7f035b53ca572ca8e10ca0ce824759bd79fcb3c4b84527500526fbaca647f1d1"
 expected_layers=[(P,proof,1300,PARENT,serial,serial_sha,
                   {"back_softmax_group"},{"native_softmax_backward_nonlast_fma_f32"}),
                  (serial,json.loads(bind(serial/"whole-source-derivation.json",serial_proof_sha)),1299,serial_sha,order,order_sha,
                   {"native_softmax_backward_lane_f32","native_softmax_backward_sum_f32"},
                   {"native_softmax_backward_first_f32","native_softmax_backward_tail_f32","native_softmax_exact_fma132"})]
 need(proof["parent_proof_path"]==str(serial/"whole-source-derivation.json")and proof["parent_proof_sha256"]==serial_proof_sha,"exact f72 serial derivation binding")
 retained=candidate
 stages=[dict(name="f72",bytes=len(physical),sha256=sha(physical),functions=len(rows(physical)))]
 restorations={"math_f72":physical}
 layer_records=[]
 for directory,p,number,source_pin,parent_dir,parent_pin,changed,added in expected_layers:
  whole=bind(directory/"aggregate.hepta",source_pin)
  need(recovered==whole and p["source_sha256"]==source_pin and p["parent_source_sha256"]==parent_pin and p["functions"]==number,"complete declared math layer identity")
  need(set(p["complete_changes"])==changed and set(p["added_helpers"])==added and guard not in changed|added,"exact disjoint math layer body set")
  oldset=rows(whole)
  for name,row in reversed(list(p["added_helpers"].items())):
   body=row["body"].encode()
   need(sha(body)==row["sha256"]and oldset[name]==body,"whole original math helper body")
   recovered=once(recovered,body,b"")
   retained=once(retained,body,b"")
  for name,row in reversed(list(p["complete_changes"].items())):
   old_body,new_body=row["before"].encode(),row["after"].encode()
   need(sha(old_body)==row["before_sha256"]and sha(new_body)==row["after_sha256"]and oldset[name]==new_body,"whole original math before after")
   ops=row["operations"]
   need(b"".join(bytes.fromhex(x["before_hex"])for x in ops)==old_body and b"".join(bytes.fromhex(x["after_hex"])for x in ops)==new_body,"every original math operation fully reconstructs both bodies")
   recovered=once(recovered,new_body,old_body)
   retained=once(retained,new_body,old_body)
  target=bind(parent_dir/"aggregate.hepta",parent_pin)
  need(recovered==target and retained==once(target,before,after),"whole math inverse commutes with disjoint retained guard")
  targetset=rows(target)
  need(set(oldset)==set(targetset)|added and {n for n in targetset if oldset[n]!=targetset[n]}==changed,"all unlisted complete math functions unchanged")
  name="bc06"if number==1300 else"7f"
  stages.append(dict(name=name,bytes=len(target),sha256=sha(target),functions=len(targetset)))
  restorations["math_"+name]=target
  layer_records.append(dict(source_sha256=source_pin,parent_sha256=parent_pin,changed=sorted(changed),added=sorted(added),whole_inverse=True,guard_commutes=True))
 previous=B/"integrated-retaintrue-math1296-draft-v1/source-v3"
 previous_sha="1d4db7dbfc4f54a45682e14e2656059b403cac590ac8f7bb2690a24477bbd9ff"
 need(retained==bind(previous/"aggregate.hepta",previous_sha),"entire repaired1296 actual source restored without synthesizing a new ancestor")
 previous_generator=C/"derive-retaintrue-math1296-source-v3.py"
 controller=bind(previous_generator,"0c57ccf1992083c914df54066031d6f3870d1024b49d6945353f1c5c3c67286a")
 spec=importlib.util.spec_from_file_location("full_retained1296_ancestor_source",previous_generator)
 prior=importlib.util.module_from_spec(spec);sys.modules[spec.name]=prior
 exec(compile(controller,str(previous_generator),"exec",dont_inherit=True,optimize=0),prior.__dict__)
 chain=prior.verify_complete_ancestry(retained,bind)
 need(chain["stages"][0]["sha256"]==order_sha and chain["stages"][-1]["sha256"]=="893e136ca7fefabeb0af08b3ac8f4109f7c68f2b15c583184d2a8bb2ad9b5b20","complete original1296 and1271 guard ancestry")
 need(rows(candidate)[guard]==rows(chain["restored893"])[guard],"exact complete retained guard equal physical893e")
 restorations["retained1296"]=retained
 restorations.update(chain["restorations"])
 stages.append(dict(name="1d4db",bytes=len(retained),sha256=sha(retained),functions=len(rows(retained))))
 stages.extend(chain["stages"][1:])
 return dict(stages=stages,math_layer_inverses=layer_records,composed_parents=chain["composed_parents"],restored893=chain["restored893"],restorations=restorations,old_qualification_transferred=False)

# BEGIN RETAINTRUE MATH1300 SOURCE COMPLETE INVERSE
def _verify_whole_harness_inverse():
 path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/derive-retaintrue-math1300-source-v1-derivation.json");raw=path.read_bytes();need(sha(raw)=="fa15b39bf24e6fb07a474582a4198b391bdeb09fc035354d9fa4730b2d162144","entire new harness derivation");d=json.loads(raw)
 previous=Path(d["previous_path"]);old=previous.read_bytes();need(sha(old)==d["previous_sha256"],"entire original harness source");text=Path(__file__).read_text()
 a=text.index("# BEGIN RETAINTRUE MATH1300 SOURCE COMPLETE INVERSE\n");z=text.index("# END RETAINTRUE MATH1300 SOURCE COMPLETE INVERSE\n")+len("# END RETAINTRUE MATH1300 SOURCE COMPLETE INVERSE\n");core=text[:a]+text[z:]
 need(core==d["derived_complete_core"]and sha(core.encode())==d["derived_core_sha256"],"entire new source core")
 for e in reversed(d["edits"]):
  need(core.count(e["after"])==e["count"],"whole harness inverse occurrence");core=core.replace(e["after"],e["before"],e["count"])
 need(core.encode()==old,"whole original harness including numerical Owner and budget predicates restored")
 for filename,contents in (("complete-previous-harness.py",old),("whole-new-harness-derivation.json",raw)):
  with (O/filename).open("xb")as f:f.write(contents)
 return [(path,raw),(previous,old)]
# END RETAINTRUE MATH1300 SOURCE COMPLETE INVERSE
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated source tools")
 O.mkdir(parents=True,exist_ok=False);read(Path(__file__).resolve());read(FRAMEWORK,FRAMEWORK_SHA)
 for prior_path,prior_raw in _verify_whole_harness_inverse():need(read(prior_path,sha(prior_raw))==prior_raw,"whole original source verifier inverse")
 # BEGIN MATH1296 SOURCE V3 FULL INVERSE
 rr3=read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/derive-retaintrue-math1296-source-v3-derivation.json"),"a131fb6ea51d54b98e985c5397c648897c6ffc4e2ad20a0ea75e562bce19940e");dd3=json.loads(rr3);pp3=read(Path(dd3["previous_path"]),dd3["previous_sha256"]);tt3=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/derive-retaintrue-math1296-source-v3.py").read_text()
 aa3=tt3.index("\n # BEGIN MATH1296 SOURCE V3 FULL INVERSE\n")+1;zz3=tt3.index("\n # END MATH1296 SOURCE V3 FULL INVERSE\n")+len("\n # END MATH1296 SOURCE V3 FULL INVERSE\n");cc3=tt3[:aa3]+tt3[zz3:]
 need(cc3==dd3["derived_complete_core"]and sha(cc3.encode())==dd3["derived_core_sha256"],"whole v3 generator core")
 for ee3 in reversed(dd3["edits"]):
  need(cc3.count(ee3["after"])==ee3["count"],"whole v3 generator inverse occurrence");cc3=cc3.replace(ee3["after"],ee3["before"],ee3["count"])
 need(cc3.encode()==pp3,"entire v2 generator restored");emit("complete-original-v2-source-generator.py",pp3);emit("source-generator-v3-derivation.json",rr3)
 # END MATH1296 SOURCE V3 FULL INVERSE
 # BEGIN MATH1296 SOURCE V2 FULL INVERSE
 rr2=read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/derive-retaintrue-math1296-source-v2-derivation.json"),"6bc1ec85c9cb1a602253ccf6f3e7d2efac151d6cf388ef4fc7a4883bb0ba6f07");dd2=json.loads(rr2);pp2=read(Path(dd2["previous_path"]),dd2["previous_sha256"]);tt2=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/derive-retaintrue-math1296-source-v2.py").read_text()
 aa2=tt2.index("\n # BEGIN MATH1296 SOURCE V2 FULL INVERSE\n")+1;zz2=tt2.index("\n # END MATH1296 SOURCE V2 FULL INVERSE\n")+len("\n # END MATH1296 SOURCE V2 FULL INVERSE\n");cc2=tt2[:aa2]+tt2[zz2:]
 need(cc2==dd2["derived_complete_core"]and sha(cc2.encode())==dd2["derived_core_sha256"],"whole v2 generator core")
 for ee2 in reversed(dd2["edits"]):
  need(cc2.count(ee2["after"])==ee2["count"],"whole v2 generator inverse occurrence");cc2=cc2.replace(ee2["after"],ee2["before"],ee2["count"])
 need(cc2.encode()==pp2,"entire failed v1 generator restored");emit("complete-failed-v1-source-generator.py",pp2);emit("source-generator-v2-derivation.json",rr2)
 # END MATH1296 SOURCE V2 FULL INVERSE
 # BEGIN MATH1296 SOURCE GENERATOR COMPLETE INVERSE
 rr=read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/derive-retaintrue-math1296-source-v1-derivation.json"),"11fb2c0338c9035100fa0b6108e021e99adb0967b8c140fd01899a7747ed91a3");dd=json.loads(rr);pp=read(Path(dd["previous_path"]),dd["previous_sha256"]);tt=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/derive-retaintrue-math1296-source-v1.py").read_text()
 aa=tt.index("\n # BEGIN MATH1296 SOURCE GENERATOR COMPLETE INVERSE\n")+1;zz=tt.index("\n # END MATH1296 SOURCE GENERATOR COMPLETE INVERSE\n")+len("\n # END MATH1296 SOURCE GENERATOR COMPLETE INVERSE\n");cc=tt[:aa]+tt[zz:]
 need(cc==dd["derived_complete_core"]and sha(cc.encode())==dd["derived_core_sha256"],"whole new source generator core")
 for ee in reversed(dd["edits"]):
  need(cc.count(ee["after"])==ee["count"],"whole source generator inverse occurrence");cc=cc.replace(ee["after"],ee["before"],ee["count"])
 need(cc.encode()==pp,"entire893e source generator restored")
 emit("complete-original-source-generator.py",pp);emit("source-generator-derivation.json",rr)
 # END MATH1296 SOURCE GENERATOR COMPLETE INVERSE
 read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/integrated-retaintrue-math1296-draft-v1/source-v1/actual-authority.json"),"be03dffa3f2ec72a77e7b728fad0399d76e438d071c0d505aa260812fd35be6c")
 failed_proof=json.loads(read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/integrated-retaintrue-math1296-draft-v1/source-v2/whole-source-derivation.json"),"f6991f520a939a803503418556cb5f152be29d4982799b0ab1d9d168a6f9215f"));need(failed_proof["changed_functions"][0]["edits"][0]["after"]=="","preserved actual v2 serialized-edit shadowing defect")
 read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/integrated-retaintrue-math1296-draft-v1/source-v2/actual-authority-raw-v1.json"),"3255d92576be55a7eb45a9c067acbe718f41433e6666ccd64b7651ecad01a4c9")
 js("preserved-v2-serialization-defect.json",dict(source_sha256=failed_proof["source_sha256"],physical_before_after_bodies_correct=True,serialized_after_edit_empty=True,compiler_or_native_not_started=True,previous_report_remains_unchanged=True,fix="rename independent authority-log byte variable and require full body forward/reverse immediately before derivation serialization"))
 parent=read(P/"aggregate.hepta",PARENT);old=rows(parent);need(len(old)==1300,"whole1300 parent")
 oldreport=json.loads(read(P/"report.json","a5bcb18c4af4e9fcc7f82102e5e72a809fcb58d22e32109adeeffec205cee817"));need(oldreport["source_sha256"]==PARENT and oldreport["whole_parent_byte_inverse"]is True,"original parent source")
 read(P/"whole-source-derivation.json","49bc646d3a0734fa899c5b23e65eec816bf754f5d1b1f4f9c9dd45c4cba49273")
 oldrefs=read(B/"targeted-grad-native-draft-v1/reference-study-v1/observations.jsonl","820100aa122ec93e56b44a5b03b5b8dbe80b4357bedddf3e83e48754b18609da")
 need(len(oldrefs.splitlines())==250 and sum(len(json.loads(x)["rounds"])for x in oldrefs.splitlines())==1000,"all original250/1000 untouched")
 ref=json.loads(read(E/"reference-v1/report.json","2f97851fc40767fe387528338c37db2a78f21cd5c6a9de749373a88d44c5c327"))
 observations=read(E/"reference-v1/observations.jsonl","fbd96777472d872ae0b4e9b46bfc8a8713e20ee29c936189b85d5e28e16837f1")
 need(ref["cases"]==60 and ref["rounds"]==160 and all(ref["original_eleven_checks"].values())and ref["installed_before_members"]==ref["installed_after_members"]==12567,"complete official fixed new60 reference")
 authority(E/"reference-v1/actual-authority-raw-v1.json","1b0b27635235d20d2061bfbdb40838f8000d9340402e2862fea494c987755d48","1a26699fe79-10ced-a719")
 baseline=json.loads(read(E/"native-baseline-v3/report.json","3ab2bf13e19330f032737e5cbf6812e281c06b2a19a48670874422b4731d3ed4"))
 authority(E/"native-baseline-v3/actual-authority-raw-v1.json","e17456c37489fa7861fd07b8a6ff465313940d3c010bdd615bb3caeee60998b8","1a266b6bc89-10ced-a864")
 census=json.loads(read(E/"actual-baseline-difference-census-v2/report.json","f97d80c2461af5ae1f7030406b39a3f2e12d766dacb95155d6be7f3f63d03fdf"))
 authority(E/"actual-baseline-difference-census-v2/actual-authority-raw-v1.json","ba7a0a4324368d5638527cdb69c6576890f955f9d1313216f60f90a8c78cb5bc","1a266ba0b71-10ced-a88a")
 need(baseline["source_sha256"]=="bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c" and census["cases"]==60 and census["exact_status_matches"]==160 and census["different_cases"]==29 and census["retained_gradient_difference_rounds"]==58,"actual complete baseline before repair")
 fn="native_targeted_grad_error_single_request";before=old[fn];need(sha(before)=="0ddbd93fa9abe94b5f4c97a9c1b58d9d6f68238bf4a00573aa7f0a6848c6b91b","full original eligibility body")
 a=b'  v31:u64 = const() {"value":0}\n  v32:bool = compare.eq(v30,v31)\n';b=b'  v31:u64 = const() {"value":1}\n  v32:bool = compare.le(v30,v31)\n'
 after=once(before,a,b);need(once(after,b,a)==before,"whole function inverse")
 need(after==read(E/"source-v1/after/native_targeted_grad_error_single_request.hepta","cc577a4d34c7e7d1fcd426d107c55fc9f7bf8dc5a7d264c57f81e15c8732f828"),"complete exact verified retainedTrue function body")
 candidate=once(parent,before,after);source=sha(candidate);new=rows(candidate)
 need(len(new)==1300 and set(new)==set(old)and {n for n in old if old[n]!=new[n]}=={fn},"exact one changed body")
 def inverse(raw):
  need(raw==candidate and sha(raw)==source,"entire actual candidate identity")
  inv=once(raw,after,before);need(inv==parent,"entire1300 mathematical parent inverse");return inv
 need(inverse(candidate)==parent,"full original parent restored")
 chain=verify_complete_ancestry(candidate)
 for label,whole in chain["restorations"].items():emit("restored-ancestors/"+label+".hepta",whole)
 js("full-ancestor-inverses.json",{k:v for k,v in chain.items()if k not in("restored893","restorations")})
 read(E/"source-v1/actual-authority-raw-v1.json","8d2e8479dee2cf409c6134a64ca64a6b039bba03136a078c79b39315917c2120")
 pa=json.loads(read(P/"actual-authority-raw-v1.json","2e9a81dc1bdeff617213e4eb4017fe6b1160f7ed5fcec513e0b333e26ce16fd8"));pst=json.loads(pa["status_raw_call_tool_result"]["content"][0]["text"]);pop=json.loads(pa["output_raw_call_tool_result"]["content"][0]["text"])
 need(pst["job_id"]==pop["job_id"]=="1a26717c2fb-10ced-ad32"and pst["state"]=="succeeded"and pst["exit_code"]==0 and pst["output_complete"]is True and pst["output_durable"]is True and not pst["timed_out"],"actual whole f72 source authority")
 for stream in("stdout","stderr"):
  q=pop[stream];stream_bytes=bytes.fromhex(q["bytes_hex"]);need(q["offset"]==0 and q["eof"]is True and q["size"]==q["next_offset"]==len(stream_bytes)and stream_bytes==q["text"].encode()and pst["log_bytes"][stream]["seen"]==pst["log_bytes"][stream]["stored"]==len(stream_bytes),"whole f72 source output")
 need(pop["stderr"]["size"]==0 and json.loads(pop["stdout"]["text"])["source_sha256"]==PARENT,"source authority identity")
 emit("preserved-known-mathematical-failure-case171.json",read(B/"softmax-vector-order1296-draft-v1/source-v1/original-failure-case171.json","5977cae7aff9c872f3605a837dc0e7888cba9fb45fcb5dfaff1b01d03ac3f349"))
 unchanged_names=["native_targeted_grad_execute","native_targeted_grad_retained_apply","native_targeted_grad_error_eligible","native_targeted_grad_commit_error","native_targeted_grad_release_saved","native_targeted_grad_error_dispose","native_targeted_grad_error_clear_reply","native_targeted_grad_context_alloc","native_targeted_grad_command","retained_apply","retained_reserve","retained_release_reservations","gradient_binding"]
 for n in unchanged_names:emit("unchanged/"+n+".hepta",old[n])
 proof=retention_guard_proof(old["native_targeted_grad_execute"]);js("actual-retention-release-gate-proof.json",proof)
 build=module(P/"build.py",g.BUILD,"retaintrue1271_fixed_build")
 originalbuild=read(T/"build.py","9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d")
 alpha=module(T/"integrated_activation1119_ssa/alpha.py","0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80","retaintrue1271_fixed_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py","94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53","retaintrue1271_fixed_signatures")
 parsed=build.parse_source(candidate);need(parsed["definitions"]==new and parsed["functions"]==1300 and build.LIMITS["parameters"]==16,"whole original parser")
 support={};sigs=provider.signatures(new,support)
 for p,raw in support.items():need(read(p,sha(raw))==raw,"whole ABI source")
 owners=read(P/"owners.hepta",g.OWNER);rng=read(T/"source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
 for supportname,supportraw in(("owners",owners),("rng03",rng)):
  sp=build.parse_source(supportraw,unit=True)
  for name,(params,results,effects)in sp["signatures"].items():
   sig=(tuple(x.decode()for x in params),tuple(x.decode()for x in results));need(name not in sigs or sigs[name]==sig,"actual support ABI");sigs[name]=sig
 audits=[]
 for n,body in new.items():
  alpha.audit(body,sigs,True);f=alpha.parse(body,sigs);maximum=max(len(q["parameters"])for q in f["blocks"]);need(maximum<=16,"original16 parameter cap")
  audits.append(dict(name=n,bytes=len(body),sha256=sha(body),blocks=len(f["blocks"]),maximum_block_parameters=maximum))
 partition=module(T/"partition.py","72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4","retaintrue1271_fixed_partition");need(partition.build.LIMITS==build.LIMITS,"original partition limits");partition.build=build
 units=partition.partition(candidate,rng,owners,"targeted_retaintrue1300");need(len(units)==26,"original26 physical units")
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="integrated-retaintrue-math1300-source-v1",runtime=dict(path="runtime.hepta",sha256=source,**{k:parsed[k]for k in("functions","blocks","instructions")}),units=[])
 emit("partition/runtime.hepta",candidate)
 for n,raw in units:
  path="units/"+n+".hepta";emit("partition/"+path,raw);manifest["units"].append(dict(name=n,path=path,sha256=sha(raw)))
 js("partition/manifest.json",manifest);_,_,summary=build.check_sources(manifest,O/"partition",build.read_file)
 need(once(before,a,b)==after and once(after,b,a)==before,"serialized exact body edits reverified immediately before publication")
 first=emit("before/"+fn+".hepta",before);last=emit("after/"+fn+".hepta",after)
 emit("aggregate.hepta",candidate);emit("complete-parent.hepta",parent);emit("owners.hepta",owners);emit("build.py",read(P/"build.py",g.BUILD));emit("step_impl.hepta",read(P/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"))
 js("whole-source-derivation.json",dict(parent_path=str(P/"aggregate.hepta"),parent_sha256=PARENT,source_sha256=source,functions=1300,changed_functions=[dict(name=fn,before=first,after=last,edits=[dict(before=a.decode(),after=b.decode(),count=1)])],added_functions=[],whole_parent_byte_inverse=True,unchanged_complete_functions=1299,unchanged=[dict(name=n,bytes=len(old[n]),sha256=sha(old[n]))for n in old if n!=fn],support_files_unchanged=dict(owners=g.OWNER,build=g.BUILD),no_changes_to_release_cleanup_word_math_version_or_tensor_ownership=True))
 js("all-function-ssa.json",dict(source_sha256=source,functions=1300,audits=audits))
 variants=[("restore-original-retain0",parent)]
 for label,x,y in [
  ("allow-retain2",b'v31:u64 = const() {"value":1}',b'v31:u64 = const() {"value":2}'),
  ("reverse-retain-bound",b'compare.le(v30,v31)',b'compare.ge(v30,v31)'),
  ("exclude-retain1",b'compare.le(v30,v31)',b'compare.lt(v30,v31)'),
  ("unchecked-boolean-or",b'bool.and(v28,v32)',b'bool.or(v28,v32)'),
  ("allow-nonzero-flags",b'compare.eq(v35,v36)',b'compare.ne(v35,v36)'),
  ("allow-request-count2",b'v11:u64 = const() {"value":1}',b'v11:u64 = const() {"value":2}'),
  ("incorrect-target-count",b'v43:u64 = const() {"value":2}',b'v43:u64 = const() {"value":3}'),
  ("wrong-opcode",b'v26:u64 = const() {"value":142}',b'v26:u64 = const() {"value":141}')]:
  variants.append((label,once(candidate,after,once(after,x,y))))
 records=[]
 for label,bad in variants:
  rejection=[]
  for role,check in(("whole_inverse",inverse),("whole_construct",lambda v:need(v==candidate,"full exact construction"))):
   try:check(bad)
   except ValueError as e:rejection.append(dict(role=role,error=str(e)))
   else:raise AssertionError("accepted "+label)
  records.append(dict(name=label,bytes=len(bad),sha256=sha(bad),rejections=rejection))
 js("source-controls.json",dict(status="PASS_COMPLETE_SOURCE_IDENTITY_REFUSALS_ONLY",variants=len(variants),refusals=2*len(variants),records=records,not_runtime_semantic_tests=True))
 js("retained-retaintrue-contract.json",dict(schema="heptatorch.targeted-retained-saved-error.v1",source_sha256=source,parent_sha256=PARENT,functions=1300,changed_function=fn,public_opcode=142,whole_original_cases=250,whole_original_rounds=1000,new_reference_cases=60,new_reference_calls=160,actual_baseline_different_cases=29,actual_baseline_different_rounds=58,retention_mode_domain=[0,1],single96byte_request_only=True,flags_zero_required=True,targets_one_or_two=True,actual_saved_error6or10_required=True,actual_prefix_effect_flag_required=True,retained_effect_flag_proves_real_new_binding_equals_reserved_and_differs_from_old=True,retention_true_does_not_release_saved=True,all_cleanup_and_state_header_guards_unchanged=True,other_errors_and_multicommand_whole_owner_rollback=True,old_inputs_and_reference_unchanged=True,source_only=True,native_qualification_transferred=False,mathematical_case171_historical_parent_failure_preserved=True,mathematical_qualification_claimed=False,mathematical_domain_pending_own_candidate_native=True,whole_repaired893e_source_inverse=True))
 for p,raw in list(g.WATCH.items()):need(read(p,sha(raw))==raw,"every complete original input unchanged")
 js("input-inventory.json",{str(p):dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))for p,raw in g.WATCH.items()})
 report=dict(status="PASS_RETAINTRUE_MATH1300_COMPLETE_SOURCE_INVERSE_PARSER_SSA_PARTITION_ONLY",source_sha256=source,parent_sha256=PARENT,functions=1300,blocks=parsed["blocks"],instructions=parsed["instructions"],changed_functions=[fn],added_functions=[],unchanged_complete_functions=1299,whole_parent_byte_inverse=True,original_support_unchanged=True,physical_units=len(units),maximum_block_parameters=max(x["maximum_block_parameters"]for x in audits),source_variants=len(variants),source_refusals=2*len(variants),all_inputs_unchanged=True,native_executed=False,compiler_executed=False,model_executed=False,cold_started=False,old_qualification_transferred=False,whole_parent_chain_to_bb89_and_repaired893e=True,mathematical_case171_historical_parent_failure_preserved=True,mathematical_qualification_claimed=False,mathematical_domain_pending_own_candidate_native=True,partition_summary=summary)
 js("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():js("failure.json",dict(status="FAIL_RETAINTRUE_SOURCE_ONLY",traceback=traceback.format_exc(),parent_sha256=PARENT,native_executed=False))
  raise
