import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'original33-I64-inputs.json').read_bytes())
REQ = json.loads((ROOT / 'original33-original-request.json').read_bytes())
OLD_PAYLOAD = json.loads(REQ['stdin'])
OLD_FILES = {Path(row['path']).name: row['content'].encode() for row in OLD_PAYLOAD['files']}
OLD = OLD_FILES['run_source33_v3.py']
assert hashlib.sha256(OLD).hexdigest() == 'af0fa55d94816a6ae7479c53c6c830998f1aeb291932977e3e45a7d5d45a3973'
PACKAGE = 'tools/current_runtime/training_fma3395_int64_original33_v1'
P = ROOT / 'repository' / PACKAGE
P.mkdir(parents=True, exist_ok=False)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

text = OLD.decode()
rows = []
def change(label, before, after):
    global text
    assert text.count(before) == 1 and before != after
    text = text.replace(before, after, 1)
    rows.append(dict(label=label, original=before, derived=after, count=1))

change('new exact original33 output',
       'H=Path("/tmp/HeptaTorch-fma3395-full35-original33-source-v3")',
       'H=Path("/tmp/HeptaTorch-I64-full35-original33-source-v1")')
change('complete new206 prepared tree with original tool inverses',
       'O=Path("/tmp/HeptaTorch-fma3395-full35-generator-wheel-FE-prepared-v4")',
       'O=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v6")')
change('actual I64 cold admission path',
       'A=Path("/tmp/HeptaTorch-fma3395-full35-generator-wheel-FE-preparation-v4/actual-profile/admission.json")',
       'A=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v6/actual-profile/admission.json")')
change('exact entire I64 cold admission receipt',
       'AP=dict(bytes=593006,sha256="8a03d9122f5fa8a722efeaff2b5ebc1b3aaed73f888c1054626fe7db4f687b77")',
       'AP=dict(bytes=' + str(DATA['admission']['size']) + ',sha256="' + DATA['admission']['sha256'] + '")')
change('actual complete outer preparation path',
       'OUTER=Path("/tmp/HeptaTorch-fma3395-full35-generator-wheel-FE-preparation-v4/report.json")',
       'OUTER=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v6/report.json")')
change('exact entire outer preparation receipt',
       'OUTER_PIN=dict(bytes=96845,sha256="c65995e4f4bf2a3f4c6b3456f38938bc570b594571f61b2cc380aa28eae3438d")',
       'OUTER_PIN=dict(bytes=' + str(DATA['outer']['size']) + ',sha256="' + DATA['outer']['sha256'] + '")')
change('exact entire206 preparation receipt',
       'PREPARATION_PIN=dict(bytes=1874926,sha256="b95d828cde30aad4c7776ee13468266bef40f318cde00158e5cc5090bbe26c60")',
       'PREPARATION_PIN=dict(bytes=' + str(DATA['preparation']['size']) + ',sha256="' + DATA['preparation']['sha256'] + '")')
change('distinct new source attempt schema',
       'schema="heptatorch.fma3395.original33-source.actual.v3"',
       'schema="heptatorch.I64-fma3395.original33-source.actual.v1"')
change('require the actual complete I64 predecessor success',
       'outer["status"]=="PASS_COMPLETE_FMA_COLD_ORIGINAL206_AND_FE97_SOURCE_ONLY"',
       'outer["status"]=="PASS_COMPLETE_I64_COLD_ORIGINAL206_AND_FE97_SOURCE_ONLY"')
change('bind actual I64 source and actual I64 ELF',
       'p["source_sha256"]=="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9" and p["native_sha256"]=="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7"',
       'p["source_sha256"]=="0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad" and p["native_sha256"]=="cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5"')
new = text.encode()
restored = text
for row in reversed(rows):
    assert restored.count(row['derived']) == 1
    restored = restored.replace(row['derived'], row['original'], 1)
assert restored.encode() == OLD
def functions(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name: b''.join(lines[node.lineno - 1:node.end_lineno])
            for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef)}
assert functions(OLD) == functions(new)
compile(new, 'run_source33.py', 'exec', dont_inherit=True, optimize=0)
inverse = dict(schema='heptatorch.I64-full-original33.whole-controller-inverse.v1',
               original=pin(OLD), derived=pin(new), edits=rows, whole_file_inverse_exact=True,
               all_six_original_helper_bodies_unchanged=True, all33_and35_F64_denominators_unchanged=True,
               original7200_stage_and7800_external_unchanged=True, original_resource_thresholds_unchanged=True,
               native_Torch_execution_added=False, old_failures_unchanged=True)
