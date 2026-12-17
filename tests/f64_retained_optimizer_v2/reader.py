"""Whole original reference reader plus explicit retained-target/consumer custody."""
import hashlib,json
from pathlib import Path
import binding,lifetime
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
contract_raw=(HERE/"reader-derivation.json").read_bytes()
need(identity(contract_raw)=={'bytes': 12454, 'sha256': '235ea3c2d73c100a4e9765e860f5f08219b5a50f06e75a432017df8834e7cb2b'},"whole reader derivation")
contract=json.loads(contract_raw);path=ROOT/contract["original_path"];raw=path.read_bytes()
need(identity(raw)==contract["original"],"complete original reader wrapper")
basis=dict(__name__="retained96_original_reader",__file__=str(HERE/"reader.py"))
exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),basis)
source=basis["source"]
need(identity(source.encode())==contract["basis_effective"],"whole original effective reader")
previous=source
for a,b,n in contract["edits"]:
 need(source.count(a)==n,"whole reader forward cardinality");source=source.replace(a,b)
need(identity(source.encode())==contract["effective"],"whole retained96 reader")
inverse=source
for a,b,n in reversed(contract["edits"]):
 need(inverse.count(b)==n,"whole reader inverse cardinality");inverse=inverse.replace(b,a)
need(inverse==previous and path.read_bytes()==raw,"entire previous reader restored")
scope=dict(__name__="retained96_complete_reference_reader",__file__=str(HERE/"reader.py"),binding=binding,
 _VALIDATE_WARNING_ROWS=basis["_warning"].validate_rows,_REFERENCE_LIFETIME=lifetime.plan)
exec(compile(contract["additional_full_field_check"],str(HERE/"reader.py")+":full-fields","exec",dont_inherit=True,optimize=0),scope)
exec(compile(source,str(HERE/"effective-reader.py"),"exec",dont_inherit=True,optimize=0),scope)
DERIVATION=dict(contract,previous_derivation=basis["DERIVATION"],Torch_executed=False,native_executed=False)
clean=scope["clean"]
validate_rows=scope["validate_rows"]
read_reference=scope["read_reference"]
full_capture_custody=scope["full_capture_custody"]
