"""Whole parent inverses and explicitly scoped failed-entry adapter composition."""
from pathlib import Path
import ast,json,math,types

def need(v,m):
 if not v:raise ValueError('dense detach complete binding: '+m)
def definition(raw,name,cls=None):
 tree=ast.parse(raw);body=tree.body
 if cls is not None:
  found=[x for x in body if isinstance(x,ast.ClassDef)and x.name==cls]
  need(len(found)==1,'one complete class '+cls);body=found[0].body
 found=[x for x in body if isinstance(x,ast.FunctionDef)and x.name==name]
 need(len(found)==1,'one complete function '+name);n=found[0]
 return b''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def inverse(before,after,edits):
 current=before
 for e in edits:
  a,b=e['before'].encode(),e['after'].encode()
  need(e['count']==1 and current.count(a)==1 and b not in current,'unique whole forward '+e['label'])
  current=current.replace(a,b,1)
 need(current==after,'entire derived source equals forward bytes')
 for e in reversed(edits):
  a,b=e['before'].encode(),e['after'].encode();need(current.count(b)==1,'unique whole inverse '+e['label'])
  current=current.replace(b,a,1)
 need(current==before,'entire original source inverse')
 return True
def verify(root,c,inputs,support):
 result=[]
 for name in('component-derivation.json','selected-main-derivation.json','fixture-adapter-derivation.json'):
  proof=json.loads(support.pinned(inputs,root/name,c['local_inputs'][name]))
  for r in proof['records']:
   before=r['before_text'].encode();after=r['after_text'].encode()
   need(dict(bytes=len(before),sha256=support.sha(before))==r['before']
        and dict(bytes=len(after),sha256=support.sha(after))==r['after'],'whole complete inverse endpoints')
   actual=support.pinned(inputs,root/r['name'],c['local_inputs'][r['name']])
   need(actual==after,'actual new module is complete declared after')
   if r['name']in c['parent_bindings']:
    row=c['parent_bindings'][r['name']]
    need(support.pinned(inputs,row['path'],row)==before,'actual original whole parent module')
   if'addition'in r:
    need(before+r['addition'].encode()==after,'original whole module retained before explicit addition')
    inverse(r['original_function_text'].encode(),r['derived_function_text'].encode(),r['function_edits'])
   else:inverse(before,after,r['edits'])
   result.append(dict(name=r['name'],before_sha256=r['before']['sha256'],after_sha256=r['after']['sha256'],whole_inverse=True))
 return result

def original_diagnostic(root,c,inputs,support):
 pin=c['predecessor_diagnostic'];capsule=json.loads(support.pinned(inputs,root/pin['name'],pin))
 record=capsule['authority'];raw=record['text'].encode()
 need(len(raw)==record['bytes'] and support.sha(raw)==record['sha256'],'whole original diagnostic H authority')
 authority=json.loads(raw);launch=json.loads(authority['launch_raw']);terminal=json.loads(authority['terminal_raw'])
 job='1a26ea538e3-10ced-12b78'
 need(authority['job_id']==launch['job']['id']==terminal['job_id']==job
      and launch['job']['launch_state']=='launched' and launch['job']['launch_error']is None
      and terminal['state']=='succeeded'and terminal['exit_code']==0
      and terminal['output_complete']is True and terminal['output_durable']is True
      and terminal['timed_out']is terminal['cancelled']is False,'actual readonly diagnostic identity and terminal')
 streams={name:bytearray()for name in('stdout','stderr')}
 for text in authority['output_pages_raw']:
  page=json.loads(text);need(page['job_id']==job,'all original diagnostic pages share identity')
  for name in streams:
   value=page[name];b=bytes.fromhex(value['bytes_hex'])
   need(b==value['text'].encode()and value['offset']==len(streams[name])
        and value['next_offset']==len(streams[name])+len(b)
        and value['size']==terminal['log_bytes'][name]['stored'],'complete original diagnostic page positions')
   streams[name].extend(b)
 for name,b in streams.items():
  need(page[name]['eof']is True and len(b)==terminal['log_bytes'][name]['stored']==terminal['log_bytes'][name]['seen']
       and terminal['log_synced'][name]is True and terminal['log_truncated'][name]is False
       and terminal['log_errors'][name]is None,'complete original diagnostic final stream')
 need(bytes(streams['stderr'])==b'' and len(streams['stdout'])==31170
      and bytes(streams['stdout'])==capsule['whole_diagnostic_stdout'].encode(),'entire readonly diagnostic output unchanged')
 return json.loads(streams['stdout'])