files = {'basis-source33-v3.py': OLD, 'run_source33.py': new,
         'basis-source33-r141.py': OLD_FILES['basis-source33-r141.py'],
         'basis-source33-controller-v1.py': OLD_FILES['basis-source33-controller-v1.py'],
         'source33-inverse-v3.json': OLD_FILES['source33-inverse-v3.json'],
         'source33-I64-inverse.json': enc(inverse), 'actual-preparation-pins.json': enc(DATA)}
bootstrap = REQ['args'][4]
brows = []
def bchange(label, before, after):
    global bootstrap
    assert bootstrap.count(before) == 1
    bootstrap = bootstrap.replace(before, after, 1)
    brows.append(dict(label=label, original=before, derived=after, count=1))
bchange('keep the whole previous v1-to-v3 inverse as its own original layer',
        'derived=(root/p["script"]).read_bytes()',
        'derived=(pkg/"basis-source33-v3.py").read_bytes()')
bchange('append full new controller inverse before executing unchanged33 runner',
        'runpy.run_path(str(root/p["script"]),run_name="__main__")',
        '''new_inv=json.loads((pkg/"source33-I64-inverse.json").read_bytes());current=(root/p["script"]).read_bytes()
assert len(derived)==new_inv["original"]["bytes"] and hashlib.sha256(derived).hexdigest()==new_inv["original"]["sha256"]
assert len(current)==new_inv["derived"]["bytes"] and hashlib.sha256(current).hexdigest()==new_inv["derived"]["sha256"]
x=derived.decode()
for edit in new_inv["edits"]:
 assert edit["count"]==1 and x.count(edit["original"])==1;x=x.replace(edit["original"],edit["derived"],1)
assert x.encode()==current
for edit in reversed(new_inv["edits"]):
 assert x.count(edit["derived"])==1;x=x.replace(edit["derived"],edit["original"],1)
assert x.encode()==derived
ast.parse(current)
runpy.run_path(str(root/p["script"]),run_name="__main__")''')
restored = bootstrap
for row in reversed(brows):
    assert restored.count(row['derived']) == 1
    restored = restored.replace(row['derived'], row['original'], 1)
assert restored == REQ['args'][4]
files['bootstrap.py'] = bootstrap.encode()
files['basis-bootstrap-v3.py'] = REQ['args'][4].encode()
files['bootstrap-inverse.json'] = enc(dict(original=pin(REQ['args'][4].encode()), derived=pin(bootstrap.encode()), edits=brows,
                                         whole_file_inverse_exact=True, all_old_unknown_fence_and_absence_checks_unchanged=True))
payload = dict(root='/tmp/HeptaTorch-I64-full35-original33-source-code-v1/repository',
               script=PACKAGE + '/run_source33.py',
               files=[dict(path=PACKAGE + '/' + name, content=raw.decode(), **pin(raw)) for name, raw in files.items()],
               prior_unknown_fence_text=OLD_PAYLOAD['prior_unknown_fence_text'])
REQ['args'][4] = bootstrap
REQ['stdin'] = enc(payload).decode()
REQ['idempotency_key'] = 'heptatorch-I64-full35-all-original33-source-v1-20261216'
assert (REQ['timeout_seconds'], REQ['memory_max_bytes'], REQ['cpu_quota_percent'], REQ['nice']) == (7800, 3221225472, 200, 10)
for name, raw in files.items():
    (P / name).write_bytes(raw)
E = P / 'evidence/request-v1'
E.mkdir(parents=True)
(E / 'request.json').write_bytes(enc(REQ))
(E / 'derive.py').write_bytes(Path(__file__).read_bytes())
(E / 'source-check.json').write_bytes(enc(dict(status='PASS_TWO_COMPLETE_BOOTSTRAP_AND_CONTROLLER_INVERSES',
    controller=pin(new), controller_edits=len(rows), bootstrap_edits=len(brows),
    all_six_original_helpers_byte_equal=True, original33_pending=True, native_executed=False, Torch_executed=False)))
print(json.dumps(dict(request=pin(enc(REQ)), source=pin(new), controller_edits=len(rows), bootstrap_edits=len(brows)), sort_keys=True))
