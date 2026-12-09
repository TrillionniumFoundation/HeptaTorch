from pathlib import Path
import json,hashlib,sys,runpy,traceback
B=Path('/home/qq/heptatorch-cbbf7222-20261208');R=B/'development';H=R/'tools/current_runtime/f64_packet_exha_amd';D=B/'f64-packet-exha-strict55-v2';O=B/'f64-packet-exha-readback-repair-v1'
sha=lambda x:hashlib.sha256(x).hexdigest()
pins={H/'readback.py':'a26ee5988e935459332ff25d638d7b81d27edaab92d389cda2465707ba90ad22',H/'validation/readback_custody_layout_v1.py':'3f196c6617bca1ca87cbc875074bf10d973b27d60590bf961e61d6187caf2af3',H/'validation/readback_custody_layout_v1.source-proof.json':'7f1ee685fcb30196d8bd62a712cfe7e83cc230a719e0ca8c387012287dc7e1c4',D/'implementation/readback.py.snapshot':'a26ee5988e935459332ff25d638d7b81d27edaab92d389cda2465707ba90ad22',D/'execution/report.json':'2f005e16e40f675eed224affb6d10bb447d3f2b96481369299af69890dfc0405',D/'ci.json':'8f75e17022791b2cd56ab413f6afcec1885b058fd7b2758bdaf8dacbc885d5e9',D/'execution/reference-custody/reference-inputs.json':'08712b256295bce52b9d545a7fffac157617384c95cb7ebf3bdfc5da6c308f3e'}
def check():
 for p,s in pins.items():
  assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==s,str(p)
check()
proof=json.loads((H/'validation/readback_custody_layout_v1.source-proof.json').read_bytes())
source=(H/'validation/readback_custody_layout_v1.py').read_bytes()
for edit in reversed(proof['edits']):
 a,b=edit['after'].encode(),edit['before'].encode();assert source.count(a)==1;source=source.replace(a,b,1)
assert source==(H/'readback.py').read_bytes()
assert not (D/'execution/reference-provenance.json').exists()
O.mkdir(exist_ok=False)
def save(name,obj):
 with (O/name).open('x') as f:json.dump(obj,f,indent=2,sort_keys=True);f.write('\n')
reader=H/'validation/readback_custody_layout_v1.py'
save('reader-invocation.json',dict(schema='heptatorch.f64-packet-custody-layout-reader-invocation.v1',directory=str(D),reader=str(reader),source_bindings={str(p):s for p,s in pins.items()},whole_file_inverse_exact=True,original_failed_ci_preserved=True,native_or_Torch_reexecution=False))
sys.argv=[str(reader),'--directory',str(D),'--output',str(O/'physical-readback.json')]
code=1
try:
 runpy.run_path(str(reader),run_name='__main__')
 code=0
except SystemExit as e:
 code=e.code if isinstance(e.code,int) else (0 if e.code is None else 1)
except BaseException:
 traceback.print_exc();code=1
finally:
 check()
 assert not (D/'execution/reference-provenance.json').exists()
 save('post-run-binding-check.json',dict(status='PASS_INPUTS_UNCHANGED',reader_exit_code=code,original_failed_ci_preserved=True,missing_provenance_file_synthesized=False,source_bindings={str(p):s for p,s in pins.items()},native_or_Torch_reexecution=False))
raise SystemExit(code)
