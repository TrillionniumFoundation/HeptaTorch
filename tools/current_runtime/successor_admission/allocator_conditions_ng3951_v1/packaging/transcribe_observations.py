"""Preserve visible tool-result observations; do not invent split streams.

The reports copied from /run are original bytes. These tool records are
explicit transcriptions made at freeze time from the conversation, not
retroactively claimed machine-side captures or pre-execution source pins.
"""
from pathlib import Path
import json

Q=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-ng3951-command-domain-v1/allocator-conditions-v1')
R=Path('/run/heptatorch-ng3951-allocator-conditions-v1/publication-v1/repository/tools/current_runtime/successor_admission/allocator_conditions_ng3951_v1')
def read(relative):return json.loads((R/relative).read_text())
def write(relative,value):
 p=R/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')

core=read('actual/development-v1/core.json')
order=['so_align16','so_slot_at','so_handle','so_extent_room:entry','so_extent_room:iteration',
       'so_extent_allocate:entry','so_extent_allocate:iteration','so_extent_remove:entry',
       'so_extent_remove:iteration','so_slot_available:entry','so_slot_available:iteration',
       'so_slot_new:entry','so_slot_new:iteration']
unchanged=sorted(p.name.removesuffix('-current.hepta') for p in (Q/'inputs').glob('*-current.hepta')
                 if p.name not in ('storage_capacity-current.hepta','storagegrowth3845_increment-current.hepta',
                                    'so_slot_lookup-current.hepta'))
inverse={'unchanged_complete_functions':unchanged,'changed_complete_functions':['storage_capacity'],
         'new_complete_functions':['storagegrowth3845_increment'],'storage_capacity_inverse':{
         'old':'  v114:u64 = call(v102) {"function":"so_align16"}\n',
         'new':'  aligned114:u64 = call(v102) {"function":"so_align16"}\n  v114:u64 = call(v100,aligned114,v104) {"function":"storagegrowth3845_increment"}\n',
         'whole_function_recovered':True}}
outputs={}
outputs['development-v1']=json.dumps({'status':'CORE_TRANSITIONS_MATCHED',
 'segments':{k:{'paths':len(core['segments'][k]['paths']),'steps':core['segments'][k]['steps']} for k in order},
 'coverage':{k:core['whole_loop_coverage'][k] for k in ['so_extent_allocate','so_extent_remove','so_extent_room','so_slot_new','so_slot_available']},
 'bytes':228242,'sha256':'45d348b45adc9f8150144d69cb252698e604e67bb7a41d3348a75b8b35109ba7','inverse':inverse},indent=2)+'\n'
# Restore the original nested coverage key order visible in the tool result.
obj=json.loads(outputs['development-v1'])
for key,row in list(obj['coverage'].items()):
 obj['coverage'][key]={'instructions':row['instructions'],'all_covered':row['all_covered'],'induction_cutpoint':row['induction_cutpoint']}
outputs['development-v1']=json.dumps(obj,indent=2)+'\n'
new=read('actual/development-v2/new-contracts.json')
outputs['development-v2']=json.dumps({'status':'SOURCE_CONTRACTS_MATCHED','bytes':742592,
 'sha256':'10cdbf9ec2afa8144e743a1e8217099e249af72727d775251a73ff84c825ea2a',
 'readonly':[x['name']for x in new['readonly']['complete_closure']],
 'growth':{'paths':[len(new['growth'][k]['paths'])for k in ['entry','iteration']],
           'steps':[new['growth'][k]['steps']for k in ['entry','iteration']]},
 'capacity':{'paths':[len(new['capacity'][k]['paths'])for k in ['entry','iteration']],
             'steps':[new['capacity'][k]['steps']for k in ['entry','iteration']],
             'success_paths':[{"segment":x['segment'],"path":x['path'],"conclusion":x['conclusion']}
                              for x in new['capacity']['success_paths']]}},indent=2)+'\n'
outputs['development-v3']=json.dumps({'status':'INTEGER_IDENTITIES_CHECKED','certificates':25,'bytes':47826,
 'sha256':'c3d8d95a5603ebaaabeed6613b7ac2e62f9c75e019da1a7376057e908002091d'})+'\n'
outputs['development-v4']=json.dumps({'status':'CALLER_LOOKUP_MATCHED','lookup_paths':8,'caller_paths':5,'bytes':725889,
 'sha256':'eb07f363575c2220ddaebdc6c2c0bb2ebfdd8d4429b6cb51547e5f930d2e5863'})+'\n'
metadata={
 'development-v1':('31b820',0.150244048,694,5000),
 'development-v2':('8a30f9',0.712423849,284,6000),
 'development-v3':('b9d2a7',0.106852211,39,4000),
 'development-v4':('52d89b',0.184309639,43,5000)}
for key,(chunk,seconds,tokens,budget)in metadata.items():
 folder=R/'records'/key;folder.mkdir(parents=True,exist_ok=True)
 (folder/'combined-output.transcribed.txt').write_text(outputs[key])
 write('records/'+key+'/tool-result.transcribed.json',{
   'transcription_origin':'assistant-visible exec_command result in this conversation',
   'serialized_at_freeze_time':True,'separate_stdout_stderr_observed':False,
   'visible_result':{'chunk_id':chunk,'wall_time_seconds':seconds,'exit_code':0,
                     'original_token_count':tokens,'output':outputs[key]}})
 write('records/'+key+'/execution-observation.json',{
   'tool':'exec_command','actual_exit_code_observed':0,'combined_output_transcribed':True,
   'reported_wall_time_seconds':seconds,'shell':'/bin/bash','login':False,'workdir':'/',
   'python_argv_prefix':['python3','-I','-S','-B','-'],'source_program_delivery':'quoted shell heredoc',
   'stdout_bytes_separately_measured':None,'stderr_bytes_separately_measured':None,
   'imported_module_files_hashed_before_original_execution':False,
   'native_hia_execution':False,'complete_output_report_retained':True,
   'max_output_tokens_requested':budget})
copy=R/'packaging/transcribe_observations.py';copy.write_bytes(Path(__file__).read_bytes())
print(json.dumps({'status':'FOUR_VISIBLE_TOOL_RESULTS_TRANSCRIBED_WITH_STREAM_LIMITATIONS',
                  'reports_are_original_file_bytes':True,'original_split_streams_claimed':False}))
