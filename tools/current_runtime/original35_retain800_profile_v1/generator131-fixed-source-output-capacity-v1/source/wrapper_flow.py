"""Decode the closed instruction vocabulary of the source-emitted x86-64 wrapper.

Only structural control flow and the straight-line descriptor preparation block
are interpreted. Application and kernel execution are not emulated or inferred.
"""
import struct
from source_emitter import need

# Fixed opcode/ModRM/SIB prefixes. Displacements and immediates occupy the stated
# remaining bytes. None of these forms is an indirect control transfer.
NORMAL_FORMS=(
 ('48833c24',5),('31ff',2),('be',5),('ba',5),('41ba',6),('49c7c0',7),('4531c9',3),('b8',5),('483d',6),('4989c4',3),
 ('4989a424',8),('31d2',2),('49898424',8),('49c78424',12),('488db8',7),('4885c0',3),('498b8424',8),('488da0',7),
 ('49896424',5),('48b8',10),('49c74424',9),('bf',5),('498d7424',5),('4d89e5',3),('41be',6),('85c0',2),('4983fe',4),
 ('49390424',4),('4d8b7424',5),('4981fe',7),('4d8dac24',8),('498d8424',8),('31c0',2),('49837c24',6),('49398424',8),
 ('4983bc24',9),('4c89ef',3),('4c89f6',3),('4883f8',4),('4c39f0',3),('4901c5',3),('4929c6',3),('49894424',5),
 ('498b4424',5),('498b5424',5),('49899424',8),('498d7c24',5),('498db424',8),('4154',2),('4883ec',4),('4883c4',4),
 ('415c',2),('498b9424',8),('49895424',5),('418b8424',8),('418b4424',5),('83f8',3),('3d',5),('4d8d6c24',5),
 ('4d85f6',3),('4c89ee',3),('4c89f2',3),('498b6424',5),('458b5424',5),('498ba424',8),('498bbc24',8),('498bb424',8),
 ('4c89e7',3),('4489d7',3))

def decode(prefix):
 need(len(prefix)>=1485,'complete emitted wrapper bytes');pos=176;rows=[]
 while pos<1485:
  kind='normal';target=None
  if prefix[pos:pos+1] in (b'\xe8',b'\xe9'):
   size=5;kind='call' if prefix[pos]==0xe8 else 'jump';target=pos+size+struct.unpack_from('<i',prefix,pos+1)[0]
  elif prefix[pos:pos+1]==b'\x0f' and 0x80<=prefix[pos+1]<=0x8f:
   size=6;kind='conditional';target=pos+size+struct.unpack_from('<i',prefix,pos+2)[0]
  elif prefix[pos:pos+2]==b'\x0f\x05':size=2;kind='syscall'
  elif prefix[pos:pos+2]==b'\x0f\x0b':size=2;kind='trap'
  elif prefix[pos:pos+1]==b'\xc3':size=1;kind='return'
  else:
   matched=[size for form,size in NORMAL_FORMS if prefix.startswith(bytes.fromhex(form),pos)]
   need(len(matched)==1,'unrecognized or ambiguous complete wrapper instruction at '+hex(pos));size=matched[0]
  need(pos+size<=1485,'wrapper instruction overrun');rows.append(dict(offset=pos,bytes=prefix[pos:pos+size].hex(),size=size,kind=kind,target=target));pos+=size
 need(pos==1485,'complete instruction byte coverage');return rows

