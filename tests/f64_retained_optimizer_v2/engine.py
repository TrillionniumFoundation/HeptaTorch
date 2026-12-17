"""Complete original engine with declared retained-target/consumer event mapping."""
import hashlib,json
from pathlib import Path
import lifetime
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
contract_raw=(HERE/'engine-derivation.json').read_bytes()
need(identity(contract_raw)=={'bytes': 6020, 'sha256': 'c710cbd3e822eda4e9f8b93971f91244f078ea213249edb8f4c4e236fbf70c5a'},"whole engine derivation")
contract=json.loads(contract_raw);path=ROOT/contract["original_path"];raw=path.read_bytes()
need(identity(raw)==contract["original"],"whole original engine")
basis=dict(__name__="retained96_original_engine",__file__=str(HERE/'engine.py'))
exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),basis)
source=basis["source"]
need(identity(source.encode())==contract["basis_effective"],"whole original effective engine")
previous=source
for a,b,n in contract["edits"]:
 need(source.count(a)==n,"whole forward cardinality");source=source.replace(a,b)
need(identity(source.encode())==contract["effective"],"whole effective source")
inverse=source
for a,b,n in reversed(contract["edits"]):
 need(inverse.count(b)==n,"whole inverse cardinality");inverse=inverse.replace(b,a)
need(inverse==previous and path.read_bytes()==raw,"entire previous source restored")
scope=dict(__name__="retained96_complete_engine",__file__=str(HERE/'engine.py'))
scope.update(_REFERENCE_LIVE_GENERATIONS=lifetime.plan,_EXISTING_REFERENCE_GENERATION=lifetime.existing_reference_generation,_FINISH_REFERENCE_GENERATIONS=lifetime.finish)
exec(compile(source,str(HERE/'effective-engine.py'),"exec",dont_inherit=True,optimize=0),scope)
DERIVATION=dict(contract,previous_derivation=basis.get("DERIVATION"),Torch_executed=False,native_executed=False)
execute=scope['execute']
