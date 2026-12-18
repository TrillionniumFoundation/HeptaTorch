#!/usr/bin/env python3
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent;P=ROOT/'package';B=P/'basis-core3670'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
records=[]
for name in ('build.py','resource_build.py'):
 raw=(B/name).read_bytes();text=raw.decode();changes=[]
 def edit(before,after,count=None):
  global text
  actual=text.count(before)
  if count is None:count=actual
  assert actual==count and count>0 and before!=after,(name,before,actual,count)
  changes.append(dict(before=before,after=after,count=count));text=text.replace(before,after)
 edit('3670','3675')
 edit('production-build.v3','production-build.v4',1)
 if name=='build.py':
  previous="FIXTURE={'bytes':11813908,'sha256':'a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5'}\n"
  successor="FIXTURE={'bytes':11825347,'sha256':'35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06'}\nPRIOR={'bytes':11813908,'sha256':'a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5'}\nND_SOURCE={'bytes':11678901,'sha256':'a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b'}\n"
  edit(previous,successor,1)
  original=raw.decode();start=original.index("        proof=json.loads(admit(source/'source-admission.json'))\n");end=original.index("        part=builder/",start)
  old_gate=original[start:end];before=old_gate.replace('3670','3675')
  successor_gate="""        successor=json.loads(admit(source/'source-admission.json'))
        need(successor['status']=='PASS_COMPLETE_CORE3675_SOURCE_ONLY' and successor['source']==FIXTURE and
             successor['parent']==PARENT and successor['previous_core']==PRIOR and successor['functions']==3675 and
             successor['whole_parent_byte_inverse'] and successor['unchanged_parent_functions']==3578 and
             len(successor['replaced_functions'])==17 and len(successor['added_functions'])==80 and
             len(successor['new_replaced_functions'])==3 and len(successor['new_added_functions'])==5 and
             successor['unchanged_previous_core_functions']==3667 and
             len(successor['all_ten_whole_source_inverses'])==10 and
             all(row['complete_byte_inverse'] for row in successor['all_ten_whole_source_inverses']) and
             successor['complete_original_core_composer_executed'] and successor['complete_corrected_ND_composer_executed'] and
             successor['original_five_core_controls_reexecuted'] and successor['original_nineteen_ND_controls_reexecuted'] and
             successor['all_sixteen_new_ND_controls_reexecuted'] and successor['complete_donor_source_inputs_retained']==75 and
             successor['unchanged_original_RMSprop_math_functions']==16 and successor['whole_Adagrad_component_bodies_unchanged'] and
             successor['whole_cumsum_component_bodies_unchanged'] and successor['both_NaN_corrections_unchanged'] and
             successor['all_eighteen_ND_predecessor_functions_unchanged'] and successor['all_eight_frozen_builders_unchanged'] and
             successor['highest_SSA_slot']<=2047 and successor['original_SSA_ceiling']==2047 and
             successor['original_max_block_arguments']==16 and successor['all_inputs_unchanged'] and
             len(successor['negative_controls'])==3 and all(c['status']=='REJECTED' for c in successor['negative_controls']) and
             successor['source_inputs_only'] and not successor['numerical_qualification_transferred'] and
             not successor['MSE_included'] and successor['original_link_and_ND_numerical_failures_retained'],
             'complete corrected shared core, ten whole-source inverses and all original source gates')
        donor=successor['complete_corrected_ND_source_proof']
        need(donor['candidate']==ND_SOURCE and donor['functions']==3618 and donor['whole_parent_inverse'] and
             len(donor['complete_original_ND_negative_controls'])==19 and
             all(c['status']=='REJECTED' for c in donor['complete_original_ND_negative_controls']) and
             len(successor['complete_corrected_ND_negative_controls'])==16 and
             all(c['status']=='REJECTED' for c in successor['complete_corrected_ND_negative_controls']),
             'whole corrected N-D donor and all35 actual inherited/new source controls')
        proof=successor['complete_original_core_source_proof']
"""
  successor_gate+=old_gate[old_gate.index('        need('):].replace("proof['source']==FIXTURE","proof['source']==PRIOR",1)
  edit(before,successor_gate,1)
  edit("phase('partition',HERE/'partition.py'","phase('partition',HERE/'basis-core3670/partition.py'",1)
 after=text.encode();recovered=text
 for change in reversed(changes):
  assert recovered.count(change['after'])==change['count'],(name,change['after'][:80],recovered.count(change['after']),change['count'])
  recovered=recovered.replace(change['after'],change['before'])
 assert recovered.encode()==raw
 target=P/name;assert not target.exists();target.write_bytes(after)
 records.append(dict(basis='basis-core3670/'+name,target=name,original=pin(raw),derived=pin(after),changes=changes,complete_original_file_inverse=True))
for name in ('native-basis-process.py','native-basis-resource.py','native-builder-lock.json'):
 raw=(B/name).read_bytes();(P/name).write_bytes(raw);assert (P/name).read_bytes()==raw
record=dict(schema='heptatorch.core3675.complete-build-successor-derivations.v4',inherited_records=6,new_records=2,all_original_limits_and_terminal_predicates_unchanged=True,records=records)
(P/'build-controller-derivations.json').write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
print(json.dumps({'records':len(records),'files':{r['target']:r['derived'] for r in records}}))