def prove_capacity_flow(prefix):
 rows=decode(prefix);byoff={r['offset']:r for r in rows};nodes=set(byoff);returns={r['offset']+r['size'] for r in rows if r['kind']=='call'};edges={}
 for row in rows:
  off=row['offset'];following=off+row['size'];kind=row['kind'];target=row['target']
  if kind=='trap':dest=[]
  elif kind=='return':dest=sorted(returns)
  elif kind=='jump':need(target in nodes,'declared direct wrapper jump');dest=[target]
  elif kind=='conditional':need(target in nodes,'declared direct wrapper conditional');dest=[following,target]
  elif kind=='call':dest=[following]+([target] if target in nodes else [])
  else:dest=[following]
  need(all(x in nodes for x in dest),'complete wrapper control target');edges[off]=set(dest)
 def reachable_without(removed):
  seen=set();pending=[176]
  while pending:
   n=pending.pop()
   if n==removed or n in seen:continue
   seen.add(n);pending.extend(edges[n]-seen)
  return seen
 target=0x36a;need(byoff[target]['kind']=='call','source wrapper application call')
 need(target in reachable_without(None),'application call is structurally reachable')
 for gate in (0x2d8,0x2fc,0x357):need(target not in reachable_without(gate),'descriptor setup must dominate the application call: '+hex(gate))
 need(all(byoff[p]['kind']=='normal' for p in nodes if 0x2d8<=p<target),'no hidden transfer within descriptor preparation')

 # Execute all instructions in the complete descriptor preparation block. Base
 # addresses and old owner fields are symbolic; no unknown value becomes Boolean.
 registers={};memory={};trace=[];pc=0x2d8
 def oldmem(off):return memory.get(off,('original_memory',off))
 while pc<target:
  row=byoff[pc];raw=bytes.fromhex(row['bytes']);action=None
  if raw.startswith(bytes.fromhex('498d8424')):
   registers['rax']=('mapping_base',struct.unpack_from('<i',raw,4)[0]);action='lea rax from fixed mapping base'
  elif raw.startswith(bytes.fromhex('49894424')):
   memory[raw[4]]=registers['rax'];action='store rax to fixed mapping slot'
  elif raw.startswith(bytes.fromhex('498b4424')):
   registers['rax']=oldmem(raw[4]);action='load prior mapping slot into rax'
  elif raw.startswith(bytes.fromhex('498b5424')):
   registers['rdx']=oldmem(raw[4]);action='load prior mapping slot into rdx'
  elif raw.startswith(bytes.fromhex('49c74424')):
   memory[raw[4]]=struct.unpack_from('<i',raw,5)[0]%(1<<64);action='store sign-extended immediate to mapping slot'
  elif raw.startswith(bytes.fromhex('49898424')):
   memory[struct.unpack_from('<i',raw,4)[0]]=registers['rax'];action='store rax to mapping slot with full displacement'
  elif raw.startswith(bytes.fromhex('49899424')):
   memory[struct.unpack_from('<i',raw,4)[0]]=registers['rdx'];action='store rdx to mapping slot with full displacement'
  elif raw==bytes.fromhex('31c0'):
   registers['rax']=0;action='zero eax and its containing rax'
  elif raw.startswith(bytes.fromhex('49c78424')):
   memory[struct.unpack_from('<i',raw,4)[0]]=struct.unpack_from('<i',raw,8)[0]%(1<<64);action='store sign-extended immediate with full displacement'
  elif raw.startswith(bytes.fromhex('498d7c24')):
   registers['rdi']=('mapping_base',raw[4]);action='form argument-record address'
  elif raw.startswith(bytes.fromhex('498db424')):
   registers['rsi']=('mapping_base',struct.unpack_from('<i',raw,4)[0]);action='form return-record address'
  elif raw==bytes.fromhex('4154'):action='save mapping base on native stack'
  elif raw==bytes.fromhex('4883ec08'):action='reserve eight native stack bytes'
  else:raise ValueError('unsupported full descriptor preparation instruction at '+hex(pc))
  trace.append(dict(offset=pc,bytes=raw.hex(),action=action));pc+=row['size']
 need(pc==target and registers.get('rdi')==('mapping_base',0x60),'complete argument descriptor base')
 argbase=registers['rdi'][1];output_pointer=memory.get(argbase+16);capacity=memory.get(argbase+24)
 need(output_pointer==('mapping_base',0x101000) and type(capacity) is int and capacity==1048576,'source-derived output pointer and length')
 need(output_pointer[1]+capacity==0x201000,'output range fits the wrapper mapping exactly')
 return dict(schema='heptatorch.generator131.original-wrapper-capacity-flow.v1',entry_offset=176,complete_instruction_count=len(rows),complete_instruction_bytes=1485-176,decoded_instructions=rows,control_flow_edges={str(k):sorted(v) for k,v in edges.items()},conservative_return_edges='Every wrapper ret may return to every declared call continuation; no application output is used.',descriptor_setup_dominators=[0x2d8,0x2fc,0x357],application_call_offset=target,application_call_target_offset=byoff[target]['target'],complete_descriptor_preparation=trace,argument_record_base_offset=argbase,output_pointer_offset=output_pointer[1],output_length_slot_offset=argbase+24,output_capacity=capacity,statement='Every invocation at the fixed wrapper application call receives this output descriptor. No historical invocation or allocation outcome is asserted.')
