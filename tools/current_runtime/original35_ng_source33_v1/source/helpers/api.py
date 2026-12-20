"""Source-only NG adapters; original numerical and custody gates remain mandatory."""
from pathlib import Path
import hashlib,sys,types,json
HERE=Path(__file__).resolve().parent

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError('NG original35 source adapter: '+message)
def module(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m

def admit_factory(source,repository,inputs):
 repository=Path(repository).resolve(strict=True)
 need(HERE==repository/'tools/current_runtime/successor_admission/ng_original35_source_v1','exact current adapter location')
 inputs.bind(Path(__file__).resolve())
 p=repository/'tools/current_runtime/retained800_owner_source_domains_v1/basis-fe97/source_domains.py'
 entry=module(p,inputs.bind(p,'6951c70777373d16718cbc0628d09e998abed79a567506fe03edebad2dc6aa72'),'NG_factory_original_complete_guard_package')
 _raw,guard_inverse,_partition,G,_engine=entry.package(inputs.bind)
 checker=module(HERE/'f64_factory_ng.py',inputs.bind(HERE/'f64_factory_ng.py'),'NG_factory_actual_complete_SSA')
 previous=inputs.bind(HERE/'basis/previous-runtime.hepta',checker.PREVIOUS)
 contract=json.loads(inputs.bind(HERE/'basis/factory-contract.json','53e929f0b4daf2a1f618a8abffc07fe1a64b3bf91ff36d627cb0571dfb9c5eac'))
 tombstone=json.loads(inputs.bind(p.parent/'tombstone-contract.json','5175934e9ffd6cf02c165d4dd9efb86f857a3d99afc371e805888dcd169a8262'))
 proof=checker.prove(source,previous,G,contract,tombstone)
 proof['complete_original_guard_inverse']=guard_inverse
 return proof
