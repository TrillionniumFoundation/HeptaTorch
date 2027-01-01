#!/usr/bin/env python3
"""Admit an exact, separately identified native typed projection of the original 27+close unit.
No HIA model, compiler, linker or application is executed by this source gate.
"""
import json,re
UNIT={"bytes":39821,"sha256":"d3936dbb0d3327f66e9f1c5a7246e9e3e9e7625afa82aa303de3d6752efc4bdc"}
RELATION={"bytes":100938,"sha256":"00e6728e87e465ea297c67bb132ca92bb721d26d55e7a7771c841dd0bb4315e2"}
UNIT_FILE="NATIVE_TYPED_UNIT.hepta"
RELATION_FILE="COMPLETE_NATIVE_TYPED_COMPOSITION.json"
OLD_ENTRY={"bytes":5152,"sha256":"77fe14bbbafc9f4cdc3eb13eed29853c0d9a7d3fa858cdd24558ff393315cfad"}
OLD_UNIT={"bytes":39452,"sha256":"617bf2ac8f2777d5493130a8ebbf37684b86826c2147eab5dbf87c280eab0e4f"}
OLD_RELATION={"bytes":85747,"sha256":"fba1b36906a8237fa4400d76eb92afbafc17a5c66e5dff7b8df55233e49265d3"}
VM={"bytes":27185,"sha256":"7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045"}
PROVENANCE={"native-typed-provenance/Hepta_generate_hia_selfhost.py":{"bytes":86483,"sha256":"3c31aebb1114987142c14742cd10ee3efb6967fb25b74c7d1fdb5620947466a0"},"native-typed-provenance/Hepta_hia_selfhost_signed.py":{"bytes":3642,"sha256":"eb3140aed200e975f613b68b9e4d386dd3a8343596439dfa747646e93c40b555"},"native-typed-provenance/Hepta_hia_selfhost_names.py":{"bytes":45863,"sha256":"09f5f8c2f2ef8220622be4daf9d921a8ca8d6264bb7e3de62e4dc5697a96efb7"},"native-typed-provenance/HeptaTorch_capacity_adapt.py":{"bytes":15968,"sha256":"5d9d0494198bc4159d81b714f0571045333fc8ac000e33fddd69bab146a3f6f3"},"native-typed-provenance/HeptaTorch_owned_module_adapt.py":{"bytes":13438,"sha256":"100f30829aec80caf1b333c67e936a259ae96eb08010e4c04c80012025b0aa12"},"native-typed-provenance/HeptaTorch_owned_module_additions.txt":{"bytes":5030,"sha256":"2672ff04f50027c7310f9e7eb976aedbfb7db4d8d60d2d01d2b3c7e0436d4485"},"native-typed-provenance/HeptaTorch_stack_budget_adapt.py":{"bytes":19026,"sha256":"34dd29a5304383d32f3626cbb058321689f3c263053c848000277ee6f7c480e4"}}
EDITS=[{"function":"typemeta_default_project_store_word_v1","kind":"explicit_original_u8_truncation","before":"  tm_byte_value:u8 = int.cast(tm_byte_shifted)\n","after":"  tm_byte_value:u8 = int.cast(tm_byte_shifted) {\"mode\":\"wrap\"}\n","semantics":"The original fixed VM masks the u8 result with 255. The fixed native wrap mode emits the same unsigned mask. Checked mode would introduce a trap for values above 255 and is refused by this projection."},{"function":"typemeta_default_project_store_word_v1","kind":"same64_store_address_and_unused_unit","before":"  tm_byte_written:unit = buffer.store(tm_byte_s,tm_byte_offset,tm_byte_value)\n","after":"  tm_byte_native_offset:usize = int.cast(tm_byte_offset) {\"mode\":\"wrap\"}\n  _ = buffer.store(tm_byte_s,tm_byte_native_offset,tm_byte_value)\n","semantics":"tm_byte_offset is already an unsigned 64 bit wrapping-add result. usize and u64 have the same 64 bit width in the pinned x86_64 compiler; this wrap cast preserves every address, including out-of-bounds values. The original named unit result has no use. The store, memory interval and bounds failure remain at the same ordered memory operation."},{"function":"typemeta_default_project_set_state_v1","kind":"native_len_then_same64_original_value","before":"  bytes:u64 = buffer.len(s)\n","after":"  bytes_native:usize = buffer.len(s)\n  bytes:u64 = int.cast(bytes_native) {\"mode\":\"wrap\"}\n","semantics":"Read the same descriptor length through its required usize type, then preserve the full unsigned 64 bit length in the original SSA value; all comparisons and original rejection branches remain unchanged."},{"function":"typemeta_scalar_project_pair_state_v1","kind":"native_len_then_same64_original_value","before":"  tm_state_bytes:u64 = buffer.len(state)\n","after":"  tm_state_native_bytes:usize = buffer.len(state)\n  tm_state_bytes:u64 = int.cast(tm_state_native_bytes) {\"mode\":\"wrap\"}\n","semantics":"The same full descriptor length is retained as u64. No memory access or branch is moved, removed or added."},{"function":"typemeta_diag_run_v1","kind":"native_len_then_same64_original_value","before":"  output_bytes:u64 = buffer.len(o)\n","after":"  output_native_bytes:usize = buffer.len(o)\n  output_bytes:u64 = int.cast(output_native_bytes) {\"mode\":\"wrap\"}\n","semantics":"The output capacity and refusal condition are unchanged for every unsigned 64 bit descriptor length."},{"function":"typemeta_diag_run_v1","kind":"native_len_then_same64_original_value","before":"  input_bytes:u64 = buffer.len(is)\n","after":"  input_native_bytes:usize = buffer.len(is)\n  input_bytes:u64 = int.cast(input_native_bytes) {\"mode\":\"wrap\"}\n","semantics":"The exact 96 byte input-length comparison receives the original unsigned 64 bit value; the existing malformed-input result and first memory access order are preserved."}]

