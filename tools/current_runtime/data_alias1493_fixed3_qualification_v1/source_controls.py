"""Two real frozen positive inputs and twelve bounded source-level refusals.

No candidate, Torch, scalar evaluator, historical case, or extra numerical input
is executed here. A generic exception is never a successful refusal.
"""
import copy
import json
from common import HERE, require, parse, sha
import authority
import build_binding
from data_alias_case import DenseDataAlias

def run(inputs,meta,rows,reference_proof,owner_checks):
 refusals=[];positive=[]
 def deny(label,call):
  try:call()
  except (ValueError,AssertionError)as error:
   refusals.append(dict(label=label,type=type(error).__name__,message=str(error),refused=True))
  else:raise AssertionError('source control accepted: '+label)
 DenseDataAlias(rows,reference_proof,owner_checks)
 positive.append('three-complete-actual-reference-recipes')
 changes=[
  ('refuse-private-dtype3',lambda r:r[0]['spec'].__setitem__('dtype',3)),
  ('refuse-reordered-original-recipes',lambda r:r.reverse()),
  ('refuse-detach-shared-Version',lambda r:r[0]['input_mutation']['output'].__setitem__('version',1)),
  ('refuse-second-alias-inherited-Version',lambda r:r[1]['second_alias']['second_alias'].__setitem__('version',1)),
  ('refuse-missing-source-collection',lambda r:r[2]['after_source_release'].__setitem__('source_collected',False)),
  ('refuse-changed-original-physical-word',lambda r:r[2]['spec'].__setitem__('physical_hex','00'*16)),
 ]
 for label,change in changes:
  bad=copy.deepcopy(rows);change(bad)
  deny(label,lambda bad=bad:DenseDataAlias(bad,reference_proof,owner_checks))
 raw=lambda name:inputs.bind(HERE/name)
 source_raw=raw('evidence/source15233/report.json')
 inventory_raw=raw('evidence/source15233/input-inventory.json')
 source=parse(inventory_raw);pre=parse(raw('evidence/cold1530e-prebuild67.json'))
 post=parse(raw('evidence/cold1530e/controller-input-inventory.json'))
 build=raw('evidence/cold1530e/build.json');controller=raw('evidence/cold1530e/own-cold-controller.py')
 source_authority=raw('evidence/source15233-authority.json')
 def tables(a,b,c):
  return build_binding.inventory_relation(a,b,c,meta,source_raw,inventory_raw,build,controller,source_authority)
 require(tables(source,pre,post)==post,'positive exact61-67-69 relationship')
 positive.append('complete-actual61-67-69-input-relationship')
 first=next(iter(source));image=meta['build_directory']+'/heptatorch'
 bad=copy.deepcopy(post);del bad[first]
 deny('refuse-missing-original-cold-input',lambda:tables(source,pre,bad))
 bad=copy.deepcopy(post);bad[meta['build_directory']+'/unexpected']=dict(bad[first])
 deny('refuse-extra-cold-input',lambda:tables(source,pre,bad))
 bad=copy.deepcopy(post);bad[image]['sha256']='0'*64
 deny('refuse-another-ELF',lambda:tables(source,pre,bad))
 bad_pre=copy.deepcopy(pre);bad_pre[first]['mode']^=0o200
 deny('refuse-old-source-mode-replacement',lambda:tables(source,bad_pre,post))
 exact=parse(source_authority);intent=parse(raw('evidence/source15233-exact-intent.json'))['request']
 def H(record):
  return authority.complete(record,intent,meta['SOURCE']['job_id'],meta['SOURCE']['request_digest'],
                            meta['SOURCE']['stdout_bytes'],meta['SOURCE']['stderr_bytes'])
 bad=copy.deepcopy(exact);terminal=parse(bad['terminal_raw']);terminal['state']='failed';terminal['exit_code']=1
 bad['terminal_raw']=json.dumps(terminal,sort_keys=True)
 deny('refuse-failed-actual-SOURCE-authority',lambda:H(bad))
 bad=copy.deepcopy(exact);page=parse(bad['output_pages_raw'][0]);page['stdout']['next_offset']-=1
 bad['output_pages_raw'][0]=json.dumps(page,sort_keys=True)
 deny('refuse-incomplete-original-stdout',lambda:H(bad))
 require(len(positive)==2 and len(refusals)==12 and len({r['label']for r in refusals})==12,
         'exact two frozen positive controls and twelve distinct source refusals')
 return dict(status='PASS_TWO_ACTUAL_POSITIVES_TWELVE_SOURCE_REFUSALS_ONLY',
  positives=positive,refusals=refusals,positive_count=2,refusal_count=12,
  numerical_cases_executed=0,reference_cases_added=0,Torch_executed=False,native_executed=False)
