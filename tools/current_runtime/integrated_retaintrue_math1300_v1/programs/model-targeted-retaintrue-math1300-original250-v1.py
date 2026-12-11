#!/usr/bin/env python3
"""Execute real HIA entry for the independent bounded F32 different-edge grad draft."""
import ast,collections,copy,hashlib,importlib.util,json,lzma,re,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"integrated-retaintrue-math1300-draft-v1/original250-model-v1"
MATH_SOURCE_SHA="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
RETAINTRUE_SOURCE_DIR=B/"targeted-grad-retaintrue-saved-errors-draft-v1/source-v1"
RETAINTRUE_SOURCE_SHA="893e136ca7fefabeb0af08b3ac8f4109f7c68f2b15c583184d2a8bb2ad9b5b20"
RETAINED_SOURCE_DIR=B/"targeted-grad-retained-intermediate-draft-v1/source-v1"
RETAINED_SOURCE_SHA="bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c"
ERROR_SOURCE_DIR=B/"targeted-grad-execution-errors-draft-v1/source-v2"
ERROR_SOURCE_SHA="caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b"
ACTUAL_CANDIDATE=B/"targeted-grad-subset-leaves-draft-v1/source-v2/aggregate.hepta";ACTUAL_SHA="591b17f5bc53b0ff3c0918f0265698c63ab5db7559261c8549f3a35defe3c200"
FINAL_SOURCE_DIR=B/"targeted-grad-subset-leaves-draft-v1/source-v4-single-owner-abi"
FINAL_SOURCE_SHA="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b"
INTERMEDIATE_SOURCE_DIR=B/"targeted-grad-intermediate-draft-v1/source-v2"
INTERMEDIATE_SOURCE_SHA="7de196e60408d26c27d38dc4effeb9d4f84872e7088c6189e564a0df170029d8"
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
# BEGIN RETAINTRUE MATH1300 ORIGINAL250 COMPLETE INVERSE
def _verify_whole_harness_inverse():
 path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-retaintrue-math1300-original250-v1-derivation.json");raw=path.read_bytes();need(sha(raw)=="9c78439915b99a1d8fa481512b1083882d65c02f86ee3fffd36d595169605b32","entire new harness derivation");d=json.loads(raw)
 previous=Path(d["previous_path"]);old=previous.read_bytes();need(sha(old)==d["previous_sha256"],"entire original harness source");text=Path(__file__).read_text()
 a=text.index("# BEGIN RETAINTRUE MATH1300 ORIGINAL250 COMPLETE INVERSE\n");z=text.index("# END RETAINTRUE MATH1300 ORIGINAL250 COMPLETE INVERSE\n")+len("# END RETAINTRUE MATH1300 ORIGINAL250 COMPLETE INVERSE\n");core=text[:a]+text[z:]
 need(core==d["derived_complete_core"]and sha(core.encode())==d["derived_core_sha256"],"entire new source core")
 for e in reversed(d["edits"]):
  need(core.count(e["after"])==e["count"],"whole harness inverse occurrence");core=core.replace(e["after"],e["before"],e["count"])
 need(core.encode()==old,"whole original harness including numerical Owner and budget predicates restored")
 for filename,contents in (("complete-previous-harness.py",old),("whole-new-harness-derivation.json",raw)):
  with (O/filename).open("xb")as f:f.write(contents)
 return [(path,raw),(previous,old)]
