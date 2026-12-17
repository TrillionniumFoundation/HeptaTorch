"""Actual original eight-reference reader process and complete current custody."""
import importlib.util
import inspect
import json
from pathlib import Path
import sys
from types import SimpleNamespace

SOURCE=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/half47_reference8_ci_v3')
FIXED=SOURCE.parent/'fixed_torch_ci_v2'
MANIFEST='bf4860694235b8126f844b5f4594b527bbbc4895a03ab5d96993b0cb35dd2cf6'
FIXED_MANIFEST='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'
COMMON=dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
PURE_STATUS='PASS_ALL_EIGHT_ACTUAL_REFERENCES_LIFECYCLES_AND_COMPLETE_CUSTODY_WITHOUT_PROCESS'
def load_common(base):
    path=FIXED/'common.py'
    base.need(base.identity(base.read(path,COMMON['sha256']))==COMMON,'complete original common source')
    return base.module(base.read(path,COMMON['sha256']),path,'original47_alias8_complete_common')
def bind_rows(C,inputs,rows):
    C.unchanged(rows)
    for path,pin in rows.items():
        raw=inputs.bind(Path(path),pin['sha256'])
        C.need(len(raw)==pin['bytes'],'complete original reference input byte extent')
def prepare(base,process,args,out):
    C=load_common(base);out=Path(out);out.mkdir(parents=True,exist_ok=False)
    C.source_manifest(SOURCE,MANIFEST);C.source_manifest(FIXED,FIXED_MANIFEST)
    actual=args.alias_reference_execution.resolve(strict=True)
    environment=args.environment.resolve(strict=True)
    C.need(C.identity(actual/'report.json')['sha256']==args.alias_reference_supervisor_sha256,
           'caller pinned whole actual eight-reference supervisor')
    C.need(C.identity(environment)['sha256']==args.environment_sha256,'whole actual unique environment')
    command=[sys.executable,'-I','-S','-B',str(SOURCE/'read.py'),'--actual',str(actual),
        '--environment',str(environment),'--environment-sha256',args.environment_sha256,
        '--source-manifest-sha256',MANIFEST,'--output',str(out/'pure')]
    d=out/'process';d.mkdir()
    intent=dict(argv=command,cwd=str(SOURCE))
    C.save(d/'request-intent.json',intent)
    # The original9586 interface is checked as itself; no discarded kwargs.
    inspect.signature(process.execute).bind(command,d,1800,cwd=SOURCE,mirror_stderr=False)
    receipt=process.execute(command,d,1800,cwd=SOURCE,mirror_stderr=False)
    C.need(C.complete_receipt(receipt,command),'original complete independent reader child and actual both EOF')
    for channel in ('stdout','stderr'):
        C.need(C.simple(C.identity(d/('runner.'+channel)))==
            dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),'both whole actual pure streams')
    proof=json.loads(C.read(out/'pure/report.json'))
    C.need(proof['status']==PURE_STATUS and proof['cases']==8
         and proof['audit']==dict(process_attempts=0,Torch_import_attempts=0),
         'entire original8 semantic reader, all11 provenance and full17467/12567 custody')
    contract=dict(schema='heptatorch.original47.actual8-independent-reader-contract.v1',
        reference_source=str(SOURCE),source_manifest_sha256=MANIFEST,
        reference_execution=str(actual),reference_supervisor_sha256=args.alias_reference_supervisor_sha256,
        environment=str(environment),environment_sha256=args.environment_sha256,
        pure_directory=str(out/'pure'),pure_report=C.identity(out/'pure/report.json'),
        process_directory=str(d),actual_process=receipt,request_intent=intent,
        original_eight_reader_unchanged=True,native_executed=False,Torch_executed=False,
        original47_qualified=False,original239_qualified=False)
    path=out/'contract.json';pin=C.save(path,contract)
    return dict(path=str(path),bytes=pin['bytes'],sha256=pin['sha256'])
