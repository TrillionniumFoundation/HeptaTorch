"""Exact original and added live-family population bindings."""
import struct
from common import need,pin,packet,default,mode,ungzip
LABELS=['unselected-enable-leaf','first-gradient-data','modern-view-read']
NEW_COMMANDS=[[61102,1,4,1,0,4,0,0],[61103,1,7,0,0,0,0,0],[61104,1,0,0,0,0,0,0]]
MUTATIONS=['magic_first_byte','declared_size_plus8','frame_padding_one','count_two_for_one']
def mutate(command,mutation):
 raw=bytearray(packet([command]))
 if mutation=='magic_first_byte':raw[0]^=1
 elif mutation=='declared_size_plus8':struct.pack_into('<Q',raw,16,len(raw)+8)
 elif mutation=='frame_padding_one':struct.pack_into('<Q',raw,24,1)
 elif mutation=='count_two_for_one':struct.pack_into('<Q',raw,8,2)
 else:raise ValueError('one original full frame mutation')
 return bytes(raw)
def simple(record):return {'opcode':record['opcode'],'error':record['error'],'value':record['value'],'payload_hex':record['payload']}
def original_calls(F,report,complete=True):
 rows=F.cap.json(F.prefix+'calls.json');found={};cursor=1
 for row in rows:
  need(row['label']not in found and row['status']==row['expected_status']and row['status']in(0,7),'distinct original call label/status')
  matches=[i for i in range(cursor,len(F.trace)+1)if F.trace[i-1]['request']['sha256']==row['request_sha256']and F.trace[i-1]['response']['sha256']==row['response_sha256']]
  need(matches,'actual whole original call request and response');frame=matches[0];d=F.claim(frame,'original-fixture');need(d['status']==row['status'],'actual original status');cursor=frame+1;found[row['label']]=frame
  if row['status']:need(d['before']==d['after']and not d['records'],'entire original no-record Owner refusal')
  F.proof.add('original-fixture-call',{'family':F.family,'actual_frame':frame,**row})
 F.original_calls=found;F.post_ends={}
 if complete:
  original=report['original'];need(sum(r['status']==7 for r in rows)==25 and original['exact_owner_refusals']==25 and original['committed_mode_checks']==len(rows),'all25 actual original Owner refusals and mode observations')
  expected={'status':'PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION_CASE','committed_backwards':2,'modern_view_positive_controls':1,'complete_reclamations':2,'balanced_public_reference_pairs':2 if F.family==217 else 0,'neutral_no_binding_checks':6,'neutral_allocation_prefix_checks':3,'successful_compound_selection_frames':1,'failed_first_family_does_not_lock':True,'mixed_frames_checked_in_both_orders':True,'retained_public_gradient_checked':True,'no_pending_selector_committed':True,'mode_preserved_after_complete_tensor_reclamation':True}
  need(all(original[k]==v for k,v in expected.items())and(original['name'],original['dtype'],original['rank'],original['family'],original['frames'])==(F.name,5,5,F.family,len(F.trace)),'entire original full fixture declared populations')
 return found
def new_preludes(F,insertion,M,functions):
 need(insertion['insertion_labels']==LABELS and len(insertion['preludes'])==len(insertion['new_unknown_boundaries'])==3,'all three original insertion sites and new unknown refusals')
 for label,row,unknown in zip(LABELS,insertion['preludes'],insertion['new_unknown_boundaries']):
  need(row['label']=='prelude-'+label and row['before_default']==row['after_default']==6,'independent whole prelude label/default');d=F.observed(row,'new-prelude',[[61104,1,0,0,0,0,0,0],[61102,1,4,1,0,4,0,0]])
  need(mode(d['before'][3])==(0 if label==LABELS[0]else F.family)and d['status']==0 and [r['value']for r in d['records']]==[6,11],'actual original insertion family and complete prelude results');F.pure(d);F.new_commands(d,M,functions,True)
  need(unknown['label']=='new-unknown-opcode-61105-'+label and unknown['frame']==row['frame']+1,'separate actual first unregistered command immediately after prelude');u=F.observed(unknown,'new-unknown',[[61105,1,6,6,0,0,0,0]])
  need(u['status']==4 and u['count']==0 and not u['records']and u['before']==u['after'],'full original unknown-command refusal and unchanged Owner')
 pop=insertion['original_complete_population'];first=min(r['frame']for k in('matrix','settings','default_mutation_rollbacks','protocol_refusals')for r in pop[k]);need(first==insertion['preludes'][1]['frame']+2,'entire population belongs to actual selected live insertion')
def anchors(F):
 result={}
 for label in LABELS[1:]:
  frame=F.original_calls[label];d=F.decoded[frame];need(d['status']==0 and len(d['commands'])==len(d['records'])==2 and default(d['before'][3])==default(d['after'][3])==6,'complete actual original two-read fixture');F.pure(d);result[label]=(frame,d)
 base=F.decoded[F.original_calls['unselected-create-base']]['records'][0]['value'];need(base>0,'original actual neutral base handle');return result,base
