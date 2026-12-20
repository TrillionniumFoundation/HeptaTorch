"""Read pre-existing companion references at their true producer source root.

The current native helper runs from the new candidate. These two strictly
frozen readers execute their original complete code with their actual original
producer paths, preserving every original provenance and input-inventory check.
"""
from pathlib import Path
import hashlib,sys,types,json
HERE=Path(__file__).resolve().parent
ORIGINAL=Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')
READERS={
 'half':('tests/f64_half_controls/reader.py','f9f57f3156469a97311dd391f18b440a2c7938154360b4bf47ef96623227782c'),
 'factory':('tests/f64_grad_factory_control/reader.py','6012c850fbd5c9559696606be07916865b60c20e17291f0ef556a8b5d5e84fae')}
def need(ok,message):
 if not ok:raise ValueError('original physical companion reference reader: '+message)
def sha(b):return hashlib.sha256(b).hexdigest()
def read_original(role,repository,inputs):
 repository=Path(repository).resolve(strict=True)
 need(HERE==repository/'tools/current_runtime/successor_admission/ng_original35_source_v1','exact new source adapter')
 inputs.bind(Path(__file__).resolve())
 relative,pin=READERS[role]
 actual=inputs.bind(repository/relative,pin);original=inputs.bind(ORIGINAL/relative,pin)
 need(actual==original,'the entire unchanged original reference reader')
 path=ORIGINAL/relative;module=types.ModuleType('NG_original_physical_'+role+'_reference_reader');module.__file__=str(path);sys.modules[module.__name__]=module
 exec(compile(original,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
 result=module.read_locator(ORIGINAL,inputs)
 need(result['custody']['original_eleven_checks_recomputed_from_raw_inputs']is True,'all original eleven custody predicates executed')
 # Bind both current and real producer locators as complete equal bytes. Their
 # reference-directory and process-directory values are never rewritten.
 original_locator=ORIGINAL/module.LOCATOR;current_locator=repository/module.LOCATOR
 need(inputs.bind(current_locator)==inputs.bind(original_locator),'same full original companion locator')
 return result
