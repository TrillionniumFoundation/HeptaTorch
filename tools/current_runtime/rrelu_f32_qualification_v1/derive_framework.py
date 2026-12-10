"""Explicit whole-file edits from the complete GELU qualification framework."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=Path('/tmp/heptatorch-96be4b2d4f31-gelu-qualification')
proof={}
def sha(b):return hashlib.sha256(b).hexdigest()
class Edit:
 def __init__(self,name,target=None):
  self.name=target or name;self.old=(ORIGINAL/name).read_bytes();self.raw=self.old;self.edits=[]
  self.path='tools/current_runtime/gelu_f32_qualification_v2/'+name
 def replace(self,before,after,count=None):
  before=before.encode();after=after.encode();n=self.raw.count(before)
  assert n and(count is None or n==count),(self.name,before,n,count)
  start=0
  for _ in range(n):
   i=self.raw.index(before,start);self.edits.append(dict(after_byte_offset=i,before=before.decode(),after=after.decode()));self.raw=self.raw[:i]+after+self.raw[i+len(before):];start=i+len(after)
  return self
 def finish(self):
  if self.name.endswith('.py'):compile(self.raw,self.name,'exec',dont_inherit=True,optimize=0)
  restored=self.raw
  for row in reversed(self.edits):
   i=row['after_byte_offset'];b=row['before'].encode();a=row['after'].encode();assert restored[i:i+len(a)]==a;restored=restored[:i]+b+restored[i+len(a):]
  assert restored==self.old
  (HERE/self.name).write_bytes(self.raw)
  proof[self.name]=dict(original_path=self.path,original_bytes=len(self.old),original_sha256=sha(self.old),derived_sha256=sha(self.raw),edits=self.edits)
 def identity(self):
  assert b'GELU'in self.raw or b'gelu'in self.raw
  for before,after in [('GELU','RReLU'),('gelu','rrelu')]:
   if before.encode()in self.raw:self.replace(before,after)
  return self

def producer():
 e=Edit('qualify.py').identity()
 for a,b in [('5430','1754'),('5442','1826'),('10860','3508'),('34 refusals','100 refusals'),('86 lifetimes','116 lifetimes'),('all86','all116')]:e.replace(a,b)
 e.replace("HERE / 'controls.py'","HERE / 'native_controls.py'").replace("['controls.py']","['native_controls.py']")
 e.replace("HERE / 'resources.py'","HERE / 'native_resources.py'").replace("['resources.py']","['native_resources.py']")
 e.replace('cases.summary(rows)','cases.summary()')
 e.replace("    rows = cases.cases()", "    reference_gate = common.load(HERE / 'reference_gate.py', 'rrelu_frozen_reference_gate', contract['local_inputs']['reference_gate.py'])\n    reference_controls = common.load(HERE / 'reference_controls.py', 'rrelu_frozen_reference_controls', contract['local_inputs']['reference_controls.py'])\n    generator = common.load(HERE / 'generator.py', 'rrelu_owned_generator_adapter', contract['local_inputs']['generator.py'])\n    study = common.load(HERE / 'reference_study.py', 'rrelu_original_reference_study', contract['local_inputs']['reference_study.py'])\n    study_helper = common.load(HERE / 'tensor_reference_helpers.py', 'rrelu_original_tensor_helpers', contract['local_inputs']['tensor_reference_helpers.py'])\n    rows = cases.cases()",1)
 e.replace('controls.specifications()', 'reference_controls.specifications()')
 e.replace('args.complete_reference_directory, cases, gate, frozen)', 'args.complete_reference_directory, cases, reference_gate, frozen)',1)
 e.replace('    study = cases.study()\n','',1)
 e.replace('gate, controls, extra, profile_module, reference_module, study,', 'gate, controls, extra, profile_module, reference_module, study, study_helper, reference_gate, reference_controls, generator,',1)
 e.replace('extra=extra, study=study, fixed_reference=fixed_reference)', 'extra=extra, study=study, study_helper=study_helper, reference_gate=reference_gate, reference_controls=reference_controls, generator=generator, fixed_reference=fixed_reference)',1)
 e.replace("        strict, q, ctx, gate = (state[k] for k in ('strict', 'q', 'ctx', 'gate'))", "        strict, q, ctx, gate = (state[k] for k in ('strict', 'q', 'ctx', 'gate'))\n        reference_gate, reference_controls = state['reference_gate'], state['reference_controls']",1)
 e.replace("gate.observe(torch, strict, case, state['study'],", "reference_gate.observe(torch, strict, case, state['study'], state['study_helper'],",1)
 e.replace("gate.observe_rejections(torch, strict, state['rejections'], state['study'],", "reference_gate.observe_rejections(torch, strict, state['rejections'], state['study'], state['study_helper'],",1)
 e.replace('controls.observe_lifecycle(torch, strict)', 'reference_controls.observe_lifecycle(torch, strict, reference_gate)',1)
 start=e.raw.decode().index("            for approximate in ('none', 'tanh'):")
 end=e.raw.decode().index('            custody = strict.finish_oracle',start)
 old=e.raw.decode()[start:end]
 new=old.replace("for approximate in ('none', 'tanh'):","for training in (False, True):\n                mode = 'training' if training else 'inference'").replace('approximate','mode')
 new=new.replace('controls.resource_reference(torch, strict, mode)',"reference_controls.resource_reference(torch, strict, reference_gate, training, 'forward')")
 new=new.replace("state['extra'].backward_resource_reference(torch, strict, mode)","reference_controls.resource_reference(torch, strict, reference_gate, training, 'backward')")
 new=new.replace('controls.forward_resource(torch, native, ctx, resource_directory, mode)','controls.forward_resource(state, torch, native, ctx, resource_directory, training)')
 new=new.replace("state['extra'].backward_resource(state, torch, native, resource_directory, counters, mode)","state['extra'].backward_resource(state, torch, native, resource_directory, counters, training)")
 e.replace(old,new,1)
 e.replace('numerical_checks=counters,','numerical_checks=counters, complete_rng_checks=state[\'rng_checks\'],',1)
 e.replace('raw_F32_words_exact=True, finite_relative_tolerance=0,', 'raw_F32_words_exact=True, complete_5056_byte_rng_states=True, exact_saved_training_noise_words=True, inference_uninitialized_noise_words_not_compared=True, finite_relative_tolerance=0,',1)
 e.finish()

def reader():
 e=Edit('read_record.py').identity()
 for a,b in [('5430','1754'),('5442','1826'),('10860','3508'),("['lifecycle_cases'] == 86","['lifecycle_cases'] == 116"),("['rejection_cases'] == 34","['rejection_cases'] == 100"),('lifecycle_cases=86','lifecycle_cases=116'),('rejection_cases=34','rejection_cases=100'),('all34','all100'),('all86','all116'),('len(rejections) == 34','len(rejections) == 100'),("'rejection-native', 34, 0","'rejection-native', 100, 0"),("'lifecycle-native', 86, 0","'lifecycle-native', 116, 0")]:e.replace(a,b)
 e.replace('3ae3497f081028d42697e1e916fd88dcad86facea6d18bb5715a7dfbe307ed5b','931f2e6fd8624b145a6a822a94639778d8e3fe22b39099a8ed59084e02e20c87',1)
 e.replace("HERE / 'controls.py'","HERE / 'native_controls.py'").replace("['controls.py']","['native_controls.py']")
 e.replace("HERE / 'resources.py'","HERE / 'native_resources.py'").replace("['resources.py']","['native_resources.py']")
 e.replace("        helper = load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',", "        reference_gate = load(HERE / 'reference_gate.py', 'rrelu_replayed_reference_gate', contract['local_inputs']['reference_gate.py'])\n        reference_controls = load(HERE / 'reference_controls.py', 'rrelu_replayed_reference_controls', contract['local_inputs']['reference_controls.py'])\n        generator = load(HERE / 'generator.py', 'rrelu_replayed_generator', contract['local_inputs']['generator.py'])\n        helper = load(ROOT / 'tools/current_runtime/empty_saved_view_lifetime/qualify.py',",1)
 e.replace('cases_module, gate, frozen)', 'cases_module, reference_gate, frozen)',1)
 e.replace('cases_module.summary(cases)','cases_module.summary()',1)
 e.replace('controls.specifications()', 'reference_controls.specifications()',1)
 e.replace('compare=gate.compare, check_result=gate.check_result)', 'compare=gate.compare, check_result=gate.check_result, generator=generator, reference_gate=reference_gate, reference_controls=reference_controls, fixed_reference=fixed_reference)',1)
 e.replace('        counters = gate.counter()','        counters = gate.counter()\n        controls.configure(state, counters)',1)
 e.replace('gate.verify_frozen_reference(', 'reference_gate.verify_frozen_reference(',1)
 e.replace('rrelu-resource-none','rrelu-resource-inference').replace('rrelu-backward-resource-none','rrelu-backward-resource-inference')
 e.replace('rrelu-resource-tanh','rrelu-resource-training').replace('rrelu-backward-resource-tanh','rrelu-backward-resource-training')
 e.replace('resource-none-native','resource-inference-native').replace('resource-tanh-native','resource-training-native')
 e.replace("'none', 'resource'","'inference', 'resource'").replace("'none', 'backward-resource'","'inference', 'backward-resource'")
 e.replace("'tanh', 'resource'","'training', 'resource'").replace("'tanh', 'backward-resource'","'training', 'backward-resource'")
 e.replace('approximate','mode')
 e.replace("result['mode'] == mode", "result['training'] is (mode == 'training')",1)
 e.replace("        need(counters == report['numerical_checks'],", "        need(state['rng_checks'] == report['complete_rng_checks'], 'all complete Generator states and initial seed checks replay exactly')\n        need(counters == report['numerical_checks'],",1)
 e.replace('complete_numerical_checks=counters,','complete_numerical_checks=counters, complete_rng_checks=state[\'rng_checks\'],',1)
 e.replace("and report['whole_Owner_audits_at_all_matrix_phases'] is True", "and report['whole_Owner_audits_at_all_matrix_phases'] is True\n             and report['complete_5056_byte_rng_states'] is report['exact_saved_training_noise_words'] is report['inference_uninitialized_noise_words_not_compared'] is True",1)
 e.finish()

def bridges():
 for name in ('project.py','framework_controls.py'):
  e=Edit(name).identity()
  if name=='project.py':
   e.replace('import hashlib\n','import base64\nimport hashlib\n',1)
   e.replace('    return rows\n',"""    controls = json.loads((HERE / 'runtime-validation-derivation.json').read_bytes())
    checker_path = HERE / 'runtime-validation-verify.py'
    checker_raw = checker_path.read_bytes()
    need(sha(checker_raw) == record['local_inputs']['runtime-validation-verify.py'] == controls['verification_source_sha256'], 'complete lifecycle/resource inverse verifier')
    spec = importlib.util.spec_from_file_location('rrelu_complete_lifetime_source_inverse', checker_path)
    checker = importlib.util.module_from_spec(spec)
    exec(compile(checker_raw, str(checker_path), 'exec', dont_inherit=True, optimize=0), checker.__dict__)
    for entry in controls['files']:
        checker.verify_source(entry, (HERE / entry['derived_file']).read_bytes())
        original_path = ROOT / entry['original_repository_path']
        original_raw = original_path.read_bytes()
        need(sha(original_raw) == entry['original_sha256'] and original_raw == base64.b64decode(entry['original_base64'], validate=True), 'complete original lifecycle/resource template physically read')
        need(original_path not in rows or rows[original_path] == original_raw, 'one original lifecycle/resource source identity')
        rows[original_path] = original_raw
    return rows
