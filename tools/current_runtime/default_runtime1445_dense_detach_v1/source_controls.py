"""Actual-byte SOURCE counterexamples; no HIA, Torch, compiler or native launch."""
import copy,json

def need(value,message):
 if not value:raise ValueError('dense detach SOURCE controls: '+message)

def rejected(rows,label,call):
 try:call()
 except ValueError as error:rows.append(dict(label=label,refusal_type=type(error).__name__,message=str(error)))
 else:raise ValueError('required SOURCE refusal survived: '+label)

def change_sdk(capsule,key,transform):
 wrapped=capsule[key];text=[item for item in wrapped['content']if item['type']=='text']
 need(len(text)==1,'one genuine SDK text to mutate')
 value=json.loads(text[0]['text']);transform(value)
 text[0]['text']=json.dumps(value,sort_keys=True,separators=(',',':'))

def transport_controls(root,c,inputs,support,evidence):
 families=json.loads(support.pinned(inputs,root/'reference-families.json',c['local_inputs']['reference-families.json']))
 good=[];bad=[]
 for kind,family in families.items():
  for role in('source','reference'):
   original=json.loads(support.pinned(inputs,root/family[role+'_capsule']['name'],family[role+'_capsule']))
   expected=family[role+'_H'];good.append(evidence.complete_h(original,expected))
   output_key='complete_output_SDK'if'complete_output_SDK'in original else'output_SDK'
   variants=[
    ('request-environment',lambda x:x['request']['env'].update(UNDECLARED_SOURCE_ENV='1')),
    ('launch-job',lambda x:change_sdk(x,'launch_SDK',lambda v:v['job'].update(id='wrong-original-job'))),
    ('launch-arguments',lambda x:change_sdk(x,'launch_SDK',lambda v:v['job']['args'].append('--unsubmitted'))),
    ('terminal-exit',lambda x:change_sdk(x,'status_SDK',lambda v:v.update(exit_code=1))),
    ('terminal-not-durable',lambda x:change_sdk(x,'status_SDK',lambda v:v.update(output_durable=False))),
    ('terminal-cancelled',lambda x:change_sdk(x,'status_SDK',lambda v:v.update(cancelled=True))),
    ('stdout-offset',lambda x:change_sdk(x,output_key,lambda v:v['stdout'].update(offset=1))),
    ('stdout-hex',lambda x:change_sdk(x,output_key,lambda v:v['stdout'].update(bytes_hex='00'+v['stdout']['bytes_hex'][2:]))),
    ('stdout-size',lambda x:change_sdk(x,output_key,lambda v:v['stdout'].update(size=v['stdout']['size']-1))),
    ('stdout-not-EOF',lambda x:change_sdk(x,output_key,lambda v:v['stdout'].update(eof=False))),
    ('output-job',lambda x:change_sdk(x,output_key,lambda v:v.update(job_id='different-job'))),
    ('terminal-stored',lambda x:change_sdk(x,'status_SDK',lambda v:v['log_bytes']['stdout'].update(stored=v['log_bytes']['stdout']['stored']+1)))]
   for label,edit in variants:
    mutated=copy.deepcopy(original);edit(mutated)
    need(mutated!=original,'real complete original H counterexample')
    rejected(bad,kind+'/'+role+'/'+label,lambda value=mutated:evidence.complete_h(value,expected))
 need(len(good)==4 and len(bad)==48 and len({r['label']for r in bad})==48,'four actual H positives and forty-eight distinct refusals')
 return dict(positive_controls=good,negative_controls=bad)

def inverse_controls(root,c,inputs,support,binding):
 positives=[];negatives=[]
 for name in('component-derivation.json','selected-main-derivation.json','fixture-adapter-derivation.json'):
  value=json.loads(support.pinned(inputs,root/name,c['local_inputs'][name]))
  for row in value['records']:
   if'addition'in row:
    before=row['original_function_text'].encode();after=row['derived_function_text'].encode();edits=row['function_edits']
    need(row['before_text']+row['addition']==row['after_text'],'entire old module retained before explicit appended function')
   else:before=row['before_text'].encode();after=row['after_text'].encode();edits=row['edits']
   need(binding.inverse(before,after,edits)is True,'complete declared module/function inverse')
   positives.append(dict(name=row['name'],whole_inverse=True))
   changed=after+b'\n# unapproved complete-body mutation\n'
   rejected(negatives,row['name']+'/whole-after-changed',lambda a=before,b=changed,e=edits:binding.inverse(a,b,e))
 need(len(positives)==len(negatives)==7,'all seven complete source derivation records')
 return dict(positive_controls=positives,negative_controls=negatives)

