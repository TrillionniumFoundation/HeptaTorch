"""Bind source-emitted capacity to the fixed original image and four-buffer ABI."""
import json,re,struct
import source_emitter as emitter
import wrapper_flow
need=emitter.need
identity=emitter.identity
PINS={
 'entropy':dict(bytes=307121,sha256='7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34'),
 'owners_source':dict(bytes=20509,sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'),
 'build':dict(bytes=49657,sha256='54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e'),
 'owners_object':dict(bytes=37264,sha256='f3a5a9704f2cb50f95a9c1abf174dfe34b6954bf63de96a53fc330d7bf2c4727'),
 'native_prefix':dict(bytes=4096,sha256='eb266b6b156ba60f761f2c59d005958def64a8d240ed8d2161ed978a43caf064'),
 'native_owner_text':dict(bytes=27058,sha256='3da97eb62189e992b4a1ab631c9928a20c41971841766397575a8b5b3fa049f5'),
 'whole_native':dict(bytes=13352960,sha256='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057')}

def unique_json(raw):
 def collect(rows):
  out={}
  for k,v in rows:need(k not in out,'duplicate original JSON key');out[k]=v
  return out
 return json.loads(raw,object_pairs_hook=collect)

def owner_object(raw):
 need(identity(raw)==PINS['owners_object'],'whole original compiled owner object')
 need(raw[:7]==b'\x7fELF\x02\x01\x01' and struct.unpack_from('<HHI',raw,16)==(1,62,1),'original x86-64 relocatable object')
 off=struct.unpack_from('<Q',raw,40)[0];entry_size,count,name_index=struct.unpack_from('<HHH',raw,58)
 need(entry_size==64 and count==9 and off+entry_size*count==len(raw) and name_index<count,'complete section table')
 sections=[struct.unpack_from('<IIQQQQIIQQ',raw,off+i*entry_size) for i in range(count)]
 for row in sections:need(row[4]+row[5]<=len(raw),'complete object section bounds')
 names=raw[sections[name_index][4]:sections[name_index][4]+sections[name_index][5]]
 def name(table,start):
  need(0<=start<len(table),'string-table offset');end=table.find(b'\0',start);need(end>=start,'complete terminated object name');return table[start:end].decode('ascii')
 byname={name(names,row[0]):(i,row) for i,row in enumerate(sections)}
 need(set(byname)=={'','.text','.symtab','.strtab','.shstrtab','.note.GNU-stack','.rela.text','.hia.interface','.hia.stack'},'all original sections accounted for')
 ti,t=byname['.text'];si,s=byname['.symtab'];ri,r=byname['.rela.text'];string_section=sections[s[6]];strings=raw[string_section[4]:string_section[4]+string_section[5]]
 need(t[1]==1 and t[2]==6 and s[1]==2 and s[9]==24 and s[5]%24==0 and r[1]==4 and r[9]==24 and r[5]%24==0 and r[6]==si and r[7]==ti,'complete symbol and relocation table types')
 symbols=[]
 for i in range(s[5]//24):
  n,info,other,section,value,size=struct.unpack_from('<IBBHQQ',raw,s[4]+24*i);symbols.append(dict(name=name(strings,n),info=info,visibility=other,section=section,value=value,size=size))
 exports={v['name']:v for v in symbols if v['info']==18 and v['section']==ti};need(set(exports)=={'step','close'},'exact two exported owner definitions')
 for v in exports.values():need(v['value']+v['size']<=t[5],'complete exported function in text')
 relocations=[];covered=set()
 for i in range(r[5]//24):
  offset,info,addend=struct.unpack_from('<QQq',raw,r[4]+i*24);kind=info&0xffffffff;index=info>>32
  need(kind in (2,4) and index<len(symbols) and offset+4<=t[5] and not covered.intersection(range(offset,offset+4)),'complete non-overlapping relative relocation')
  covered.update(range(offset,offset+4));relocations.append(dict(offset=offset,type=kind,symbol=symbols[index],addend=addend))
 need(len(relocations)==34 and len(covered)==136,'complete fixed relocation population')
 return raw[t[4]:t[4]+t[5]],exports,relocations,covered

def prove(entropy,owners_source,build,owners_object,native_prefix,native_owner_text):
 need(__debug__,'assertion-enabled fixed-image capacity proof')
 values=locals().copy()
 for k in ('entropy','owners_source','build','owners_object','native_prefix','native_owner_text'):need(identity(values[k])==PINS[k],'complete fixed input identity: '+k)
 receipt=unique_json(build)
 need(receipt['status']=='PASS_NATIVE_BUILD_ONLY' and receipt['native_sha256']==PINS['whole_native']['sha256'] and receipt['native_bytes']==PINS['whole_native']['bytes'] and receipt['linker_sha256']=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68','exact actual cold build, never the historical entropy-bootstrap tool')
 unit=receipt['units'][-1];need(unit['name']=='owners' and unit['object_bytes']==len(owners_object) and unit['object_sha256']==PINS['owners_object']['sha256'] and unit['source_sha256']==PINS['owners_source']['sha256'],'original build binds both complete owner source and object')
 need(native_prefix[:7]==b'\x7fELF\x02\x01\x01' and struct.unpack_from('<HHI',native_prefix,16)==(2,62,1) and struct.unpack_from('<Q',native_prefix,24)[0]==0x4000b0,'original executable entry')
 need(native_prefix[874]==0xe8 and native_prefix[1356]==0xe8,'both original wrapper call opcodes')
 step=879+struct.unpack_from('<i',native_prefix,875)[0];close=1361+struct.unpack_from('<i',native_prefix,1357)[0]
 workspace={64:receipt['native_bytes'],88:step,96:close,104:receipt['stack']['maximum_path_bytes']}
 emitted,emission=emitter.emit(entropy,workspace);need(emitted==native_prefix[:1485],'complete source emission equals actual wrapper bytes')
 need(struct.unpack_from('<Q',emitted,372)[0]==receipt['stack']['required_stack_bytes']==receipt['stack']['maximum_path_bytes']+4096,'independent original build stack operand')
 flow=wrapper_flow.prove_capacity_flow(emitted)
 text,exports,relocations,covered=owner_object(owners_object);text_base=step-exports['step']['value']
 need(text_base==close-exports['close']['value']==13324560 and len(text)==len(native_owner_text)==27058,'step and close independently resolve the same original owner text placement')
 differences=[i for i,(a,b) in enumerate(zip(text,native_owner_text)) if a!=b]
 need(set(differences)<=covered,'every non-relocation owner code byte matches the fixed object')
 for row in relocations:row['actual_relocated_bytes']=native_owner_text[row['offset']:row['offset']+4].hex()
 signature=re.search(rb'^fn step\(([^\n]*)\) -> \(buffer,u32\) effects\(alloc,read,write,trap\) entry\(b0\)\n',owners_source,re.M)
 need(signature is not None and signature[1]==b's0:readbuf,o0:mutbuf,st0:buffer,e0:readbuf','complete original four-buffer step declaration')
 start=exports['step']['value'];prologue=native_owner_text[start:start+134]
 need(not covered.intersection(range(start,start+134)) and prologue==text[start:start+134],'entire ABI prologue has no unresolved relocation')
 need(prologue[:7]==bytes.fromhex('554889e54881ec') and prologue[11:22]==bytes.fromhex('488b04244889b5f8ffffff'),'fixed actual entry and return-record preservation')
 frame_bytes=struct.unpack_from('<I',prologue,7)[0];need(80<=frame_bytes<=receipt['stack']['maximum_path_bytes'],'bounded original frame')
 lanes=[]
 for i in range(8):
  row=prologue[22+i*14:22+(i+1)*14];need(row[:3]==bytes.fromhex('488b87') and row[7:10]==bytes.fromhex('488985'),'complete concrete argument load/store pair')
  argument_offset=struct.unpack_from('<I',row,3)[0];stack_offset=struct.unpack_from('<i',row,10)[0]
  need(argument_offset==8*i and -frame_bytes<=stack_offset<=-8,'ordered descriptor lanes and bounded local storage');lanes.append(dict(argument_offset=argument_offset,stack_offset=stack_offset,bytes=row.hex()))
 need(len({r['stack_offset'] for r in lanes})==8 and lanes[3]['argument_offset']==24,'all eight descriptor lanes are distinct')
 need(flow['argument_record_base_offset']+lanes[3]['argument_offset']==flow['output_length_slot_offset'],'caller output length is the callee output length lane')
 return dict(schema='heptatorch.generator131.original-fixed-image-source-output-capacity.v1',status='PASS_FIXED_SOURCE_INVOCATION_CAPACITY_ONLY',source_inputs={k:PINS[k] for k in values},whole_native_identity=PINS['whole_native'],native_range_binding_required=True,source_emission=emission,source_emitted_prefix=identity(emitted),source_emission_scope='Four complete original source functions; the whole original source pin is retained. This is not a new qualification of the full entropy linker or its cold build.',relocation_operand_scope='Both target offsets come from the fixed actual prefix and jointly match the two original exported symbols; image size and stack operand independently come from original build.json.',wrapper_flow=flow,owners_object=dict(identity=PINS['owners_object'],source_identity=PINS['owners_source'],native_text_offset=text_base,native_text_identity=PINS['native_owner_text'],all_non_relocation_code_bytes_equal=True,non_relocation_bytes=len(text)-len(covered),declared_relocation_bytes=len(covered),actually_different_bytes=len(differences),relocations=relocations,external_relocations_not_newly_qualified=True,exports=exports),step_abi=dict(original_source_signature=signature[0].decode(),actual_prologue_bytes=prologue.hex(),frame_bytes=frame_bytes,argument_lanes=lanes,output_parameter_index=1,output_length_lane=3),derived_invocation_capacity=flow['output_capacity'],capacity_is_from_original_source_and_fixed_actual_code=True,request_response_or_owner_after_used=False,historical_allocation_outcomes_supplied=False,historical_reached_entry_asserted=False,classification_pending=True,whole35_qualified=False,full_pytorch_rewrite_complete=False)

def negative_controls(inputs):
 results=[]
 def reject(label,fn):
  try:fn()
  except (ValueError,AssertionError) as exc:results.append(dict(control=label,rejected=True,error_type=type(exc).__name__,message=str(exc)));return
  raise AssertionError('negative capacity control accepted: '+label)
 for key in ('entropy','owners_source','build','owners_object','native_prefix','native_owner_text'):
  altered=dict(inputs);altered[key]=altered[key]+b'\n';reject('complete '+key+' extra byte',lambda altered=altered:prove(**altered))
 prefix=inputs['native_prefix'][:1485]
 altered=bytearray(prefix);struct.pack_into('<i',altered,0x245,0x357-(0x243+6));reject('direct branch bypasses output length write',lambda:wrapper_flow.prove_capacity_flow(bytes(altered)))
 altered_slot=bytearray(prefix);altered_slot[0x35b]=0x68;reject('argument record points to wrong descriptor lane',lambda:wrapper_flow.prove_capacity_flow(bytes(altered_slot)))
 altered_op=bytearray(prefix);altered_op[0x2fc]=0x90;reject('unknown wrapper instruction is refused',lambda:wrapper_flow.prove_capacity_flow(bytes(altered_op)))
 m=emitter.Memory(8,'negative');reject('unknown emitter source byte is refused',lambda:m.load(0));reject('emitter store bounds',lambda:m.store(8,0))
 reject('source interpreter instruction budget',lambda:emitter.Emitter(inputs['entropy'],budget=1).run('f6',[emitter.Memory(1485,'output'),emitter.Memory(112,'workspace')]))
 return results
