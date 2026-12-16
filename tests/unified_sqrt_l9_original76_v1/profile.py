"""Expose the fresh complete20 common2662 admission through the unchanged original76 interface."""
import importlib.util,json,sys
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
BINDING=Path(__file__).with_name("binding.py")
BINDING_SHA="a9bb1f2cccab525cc3205641fb96543036ee0a8a3658499ac622c2887fedd622"
spec=importlib.util.spec_from_file_location("original76_complete2019_binding",BINDING)
binding=importlib.util.module_from_spec(spec)
raw=BINDING.read_bytes()
import hashlib
assert hashlib.sha256(raw).hexdigest()==BINDING_SHA
exec(compile(raw,str(BINDING),"exec",dont_inherit=True,optimize=0),binding.__dict__)
SOURCE,IMAGE=binding.SOURCE,binding.IMAGE
FUNCTIONS,UNITS=2662,51

def admit_build(directory,bind,expected=None):
    binding.require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
        and isinstance(expected,str) and len(expected)==64,'actual isolated full20 source admission and exact build identity')
    directory=Path(directory).resolve(strict=True)
    verifier_path=Path(__file__).with_name('verify_successor.py')
    verifier_spec=importlib.util.spec_from_file_location('original76_whole_current_source_inverse',verifier_path)
    verifier=importlib.util.module_from_spec(verifier_spec);verifier_spec.loader.exec_module(verifier)
    source_proof=verifier.verify()
    inputs=binding.Inputs();inputs.bind(Path(__file__));inputs.bind(BINDING,BINDING_SHA)
    for name,row in source_proof['current_files'].items():inputs.bind(Path(__file__).parent/name,row['sha256'])
    inputs.bind(verifier_path.with_name('successor-inverse.json'))
    for name,row in source_proof['original_files'].items():
        inputs.bind(ROOT/'tests/common2019_original76_gradfn_v1'/name,row['sha256'])
    admitted,bodies=binding.bind_build(directory,expected,inputs)
    original=inputs.bind(directory/'build.json',expected);built=json.loads(original)
    binding.require(built['functions']==len(bodies)==FUNCTIONS==2662 and len(built['units'])==UNITS==51
        and built['source_sha256']==SOURCE and built['native_sha256']==IMAGE
        and admitted['complete_build_proof']['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4)
        and admitted['complete_build_proof']['complete_files_rechecked']==1891
        and admitted['complete_build_proof']['complete_reports_rechecked']==9,
        'complete actual cold receipt returned unchanged after all20 source/build inverses')
    binding.require(not inputs.recheck() and verifier.verify()==source_proof,'all complete gate/build inputs unchanged')
    for path,row in inputs.records.items():
        raw=bind(Path(path),row['sha256'])
        binding.require(len(raw)==row['bytes'] and Path(path).stat().st_mode&0o7777==row['mode'],
            'each complete actual byte and mode enters original caller custody')
    return built