""",1)
  e.finish()
 e=Edit('source_protocol.py');e.finish()
 e=Edit('run.py').identity()
 for a,b in [('5430','1754'),('lifecycle_cases=86','lifecycle_cases=116'),('rejection_cases=34','rejection_cases=100')]:e.replace(a,b)
 e.replace("and native_report['repeat_backwards'] == 1754 and native_report['raw_F32_words_exact'] is True,", "and native_report['repeat_backwards'] == 1754 and native_report['raw_F32_words_exact'] is True\n             and native_report['complete_5056_byte_rng_states'] is True and native_report['complete_rng_checks']['states'] > 0,",1)
 e.replace("and replay_report['repeat_backwards'] == 1754 and replay_report['raw_F32_words_exact'] is True,", "and replay_report['repeat_backwards'] == 1754 and replay_report['raw_F32_words_exact'] is True\n             and replay_report['complete_rng_checks'] == native_report['complete_rng_checks'],",1)
 e.finish()

def source_controls():
 e=Edit('source_controls.py').identity()
 for a,b in [('3ae3497f081028d42697e1e916fd88dcad86facea6d18bb5715a7dfbe307ed5b','931f2e6fd8624b145a6a822a94639778d8e3fe22b39099a8ed59084e02e20c87'),('76d79f2010b0ba0481fb7a2f27ca645270838090e396ff5309e82ce94b1d4ce3','f230521787f2d8e22b29cab03e3728dd5677cbce9c0f143c24066b25188ab69d'),('993b3d58b88a5be47eb516a2f6c298ee6018d274f8c50539d6cf84d7c859c1c6','31155221aa2177b280da69d86cc19303c292451fcdc98afaa5d69af80c5c5167')]:e.replace(a,b,1)
 s=e.raw.decode();f=next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)and n.name=='verify_rows')
 e.replace(ast.get_source_segment(s,f),"def verify_rows(rows,rejected,lifecycle,cases,contract):\n    return load('source_rows').verify_rows(rows,rejected,lifecycle,cases,contract)",1)
 e.replace("load('controls')","load('reference_controls')",1)
 e.replace('cases.summary(rows)','cases.summary()').replace('lifecycle_cases=86','lifecycle_cases=116')
 e.replace("matrix[0]['wire_mode']", "matrix[0]['wire_training']",1)
 s=e.raw.decode();start=s.index('    for mode in (0, 1, 2, 3, 4, 5, 1 << 63, (1 << 64) - 1):');end=s.index('    proof = json.loads',start)
 e.replace(s[start:end],"    for mode in (0, 1, 2, 3, 4, 5, 1 << 63, (1 << 64) - 1):\n        spec=dict(lower_word=0x3fc0000000000000,upper_word=0x3fd5555555555555,training=False,wire_training=mode)\n        actual=struct.pack('<8Q',*gate.command(0x0123456789abcdef,spec,0x1122334455667788))\n        need(actual==struct.pack('<8Q',3,65560,0x0123456789abcdef,spec['lower_word'],spec['upper_word'],mode,0x1122334455667788,0),'all eight exact wire words and parameter/Generator offsets')\n",1)
 e.replace("original = (ROOT / proof['original_path']).read_bytes()", "original = (HERE / 'framework-original/gate.py').read_bytes()",1)
 e.replace("sha(original) == proof['original_sha256']", "sha(original) == 'a6aae10728a46b7a2eb97392ddb533166b8b7643b33dfe4fedd7e137b55cd9a3'",1)
 e.replace("proof['functions'].items()","proof.items()",1)
 e.replace("(ast.get_source_segment(source, found[0]) + '\\n').encode()", "ast.get_source_segment(source, found[0]).encode()",1)
 e.replace("gate.command(1, dict(wire_mode=value))", "gate.command(1, dict(lower_word=0,upper_word=0,training=False,wire_training=value), 1)",1)
 e.replace("    watched, inverse = load('framework_controls').verify(HERE, ROOT, negative_controls=True)","""    matrix_proof=json.loads(bundle['native-matrix-derivation.json'])
    original_text=original.decode();current_text=bundle['gate.py'].decode()
    extract=lambda text:ast.get_source_segment(text,next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=='execute'))
    need(extract(original_text)==matrix_proof['original_function']and extract(current_text)==matrix_proof['derived_function'],'complete actual matrix functions equal both derivation endpoints')
    restored=matrix_proof['derived_function']
    for edit in reversed(matrix_proof['edits']):
        need(restored.count(edit['after'])==edit['count'],'exact full native matrix inverse segment')
        restored=restored.replace(edit['after'],edit['before'])
    need(restored==matrix_proof['original_function'],'all original matrix numeric, layout and Owner predicates fully recovered')
    watched, inverse = load('framework_controls').verify(HERE, ROOT, negative_controls=True)""",1)
 e.replace('import argparse\n','import argparse\nimport base64\nimport contextlib\nimport io\n',1)
 e.replace('    refusals = []\n',"""    lifetime_proof=json.loads(bundle['runtime-validation-derivation.json'])
    lifetime_checker=load('runtime-validation-verify')
    need(sha(bundle['runtime-validation-verify.py'])==lifetime_proof['verification_source_sha256'],'whole original lifecycle source checker pin')
    for entry in lifetime_proof['files']:
        actual_original=(ROOT/entry['original_repository_path']).read_bytes()
        need(actual_original==base64.b64decode(entry['original_base64'],validate=True)and sha(actual_original)==entry['original_sha256'],'complete physical original lifecycle template')
    captured=io.StringIO()
    with contextlib.redirect_stdout(captured):lifetime_checker.main()
    lifetime_report=json.loads(captured.getvalue())
    need(lifetime_report==json.loads(bundle['runtime-validation-source-controls.json'])and lifetime_report['refusal_count']==14,'all14 original lifecycle/resource source refusal predicates reproduced exactly')
    refusals = []