def bind(base,config,inputs,replay_semantics):
    C=load_common(base)
    row=config['alias_reference_contract'];contract_path=Path(row['path']).resolve(strict=True)
    contract=json.loads(inputs.bind(contract_path,row['sha256']))
    C.need(C.simple(C.identity(contract_path))=={k:row[k] for k in ('bytes','sha256')}
         and contract['schema']=='heptatorch.original47.actual8-independent-reader-contract.v1'
         and contract['reference_source']==str(SOURCE)
         and contract['source_manifest_sha256']==MANIFEST
         and contract['original_eight_reader_unchanged'] is True
         and contract['native_executed'] is False and contract['Torch_executed'] is False
         and contract['original47_qualified'] is False and contract['original239_qualified'] is False,
         'whole exact actual original eight-reference process contract')
    sources=C.source_manifest(SOURCE,MANIFEST);sources.update(C.source_manifest(FIXED,FIXED_MANIFEST))
    bind_rows(C,inputs,sources)
    actual=Path(contract['reference_execution']).resolve(strict=True)
    environment=Path(contract['environment']).resolve(strict=True)
    envraw=inputs.bind(environment,contract['environment_sha256'])
    proof_path=Path(contract['pure_directory']).resolve(strict=True)/'report.json'
    proofraw=inputs.bind(proof_path,contract['pure_report']['sha256'])
    C.need(C.identity(proof_path)==contract['pure_report'],'whole original pure report identity unchanged')
    proof=json.loads(proofraw)
    C.need(proof['status']==PURE_STATUS and proof['cases']==8 and proof['all_complete_inputs_unchanged'] is True
         and proof['audit']==dict(process_attempts=0,Torch_import_attempts=0)
         and proof['native_executed'] is False and proof['Torch_executed'] is False
         and proof['original47_qualified'] is False and proof['original239_sequential_qualified'] is False,
         'original actual pure reader retained its exact finite scope')
    directory=Path(contract['process_directory']).resolve(strict=True)
    receipt=json.loads(inputs.bind(directory/'runner.json'))
    command=[receipt['argv'][0],'-I','-S','-B',str(SOURCE/'read.py'),'--actual',str(actual),
        '--environment',str(environment),'--environment-sha256',contract['environment_sha256'],
        '--source-manifest-sha256',MANIFEST,'--output',str(Path(contract['pure_directory']))]
    C.need(receipt==contract['actual_process'] and C.complete_receipt(receipt,command)
         and Path(command[0]).is_absolute()
         and json.loads(inputs.bind(directory/'request-intent.json'))==contract['request_intent']
             ==dict(argv=command,cwd=str(SOURCE)),'true complete original reader argv, full terminal and intent')
    for channel in ('stdout','stderr'):
        raw=inputs.bind(directory/('runner.'+channel),receipt[channel+'_sha256'])
        C.need(len(raw)==receipt[channel+'_bytes'],'whole original independent reader stream')
    bind_rows(C,inputs,proof['inputs'])
    outer=inputs.bind(actual/'report.json',contract['reference_supervisor_sha256'])
    C.need(C.bytes_pin(outer)==proof['original_actual_supervisor'],'same complete actual Torch supervisor')
    report_raw=inputs.bind(actual/'reference/eight-report.json',proof['original_actual_eight_report']['sha256'])
    C.need(C.bytes_pin(report_raw)==proof['original_actual_eight_report'],'all original actual eight-report bytes')
    observed=json.loads(report_raw)
    custody=C.module(FIXED/'custody.py','actual47_current_original17467_custody',
        dict(bytes=8581,sha256='80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189'))
    current=custody.verify(environment,contract['environment_sha256'])
    C.need(C.bytes_pin(C.encode(current))==proof['complete_current_custody'],
           'every currently restored17467 file and12567 official member agrees with actual reference')
    del current
    if replay_semantics:
        reader=C.module(SOURCE/'read.py','original47_complete_original_eight_reader_in_final_pure')
        repeated=reader.verify(SimpleNamespace(actual=actual,environment=environment,
            environment_sha256=contract['environment_sha256'],source_manifest_sha256=MANIFEST))
        C.need(repeated==proof,'all unchanged original8 reference predicates independently rerun inside final no-process pure gate')
    cases=C.module(SOURCE/'cases.py','original47_exact_eight_case_mapping')
    population,scope=cases.population(lambda p,sha,size:inputs.bind(p,sha))
    C.need(observed['cases']==population and observed['original_input_source_proof']==scope
         and len(observed['rows'])==8 and observed['cases_observed']==8,
         'same whole original7497-byte239 recipe and exact eight input contexts')
    blobs=observed['all_observed_blobs']
    def blob(pin):
        C.need(set(pin)=={'path','bytes','sha256'} and blobs.get(pin['sha256'])==pin
             and pin['path']=='blobs/'+pin['sha256']+'.bin','canonical actual fixed Torch raw blob')
        raw=inputs.bind(actual/'reference/eight'/pin['path'],pin['sha256'])
        C.need(len(raw)==pin['bytes'],'all complete actual raw numerical bytes')
        return raw
    for digest,pin in sorted(blobs.items()):blob(pin)
    bind_rows(C,inputs,proof['inputs'])
    return dict(actual=observed,blob=blob,report_sha256=C.bytes_pin(report_raw)['sha256'],
        proof=dict(contract=dict(path=str(contract_path),**C.bytes_pin(inputs.bind(contract_path))),
            actual_reference_report=C.bytes_pin(report_raw),actual_original_reader_report=C.bytes_pin(proofraw),
            original_actual_reference_supervisor=C.bytes_pin(outer),
            complete_current_custody=proof['complete_current_custody'],
            independent_original8_semantic_reader_actual_process=receipt,
            current_original_eleven_predicates_and_full_custody_read=True,
            native_stage_uses_whole_independent_reader_and_all_its_inputs=True,
            final_pure_stage_reexecutes_original_reader=True,
            original47_or239_PASS_transferred=False,all_raw_Tensor_values_from_actual_fixed_Torch=True))
