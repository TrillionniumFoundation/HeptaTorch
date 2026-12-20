"""Four exact Wide405 unary slots and one factory slot, with full original owner checks."""
import ast,hashlib,importlib.util,json,re,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate")
UNARY=Path("/var/tmp/HeptaTorch-original-wide405-unary4-reference-preparation-v2/actual-v1/candidate")
FACTORY=Path("/var/tmp/HeptaTorch-original35-half-factory2-reference-preparation-v1/actual-v1/candidate")
SOURCE="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
IMAGE="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
REFERENCE_SHA="b4d6f084bdee2de8a4a25dcad5c12ac3e8177d0630307503aa8786075cad6c20"
FACTORY_SHA="bef285bc4a2acf9d7daf5f09527aa04b34e9d8737006abd39d0672fdc1fe36a2"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def require(ok,message):
    if not ok:raise ValueError("explicit Wide405 successor: "+message)
def module(path,name,inputs,expected=None):
    raw=inputs.bind(path,expected)
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m)
    require(Path(m.__file__).resolve(strict=True)==path.resolve(strict=True),"actual complete module path")
    return m
def definitions(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def original_sources(inputs):
    lock=json.loads(inputs.bind(HERE/"source-lock.json"))
    for row in lock["files"]:
        path=HERE/row["path"];raw=inputs.bind(path,row["sha256"])
        require(len(raw)==row["bytes"] and stat.S_IMODE(path.stat().st_mode)==row["mode"],"complete frozen successor source")
    proof=json.loads(inputs.bind(HERE/"run-inverse.json"))
    old=inputs.bind(HERE/"basis-selected-wide-neg.py",proof["original"]["sha256"])
    new=inputs.bind(HERE/"derived-wide-neg.py",proof["derived"]["sha256"])
    require(inputs.bind(ORIGINAL/"tests/wide_neg/run.py",proof["original"]["sha256"])==old,"complete actual selected old405")
    restored=new
    for edit in reversed(proof["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        require(restored.count(b)==edit["count"],"exact original driver inverse count")
        restored=restored.replace(b,a,edit["count"])
    require(restored==old,"whole original405 including all unexecuted assertions restored")
    a,b=definitions(old),definitions(new)
    require(a.keys()==b.keys() and [k for k in a if a[k]!=b[k]]==proof["changed_functions"],"only explicit reference, comparisons, replay and admission changed")
    for name in("Observer","factory_packet"):require(a[name]==b[name],"complete original physical observer and request unchanged")
    require(inputs.bind(ORIGINAL/"tests/wide_neg/cases.py")==inputs.bind(HERE/"basis-wide-cases.py"),"all405 original recipes")
    comparator=json.loads(inputs.bind(HERE/"comparator-inverse.json"))
    donor=inputs.bind(HERE/"basis-semantic-half-neg.py",comparator["basis_file_sha256"])
    original=definitions(donor)["compare"].rstrip()
    current=definitions(inputs.bind(Path(__file__).resolve()))["compare_unary"].rstrip()
    require(sha(original)==comparator["basis_function_sha256"] and sha(current)==comparator["derived_function_sha256"],"complete donor and actual owner comparator")
    restored=current
    for edit in reversed(comparator["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        require(restored.count(b)==edit["count"],"exact comparator inverse site count")
        restored=restored.replace(b,a)
    require(restored==original,"all original metadata, owner, release and generator assertions restored")
    coordinator=json.loads(inputs.bind(HERE/"coordinator-inverse.json"))
    prior=inputs.bind(HERE/"basis-half371-coordinator.py",coordinator["original"]["sha256"])
    current=inputs.bind(HERE/"run.py",coordinator["derived"]["sha256"])
    restored=current
    for edit in reversed(coordinator["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        require(restored.count(b)==edit["count"],"exact coordinator inverse count")
        restored=restored.replace(b,a,edit["count"])
    require(restored==prior,"whole original supervision and complete group coordinator restored")
    return dict(consumer_inverse=proof,comparator_inverse=comparator,coordinator_inverse=coordinator)
def factory_native(inputs):
    return module(FACTORY/"tests/original35_half_grad_factory_control/native.py",
                  "wide405_complete_factory_native",inputs,
                  "72d6d99c7d0268fd87ca93ff9acd2b2001f1f5aa344c5050b0b3e20bbb0b6cf5")
def admit(build,inputs):
    proof=original_sources(inputs)
    raw=inputs.bind(Path(build)/"runtime.hepta",SOURCE)
    contract=json.loads(inputs.bind(UNARY/"tests/original35_wide_unary_controls4/source-contract.json"))
    require(len(raw)==contract["source_bytes"] and contract["source_sha256"]==SOURCE and contract["native_sha256"]==IMAGE,"whole actual b689 source")
    marks=list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(",raw))
    require(len(marks)==3632,"complete actual retained800 function census")
    bodies={m[1].decode():raw[m.start():marks[i+1].start()if i+1<len(marks)else len(raw)]for i,m in enumerate(marks)}
    for row in contract["functions"]:
        value=bodies[row["name"]]
        require(value==row["text"].encode() and len(value)==row["bytes"] and sha(value)==row["sha256"],"complete actual unary dispatch body")
    factory=factory_native(inputs).admit_source(Path(build)/"runtime.hepta",inputs)
    require(factory["source_sha256"]==SOURCE and factory["native_sha256"]==IMAGE,"same complete constructor source")
    return dict(status="PASS_COMPLETE_WIDE405_SOURCE_AND_EXPLICIT_CONTROL_INVERSES_ONLY",proof=proof,
                source_sha256=SOURCE,native_sha256=IMAGE,constructor_source=factory,
                native_executed=False,Torch_executed=False)
def expected(reference,value):
    return {key:reference['blob'](item) if key in ('logical','storage') else item
            for key,item in value.items() if key not in ('tensor_identity','storage_identity')}
def read_reference(inputs):
    original_sources(inputs)
    oldpath=list(sys.path);sys.path.insert(0,str(UNARY/"tests"))
    try:
        reader=module(UNARY/"tests/original35_wide_unary_controls4/reader.py","wide405_strict_unary4_reader",inputs)
        unary=reader.read_locator(UNARY,inputs)
    finally:sys.path[:]=oldpath
    require(unary["report_sha256"]==REFERENCE_SHA and unary["locator"]["process_sha256"]==
            "9595ef8115038c13411e9c30ac7afbec5c88f04ef7018694559e63b4772e2368","one actual fixed four-case reference and supervisor")
    reader=module(ORIGINAL/"tests/f64_grad_factory_control/reader.py","wide405_original_f64_factory_reader",inputs,
                  "6012c850fbd5c9559696606be07916865b60c20e17291f0ef556a8b5d5e84fae")
    factory=reader.read_locator(ORIGINAL,inputs)
    require(factory["report_sha256"]==FACTORY_SHA,"original actual single F64 constructor reference unchanged")
    cases=module(ORIGINAL/"tests/wide_neg/cases.py","wide405_full_original_literal_cases",inputs)
    require(len(cases.CASES)==405,"all original405")
    original=cases.CASES[404];controls={};labels=[]
    for index,(observed,operation)in enumerate(zip(unary["report"]["rows"],(12,13,14,15))):
        require(observed["original_case_index"]==404 and observed["original_request"]==
                dict(opcode=3,operation=operation,reserved=[0,0,0,0,0]) and observed["original_expected_status"]==7,
                "one exact original unary request including all padding")
        before=observed["stages"][0]["tensors"]["root"];after=observed["stages"][1]["tensors"]["result"]
        require(original["name"]==observed["original_case_name"] and original["operation"]=="neg"
                and original["controls"]is True and original["input"]["dtype"]==4
                and original["input"]["shape"]==[2] and original["input"]["strides"]is None
                and original["input"]["offset"]==0 and original["input"]["storage_count"]==2
                and cases.raw_input(original["input"])==unary["blob"](before["logical"])==
                    bytes.fromhex(observed["input"]["raw_hex"]),"whole original literal input including signed zero")
        mapping=dict(group="wide_neg",label=observed["name"],original_case_index=404,original_case_name=original["name"],
            reference_case_index=index,opcode=3,operation=operation,native_dtype=4,shape=[2],strides=None,
            storage_offset=0,storage_count=2,element_size=8,raw_input_bytes=16,
            raw_input_sha256=sha(cases.raw_input(original["input"])),
            original_recipe_sha256=sha((json.dumps(original,sort_keys=True,separators=(",",":"))+"\n").encode()))
        controls[404,operation]=dict(original_spec=original,row=dict(input=before,result=after),mapping=mapping)
        labels.append(observed["name"])
    require(len(controls)==len(labels)==4,"all four and no additional original unary slots")
    return dict(unary=dict(unary,controls=controls,labels=labels),factory=factory)

def compare_unary(n, row, source, negation, generator, reference, operation):
    """Execute the original request and observe its explicit numerical successor."""
    from numeric_predicates.native import Memory
    require((row['index'], operation) in reference['controls'], 'only an admitted original F64 unary control')
    selected = reference['controls'][row['index'], operation]
    require(row['spec'] == selected['original_spec'], 'complete original negation recipe identity')
    successor, mapping = selected['row'], selected['mapping']
    original, _ = n.tensor(source)
    negated, _ = n.tensor(negation)
    n.check('original selected-unary operand equals actual independent Torch F64 unary input',
            original, expected(reference, successor['input']))
    n.check('the same input also equals the original Torch negation input', original, n.expected(row['input']))
    rng = n.one(63, generator)['payload']
    n.check('complete Generator bytes before the original F64 unary control', len(rng), 5056)
    request = n.wire.packet([(3, operation, source)])
    exact = b'HTORCH03'+struct.pack('<3Q', 1, 96, 0)+struct.pack('<8Q', 3, operation, source, 0, 0, 0, 0, 0)
    n.check('complete original selected-unary request envelope, capability and padding', request, exact)
    status, records, before, after = n.issue(request)
    n.check('original unary-selected-unary refusal now matches actual Torch F64 unary success', status, 0)
    n.check('the original F64 unary request returns one matching opcode', [item['opcode'] for item in records], [3])
    before_memory, after_memory = Memory(before['bytes']), Memory(after['bytes'])
    source_node, negation_node = before_memory.node(source), before_memory.node(negation)
    n.check('F64 unary preserves all84 original source descriptor words', after_memory.node(source), source_node)
    n.check('F64 unary preserves all84 live negation descriptor words', after_memory.node(negation), negation_node)
    n.check('F64 unary allocates only one fresh Tensor, Storage and Version',
            [new-old for old, new in zip(before_memory.live_counts(), after_memory.live_counts())],
            [1, 1, 1, 0, 0, 0, 0, 0])
    result = records[0]['value']
    actual, node = n.tensor(result)
    n.check('all original-control F64 unary bytes and metadata equal actual Torch',
            actual, expected(reference, successor['result']))
    n.check('F64 unary owns fresh Tensor Storage Version identities independent of both live tensors',
            [result not in (source, negation), node[27] not in (source_node[27], negation_node[27]),
             node[28] not in (source_node[28], negation_node[28])], [True]*3)
    no_edges = (32, 40, 48, 56, 72, 80, 88, 176, 184, 248, 280, 288, 296, 312, 360,
                384, 392, 400, 408, 584, 592, 600, 608, 616, 624, 640, 648, 656, 664)
    n.check('F64 unary retains no AD Saved input or view edges',
            [node[offset//8] for offset in no_edges], [0]*len(no_edges))
    n.one(41, result)
    released = Memory(n.s.owner()['bytes'])
    n.check('F64 unary-result release restores every original live object count',
            released.live_counts(), before_memory.live_counts())
    n.check('F64 unary-result release preserves all84 original source words', released.node(source), source_node)
    n.check('F64 unary-result release preserves all84 original negation words', released.node(negation), negation_node)
    n.check('both complete original tensors survive F64 unary-result release',
            [n.tensor(source)[0], n.tensor(negation)[0]], [original, negated])
    n.check('all complete Generator bytes survive F64 unary and result release', n.one(63, generator)['payload'], rng)
    n.check('original owner audit after releasing the F64 unary successor', n.one(53)['value'], 1)
    return dict(mapping, original_expected_status=7, actual_status=status,
        original_request_bytes=len(request), original_request_sha256=sha(request),
        original_request_hex=request.hex(), actual_source_capability=source,
        reference_sha256=reference['report_sha256'], elements=actual['numel'],
        result_logical_bytes=len(actual['logical']), result_logical_sha256=sha(actual['logical']),
        result_storage_bytes=len(actual['storage']), result_storage_sha256=sha(actual['storage']),
        fresh_tensor_storage_version=True, complete_source_and_negation_preserved=True,
        complete_generator_preserved=True, result_released=True,
        all_other_original_control_slots_retained=True, host_expected_values_computed=False)




def compare_factory(n,row,source,result,generator,request,reference):
    require(row["index"]==404,"one exact original F64 factory control")
    # The complete native helper was admitted before the first native session.
    helper=sys.modules["wide405_complete_factory_native"]
    return helper.compare(n,row,source,result,generator,request,reference,"wide_neg")
def qualify(reference,unary_records,factory_records,build,inputs):
    source=admit(build,inputs)
    unary=reference["unary"];factory=reference["factory"]
    require([r["label"]for r in unary_records]==unary["labels"] and len(unary_records)==4,
            "all four original unary requests physically replayed in original order")
    for record,key in zip(unary_records,unary["controls"]):
        mapping=unary["controls"][key]["mapping"]
        require(all(record[name]==value for name,value in mapping.items())
                and record["original_expected_status"]==7 and record["actual_status"]==0
                and record["elements"]==2 and record["reference_sha256"]==unary["report_sha256"]
                and record["fresh_tensor_storage_version"]is True
                and record["complete_source_and_negation_preserved"]is True
                and record["complete_generator_preserved"]is True
                and record["result_released"]is True and record["all_other_original_control_slots_retained"]is True
                and record["host_expected_values_computed"]is False,"complete literal mapping and every original owner predicate")
    require(len(factory_records)==1 and factory_records[0]["original_case_index"]==404,"exact single original factory control replayed")
    row=factory_records[0]
    require(row["native_dtype"]==4 and row["actual_status"]==0 and row["original_expected_status"]==5
            and row["reference_sha256"]==factory["report_sha256"]
            and row["original_request_unchanged"]is True
            and row["complete_Tensor_Storage_Version_identity_and_release_checked"]is True
            and row["actual_gradient_absence_and_retain_flag_checked"]is True
            and row["original_refusal_counted_as_pass"]is False,"complete actual F64 constructor observation")
    return dict(original_cases=405,original_control_slots=46,actual_allocation_refusals_required=2,
        unary_cases=4,factory_cases=1,unary_records=unary_records,factory_records=factory_records,
        unary_reference_sha256=unary["report_sha256"],factory_reference_sha256=factory["report_sha256"],
        whole_original405_and_physical_replay_required=True,original_I64_and108_109_refusals_retained=True,
        source_proof=source,original_refusals_all_passed=False,backward_numerical_qualification=False,
        host_expected_values_computed=False,full_pytorch_rewrite_complete=False)