""",1)
 e.replace('framework_inverse=inverse, actual_negative_controls=', 'framework_inverse=inverse, lifecycle_resource_source_controls=lifetime_report, actual_negative_controls=',1)
 before="    need(len(refusals) == len(bundle) + 10 + 320 + 2 + 5, 'all explicit negative controls executed')"
 after="""    rng=load('generator');positive=json.loads(bundle['generator-positive-control.json']);state_bytes=rng.raw_state(positive)
    need(len(state_bytes)==5056,'complete actual owned Generator positive control')
    for index in range(5056):
        changed=dict(positive);raw_state=bytearray(state_bytes);raw_state[index]^=1
        changed['base64']=base64.b64encode(raw_state).decode()
        expect_refusal(refusals,'rng-state-byte:'+str(index),lambda:rng.raw_state(changed))
    for role,value in [('wrong-length',dict(positive,bytes=5055)),('wrong-digest',dict(positive,sha256='0'*64)),('short-state',dict(positive,base64=base64.b64encode(state_bytes[:-1]).decode())),('extra-state',dict(positive,base64=base64.b64encode(state_bytes+b'\\0'*8).decode()))]:
        expect_refusal(refusals,role,lambda:rng.raw_state(value))
    for key in ('lower_word','upper_word','generator'):
        for value in (-1,1<<64,True,0.0,None):
            spec=dict(lower_word=0,upper_word=0,training=False,wire_training=0);handle=1
            if key=='generator':handle=value
            else:spec[key]=value
            expect_refusal(refusals,'raw-wire-field:'+key+':'+repr(value),lambda:gate.command(1,spec,handle))
    need(len(refusals)==len(bundle)+10+320+2+5+5056+4+15,'all explicit original and entire RNG negative controls executed')"""
 e.replace(before,after,1)
 e.replace('every_raw_F32_bit_difference_refused=True,', 'every_raw_F32_bit_difference_refused=True, every_complete_rng_state_byte_difference_refused=True,',1)
 e.finish()

def sealer():
 e=Edit('seal_candidate.py').identity()
 for a,b in [('5430','1754'),('lifecycle_cases=86','lifecycle_cases=116'),('rejection_cases=34','rejection_cases=100')]:e.replace(a,b)
 e.replace("'controls.py', 'resources.py'", "'native_controls.py', 'native_resources.py'",1)
 e.replace("'reference_study.py', 'frozen_reference.py', 'README.md', 'source_protocol.py'", "'reference_study.py', 'frozen_reference.py', 'README.md', 'source_protocol.py',\n            'reference_cases.py', 'reference_gate.py', 'reference_controls.py', 'tensor_reference_helpers.py',\n            'generator.py', 'generator-positive-control.json', 'source_rows.py', 'reference-input-contract.json', 'observe_complete_reference.py',\n            'framework-original/common.py', 'framework-original/gate.py', 'native-matrix-derivation.json',\n            'runtime-validation-derivation.json', 'runtime-validation-verify.py', 'runtime-validation-source-controls.json', 'runtime-validation-reference-readback.json', 'independent-scope-lifecycle-resource-review-v1.json', 'derive_framework.py', 'derive_native_matrix.py', 'prepare_qualification_bundle.py'",1)
 e.finish()

def seal_framework_inverse():
 producer();reader();bridges();source_controls();sealer()
 current=(HERE/'common.py').read_bytes();e=Edit('common.py').identity();assert e.raw==current;e.finish()
 (HERE/'canonical-input-sources.json').write_bytes((ORIGINAL/'canonical-input-sources.json').read_bytes())
 (HERE/'framework-derivation.json').write_text(json.dumps(dict(schema='heptatorch.rrelu-qualification.framework-inverse.v1',files=proof,native_qualification_transferred=False,native_executed=False,original_full_files_recoverable=True),sort_keys=True,indent=2)+'\n')
 return proof
if __name__=='__main__':
 rows=seal_framework_inverse();print(json.dumps({name:dict(original_sha256=row['original_sha256'],derived_sha256=row['derived_sha256'],exact_edits=len(row['edits']))for name,row in rows.items()},sort_keys=True))