def fixed_inputs():
 return {UNIT_FILE:UNIT,RELATION_FILE:RELATION,"ADMIT_NATIVE_ENTRY_CLOSURE.py":OLD_ENTRY,"NATIVE_UNIT_WITH_ORIGINAL_CLOSE.hepta":OLD_UNIT,"COMPLETE_NATIVE_CLOSE_COMPOSITION.json":OLD_RELATION,**PROVENANCE}
def typed_buffer_predicates(C,definitions):
 rows=[]
 for name,body in definitions.items():
  text=body.decode();types={}
  for var,typ in re.findall(r'\b([A-Za-z_][A-Za-z_0-9]*):([A-Za-z][A-Za-z_0-9]*)',text):
   C.need(var not in types or types[var]==typ,"same full-function declared type")
   types[var]=typ
  for line in text.splitlines():
   if" = int.cast("in line:
    m=re.fullmatch(r'  (\w+):(\w+) = int.cast\((\w+)\) (\{.*\})',line)
    C.need(m is not None and json.loads(m[4])=={"mode":"wrap"},"every exact actual cast has native wrap mode")
    C.need(m[2]in("u8","u32","u64","usize")and types[m[3]]in("u8","u32","u64","usize"),"this unit's unsigned integer casts")
    rows.append(dict(function=name,line=line,check="explicit wrap and unsigned source/result"))
   elif" = buffer.len("in line:
    m=re.fullmatch(r'  (\w+):usize = buffer.len\((\w+)\)',line)
    C.need(m is not None and types[m[2]]in("readbuf","mutbuf","buffer"),"native whole descriptor length is usize")
    rows.append(dict(function=name,line=line,check="descriptor and usize result"))
   elif" = buffer.load("in line:
    m=re.fullmatch(r'  (\w+):u8 = buffer.load\((\w+),(\w+)\)',line)
    C.need(m is not None and types[m[2]]in("readbuf","mutbuf")and types[m[3]]=="usize","native byte load index and result")
    rows.append(dict(function=name,line=line,check="borrowed buffer usize offset u8 result"))
   elif" = buffer.store("in line:
    m=re.fullmatch(r'  _ = buffer.store\((\w+),(\w+),(\w+)\)',line)
    C.need(m is not None and[types[m[i]]for i in(1,2,3)]==["mutbuf","usize","u8"],"native byte store has same-width index and no named unit result")
    rows.append(dict(function=name,line=line,check="mutbuf usize u8 no result"))
 C.need(len(rows)==18,"all eleven casts four lengths two loads and one store")
 return rows