def new_mixed(F,insertion,M,functions):
 anchor,base=anchors(F);rows=insertion['mixed_frames'];need(len(rows)==146,'all146 added mixed frames');at=0
 def take(kind,label,commands,anchor_frame=None,target=None):
  nonlocal at
  row=rows[at];at+=1;need(row['kind']==kind and row['label']==label,'whole ordered mixed kind/label');d=F.observed(row,'new-mixed',commands);F.new_commands(d,M,functions,True)
  if anchor_frame is not None:need(row['anchor_frame']==anchor_frame,'same actual original full read anchor')
  if target is not None:need(row['target']==target and row['unexecuted_commands']==1,'exact mixed transient default and aborted-tail count')
  return row,d
 for label in LABELS[1:]:
  frame,original=anchor[label];a,b=original['commands'];ra,rb=original['records'];commands=[[61104,1,0,0,0,0,0,0],[61102,1,4,1,0,4,0,0],a,[61103,1,7,0,0,0,0,0],[61102,1,0,0,0,1,0,0],b,[61103,1,6,0,0,0,0,0],[61104,1,0,0,0,0,0,0]]
  row,d=take('same-frame-success',label+'-scalar-same-frame-success',commands,frame);need(d['status']==0 and d['count']==8 and d['records'][2]==ra and d['records'][5]==rb and row['original_read_records']==[{k:r[k]for k in('opcode','value','payload')}for r in(ra,rb)],'entire old read metadata and payload inside same success frame');F.pure(d)
  for target in range(48):
   row,d=take('read-prefix-rollback',label+'-scalar-read-prefix-rollback-default%d'%target,[[61103,1,target,0,0,0,0,0],a,[61102,1,8,0,0,4,0,0],b],frame,target)
   need(d['status']==7 and d['count']==2 and len(d['records'])==3 and d['records'][1]==ra and row['original_read_record']=={k:ra[k]for k in('opcode','value','payload')}and d['before']==d['after'],'whole original read prefix retained and second read unexecuted')
   if label==LABELS[1]:
    row,d=take('gradient-clear-default-prefix-rollback','gradient-clear-default-prefix-rollback-%d'%target,[[F.family,1,3,base,0,0,0,0],[61103,1,target,0,0,0,0,0],[61102,1,8,0,0,4,0,0],[F.family,1,2,base,0,0,0,0]],target=target)
    need(d['status']==7 and d['count']==2 and len(d['records'])==3 and d['records'][0]=={'opcode':F.family,'error':0,'value':1,'payload':''}and d['before']==d['after'],'whole actual gradient-clear/default prefix acknowledgement and rollback')
  F.post_ends[label]=max(F.post_ends.get(label,frame),rows[at-1]['frame'])
 need(at==146,'all ordered mixed cases consumed')
def base_at_anchor(F,label):
 need(label in LABELS[1:],'one source-defined selected fixture insertion')
 allocation='unselected-create-base'if label==LABELS[1]else'selected-empty-session-reused-create-base';created=F.original_calls[allocation];anchor=F.original_calls[label];d=F.decoded[created]
 need(created<anchor and d['status']==0 and d['count']==1 and len(d['commands'])==len(d['records'])==1,'whole successful actual base allocation before this original insertion')
 record=d['records'][0];need(record['error']==0 and record['value']>0 and record['payload']=='','actual complete original base allocation response')
 F.proof.add('actual-base-at-original-insertion',{'family':F.family,'label':label,'allocation_label':allocation,'allocation_frame':created,'anchor_frame':anchor,'base_handle':record['value'],'whole_original_allocation_request':pin(d['request']),'whole_original_allocation_response':pin(d['response'])})
 return record['value']
def new_foreign_framing(F,insertion):
 _,base=anchors(F);foreign=220 if F.family==217 else 217;rows=insertion['foreign_preflight'];boundaries=insertion['frame_boundaries'];need(len(rows)==12 and len(boundaries)==24,'entire new foreign/framing populations');at=0;bt=0
 for label in LABELS[1:]:
  base=base_at_anchor(F,label)
  for command in NEW_COMMANDS:
   for reverse in(False,True):
    other=[foreign,1,2,base,0,0,0,0];commands=[other,command]if reverse else[command,other];row=rows[at];at+=1
    need(row['label']==label+'-foreign-%d-order%d'%(command[0],int(reverse))and(row['new_opcode'],row['foreign_family'],row['reverse'])==(command[0],foreign,reverse),'complete foreign-family order/label/source command');d=F.observed(row,'new-foreign',commands);need(d['status']==7 and d['count']==0 and not d['records']and d['before']==d['after'],'foreign family refused before any default/Scalar prefix executes')
  for op in(61102,61103,61104):
   command=[op,1,4,1,0,4,0,0]if op==61102 else[op,1,0,0,0,0,0,0]
   for mutation in MUTATIONS:
    row=boundaries[bt];bt+=1;need(row['label']==label+'-scalar-frame-%d-%s'%(op,mutation)and row['opcode']==op and row['unmutated_command']==command and row['mutation']==mutation,'entire new framing witness identity');d=F.claim(row['frame'],'new-framing')
    need(d['request']==mutate(command,mutation)and d['status']==row['status']==100 and row['records']==d['records']==[]and d['count']==0 and d['before']==d['after'],'exact malformed byte transformation and whole actual pre-dispatch refusal')
    need(row['before_default']==default(d['before'][3])and row['after_default']==default(d['after'][3])and row['committed_family']==mode(d['after'][3])==F.family,'whole malformed frame Owner context')
  F.post_ends[label]=max(F.post_ends[label],boundaries[bt-1]['frame'])
