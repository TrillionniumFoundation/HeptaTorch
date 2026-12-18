"""Full old refusal blocks plus E48 source/generator boundary controls.

No synthetic cold profile is used. The fixed historical refusal block receives
its explicitly reconstructed8c subject. The actual E48 source is checked by its
separate full producer and all actual policy/FE/resource executions.
"""
import ast,gzip,hashlib,json,stat,sys,textwrap,types
from pathlib import Path

def need(ok,message):
 if not ok:raise ValueError('E48 materializer controls: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,role):
 m=types.ModuleType(role);m.__file__=str(path);sys.modules[role]=m
 exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m

def main():
 root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
 P=root/'repository/tools/current_runtime/f64_factory3485_noalias_materializer_v1'
 D=load(P/'derive.py','E48_controls_derive');C=D.C
 before={str(p):C.pin(C.read(p)) for p in D.source_paths()}
 old=C.old('derive.py');bridge=C.old('dispatch_bridge.py');interface=load(P/'profile_interface.py','E48_profile_interface')
 source=C.read(Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/actual-source-controls-v1/source/aggregate.hepta'),C.SOURCE['sha256'])
 canonical=C.read(C.RESOURCE.parent/'basis/actual-canonical/repository/tools/current_runtime/source/runtime.hepta',C.CANONICAL['sha256'])
 parent,ancestry=C.chain(source,canonical,C.read)
 index=json.loads((root/'actual-generation-v3/index.json').read_bytes())
 compressed=(root/'actual-generation-v3/report.json.gz').read_bytes()
 need(len(compressed)==index['bytes'] and sha(compressed)==index['sha256'],'complete actual source-generation report')
 expanded=gzip.decompress(compressed)
 need(len(expanded)==index['uncompressed_bytes'] and sha(expanded)==index['uncompressed_sha256'],
      'complete generation report CRC/EOF and whole original actual result')
 generation=json.loads(expanded);del expanded,compressed
 certificate=generation['reports']['command']['complete_explicit_c755_parent_stage']['complete_actual_source_certificate']
 old_prepare=C.read(C.OLD/'basis/prepare_execution.py');old_command=C.read(C.OLD/'basis/command_routes.py')
 old_reproduced,old_inverse=old.derive_prepare_execution(old_prepare)
 need(old_reproduced==C.read(C.OLD/'prepare_execution.py'),'all15 original c755 edits and full0eed generator inverse')
 reproduced,new_inverse=D.derive_prepare_execution(old_reproduced)
 need(reproduced==C.read(P/'prepare_execution.py'),'all current whole materializer source edits')
 old_defs,new_defs=old.rewrite_module().definitions(old_reproduced),old.rewrite_module().definitions(reproduced)
 need(set(old_defs)==set(new_defs) and {n for n in old_defs if old_defs[n]!=new_defs[n]}=={'prepare'},
      'all original definitions and main/CLI preserved; only explicit prepare entry changes')
 fixed=Path(__file__).resolve().parent/'basis/controls.py';raw=fixed.read_bytes()
 need(len(raw)==14541 and hashlib.sha1(b'blob 14541\0'+raw).hexdigest()=='ed1c36378af0634085a1cd7de8be27bef1c6be36',
      'entire original published refusal producer')
 text=raw.decode()
 first=text[text.index('    negatives = []\n'):text.index('    original = load(package / "basis/command_routes.py"')]
 second=text[text.index('    empty = types.SimpleNamespace'):text.index('    generated_path = a.repository')]
 namespace=dict(need=need,sha=sha,types=types,source=parent,canonical=canonical,
   certificate=certificate,bridge=bridge,derive=old,old_prepare=old_prepare,old_command=old_command,interface=interface)
 # Both blocks are copied exactly, except removal of the common function indent.
 exec(compile(textwrap.dedent(first),str(fixed)+'#original-full-refusal-block','exec'),namespace)
 exec(compile(textwrap.dedent(second),str(fixed)+'#original-profile-refusal-block','exec'),namespace)
 negatives=namespace['negatives'];old_count=len(negatives)
 reject=namespace['reject']
 for label,value in [('truncated E48',source[:-1]),('historical8c substituted for E48',parent),
                     ('mutated actual E48 command',source.replace(b'fn command(',b'fn commanz(',1))]:
  reject(label,lambda value=value:C.chain(value,canonical,C.read))
 reject('wrong canonical whole source',lambda:C.chain(source,canonical[:-1],C.read))
 reject('whole c755 prior generator mutation',lambda:D.derive_prepare_execution(old_reproduced+b'\n'))
 policy=load(P/'policy_bridge.py','E48_policy_control');fe=load(P/'fe_bridge.py','E48_FE_control');rw=old.rewrite_module()
 original_policy=C.read(P/'basis/original-gates/source_policy_old.py')
 reject('original125127 full required loop removed',lambda:policy.derive(original_policy.replace(b'    for name, pin in policy["required_functions"].items():',b'    for name, pin in {}.items():'),rw))
 original_fe=C.read(C.OLD/'basis/fe_routes.py')
 reject('original FE99 selected population changed',lambda:fe.derive(original_fe.replace(b'len(requested) == 99',b'len(requested) == 98'),rw))
 gen=load(P/'generator_bridge.py','E48_generator_control')
 reject('Generator missing full current source function',lambda:gen.derive(b'def current_source():\n    return None\n',rw))
 G=Path(__file__).resolve().parent/'basis/generator'
 fixed_generator_blobs={'input-current-generator.py':'3cff8911946e00d68ae403c7fc68e795c894035c',
  'original-generator.py':'20be812703dbd619c7305c541762ad68fecd2a92',
  'original-derived-rewrite.py':'1c0ac4689fc751cca919b98e581e74d2f9522798',
  'original-metadata-projection.json':'581b700ce14749cafa2304a3d5c3ceae4973b792',
  'loader-source-inverse.json':'1d9a7a4bca728caf124c1b1508708208d8047f63',
  'full-generator-inverse.json':'5aa0d973e4d7267d2bae0eaa0453a54c441aa7ac',
  'report.json':'8421ab328a6f9e1a596df90a3685815b7c6271e7'}
 for name,expected in fixed_generator_blobs.items():
  raw=(G/name).read_bytes()
  need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==expected,'whole original Generator evidence: '+name)
 original_generator=(G/'original-generator.py').read_bytes()
 generator_input=(G/'input-current-generator.py').read_bytes()
 need(hashlib.sha1(b'blob '+str(len(generator_input)).encode()+b'\0'+generator_input).hexdigest()==
      '3cff8911946e00d68ae403c7fc68e795c894035c','entire real previous Generator input fixture')
 previous=json.loads((G/'full-generator-inverse.json').read_bytes())['files']['tests/current_runtime_generator_binding.py']
 restored=generator_input
 for stage in reversed(previous['stages'][:-1]):
  for edit in reversed(stage['replacements']):
   a,b=edit['after'].encode(),edit['before'].encode();need(restored.count(a)==1,'whole previous Generator stage inverse')
   restored=restored.replace(a,b,1)
 need(restored==original_generator,'every byte of the original full Generator recovered')
 generated,generator_proof=gen.derive(generator_input,rw)
 (out/'interface-only-generated-generator.py').write_bytes(generated)
 for label,a,b in [
  ('Generator source manifest role',"Path(actual['source_manifest']).parent","Path(actual['build_directory']).parent"),
  ('Generator original builder binding','read(path, inputs, BUILDER)','read(path, inputs)'),
  ('Generator actual profile argument','actual = current_admission.profile(bind)','actual = current_admission.profile(None)'),
  ('Generator function population',"manifest['runtime']['functions'] == 3485","manifest['runtime']['functions'] == 3484"),
  ('Generator unit population','len(names) == len(set(names)) == 30','len(names) == len(set(names)) == 29'),
  ('Generator current source API','def current_source(repository, inputs):','def current_source(repository):'),
  ('Generator loader namespace','"tools/current_runtime/successor_admission/runtime.py"','"tools/current_runtime/other/runtime.py"')]:
  need(generator_input.count(a.encode())==1,'one exact Generator refusal anchor')
  mutant=generator_input.replace(a.encode(),b.encode(),1)
  reject(label,lambda mutant=mutant:gen.derive(mutant,rw))
 C.dependencies(C.read)
 after={str(p):C.pin(C.read(p)) for p in D.source_paths()};need(before==after,'every complete production input unchanged')
 report=dict(status='PASS_ALL_RETAINED_AND_ADDITIONAL_MATERIALIZER_SOURCE_CONTROLS_ONLY',
  actual_source=C.SOURCE,explicit_historical_control_subject=C.PARENT,
  original_refusal_block=dict(bytes=len(first.encode()),sha256=sha(first.encode())),
  original_profile_block=dict(bytes=len(second.encode()),sha256=sha(second.encode())),
  retained_original_refusals=old_count,additional_refusals=len(negatives)-old_count,refusals=negatives,
  full_c755_generator_inverse=old_inverse,full_E48_generator_inverse=new_inverse,
  complete_Generator_interface_inverse=generator_proof,
  original_Generator_complete_evidence_git_pins=fixed_generator_blobs,
  original_Generator_source_wholly_restored=True,Generator_fixture_is_source_interface_only=True,
  Generator_actual_profile_or_execution_not_invented=True,
  actual_source_ancestry=ancestry,inputs_before=before,inputs_after=after,all_inputs_unchanged=True,
  actual_cold_profile_admitted=False,original206_materialized=False,original221_materialized=False,
  original33_source_gates_passed=False,full_original35_qualified=False,
  native_executed=False,Torch_executed=False,compiler_executed=False)
 data=C.encoded(report);(out/'report.json').write_bytes(data);need((out/'report.json').read_bytes()==data,'whole controls report readback')
 print(json.dumps(dict(status=report['status'],original=old_count,additional=len(negatives)-old_count,bytes=len(data),sha256=sha(data))))
if __name__=='__main__':main()
