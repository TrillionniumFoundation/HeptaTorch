"""Complete original lifetime with declared retained-target/consumer event mapping."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
contract_raw=(HERE/'lifetime-derivation.json').read_bytes()
need(identity(contract_raw)=={'bytes': 3261, 'sha256': 'aacaf6ce06763d4cc9b438929e11e7d8fafb5627ef4f27fca76b7669cd81ecc2'},"whole lifetime derivation")
contract=json.loads(contract_raw);path=ROOT/contract["original_path"];raw=path.read_bytes()
need(identity(raw)==contract["original"],"whole original lifetime")
source=raw.decode()
basis={}
need(identity(source.encode())==contract["basis_effective"],"whole original effective lifetime")
previous=source
for a,b,n in contract["edits"]:
 need(source.count(a)==n,"whole forward cardinality");source=source.replace(a,b)
need(identity(source.encode())==contract["effective"],"whole effective source")
inverse=source
for a,b,n in reversed(contract["edits"]):
 need(inverse.count(b)==n,"whole inverse cardinality");inverse=inverse.replace(b,a)
need(inverse==previous and path.read_bytes()==raw,"entire previous source restored")
scope=dict(__name__="retained96_complete_lifetime",__file__=str(HERE/'lifetime.py'))
exec(compile(source,str(HERE/'effective-lifetime.py'),"exec",dont_inherit=True,optimize=0),scope)
DERIVATION=dict(contract,previous_derivation=basis.get("DERIVATION"),Torch_executed=False,native_executed=False)
plan=scope['plan']
existing_reference_generation=scope['existing_reference_generation']
finish=scope['finish']
