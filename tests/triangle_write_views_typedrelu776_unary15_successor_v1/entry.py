#!/usr/bin/env python3
"""Admit exact2350 for original776 ReLU with fifteen explicit floating unary control successors."""
import argparse
import importlib.util
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
IMAGE_PATH=HERE.parent/"triangle_write_views_original35_v1/image.py"
IMAGE_SHA="6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d"
spec=importlib.util.spec_from_file_location("typedrelu776_exact2350_image",IMAGE_PATH)
image=importlib.util.module_from_spec(spec);sys.modules[spec.name]=image;spec.loader.exec_module(image)
base=image.base;base.read(IMAGE_PATH,IMAGE_SHA)
PINS={
    "tests/numeric_predicates/cases.py": "e69bebed091db88ef81eda2ea2052af6b2d88c74840909ee27e2cbdf6a9ec694",
    "tests/numeric_predicates/evidence.py": "a3d39ee66d5511d49bb484bc9b95a131504085679546d25266b281e26b879c84",
    "tests/numeric_predicates/native.py": "c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d",
    "tests/numeric_predicates/reference.py": "3ec85934110f2d8f273bc1e209a9c9ce13331cc4ff915dc9d7058d81913d0abd",
    "tests/numeric_predicates/run.py": "e9fe4a7361cef25aca14c24ecd17c5413f058e5ccb3c35190d66b0be3b479991",
    "tests/numeric_predicates/__init__.py": "7d9b42b2f3b86a533773fdb030f2cb539632f68ffdb22874a5071d0a4cc1b64f",
    "tests/half_logical/__init__.py": "4c5fbdf0c7f8da54986ba8c0aef475abc92284941bcf215c0545a3528dc8b8fb",
    "tests/half_logical/native.py": "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f",
    "tests/half_logical/reference.py": "5bb6a3804717968dba37f3174809a7c1eee5b225f0a3085b44fcec7656155528",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/pytorch_oracle.py": "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae",
    "compatibility/pytorch-oracle-lock.json": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
}

PINS.update({
 "tests/half_neg/run.py":"f36fe06d82b539d5f4d3324a91ce2d0d9ab6a9d2033892e274d8c1377c53bec2",
 "tests/half_neg/cases.py":"643da7cd50f0b9364444bac11a091b99b1fd6670b91979dca40e3227ee07cd69",
 "tests/half_neg/reference.py":"b6f7ee4cd1ec107800abb650ce0aabbd63fd7edbbbb642a2290c5ae4d178a2bf",
 "tests/half_neg/__init__.py":"f02584b81106f7440ca54bf8f59beb9a3e05feb8c1123964325d5e946b839163",
 "tools/current_runtime/qualification.py":"f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6"
})
PINS.update({
  "tests/wide_neg/__init__.py": "01ea777820ede90061e80091e3f765f6eac9844d2c43d60dab95dcb3c48a2ba6",
  "tests/wide_neg/cases.py": "5796a0561637004f3cd5a5ac16cc0612e0ed51bd0c381c0440c2ced666ec0b84",
  "tests/wide_neg/reference.py": "b40d811d0d3a030f45a8d086b6cf7df1e549cb1be778a6f7ea430346ec342ba3",
  "tests/wide_neg/run.py": "2ea0b003bdc371446da8efee479fb1b501808410fe9e48de8232babcbd4ad35f",
  "tests/typed_relu/__init__.py": "838cea508ffc398ae7319d22d3666cea7a0a06050b24fc67aa025d1d43d2a481",
  "tests/typed_relu/cases.py": "385968517dbd6f5ecd5606384fb8b8920544e0195fc4bf349dc0df76524538ac",
  "tests/typed_relu/reference.py": "f0ecb1e92449743714c24d7ef50ede74477075c3298fbde3426e397617ef4b26",
  "tests/typed_relu/run.py": "4bcaad8ebe594c7e09985159f0f13c5ab3f18fbc43cdb0b03c9a5dde08789edf",
  "tools/current_runtime/typed_relu_observer_transition.py": "eb68d911cead9b15f5d720b8c4ceb14832494a204ebd2f69ab6e01a785a8de40",
  "tools/current_runtime/typed_relu_observer_delta.json": "e0f5dc30b0489e917427779eb095ad3a5178631440c251c79100c09259e97c9f",
  "tools/current_runtime/half_addsub_observer_transition.py": "6fd57a6a8ac2afc8965089eae04e26b4e392611a78f6ffa764e9496534367621",
  "tests/current_runtime_typed_relu_controls.py": "b0cdca3b07c72023388622bb7499bfc487333c91c1eabf97a53c2b214d1d92e6"
})
NEW_MODULE=b'''def module(path,name,bind):
    if Path(path).resolve()==(ROOT/'tools/current_runtime/qualification.py').resolve():
        bind(path)
        require(name in ('typed_relu_readback_build','typed_relu_build'),
            'only the two original Typed_ReLU build admission calls are redirected')
        return EXACT_QUALIFICATION
    bind(path);spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value
'''