def admit(C,root,inputs):
 watched={name:C.read(root/name,w)for name,w in fixed_inputs().items()}
 old_control=C.module(watched["ADMIT_NATIVE_ENTRY_CLOSURE.py"],root/"ADMIT_NATIVE_ENTRY_CLOSURE.py","typed_projection_original_close_admission")
 original,old_report,names=old_control.admit(C,root,inputs)
 C.need(C.pin(original)==OLD_UNIT and original==watched["NATIVE_UNIT_WITH_ORIGINAL_CLOSE.hepta"],"whole original actual rejected native28")
 candidate=watched[UNIT_FILE];relation=C.parse(watched[RELATION_FILE]);current=original;edits=[]
 for e in EDITS:
  before=e["before"].encode();after=e["after"].encode();C.need(current.count(before)==1,"one exact whole native type edit")
  at=current.index(before);start=current.rfind(b"\nfn ",0,at)+1
  C.need(current[start:].startswith(("fn "+e["function"]+"(").encode()),"exact original function scope")
  edits.append(dict(e,offset_before_this_edit=at,before_span=C.pin(before),after_span=C.pin(after)));current=current[:at]+after+current[at+len(before):]
 C.need(current==candidate,"all six exact edits reproduce complete candidate")
 for e in reversed(EDITS):
  before=e["before"].encode();after=e["after"].encode();C.need(current.count(after)==1,"one exact inverse site");current=current.replace(after,before,1)
 C.need(current==original,"whole actual rejected input reverse")
 C.need(relation["schema"]=="heptatorch.private28.native-typed-source-composition.v1"and relation["original"]==dict(**C.pin(original),whole_utf8=original.decode())and relation["candidate"]==dict(**UNIT,whole_utf8=candidate.decode())and relation["edits"]==edits,"all whole frozen composition endpoints and six exact edits")
 parent=root/"parent-component"
 B=C.module(inputs["parent-component/ORIGINAL_BUILDER.py"],parent/"ORIGINAL_BUILDER.py","typed_projection_original_builder")
 DU=C.module(inputs["parent-component/ORIGINAL_DECLARATIONS.py"],parent/"ORIGINAL_DECLARATIONS.py","typed_projection_original_declarations")
 CFG=C.module(inputs["parent-component/ORIGINAL_CFG.py"],parent/"ORIGINAL_CFG.py","typed_projection_original_CFG")
 SSA=C.module(inputs["parent-component/ORIGINAL_SSA.py"],parent/"ORIGINAL_SSA.py","typed_projection_original_SSA")
 before=B.parse_source(original,unit=True);after=B.parse_source(candidate,unit=True)
 C.need(B.LIMITS==C.LIMITS==relation["original14_limits"],"all original fourteen limits unchanged")
 C.need(tuple(before[k]for k in("functions","blocks","instructions"))==(28,119,551)and tuple(after[k]for k in("functions","blocks","instructions"))==(28,119,556)and before["instructions"]+before["blocks"]==670 and after["instructions"]+after["blocks"]==675,"complete original population and exactly five added casts")
 C.need(before["exports"]==after["exports"]and before["imports"]==after["imports"]=={}and before["signatures"]==after["signatures"]and set(after["definitions"])==names,"all function ABI exports and exact closure unchanged")
 C.need(before["definitions"]["close"]==after["definitions"]["close"]and before["definitions"]["step"]==after["definitions"]["step"],"whole original Owner cleanup and entry body remain unchanged")
 C.need(len(re.findall(rb"\btm_byte_written\b",before["definitions"]["typemeta_default_project_store_word_v1"]))==1,"original named unit result has no use")
 C.need(re.findall(rb'"function":"(\w+)"',original)==re.findall(rb'"function":"(\w+)"',candidate),"all ordered calls unchanged")
 rows=[];function_relations=[];changed=[]
 for name,body in after["definitions"].items():
  old=before["definitions"][name];d=DU.inspect_function(body);g=CFG.inspect(body);s=SSA.highest_slot(body)
  C.need(d["status"]=="PASS_UNIQUE_DECLARATIONS"and not g["unreachable"]and s<=2047,"original complete declaration CFG SSA checks")
  C.need(re.findall(rb"^block .*$",old,re.M)==re.findall(rb"^block .*$",body,re.M)and re.findall(rb"^  (?:branch |jump |ret\().*$",old,re.M)==re.findall(rb"^  (?:branch |jump |ret\().*$",body,re.M),"every block signature and terminator unchanged")
  equal=old==body
  if not equal:changed.append(name)
  function_relations.append(dict(name=name,before=C.pin(old),after=C.pin(body),whole_body_identical=equal,all_signatures_effects_block_parameters_and_terminators_unchanged=True))
  rows.append(dict(name=name,whole_body=C.pin(body),declarations=d,CFG=CFG.summary(g),highest_slot=s))
 C.need(set(changed)=={e["function"]for e in EDITS}and len(changed)==4 and function_relations==relation["all28_function_relations"],"entire28 function relation and exact four affected native bodies")
 typed=typed_buffer_predicates(C,after["definitions"])
 vm=inputs["parent-component/ORIGINAL_VM.py"];C.need(C.pin(vm)==VM and b"elif op=='int.cast':v=int(a[0])&(255 if typ=='u8'else MASK)"in vm and b"elif op=='buffer.len':v=len(a[0])"in vm and b"b,i,value=a;good=0<=i<len(b)"in vm,"whole original actual VM defines truncation full lengths and exact byte bounds")
 generator=watched["native-typed-provenance/Hepta_generate_hia_selfhost.py"]
 for exact in(b'expect(s, w, @mode@)',b'if n != 1 or at < 6 or at > 8 or t != 2:',b'if (at != 6 and at != 7) or bt != 2:',b'if n != 3 or t != 0 or at != 7 or variable(w, get(w, ARGS + 16)) != 4:',b'"u64": 1, "usize": 2',b'if t == 4:\n        emit(o, w, 72)\n        emit(o, w, 37)\n        emit4(o, w, 255)'):C.need(generator.count(exact)==1,"entire fixed original native type/cast predicate")
 signed=watched["native-typed-provenance/Hepta_hia_selfhost_signed.py"];C.need(b"width = 64"in signed and b"if t == 3 or t == 13:\n        width = 32"in signed,"u64 usize share original unsigned64 width")
 C.need({name:C.read(root/name,w)for name,w in fixed_inputs().items()}==watched,"every old/new/provenance input remains whole and unchanged")
 report=dict(schema="heptatorch.private28.exact-native-typed-projection-source.v1",status="PASS_COMPLETE_NATIVE28_TYPED_SOURCE_PROJECTION",original_semantic27_model_still_required=True,original_rejected_unit=OLD_UNIT,native_unit=UNIT,complete_relation=RELATION,complete_original_close_admission=old_report,complete_fixed_extra_inputs=fixed_inputs(),source_counts={k:after[k]for k in("functions","blocks","instructions")},source_count_conventions=dict(instructions="original builder assignment count",terminators=after["blocks"],instructions_including_terminators=after["instructions"]+after["blocks"]),original14_limits=C.LIMITS,complete28_source_rows=rows,complete_typed_buffer_and_cast_predicates=typed,complete_source_forward_inverse=True,same_unsigned64_addresses_lengths_and_bounds=True,old_u8_truncation_explicit_wrap=True,original_unobserved_unit_discard_only=True,original_Owner_close_and_entry_unchanged=True,original_semantic27_source_untouched=True,candidate_model_executed=False,dynamic_first_original_refusal_identified=False,original_exit2_preserved=True,native_compiler_executed=False,native_linker_executed=False,native_application_executed=False,Core_or_full_SOURCE_or_runtime_qualified=False)
 return candidate,report,names
