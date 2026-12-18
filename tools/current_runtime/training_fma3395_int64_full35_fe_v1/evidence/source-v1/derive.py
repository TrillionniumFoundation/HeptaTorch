#!/usr/bin/env python3
import ast
import hashlib
import json
from pathlib import Path

WORK=Path(__file__).resolve().parent
OLD=Path('/tmp/HeptaTorch-I64-full35-consumer-v1/repository/tools/current_runtime')
NS='tools/current_runtime/training_fma3395_int64_full35_fe_v1'
OUT=WORK/'repository'/NS
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(name,raw):
 p=OUT/name
 if not p.exists():
  with p.open('xb') as f:f.write(raw)
 assert p.read_bytes()==raw
def derive(raw, edits):
 text=raw.decode()
 for row in edits:
  assert text.count(row['before'])==1,(row['label'],text.count(row['before']))
  assert row['after'] not in text,row['label']
  text=text.replace(row['before'],row['after'],1)
 inverse=text
 for row in reversed(edits):
  assert inverse.count(row['after'])==1,row['label']
  inverse=inverse.replace(row['after'],row['before'],1)
 assert inverse.encode()==raw
 ast.parse(text)
 return text.encode()

for name in ('before.hepta','argument.hepta'):
 write(name,(OLD/'training_fma3395_int64_full35_v1'/name).read_bytes())
bridge=(OUT/'fe_domains_bridge.py').read_bytes()
bridge_lock=enc(dict(schema='heptatorch.full35-I64-FE.complete-bridge-lock.v1',
 files={name:pin((OUT/name).read_bytes()) for name in ('fe_domains_bridge.py','before.hepta','argument.hepta')}))
write('bridge-lock.json',bridge_lock)
base=(OLD/'training_fma3395_int64_full35_memory_v1/prepare_execution.py').read_bytes()
assert pin(base)==dict(bytes=53165,sha256='156f999ad55c6ccd4b1dc0fbafb4905ef8d8731878d2b66c4f3a47eceb4e33c0')
write('basis-prepare-memory.py',base)
helper_pins={name:pin((OUT/name).read_bytes()) for name in ('fe_domains_bridge.py','before.hepta','argument.hepta','bridge-lock.json')}
addition='''    # The I64 successor retains every FE body and every transitive callee.
    # Its bridge binds the two entire physical images and runs the original
    # domain prover unchanged; no original FE source file is overwritten.
    I64_fe_helpers = json.loads(REPLACE_HELPER_PINS)
    for name, expected in sorted(I64_fe_helpers.items()):
        relative = "tools/current_runtime/training_fma3395_int64_full35_fe_v1/" + name
        need(relative not in originals and relative not in extra_files,
             "independent I64 FE proof is additive to all original files")
        helper = inputs.bind(ROOT / relative, expected["sha256"])
        need(len(helper) == expected["bytes"], "entire I64 FE proof source")
        extra_files[relative] = helper
'''.replace('REPLACE_HELPER_PINS',repr(json.dumps(helper_pins,separators=(',',':'))))
fe_base=(OUT/'basis-fe_routes.py').read_bytes()
assert pin(fe_base)==dict(bytes=6449,sha256='b9ec3746c147693227c3e66b8f80256a6249540dd1c4892895d7253014da8ff1')
fe_rows=[
 dict(label='complete I64 source and transitive FE-equivalence bridge',
 before="    path = repository / 'tools/current_runtime/fe97_source_domains_v1/source_domains.py'\n",
 after="    path = repository / 'tools/current_runtime/training_fma3395_int64_full35_fe_v1/fe_domains_bridge.py'\n"),
 dict(label='entire I64 bridge implementation identity',
 before="    need(len(raw) == 17966 and sha(raw) == '6951c70777373d16718cbc0628d09e998abed79a567506fe03edebad2dc6aa72', 'the complete independently frozen FE97 domain proof')\n",
 after=f"    need(len(raw) == {len(bridge)} and sha(raw) == '{sha(bridge)}', 'the entire independent I64 FE bridge with unmodified original proof')\n")]