def derive(repository):
    path=Path(repository)/"tests/typed_relu/run.py"
    raw=base.read(path,PINS["tests/typed_relu/run.py"])
    replacements=image.json.loads("{\"factory_packet\":\"def factory_packet(n,spec,*,requires=False,rectify=False,invalid_suffix=False):\\n    raw=raw_input(spec);shape=spec['shape']\\n    require(spec['strides'] is None,'dense original transaction input')\\n    count=1+int(rectify)+int(invalid_suffix);end=32+64*count\\n    packet=b'HTORCH03'+struct.pack('<3Q',count,end+64+len(raw),0)\\n    packet+=struct.pack('<8Q',97,spec['dtype'],end,0,0,0,0,0)\\n    if rectify:packet+=struct.pack('<8Q',3,5,n.wire.reference(1),0,0,0,0,0)\\n    if invalid_suffix:packet+=struct.pack('<8Q',(1<<64)-1,n.wire.reference(1),0,0,0,0,0,0)\\n    packet+=struct.pack('<8Q',len(shape),int(requires),*shape,*([0]*(4-len(shape))),end+64,len(raw))+raw\\n    return packet\",\"compare\":\"def compare(n,row,unary_reference):\\n    spec=row['spec'];generator,rng=n.begin();source,handles=n.setup(spec['input'])\\n    original,source_node=n.tensor(source)\\n    n.check('complete independent source geometry and bits',original,n.expected(row['input']))\\n    command=(3,5,source)\\n    status,records,before,after=n.issue(n.wire.packet([command]))\\n    n.check('actual Torch ReLU acceptance',status,0)\\n    n.check('exact ReLU response',[r['opcode'] for r in records],[3])\\n    n.check('all84 input descriptor words unchanged',Memory(before['bytes']).node(source),Memory(after['bytes']).node(source))\\n    n.check('complete source unchanged',n.tensor(source)[0],original)\\n    result=records[0]['value'];actual,node=n.tensor(result)\\n    n.check('all ReLU result bytes and metadata equal actual Torch',actual,n.expected(row['result']))\\n    n.check('fresh Tensor Storage Version identities',\\n        [result!=source,node[27]!=source_node[27],node[28]!=source_node[28]],[True]*3)\\n    no_edges=(32,40,48,56,72,80,88,176,184,248,280,288,296,312,360,384,392,400,408,584,592,600,608,616,624,640,648,656,664)\\n    n.check('result has no AD Saved input or view retention edges',[node[o//8] for o in no_edges],[0]*len(no_edges))\\n    controls=0;unary_successors=[]\\n    if spec.get('controls'):\\n        for invalid in (0,1,generator):\\n            refused,_,_,_=n.issue(n.wire.packet([(3,5,invalid)]));n.check('invalid operand handle rollback',refused,1);controls+=1\\n        stale=n.create(spec['input']['dtype'],[1],bytes(WIDTHS[spec['input']['dtype']]));n.one(41,stale)\\n        refused,_,_,_=n.issue(n.wire.packet([(3,5,stale)]));n.check('stale operand handle rollback',refused,1);controls+=1\\n        for operation in (0,1,2,3,4,7,11,12,13,14,15,(1<<64)-1):\\n            if spec['input']['dtype'] in (4,5,6) and operation in (11,12,13,14,15):\\n                unary_successors.append(unary_controls.compare(n,row,source,result,generator,unary_reference,'typed_relu',operation))\\n            else:\\n                refused,_,_,_=n.issue(n.wire.packet([(3,operation,source)]))\\n                n.check('unimplemented typed unary remains an explicit refusal',refused,7)\\n            controls+=1\\n        refused,_,_,_=n.issue(factory_packet(n,spec['input'],requires=True))\\n        n.check('typed requires-grad factory remains an explicit boundary',refused,5);controls+=1\\n        grad=n.create(0,[2],struct.pack('<2I',0x3f800000,0x40000000),True)\\n        for opcode in ((108,109) if spec['input']['dtype'] in (4,5,6) else ()):\\n            refused,_,_,_=n.issue(n.wire.packet([(opcode,grad,spec['input']['dtype'],0,0)]))\\n            n.check('typed AD conversion remains unsupported with full rollback',refused,5);controls+=1\\n        n.one(41,grad)\\n        boolean=n.create(1,[2],b'\\\\x01\\\\x00')\\n        refused,_,_,_=n.issue(n.wire.packet([(3,5,boolean)]))\\n        n.check('actual Torch Bool ReLU refusal preserved',refused,7);controls+=1\\n        n.one(41,boolean)\\n        refused,_,_,_=n.issue(n.wire.packet([command,((1<<64)-1,source)]))\\n        n.check('successful ReLU then invalid suffix rolls back allocation',refused,4);controls+=1\\n        accepted,alias_records,_,_=n.issue(factory_packet(n,spec['input'],rectify=True))\\n        n.check('same-frame public factory and FE ReLU accepted',accepted,0)\\n        n.check('exact same-frame records',[r['opcode'] for r in alias_records],[97,3])\\n        n.check('same-frame FE source exact actual Torch',n.tensor(alias_records[0]['value'])[0],n.expected(row['input']))\\n        n.check('same-frame FE result exact actual Torch',n.tensor(alias_records[1]['value'])[0],n.expected(row['result']))\\n        n.one(41,alias_records[0]['value']);n.one(41,alias_records[1]['value']);controls+=1\\n        maps=n.s.maps();refused,_,_,_=n.issue(factory_packet(n,spec['input'],rectify=True,invalid_suffix=True))\\n        n.check('same-frame allocated factory-ReLU prefix rolls back',refused,4)\\n        n.check('same-frame rollback restores complete mappings',n.s.maps(),maps);controls+=1\\n        n.check('all packet controls leave original input unchanged',n.tensor(source)[0],original)\\n    for token in handles:n.one(41,token)\\n    n.check('result survives complete input release',n.tensor(result)[0],actual)\\n    n.one(41,result);n.end(generator,rng)\\n    allocation=None;elements=actual['numel']+sum(item['elements'] for item in unary_successors)\\n    if spec.get('allocation_control'):\\n        allocation_row=dict(row,spec=spec['input'])\\n        allocation=allocation_control(n,allocation_row);elements+=actual['numel']\\n    return dict(index=row['index'],name=spec['name'],accepted=True,elements=elements,\\n        bitwise=True,controls=controls,allocation_control=allocation,\\n        unary_successors=unary_successors,unknown_suffix_controls=2 if spec.get('controls') else 0)\",\"qualify\":\"def qualify(report,repository,build,build_sha,output,inputs):\\n    \\\"\\\"\\\"Reapply every comparison to the original retained physical execution.\\\"\\\"\\\"\\n    require(Path(repository).resolve()==ROOT,'actual typed/F16/BF16 ReLU source repository')\\n    qualification=module(ROOT/'tools/current_runtime/qualification.py','typed_relu_readback_build',inputs.bind)\\n    built=qualification.admit_build(build,inputs.bind,build_sha)\\n    require(report==json.loads(inputs.bind(output/'report.json'))\\n        and report['schema']=='heptatorch.typed-relu.unary15-dispatch-successor.native-observation.v1'\\n        and report['status']=='PASS' and report['group']=='typed_relu'\\n        and report['cases']==report['expected_cases']==len(CASES)==776\\n        and report['case_sha256']==CASE_SHA256 and not report['failures']\\n        and report['source_sha256']==built['source_sha256'] and report['native_sha256']==built['native_sha256']\\n        and report['actual_build_sha256']==build_sha and report['native_executed'] is True\\n        and report['Torch_executed'] is True and report['host_expected_values_computed'] is False\\n        and report['all_inputs_unchanged'] is True,'complete current typed/F16/BF16 ReLU native execution')\\n    for path,record in report['inputs'].items():\\n        raw=inputs.bind(path,record['sha256'])\\n        require(record==dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode)),\\n            'unchanged complete original typed/F16/BF16 ReLU observer input')\\n    reference=read_reference(Path(report['reference_directory']).resolve(strict=True),\\n        Path(report['reference_process_directory']).resolve(strict=True),inputs)\\n    require(reference['report_sha256']==report['reference_sha256'],'exact independent original reference')\\n    unary_reference=unary_controls.read_reference(\\n        Path(report['unary_reference_directory']).resolve(strict=True),\\n        Path(report['unary_reference_process_directory']).resolve(strict=True),inputs)\\n    require(unary_reference['report_sha256']==report['unary_reference_sha256']\\n        and unary_reference['admission']==report['unary_reference_admission']\\n        and unary_reference['admission']['reference_process_sha256']==report['unary_reference_process_sha256']\\n        and unary_reference['report']['actual_process']['python']==reference['report']['actual_process']['python'],\\n        'fresh complete fifteen-unary reference, process and identical actual interpreter')\\n    unary_successors=[];unknown_suffix_controls=0\\n    wire=load_wire(ROOT,inputs.bind);frames=checks=owners=elements=mappings=allocation_refusals=protocol_controls=0\\n    require(len(report['results'])==len(CASES),'all typed/F16/BF16 ReLU native child cases')\\n    for row,saved in zip(reference['report']['rows'],report['results']):\\n        require(saved==json.loads(inputs.bind(output/saved['name']/'observation.json'))\\n            and saved['status']=='PASS' and saved['name']=='case-%03d'%row['index'],'complete native per-case record')\\n        session=Replay(build/'heptatorch',wire,output/saved['name'],inputs.bind)\\n        n=Observer(session,wire,reference);observed=compare(n,row,unary_reference);finish=session.finish()\\n        require(observed==saved['result'] and n.checks==saved['checks'] and finish==saved['finish'],\\n            'every original bitwise geometry lifetime predicate reapplied to raw physical evidence')\\n        frames+=finish['frames'];owners+=finish['owner_reads'];checks+=n.checks;elements+=observed['elements']\\n        mappings+=finish['mapping_reads'];protocol_controls+=observed['controls']\\n        unary_successors.extend(observed['unary_successors']);unknown_suffix_controls+=observed['unknown_suffix_controls']\\n        if observed['allocation_control'] is not None:allocation_refusals+=observed['allocation_control']['allocation_refusals']\\n    require((frames,owners,checks,mappings)==(report['frames'],report['owner_reads'],report['checks'],report['mapping_reads']),\\n        'complete physical replay census')\\n    require(allocation_refusals==4 and protocol_controls==90,'all four actual allocation failures and all90 protocol controls')\\n    unary_proof=unary_controls.qualify_successors(unary_reference,unary_successors,'typed_relu')\\n    require(unknown_suffix_controls==8,'all eight full-frame and FE unknown opcode rollback controls')\\n    inputs.recheck()\\n    return dict(cases=776,frames=frames,assertions=checks,owner_snapshots=owners,native_sessions=776,\\n        bitwise_elements=elements,mapping_reads=mappings,actual_allocation_refusals=allocation_refusals,\\n        identical_request_recoveries=allocation_refusals,protocol_controls=protocol_controls,\\n        physical_replay=True,native_executed_by_qualifier=False,\\n        Torch_executed_by_qualifier=False,reference_sha256=reference['report_sha256'],\\n        unary_control_successors=unary_proof,unknown_suffix_controls=unknown_suffix_controls,\\n        unary_reference_sha256=unary_reference['report_sha256'],\\n        unary_reference_process_sha256=unary_reference['admission']['reference_process_sha256'],\\n        original_failure_reclassified=False,\\n        cpu_capability=reference['report']['cpu_capability'],requested_cpu_capability='avx2',torch_threads=1,\\n        original_refusal_successors=[row['spec']['legacy_refusal_label'] for row in reference['report']['rows']\\n            if 'legacy_refusal_label' in row['spec']],\\n        full_project_status='HOLD',host_expected_values_computed=False)\",\"main\":\"def main():\\n    parser=argparse.ArgumentParser(description=__doc__)\\n    parser.add_argument('--build-directory',type=Path,required=True)\\n    parser.add_argument('--expected-build-sha256',required=True)\\n    parser.add_argument('--torch-python',type=Path,required=True)\\n    parser.add_argument('--output',type=Path,required=True)\\n    parser.add_argument('--reference-directory',type=Path)\\n    parser.add_argument('--reference-execution',type=Path)\\n    parser.add_argument('--unary-reference-directory',type=Path,required=True)\\n    parser.add_argument('--unary-reference-execution',type=Path,required=True)\\n    args=parser.parse_args();build=args.build_directory.resolve();output=args.output.resolve()\\n    output.mkdir(parents=True,exist_ok=False);inputs=Inputs();started=time.monotonic()\\n    report=dict(schema='heptatorch.typed-relu.unary15-dispatch-successor.native-observation.v1',status='FAIL',group='typed_relu',\\n        cases=len(CASES),expected_cases=len(CASES),case_sha256=CASE_SHA256,results=[],failures=[],\\n        native_executed=False,Torch_executed=False,host_expected_values_computed=False,frames=0,checks=0,owner_reads=0,mapping_reads=0,\\n        actual_build_sha256=args.expected_build_sha256,full_project_status='HOLD')\\n    try:\\n        require(not sys.flags.optimize,'all independent predicates enabled')\\n        inputs.bind(Path(sys.executable).resolve())\\n        for directory in ('typed_relu','wide_neg','half_neg','numeric_predicates','half_logical'):\\n            for file in sorted((ROOT/'tests'/directory).glob('*.py')):inputs.bind(file)\\n        qualification=module(ROOT/'tools/current_runtime/qualification.py','typed_relu_build',inputs.bind)\\n        built=qualification.admit_build(build,inputs.bind,args.expected_build_sha256)\\n        report.update(source_sha256=built['source_sha256'],native_sha256=built['native_sha256'])\\n        require((args.reference_directory is None)==(args.reference_execution is None),\\n            'shared reference and actual process receipt must be supplied together')\\n        if args.reference_directory is None:\\n            supervisor=module(ROOT/'tests/current_runtime_process.py','typed_relu_process',inputs.bind)\\n            reference_directory=output/'reference';execution=output/'reference-execution';execution.mkdir()\\n            process=supervisor.execute([str(args.torch_python.absolute()),'-B',str(ROOT/'tests/typed_relu/reference.py'),\\n                '--output',str(reference_directory)],execution,300,cwd=ROOT)\\n            dump(execution/'process.json',process)\\n        else:\\n            reference_directory=args.reference_directory.resolve(strict=True)\\n            execution=args.reference_execution.resolve(strict=True)\\n        report.update(reference_directory=str(reference_directory),reference_process_directory=str(execution))\\n        reference=read_reference(reference_directory,execution,inputs)\\n        unary_reference=unary_controls.read_reference(args.unary_reference_directory,args.unary_reference_execution,inputs)\\n        require(unary_reference['report']['actual_process']['python']==reference['report']['actual_process']['python'],\\n            'same fixed actual interpreter for fresh unary and original ReLU observations')\\n        report.update(unary_reference_directory=unary_reference['admission']['reference_directory'],\\n            unary_reference_process_directory=unary_reference['admission']['reference_process_directory'],\\n            unary_reference_sha256=unary_reference['report_sha256'],\\n            unary_reference_process_sha256=unary_reference['admission']['reference_process_sha256'],\\n            unary_reference_admission=unary_reference['admission'])\\n        require(Path(args.torch_python).resolve(strict=True)==Path(reference['report']['actual_process']['python']['path']),\\n            'configured Torch interpreter equals the actual retained reference process')\\n        report.update(Torch_executed=True,reference_sha256=reference['report_sha256'],cpu_capability=reference['report']['cpu_capability'],\\n            requested_cpu_capability=reference['report']['requested_cpu_capability'],torch_threads=reference['report']['torch_threads'])\\n        wire=load_wire(ROOT,inputs.bind)\\n        for row in reference['report']['rows']:\\n            name='case-%03d'%row['index'];saved=dict(name=name,status='FAIL');session=None;n=None\\n            try:\\n                session=Live(build/'heptatorch',wire,output/name,inputs.bind);report['native_executed']=True\\n                n=Observer(session,wire,reference);saved['result']=compare(n,row,unary_reference);saved['status']='PASS'\\n            except BaseException as error:\\n                saved['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())\\n            finally:\\n                if session is not None:\\n                    try:saved['finish']=session.finish()\\n                    except BaseException as error:\\n                        saved.update(status='FAIL',finish_error=dict(type=type(error).__name__,message=str(error)))\\n                saved['checks']=n.checks if n is not None else 0\\n                if (output/name).exists():dump(output/name/'observation.json',saved)\\n            report['results'].append(saved)\\n            report['frames']+=saved.get('finish',{}).get('frames',0)\\n            report['owner_reads']+=saved.get('finish',{}).get('owner_reads',0)\\n            report['mapping_reads']+=saved.get('finish',{}).get('mapping_reads',0)\\n            report['checks']+=saved['checks']\\n            if saved['status']!='PASS':report['failures'].append(name)\\n            if row['index']%32==0 or saved['status']!='PASS':print(json.dumps(saved),flush=True)\\n        inputs.recheck();report['all_inputs_unchanged']=True\\n        if len(report['results'])==776 and not report['failures']:report['status']='PASS'\\n    except BaseException as error:\\n        report['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())\\n    report['inputs']=inputs.records;report['elapsed_seconds']=time.monotonic()-started\\n    dump(output/'report.json',report)\\n    if report['status']=='PASS':\\n        try:\\n            proof=qualify(report,ROOT,build,args.expected_build_sha256,output,Inputs())\\n            dump(output/'physical-qualification.json',proof)\\n        except BaseException as error:\\n            dump(output/'physical-qualification.json',dict(status='FAIL',error=str(error),traceback=traceback.format_exc()))\\n            print(json.dumps(dict(status='FAIL_PHYSICAL_REPLAY',error=str(error))),flush=True)\\n            return 1\\n    print(json.dumps({k:report.get(k) for k in ('status','cases','frames','checks','failures','error','physical_replay')}),flush=True)\\n    return 0 if report['status']=='PASS' else 1\"}")
    changes=[(base.function_span(raw,"module"),NEW_MODULE.rstrip(b"\n"),1,
        "only original build admission redirects to the complete current2350 pair")]
    for name in ("factory_packet","compare","qualify","main"):
        changes.append((base.function_span(raw,name),replacements[name].encode(),1,
            "explicit fifteen floating unary and eight unknown-u64max suffix successors"))
    body,proof=base.edited(raw,changes,allowed_functions={"module","factory_packet","compare","qualify","main"})
    base.need(raw[raw.index(b"class Observer("):raw.index(b"\ndef factory_packet(")]
        ==body[body.index(b"class Observer("):body.index(b"\ndef factory_packet(")],
        "whole original ReLU Observer remains byte-identical")
    base.need(base.function_span(raw,"read_reference")==base.function_span(body,"read_reference"),
        "whole original776 ReLU numerical reference reader remains byte-identical")
    original_compare=base.function_span(raw,"compare")
    successor_compare=base.function_span(body,"compare")
    prefix=original_compare[original_compare.index(b"    spec=row"):original_compare.index(b"    controls=0")]
    base.need(prefix==successor_compare[successor_compare.index(b"    spec=row"):successor_compare.index(b"    controls=0")],
        "every original ReLU numerical bitwise metadata ownership and no-edge assertion is unchanged")
    proof.update(changed_admission_definitions=["module"],
        changed_control_contract_definitions=["factory_packet","compare","qualify","main"],
        comparison_or_expected_value_edits=[
            dict(kind="actual_Torch_floating_unary_successors",original_case_indices=[404,774,775],
                operations=[11,12,13,14,15],original_expected_status=7,new_expected_status=0,
                expected_values="fresh actual pinned Torch bytes; no host computation"),
            dict(kind="unknown_transaction_suffix",old_opcode=125,new_opcode=(1<<64)-1,
                original_expected_status=4,new_expected_status=4,executed_slots=8)],
        original_path="tests/typed_relu/run.py",source_sha256=image.SOURCE,native_sha256=image.IMAGE,
        original776_cases_unchanged=True,all_expected_ReLU_bits_including_NaN_unchanged=True,
        original_Observer_and_read_reference_whole_bytes_unchanged=True,
        original_control_contract_unchanged=False,original_protocol_control_slots=90,
        explicit_floating_unary_successor_slots=15,unknown_opcode_suffix_slots=8,
        I64_unary_support_boundary_retained=True,original_failure_reclassified=False,previous_PASS_transferred=False)
    return body,proof

