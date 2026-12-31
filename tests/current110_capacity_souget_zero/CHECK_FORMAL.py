"""Verify complete isolated source/adapter inverses before the formal CI stages."""
import argparse,ast,copy,gzip,hashlib,json,re,subprocess,symtable,types
from pathlib import Path
EXPECTED={'.github/workflows/current110-capacity-souget-zero.yml': {'bytes': 11930, 'sha256': 'fc1b50ffa4731c380f44cda8ececf0c5d8cac3d2ee4fd3854aa1f631313d4029'}, 'runtime/current110_capacity_souget_zero/PROFILE.json': {'bytes': 24579, 'sha256': '6734880177b448b322d320ae67a88998bb5b6b540f39340d207a5e0388471cee'}, 'runtime/current110_capacity_souget_zero/SOURCE_TRANSPLANT.json': {'bytes': 1960873, 'sha256': '9f2750285ca31ba461c33a1490b218375877860bba200062616d76b35dd8deea'}, 'runtime/current110_capacity_souget_zero/source82/tools/current_runtime/build.py': {'bytes': 18797, 'sha256': '7b5ba908afcc796faa00182e380dccfcef6b13076946f9f16e22df077491a1af'}, 'runtime/current110_capacity_souget_zero/source82/tools/current_runtime/source/manifest.json': {'bytes': 12267, 'sha256': '09b18e40ba77c5ab0bdb27d98ed93951496ba4f7c98042116401c2a89bbefa11'}, 'runtime/current110_capacity_souget_zero/source82/tools/current_runtime/source/units/owners.hepta': {'bytes': 52179, 'sha256': '91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'}, 'runtime/current110_capacity_souget_zero/source82/tools/current_runtime/source/units/scan3920v1_00.hepta': {'bytes': 357766, 'sha256': '5286e3b17bb39a98f596ec4a3704a4857288734a2b3e04eaa10266507234cc3c'}, 'runtime/current110_capacity_souget_zero/source82/tools/current_runtime/source/units/scan3920v1_25.hepta': {'bytes': 477532, 'sha256': '5e76aaffad1a10e85f3141652f8678c75159286fc550c6781b2a2ba37bf8d05b'}, 'runtime/current110_capacity_souget_zero/tools/current_runtime/build.py': {'bytes': 18797, 'sha256': 'da91133daf840d08d1933bf43192d76c2c54e0b9a566149c3649f37027a9436e'}, 'runtime/current110_capacity_souget_zero/tools/stack_budget/inspect_stack.py': {'bytes': 4962, 'sha256': '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'}, 'tests/current110_capacity_souget_zero/FROZEN_INPUTS.json': {'bytes': 7513, 'sha256': 'f48afbd520da9cc2c71dbbb774bc743af062ec0d835052761474c9eb1f92cd1b'}, 'tests/current110_capacity_souget_zero/test_adapter.py': {'bytes': 26352, 'sha256': '8151a50a256ca3ec451a1ae31c73876b0c996840ced8df935b5fd549ff2ff942'}, 'tools/current_runtime/current110_capacity_souget_zero.py': {'bytes': 11424, 'sha256': 'f183045590a8a333458824c3a8fbbb6a99fae193c61e8a6e7241001366787f96'}, 'tools/current_runtime/current110_capacity_souget_zero/CAPACITY_COMPLETE_FUNCTION_INVERSE.json': {'bytes': 20518, 'sha256': 'e66b4009d727a9e021a714d652f0c631d22278e17c3182210c9a7d3d2a6e9bb1'}, 'tools/current_runtime/current110_capacity_souget_zero/CI_ADMISSION.py': {'bytes': 34411, 'sha256': '751f56c2de302e1cd7baaa1f5251ca6d581de35ce7e608d97789e9be6ecb4b91'}, 'tools/current_runtime/current110_capacity_souget_zero/COMPLETE_OVERLAY_INVERSES.json.gz': {'bytes': 1031066, 'sha256': '66bfe24e01232bf81abb98ffd3a9c4505ffdf10e8fa26cc87d72bbf36838919f'}, 'tools/current_runtime/current110_capacity_souget_zero/OWNERS_V9_COMPLETE_RELATION.json': {'bytes': 75235, 'sha256': '91f5997027b42c49022ae5abfd8d920f07a09390be6ed726f85eab3054db659a'}, 'tools/current_runtime/current110_capacity_souget_zero/ROOT_PROFILE_METADATA_RELATION.json': {'bytes': 53330, 'sha256': '5341430a45b04f6c6193de722107c9d79dad3d7d4eb42eeb51a76a03253ca33c'}, 'tools/current_runtime/current110_capacity_souget_zero/SOUGET_COMPLETE_FUNCTION_INVERSE.json': {'bytes': 4736, 'sha256': '64f7ab7f9a350bfe4e4bbbdc5fb3a096e204eefd8c3b9cc7f01d60e3ec1c1ad3'}, 'tools/current_runtime/current110_capacity_souget_zero/VIEW_COMPLETE_FUNCTION_INVERSE.json': {'bytes': 12135, 'sha256': '4dc5740b0e0dd8f02eba50be0941312ac510953ae7709d22c96fe2bd40079fb5'}, 'tools/current_runtime/current110_capacity_souget_zero_ci.py': {'bytes': 66350, 'sha256': '7c4ef427b051988e2997f5f702af6e308d11287e7c215fd78b45cba49fe49757'}, 'tools/current_runtime/current110_capacity_souget_zero_machine64.py': {'bytes': 42288, 'sha256': '925727bf0c231f7710b26e3354e91934ade6a6d497992d439ff65d8735574db3'}, 'tools/current_runtime/current110_capacity_souget_zero_original3043.py': {'bytes': 36577, 'sha256': 'c69ccd5282d1b3ff3b6ed55253c73c94cbf08508b6f2b09763f7b6044ecc0bde'}, 'tools/current_runtime/current110_capacity_souget_zero_supervised65.py': {'bytes': 21970, 'sha256': 'de1762f6c1c52b0ccd2c74fa79acabe3b22f184c77130181f777be043ccdc769'}, 'tools/current_runtime/materialize_current110_capacity_souget_zero.py': {'bytes': 14309, 'sha256': '267104ed4cc8d708ea6339dc4044512f812689b1b84a775002333c08c7a4f577'}}
ORIGINAL={'ci': {'bytes': 66111, 'sha256': 'cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f'}, 'profile': {'bytes': 21724, 'sha256': 'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'}, 'entry': {'bytes': 11424, 'sha256': '8a85e0296fdfbd37f467ce9e61ea79281e7e1a718a61e79ca6f545c9d1493b91'}, 'supervisor': {'bytes': 21946, 'sha256': '45ce70d185cc288d6c6b36d8c1afd7974f6787b35f2dcb88504f96f857d88ca7'}, 'machine': {'bytes': 42267, 'sha256': '0301168f3872e660b241867c6f79d4e309f122bd44947ebe9a696e10d61bdb97'}, 'gate': {'bytes': 34307, 'sha256': '350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0'}, 'original3043': {'bytes': 36567, 'sha256': 'a8cebfa4f0afd4dc88d6d8b3b6bd038f8830148f8f358ba5011a9e104aa6fd74'}, 'frozen': {'bytes': 7499, 'sha256': '9452a4f642076023c9b247e8c311a5d5b60003f8cbfd41f7f3c4bdbdc09b8bcc'}, 'builder': {'bytes': 18797, 'sha256': '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'}, 'activebuilder': {'bytes': 18797, 'sha256': '1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717'}, 'manifest': {'bytes': 12266, 'sha256': 'b7455ef2f2eba3ad231f137bf2e482c9f7af500cc712dc77028525940fb37a3b'}, 'restorer': {'bytes': 14204, 'sha256': 'f5c5e4d37be6fb30fd350054ea07cd6df84b2aa75ee9d0354852112bf85ff9c3'}, 'transplant': {'bytes': 1744480, 'sha256': 'f97af9ffe5545e7783d4f241d9a7f49ea7f5db4ac4271467620185ea3aee9491'}, 'test3043': {'bytes': 26331, 'sha256': 'cc00efe2da95d68384bd386acc63f44de743241f19019ffa224165f7ee5f4ea6'}}
INVERSE={'bytes': 1031066, 'sha256': '66bfe24e01232bf81abb98ffd3a9c4505ffdf10e8fa26cc87d72bbf36838919f'}
PATHS={'builder': 'runtime/current110_capacity_souget_zero/source82/tools/current_runtime/build.py', 'activebuilder': 'runtime/current110_capacity_souget_zero/tools/current_runtime/build.py', 'manifest': 'runtime/current110_capacity_souget_zero/source82/tools/current_runtime/source/manifest.json', 'profile': 'runtime/current110_capacity_souget_zero/PROFILE.json', 'transplant': 'runtime/current110_capacity_souget_zero/SOURCE_TRANSPLANT.json', 'entry': 'tools/current_runtime/current110_capacity_souget_zero.py', 'supervisor': 'tools/current_runtime/current110_capacity_souget_zero_supervised65.py', 'machine': 'tools/current_runtime/current110_capacity_souget_zero_machine64.py', 'gate': 'tools/current_runtime/current110_capacity_souget_zero/CI_ADMISSION.py', 'frozen': 'tests/current110_capacity_souget_zero/FROZEN_INPUTS.json', 'original3043': 'tools/current_runtime/current110_capacity_souget_zero_original3043.py', 'ci': 'tools/current_runtime/current110_capacity_souget_zero_ci.py', 'restorer': 'tools/current_runtime/materialize_current110_capacity_souget_zero.py', 'test3043': 'tests/current110_capacity_souget_zero/test_adapter.py'}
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
 compressed=raw['tools/current_runtime/current110_capacity_souget_zero/COMPLETE_OVERLAY_INVERSES.json.gz'];need(pin(compressed)==INVERSE,'complete inverse envelope')
 decoder=__import__('zlib').decompressobj(16+15);d=decoder.decompress(compressed,16000001);d+=decoder.flush()
 need(len(d)<=16000000 and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'one whole bounded inverse gzip')
 doc=parse(d);pairs=check_chains(doc)
 before=json.loads(pairs['profile'][0]);after=json.loads(pairs['profile'][1]);pp=root/'runtime/current110_capacity_souget_zero'
 need(len(before['files'])==len(after['files'])==110 and set(before['files'])==set(after['files']),'complete110 closed population')
 changed=[n for n in after['files']if after['files'][n]!=before['files'][n]]
 need(set(changed)=={'source82/tools/current_runtime/source/units/owners.hepta','source82/tools/current_runtime/source/manifest.json','source82/tools/current_runtime/build.py','source82/tools/current_runtime/source/runtime.hepta','source82/tools/current_runtime/source/units/scan3920v1_00.hepta','source82/tools/current_runtime/source/units/scan3920v1_25.hepta'},'exact six source files')
 need(after['original14_limits']==before['original14_limits']and len(after['original14_limits'])==14,'all14 immutable limits')
 need(before['source_counts']==dict(functions=4470,blocks=44441,instructions=210404,units_planned=64)and after['source_counts']==dict(functions=4470,blocks=44442,instructions=210408,units_planned=64)and after['expected_native_sha256']is None and not after['runtime_qualified'],'complete source counts and unbound image')
 need(all(after['files'][n]==before['files'][n]for n in after['files']if n.startswith(('client14/','canonical-client14/'))),'all28 clients unchanged')
 # Exact canonical20509 -> Owner-v9 direct edit is contained in the complete transplant.
 oldplan=json.loads(pairs['transplant'][0]);plan=json.loads(pairs['transplant'][1])
 need(plan['operations'][:58]==oldplan['operations']and len(plan['operations'])==67,'all original58 plus exact9 full source edits')
 ownerstep=plan['operations'][58];ob=ownerstep['old_utf8'].encode();nb=ownerstep['new_utf8'].encode()
 need(ownerstep['path']=='source82/tools/current_runtime/source/units/owners.hepta'and ownerstep['offset']==0 and pin(ob)=={'bytes':20509,'sha256':'7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'}and pin(nb)=={'bytes': 52179, 'sha256': '91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'},'direct canonical whole owner source inverse')
 O,N=hia(ob),hia(nb);need(set(N)-set(O)=={b'owner_inspect_journal_transfer',b'owner_inspect_fast_query'}and set(O)<=set(N),'exact two new helpers')
 need(all(N[n]==O[n]for n in O if n!=b'step_impl'),'all other original owner callable bodies unchanged')
 need(re.findall(rb'^export .*$',ob,re.M)==re.findall(rb'^export .*$',nb,re.M),'full original exports')
 # Reconstruct each complete aggregate/provider parent from the actual endpoint.
 relation=parse(raw['tools/current_runtime/current110_capacity_souget_zero/SOUGET_COMPLETE_FUNCTION_INVERSE.json'])
 obody,nbody=(relation[k]['whole_utf8'].encode()for k in('before','after'))
 need(pin(obody)=={'bytes':813,'sha256':'a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4'}and pin(nbody)=={'bytes':3148,'sha256':'105cfe28855064e4aa5bcb9b93ef0067901f9a5cf338831822612dff1064d8a1'},'exact modeled so_uget replacement')
 view=parse(raw['tools/current_runtime/current110_capacity_souget_zero/VIEW_COMPLETE_FUNCTION_INVERSE.json'])
 ov,nv=(view[k]['whole_utf8'].encode()for k in('before','after'))
 need(pin(ov)==dict(bytes=2793,sha256='07bd436c18f9a559c0060aeb8637793692e4ce7144ca3223a12cb53c9d754a5c')and pin(nv)==dict(bytes=8064,sha256='94ab20e781827fc7f50fc5636f15d73a033134764c0b3489e9a5e54321eec2d0'),'exact modeled view replacement')
 # Preserve the root's original misnamed call counter and expose its exact correction.
 meta=parse(raw['tools/current_runtime/current110_capacity_souget_zero/ROOT_PROFILE_METADATA_RELATION.json'])
 root_raw=meta['before']['whole_utf8'].encode();formal_raw=meta['after']['whole_utf8'].encode()
 need(pin(root_raw)==dict(bytes=24537,sha256='4c8afe84c23298b3c329158a2b0e9f57e6587125be3b2ff4bf96a6140bd25f95')and formal_raw==pairs['profile'][1],'whole root-to-formal profile relation')
 root_profile=parse(root_raw);corrected=copy.deepcopy(root_profile)
 need(root_profile['source_derivation']['current_external_calls']==51403,'original root full-call count retained')
 corrected['source_derivation']['current_external_calls']=26596;corrected['source_derivation']['aggregate_call_instructions']=51403
 need(corrected==after and enc(corrected)==formal_raw and root_profile['files']==after['files']and root_profile['builder']==after['builder'],'only two explicit metadata corrections')
 owner_relation=parse(raw['tools/current_runtime/current110_capacity_souget_zero/OWNERS_V9_COMPLETE_RELATION.json'])
 need(owner_relation['before']['whole_utf8'].encode()==ob and owner_relation['after']['whole_utf8'].encode()==nb,'full direct Owner-v9 relation')
 imports=set(re.findall(rb'^fn (\w+)\([^\n]* external\(\)',nb,re.M))
 need(sum(x in imports for x in re.findall(rb'"function":"(\w+)"',nb))==66,'actual Owner66 imported calls')
 capacity=parse(raw['tools/current_runtime/current110_capacity_souget_zero/CAPACITY_COMPLETE_FUNCTION_INVERSE.json'])
 oc,nc=(capacity[k]['whole_utf8'].encode()for k in('before','after'))
 need(pin(oc)==dict(bytes=12384,sha256='22e2b2a6b5ad88bfd55003669817103c005b2a20e75f3568331020846480d929')and pin(nc)==dict(bytes=6586,sha256='0d8f60eab66d580a8d8173295ef08f333ee6123252171353238398b9ecd2fbf4'),'complete actual capacity function relation')
 combined_relations=[]
 for n,indices,changed_functions in[
  ('source82/tools/current_runtime/source/runtime.hepta',[61,63,65],{b'u1524_rankn_leaf_state_valid',b'so_uget',b'to_view_sync_requires'}),
  ('source82/tools/current_runtime/source/units/scan3920v1_00.hepta',[62,64],{b'u1524_rankn_leaf_state_valid',b'so_uget'}),
  ('source82/tools/current_runtime/source/units/scan3920v1_25.hepta',[66],{b'to_view_sync_requires'})]:
  final=(pp/n).read_bytes();value=final;need(pin(final)==after['files'][n],'whole combined source endpoint');steps=[]
  for i in reversed(indices):
   step=plan['operations'][i];a,b=(oc,nc)if i in(61,62)else((obody,nbody)if i in(63,64)else(ov,nv));at=step['offset']
   need(step['path']==n and pin(value)==step['after']and step['old_utf8'].encode()==a and step['new_utf8'].encode()==b and value[at:at+len(b)]==b,'exact sequential function step')
   original=value[:at]+a+value[at+len(b):]
   need(pin(original)==step['before']and original[:at]+b+original[at+len(a):]==value,'whole immediate function inverse');value=original;steps.append(i)
  need(pin(value)==before['files'][n],'entire canonical aggregate/provider restored')
  a,b=hia(value),hia(final);need(set(a)==set(b)and{name for name in a if a[name]!=b[name]}==changed_functions,'all other complete HIA bodies unchanged')
  need(all(a[name].splitlines()[0]==b[name].splitlines()[0]for name in a),'all original function signatures/effects')
  if n.endswith('/runtime.hepta'):need(len(a)==4470,'entire4470 aggregate')
  combined_relations.append(dict(path=n,before=pin(value),after=pin(final),whole_reverse_and_forward=True,reverse_operation_indices=steps,changed_functions=sorted(x.decode()for x in changed_functions)))
 for n in('entry','supervisor','machine','gate'):
  candidate=pairs[n][1]
  if n in('machine','gate'):candidate=candidate.replace(b'44442',b'44441').replace(b'210408',b'210404')
  if n=='machine':
   old_origin = b'profile["source_origin_index"] == {"bytes": 42712, "sha256": "b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}'
   new_origin = b'profile["source_origin_index"] == {"bytes": 23305, "sha256": "75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb"}'
   need(candidate.count(new_origin)==1 and pairs[n][0].count(old_origin)==1,'one exact whole source-origin binding correction')
   candidate=candidate.replace(new_origin,old_origin)
  need(pydefs(pairs[n][0])==pydefs(candidate),'all full original algorithms with only exact derived count literals and proven source-origin binding '+n)
 for n,allowed in [('ci',{'main'}),('restorer',{'main'}),('original3043',{'load_frozen'})]:
  b,a=map(pydefs,pairs[n]);need(set(b)==set(a)and all(b[k]==a[k]for k in b if k not in allowed),'exact source-only binding sites '+n)
 tree=symtable.symtable(pairs['ci'][1].decode(),'<driver>','exec');main=next(x for x in tree.get_children()if x.get_name()=='main')
 need(main.lookup('child').is_global()and not main.lookup('child').is_assigned(),'real global child callable remains unshadowed')
 frozen=parse(pairs['frozen'][1]);oldf=parse(pairs['frozen'][0]);reverted=copy.deepcopy(frozen);reverted['shared_ci_admission']=oldf['shared_ci_admission']
 need(reverted==oldf and frozen['population']==3043 and frozen['batches']==24 and frozen['children']==48 and frozen['resources']['worker_timeout_seconds']==1200 and frozen['resources']['outer_timeout_seconds']==1300,'all original3043 data and limits unchanged')
 def literal(raw,name):
  tree=ast.parse(raw);node=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets));return ast.literal_eval(node.value)
 need(literal(pairs['gate'][1],'CI_CONTROLLER_PINS')=={'cold':EXPECTED[PATHS['supervisor']],'machine':EXPECTED[PATHS['machine']]},'exact new65 and machine64 controller admission')
 wf=parse(raw['.github/workflows/current110-capacity-souget-zero.yml']);steps=wf['jobs']['cold-build']['steps']
 checkout=next(x for x in steps if x.get('uses','').startswith('actions/checkout@'))
 patterns=checkout['with']['sparse-checkout'].splitlines()
 need('/tools/current_runtime/materialize_current110_capacity_souget_zero.py'in patterns and '/runtime/current110_capacity_souget_zero/'in patterns,'exact isolated restorer and source checkout coverage')
 for step in steps:
  if step.get('id')in ('source','toolchain','native','machine','original3043-matching','original3043-canonical'):
   stage=step['id'];need(('unit=\"heptatorch-current110-'+stage+'-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}\"')in step['run'],'unchanged strict supervisor unit syntax '+stage)
   need('current110_capacity_souget_zero_ci.py'in step['run'],'explicit isolated driver '+stage)
 for label,row in frozen['original'].items():
  need(pin((root/row['path']).read_bytes())=={k:row[k]for k in ('bytes','sha256')},'all23 complete original3043 inputs '+label)
 source=[];total=0
 for n,expected in sorted(after['files'].items()):
  b=(pp/n).read_bytes();need(pin(b)==expected,'actual whole source member '+n);source.append({'path':n,**pin(b)});total+=len(b)
 need(plan['whole110_final_bytes']==total,'exact complete110 byte total')
 E=types.ModuleType('isolated_original_entry');E.__file__=str(root/PATHS['entry']);exec(compile(pairs['entry'][1],E.__file__,'exec'),E.__dict__)
 checked=E.check(E.load(pp));need(checked['status']=='PASS_COMPLETE110_SOURCE_ONLY'and not checked['native_tools_executed'],'actual complete source gate')
 B=types.ModuleType('formal_actual_source_builder');B.__file__=str(root/PATHS['activebuilder']);exec(compile(pairs['activebuilder'][1],B.__file__,'exec'),B.__dict__)
 sroot=pp/'source82/tools/current_runtime/source'
 def actual_source_read(path,sha):
  b=path.read_bytes();need(pin(b)['sha256']==sha,'entire actual source import-count input');return b
 runtime,units,summary=B.check_sources(parse(pairs['manifest'][1]),sroot,actual_source_read)
 external=sum(sum(c.decode()in u['imports']for c in B.CALL.findall(body))for row,raw_unit,u in units for body in u['definitions'].values())
 aggregate_calls=len(re.findall(rb'"function":"(\w+)"',runtime))
 need(external==26596 and aggregate_calls==51403 and len(units)==64 and summary['complete_core_bodies_matched']==4470,'independently recomputed complete64 imported and aggregate call counts')
 workflow=parse(raw['.github/workflows/current110-capacity-souget-zero.yml']);commands=0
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
 report=dict(schema='heptatorch.query-journal.formal-source-preflight.v1',status='PASS_SOURCE_AND_BINDINGS_ONLY',complete110=source,complete110_bytes=total,changed6=changed,unchanged104=104,combined_complete_source_relations=combined_relations,source_check=checked,complete_inverse_chains=len(pairs),full_inverse_steps=sum(len(x['steps'])for x in doc['files']),canonical_owner_direct_inverse=True,all14limits=after['original14_limits'],Bash_commands=commands,negative_controls=negatives,original3043_population=3043,measured_external_calls=external,aggregate_call_instructions=aggregate_calls,owners_external_calls=66,root_profile_metadata_corrected=True,full_native_or_original3043_qualification=None)
 q.output.parent.mkdir(parents=True,exist_ok=True)
 with q.output.open('xb')as f:f.write(enc(report))
 need(q.output.read_bytes()==enc(report),'whole preflight output')
 print(json.dumps({'status':report['status'],'report':pin(enc(report)),'negative_controls':len(negatives)},sort_keys=True))
if __name__=='__main__':main()