def predecessor(root,c,kind,inputs,support):
 row=c['families'][kind]['predecessor'];old=json.loads(support.pinned(inputs,row['path'],row))
 diagnostic=original_diagnostic(root,c,inputs,support)
 selected=[r for r in diagnostic['complete_selected_suite_rows']if r['name']==('half47'if kind=='half'else'f64_48')]
 need(len(selected)==1,'one complete historical failed suite row');record=selected[0];runner=record['runner']
 need(record['status']=='FAIL'and record['original_report_status']=='FAIL'and record['qualified']is False
      and record['original_report']['bytes']==row['bytes']and record['original_report']['sha256']==row['sha256']
      and runner['argv']==c['families'][kind]['original_argv']and runner['exit_code']==1
      and runner['timeout_seconds']==1200 and runner['elapsed_seconds']==row['elapsed_seconds']
      and row['remaining_seconds']==1200-math.ceil(runner['elapsed_seconds'])
      and runner['stdout_EOF']is runner['stderr_EOF']is True and runner['stderr_bytes']==0
      and not runner['cleanup_errors']and not runner['running_descendants_after_cleanup'],
      'whole original runner, exact failed report and non-reset cumulative budget')
 counts=[26,16,1,4]if kind=='half'else[33,12,1,2]
 categories=('numeric_groups','boundary_cases','entry_groups','allocation_controls')
 need(old['status']=='FAIL'and old['source_sha256']==c['source_sha256']and old['native_sha256']==c['native_sha256']
      and old['actual_build_sha256']==c['build_sha256']and old['native_executed']is True
      and old['all_inputs_unchanged']is True and[len(old[k])for k in categories]==counts
      and old['native_children']==sum(counts),'whole genuine failed original suite, exact image and original census')
 need(all(x['status']=='PASS'for category in categories if category!='entry_groups'for x in old[category])
      and old['entry_groups'][0]['status']=='FAIL','only the old entry failed; other children are historical completed evidence')
 entry=old['entry_groups'][0];failed=[x for x in entry['checks']if not x['passed']]
 need(len(failed)==1 and failed[0]['label']==row['failed_label']+'/actual-frame-status'
      and failed[0]['actual']==0 and failed[0]['expected']==7,'exact old unsupported-detach assertion, not a numerical mismatch')
 op=entry['operations'][-1]
 need(op['label']==row['failed_label']and op['actual_status']==0 and op['expected_status']==7 and op['record_count']==1,
      'old actual successful detach response retained under its original failed refusal')
 return dict(original_report_sha256=row['sha256'],original_report_status='FAIL',
  original_children=sum(counts),historical_other_children=sum(counts)-1,new_native_children_planned=1,
  old_expected_status=7,old_actual_status=0,old_failed_label=row['failed_label'],
  original_timeout_seconds=1200,original_elapsed_seconds=row['elapsed_seconds'],
  selected_remaining_seconds=row['remaining_seconds'],original_full_suite_PASS_rewritten=False)

def adapter_type(original,kind,root,c,expected,support,modules,state):
 family=c['families'][kind]
 class Adapter(original):
  def bind_package(self,inputs):
   digest=super().bind_package(inputs)
   actual=support.contract(root,expected,inputs);need(actual==c,'same entire final observer contract')
   inverses=verify(root,c,inputs,support);history=predecessor(root,c,kind,inputs,support)
   refs=json.loads(support.pinned(inputs,root/'reference-families.json',c['local_inputs']['reference-families.json']))
   rows,proof=modules['evidence'].admit(root,refs[kind],inputs,support)
   proof.update(original_failed_suite=history,whole_source_inverses=inverses)
   dense=modules['dense_detach_case'].DenseDetach(rows,proof,modules['dense_detach_owner'])
   self.explicit_dense_detach=dense
   if kind=='half':
    self.half_div_successor=modules['half_overlay'].DenseHalfOverlay(self.half_div_successor,dense,modules['half_terminal'])
   else:
    previous=self.public_f64_arithmetic_successor
    self.public_f64_arithmetic_successor=modules['f64_overlay'].DenseF64Overlay(previous,dense)
    active=types.ModuleType('explicit_original87_dense_detach_controls')
    active.__dict__.update(self.current_controls.__dict__)
    active.entry_controls=self.public_f64_arithmetic_successor.wrap_entry(self.current_controls.entry_controls)
    import sys
    sys.modules['controls']=active
   state['proof']=proof;state['inputs']=inputs
   return digest
  def candidate_admission(self,directory,inputs):
   result=super().candidate_admission(directory,inputs)
   result.update(explicit_dense_detach_successor=self.explicit_dense_detach.proof,
    dense_detach_selected_entry_only=True,old_full_suite_result_stays_FAILED=True,
    new_entry_partition=dict(original_requests=239 if kind=='half'else 87,
     success=96 if kind=='half'else 28,refusal=143 if kind=='half'else 59,
     separate_lifecycle_cases=2 if kind=='half'else 1))
   return result
  def current_main(self):
   previous=super().current_main()
   before=support.pinned(state['startup'],family['original_main']['path'],family['original_main'])
   after=support.pinned(state['startup'],root/(kind+'_selected_run.py'),c['local_inputs'][kind+'_selected_run.py'])
   return modules['selection'].select(previous,kind,before,after,str(root/(kind+'_selected_run.py')))
 return Adapter