def planned(repository):
    body,proof=image.derive()
    rows={"exact2350-derived-profile.py":body,"exact2350-profile-inverse.json":image.json_bytes(proof)}
    body,proof=derive(repository)
    rows.update({"typedrelu776-original-run.py":body,"typedrelu776-original-run-inverse.json":image.json_bytes(proof)})
    return rows

def install(config_path):
    import types
    admission=image.install(config_path);profile=admission.Profile(config_path);config=profile.config
    for name,raw in planned(profile.repository).items():
        pin=config["executed_derivations"][name];path=Path(pin["path"]).resolve(strict=True)
        base.need(path==Path(config["derivations_directory"]).resolve(strict=True)/name
            and base.identity(raw)=={k:pin[k] for k in ("bytes","sha256")}
            and base.read(path,pin["sha256"])==raw and config["producers"][str(path)]==base.identity(raw),
            "complete regenerated Typed_ReLU source and strict2350 admission")
        profile.retain(name,raw)
    for relative,pin in PINS.items():base.read(profile.repository/relative,pin)
    sys.path.insert(0,str(profile.repository/"tests"))
    numeric_folder=profile.repository/"tests/numeric_predicates"
    numeric=base.module(base.read(numeric_folder/"__init__.py",PINS["tests/numeric_predicates/__init__.py"]),
        numeric_folder/"__init__.py","numeric_predicates",dict(__path__=[str(numeric_folder)],__package__="numeric_predicates"))
    for name in ("cases","evidence","native","run"):
        component=base.module(base.read(numeric_folder/(name+".py"),PINS["tests/numeric_predicates/"+name+".py"]),
            numeric_folder/(name+".py"),"numeric_predicates."+name,dict(__package__="numeric_predicates"))
        setattr(numeric,name,component)
    folder=profile.repository/"tests/typed_relu"
    package=base.module(base.read(folder/"__init__.py",PINS["tests/typed_relu/__init__.py"]),
        folder/"__init__.py","typed_relu",dict(__path__=[str(folder)],__package__="typed_relu"))
    package.cases=base.module(base.read(folder/"cases.py",PINS["tests/typed_relu/cases.py"]),
        folder/"cases.py","typed_relu.cases",dict(__package__="typed_relu"))
    def admit(build,bind,build_sha=None):
        result=profile.admit_build(build,bind,build_sha)
        base.need(result["source_sha256"]==image.SOURCE and result["native_sha256"]==image.IMAGE
            and result["functions"]==2350 and len(result["units"])==42,
            "entire actual2350 paired source ELF products and process admission")
        unused,inverse=profile.restore_800(bind(Path(build)/"runtime.hepta",image.SOURCE),bind)
        base.need(inverse["whole_inverse_exact"] is True and inverse["complete_successor_roundtrip"] is True
            and inverse["actual_functions"]==2350 and inverse["historical_functions"]==800,
            "whole actual2350 to original800 source inverse")
        profile.retain("typedrelu776-complete800-inverse.json",image.json_bytes(inverse))
        for relative,pin in PINS.items():bind(profile.repository/relative,pin)
        profile.bind_producers(bind)
        return result
    unary_path=HERE/"unary_controls.py"
    unary_controls=base.module(base.read(unary_path,"95f4d7e064b64a076820a19a7115e89c4a5ea008096f2fd75684bad4d1eeb749"),unary_path,"typed_relu_unary_controls")
    driver=base.module(derive(profile.repository)[0],folder/"run.py","typed_relu.run",
        dict(EXACT_QUALIFICATION=types.SimpleNamespace(admit_build=admit),unary_controls=unary_controls,__package__="typed_relu"))
    package.run=driver
    return admission,profile,driver,package,numeric.native

def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config",type=Path,required=True)
    args,rest=parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        "all original Typed_ReLU predicates enabled with isolated host imports")
    admission,profile,driver,reference,native=install(args.admission_config)
    inputs=driver.Inputs();profile.admit_build(profile.build_directory,inputs.bind)
    sys.argv=[str(driver.__file__)]+rest
    result=driver.main();inputs.recheck();return result

if __name__=="__main__":raise SystemExit(main())
