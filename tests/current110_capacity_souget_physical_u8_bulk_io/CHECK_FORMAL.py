"""Verify complete isolated source/adapter inverses before the formal CI stages."""
import argparse,ast,copy,gzip,hashlib,json,re,subprocess,symtable,types
from pathlib import Path
EXPECTED={'.github/workflows/current110-capacity-souget-physical-u8-bulk-io.yml': {'bytes': 11820, 'sha256': 'd35e30ed386edac65041a43ad5417a75f9a3e39561b72d62602daae8a098b111'}, 'runtime/current110_capacity_souget_physical_u8_bulk_io/PROFILE.json': {'bytes': 28635, 'sha256': '1ad8afb0c5d8c41fd9d8b4b39b6d671ff8e4158aa641a393c78fc4692571b263'}, 'runtime/current110_capacity_souget_physical_u8_bulk_io/SOURCE_TRANSPLANT.json': {'bytes': 1953586, 'sha256': '7b0acde69b35860a6a9ed8c43f159c9fa75dace931344fa1859007227fdd08b2'}, 'runtime/current110_capacity_souget_physical_u8_bulk_io/source82/tools/current_runtime/build.py': {'bytes': 18797, 'sha256': '96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051'}, 'runtime/current110_capacity_souget_physical_u8_bulk_io/source82/tools/current_runtime/source/manifest.json': {'bytes': 12283, 'sha256': '48cbc0dd3a555359fe87a0beef2777bff52dc47686fa2adfbfaff93b79d7156f'}, 'runtime/current110_capacity_souget_physical_u8_bulk_io/source82/tools/current_runtime/source/units/owners.hepta': {'bytes': 47552, 'sha256': 'fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'}, 'runtime/current110_capacity_souget_physical_u8_bulk_io/source82/tools/current_runtime/source/units/scan3920v1_00.hepta': {'bytes': 357766, 'sha256': '5286e3b17bb39a98f596ec4a3704a4857288734a2b3e04eaa10266507234cc3c'}, 'runtime/current110_capacity_souget_physical_u8_bulk_io/source82/tools/current_runtime/source/units/scan3920v1_25.hepta': {'bytes': 476384, 'sha256': 'f03abab4674cc2f0dc3290787a1d3d5aee502a8178803f95252391fa0418a325'}, 'runtime/current110_capacity_souget_physical_u8_bulk_io/tools/current_runtime/build.py': {'bytes': 18797, 'sha256': 'e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c'}, 'runtime/current110_capacity_souget_physical_u8_bulk_io/tools/stack_budget/inspect_stack.py': {'bytes': 4962, 'sha256': '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'}, 'tests/current110_capacity_souget_physical_u8_bulk_io/FROZEN_INPUTS.json': {'bytes': 7528, 'sha256': '8acaf1810c31feaa5b30f1bfc505d0f0500e3e13f34dc12a4cd9db2d1bf7b5d2'}, 'tests/current110_capacity_souget_physical_u8_bulk_io/test_adapter.py': {'bytes': 26367, 'sha256': '60c6d16d97066ec7a290167d4664595972d4d53cb4d789409141490410371d65'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io.py': {'bytes': 11424, 'sha256': '7bc1307f494267d7a8331b8d1cbfacb251fbd0da4311e769ba05827b8cd5e336'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/CAPACITY_COMPLETE_FUNCTION_INVERSE.json': {'bytes': 20533, 'sha256': 'cbcc34f42fbbbd4ed2d2aa17f7c623cbd44566ce7ada96edaf01bb217c6df155'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/CI_ADMISSION.py': {'bytes': 34409, 'sha256': '78b65763efbb45ce6c3d0004b4858fa82f73b48dd6340c3c8d81fd82a68cb10b'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/COMPLETE_OVERLAY_INVERSES.json.gz': {'bytes': 1029910, 'sha256': '78c54a754223d2407a152fb32b1c8a17ec472378afa0a947da742bd44dbdde2a'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/OWNERS_V9_COMPLETE_RELATION.json': {'bytes': 70572, 'sha256': '75e1a4a472fc48e5f0e4f53cb1175b909a3942359f3f724ad9776fb106a6a42b'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/ROOT_PROFILE_METADATA_RELATION.json': {'bytes': 61822, 'sha256': '53c4245b1ed5edf8580ce869f7e7c478acae94e736af51b0d4f4b3be758ce0cd'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/SOUGET_COMPLETE_FUNCTION_INVERSE.json': {'bytes': 4736, 'sha256': '64f7ab7f9a350bfe4e4bbbdc5fb3a096e204eefd8c3b9cc7f01d60e3ec1c1ad3'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/VIEW_COMPLETE_FUNCTION_INVERSE.json': {'bytes': 10849, 'sha256': '02882395141692b46576a13a09fa6f1b823388308e84bca0bfbbd1f60a022cdc'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_ci.py': {'bytes': 66530, 'sha256': 'e1ad872f8874bc2c0336904cfa010033cc8e66a854c539779dff451b357d16de'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_machine64.py': {'bytes': 42303, 'sha256': '66c850816b432e52a9f9cf7298fe35d74fa682591de28ae852796f7bbe08a0c5'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_original3043.py': {'bytes': 36590, 'sha256': '449796645852512d62b25b0ee960594ec46fac57a80a7fd5c6d4af4d76a0dd7e'}, 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_supervised65.py': {'bytes': 21985, 'sha256': 'd1f9019fbb55d20ac065e207fc0f4af9a1769087c0a553877de172a16ea83046'}, 'tools/current_runtime/materialize_current110_capacity_souget_physical_u8_bulk_io.py': {'bytes': 14384, 'sha256': '74169ff019eb89b6aefdfa5c45eaf5b2bed095423ab7b7011d40f7a9113e4e4e'}}
ORIGINAL={'ci': {'bytes': 66111, 'sha256': 'cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f'}, 'profile': {'bytes': 21724, 'sha256': 'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'}, 'entry': {'bytes': 11424, 'sha256': '8a85e0296fdfbd37f467ce9e61ea79281e7e1a718a61e79ca6f545c9d1493b91'}, 'supervisor': {'bytes': 21946, 'sha256': '45ce70d185cc288d6c6b36d8c1afd7974f6787b35f2dcb88504f96f857d88ca7'}, 'machine': {'bytes': 42267, 'sha256': '0301168f3872e660b241867c6f79d4e309f122bd44947ebe9a696e10d61bdb97'}, 'gate': {'bytes': 34307, 'sha256': '350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0'}, 'original3043': {'bytes': 36567, 'sha256': 'a8cebfa4f0afd4dc88d6d8b3b6bd038f8830148f8f358ba5011a9e104aa6fd74'}, 'frozen': {'bytes': 7499, 'sha256': '9452a4f642076023c9b247e8c311a5d5b60003f8cbfd41f7f3c4bdbdc09b8bcc'}, 'builder': {'bytes': 18797, 'sha256': '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'}, 'activebuilder': {'bytes': 18797, 'sha256': '1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717'}, 'manifest': {'bytes': 12266, 'sha256': 'b7455ef2f2eba3ad231f137bf2e482c9f7af500cc712dc77028525940fb37a3b'}, 'restorer': {'bytes': 14204, 'sha256': 'f5c5e4d37be6fb30fd350054ea07cd6df84b2aa75ee9d0354852112bf85ff9c3'}, 'transplant': {'bytes': 1744480, 'sha256': 'f97af9ffe5545e7783d4f241d9a7f49ea7f5db4ac4271467620185ea3aee9491'}, 'test3043': {'bytes': 26331, 'sha256': 'cc00efe2da95d68384bd386acc63f44de743241f19019ffa224165f7ee5f4ea6'}}
INVERSE={'bytes': 1029910, 'sha256': '78c54a754223d2407a152fb32b1c8a17ec472378afa0a947da742bd44dbdde2a'}
PATHS={'builder': 'runtime/current110_capacity_souget_physical_u8_bulk_io/source82/tools/current_runtime/build.py', 'activebuilder': 'runtime/current110_capacity_souget_physical_u8_bulk_io/tools/current_runtime/build.py', 'manifest': 'runtime/current110_capacity_souget_physical_u8_bulk_io/source82/tools/current_runtime/source/manifest.json', 'profile': 'runtime/current110_capacity_souget_physical_u8_bulk_io/PROFILE.json', 'transplant': 'runtime/current110_capacity_souget_physical_u8_bulk_io/SOURCE_TRANSPLANT.json', 'entry': 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io.py', 'supervisor': 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_supervised65.py', 'machine': 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_machine64.py', 'gate': 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/CI_ADMISSION.py', 'frozen': 'tests/current110_capacity_souget_physical_u8_bulk_io/FROZEN_INPUTS.json', 'original3043': 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_original3043.py', 'ci': 'tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io_ci.py', 'restorer': 'tools/current_runtime/materialize_current110_capacity_souget_physical_u8_bulk_io.py', 'test3043': 'tests/current110_capacity_souget_physical_u8_bulk_io/test_adapter.py'}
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
 compressed=raw['tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/COMPLETE_OVERLAY_INVERSES.json.gz'];need(pin(compressed)==INVERSE,'complete inverse envelope')
 decoder=__import__('zlib').decompressobj(16+15);d=decoder.decompress(compressed,16000001);d+=decoder.flush()
 need(len(d)<=16000000 and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'one whole bounded inverse gzip')
 doc=parse(d);pairs=check_chains(doc)
 before=json.loads(pairs['profile'][0]);after=json.loads(pairs['profile'][1]);pp=root/'runtime/current110_capacity_souget_physical_u8_bulk_io'
 need(len(before['files'])==len(after['files'])==110 and set(before['files'])==set(after['files']),'complete110 closed population')
 changed=[n for n in after['files']if after['files'][n]!=before['files'][n]]
 need(set(changed)=={'source82/tools/current_runtime/source/units/owners.hepta','source82/tools/current_runtime/source/manifest.json','source82/tools/current_runtime/build.py','source82/tools/current_runtime/source/runtime.hepta','source82/tools/current_runtime/source/units/scan3920v1_00.hepta','source82/tools/current_runtime/source/units/scan3920v1_25.hepta'},'exact six source files')
 need(after['original14_limits']==before['original14_limits']and len(after['original14_limits'])==14,'all14 immutable limits')
 need(before['source_counts']==dict(functions=4470,blocks=44441,instructions=210404,units_planned=64)and after['source_counts']==dict(functions=4470,blocks=44444,instructions=210372,units_planned=64)and after['expected_native_sha256']is None and not after['runtime_qualified'],'complete source counts and unbound image')
 need(all(after['files'][n]==before['files'][n]for n in after['files']if n.startswith(('client14/','canonical-client14/'))),'all28 clients unchanged')
 # Exact canonical20509 -> Owner-v9 direct edit is contained in the complete transplant.
 oldplan=json.loads(pairs['transplant'][0]);plan=json.loads(pairs['transplant'][1])
 need(plan['operations'][:58]==oldplan['operations']and len(plan['operations'])==67,'all original58 plus exact9 full source edits')
 ownerstep=plan['operations'][58];ob=ownerstep['old_utf8'].encode();nb=ownerstep['new_utf8'].encode()
 need(ownerstep['path']=='source82/tools/current_runtime/source/units/owners.hepta'and ownerstep['offset']==0 and pin(ob)=={'bytes':20509,'sha256':'7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'}and pin(nb)=={'bytes': 47552, 'sha256': 'fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'},'direct canonical whole owner source inverse')
 O,N=hia(ob),hia(nb);need(set(N)-set(O)=={b'owner_inspect_journal_transfer',b'owner_inspect_fast_query'}and set(O)<=set(N),'exact two new helpers')
 need(all(N[n]==O[n]for n in O if n!=b'step_impl'),'all other original owner callable bodies unchanged')
 need(re.findall(rb'^export .*$',ob,re.M)==re.findall(rb'^export .*$',nb,re.M),'full original exports')
 # Reconstruct each complete aggregate/provider parent from the actual endpoint.
 relation=parse(raw['tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/SOUGET_COMPLETE_FUNCTION_INVERSE.json'])
 obody,nbody=(relation[k]['whole_utf8'].encode()for k in('before','after'))
 need(pin(obody)=={'bytes':813,'sha256':'a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4'}and pin(nbody)=={'bytes':3148,'sha256':'105cfe28855064e4aa5bcb9b93ef0067901f9a5cf338831822612dff1064d8a1'},'exact modeled so_uget replacement')
 view=parse(raw['tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/VIEW_COMPLETE_FUNCTION_INVERSE.json'])
 ov,nv=(view[k]['whole_utf8'].encode()for k in('before','after'))
 need(pin(ov)==dict(bytes=2793,sha256='07bd436c18f9a559c0060aeb8637793692e4ce7144ca3223a12cb53c9d754a5c')and pin(nv)==dict(bytes=6916,sha256='e4e0539acec1b33c31ff96e0d546ebfe093745a4ba6d7020d972aef3dcb448a8'),'exact modeled view replacement')
 # Preserve the complete already-correct root profile without altering its metadata.
 meta=parse(raw['tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/ROOT_PROFILE_METADATA_RELATION.json'])
 root_raw=meta['before']['whole_utf8'].encode();formal_raw=meta['after']['whole_utf8'].encode()
 need(pin(root_raw)==dict(bytes=28635,sha256='1ad8afb0c5d8c41fd9d8b4b39b6d671ff8e4158aa641a393c78fc4692571b263')and root_raw==formal_raw==pairs['profile'][1]and meta['changed_fields']=={},'whole root and formal profile byte identity')
 root_profile=parse(root_raw)
 need(root_profile['source_derivation']['current_external_calls']==26588 and root_profile['source_derivation']['aggregate_call_instructions']==51403 and root_profile['source_derivation']['owners_external_calls']==58,'all original correct root call metadata')
 owner_relation=parse(raw['tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/OWNERS_V9_COMPLETE_RELATION.json'])
 need(owner_relation['before']['whole_utf8'].encode()==ob and owner_relation['after']['whole_utf8'].encode()==nb,'full direct Owner-v9 relation')
 imports=set(re.findall(rb'^fn (\w+)\([^\n]* external\(\)',nb,re.M))
 need(sum(x in imports for x in re.findall(rb'"function":"(\w+)"',nb))==58,'actual Owner58 imported calls')
 capacity=parse(raw['tools/current_runtime/current110_capacity_souget_physical_u8_bulk_io/CAPACITY_COMPLETE_FUNCTION_INVERSE.json'])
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
  if n in('machine','gate'):candidate=candidate.replace(b'44444',b'44441').replace(b'210372',b'210404')
  if n=='machine':
   old_origin=b'profile["source_origin_index"] == {"bytes": 42712, "sha256": "b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}'
   new_origin=b'profile["source_origin_index"] == {"bytes": 23305, "sha256": "75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb"}'
   need(candidate.count(new_origin)==1 and pairs[n][0].count(old_origin)==1,'one proved entire source-origin identity')
   candidate=candidate.replace(new_origin,old_origin)
  need(pydefs(pairs[n][0])==pydefs(candidate),'all full original algorithms with only exact derived count literals and proven source-origin identity '+n)
 for n,allowed in [('ci',{'main'}),('restorer',{'main'}),('original3043',{'load_frozen'})]:
  b,a=map(pydefs,pairs[n]);need(set(b)==set(a)and all(b[k]==a[k]for k in b if k not in allowed),'exact source-only binding sites '+n)
 tree=symtable.symtable(pairs['ci'][1].decode(),'<driver>','exec');main=next(x for x in tree.get_children()if x.get_name()=='main')
 need(main.lookup('child').is_global()and not main.lookup('child').is_assigned(),'real global child callable remains unshadowed')
 frozen=parse(pairs['frozen'][1]);oldf=parse(pairs['frozen'][0]);reverted=copy.deepcopy(frozen);reverted['shared_ci_admission']=oldf['shared_ci_admission']
 need(reverted==oldf and frozen['population']==3043 and frozen['batches']==24 and frozen['children']==48 and frozen['resources']['worker_timeout_seconds']==1200 and frozen['resources']['outer_timeout_seconds']==1300,'all original3043 data and limits unchanged')
 def literal(raw,name):
  tree=ast.parse(raw);node=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets));return ast.literal_eval(node.value)
 need(literal(pairs['gate'][1],'CI_CONTROLLER_PINS')=={'cold':EXPECTED[PATHS['supervisor']],'machine':EXPECTED[PATHS['machine']]},'exact new65 and machine64 controller admission')
 wf=parse(raw['.github/workflows/current110-capacity-souget-physical-u8-bulk-io.yml']);steps=wf['jobs']['cold-build']['steps']
 checkout=next(x for x in steps if x.get('uses','').startswith('actions/checkout@'))
 patterns=checkout['with']['sparse-checkout'].splitlines()
 need('/tools/current_runtime/materialize_current110_capacity_souget_physical_u8_bulk_io.py'in patterns and '/runtime/current110_capacity_souget_physical_u8_bulk_io/'in patterns,'exact isolated restorer and source checkout coverage')
 for step in steps:
  if step.get('id')in ('source','toolchain','native','machine','original3043-matching','original3043-canonical'):
   stage=step['id'];need(('unit=\"heptatorch-current110-'+stage+'-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}\"')in step['run'],'unchanged strict supervisor unit syntax '+stage)
   need('current110_capacity_souget_physical_u8_bulk_io_ci.py'in step['run'],'explicit isolated driver '+stage)
 for label,row in frozen['original'].items():
  need(pin((root/row['path']).read_bytes())=={k:row[k]for k in ('bytes','sha256')},'all23 complete original3043 inputs '+label)
 source=[];total=0
 for n,expected in sorted(after['files'].items()):
  b=(pp/n).read_bytes();need(pin(b)==expected,'actual whole source member '+n);source.append({'path':n,**pin(b)});total+=len(b)
 need(plan['whole110_final_bytes']==total,'exact complete110 byte total')
 E=types.ModuleType('isolated_original_entry');E.__file__=str(root/PATHS['entry']);exec(compile(pairs['entry'][1],E.__file__,'exec'),E.__dict__)
 source_context=E.load(pp);checked=E.check(source_context);need(checked['status']=='PASS_COMPLETE110_SOURCE_ONLY'and not checked['native_tools_executed'],'actual complete source gate')
 # Execute the exact machine64 entry condition against the actual complete source context.
 mtree=ast.parse(pairs['machine'][1]);message='fixed canonical compact8 source and original14 limits'
 calls=[n for n in ast.walk(mtree)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='need'and len(n.args)==2 and isinstance(n.args[1],ast.Constant)and n.args[1].value==message]
 need(len(calls)==1 and isinstance(calls[0].args[0],ast.BoolOp)and isinstance(calls[0].args[0].op,ast.And)and len(calls[0].args[0].values)==4,'one complete original four-part machine entry condition')
 call=calls[0];helper=next(n for n in mtree.body if isinstance(n,ast.FunctionDef)and n.name=='need')
 def actual_condition(profile,entry_profile):
  namespace=dict(profile=profile,E=types.SimpleNamespace(EXPECTED_PROFILE=entry_profile),EXPECTED_PROFILE=literal(pairs['machine'][1],'EXPECTED_PROFILE'),EXPECTED_LIMITS=literal(pairs['machine'][1],'EXPECTED_LIMITS'))
  exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(helper)],type_ignores=[])),'<actual-machine64-helper>','exec'),namespace)
  bits=[eval(compile(ast.Expression(copy.deepcopy(n)),'<actual-machine64-component>','eval'),namespace)for n in call.args[0].values]
  try:eval(compile(ast.Expression(copy.deepcopy(call)),'<actual-machine64-whole-condition>','eval'),namespace)
  except AssertionError as error:
   need(str(error)==message,'exact original machine rejection');return dict(accepted=False,components=bits,error=str(error))
  return dict(accepted=True,components=bits,error=None)
 positive=actual_condition(copy.deepcopy(source_context['profile']),copy.deepcopy(E.EXPECTED_PROFILE));need(positive['accepted']and positive['components']==[True]*4,'actual complete110 source passes every original machine entry conjunct')
 entry_negatives=[]
 def reject_entry(label,group,key,value,component):
  p=copy.deepcopy(source_context['profile']);entry=copy.deepcopy(E.EXPECTED_PROFILE)
  if group=='entry':entry[key]=value
  elif group=='whole-origin':p['source_origin_index']=value
  else:p[group][key]=value
  actual=actual_condition(p,entry);bits=[True]*4;bits[component]=False
  need(not actual['accepted']and actual['components']==bits,'strict actual machine entry rejection '+label);entry_negatives.append(dict(label=label,component=component,result=actual))
 reject_entry('entry profile bytes','entry','bytes',E.EXPECTED_PROFILE['bytes']+1,0);reject_entry('entry profile digest','entry','sha256','0'*64,0)
 for k,v in source_context['profile']['source_counts'].items():reject_entry('source count '+k,'source_counts',k,v+1,1)
 reject_entry('extra source count','source_counts','extra',0,1)
 origin=source_context['profile']['source_origin_index'];reject_entry('origin bytes','source_origin_index','bytes',origin['bytes']+1,2);reject_entry('origin digest','source_origin_index','sha256','0'*64,2);reject_entry('extra origin key','source_origin_index','extra',0,2)
 reject_entry('previous incorrect complete origin','whole-origin',None,dict(bytes=42712,sha256='b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'),2)
 for k,v in source_context['profile']['original14_limits'].items():reject_entry('original limit '+k,'original14_limits',k,v+1,3)
 reject_entry('extra original limit','original14_limits','extra',0,3);need(len(entry_negatives)==26,'all26 strict source and limit rejection controls')
 condition_proof=dict(machine_controller=pin(pairs['machine'][1]),entry_controller=pin(pairs['entry'][1]),complete_condition=ast.get_source_segment(pairs['machine'][1].decode(),call),positive=positive,negative_controls=entry_negatives,all110_source_context_checked=True,fresh65_report_or_machine_products_executed=False,machine64_qualification=None)

 B=types.ModuleType('formal_actual_source_builder');B.__file__=str(root/PATHS['activebuilder']);exec(compile(pairs['activebuilder'][1],B.__file__,'exec'),B.__dict__)
 sroot=pp/'source82/tools/current_runtime/source'
 def actual_source_read(path,sha):
  b=path.read_bytes();need(pin(b)['sha256']==sha,'entire actual source import-count input');return b
 runtime,units,summary=B.check_sources(parse(pairs['manifest'][1]),sroot,actual_source_read)
 external=sum(sum(c.decode()in u['imports']for c in B.CALL.findall(body))for row,raw_unit,u in units for body in u['definitions'].values())
 aggregate_calls=len(re.findall(rb'"function":"(\w+)"',runtime))
 need(external==26588 and aggregate_calls==51403 and len(units)==64 and summary['complete_core_bodies_matched']==4470,'independently recomputed complete64 imported and aggregate call counts')
 workflow=parse(raw['.github/workflows/current110-capacity-souget-physical-u8-bulk-io.yml']);commands=0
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
 report=dict(schema='heptatorch.query-journal.formal-source-preflight.v1',status='PASS_SOURCE_AND_BINDINGS_ONLY',complete110=source,complete110_bytes=total,changed6=changed,unchanged104=104,combined_complete_source_relations=combined_relations,source_check=checked,machine_entry_condition_rehearsal=condition_proof,complete_inverse_chains=len(pairs),full_inverse_steps=sum(len(x['steps'])for x in doc['files']),canonical_owner_direct_inverse=True,all14limits=after['original14_limits'],Bash_commands=commands,negative_controls=negatives,original3043_population=3043,measured_external_calls=external,aggregate_call_instructions=aggregate_calls,owners_external_calls=58,root_profile_metadata_corrected=False,root_profile_byte_identical=True,full_native_or_original3043_qualification=None)
 q.output.parent.mkdir(parents=True,exist_ok=True)
 with q.output.open('xb')as f:f.write(enc(report))
 need(q.output.read_bytes()==enc(report),'whole preflight output')
 print(json.dumps({'status':report['status'],'report':pin(enc(report)),'negative_controls':len(negatives)},sort_keys=True))
if __name__=='__main__':main()
