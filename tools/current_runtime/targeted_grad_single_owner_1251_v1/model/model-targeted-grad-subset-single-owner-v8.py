#!/usr/bin/env python3
"""Execute real HIA entry for the independent bounded F32 different-edge grad draft."""
import ast,collections,copy,hashlib,importlib.util,json,lzma,re,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"targeted-grad-subset-leaves-draft-v1/model-v8-single-owner"
ACTUAL_CANDIDATE=B/"targeted-grad-subset-leaves-draft-v1/source-v2/aggregate.hepta";ACTUAL_SHA="591b17f5bc53b0ff3c0918f0265698c63ab5db7559261c8549f3a35defe3c200"
FINAL_SOURCE_DIR=B/"targeted-grad-subset-leaves-draft-v1/source-v4-single-owner-abi"
FINAL_SOURCE_SHA="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b"
C=B/"negative-f32-layout-draft-v1/source-v2/targeted-aggregate.hepta";CSHA="ea34c83e869a5899633a01a54719a6e38a6d7e16e6cf2c0d120f7c4d6d6b6f72"
ENGINE=B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py";ENGINE_SHA="9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894"
ALPHA=T/"integrated_activation1119_ssa/alpha.py";ALPHA_SHA="0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
def save(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def module(p,pin,name):
 raw=p.read_bytes();need(sha(raw)==pin,"entire source identity "+str(p));spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m,raw
def packet(words,payload=b""):
 return b"HTORCH03"+struct.pack("<3Q",1,96+len(payload),0)+struct.pack("<8Q",*words,*([0]*(8-len(words))))+payload
def factory(shape,words,requires=0):
 return packet((1,len(shape),requires,*shape,*([0]*(4-len(shape))),96),struct.pack("<"+"I"*len(words),*words))
def view(h,shape,strides,offset):
 return packet((111,h,96,80),struct.pack("<10Q",len(shape),*shape,*([0]*(4-len(shape))),*strides,*([0]*(4-len(strides))),offset))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure isolated execution")
 O.mkdir(exist_ok=False);started=time.monotonic();stage="complete source and SSA";active=None;done=[]
 try:
  # BEGIN V8 WHOLE ORIGINAL MODEL INVERSE
  _v8_previous=(B/"continuation-inputs/model-targeted-grad-subset-leaves-v7.py").read_bytes()
  need(sha(_v8_previous)=="c0cd6f6ca88b26914403c9d04385220c3c9903a4bdb3c4e668526589b9ceba26","whole original V7 observer")
  _v8_derivation_path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-grad-subset-single-owner-v8-derivation.json");_v8_derivation_raw=_v8_derivation_path.read_bytes()
  need(sha(_v8_derivation_raw)=="5571fed5a6b78d7d0789e4b9ee574822415f43a32efb3af6464e636cdeb4c558","complete V8 observer derivation")
  _v8_derivation=json.loads(_v8_derivation_raw);_v8_text=Path(__file__).read_text()
  _v8_begin=_v8_text.index("\n  # BEGIN V8 WHOLE ORIGINAL MODEL INVERSE\n")+1
  _v8_end=_v8_text.index("\n  # END V8 WHOLE ORIGINAL MODEL INVERSE\n")+len("\n  # END V8 WHOLE ORIGINAL MODEL INVERSE\n")
  _v8_model_inverse=_v8_text[:_v8_begin]+_v8_text[_v8_end:]
  need(sha(_v8_model_inverse.encode())==_v8_derivation["derived_core_sha256"] and _v8_model_inverse==_v8_derivation["derived_complete_core"],"entire derived V8 observer core")
  for _v8_edit in reversed(_v8_derivation["edits"]):
   need(_v8_model_inverse.count(_v8_edit["after"])==_v8_edit["count"],"whole inverse occurrence")
   _v8_model_inverse=_v8_model_inverse.replace(_v8_edit["after"],_v8_edit["before"],_v8_edit["count"])
  need(_v8_model_inverse.encode()==_v8_previous,"entire original V7 observer restored, including all original reference, numerical, metadata, alias, exception, Owner and unsupported predicates")
  (O/"complete-original-model-v7.py").write_bytes(_v8_previous);(O/"complete-model-v8-derivation.json").write_bytes(_v8_derivation_raw)
  # END V8 WHOLE ORIGINAL MODEL INVERSE
  # BEGIN V7 WHOLE ORIGINAL MODEL INVERSE
  _v7_previous=(B/"continuation-inputs/model-targeted-grad-f32-entry-v6-negative-marker.py").read_bytes()
  need(sha(_v7_previous)=="aa93a684ea3c5e1ed5e5d56e6d9b8fbeab2a4e8c7d3d6fd522c5e89a12e1fd02","whole previous250 model")
  _v7_derivation_path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-grad-subset-leaves-v7-derivation.json")
  _v7_derivation_raw=_v7_derivation_path.read_bytes()
  need(sha(_v7_derivation_raw)=="cee85f2e439ba85bba7e2cec3456a05a1b71d9b76c3b6ea3ae028b9ba23b88dd","entire new model source derivation")
  _v7_derivation=json.loads(_v7_derivation_raw);_v7_text=(B/"continuation-inputs/model-targeted-grad-subset-leaves-v7.py").read_text()
  _v7_begin=_v7_text.index("  # BEGIN V7 WHOLE ORIGINAL MODEL INVERSE\n")
  _v7_end=_v7_text.index("  # END V7 WHOLE ORIGINAL MODEL INVERSE\n")+len("  # END V7 WHOLE ORIGINAL MODEL INVERSE\n")
  _v7_inverse=_v7_text[:_v7_begin]+_v7_text[_v7_end:]
  need(sha(_v7_inverse.encode())==_v7_derivation["derived_core_sha256"] and _v7_inverse==_v7_derivation["derived_complete_core"],"whole new model core")
  for _v7_edit in reversed(_v7_derivation["edits"]):
   need(_v7_inverse.count(_v7_edit["after"])==_v7_edit["count"],"complete previous-model inverse occurrence")
   _v7_inverse=_v7_inverse.replace(_v7_edit["after"],_v7_edit["before"],_v7_edit["count"])
  need(_v7_inverse.encode()==_v7_previous,"whole V6 model restored including every original numerical and ownership predicate")
  (O/"complete-original-model-v6.py").write_bytes(_v7_previous);(O/"complete-model-v7-derivation.json").write_bytes(_v7_derivation_raw)
  # END V7 WHOLE ORIGINAL MODEL INVERSE
  # BEGIN V6 NEGATIVE MARKER SOURCE ADMISSION
  _previous=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-grad-f32-entry-v5-negative.py").read_bytes()
  need(sha(_previous)=="3f5e22f18c3528c33096c8e564706fd4b93e65179cbb3179af090908e555e0fd","whole previous failed model source")
  _derivation_bytes=Path("/home/qq/heptatorch-work/20261210-96be4b2d/targeted-grad-native-draft-v1/model-v6-negative-marker-entire-derivation.json").read_bytes()
  need(sha(_derivation_bytes)=="93b7e5fdbbd3a29e38967dd8d511342f7989c26dca1ee2dfb8b68f8a00d08d5d","whole exact source-only model derivation")
  _derivation=json.loads(_derivation_bytes);_text=(B/"continuation-inputs/model-targeted-grad-f32-entry-v6-negative-marker.py").read_text()
  _start=_text.index("\n  # BEGIN V6 NEGATIVE MARKER SOURCE ADMISSION\n")+1;_end=_text.index("\n  # END V6 NEGATIVE MARKER SOURCE ADMISSION\n")+len("\n  # END V6 NEGATIVE MARKER SOURCE ADMISSION\n")
  _inverse=_text[:_start]+_text[_end:]
  need(sha(_inverse.encode())==_derivation["derived_core_sha256"],"entire derived model core")
  for _edit in reversed(_derivation["edits"]):
   need(_inverse.count(_edit["after"])==_edit["count"],"exact complete inverse occurrence");_inverse=_inverse.replace(_edit["after"],_edit["before"])
  need(_inverse.encode()==_previous,"entire original failed model restored without predicate edits")
  (O/"immediate-original-model.py").write_bytes(_previous);(O/"entire-immediate-model-derivation.json").write_bytes(_derivation_bytes)
  # END V6 NEGATIVE MARKER SOURCE ADMISSION
  # BEGIN EXPLICIT RUNNER SYNTAX CORRECTION
  old_path=B/"continuation-inputs/model-targeted-grad-f32-entry-v1.py"
  old=old_path.read_bytes();need(sha(old)=="a0c9e73f3e47d2dc5619d5ebc01590b3ffc51d3bc9662800fdaaecec4bf1f1c0","whole original syntax-failed runner")
  current=(B/"continuation-inputs/model-targeted-grad-f32-entry-v2.py").read_text()
  begin=current.index("  # BEGIN EXPLICIT RUNNER SYNTAX CORRECTION\n")
  end=current.index("  # END EXPLICIT RUNNER SYNTAX CORRECTION\n")+len("  # END EXPLICIT RUNNER SYNTAX CORRECTION\n")
  inverse=(current[:begin]+current[end:]).replace('O=B/"targeted-grad-native-draft-v1/entry-model-v2"','O=B/"targeted-grad-native-draft-v1/entry-model-v1"').replace('expected["status"]=="success" else 10','expected["status"]=="success"else10')
  need(inverse.encode()==old,"entire original runner restored, all HIA/reference/observation predicates unchanged")
  (O/"syntax-failed-runner-v1.py").write_bytes(old)
  save(O/"runner-syntax-derivation.json",dict(original_sha256=sha(old),current_sha256=sha(current.encode()),whole_old_file_inverse=True,only_semantic_neutral_correction="space separating else and literal 10; new isolated output directory",old_job="1a265015fff-10ced-8f1a",old_exit_code=1,HIA_changed=False,reference_changed=False,numerical_and_Owner_comparisons_changed=False))
  # END EXPLICIT RUNNER SYNTAX CORRECTION
  # BEGIN REQUESTED TARGET DOMAIN CORRECTION
  previous_path=B/"continuation-inputs/model-targeted-grad-f32-entry-v2.py";previous=previous_path.read_bytes()
  need(sha(previous)=="a2632e19173f728125377b9425ff0519de3370a287224375e671758135a28a14","complete previous failed domain observer")
  current_v3=(B/"continuation-inputs/model-targeted-grad-f32-entry-v3.py").read_text()
  begin_v3=current_v3.index("  # BEGIN REQUESTED TARGET DOMAIN CORRECTION\n")
  end_v3=current_v3.index("  # END REQUESTED TARGET DOMAIN CORRECTION\n")+len("  # END REQUESTED TARGET DOMAIN CORRECTION\n")
  inverse_v3=current_v3[:begin_v3]+current_v3[end_v3:]
  inverse_v3=inverse_v3.replace('O=B/"targeted-grad-native-draft-v1/entry-model-v3"','O=B/"targeted-grad-native-draft-v1/entry-model-v2"').replace('  current=(B/"continuation-inputs/model-targeted-grad-f32-entry-v2.py").read_text()','  current=Path(__file__).read_text()')
  inverse_v3=inverse_v3.replace("unsupported=graph==\"intermediate\"or(graph==\"ancestor-and-intermediate\"and spec[\"role\"]!=\"duplicate-target\")or(spec[\"role\"]==\"duplicate-target\"and graph in(\"two-leaf-add\",\"two-leaf-mul\",\"two-leaf-diamond\"))","unsupported=graph in(\"intermediate\",\"ancestor-and-intermediate\")or(spec[\"role\"]==\"duplicate-target\"and graph in(\"two-leaf-add\",\"two-leaf-mul\",\"two-leaf-diamond\"))")
  need(inverse_v3.encode()==previous,"whole v2 observer inverse; original cases/comparators unchanged")
  (O/"domain-failed-observer-v2.py").write_bytes(previous)
  save(O/"requested-target-domain-correction.json",dict(previous_sha256=sha(previous),new_sha256=sha(current_v3.encode()),whole_previous_byte_inverse=True,old_job="1a2650365b9-10ced-8f48",old_actual_status=0,old_erroneous_expected_status=7,affected_original_indexes=[47,147],reason="duplicate-target role replaces [x, intermediate] with [x, x]; the actual request covers the sole differentiable leaf and contains no intermediate target",HIA_changed=False,original_reference_changed=False,numerical_metadata_alias_and_Owner_predicates_changed=False))
  # END REQUESTED TARGET DOMAIN CORRECTION
  # BEGIN COMPLETE V4 OBSERVER INVERSE
  previous=(B/"continuation-inputs/model-targeted-grad-f32-entry-v4.py").read_bytes()
  need(sha(previous)=="0c2cb36ded2a8760b913bb3f6ce1eabcc9b7cd5f1dd00162a2a2956fb7c12488","entire failed original250 observer")
  derivation_bytes=(B/"targeted-grad-native-draft-v1/model-v5-negative-observer-derivation.json").read_bytes()
  need(sha(derivation_bytes)=="baebc7f4163bb0d82deaef556cb76d56e2688d86bbac331b975d3cd87479e63b","whole explicit candidate-only observer derivation")
  derivation=json.loads(derivation_bytes);text=(B/"continuation-inputs/model-targeted-grad-f32-entry-v5-negative.py").read_text()
  begin=text.index("  # BEGIN COMPLETE V4 OBSERVER INVERSE\n");end=text.index("  # END COMPLETE V4 OBSERVER INVERSE\n")+len("  # END COMPLETE V4 OBSERVER INVERSE\n")
  recovered=text[:begin]+text[end:];need(sha(recovered.encode())==derivation["derived_core_sha256"],"complete derived observer core")
  for edit in reversed(derivation["edits"]):
   need(recovered.count(edit["after"])==edit["count"],"exact observer inverse anchor count");recovered=recovered.replace(edit["after"],edit["before"])
  need(recovered.encode()==previous,"entire original V4 observer, all original comparison predicates and requests restored")
  (O/"entire-original-v4-observer.py").write_bytes(previous)
  (O/"entire-observer-derivation.json").write_bytes(derivation_bytes)
  # END COMPLETE V4 OBSERVER INVERSE
  m,raw=module(ENGINE,ENGINE_SHA,"targeted_grad_exact_full_entry_engine")
  alpha,araw=module(ALPHA,ALPHA_SHA,"targeted_grad_original_alpha_audit")
  candidate=m.read(C,CSHA);source=json.loads(m.read(B/"targeted-grad-native-draft-v1/source-v1/source-derivation.json","56ade680eb48e4a0717a71a31bfc18887df979bb718c6f8d48bb3d295c944ef1"))
  negative=json.loads(m.read(C.parent/"report.json","33a70afeaa21df9baff333b5e8818849324f9408f7f6d38928bb89025df1ad7a"))
  need(negative["results"]["targeted"]["source_sha256"]==CSHA and negative["results"]["targeted"]["functions"]==1251,"exact independent Neg composed identity")
  original_target=m.read(C.parent/"targeted-parent-aggregate.hepta","4f8345aee4dee0ab8f533a14ff301cf0237a6548d936a264da6828ec30dc5619")
  negative_added=["negative_layout_previous_unary","negative_layout_previous_incoming_describe","native_f32_negative_preserve","native_negative_incoming_layout"]
  suffix=b"".join(m.read(C.parent/"additions"/(n+".hepta"),negative["results"]["targeted"]["added"][n]["sha256"])for n in negative_added)
  need(candidate.endswith(suffix),"complete four independently derived function bodies")
  recovered=candidate[:-len(suffix)]
  for name in reversed(["unary","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets"]):
   a=(C.parent/"after"/(name+".hepta")).read_bytes();b=(C.parent/"before"/(name+".hepta")).read_bytes()
   m.read(C.parent/"after"/(name+".hepta"),sha(a));m.read(C.parent/"before"/(name+".hepta"),sha(b))
   need(recovered.count(a)==1,"unique full changed function inverse");recovered=recovered.replace(a,b,1)
  need(recovered==original_target,"entire original targeted HIA restored; no other function body changed")
  save(O/"negative-composition-inverse.json",dict(original_sha256=sha(original_target),current_sha256=CSHA,whole_parent_bytes_restored=True,changed=negative["results"]["targeted"]["changed"],added=negative_added,original_numerical_and_public_gradient_predicates_unchanged=True,native_executed=False))
  # BEGIN TWO COMPLETE HIA LEAF SUBSET FUNCTION INVERSE
  _subset_dir=B/"targeted-grad-subset-leaves-draft-v1/source-v2"
  _subset_derivation_raw=m.read(_subset_dir/"whole-function-derivation.json","3f0b953db6f78549a3fe54a425a55360cb9bdfd6be634e152b1cca642f21f3e8")
  _subset_derivation=json.loads(_subset_derivation_raw)
  _actual_candidate=m.read(ACTUAL_CANDIDATE,ACTUAL_SHA)
  need(_subset_derivation["parent_sha256"]==CSHA and _subset_derivation["source_sha256"]==ACTUAL_SHA and _subset_derivation["functions"]==1251 and _subset_derivation["unchanged_functions"]==1249 and _subset_derivation["added_functions"]==[] and _subset_derivation["whole_parent_byte_inverse"] is True,"complete fixed two-function source derivation")
  need(_subset_derivation["changed"]==["native_targeted_grad_cone","native_targeted_grad_capture"],"only both complete leaf-subset functions")
  _parent_bodies={z[1].decode():z[0]for z in re.finditer(rb"^fn (\w+)\(.*?^end\n",candidate,re.M|re.S)}
  _actual_bodies={z[1].decode():z[0]for z in re.finditer(rb"^fn (\w+)\(.*?^end\n",_actual_candidate,re.M|re.S)}
  need(set(_parent_bodies)==set(_actual_bodies) and len(_actual_bodies)==1251 and {n for n in _parent_bodies if _parent_bodies[n]!=_actual_bodies[n]}==set(_subset_derivation["changed"]),"all1249 other entire functions unchanged")
  _subset_inverse=_actual_candidate
  for _row in reversed(_subset_derivation["functions_changed"]):
   _name=_row["name"];_before=m.read(_subset_dir/"before"/(_name+".hepta"),_row["before_sha256"]);_after=m.read(_subset_dir/"after"/(_name+".hepta"),_row["after_sha256"])
   need(_before==_parent_bodies[_name] and _after==_actual_bodies[_name] and len(_before)==_row["before_bytes"] and len(_after)==_row["after_bytes"] and _subset_inverse.count(_after)==1,"complete physical before/after functions")
   _subset_inverse=_subset_inverse.replace(_after,_before,1)
  need(_subset_inverse==candidate,"entire original1251 parent byte inverse")
  m.read(B/"continuation-inputs/model-targeted-grad-f32-entry-v6-negative-marker.py","aa93a684ea3c5e1ed5e5d56e6d9b8fbeab2a4e8c7d3d6fd522c5e89a12e1fd02")
  m.read(B/"continuation-inputs/model-targeted-grad-subset-leaves-v7.py",sha(_v7_text.encode()));m.read(_v7_derivation_path,sha(_v7_derivation_raw))
  (O/"whole-subset-source-derivation.json").write_bytes(_subset_derivation_raw)
  candidate=_actual_candidate
  # END TWO COMPLETE HIA LEAF SUBSET FUNCTION INVERSE
  # BEGIN V8 EXACT SINGLE OWNER SOURCE ADMISSION
  _v8_norm_dir=B/"targeted-grad-subset-leaves-draft-v1/source-v3-normalized"
  _v8_norm=m.read(_v8_norm_dir/"aggregate.hepta","65bb3b1233a4347225af6a377620f5443e5f661fcd6b02507342b069686b6856")
  _v8_norm_derivation_raw=m.read(_v8_norm_dir/"whole-source-derivation.json","309d7a0826a4671950e597dbd8b131565c732573350c85bb0d38f27753640b7b")
  _v8_norm_derivation=json.loads(_v8_norm_derivation_raw)
  need(_v8_norm_derivation["parent_sha256"]==ACTUAL_SHA and _v8_norm_derivation["source_sha256"]==sha(_v8_norm) and _v8_norm_derivation["removed_LF_bytes"]==30 and _v8_norm_derivation["changed_function_bodies"]==[],"exact separator-only ancestor derivation")
  _v8_restored=bytearray();_v8_cursor=0;_v8_gap_bytes=0
  for _v8_gap in _v8_norm_derivation["changed_interfunction_gaps"]:
   _v8_at=_v8_gap["normalized_offset"];_v8_insert=bytes.fromhex(_v8_gap["hex"])
   need(_v8_cursor<=_v8_at<=len(_v8_norm) and len(_v8_insert)==_v8_gap["bytes"] and set(_v8_insert)=={10},"whole ordered LF-only inverse")
   _v8_restored.extend(_v8_norm[_v8_cursor:_v8_at]);_v8_restored.extend(_v8_insert);_v8_cursor=_v8_at;_v8_gap_bytes+=len(_v8_insert)
  _v8_restored.extend(_v8_norm[_v8_cursor:])
  need(bytes(_v8_restored)==candidate and _v8_gap_bytes==30,"whole normalized parent restores original591b bytes")
  _v8_source=m.read(FINAL_SOURCE_DIR/"aggregate.hepta",FINAL_SOURCE_SHA)
  _v8_source_derivation_raw=m.read(FINAL_SOURCE_DIR/"whole-source-derivation.json","149c95c59cc4d1274662c9d7a594bdda2eb2f46ff0acfda347cdfc370742ed21")
  _v8_source_derivation=json.loads(_v8_source_derivation_raw)
  _v8_expected_names={"native_targeted_grad_apply","native_targeted_grad_capture","native_targeted_grad_command","native_targeted_grad_cone","native_targeted_grad_execute","native_targeted_grad_mark"}
  need(_v8_source_derivation["source_sha256"]==FINAL_SOURCE_SHA and _v8_source_derivation["parent_sha256"]==sha(_v8_norm) and _v8_source_derivation["ancestor_591b_sha256"]==ACTUAL_SHA and _v8_source_derivation["functions"]==1251 and _v8_source_derivation["unchanged_complete_functions"]==1245 and _v8_source_derivation["added_functions"]==[],"exact six-body candidate identity")
  _v8_old_bodies={z[1].decode():z[0]for z in re.finditer(rb"^fn (\w+)\(.*?^end\n",_v8_norm,re.M|re.S)}
  _v8_new_bodies={z[1].decode():z[0]for z in re.finditer(rb"^fn (\w+)\(.*?^end\n",_v8_source,re.M|re.S)}
  need(set(_v8_old_bodies)==set(_v8_new_bodies) and len(_v8_new_bodies)==1251 and {n for n in _v8_old_bodies if _v8_old_bodies[n]!=_v8_new_bodies[n]}==_v8_expected_names,"all1245 other entire functions unchanged")
  need({_v8_row["name"]for _v8_row in _v8_source_derivation["changed_functions"]}==_v8_expected_names and len(_v8_source_derivation["changed_functions"])==6,"complete six function records")
  _v8_inverse=_v8_source
  for _v8_row in reversed(_v8_source_derivation["changed_functions"]):
   _v8_name=_v8_row["name"];_v8_before=m.read(Path(_v8_row["before"]["path"]),_v8_row["before"]["sha256"]);_v8_after=m.read(Path(_v8_row["after"]["path"]),_v8_row["after"]["sha256"])
   need(_v8_before==_v8_old_bodies[_v8_name] and _v8_after==_v8_new_bodies[_v8_name] and len(_v8_before)==_v8_row["before"]["bytes"] and len(_v8_after)==_v8_row["after"]["bytes"] and _v8_inverse.count(_v8_after)==1,"complete six actual before/after function bodies")
   _v8_inverse=_v8_inverse.replace(_v8_after,_v8_before,1)
  need(_v8_inverse==_v8_norm,"whole six-body inverse restores normalized parent")
  for _v8_name in ("same_owner_precondition","complete_record_quotients"):
   _v8_meta=_v8_source_derivation[_v8_name];_v8_bound=m.read(Path(_v8_meta["path"]),_v8_meta["sha256"]);need(len(_v8_bound)==_v8_meta["bytes"],"complete source proof bytes")
  _v8_build,_v8_build_raw=module(T/"build.py","9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d","targeted_v8_original_whole_parser")
  _v8_provider,_v8_provider_raw=module(T/"integrated_activation1119_ssa/project.py","94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53","targeted_v8_original_signature_provider")
  m.read(T/"build.py",sha(_v8_build_raw));m.read(T/"integrated_activation1119_ssa/project.py",sha(_v8_provider_raw));m.read(ALPHA,ALPHA_SHA);m.read(ENGINE,ENGINE_SHA)
  _v8_limits=dict(_v8_build.LIMITS);_v8_parsed=_v8_build.parse_source(_v8_source)
  need(_v8_parsed["definitions"]==_v8_new_bodies and _v8_parsed["functions"]==1251 and _v8_parsed["blocks"]==16791 and _v8_parsed["instructions"]==59057 and _v8_limits==_v8_build.LIMITS and _v8_limits["parameters"]==16,"original complete parser and fixed bounds")
  _v8_support={};_v8_signatures=_v8_provider.signatures(_v8_parsed["definitions"],_v8_support)
  for _v8_support_path,_v8_support_raw in _v8_support.items():need(m.read(_v8_support_path,sha(_v8_support_raw))==_v8_support_raw,"complete original support signatures")
  _v8_audits=[]
  for _v8_name,_v8_body in _v8_parsed["definitions"].items():
   alpha.audit(_v8_body,_v8_signatures,True);_v8_function=alpha.parse(_v8_body,_v8_signatures);_v8_maximum=max(len(b["parameters"])for b in _v8_function["blocks"]);need(_v8_maximum<=16,"unchanged block parameter bound")
   _v8_audits.append(dict(name=_v8_name,sha256=sha(_v8_body),blocks=len(_v8_function["blocks"]),maximum_block_parameters=_v8_maximum))
  save(O/"v8-all1251-original-parser-SSA-and-ABI.json",dict(status="PASS_SAME_CANDIDATE_ALL1251_ORIGINAL_PARSER_SSA_AND_CALL_ABI",source_sha256=FINAL_SOURCE_SHA,functions=1251,audits=_v8_audits,compiler_executed=False,native_executed=False))
  (O/"v8-whole-single-owner-source-derivation.json").write_bytes(_v8_source_derivation_raw);(O/"v8-whole-normalization-derivation.json").write_bytes(_v8_norm_derivation_raw)
  m.read(Path(__file__),sha(_v8_text.encode()));m.read(_v8_derivation_path,sha(_v8_derivation_raw))
  candidate=_v8_source
  # END V8 EXACT SINGLE OWNER SOURCE ADMISSION
  bodies={z[1].decode():z[0]for z in re.finditer(rb"^fn (\w+)\(.*?^end\n",candidate,re.M|re.S)};need(len(bodies)==1251,"exact full candidate count")
  signatures=alpha.signature_table(bodies);audits=[]
  for name in ["command",*sorted(source["added"]),"unary","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets",*negative_added]:
   result=alpha.audit(bodies[name],signatures,True);parsed=alpha.parse(bodies[name],signatures)
   need(max(len(b["parameters"])for b in parsed["blocks"])<=16,"original block parameter limit")
   audits.append(result)
  save(O/"complete-new-function-SSA-and-ABI.json",dict(status="PASS_COMPLETE_FUNCTION_SOURCE_AUDIT_ONLY",source_sha256=FINAL_SOURCE_SHA,functions=1251,audits=audits,whole_program_parser_not_executed_due_preserved_parent_draft_separator_issue=False,whole_program_parser_executed_for_exact_source=True))
  original=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=="make_engine");changed=copy.deepcopy(original)
  need([a.arg for a in changed.args.args]==["raw","before","request","O"],"complete original engine signature");changed.args.args.append(ast.arg(arg="expected_functions"))
  sites=[n for n in ast.walk(changed)if isinstance(n,ast.Compare)and ast.unparse(n)=="len(bodies) == 1177"];need(len(sites)==1,"single original function admission");sites[0].comparators[0]=ast.Name(id="expected_functions",ctx=ast.Load())
  inverse=copy.deepcopy(changed);inverse.args.args.pop();sites=[n for n in ast.walk(inverse)if isinstance(n,ast.Compare)and ast.unparse(n)=="len(bodies) == expected_functions"];need(len(sites)==1,"single inverse admission");sites[0].comparators[0]=ast.Constant(value=1177)
  need(ast.dump(inverse,include_attributes=False)==ast.dump(original,include_attributes=False),"entire original engine AST inverse")
  exec(compile(ast.fix_missing_locations(ast.Module(body=[changed],type_ignores=[])),str(O/"derived-make-engine.py"),"exec"),m.__dict__)
  (O/"engine-original.py").write_bytes(raw);(O/"derived-make-engine.py").write_text(ast.unparse(ast.fix_missing_locations(changed))+"\n")
  save(O/"engine-derivation.json",dict(original_sha256=ENGINE_SHA,complete_original_function_AST_inverse=True,only_change="mandatory explicit exact expected_functions",original_memory_arithmetic_allocation_release_and_control_flow_unchanged=True,per_function_block_budget_1000000_unchanged=True,whole_native_OS_rollback_not_claimed=True))
  refraw=m.read(B/"targeted-grad-native-draft-v1/reference-study-v1/observations.jsonl","820100aa122ec93e56b44a5b03b5b8dbe80b4357bedddf3e83e48754b18609da")
  reference=[json.loads(l)for l in refraw.splitlines()];need(len(reference)==250,"complete frozen reference denominator")
  transcript=m.transcript();before=m.owner(transcript[17][0],"before");template=transcript[17][1]
  class Session:
   def __init__(self,label):
    self.d=O/label;self.d.mkdir();self.e=m.make_engine(candidate,before,template,self.d,1251);self.handles=collections.Counter();self.frames=[];self.captures=0;self.protected_nodes=[];self.protection_checks=0
   def run(self,n,*a):return self.e["run"](n,list(a),None)
   def node(self,h):
    n=self.run("public_node",1,h);need(n>0,"actual public Tensor handle");return n
   def w(self,n,at):return self.run("getw",1,self.run("dptr",1,n)+at)
   def frame(self,label,words,payload=b"",expected=None):
    nonlocal active,stage
    active=self.e;stage=self.d.name+"/"+label;req=packet(words,payload);regions=self.protected_regions()if words[0]==142 else[];pre=bytes(self.e["buffers"][1]);response=m.run_entry(self.e,req);trial=bytes(self.e["buffers"][1]);status=m.status(response)
    stem="%04d-%s"%(len(self.frames),label)
    for suffix,data in (("request.bin",req),("response.bin",response),("before-owner.bin",pre),("trial-owner.bin",trial)):
     if "owner" in suffix:
      packed=lzma.compress(data,preset=1);need(lzma.decompress(packed)==data,"complete Owner compression roundtrip");(self.d/(stem+"."+suffix+".xz")).write_bytes(packed)
     else:(self.d/(stem+"."+suffix)).write_bytes(data)
    checks=[dict(label=n,offset=a,bytes=len(raw),before_sha256=sha(raw),trial_sha256=sha(trial[a:a+len(raw)]),equal=trial[a:a+len(raw)]==raw)for n,a,raw in regions]
    if checks:
     save(self.d/(stem+".public-gradient-protection.json"),dict(checked_before_any_modeled_rollback=True,regions=checks));self.protection_checks+=len(checks)
     need(all(z["equal"]for z in checks),"public gradient bindings, full descriptors, Storage, Version and data unchanged in actual HIA trial before any modeled rollback")
    if expected is not None:need(status==expected,"exact HIA response status "+stage+" actual "+str(status)+" expected "+str(expected))
    if status:self.e["buffers"][1]=bytearray(pre)
    self.frames.append(dict(label=label,status=status,request_sha256=sha(req),response_sha256=sha(response),before_owner_sha256=sha(pre),trial_owner_sha256=sha(trial),committed_model_owner_sha256=sha(self.e["buffers"][1]),OS_transaction_rollback_not_claimed=True))
    return response
   def tensor(self,label,words,payload=b""):
    h=m.value(self.frame(label,words,payload,0));need(h>0,"actual new public Tensor");self.handles[h]+=1;return h
   def shaped(self,label,g,words,requires=False,seed=False):
    shape=g["shape"];strides=g["seed_strides"]if seed else g["strides"];off=g["offset"];count=1
    for n in shape:count*=n
    span=max(1,off+1+(sum((n-1)*s for n,s in zip(shape,strides))if count else 0))
    req=factory([span],[words[i%len(words)]for i in range(span)])
    root=self.tensor(label+"-base",struct.unpack("<8Q",req[32:96]),req[96:])
    req=view(root,shape,strides,off);v=self.tensor(label+"-view",struct.unpack("<8Q",req[32:96]),req[96:])
    x=self.tensor(label+"-detach",(19,v))
    if requires:self.frame(label+"-requires",(90,x,1),expected=0)
    self.drop(label+"-drop-view",v);self.drop(label+"-drop-base",root);return x
   def drop(self,label,h):
    need(self.handles[h]>0,"one actually owned public reference released");self.frame(label,(41,h),expected=0);self.handles[h]-=1
   def cap(self,h):
    if h is None:return None
    return self.cap_node(self.node(h))
   def cap_node(self,n):
    rank=self.w(n,0);count=self.w(n,8);need(rank<=4 and self.w(n,576)==0,"bounded F32 capture")
    shape=[self.w(n,96+8*i)for i in range(rank)];strides=[self.w(n,128+8*i)for i in range(rank)];words=[]
    for flat in range(count):
     rest=flat;at=0
     for i in range(rank-1,-1,-1):at+=(rest%shape[i])*strides[i];rest//=shape[i]
     words.append(self.run("get4",1,self.w(n,16)+4*at))
    return dict(shape=shape,strides=strides,offset=self.w(n,232)//4,version=self.run("tversion",1,n),dtype="torch.float32",requires_grad=bool(self.w(n,32)),words=words)
   def equal(self,h,expected,label):
    actual=self.cap(h);wanted=None if expected is None else{k:expected[k]for k in actual}
    if actual!=wanted:save(self.d/(label+"-difference.json"),dict(actual=actual,expected=wanted,entire_original_reference=expected))
    need(actual==wanted,"complete logical words and directly observed Tensor metadata "+self.d.name+"/"+label);self.captures+=1
   def grad_state(self,h):
    n=self.node(h);present=self.w(n,360);bound=self.w(n,384);generation=self.w(n,392)
    return dict(present=present,binding=bound,generation=generation,descriptor=None if not bound else[self.w(bound,i*8)for i in range(84)],tensor=None if not bound else self.cap_node(bound))
   def protected_regions(self):
    data=bytes(self.e["buffers"][1]);regions=[]
    def region(label,at,n):
     need(type(at)is int and 0<=at<=len(data)and 0<=n<=len(data)-at,"entire protected physical extent");regions.append((label,at,data[at:at+n]))
    def physical(at):return self.run("object_address",1,at)
    slots=struct.unpack_from("<Q",data,139264+16)[0]
    for j,n in enumerate(self.protected_nodes):
     p=physical(self.run("dptr",1,n))
     for at in (360,384,392):region("target-%d-field-%d"%(j,at),p+at,8)
     bound=struct.unpack_from("<Q",data,p+384)[0]
     if not bound:continue
     gp=physical(self.run("dptr",1,bound));region("gradient-%d-full-node"%j,gp,672)
     for offset,kind in((216,2),(224,3)):
      token=struct.unpack_from("<Q",data,gp+offset)[0];slot=token&0xffffff
      need(token>>24&255==kind and 0<slot<=slots,"protected typed row identity")
      rp=139264+128+((kind-1)*slots+slot-1)*64;region("gradient-%d-kind-%d-row"%(j,kind),rp,64)
      if kind==2:
       at,size=struct.unpack_from("<2Q",data,rp+16);region("gradient-%d-whole-storage"%j,physical((1<<63)+at),size)
    return regions
   def end(self):
    self.frame("audit-before-release",(53,),expected=0)
    for h in sorted(self.handles):
     for i in range(self.handles[h]):self.drop("cleanup-%d-%d"%(h,i),h)
    self.frame("audit-after-release",(53,),expected=0)
    save(self.d/"report.json",dict(status="PASS_PURE_BOUNDED_CASE_ONLY",frames=self.frames,capture_checks=self.captures,raw_trial_public_gradient_region_checks=self.protection_checks,engine=m.engine_record(self.e),native_executed=False))
    done.append(dict(case=self.d.name,frames=len(self.frames),capture_checks=self.captures,report_sha256=sha((self.d/"report.json").read_bytes())))

  selected=reference
  need(len(selected)==250,"all original cases retained without filtering")
  failed=[];all_events=[]
  def run_case(row):
   nonlocal active,stage
   spec=row["specification"];s=Session("case-%04d"%spec["index"]);g=spec["geometry"];events=[]
   try:
    x=s.shaped("input",g,spec["input_words"],True);w=s.shaped("weight",g,spec["weight_words"],spec["graph"]in("two-leaf-add","two-leaf-mul","two-leaf-diamond"));seed=s.shaped("seed",g,spec["seed_words"],False,True)
    graph=spec["graph"];a=None
    def unary(label,op,t):return s.tensor(label,(3,op,t))
    def binary(label,op,a,b):return s.tensor(label,(2,op,a,b))
    if graph=="neg":y=unary("output",6,x);targets=[x]
    elif graph=="add-self":y=binary("output",1,x,x);targets=[x]
    elif graph=="square":y=binary("output",3,x,x);targets=[x]
    elif graph=="two-leaf-add":y=binary("output",1,x,w);targets=[x,w]
    elif graph=="two-leaf-mul":y=binary("output",3,x,w);targets=[x,w]
    elif graph=="diamond":a=binary("square",3,x,x);neg=unary("neg",6,x);y=binary("output",1,a,neg);targets=[x]
    elif graph=="two-leaf-diamond":a=binary("product",3,x,w);square=binary("square",3,x,x);y=binary("output",1,a,square);targets=[x,w]
    elif graph=="constant-mul":y=binary("output",3,x,w);targets=[x]
    elif graph=="intermediate":a=binary("square",3,x,x);y=binary("output",3,a,a);targets=[a]
    elif graph=="ancestor-and-intermediate":a=binary("square",3,x,x);y=binary("output",3,a,a);targets=[x,a]
    else:raise AssertionError("unlisted graph")
    role=spec["role"]
    if role=="duplicate-target":targets=[targets[0],targets[0]]
    if role=="retained-intermediate":
     if a is None:a=y
     s.frame("retain-intermediate",(93,a),expected=0)
    if role=="existing-public-grad":
     for label,h,expected in(("x",x,row["public_gradients_before"][0]),("w",w,row["public_gradients_before"][1])):
      if expected is None:continue
      geometry=dict(shape=expected["shape"],strides=expected["strides"],seed_strides=expected["strides"],offset=expected["offset"])
      gh=s.shaped("existing-gradient-"+label,geometry,expected["words"]or[0])
      s.frame("assign-existing-gradient-"+label,(92,h,gh),expected=0)
      need(s.grad_state(h)["tensor"]=={k:expected[k]for k in s.grad_state(h)["tensor"]},"actual public gradient setter matches complete expected logical fields")
    if role=="mutate-saved-input":
     mutation=row["mutation"];s.frame("mutate-input-add-one",(95,x,0x3f800000),expected=0 if mutation["status"]=="success"else 7)
    unsupported=graph=="intermediate"or(graph=="ancestor-and-intermediate"and role!="duplicate-target")or role=="retained-intermediate"
    stage=s.d.name+"/original-initial-observations"
    for h,key in((x,"input"),(w,"weight"),(seed,"seed"),(y,"output")):s.equal(h,row[key],"initial-"+key)
    save(s.d/"complete-original-reference.json",row);held=None;s.protected_nodes=[s.node(x),s.node(w)]+([s.node(a)]if role=="retained-intermediate"else[])
    for i,expected in enumerate(row["rounds"]):
     before_grads=[s.grad_state(x),s.grad_state(w)];input_before=s.cap(x);seed_before=s.cap(seed)
     status=7 if unsupported else(0 if expected["status"]=="success"else(6 if "modified by an inplace operation"in expected["exception"]else 10))
     response=s.frame("targeted-round-%d"%(i+1),(142,y,seed,targets[0],targets[1]if len(targets)==2 else 0,len(targets),int(expected["retain_graph"]),0),expected=status)
     need([s.grad_state(x),s.grad_state(w)]==before_grads,"entire preexisting public gradient descriptor/binding/content unchanged")
     need(s.cap(x)==input_before and s.cap(seed)==seed_before,"input and seed words/metadata unchanged")
     event=dict(round=i+1,actual_status=status,original_reference_status=expected["status"],explicit_out_of_domain=unsupported)
     if status==0:
      hs=list(struct.unpack("<"+"Q"*len(targets),response[64:]));need(len(response)==64+8*len(targets),"complete actual payload extent")
      need(m.value(response)==hs[0],"nonowning header repeats first payload")
      for h in hs:s.handles[h]+=1
      for j,h in enumerate(hs):s.equal(h,expected["results"][j],"round-%d-result-%d"%(i+1,j))
      values=[seed,*hs];ids=[];storage=[];observed_ids=[];observed_storage=[]
      for h in values:
       if h not in ids:ids.append(h)
       observed_ids.append(ids.index(h));st=s.w(s.node(h),216)
       if st not in storage:storage.append(st)
       observed_storage.append(storage.index(st))
      need(observed_ids==expected["identity_classes"],"actual public Tensor object aliases equal fixed Torch")
      need(observed_storage==expected["storage_classes"],"actual physical Storage aliases equal fixed Torch")
      need([h==seed for h in hs]==expected["is_seed"],"borrowed seed identity and independent result identity")
      if held is not None:
       need([u==v for u,v in zip(hs,held)]==expected["same_object_as_first"],"repeat result object identity")
       for j,h in enumerate(held):s.equal(h,expected["held_first_results"][j],"round-%d-held-%d"%(i+1,j))
      else:held=hs
      event.update(result_handles=hs,identity_classes=observed_ids,storage_classes=observed_storage)
     events.append(event)
    save(s.d/"observations.json",dict(specification=spec,events=events,explicit_bounded_domain=not unsupported));s.end()
    all_events.append(dict(index=spec["index"],status="PASS_BOUNDED_CASE_ONLY",explicit_out_of_domain=unsupported,events=events))
   except Exception as exc:
    raw_failure=bytes(s.e["buffers"][1]);(s.d/"failure-owner.bin.xz").write_bytes(lzma.compress(raw_failure,preset=1))
    fail=dict(index=spec["index"],stage=stage,exception_type=type(exc).__name__,exception=str(exc),traceback=traceback.format_exc(),events=events,frames=s.frames,raw_trial_public_gradient_region_checks=s.protection_checks,whole_failure_owner_sha256=sha(raw_failure),engine=m.engine_record(s.e),native_executed=False)
    save(s.d/"failure.json",fail);failed.append(dict(index=spec["index"],stage=stage,error=str(exc),failure_sha256=sha((s.d/"failure.json").read_bytes())))
    all_events.append(dict(index=spec["index"],status="FAIL_MODEL_CASE",events=events))
  for row in selected:
   run_case(row)
   if len(all_events)%10==0:print(json.dumps(dict(stage="complete-original-250-census",completed=len(all_events),passed=len(done),failed=len(failed),last_index=row["specification"]["index"])),flush=True)
  save(O/"all-original-case-classification.json",dict(original_cases=250,selected_original_cases=250,passed=done,failures=failed,events=all_events,all_original_expectations_unchanged=True,success_credit_only_exact_passed_bounded_cases=True))
  for path,row in list(m.watched.items()):m.read(path,row["sha256"])
  report=dict(status="COMPLETED_FULL_ORIGINAL_CENSUS_WITH_FAILURES"if failed else"PASS_FULL_BOUNDED_MODEL_CENSUS_ONLY",failures=failed,all_original_cases_classified=True,source_sha256=FINAL_SOURCE_SHA,functions=1251,original_reference_cases=250,selected_original_cases=len(selected),selected_case_indexes=[r["specification"]["index"]for r in selected],cases=done,native_executed=False,compiler_executed=False,Torch_executed=False,OS_transaction_rollback_not_claimed=True,not_all_original_reference_fields_observed=["is_view","base_is_none","is_leaf","storage_bytes","physical_hex"],all_direct_metadata_words_and_aliases_compared=True,complete_inputs=m.watched,seconds=time.monotonic()-started)
  events=[event for row in all_events for event in row["events"]]
  classification=dict(original_reference_cases=250,original_reference_rounds=1000,actual_recorded_rounds=len(events),successful_results_compared_with_original_reference=sum(e["actual_status"]==0 and not e["explicit_out_of_domain"]for e in events),matching_original_failure_phase=sum(e["actual_status"]!=0 and not e["explicit_out_of_domain"]and e["original_reference_status"]!="success"for e in events),explicit_unsupported_rejections_not_reference_equivalence=sum(e["explicit_out_of_domain"]for e in events),cases_stopped_at_a_failure=len(failed),all_original_reference_unchanged=True)
  report["round_classification"]=classification
  save(O/"report.json",report);print(json.dumps(dict(status=report["status"],cases=len(done),failures=len(failed),round_classification=classification,report_sha256=sha((O/"report.json").read_bytes()))),flush=True)
 except BaseException:
  if active is not None:(O/"failure-owner.bin").write_bytes(active["buffers"][1]);save(O/"failure-engine.json",m.engine_record(active))
  save(O/"failure.json",dict(status="FAIL_PURE_HIA_MODEL_ONLY",stage=stage,completed=done,traceback=traceback.format_exc(),native_executed=False));raise
if __name__=="__main__":main()
