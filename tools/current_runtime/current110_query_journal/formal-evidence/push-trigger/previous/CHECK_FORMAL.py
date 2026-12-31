"""Verify complete isolated source/adapter inverses before the formal CI stages."""
import argparse,ast,copy,gzip,hashlib,json,re,subprocess,symtable,types
from pathlib import Path
EXPECTED={'.github/workflows/current110-query-journal.yml': {'bytes': 11396, 'sha256': 'c837e616af54308db8eb9ef585bba7a00a84e9ec0b9bbf6c853b308c7aaf3d6b'}, 'runtime/current110_query_journal/PROFILE.json': {'bytes': 22741, 'sha256': '762d9758361970361a001b97f592fb81d3bcf09b7361bf617f516f2351e9129f'}, 'runtime/current110_query_journal/SOURCE_TRANSPLANT.json': {'bytes': 1886969, 'sha256': '51a65442b5ff897f7105806f2f5817a6c11884b4fdd673ae8f0f2b4e0b451233'}, 'runtime/current110_query_journal/source82/tools/current_runtime/build.py': {'bytes': 18797, 'sha256': '7b5ba908afcc796faa00182e380dccfcef6b13076946f9f16e22df077491a1af'}, 'runtime/current110_query_journal/source82/tools/current_runtime/source/manifest.json': {'bytes': 12266, 'sha256': 'a972021f4b70c3782e20bd2e760669b197f31397f9abcf4caef1dfc75c74846f'}, 'runtime/current110_query_journal/source82/tools/current_runtime/source/units/owners.hepta': {'bytes': 52179, 'sha256': '91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'}, 'runtime/current110_query_journal/tools/current_runtime/build.py': {'bytes': 18797, 'sha256': 'da91133daf840d08d1933bf43192d76c2c54e0b9a566149c3649f37027a9436e'}, 'runtime/current110_query_journal/tools/stack_budget/inspect_stack.py': {'bytes': 4962, 'sha256': '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'}, 'tests/current110_query_journal/FROZEN_INPUTS.json': {'bytes': 7506, 'sha256': 'f26592c7b9cb39a58a8eb75d4f749fe5c8019b5c8466f5fa9280061b51fd83b2'}, 'tests/current110_query_journal/test_adapter.py': {'bytes': 26345, 'sha256': '8513e79ae2705b961d06f656edeae9be924b2a96bfcbae027af6038fdfe657a8'}, 'tools/current_runtime/current110_query_journal.py': {'bytes': 11424, 'sha256': '19a8a65da6469ae9f6bc44258e5e797fd9ab49c21b03e01fb0e87826d291595c'}, 'tools/current_runtime/current110_query_journal/CI_ADMISSION.py': {'bytes': 34409, 'sha256': '567cded4ddc00586c5a5b5059c0efa35f939c443a18b450e2dc39181371db30e'}, 'tools/current_runtime/current110_query_journal/COMPLETE_OVERLAY_INVERSES.json.gz': {'bytes': 1014532, 'sha256': '94a89a3665ce7bcad709bdf19ba2e281afb70596898efa6428bef90b09ab434f'}, 'tools/current_runtime/current110_query_journal/OWNERS_V9_COMPLETE_RELATION.json': {'bytes': 137685, 'sha256': 'a05aa63f233cd62f8847117eee9a6d58964bf1171b510ec6a8b397c81f424134'}, 'tools/current_runtime/current110_query_journal_ci.py': {'bytes': 66266, 'sha256': '74baddbd4f708f1e713037f838f4a2e93e13c045e874fd5909d5cc3be52fa0b0'}, 'tools/current_runtime/current110_query_journal_machine64.py': {'bytes': 42281, 'sha256': 'ea6ce8f6691e13010175695241b6c64dc1b6aec2aa71409ba9fa53ec0bd91be8'}, 'tools/current_runtime/current110_query_journal_original3043.py': {'bytes': 36568, 'sha256': '743191d9642ff2ef42c5285ffc7ba7a5223ec1132e0b61cdb8eba2719b69e248'}, 'tools/current_runtime/current110_query_journal_supervised65.py': {'bytes': 21963, 'sha256': 'ab5f0082fdd185ec7c3c36df5d3b80eea8adfa2bd2888d3a3c9cea3bb7afe471'}, 'tools/current_runtime/materialize_current110_query_journal.py': {'bytes': 14274, 'sha256': '2df87aebefdf536b1df07c09cbb36f1dfc3476bb89264205207360f8b8588f5e'}}
ORIGINAL={'ci': {'bytes': 66111, 'sha256': 'cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f'}, 'profile': {'bytes': 21724, 'sha256': 'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'}, 'entry': {'bytes': 11424, 'sha256': '8a85e0296fdfbd37f467ce9e61ea79281e7e1a718a61e79ca6f545c9d1493b91'}, 'supervisor': {'bytes': 21946, 'sha256': '45ce70d185cc288d6c6b36d8c1afd7974f6787b35f2dcb88504f96f857d88ca7'}, 'machine': {'bytes': 42267, 'sha256': '0301168f3872e660b241867c6f79d4e309f122bd44947ebe9a696e10d61bdb97'}, 'gate': {'bytes': 34307, 'sha256': '350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0'}, 'original3043': {'bytes': 36567, 'sha256': 'a8cebfa4f0afd4dc88d6d8b3b6bd038f8830148f8f358ba5011a9e104aa6fd74'}, 'frozen': {'bytes': 7499, 'sha256': '9452a4f642076023c9b247e8c311a5d5b60003f8cbfd41f7f3c4bdbdc09b8bcc'}, 'builder': {'bytes': 18797, 'sha256': '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'}, 'activebuilder': {'bytes': 18797, 'sha256': '1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717'}, 'manifest': {'bytes': 12266, 'sha256': 'b7455ef2f2eba3ad231f137bf2e482c9f7af500cc712dc77028525940fb37a3b'}, 'restorer': {'bytes': 14204, 'sha256': 'f5c5e4d37be6fb30fd350054ea07cd6df84b2aa75ee9d0354852112bf85ff9c3'}, 'transplant': {'bytes': 1744480, 'sha256': 'f97af9ffe5545e7783d4f241d9a7f49ea7f5db4ac4271467620185ea3aee9491'}, 'test3043': {'bytes': 26331, 'sha256': 'cc00efe2da95d68384bd386acc63f44de743241f19019ffa224165f7ee5f4ea6'}}
INVERSE={'bytes': 1014532, 'sha256': '94a89a3665ce7bcad709bdf19ba2e281afb70596898efa6428bef90b09ab434f'}
PATHS={'builder': 'runtime/current110_query_journal/source82/tools/current_runtime/build.py', 'activebuilder': 'runtime/current110_query_journal/tools/current_runtime/build.py', 'manifest': 'runtime/current110_query_journal/source82/tools/current_runtime/source/manifest.json', 'profile': 'runtime/current110_query_journal/PROFILE.json', 'transplant': 'runtime/current110_query_journal/SOURCE_TRANSPLANT.json', 'entry': 'tools/current_runtime/current110_query_journal.py', 'supervisor': 'tools/current_runtime/current110_query_journal_supervised65.py', 'machine': 'tools/current_runtime/current110_query_journal_machine64.py', 'gate': 'tools/current_runtime/current110_query_journal/CI_ADMISSION.py', 'frozen': 'tests/current110_query_journal/FROZEN_INPUTS.json', 'original3043': 'tools/current_runtime/current110_query_journal_original3043.py', 'ci': 'tools/current_runtime/current110_query_journal_ci.py', 'restorer': 'tools/current_runtime/materialize_current110_query_journal.py', 'test3043': 'tests/current110_query_journal/test_adapter.py'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def parse(b):
 def unique(ps):
  o={}
  for k,v in ps:need(k not in o,'unique JSON field');o[k]=v
  return o
 return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def hia(b):return {m[1]:m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\nblock [\s\S]*?^end\n',b,re.M)}
def pydefs(b):
 s=b.decode();t=ast.parse(s)
 return {n.name:ast.get_source_segment(s,n)for n in t.body if isinstance(n,ast.FunctionDef)}
def check_chains(doc):
 rows=doc['files'];need(len(rows)==len(PATHS) and {x['name']for x in rows}==set(PATHS),'complete all inverse chains')
 result={}
 for x in rows:
  n=x['name'];before=x['before']['whole_utf8'].encode();after=x['after']['whole_utf8'].encode()
  need(pin(before)=={k:x['before'][k]for k in('bytes','sha256')}==ORIGINAL[n],'whole canonical original '+n)
  need(pin(after)=={k:x['after'][k]for k in('bytes','sha256')}==EXPECTED[PATHS[n]],'whole candidate output '+n)
  value=before
  for step in x['steps']:
   a=step['before_utf8'].encode();b=step['after_utf8'].encode();o=step['offset']
   need(type(o)is int and o>=0 and pin(value)==step['before'] and value[o:o+len(a)]==a,'whole forward edit')
   value=value[:o]+b+value[o+len(a):];need(pin(value)==step['after'],'whole forward digest')
  need(value==after,'complete chain destination')
  for step in reversed(x['steps']):
   a=step['before_utf8'].encode();b=step['after_utf8'].encode();o=step['offset']
   need(pin(value)==step['after']and value[o:o+len(b)]==b,'whole reverse edit')
   value=value[:o]+a+value[o+len(b):];need(pin(value)==step['before'],'whole reverse digest')
  need(value==before,'full canonical restoration')
  result[n]=(before,after)
 return result
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--repo',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
 root=q.repo.resolve();need(not q.output.exists(),'fresh source preflight output')
 raw={}
 for n,p in EXPECTED.items():
  f=root/n;need(not any(t.is_symlink()for t in(f,*f.parents)),'ordinary prepared path');b=f.read_bytes();need(pin(b)==p,'whole prepared file '+n);raw[n]=b
 compressed=raw['tools/current_runtime/current110_query_journal/COMPLETE_OVERLAY_INVERSES.json.gz'];need(pin(compressed)==INVERSE,'complete inverse envelope')
 decoder=__import__('zlib').decompressobj(16+15);d=decoder.decompress(compressed,16000001);d+=decoder.flush()
 need(len(d)<=16000000 and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'one whole bounded inverse gzip')
 doc=parse(d);pairs=check_chains(doc)
 before=json.loads(pairs['profile'][0]);after=json.loads(pairs['profile'][1]);pp=root/'runtime/current110_query_journal'
 need(len(before['files'])==len(after['files'])==110 and set(before['files'])==set(after['files']),'complete110 closed population')
 changed=[n for n in after['files']if after['files'][n]!=before['files'][n]]
 need(set(changed)=={'source82/tools/current_runtime/source/units/owners.hepta','source82/tools/current_runtime/source/manifest.json','source82/tools/current_runtime/build.py'},'exact three source files')
 need(after['original14_limits']==before['original14_limits']and len(after['original14_limits'])==14,'all14 immutable limits')
 need(after['source_counts']==before['source_counts']and after['expected_native_sha256']is None and not after['runtime_qualified'],'complete source counts and unbound image')
 need(all(after['files'][n]==before['files'][n]for n in after['files']if n.startswith(('client14/','canonical-client14/'))),'all28 clients unchanged')
 # Exact canonical20509 -> v9 direct edit is contained in the complete transplant.
 oldplan=json.loads(pairs['transplant'][0]);plan=json.loads(pairs['transplant'][1])
 need(plan['operations'][:58]==oldplan['operations']and len(plan['operations'])==61,'all original58 plus exact3 whole source edits')
 ownerstep=plan['operations'][58];ob=ownerstep['old_utf8'].encode();nb=ownerstep['new_utf8'].encode()
 need(ownerstep['path']=='source82/tools/current_runtime/source/units/owners.hepta'and ownerstep['offset']==0 and pin(ob)=={'bytes':20509,'sha256':'7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'}and pin(nb)=={'bytes':52179,'sha256':'91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'},'direct canonical whole owner source inverse')
 O,N=hia(ob),hia(nb);need(set(N)-set(O)=={b'owner_inspect_journal_transfer',b'owner_inspect_fast_query'}and set(O)<=set(N),'exact two new helpers')
 need(all(N[n]==O[n]for n in O if n!=b'step_impl'),'all other original owner callable bodies unchanged')
 need(re.findall(rb'^export .*$',ob,re.M)==re.findall(rb'^export .*$',nb,re.M),'full original exports')
 for n in('entry','supervisor','machine','gate'):
  need(pydefs(pairs[n][0])==pydefs(pairs[n][1]),'all full original algorithms '+n)
 for n,allowed in [('ci',{'main'}),('restorer',{'main'}),('original3043',{'load_frozen'})]:
  b,a=map(pydefs,pairs[n]);need(set(b)==set(a)and all(b[k]==a[k]for k in b if k not in allowed),'exact source-only binding sites '+n)
 tree=symtable.symtable(pairs['ci'][1].decode(),'<driver>','exec');main=next(x for x in tree.get_children()if x.get_name()=='main')
 need(main.lookup('child').is_global()and not main.lookup('child').is_assigned(),'real global child callable remains unshadowed')
 frozen=parse(pairs['frozen'][1]);oldf=parse(pairs['frozen'][0]);reverted=copy.deepcopy(frozen);reverted['shared_ci_admission']=oldf['shared_ci_admission']
 need(reverted==oldf and frozen['population']==3043 and frozen['batches']==24 and frozen['children']==48 and frozen['resources']['worker_timeout_seconds']==1200 and frozen['resources']['outer_timeout_seconds']==1300,'all original3043 data and limits unchanged')
 def literal(raw,name):
  tree=ast.parse(raw);node=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets));return ast.literal_eval(node.value)
 need(literal(pairs['gate'][1],'CI_CONTROLLER_PINS')=={'cold':EXPECTED[PATHS['supervisor']],'machine':EXPECTED[PATHS['machine']]},'exact new65 and machine64 controller admission')
 wf=parse(raw['.github/workflows/current110-query-journal.yml']);steps=wf['jobs']['cold-build']['steps']
 checkout=next(x for x in steps if x.get('uses','').startswith('actions/checkout@'))
 patterns=checkout['with']['sparse-checkout'].splitlines()
 need('/tools/current_runtime/materialize_current110_query_journal.py'in patterns and '/runtime/current110_query_journal/'in patterns,'exact isolated restorer and source checkout coverage')
 for step in steps:
  if step.get('id')in ('source','toolchain','native','machine','original3043-matching','original3043-canonical'):
   stage=step['id'];need(('unit=\"heptatorch-current110-'+stage+'-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}\"')in step['run'],'unchanged strict supervisor unit syntax '+stage)
   need('current110_query_journal_ci.py'in step['run'],'explicit isolated driver '+stage)
 for label,row in frozen['original'].items():
  need(pin((root/row['path']).read_bytes())=={k:row[k]for k in ('bytes','sha256')},'all23 complete original3043 inputs '+label)
 source=[];total=0
 for n,expected in sorted(after['files'].items()):
  b=(pp/n).read_bytes();need(pin(b)==expected,'actual whole source member '+n);source.append({'path':n,**pin(b)});total+=len(b)
 E=types.ModuleType('isolated_original_entry');E.__file__=str(root/PATHS['entry']);exec(compile(pairs['entry'][1],E.__file__,'exec'),E.__dict__)
 checked=E.check(E.load(pp));need(checked['status']=='PASS_COMPLETE110_SOURCE_ONLY'and not checked['native_tools_executed'],'actual complete source gate')
 workflow=parse(raw['.github/workflows/current110-query-journal.yml']);commands=0
 for s in workflow['jobs']['cold-build']['steps']:
  if 'run'in s:subprocess.run(['/usr/bin/bash','-n'],input=s['run'].encode(),check=True);commands+=1
 negatives=[]
 for label,mut in [
  ('omit inverse chain',lambda x:x['files'].pop()),
  ('change whole canonical source',lambda x:x['files'][0]['before'].__setitem__('whole_utf8',x['files'][0]['before']['whole_utf8']+'x')),
  ('change whole candidate source',lambda x:x['files'][0]['after'].__setitem__('whole_utf8',x['files'][0]['after']['whole_utf8']+'x')),
  ('change exact offset',lambda x:x['files'][0]['steps'][0].__setitem__('offset',0)),
  ('change full old edit',lambda x:x['files'][0]['steps'][0].__setitem__('before_utf8','wrong')),
  ('change full new edit',lambda x:x['files'][0]['steps'][0].__setitem__('after_utf8','wrong')),
  ('drop one source step',lambda x:x['files'][0]['steps'].pop()),
  ('duplicate chain',lambda x:x['files'].__setitem__(0,copy.deepcopy(x['files'][1])))]:
  bad=copy.deepcopy(doc);mut(bad)
  try:check_chains(bad)
  except (AssertionError,ValueError,KeyError,TypeError,IndexError):negatives.append(label)
  else:raise AssertionError('accepted changed inverse: '+label)
 for n,b in raw.items():need((root/n).read_bytes()==b,'all complete control final reads')
 need(all(pin((pp/n).read_bytes())==p for n,p in after['files'].items()),'all110 complete final reads')
 report=dict(schema='heptatorch.query-journal.formal-source-preflight.v1',status='PASS_SOURCE_AND_BINDINGS_ONLY',complete110=source,complete110_bytes=total,changed3=changed,unchanged107=107,source_check=checked,complete_inverse_chains=len(pairs),full_inverse_steps=sum(len(x['steps'])for x in doc['files']),canonical_owner_direct_inverse=True,all14limits=after['original14_limits'],Bash_commands=commands,negative_controls=negatives,original3043_population=3043,full_native_or_original3043_qualification=None)
 q.output.parent.mkdir(parents=True,exist_ok=True)
 with q.output.open('xb')as f:f.write(enc(report))
 need(q.output.read_bytes()==enc(report),'whole preflight output')
 print(json.dumps({'status':report['status'],'report':pin(enc(report)),'negative_controls':len(negatives)},sort_keys=True))
if __name__=='__main__':main()