def reference_controls(root,c,inputs,support,evidence,case,owner):
 families=json.loads(support.pinned(inputs,root/'reference-families.json',c['local_inputs']['reference-families.json']))
 positives=[];negatives=[]
 for kind,family in families.items():
  capsule=json.loads(support.pinned(inputs,root/family['reference_capsule']['name'],family['reference_capsule']))
  physical=evidence.sdk(capsule['physical_SDK'])
  selected=[f for f in physical['files']if f['path']==family['observations']]
  need(len(selected)==1,'one actual whole independent observations file')
  raw=selected[0]['text'].encode();pin=family['reference_physical'][family['observations']]
  need(len(raw)==pin['bytes']and support.sha(raw)==pin['sha256'],'actual observation bytes, not generated expectations')
  rows=[json.loads(line)for line in raw.splitlines()]
  case.DenseDetach(rows,dict(source_only=True),owner)
  positives.append(dict(kind=kind,cases=len(rows),whole_actual_observations_sha256=support.sha(raw)))
  variants=[
   ('private-dtype',lambda x:x[0]['spec'].update(dtype=3)),
   ('wrong-shape',lambda x:x[0]['spec'].update(shape=[1])),
   ('wrong-stride',lambda x:x[0]['spec'].update(strides=[2])),
   ('AD-input',lambda x:x[0]['spec'].update(requires_grad=True)),
   ('input-bytes',lambda x:x[0]['before']['input'].update(physical_hex='00')),
   ('unshared-Storage',lambda x:x[0]['detached'].update(shared_storage=False)),
   ('output-is-view',lambda x:x[0]['detached'].update(output_is_view=True)),
   ('source-not-collected',lambda x:x[0]['after_source_release'].update(input_collected=False))]
  for label,edit in variants:
   modified=copy.deepcopy(rows);edit(modified);need(modified!=rows,'real actual-reference mutation')
   rejected(negatives,kind+'/'+label,lambda value=modified:case.DenseDetach(value,dict(source_only=True),owner))
 need(sum(x['cases']for x in positives)==3 and len(negatives)==16,'three actual rows and sixteen semantic-source refusals')
 return dict(positive_controls=positives,negative_controls=negatives)

def run(root,c,inputs,support,modules):
 values=dict(
  actual_H=transport_controls(root,c,inputs,support,modules['evidence']),
  complete_inverse=inverse_controls(root,c,inputs,support,modules['binding']),
  actual_reference=reference_controls(root,c,inputs,support,modules['evidence'],modules['dense_detach_case'],modules['dense_detach_owner']),
  selection=modules['selection_controls'].run(root,c,inputs,support,modules['selection']),
  Owner=modules['observer_controls'].run(root,c,inputs,support,modules['dense_detach_owner']))
 counts=dict(actual_H_positives=4,actual_H_refusals=len(values['actual_H']['negative_controls']),
  complete_inverse_positives=7,complete_inverse_refusals=len(values['complete_inverse']['negative_controls']),
  actual_reference_cases=3,reference_semantics_refusals=len(values['actual_reference']['negative_controls']),
  selection_positives=len(values['selection']['positive_controls']),selection_refusals=len(values['selection']['negative_controls']),
  recorded_Owner_positives=1,recorded_Owner_refusals=len(values['Owner']['negative_controls']))
 need(counts==c['source_control_counts'],'entire declared SOURCE control census')
 return dict(status='PASS_SOURCE_CONTROLS_ONLY',counts=counts,results=values,
             native_executed=False,Torch_executed=False,new_lifecycle_execution_claimed=False)
