
def fresh_image_stack(read,q,image,maximum_path,required):
 """Re-execute the actual fixed linker's complete HIA header emitter in its original model."""
 need(type(maximum_path)is int and type(required)is int and 0<=maximum_path<=8384512 and required==maximum_path+4096 and required<=8388608,'unchanged exact current stack proof and original upper bounds')
 rounded=(required+4095)&~4095
 need(required<=rounded<=8388608 and rounded%4096==0,'overflow-safe proved stack page rounding under the original8MiB cap')
 need(type(image)is bytes and 4096<=len(image)<=16777216,'entire current image under the original16MiB cap')
 need({k:q[k]for k in FRESH_STARTUP_FROZEN}==FRESH_STARTUP_FROZEN,'complete fixed original source model and actual linker sources')
 originals={k:read(q[k])for k in FRESH_STARTUP_FROZEN}
 need(all(pin(b)==ident(q[k])for k,b in originals.items()),'whole current header proof inputs')
 S=module('_actual_page_stack_linker_source_derivation',originals['header_source_derivation'],q['header_source_derivation']['path'])
 M=module('_original_complete_page_stack_source_model',originals['header_model'],q['header_model']['path'])
 current,source_relation=S.derive(originals['header_parent_source'])
 need(current==originals['header_candidate_source']and pin(current)==ident(EXPECTED_FILES['CANDIDATE_SOURCE.hepta']),'entire source of the actual9bfa linker independently reconstructed')
 need(pin(originals['header_parent_source'])==ident(EXPECTED_FILES['PARENT_SOURCE.hepta'])and pin(originals['header_source_derivation'])==ident(EXPECTED_FILES['page_stack_source.py']),'same complete53-output actual linker authority sources')
 functions={name:M.parse(body)for name,body in S.functions(current).items()};typed=M.validate(functions)
 need(len(functions)==len(typed)==44,'all44 complete HIA functions and typed CFG/callee ABI')
 relocations=[];targets={}
 for role,offset in(('step',875),('close',1357)):
  need(image[offset-1]==0xe8,'actual original direct-call opcode')
  delta=struct.unpack_from('<i',image,offset)[0];target=offset+4+delta
  need(4096<=target and target+4<=len(image)and image[target:target+4]==b'\x55\x48\x89\xe5','current direct-call target inside complete compiled image')
  targets[role]=target
  relocations.append(dict(role=role,offset=offset,bytes_hex=image[offset:offset+4].hex(),signed_rel32=delta,target_file_offset=target,target_prologue_hex=image[target:target+4].hex()))
 status,prefix,trace=M.header(functions,maximum_path,len(image),targets['step'],targets['close'])
 need(type(status)is int and status==0 and len(prefix)==4096 and prefix==image[:4096],'entire current4096-byte startup equals execution of the complete actual HIA emitter')
 M.check_layout(prefix,maximum_path)
 need(image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',image,16)==(2,62)and struct.unpack_from('<Q',image,372)[0]==required,'current ELF target and exact embedded proved stack')
 immediates={248:rounded+8192,305:rounded+8192,317:rounded,353:rounded+4096}
 need(all(struct.unpack_from('<I',image,at)[0]==value for at,value in immediates.items()),'exact four current page-rounded stack immediates')
 need((rounded+8192)-(rounded+4096)==4096 and (rounded+4096)-rounded==4096 and (rounded+4096)%16==0,'both4096-byte guard pages and original16-byte stack alignment')
 for k,b in originals.items():need(read(q[k])==b,'whole source model and linker input unchanged after verification')
 return dict(schema='r54.logical-not.complete-current-image-startup-stack.v1',current_native=pin(image),maximum_path_bytes=maximum_path,required_stack_bytes=required,reserved_usable_bytes=rounded,guard_bytes_each=4096,stack_mapping_bytes=rounded+8192,stack_top_offset=rounded+4096,maximum_stack_bytes=8388608,maximum_image_bytes=16777216,complete_original_model=q['header_model'],complete_actual_linker_sources={k:q[k]for k in FRESH_STARTUP_FROZEN if k!='header_model'},source_relation=pin(enc(source_relation)),all44_typed_SSA_CFG=typed,complete_header=pin(prefix),complete_header_hex=prefix.hex(),complete_header_execution=trace,current_callsite_relocations=relocations,current_immediates=[dict(offset=at,value=value)for at,value in sorted(immediates.items())],whole_actual_HIA_header_executed=True,all_original_error_guard_cleanup_bytes_checked=True,old_image_equality_required=False,old_object_equality_required=False,actual_callee_identity_claimed=False,complete64_machine_replay_required=True,application_executed=False,resource_test_qualification=None)
