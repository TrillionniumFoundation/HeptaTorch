"""Retain all source-defined original pure-type/Owner controls around the new API."""
from common import need,packet,default,mode
from families import LABELS,anchors,simple,mutate
def old_type_records(F,d,M,functions):
 for index,record in enumerate(d['records']):
  command=d['commands'][index];op=command[0]
  if op not in(61100,61101):continue
  if command[1]!=1 or any(command[4:]):value,error=0,7;steps=0;calls={}
  else:
   name='scalartype3294_can_cast'if op==61100 else'scalartype3294_promote_types';vm=M.VM(functions);value=vm.run(name,command[2:4]);error=7 if value>=256 else 0;steps=vm.steps;calls=dict(vm.calls);need(not vm.events,'complete original puretype value closure has no memory effects')
  need(record=={'opcode':op,'error':error,'value':value,'payload':''},'whole original61100/61101 result/error from unchanged full source')
  F.proof.add('original-puretype-source-record',{'family':F.family,'request':d['commands'],'index':index,'value':value,'error':error,'source_instructions':steps,'source_calls':calls})
def old_pure_row(F,row,kind,command,label,M,oldfunctions,newfunctions,protocol=None):
 need(row['label']==label and row['words']==command,'whole old source command/label');d=F.claim(row['frame'],kind)
 need(d['request']==packet([command])and row['status']==d['status']and row['header_record_count']==d['count']and row['records']==[simple(r)for r in d['records']],'old report paired to complete actual raw request/records');F.pure(d)
 need(row['family']==mode(d['before'][3])==mode(d['after'][3])and row['complete_Owner_bytes_unchanged']is True and row['Owner_mapping_unchanged']==(d['before'][0]==d['after'][0]),'whole old pure Owner metadata')
 if command[0]in(61102,61103,61104):F.new_commands(d,M,newfunctions,True)
 else:old_type_records(F,d,M,oldfunctions)
 if protocol is not None:
  need(d['status']==protocol['status'],'source-defined original boundary status')
  if'records'in protocol:need(protocol['records']==0 and d['records']==[],'source-defined entire no-record refusal')
  else:need(len(d['records'])==1 and d['records'][0]=={'opcode':command[0],'error':protocol['error'],'value':protocol['value'],'payload':''}and protocol['payload_bytes']==0,'complete source-defined explicit diagnostic/success')
 return d
def original_pure_controls(F,report,plan,M,oldfunctions,newfunctions):
 need(report['insertion_labels']==LABELS and len(report['pure_observations'])==36 and len(report['protocol_boundaries'])==39 and len(report['frame_boundaries'])==4 and len(report['foreign_preflight'])==2 and len(report['mixed_frames'])==5,'whole original36/39/4/2/5 control populations')
 at=0
 for label in LABELS:
  for index,(op,a,b)in enumerate(plan['interleaved_semantics']):
   row=report['pure_observations'][at];at+=1;d=old_pure_row(F,row,'old-pure',[op,1,a,b,0,0,0,0],label+'-pure-%02d'%index,M,oldfunctions,newfunctions)
   need(mode(d['before'][3])==(0 if label==LABELS[0]else F.family),'actual original selected insertion context')
 for row,spec in zip(report['protocol_boundaries'],plan['protocol_boundaries']):old_pure_row(F,row,'old-protocol',[int(x)for x in spec['words']],LABELS[1]+'-'+spec['id'],M,oldfunctions,newfunctions,spec['declared_protocol'])
 for row,spec in zip(report['frame_boundaries'],plan['frame_boundaries']):
  need(row['label']==spec['id'],'whole original frame-boundary identity');d=F.claim(row['frame'],'old-framing');need(d['request']==mutate([61100,1,6,6,0,0,0,0],spec['mutation'])and d['status']==row['status']==spec['expected_status']==100 and row['records']==d['records']==[]and d['count']==0 and d['before']==d['after'],'whole original framing refusal');need(row['family']==mode(d['after'][3])==F.family and row['complete_Owner_bytes_unchanged']is True,'original malformed Owner context')
 anchor,base=anchors(F);foreign=220 if F.family==217 else 217
 for reverse,row in enumerate(report['foreign_preflight']):
  commands=[[foreign,1,2,base,0,0,0,0],[61100,1,6,6,0,0,0,0]]if reverse else[[61100,1,6,6,0,0,0,0],[foreign,1,2,base,0,0,0,0]];need(row['label']=='pure-foreign-order-'+str(reverse),'original foreign order label');d=F.claim(row['frame'],'old-foreign');need(d['request']==packet(commands)and d['status']==row['status']==7 and not d['records']and d['count']==0 and d['before']==d['after']and row['complete_Owner_rollback']is True and row['family']==F.family,'whole original pure/foreign preflight refusal')
 rows=report['mixed_frames'];at=0
 def mixed(label,commands):
  nonlocal at
  row=rows[at];at+=1;need(row['label']==label and row['family']==F.family,'whole original mixed identity');d=F.claim(row['frame'],'old-mixed');need(d['request']==packet(commands)and d['status']==row['status'],'exact original mixed whole request/status');old_type_records(F,d,M,oldfunctions);return row,d
 for label in LABELS[1:]:
  frame,original=anchor[label];a,b=original['commands'];ra,rb=original['records'];row,d=mixed(label+'-same-frame-success',[[61100,1,6,6,0,0,0,0],a,[61101,1,6,7,0,0,0,0],b,[61101,1,6,7,0,0,0,0]])
  need(d['status']==0 and d['count']==5 and len(d['records'])==5 and d['records'][1]==ra and d['records'][3]==rb and row['type_inputs']==[[61100,6,6],[61101,6,7],[61101,6,7]]and row['type_records']==[simple(d['records'][i])for i in(0,2,4)]and row['original_read_records']==[simple(ra),simple(rb)]and row['complete_Owner_bytes_unchanged']is True,'entire original two read payloads and old type records');F.pure(d)
  row,d=mixed(label+'-same-frame-refusal',[[61100,1,6,6,0,0,0,0],a,[61101,1,47,6,0,0,0,0],b]);need(d['status']==7 and d['count']==row['header_record_count']==2 and len(d['records'])==3 and d['records'][1]==ra and row['type_inputs']==[[61100,6,6],[61101,47,6]]and row['type_records']==[simple(d['records'][i])for i in(0,2)]and row['original_read_records']==[simple(ra)]and row['unexecuted_commands']==1 and row['complete_Owner_rollback']is True and d['before']==d['after'],'whole original retained read prefix/Undefined terminal/aborted tail')
  if label==LABELS[1]:
   row,d=mixed('gradient-clear-prefix-rollback',[[F.family,1,3,base,0,0,0,0],[61101,1,47,6,0,0,0,0],[F.family,1,2,base,0,0,0,0]])
   need(d['status']==7 and d['count']==row['header_record_count']==1 and len(d['records'])==2 and d['records'][0]=={'opcode':F.family,'error':0,'value':1,'payload':''}and row['mutation_record']==simple(d['records'][0])and row['type_inputs']==[[61101,47,6]]and row['type_records']==[simple(d['records'][1])]and row['unexecuted_commands']==1 and row['complete_Owner_rollback']is True and d['before']==d['after'],'whole original gradient clear rollback and old Undefined diagnostic')
  F.post_ends[label]=max(F.post_ends.get(label,frame),rows[at-1]['frame'])
 need(at==5,'all five original mixed controls exhausted')