fe_candidate=derive(fe_base,fe_rows)
write('prepared-fe_routes.py',fe_candidate)
write('fe-routes-inverse.json',enc(dict(schema='heptatorch.full35-I64-FE.whole-original-routes-inverse.v1',
 basis=pin(fe_base),candidate=pin(fe_candidate),edits=fe_rows,whole_original_inverse=True)))
rows_python=repr([(x['label'],x['before'],x['after']) for x in fe_rows])
pre_edits=[
 dict(label='all complete additive I64 FE physical inputs',
 before='    extra_files[fe_capture_relative] = fe_capture\n',
 after='    extra_files[fe_capture_relative] = fe_capture\n'+addition),
 dict(label='two additional whole FE route inverses before unchanged actual cold predicates',
 before='    fe, fe_proof = edits(rewrite, fe_raw, fe_domain_rows + [\n',
 after='    I64_fe_rows = '+rows_python+'\n    fe, fe_proof = edits(rewrite, fe_raw, fe_domain_rows + I64_fe_rows + [\n')]
prepared=derive(base,pre_edits)
write('prepare_execution.py',prepared)
write('prepare-inverse.json',enc(dict(schema='heptatorch.full35-I64-FE.whole-memory-preparation-inverse.v1',
 basis=pin(base),candidate=pin(prepared),edits=pre_edits,whole_original_inverse=True,
 original206_and_all_cold_predicates_preserved=True,original_memory_fix_preserved=True)))
reader=(OLD/'training_fma3395_int64_full35_v1/read_actual_fe.py').read_bytes()
assert pin(reader)==dict(bytes=6879,sha256='609664ff82c894151eb28313b3fd66db0ab95965a3b876bcbf1e72e9db7aef92')
write('basis-read_actual_fe.py',reader)
policy=json.loads((OLD/'training_fma3395_int64_full35_v1/policy.json').read_bytes())
assert policy['builds'][0]==dict(bytes=45943,sha256='677d8cb57a9c66b1bc8cdc502f7f48e1763dcdebaf6063733a7e2cc4373658c9')
r_edits=[dict(label='the actual complete I64 first cold report already fixed by original policy',
 before="             and proof['build_sha256'] == '80e08a35a09df0382636169fbe784701e41a401e09e4e103e0fe9ebf01203885',\n",
 after="             and proof['build_sha256'] == '677d8cb57a9c66b1bc8cdc502f7f48e1763dcdebaf6063733a7e2cc4373658c9',\n"),
 dict(label='actual transitive no-stop FE equivalence is required in addition to every old field',
 before="        support = proof['support_unit_binding']\n",
 after="""        bridge = proof['complete_I64_single_argument_bridge']
        need(bridge['whole_forward_and_inverse_equal'] is True
             and bridge['all3394_other_bodies_byte_identical'] is True
             and bridge['all1006_proof_bodies_byte_identical'] is True
             and bridge['whole_original_FE_proof_executed'] is True
             and bridge['original_domain_predicates_and_refusals_unchanged'] is True,
             'the complete parent inverse and unmodified original FE proof')
        closure = bridge['full_transitive_closure']
        need(closure['missing'] == closure['terminal_boundaries_stopped'] == []
             and closure['abstract_primitive_stops'] == closure['canonical_alias_stops'] == []
             and closure['all_reachable_bodies_byte_identical'] is True
             and closure['changed_argument_unreachable'] is True,
             'the changed argument is unreachable through every complete actual FE callee and alias')
        support = proof['support_unit_binding']
""")]
newreader=derive(reader,r_edits)
write('read_actual_fe.py',newreader)
write('fe-reader-inverse.json',enc(dict(schema='heptatorch.full35-I64-FE.complete-reader-inverse.v1',
 basis=pin(reader),candidate=pin(newreader),edits=r_edits,whole_original_inverse=True,
 actual_build_pin=policy['builds'][0],original_numerical_obligations_unchanged=True)))
print(json.dumps(dict(bridge=pin(bridge),preparer=pin(prepared),reader=pin(newreader),
             route=pin(fe_candidate),source_only=True,actual_FE_not_executed=True),sort_keys=True))