# END RETAINTRUE MATH1300 ORIGINAL250 COMPLETE INVERSE
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure isolated execution")
 O.mkdir(exist_ok=False);started=time.monotonic();stage="complete source and SSA";active=None;done=[]
 _new_inverse_inputs=_verify_whole_harness_inverse()
 try:
  # BEGIN V12 WHOLE ORIGINAL MODEL INVERSE
  _v12_previous=(B/"continuation-inputs/model-targeted-grad-retained-intermediate-v11.py").read_bytes();need(sha(_v12_previous)=="aebd72c937e18f2678d9d21a8e5de5d1183432d0d8278c8ac4c092e4cf83455c","complete original V11 observer")
  _v12_path=B/"continuation-inputs/model-targeted-grad-retaintrue-v12-derivation.json";_v12_raw=_v12_path.read_bytes();need(sha(_v12_raw)=="6f755e248a7346d3f196ee7d1588113462195b5bae942eb0381113e29da30f1a","whole V12 observer derivation")
  _v12_d=json.loads(_v12_raw);_v12_text=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-grad-retaintrue-v12.py").read_text();_v12_begin=_v12_text.index("\n  # BEGIN V12 WHOLE ORIGINAL MODEL INVERSE\n")+1;_v12_end=_v12_text.index("\n  # END V12 WHOLE ORIGINAL MODEL INVERSE\n")+len("\n  # END V12 WHOLE ORIGINAL MODEL INVERSE\n")
  _v12_core=_v12_text[:_v12_begin]+_v12_text[_v12_end:];need(_v12_core==_v12_d["derived_complete_core"]and sha(_v12_core.encode())==_v12_d["derived_core_sha256"],"whole current V12 core")
  _v12_inverse=_v12_core
  for _v12_edit in reversed(_v12_d["edits"]):
   need(_v12_inverse.count(_v12_edit["after"])==_v12_edit["count"],"whole V12 inverse occurrence");_v12_inverse=_v12_inverse.replace(_v12_edit["after"],_v12_edit["before"],_v12_edit["count"])
  need(_v12_inverse.encode()==_v12_previous,"complete original V11 every reference/word/alias/metadata/exception/Owner predicate restored")
  (O/"complete-original-observer-v11.py").write_bytes(_v12_previous);(O/"complete-observer-v12-derivation.json").write_bytes(_v12_raw)
  # END V12 WHOLE ORIGINAL MODEL INVERSE
  # BEGIN V11 WHOLE ORIGINAL MODEL INVERSE
  _v11_previous=(B/"continuation-inputs/model-targeted-grad-saved-exception-v10.py").read_bytes()
  need(sha(_v11_previous)=="46c891b5e204616bdd89daca3e459f696c6e8b9ba233b43b06388d4383e3fe6e","entire original V10 observer")
  _v11_path=B/"continuation-inputs/model-targeted-grad-retained-intermediate-v11-derivation.json";_v11_raw=_v11_path.read_bytes()
  need(sha(_v11_raw)=="f12acc667d03142cfea85f1aca3cb62deb532556f208195b6fc7e0645e3496f8","entire V11 complete observer derivation")
  _v11_d=json.loads(_v11_raw);_v11_text=(B/"continuation-inputs/model-targeted-grad-retained-intermediate-v11.py").read_text()
  _v11_begin=_v11_text.index("\n  # BEGIN V11 WHOLE ORIGINAL MODEL INVERSE\n")+1
  _v11_end=_v11_text.index("\n  # END V11 WHOLE ORIGINAL MODEL INVERSE\n")+len("\n  # END V11 WHOLE ORIGINAL MODEL INVERSE\n")
  _v11_core=_v11_text[:_v11_begin]+_v11_text[_v11_end:]
  need(sha(_v11_core.encode())==_v11_d["derived_core_sha256"]and _v11_core==_v11_d["derived_complete_core"],"entire V11 actual observer core")
  _v11_inverse=_v11_core
  for _v11_edit in reversed(_v11_d["edits"]):
   need(_v11_inverse.count(_v11_edit["after"])==_v11_edit["count"],"whole observer inverse occurrence");_v11_inverse=_v11_inverse.replace(_v11_edit["after"],_v11_edit["before"],_v11_edit["count"])
  need(_v11_inverse.encode()==_v11_previous,"complete original V10 source, boundary, engine, reference, numerical, metadata, alias, exception and physical capture code restored")
  (O/"complete-original-observer-v10.py").write_bytes(_v11_previous);(O/"complete-observer-v11-derivation.json").write_bytes(_v11_raw)
  # END V11 WHOLE ORIGINAL MODEL INVERSE
  # BEGIN V10 WHOLE ORIGINAL MODEL INVERSE
  _v10_previous=(B/"continuation-inputs/model-targeted-grad-intermediate-v9.py").read_bytes()
  need(sha(_v10_previous)=="276aec474fa49ba80d7eac110a14845c73982676bfe694ee0a439c88802b1cf1","entire original failed V9 model")
  _v10_path=B/"continuation-inputs/model-targeted-grad-saved-exception-v10-derivation.json";_v10_raw=_v10_path.read_bytes()
  need(sha(_v10_raw)=="50f22a37c92f6bce07ec0837aebf726e0f44faecc9acfcdc585ab9c5461fd9da","entire V10 whole-observer derivation")
  _v10_d=json.loads(_v10_raw);_v10_text=(B/"continuation-inputs/model-targeted-grad-saved-exception-v10.py").read_text()
  _v10_begin=_v10_text.index("\n  # BEGIN V10 WHOLE ORIGINAL MODEL INVERSE\n")+1
  _v10_end=_v10_text.index("\n  # END V10 WHOLE ORIGINAL MODEL INVERSE\n")+len("\n  # END V10 WHOLE ORIGINAL MODEL INVERSE\n")
  _v10_core=_v10_text[:_v10_begin]+_v10_text[_v10_end:]
  need(sha(_v10_core.encode())==_v10_d["derived_core_sha256"]and _v10_core==_v10_d["derived_complete_core"],"entire V10 observer core")
  _v10_inverse=_v10_core
  for _v10_edit in reversed(_v10_d["edits"]):
   need(_v10_inverse.count(_v10_edit["after"])==_v10_edit["count"],"whole observer inverse occurrence")
   _v10_inverse=_v10_inverse.replace(_v10_edit["after"],_v10_edit["before"],_v10_edit["count"])
  need(_v10_inverse.encode()==_v10_previous,"whole original V9 numerical/metadata/alias/Saved-error/Owner predicates and every reference case preserved")
  (O/"complete-original-observer-v9.py").write_bytes(_v10_previous);(O/"complete-observer-v10-derivation.json").write_bytes(_v10_raw)
  # END V10 WHOLE ORIGINAL MODEL INVERSE
  # BEGIN V9 WHOLE ORIGINAL MODEL INVERSE
  _v9_previous=(B/"continuation-inputs/model-targeted-grad-subset-single-owner-v8.py").read_bytes()
  need(sha(_v9_previous)=="1e192051369b609c6a77e02782babbd39be804fc61d878eb00bfc5aaa2e92df5","complete original V8 observer")
  _v9_derivation_path=B/"continuation-inputs/model-targeted-grad-intermediate-v9-derivation.json";_v9_derivation_raw=_v9_derivation_path.read_bytes()
  need(sha(_v9_derivation_raw)=="b7ceef4f14a833a7b0771f0ca0fb8b1ee1f90994f841d762e1ed82505e19b13f","complete V9 original observer inverse")
  _v9_derivation=json.loads(_v9_derivation_raw);_v9_text=(B/"continuation-inputs/model-targeted-grad-intermediate-v9.py").read_text()
  _v9_begin=_v9_text.index("\n  # BEGIN V9 WHOLE ORIGINAL MODEL INVERSE\n")+1
  _v9_end=_v9_text.index("\n  # END V9 WHOLE ORIGINAL MODEL INVERSE\n")+len("\n  # END V9 WHOLE ORIGINAL MODEL INVERSE\n")
  _v9_core=_v9_text[:_v9_begin]+_v9_text[_v9_end:]
  need(sha(_v9_core.encode())==_v9_derivation["derived_core_sha256"]and _v9_core==_v9_derivation["derived_complete_core"],"entire new observer core")
  _v9_inverse=_v9_core
  for _v9_edit in reversed(_v9_derivation["edits"]):
   need(_v9_inverse.count(_v9_edit["after"])==_v9_edit["count"],"whole original observer inverse occurrence")
   _v9_inverse=_v9_inverse.replace(_v9_edit["after"],_v9_edit["before"],_v9_edit["count"])
  need(_v9_inverse.encode()==_v9_previous,"all complete V8 numerical/layout/alias/exception/Owner predicates restored; only explicit actual intermediate domain added")
  (O/"complete-original-observer-v8.py").write_bytes(_v9_previous);(O/"complete-observer-v9-derivation.json").write_bytes(_v9_derivation_raw)
  # END V9 WHOLE ORIGINAL MODEL INVERSE
  # BEGIN V8 WHOLE ORIGINAL MODEL INVERSE
  _v8_previous=(B/"continuation-inputs/model-targeted-grad-subset-leaves-v7.py").read_bytes()
  need(sha(_v8_previous)=="c0cd6f6ca88b26914403c9d04385220c3c9903a4bdb3c4e668526589b9ceba26","whole original V7 observer")
  _v8_derivation_path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-grad-subset-single-owner-v8-derivation.json");_v8_derivation_raw=_v8_derivation_path.read_bytes()
  need(sha(_v8_derivation_raw)=="5571fed5a6b78d7d0789e4b9ee574822415f43a32efb3af6464e636cdeb4c558","complete V8 observer derivation")
  _v8_derivation=json.loads(_v8_derivation_raw);_v8_text=(B/"continuation-inputs/model-targeted-grad-subset-single-owner-v8.py").read_text()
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
  m.read(B/"continuation-inputs/model-targeted-grad-subset-single-owner-v8.py",sha(_v8_text.encode()));m.read(_v8_derivation_path,sha(_v8_derivation_raw))
  candidate=_v8_source
  # END V8 EXACT SINGLE OWNER SOURCE ADMISSION
  # BEGIN COMPLETE INTERMEDIATE ROUTING SOURCE ADMISSION
  _i_dir=INTERMEDIATE_SOURCE_DIR
  _i_report=json.loads(m.read(_i_dir/"report.json","d73539b797d3b25eb31f2674dcef654373572a458c2207acc96130f12b470f09"))
  _i_derivation_raw=m.read(_i_dir/"whole-source-derivation.json","cd2c7e4b713b6c0355355563e14c3e32c862b5a73c90f7ff51c628f85c22c075");_i_derivation=json.loads(_i_derivation_raw)
  _i_actual=m.read(_i_dir/"aggregate.hepta",INTERMEDIATE_SOURCE_SHA)
  need(_i_report["source_sha256"]==INTERMEDIATE_SOURCE_SHA and _i_report["parent_sha256"]==FINAL_SOURCE_SHA and _i_report["functions"]==1265 and _i_report["unchanged_complete_functions"]==1243,"entire new intermediate source")
  need(_i_derivation["source_sha256"]==INTERMEDIATE_SOURCE_SHA and _i_derivation["parent_sha256"]==FINAL_SOURCE_SHA and len(_i_derivation["changed_functions"])==8 and len(_i_derivation["added_functions"])==14,"eight actual changed bodies and fourteen private helpers")
  need(m.read(_i_dir/"complete-parent.hepta",FINAL_SOURCE_SHA)==candidate,"complete5bc single-Owner parent")
  _i_parsed=_v8_build.parse_source(_i_actual);_i_defs=_i_parsed["definitions"]
  need(_i_parsed["functions"]==1265 and _i_parsed["blocks"]==16899 and _i_parsed["instructions"]==59445 and _v8_build.LIMITS==_v8_limits,"fixed original whole parser and limits")
  _i_added=[];_i_suffix=[]
  for _i_row in _i_derivation["added_functions"]:
   _i_name=_i_row["name"];need(_i_row["path"]==str(_i_dir/"added"/(_i_name+".hepta")),"exact complete added body path")
   _i_body=m.read(Path(_i_row["path"]),_i_row["sha256"]);need(len(_i_body)==_i_row["bytes"] and _i_body==_i_defs[_i_name] and _i_name not in _v8_new_bodies,"whole real new helper")
   _i_added.append(_i_name);_i_suffix.append(_i_body)
  need(_i_added==sorted(_i_added) and _i_actual.endswith(b"".join(_i_suffix)),"exact ordered new function suffix")
  _i_inverse=_i_actual[:-len(b"".join(_i_suffix))];_i_changed=[]
  for _i_row in _i_derivation["changed_functions"]:
   _i_name=_i_row["name"];_i_changed.append(_i_name)
   need(_i_row["before"]["path"]==str(_i_dir/"before"/(_i_name+".hepta")) and _i_row["after"]["path"]==str(_i_dir/"after"/(_i_name+".hepta")),"exact eight whole-body paths")
   _i_before=m.read(Path(_i_row["before"]["path"]),_i_row["before"]["sha256"]);_i_after=m.read(Path(_i_row["after"]["path"]),_i_row["after"]["sha256"])
   need(len(_i_before)==_i_row["before"]["bytes"] and len(_i_after)==_i_row["after"]["bytes"] and _i_before==_v8_new_bodies[_i_name] and _i_after==_i_defs[_i_name] and _i_inverse.count(_i_after)==1,"complete actual before/after bytes")
   _i_inverse=_i_inverse.replace(_i_after,_i_before,1)
  need(_i_inverse==candidate and set(_i_defs)==set(_v8_new_bodies)|set(_i_added) and {n for n in _v8_new_bodies if _v8_new_bodies[n]!=_i_defs[n]}==set(_i_changed),"whole exact5bc inverse and1243 unchanged bodies")
  _i_clones=json.loads(m.read(_i_dir/"whole-clone-derivations.json","5a749a8c5d54344af920285a34a363ece8f8d3829c710848d38ba56f4b4f9931"));need(len(_i_clones)==3,"three actual complete control clones")
  for _i_clone in _i_clones:
   _i_before=m.read(Path(_i_clone["before"]["path"]),_i_clone["before"]["sha256"]);_i_after=m.read(Path(_i_clone["after"]["path"]),_i_clone["after"]["sha256"]);_i_clone_inverse=_i_after.decode()
   need(_i_before==_v8_new_bodies[_i_clone["original_name"]] and _i_after==_i_defs[_i_clone["derived_name"]],"whole clone source binding")
   for _i_edit in reversed(_i_clone["edits"]):
    need(_i_clone_inverse.count(_i_edit["after"])==_i_edit["count"],"exact complete clone inverse occurrence")
    _i_clone_inverse=_i_clone_inverse.replace(_i_edit["after"],_i_edit["before"],_i_edit["count"])
   need(_i_clone_inverse.encode()==_i_before,"all original control function bytes restored")
  _i_contract=json.loads(m.read(_i_dir/"routing-and-lifetime-contract.json","4e07d8464179eff2a1fcc175a0a7ea1eb4a76c997e84314c90ab9040a4bf0791"))
  need(_i_contract["full_reference_cases"]==250 and _i_contract["full_reference_rounds"]==1000 and _i_contract["retained_intermediate_rounds_explicitly_unsupported"]==200 and _i_contract["epochs_not_cleared_for_unrequested_ancestors"]is True and _i_contract["full_original_scratch_cleanup_including_unrequested_nodes"]is True,"exact supported-domain and scratch lifetime contract")
  _i_terminal=json.loads(m.read(_i_dir/"authoritative-terminal.json","dfabd2b429df17df8cf3d7814a76ab9b5371a24ef81de678d310150378da9dbc"));_i_output=json.loads(m.read(_i_dir/"authoritative-output.json","593b2961e628c493dc5d5a2c1193eba70c8d64e71a88ae06f017a4461b1e3893"))
  need(_i_terminal["job_id"]=="1a26613963b-10ced-9d27" and _i_terminal["state"]=="succeeded" and _i_terminal["exit_code"]==0 and _i_terminal["output_complete"]is True and _i_terminal["output_durable"]is True and _i_terminal["terminal_publication_confirmed"]is True and _i_terminal["timed_out"]is False and _i_terminal["cancelled"]is False,"actual original source terminal")
  need(_i_output["job_id"]==_i_terminal["job_id"],"same source task")
  for _i_stream in ("stdout","stderr"):
   _i_item=_i_output[_i_stream];_i_bytes=bytes.fromhex(_i_item["bytes_hex"])
   need(_i_item["offset"]==0 and _i_item["eof"]is True and _i_item["size"]==_i_item["next_offset"]==len(_i_bytes) and _i_bytes==_i_item["text"].encode() and _i_terminal["log_bytes"][_i_stream]["seen"]==_i_terminal["log_bytes"][_i_stream]["stored"]==len(_i_bytes) and _i_terminal["log_synced"][_i_stream]is True and _i_terminal["log_truncated"][_i_stream]is False and _i_terminal["log_errors"][_i_stream]is None,"entire actual source raw logs")
  need(_i_output["stderr"]["text"]=="" and json.loads(_i_output["stdout"]["text"])==_i_report,"complete source report actually emitted")
  _i_support={};_i_signatures=_v8_provider.signatures(_i_defs,_i_support);need(_i_support==_v8_support,"all original support bytes")
  for _i_name,_i_body in _i_defs.items():alpha.audit(_i_body,_i_signatures,True)
  m.read(_i_dir/"all-function-ssa.json","c6fc407c11cfb97f470601be9c1a950dff33f0d558ddeaa340f5d825b9cd7e9a");m.read(_i_dir/"input-inventory.json","e2d70cbbfbde162ae3a6018b69597d8bfb051e6ae278ca8f547c2cb516b94719")
  (O/"complete-intermediate-source-derivation.json").write_bytes(_i_derivation_raw)
  save(O/"intermediate-source-admission.json",dict(status="PASS_COMPLETE1265_SOURCE_INVERSE_PARSER_SSA_AND_ACTUAL_SOURCE_TERMINAL_ONLY",source_sha256=INTERMEDIATE_SOURCE_SHA,parent_sha256=FINAL_SOURCE_SHA,functions=1265,changed_functions=_i_changed,added_functions=_i_added,unchanged_complete_functions=1243,whole_parent_inverse=True,native_executed=False,model_result_transferred=False))
  m.read(B/"continuation-inputs/model-targeted-grad-intermediate-v9.py",sha(_v9_text.encode()));m.read(_v9_derivation_path,sha(_v9_derivation_raw))
  candidate=_i_actual
  # END COMPLETE INTERMEDIATE ROUTING SOURCE ADMISSION
  # BEGIN SAVED EXCEPTION COMPLETE SOURCE AND SUPPORT ADMISSION
  _e_dir=ERROR_SOURCE_DIR
  _e_raw=m.read(_e_dir/"aggregate.hepta",ERROR_SOURCE_SHA)
  _e_report=json.loads(m.read(_e_dir/"report.json","c64b5faefa80af87ba5e08cd80a3c9a69b4cb4844f7d51a621e6385b29d1c20a"))
  _e_derivation_raw=m.read(_e_dir/"whole-source-derivation.json","443cbe6484bc74da58739c63fed1e8831d34236b7294060ec0331f4ab61d51c2");_e_d=json.loads(_e_derivation_raw)
  need(m.read(_e_dir/"complete-parent.hepta",INTERMEDIATE_SOURCE_SHA)==candidate and _e_report["source_sha256"]==ERROR_SOURCE_SHA and _e_report["parent_sha256"]==INTERMEDIATE_SOURCE_SHA and _e_report["functions"]==1270,"whole new1270/frozen7de source")
  _e_parsed=_v8_build.parse_source(_e_raw);_e_defs=_e_parsed["definitions"];_e_added=[];_e_suffix=[]
  for _e_row in _e_d["added_functions"]:
   _e_name=_e_row["name"];_e_body=m.read(Path(_e_row["path"]),_e_row["sha256"])
   need(_e_row["path"]==str(_e_dir/"added"/(_e_name+".hepta"))and _e_body==_e_defs[_e_name]and _e_name not in _i_defs,"all five entire new helpers")
   _e_added.append(_e_name);_e_suffix.append(_e_body)
  _e_suffix=b"".join(_e_suffix);need(_e_raw.endswith(_e_suffix),"complete helper suffix")
  _e_restored=_e_raw[:-len(_e_suffix)];_e_changed=[]
  for _e_row in _e_d["changed_functions"]:
   _e_name=_e_row["name"];_e_before=m.read(Path(_e_row["before"]["path"]),_e_row["before"]["sha256"]);_e_after=m.read(Path(_e_row["after"]["path"]),_e_row["after"]["sha256"])
   need(_e_before==_i_defs[_e_name]and _e_after==_e_defs[_e_name]and _e_restored.count(_e_after)==1,"all four complete before/after bodies")
   _e_restored=_e_restored.replace(_e_after,_e_before,1);_e_changed.append(_e_name)
  need(_e_restored==candidate and len(_e_changed)==4 and len(_e_added)==5 and set(_e_defs)==set(_i_defs)|set(_e_added),"whole7de inverse and exact body set")
  need({n for n in _i_defs if _i_defs[n]!=_e_defs[n]}==set(_e_changed),"all1261 other body bytes unchanged")
  _e_support_raw=m.read(_e_dir/"complete-support-and-build-derivation.json","cccd3bccc3f22f4cd6f1ad2df3083cf591cc0daf3a162f1d98720ae4b3eac08e");_e_support_d=json.loads(_e_support_raw)
  for _e_file in _e_support_d["files"]:
   _e_before=m.read(Path(_e_file["before"]["path"]),_e_file["before"]["sha256"]);_e_after=m.read(Path(_e_file["after"]["path"]),_e_file["after"]["sha256"]);_e_text=_e_after.decode()
   for _e_edit in reversed(_e_file["edits"]):
    need(_e_text.count(_e_edit["after"])==_e_edit["count"],"whole independent support inverse occurrence");_e_text=_e_text.replace(_e_edit["after"],_e_edit["before"],_e_edit["count"])
   need(_e_text.encode()==_e_before,"entire original owners/build restored")
  _e_owners=m.read(_e_dir/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
  _e_old_owners=m.read(_e_dir/"origins/complete-original-owners.hepta","867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86")
  need(_e_old_owners==m.read(T/"source/units/owners.hepta","867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86"),"global support unchanged")
  _e_terminal=json.loads(m.read(_e_dir/"authoritative-terminal.json","00f854ad2f67443fd7cfadd9a3f3ac0d33ff597262ebe1bd24ce0e932638565a"))
  _e_output=json.loads(m.read(_e_dir/"authoritative-output.json","12cc53550829b9747c83482ae2c4e74a9984cdd23833498970987922850db67c"))
  need(_e_terminal["job_id"]==_e_output["job_id"]=="1a2663ef27e-10ced-a0f3"and _e_terminal["state"]=="succeeded"and _e_terminal["exit_code"]==0 and _e_terminal["output_complete"]is True and _e_terminal["output_durable"]is True and _e_terminal["terminal_publication_confirmed"]is True and _e_terminal["timed_out"]is False and _e_terminal["cancelled"]is False,"actual new source authority")
  for _e_stream in("stdout","stderr"):
   _e_item=_e_output[_e_stream];_e_bytes=bytes.fromhex(_e_item["bytes_hex"])
   need(_e_bytes==_e_item["text"].encode()and _e_item["offset"]==0 and _e_item["eof"]is True and _e_item["size"]==_e_item["next_offset"]==len(_e_bytes)and _e_terminal["log_bytes"][_e_stream]["seen"]==_e_terminal["log_bytes"][_e_stream]["stored"]==len(_e_bytes)and _e_terminal["log_errors"][_e_stream]is None and _e_terminal["log_truncated"][_e_stream]is False and _e_terminal["log_synced"][_e_stream]is True,"whole new source logs")
  need(_e_output["stderr"]["text"]==""and json.loads(_e_output["stdout"]["text"])==_e_report,"whole report actually emitted")
  _e_support={};_e_sigs=_v8_provider.signatures(_e_defs,_e_support);need(_e_support==_v8_support,"whole original core external support")
  for _e_body in _e_defs.values():alpha.audit(_e_body,_e_sigs,True)
  m.read(_e_dir/"all-function-ssa.json","cf8a27ec6829bb34dc0c61e0af0487ca9d94992e614de7e47833ab4ee49b2254")
  m.read(_e_dir/"input-inventory.json","afb9a10cdb4ada2f6c56969aa3c14f67d1bc6d8a672b0dfb5ede572430e571a7")
  _e_contract=json.loads(m.read(_e_dir/"execution-error-contract.json","03fb951075367da14c0fa6d50fb28829b6a48f9c78bc5f9785b123fc71a7699e"))
  need(_e_contract["whole_reference_cases"]==250 and _e_contract["whole_reference_rounds"]==1000 and _e_contract["retained_intermediate_rounds_unsupported"]==200 and _e_contract["other_errors_whole_transaction_rollback"]is True,"all original references and bounded unsupported domain")
  boundary,boundary_raw=module(B/"continuation-inputs/model-targeted-saved-exception-boundaries-v1.py","22c5735879503b73ae06ce3b0c679f03e753d100e9533a966a59f838dc7fa140","saved_exception_actual_boundary_adapter")
  m.read(B/"continuation-inputs/model-targeted-saved-exception-boundaries-v1.py",sha(boundary_raw))
  (O/"complete-actual-boundary-adapter.py").write_bytes(boundary_raw)
  (O/"complete-original-owners.hepta").write_bytes(_e_old_owners);(O/"complete-independent-owners.hepta").write_bytes(_e_owners)
  (O/"complete-independent-support-derivation.json").write_bytes(_e_support_raw);(O/"complete-exception-source-derivation.json").write_bytes(_e_derivation_raw)
  save(O/"saved-exception-source-admission.json",dict(status="PASS_COMPLETE1270_SOURCE_AND_EXPLICIT_OWNERS_INVERSE_ONLY",source_sha256=ERROR_SOURCE_SHA,parent_sha256=INTERMEDIATE_SOURCE_SHA,functions=1270,changed_functions=_e_changed,added_functions=_e_added,whole7de_inverse=True,whole_original_owners_and_build_inverse=True,source_job="1a2663ef27e-10ced-a0f3",native_executed=False,model_result_transferred=False,OS_allocation_and_transaction_implementation_not_modeled=True,actual_HIA_entry_commit_guards_state_header_reply_error_and_cleanup_executed=True))
  m.read(B/"continuation-inputs/model-targeted-grad-saved-exception-v10.py",sha(_v10_text.encode()));m.read(_v10_path,sha(_v10_raw))
  candidate=_e_raw
  # END SAVED EXCEPTION COMPLETE SOURCE AND SUPPORT ADMISSION
  # BEGIN RETAINED1271 COMPLETE SOURCE AND ACTUAL SOURCE AUTHORITY
  _r_dir=RETAINED_SOURCE_DIR
  _r_raw=m.read(_r_dir/"aggregate.hepta",RETAINED_SOURCE_SHA)
  _r_parent=m.read(_r_dir/"complete-parent.hepta",ERROR_SOURCE_SHA)
  need(_r_parent==candidate==_e_raw,"entire actual caff1270 parent; no source or qualification substitution")
  _r_defs={z[1].decode():z[0]for z in re.finditer(rb"^fn (\w+)\(.*?^end\n",_r_raw,re.M|re.S)}
  _r_old_defs={z[1].decode():z[0]for z in re.finditer(rb"^fn (\w+)\(.*?^end\n",_r_parent,re.M|re.S)}
  _r_d_raw=m.read(_r_dir/"whole-source-derivation.json","2a1d3d0522e8835bd7fa384be7a03c68b9c65437fcf92b5ff743bbe0c7bec0d6");_r_d=json.loads(_r_d_raw)
  need(len(_r_defs)==1271 and len(_r_old_defs)==1270 and _r_d["source_sha256"]==RETAINED_SOURCE_SHA and _r_d["parent_sha256"]==ERROR_SOURCE_SHA,"exact full retained source identities")
  _r_changed={z["name"]for z in _r_d["changed_functions"]};_r_added={z["name"]for z in _r_d["added_functions"]}
  need(_r_changed=={"native_targeted_grad_cone","native_targeted_grad_execute"}and _r_added=={"native_targeted_grad_retained_apply"},"exact two changes and one real retained wrapper")
  need(set(_r_defs)==set(_r_old_defs)|_r_added and {n for n in _r_old_defs if _r_defs[n]!=_r_old_defs[n]}==_r_changed,"all 1268 original other functions unchanged")
  _r_suffix=b"".join(m.read(Path(z["path"]),z["sha256"])for z in sorted(_r_d["added_functions"],key=lambda z:z["name"]))
  need(_r_raw.endswith(_r_suffix)and _r_suffix==_r_defs["native_targeted_grad_retained_apply"],"entire actual new suffix")
  _r_inverse=_r_raw[:-len(_r_suffix)]
  for _r_entry in reversed(_r_d["changed_functions"]):
   _r_before=m.read(Path(_r_entry["before"]["path"]),_r_entry["before"]["sha256"]);_r_after=m.read(Path(_r_entry["after"]["path"]),_r_entry["after"]["sha256"])
   need(_r_before==_r_old_defs[_r_entry["name"]]and _r_after==_r_defs[_r_entry["name"]],"actual before and after complete bodies")
   _r_body_inverse=_r_after.decode()
   for _r_edit in reversed(_r_entry["edits"]):
    need(_r_body_inverse.count(_r_edit["after"])==_r_edit["count"],"whole retained body inverse occurrence");_r_body_inverse=_r_body_inverse.replace(_r_edit["after"],_r_edit["before"],_r_edit["count"])
   need(_r_body_inverse.encode()==_r_before and _r_inverse.count(_r_after)==1,"complete original retained body inverse")
   _r_inverse=_r_inverse.replace(_r_after,_r_before,1)
  need(_r_inverse==_r_parent and len(_r_d["unchanged"])==1268,"entire original caff1270 byte inverse")
  for _r_entry in _r_d["unchanged"]:
   need(len(_r_defs[_r_entry["name"]])==_r_entry["bytes"]and sha(_r_defs[_r_entry["name"]])==_r_entry["sha256"]and _r_defs[_r_entry["name"]]==_r_old_defs[_r_entry["name"]],"full unchanged body census")
  need(m.read(_r_dir/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")==_e_owners,"whole error commit owner support unchanged")
  need(m.read(_r_dir/"build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a")==m.read(_e_dir/"build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"),"whole original compiler and partition driver unchanged")
  need(m.read(_r_dir/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171")==m.read(_e_dir/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"),"whole original transaction and reply implementation unchanged")
  _r_build,_r_build_raw=module(_r_dir/"build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a","retained1271_exact_build_for_model")
  need(_r_build.parse_source(_r_raw)["definitions"]==_r_defs and _r_build.LIMITS["parameters"]==16,"actual original full parser")
  _r_support={};_r_sigs=_v8_provider.signatures(_r_defs,_r_support);need(_r_support==_v8_support,"actual full original support ABI")
  for _r_body in _r_defs.values():
   alpha.audit(_r_body,_r_sigs,True);need(max(len(z["parameters"])for z in alpha.parse(_r_body,_r_sigs)["blocks"])<=16,"actual full SSA and original16 parameter bound")
  m.read(_r_dir/"all-function-ssa.json","418c212f942f247963a3e2a96eadc09959374991dcffbf56bee615042a0825ff")
  _r_inputs=json.loads(m.read(_r_dir/"input-inventory.json","37c2acfc40247afc28f8f081078d1bed6e4de04db763ff7166e98c9fac320595"))
  for _r_path,_r_meta in _r_inputs.items():need(len(m.read(Path(_r_path),_r_meta["sha256"]))==_r_meta["bytes"],"whole retained source generation input")
  _r_manifest=json.loads(m.read(_r_dir/"partition/manifest.json","05611b49a48fb9b074119ea9a582200dbf448c9fb325788917e63808f1f093f4"))
  need(_r_manifest["runtime"]["sha256"]==RETAINED_SOURCE_SHA and len(_r_manifest["units"])==25,"exact original25 actual partition")
  need(m.read(_r_dir/"partition/runtime.hepta",RETAINED_SOURCE_SHA)==_r_raw,"whole physical partition source")
  for _r_unit in _r_manifest["units"]:m.read(_r_dir/"partition"/_r_unit["path"],_r_unit["sha256"])
  _,_,_r_partition_summary=_r_build.check_sources(_r_manifest,_r_dir/"partition",_r_build.read_file)
  _r_report=json.loads(m.read(_r_dir/"report.json","205a52ef5d622f64436cf8ac418c6b088000ef02b50c76a7d9d87501b44dd914"))
  need(_r_partition_summary==_r_report["partition_summary"]and _r_report["whole_parent_byte_inverse"]is True and _r_report["physical_units"]==25 and _r_report["compiler_executed"]is False,"source-only partition report matches full current bytes")
  _r_contract=json.loads(m.read(_r_dir/"retained-contract.json","5da61be1f49215b62544e02ef160e2f0e4807fc67d58d5ca64db2a747aff673c"))
  need(_r_contract["source_sha256"]==RETAINED_SOURCE_SHA and _r_contract["whole_reference_cases"]==250 and _r_contract["whole_reference_rounds"]==1000 and _r_contract["new_retained_cases"]==50 and _r_contract["new_retained_rounds"]==200 and _r_contract["public_leaf_gradients_unchanged"]is True and _r_contract["original_support_owners_and_step_impl_unchanged"]is True,"exact original retained scope contract")
  _r_authority=json.loads(m.read(_r_dir/"actual-authority-raw-v1.json","b395fbb66f3f3b060d0e6147027465e8421941c3cd125771bf65530f53d0eace"))
  def _r_actual(key):
   blocks=[z["text"]for z in _r_authority[key]["content"]if z["type"]=="text"];need(len(blocks)==1,"one whole original raw authority text");return json.loads(blocks[0])
  _r_terminal=_r_actual("status_raw_call_tool_result");_r_output=_r_actual("output_raw_call_tool_result")
  need(_r_terminal["job_id"]==_r_output["job_id"]=="1a2665a67ed-10ced-a35f"and _r_terminal["state"]=="succeeded"and _r_terminal["exit_code"]==0 and _r_terminal["output_complete"]is True and _r_terminal["output_durable"]is True and _r_terminal["terminal_publication_confirmed"]is True and _r_terminal["timed_out"]is False and _r_terminal["cancelled"]is False,"actual retained SOURCE terminal")
  for _r_stream in("stdout","stderr"):
   _r_item=_r_output[_r_stream];_r_bytes=bytes.fromhex(_r_item["bytes_hex"])
   need(_r_bytes==_r_item["text"].encode()and _r_item["offset"]==0 and _r_item["eof"]is True and _r_item["size"]==_r_item["next_offset"]==len(_r_bytes)and _r_terminal["log_bytes"][_r_stream]["seen"]==_r_terminal["log_bytes"][_r_stream]["stored"]==len(_r_bytes)and _r_terminal["log_errors"][_r_stream]is None and _r_terminal["log_truncated"][_r_stream]is False and _r_terminal["log_synced"][_r_stream]is True,"complete retained SOURCE logs")
  need(_r_output["stderr"]["text"]==""and json.loads(_r_output["stdout"]["text"])==_r_report,"actual full retained SOURCE emitted report")
  m.read(B/"continuation-inputs/model-targeted-grad-retained-intermediate-v11.py",sha(_v11_text.encode()));m.read(_v11_path,sha(_v11_raw))
  (O/"complete-retained1271-source-derivation.json").write_bytes(_r_d_raw)
  save(O/"retained-source-admission.json",dict(status="PASS_COMPLETE1271_SOURCE_PARSER_SSA_AND_PARENT_INVERSE_ONLY",source_sha256=RETAINED_SOURCE_SHA,parent_sha256=ERROR_SOURCE_SHA,functions=1271,changed_functions=sorted(_r_changed),added_functions=sorted(_r_added),unchanged_complete_functions=1268,physical_units=25,whole_caff1270_inverse=True,source_job="1a2665a67ed-10ced-a35f",old_model_or_native_qualification_transferred=False))
  candidate=_r_raw
  # END RETAINED1271 COMPLETE SOURCE AND ACTUAL SOURCE AUTHORITY
  # BEGIN RETAINTRUE1271 COMPLETE ONE-BODY SOURCE ADMISSION
  _t_dir=RETAINTRUE_SOURCE_DIR;_t_raw=m.read(_t_dir/"aggregate.hepta",RETAINTRUE_SOURCE_SHA)
  need(m.read(_t_dir/"complete-parent.hepta",RETAINED_SOURCE_SHA)==candidate,"complete original bb89 parent")
  _t_d_raw=m.read(_t_dir/"whole-source-derivation.json","5b61a9e9a686aa5540f2aac6dd05dd9a08f4a35b3567ef84e053fc145c9dedfe");_t_d=json.loads(_t_d_raw)
  _t_defs={z[1].decode():z[0]for z in re.finditer(rb"^fn (\w+)\(.*?^end\n",_t_raw,re.M|re.S)}
  need(len(_t_defs)==1271 and set(_t_defs)==set(_r_defs)and {n for n in _r_defs if _r_defs[n]!=_t_defs[n]}=={"native_targeted_grad_error_single_request"},"exact one full function change")
  need(_t_d["source_sha256"]==RETAINTRUE_SOURCE_SHA and _t_d["parent_sha256"]==RETAINED_SOURCE_SHA and _t_d["functions"]==1271 and _t_d["added_functions"]==[]and len(_t_d["changed_functions"])==1 and _t_d["unchanged_complete_functions"]==1270,"whole actual source derivation")
  _t_restored=_t_raw
  for _t_row in _t_d["changed_functions"]:
   _t_before=m.read(Path(_t_row["before"]["path"]),_t_row["before"]["sha256"]);_t_after=m.read(Path(_t_row["after"]["path"]),_t_row["after"]["sha256"])
   need(_t_before==_r_defs[_t_row["name"]]and _t_after==_t_defs[_t_row["name"]],"entire before and after bodies")
   _t_body_inverse=_t_after.decode()
   for _t_edit in reversed(_t_row["edits"]):
    need(_t_body_inverse.count(_t_edit["after"])==_t_edit["count"],"exact whole body inverse");_t_body_inverse=_t_body_inverse.replace(_t_edit["after"],_t_edit["before"],_t_edit["count"])
   need(_t_body_inverse.encode()==_t_before and _t_restored.count(_t_after)==1,"whole before body restored");_t_restored=_t_restored.replace(_t_after,_t_before,1)
  need(_t_restored==candidate and len(_t_d["unchanged"])==1270,"whole bb89 bytes restored")
  for _t_row in _t_d["unchanged"]:
   need(_t_defs[_t_row["name"]]==_r_defs[_t_row["name"]]and len(_t_defs[_t_row["name"]])==_t_row["bytes"]and sha(_t_defs[_t_row["name"]])==_t_row["sha256"],"every unchanged function complete")
  for _t_file,_t_pin in(("owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"),("build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"),("step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171")):
   need(m.read(_t_dir/_t_file,_t_pin)==m.read(_r_dir/_t_file,_t_pin),"original full support unchanged")
  _t_report=json.loads(m.read(_t_dir/"report.json","5e46cafca5c3114b055673ff725b332213f084130aa4883ac208402682f07859"))
  need(_t_report["source_sha256"]==RETAINTRUE_SOURCE_SHA and _t_report["whole_parent_byte_inverse"]is True and _t_report["physical_units"]==25 and _t_report["compiler_executed"]is False,"actual source-only report")
  _t_authority=json.loads(m.read(_t_dir/"actual-authority-raw-v1.json","8d2e8479dee2cf409c6134a64ca64a6b039bba03136a078c79b39315917c2120"))
  _t_terminal=json.loads(_t_authority["status"]["content"][0]["text"]);_t_output=json.loads(_t_authority["output"]["content"][0]["text"])
  need(_t_terminal["job_id"]==_t_output["job_id"]=="1a266bcbcdc-10ced-a8a8"and _t_terminal["state"]=="succeeded"and _t_terminal["exit_code"]==0 and _t_terminal["output_complete"]is True and _t_terminal["output_durable"]is True and _t_terminal["timed_out"]is False and _t_terminal["cancelled"]is False,"actual complete one-body SOURCE terminal")
  for _t_stream in("stdout","stderr"):
   _t_item=_t_output[_t_stream];_t_bytes=bytes.fromhex(_t_item["bytes_hex"]);need(_t_item["offset"]==0 and _t_item["eof"]is True and _t_item["size"]==_t_item["next_offset"]==len(_t_bytes)and _t_bytes==_t_item["text"].encode()and _t_terminal["log_bytes"][_t_stream]["seen"]==_t_terminal["log_bytes"][_t_stream]["stored"]==len(_t_bytes),"whole actual one-body SOURCE log")
  need(_t_output["stderr"]["text"]==""and json.loads(_t_output["stdout"]["text"])==_t_report,"whole actual SOURCE report")
  need(_r_build.parse_source(_t_raw)["definitions"]==_t_defs and _r_build.LIMITS["parameters"]==16,"all original parser constraints")
  _t_support={};_t_sigs=_v8_provider.signatures(_t_defs,_t_support);need(_t_support==_r_support,"whole original support ABI")
  for _t_body in _t_defs.values():alpha.audit(_t_body,_t_sigs,True);need(max(len(z["parameters"])for z in alpha.parse(_t_body,_t_sigs)["blocks"])<=16,"all original16 parameter constraints")
  m.read(_t_dir/"all-function-ssa.json","c6557786a35fbc92011ded9c8fdcd18af3f137af65e93cac90315236648b1a4f")
  _t_inputs=json.loads(m.read(_t_dir/"input-inventory.json","f92a1d9d6b22c98a6e6202bc39cd20e8cc82df06c79fa6af803cfabd28495d41"))
  for _t_path,_t_meta in _t_inputs.items():need(len(m.read(Path(_t_path),_t_meta["sha256"]))==_t_meta["bytes"],"whole new source input")
  _t_manifest=json.loads(m.read(_t_dir/"partition/manifest.json","4cd84bf6b14085ef4b43f8b37819ec0063816202507cd3d6ff98be82c3a24af0"))
  need(_t_manifest["runtime"]["sha256"]==RETAINTRUE_SOURCE_SHA and len(_t_manifest["units"])==25,"all25 original partitions")
  need(m.read(_t_dir/"partition/runtime.hepta",RETAINTRUE_SOURCE_SHA)==_t_raw,"whole physical runtime")
  for _t_unit in _t_manifest["units"]:m.read(_t_dir/"partition"/_t_unit["path"],_t_unit["sha256"])
  _,_,_t_summary=_r_build.check_sources(_t_manifest,_t_dir/"partition",_r_build.read_file);need(_t_summary==_t_report["partition_summary"],"actual complete partition")
  _t_contract=json.loads(m.read(_t_dir/"retained-retaintrue-contract.json","df8a61a0799533cce7e00d884839a174cbe7b3db6df445d8bfe7495c24199a2d"))
  need(_t_contract["retention_mode_domain"]==[0,1]and _t_contract["whole_original_cases"]==250 and _t_contract["whole_original_rounds"]==1000 and _t_contract["single96byte_request_only"]is True and _t_contract["actual_prefix_effect_flag_required"]is True and _t_contract["all_cleanup_and_state_header_guards_unchanged"]is True,"bounded real-effect commit contract")
  m.read(_t_dir/"actual-retention-release-gate-proof.json","00c49345d78bc6d03e362987443029e44e0bd10ed6c5fda73c2885a005f51010")
  m.read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-grad-retaintrue-v12.py"),sha(_v12_text.encode()));m.read(_v12_path,sha(_v12_raw));(O/"whole-retaintrue-source-derivation.json").write_bytes(_t_d_raw)
  save(O/"retaintrue-source-admission.json",dict(status="PASS_COMPLETE_ONE_FUNCTION_SOURCE_ADMISSION_ONLY",source_sha256=RETAINTRUE_SOURCE_SHA,parent_sha256=RETAINED_SOURCE_SHA,functions=1271,changed_functions=["native_targeted_grad_error_single_request"],unchanged_complete_functions=1270,whole_parent_inverse=True,physical_units=25,old_qualification_transferred=False))
  candidate=_t_raw
  # END RETAINTRUE1271 COMPLETE ONE-BODY SOURCE ADMISSION
  _math_admission,_math_admission_raw=module(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/admit-retaintrue-math1300-source-v1.py"),"d441018b5e3179889e8b95945077f8b76c804ad0cc2963e7267bdd602ebc6dcb","model250_independent1300_admission")
  need(candidate==m.read(RETAINTRUE_SOURCE_DIR/"aggregate.hepta",RETAINTRUE_SOURCE_SHA),"complete original893e admitted before source-only math extension")
  for _path,_raw in _new_inverse_inputs:need(m.read(_path,sha(_raw))==_raw,"whole new model inverse input")
  m.read(Path(__file__),sha(Path(__file__).read_bytes()));m.read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/admit-retaintrue-math1300-source-v1.py"),"d441018b5e3179889e8b95945077f8b76c804ad0cc2963e7267bdd602ebc6dcb")
  candidate,_math_proof=_math_admission.admit(m.read);need(sha(candidate)==MATH_SOURCE_SHA and _math_proof["functions"]==1300,"exact own candidate identity")
  save(O/"math1300-source-admission.json",_math_proof)
  bodies={z[1].decode():z[0]for z in re.finditer(rb"^fn (\w+)\(.*?^end\n",candidate,re.M|re.S)};need(len(bodies)==1300,"exact full candidate count")
  signatures=alpha.signature_table(bodies);audits=[]
  for name in ["command",*sorted(source["added"]),"unary","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets",*negative_added]:
   result=alpha.audit(bodies[name],signatures,True);parsed=alpha.parse(bodies[name],signatures)
   need(max(len(b["parameters"])for b in parsed["blocks"])<=16,"original block parameter limit")
   audits.append(result)
  save(O/"complete-new-function-SSA-and-ABI.json",dict(status="PASS_COMPLETE_FUNCTION_SOURCE_AUDIT_ONLY",source_sha256=MATH_SOURCE_SHA,functions=1300,audits=audits,whole_program_parser_not_executed_due_preserved_parent_draft_separator_issue=False,whole_program_parser_executed_for_exact_source=True))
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
  _domain_old=[];_domain_new=[];_domain_converted=[]
  for _domain_row in reference:
   _domain_spec=_domain_row["specification"];_domain_graph=_domain_spec["graph"];_domain_role=_domain_spec["role"];_domain_index=_domain_spec["index"];_domain_rounds=len(_domain_row["rounds"])
   need(_domain_rounds==4,"all four original rounds per case")
   _domain_was=(_domain_graph=="intermediate"or(_domain_graph=="ancestor-and-intermediate"and _domain_role!="duplicate-target")or _domain_role=="retained-intermediate")
   _domain_now=_domain_role=="retained-intermediate"
   if _domain_was:_domain_old.append(_domain_index)
   if _domain_now:_domain_new.append(_domain_index)
   if _domain_was and not _domain_now:_domain_converted.append(_domain_index)
   need(not(_domain_now and not _domain_was),"no previously qualified request is reclassified unsupported")
  need(len(_domain_old)*4==340 and len(_domain_new)*4==200 and len(_domain_converted)*4==140,"exact original bounded-domain difference")
  save(O/"explicit-intermediate-domain-difference.json",dict(original_reference_sha256=sha(refraw),original_cases=250,original_rounds=1000,previous_unsupported_indexes=_domain_old,remaining_retained_unsupported_indexes=_domain_new,new_intermediate_execution_indexes=_domain_converted,new_intermediate_rounds=140,all_original_reference_rows_and_comparison_predicates_unchanged=True,new_status_credit_requires_actual_full_entry_comparison=True))
  transcript=m.transcript();before=m.owner(transcript[17][0],"before");template=transcript[17][1]
  class Session:
   def __init__(self,label):
    self.d=O/label;self.d.mkdir();self.e=m.make_engine(candidate,before,template,self.d,1300);self.handles=collections.Counter();self.frames=[];self.captures=0;self.protected_nodes=[];self.protection_checks=0
   def run(self,n,*a):return self.e["run"](n,list(a),None)
   def node(self,h):
    n=self.run("public_node",1,h);need(n>0,"actual public Tensor handle");return n
   def w(self,n,at):return self.run("getw",1,self.run("dptr",1,n)+at)
   def frame(self,label,words,payload=b"",expected=None):
    nonlocal active,stage
    active=self.e;stage=self.d.name+"/"+label;req=packet(words,payload);regions=self.protected_regions()if words[0]==142 else[];pre=bytes(self.e["buffers"][1]);boundary_result=boundary.attempt(self.e,req);response=boundary_result["response"];direct_response=boundary_result["direct_response"];trial=boundary_result["trial_owner"];status=m.status(response)
    stem="%04d-%s"%(len(self.frames),label)
    for suffix,data in (("request.bin",req),("response.bin",response),("direct-entry-response.bin",direct_response),("before-owner.bin",pre),("trial-owner.bin",trial),("committed-owner.bin",bytes(self.e["buffers"][1]))):
     if "owner" in suffix:
      packed=lzma.compress(data,preset=1);need(lzma.decompress(packed)==data,"complete Owner compression roundtrip");(self.d/(stem+"."+suffix+".xz")).write_bytes(packed)
     else:(self.d/(stem+"."+suffix)).write_bytes(data)
    checks=[dict(label=n,offset=a,bytes=len(raw),before_sha256=sha(raw),trial_sha256=sha(trial[a:a+len(raw)]),equal=trial[a:a+len(raw)]==raw)for n,a,raw in regions]
    if checks:
     save(self.d/(stem+".public-gradient-protection.json"),dict(checked_before_any_modeled_rollback=True,regions=checks));self.protection_checks+=len(checks)
     need(all(z["equal"]for z in checks),"public gradient bindings, full descriptors, Storage, Version and data unchanged in actual HIA trial before any modeled rollback")
    if expected is not None:need(status==expected,"exact HIA response status "+stage+" actual "+str(status)+" expected "+str(expected))
    if status and not boundary_result["semantic_error_committed"]:need(bytes(self.e["buffers"][1])==pre,"whole ordinary error rollback")
    if boundary_result["semantic_error_committed"]:need(status in(6,10)and boundary_result["state_header_before_commit"]==0,"actual Saved-error commit requires clean state")
    save(self.d/(stem+".actual-boundary.json"),{k:v for k,v in boundary_result.items()if k not in("response","direct_response","trial_owner","committed_owner")})
    self.frames.append(dict(label=label,status=status,request_sha256=sha(req),response_sha256=sha(response),before_owner_sha256=sha(pre),trial_owner_sha256=sha(trial),committed_model_owner_sha256=sha(self.e["buffers"][1]),semantic_error_committed=boundary_result["semantic_error_committed"],semantic_status=boundary_result["semantic_status"],state_header_before_commit=boundary_result["state_header_before_commit"],direct_response_sha256=sha(direct_response),OS_transaction_rollback_not_claimed=True))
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

  converted_retained=[r["specification"]["index"]for r in reference if r["specification"]["role"]=="retained-intermediate"]
  need(len(converted_retained)==50 and converted_retained==_domain_new,"all exact original200 retained rounds enter actual reference comparison")
  save(O/"explicit-retained-domain-difference.json",dict(original_reference_sha256=sha(refraw),original_cases=250,original_rounds=1000,previous_retained_unsupported_indexes=converted_retained,converted_retained_rounds=200,remaining_unsupported_indexes=[],all_original_reference_rows_unchanged=True,original_other800_rounds_and_all_old_result_word_layout_alias_exception_predicates_preserved=True,retained_public_gradient_comparisons_added_from_original_reference=True))
  selected=reference
  need(len(selected)==250,"all original cases retained without filtering")
  failed=[];all_events=[]
  def compare_grad(s,state,wanted,label):
   actual=None if state is None else state["tensor"]
   target=None if wanted is None else{k:wanted[k]for k in actual}if actual is not None else wanted
   if actual!=target:save(s.d/(label+"-gradient-difference.json"),dict(actual=actual,expected=target,entire_original_reference=wanted,complete_actual_state=state))
   need(actual==target,"retained/public gradient full logical words and observed metadata "+s.d.name+"/"+label)
   if state is not None:need(state["present"]==int(wanted is not None)and bool(state["binding"])==(wanted is not None),"actual gradient binding presence")
   s.captures+=1
  def grad_identity(state):
   return None if state is None or not state["binding"]else(state["binding"],state["generation"])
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
    unsupported=False # all original250 requests now enter their fixed reference semantics
    stage=s.d.name+"/original-initial-observations"
    for h,key in((x,"input"),(w,"weight"),(seed,"seed"),(y,"output")):s.equal(h,row[key],"initial-"+key)
    save(s.d/"complete-original-reference.json",row);held=None;s.protected_nodes=[s.node(x),s.node(w)]+([s.node(a)]if a is not None and role!="retained-intermediate"else[])
    for i,expected in enumerate(row["rounds"]):
     before_grads=[s.grad_state(x),s.grad_state(w)];input_before=s.cap(x);seed_before=s.cap(seed)
     intermediate_grad_before=s.grad_state(a)if a is not None else None
     before_observed=[*before_grads,intermediate_grad_before if role=="retained-intermediate"else None]
     for j,(got,wanted)in enumerate(zip(before_observed,expected["public_gradients_before"])):compare_grad(s,got,wanted,"round-%d-before-%d"%(i+1,j))
     status=7 if unsupported else(0 if expected["status"]=="success"else(6 if "modified by an inplace operation"in expected["exception"]else 10))
     response=s.frame("targeted-round-%d"%(i+1),(142,y,seed,targets[0],targets[1]if len(targets)==2 else 0,len(targets),int(expected["retain_graph"]),0),expected=status)
     need([s.grad_state(x),s.grad_state(w)]==before_grads,"entire preexisting public gradient descriptor/binding/content unchanged")
     intermediate_grad_after=s.grad_state(a)if a is not None else None
     if role!="retained-intermediate":
      need(intermediate_grad_after==intermediate_grad_before,"entire nonretained intermediate public gradient binding/descriptor/content unchanged")
     after_observed=[s.grad_state(x),s.grad_state(w),intermediate_grad_after if role=="retained-intermediate"else None]
     for j,(got,wanted)in enumerate(zip(after_observed,expected["public_gradients_after"])):compare_grad(s,got,wanted,"round-%d-after-%d"%(i+1,j))
     observed_gradient_identity=[grad_identity(u)==grad_identity(v)for u,v in zip(before_observed,after_observed)]
     need(observed_gradient_identity==expected["public_gradient_identity_preserved"],"actual retained and leaf public gradient object identities equal full original reference")
     need(s.cap(x)==input_before and s.cap(seed)==seed_before,"input and seed words/metadata unchanged")
     event=dict(round=i+1,actual_status=status,original_reference_status=expected["status"],explicit_out_of_domain=unsupported,public_gradients_before=before_observed,public_gradients_after=after_observed,public_gradient_identity_preserved=observed_gradient_identity)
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
  report=dict(status="COMPLETED_FULL_ORIGINAL_CENSUS_WITH_FAILURES"if failed else"PASS_FULL_BOUNDED_MODEL_CENSUS_ONLY",failures=failed,all_original_cases_classified=True,source_sha256=MATH_SOURCE_SHA,functions=1300,mathematical_case171_historical_parent_failure_preserved=True,mathematical_qualification_claimed=False,independent_owners_sha256=sha(_e_owners),semantic_error_commits=sum(int(f["semantic_error_committed"])for case in done for f in json.loads((O/case["case"]/"report.json").read_text())["frames"]),original_reference_cases=250,selected_original_cases=len(selected),selected_case_indexes=[r["specification"]["index"]for r in selected],cases=done,native_executed=False,compiler_executed=False,Torch_executed=False,OS_transaction_rollback_not_claimed=True,not_all_original_reference_fields_observed=["is_view","base_is_none","is_leaf","storage_bytes","physical_hex"],all_direct_metadata_words_and_aliases_compared=True,complete_inputs=m.watched,seconds=time.monotonic()-started)
  events=[event for row in all_events for event in row["events"]]
  classification=dict(original_reference_cases=250,original_reference_rounds=1000,actual_recorded_rounds=len(events),successful_results_compared_with_original_reference=sum(e["actual_status"]==0 and not e["explicit_out_of_domain"]for e in events),matching_original_failure_phase=sum(e["actual_status"]!=0 and not e["explicit_out_of_domain"]and e["original_reference_status"]!="success"for e in events),explicit_unsupported_rejections_not_reference_equivalence=sum(e["explicit_out_of_domain"]for e in events),cases_stopped_at_a_failure=len(failed),all_original_reference_unchanged=True)
  report["round_classification"]=classification
  save(O/"report.json",report);print(json.dumps(dict(status=report["status"],cases=len(done),failures=len(failed),round_classification=classification,report_sha256=sha((O/"report.json").read_bytes()))),flush=True)
 except BaseException:
  if active is not None:(O/"failure-owner.bin").write_bytes(active["buffers"][1]);save(O/"failure-engine.json",m.engine_record(active))
  save(O/"failure.json",dict(status="FAIL_PURE_HIA_MODEL_ONLY",stage=stage,completed=done,traceback=traceback.format_exc(),native_executed=False));raise
if __name__=="__main__":main()
