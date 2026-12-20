"""Retain the complete historical761a gate beside the actual63cc cold profile."""
import hashlib
import json
from pathlib import Path
import textwrap
import types

ORIGINAL_ADMISSION='e1721031ba1dc3e765595d79b0b161fc020f7f056756ae28eda6301c666946e8'
ORIGINAL_BUILDER='9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d'
HISTORICAL_REPORT='0903f08bd4b0aafd10db2bc0b0bc48d85d3a4491001f9c2418e7e07cfa200341'
COLD_REPORT='54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e'
COLD_LINKER='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
WRAPPER='26aa32b28074b19b30a89ab8e529869e9373bb97e70d55c4d1800dc27c44bd0c'
INPUT32='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e'
LOCK='90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38'
DERIVED='f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e'

def need(ok,message):
    if not ok:raise ValueError('historical/current Generator tools: '+message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def loaded(path,raw,name):
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module

def admit(repository,candidate,build,tool,stack,inputs):
    need(__debug__,'all original predicates enabled')
    here=Path(__file__).resolve().parent
    inputs.bind(Path(__file__).resolve())
    original_path=here/'original-admission.py'
    original_raw=inputs.bind(original_path,ORIGINAL_ADMISSION)
    original=loaded(original_path,original_raw,'complete_original_generator740_admission')
    source_path=here/'source.py';source_raw=inputs.bind(source_path)
    source=loaded(source_path,source_raw,'explicit_current3632_tool_source')
    block=source.OLD_TOOL_BLOCK
    need(block.encode() in original_raw,'entire unchanged original entropy/bootstrap/stack admission block')
    before="    need(inputs.bind(tool/'generator-session-linker',LINKER)==inputs.bind(build/'toolchain/stack-linker-session',LINKER),\n         'current build must use the freshly reproduced fixed entropy tool')\n"
    after="    historical_entropy=inputs.bind(tool/'generator-session-linker',LINKER)\n    current_linker=inputs.bind(build/'toolchain/stack-linker-session',COLD_LINKER)\n    need(sha(historical_entropy)==LINKER and sha(current_linker)==COLD_LINKER\n         and historical_entropy!=current_linker,\n         'separately pinned historical entropy and current application cold linkers')\n"
    need(block.count(before)==1 and after not in block,'one explicitly separated tool-identity predicate')
    current=block.replace(before,after,1)
    need(current.count(after)==1 and current.replace(after,before,1)==block,
         'complete original historical admission byte inverse')
    tool=Path(tool).resolve(strict=True);stack=Path(stack).resolve(strict=True);build=Path(build).resolve(strict=True)
    tool_raw=inputs.bind(tool/'build.json',HISTORICAL_REPORT)
    need(len(tool_raw)==21524,'complete fixed historical tool report')
    environment=dict(original.__dict__)
    environment.update(args=types.SimpleNamespace(tool_build=tool,stack_build=stack,
        expected_tool_build_sha256=HISTORICAL_REPORT),inputs=inputs,build=build,COLD_LINKER=COLD_LINKER)
    exec(compile(textwrap.dedent(current),str(original_path)+':historical-identity-separated','exec',
                 dont_inherit=True,optimize=0),environment)
    cold_raw=inputs.bind(build/'build.json',COLD_REPORT);cold=json.loads(cold_raw)
    need(len(cold_raw)==49657 and cold['native_sha256']=='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'
         and cold['source_sha256']=='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
         and cold['linker_sha256']==COLD_LINKER,'complete separate actual31 current cold receipt')
    fixed_sources={
        'tools/current_runtime/linker_image16_v1/portable.py':(3844,WRAPPER),
        'tools/current_runtime/linker_image16_v1/native-lock.json':(1029,LOCK),
        'tools/current_runtime/linker_input32_v1/portable.py':(18771,INPUT32),
    }
    bound={}
    for relative,pin in fixed_sources.items():
        paths=[Path(p)for p in cold['inputs']if p.endswith('/'+relative)]
        need(len(paths)==1,'one complete actual cold producer source '+relative)
        path=paths[0];raw=inputs.bind(path,pin[1]);need(len(raw)==pin[0],'whole actual producer bytes')
        bound[relative]=(path,raw)
    wrapper_path,wrapper_raw=bound['tools/current_runtime/linker_image16_v1/portable.py']
    wrapper=loaded(wrapper_path,wrapper_raw,'actual_complete_image16_portable_producer')
    actual_module,derived,proof=wrapper.module()
    need(sha(derived)==DERIVED and proof==cold['linker_image16_derivation']
         and actual_module.LIMITS==cold['limits'],'whole actual producer inverse and every actual limit')
    old_path=Path(candidate)/'tools/current_runtime/build.py'
    old=loaded(old_path,inputs.bind(old_path,ORIGINAL_BUILDER),'complete_original712_builder_limits')
    need(cold['limits']==dict(old.LIMITS,link_bytes=33554432,image_bytes=16777216),
         'complete historical and current limit profiles differ only by declared capacities')
    return dict(schema='heptatorch.generator131.historical-and-actual-tool-profiles.v1',
        status='PASS_BOTH_COMPLETE_TOOL_IDENTITIES_AND_LIMIT_PROFILES_ONLY',
        historical_entropy_sha256=original.LINKER,historical_report_sha256=HISTORICAL_REPORT,
        historical_bootstrap_processes=2,historical_other41_asts_unchanged=True,
        actual_cold_linker_sha256=COLD_LINKER,actual_cold_report_sha256=COLD_REPORT,
        historical_limits=old.LIMITS,actual_limits=actual_module.LIMITS,
        complete_actual_portable_inverse=proof,
        historical_gate=dict(original_sha256=sha(block.encode()),derived_sha256=sha(current.encode()),
                            before=before,after=after,whole_file_inverse_exact=True),
        original131_cases_modified=False,native_or_Torch_executed=False,
        old_runtime_qualification_transferred=False,full_pytorch_rewrite_complete=False)
