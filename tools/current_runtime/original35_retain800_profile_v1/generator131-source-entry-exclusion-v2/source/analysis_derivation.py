"""An explicit new analysis reader; the original reader remains byte unchanged."""
import hashlib
if not __debug__:raise RuntimeError('assertion-enabled reader derivation is required')
ORIGINAL_BYTES=31857
ORIGINAL_SHA='b7ae622945b89aa3b57d201c21e6264e97a2f5caffcb0da052b645c1d43de614'
EDITS=(
 ('import types\n','import types\nfrom analysis_derivation import verify_derived_reader\n'),
 ('def readback_population(output, bind=None, classify=None):','def readback_population(output, bind=None, classify=None, analysis=None):'),
 ('need(reads.read(package / "process_population.py") == Path(__file__).read_bytes()\n',
  'need(verify_derived_reader(reads.read(package / "process_population.py"), Path(__file__).read_bytes())\n'),
 ('"whole executing reader and unchanged Births")','"whole original basis, exact new analysis-reader derivation, and unchanged Births")'),
 ('        if classify is None: return\n',
  '        if analysis is not None: analysis(body, state, capacity, pid, frame)\n        if classify is None: return\n'),
 ('return dict(schema=SCHEMA, status="PASS_COMPLETE_INDEPENDENT_NATIVE_POPULATION",',
  'return dict(schema="heptatorch.generator131.new-source-analysis-raw-readback.v1", status="PASS_NEW_ANALYSIS_RAW_REVALIDATION_CLASSIFICATION_PENDING",'),
)
def derive(original):
 assert type(original) is bytes and len(original)==ORIGINAL_BYTES and hashlib.sha256(original).hexdigest()==ORIGINAL_SHA
 text=original.decode('utf-8')
 for old,new in EDITS:
  assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new,1)
 result=text.encode('utf-8');inverse=text
 for old,new in reversed(EDITS):
  assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse.encode('utf-8')==original
 return result
def verify_derived_reader(original,derived):
 return type(derived) is bytes and derive(original)==derived
