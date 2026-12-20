"""Seven exact typed-ReLU control successors; all original776 values and owner predicates remain."""
import ast,hashlib,importlib.util,json,re,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate")
UNARY=Path("/var/tmp/HeptaTorch-original-wide405-unary4-reference-preparation-v2/actual-v1/candidate")
FACTORY=Path("/var/tmp/HeptaTorch-typedrelu776-half2-custody-restored-H-v1/actual-v1/candidate")
CURRENT_HALF2_BINDING=Path("/var/tmp/HeptaTorch-typedrelu776-half2-custody-restored-H-v1/package")
SOURCE="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
IMAGE="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
REFERENCE_SHA="b4d6f084bdee2de8a4a25dcad5c12ac3e8177d0630307503aa8786075cad6c20"
FACTORY_SHA="bef285bc4a2acf9d7daf5f09527aa04b34e9d8737006abd39d0672fdc1fe36a2"
HALF_FACTORY_SHA="72825d76e463ad259177e7e556e407a82878e8180fd58f589bc00c82f3e21523"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def require(ok,message):
    if not ok:raise ValueError("explicit TypedReLU776 successor: "+message)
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
    old=inputs.bind(HERE/"basis-selected-typed-relu.py",proof["original"]["sha256"])
    new=inputs.bind(HERE/"derived-typed-relu.py",proof["derived"]["sha256"])
    require(inputs.bind(ORIGINAL/"tests/typed_relu/run.py",proof["original"]["sha256"])==old,"complete actual selected old405")
    restored=new
    for edit in reversed(proof["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        require(restored.count(b)==edit["count"],"exact original driver inverse count")
        restored=restored.replace(b,a,edit["count"])
    require(restored==old,"whole original776 including all unexecuted assertions restored")
    a,b=definitions(old),definitions(new)
    require(a.keys()==b.keys() and [k for k in a if a[k]!=b[k]]==proof["changed_functions"],"only explicit reference, comparisons, replay and admission changed")
    for name in("Observer","factory_packet"):require(a[name]==b[name],"complete original physical observer and request unchanged")
    require(inputs.bind(ORIGINAL/"tests/typed_relu/cases.py")==inputs.bind(HERE/"basis-typed-relu-cases.py"),"all776 original recipes")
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
    prior=inputs.bind(HERE/"basis-wide405-coordinator.py",coordinator["original"]["sha256"])
    current=inputs.bind(HERE/"run.py",coordinator["derived"]["sha256"])
    restored=current
    for edit in reversed(coordinator["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        require(restored.count(b)==edit["count"],"exact coordinator inverse count")
        restored=restored.replace(b,a,edit["count"])
    require(restored==prior,"whole original supervision and complete group coordinator restored")
    factoryproof=json.loads(inputs.bind(HERE/"factory-inverse.json"))
    oldfactory=inputs.bind(HERE/"basis-factory-native.py",factoryproof["original"]["sha256"])
    newfactory=inputs.bind(HERE/"factory.py",factoryproof["derived"]["sha256"])
    restored=newfactory
    for edit in reversed(factoryproof["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        require(restored.count(b)==edit["count"],"whole factory helper inverse count")
        restored=restored.replace(b,a,edit["count"])
    require(restored==oldfactory,"complete original factory owner and lifetime helper restored")
    selfproof=json.loads(inputs.bind(HERE/"helper-inverse.json"))
    oldhelper=inputs.bind(HERE/"basis/basis-wide405/successors.py",selfproof["original"]["sha256"])
    newhelper=inputs.bind(Path(__file__).resolve(),selfproof["derived"]["sha256"])
    restored=newhelper
    for edit in reversed(selfproof["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        require(restored.count(b)==edit["count"],"whole reference and source helper inverse count")
        restored=restored.replace(b,a,edit["count"])
    require(restored==oldhelper,"complete previous admission and reference helper restored")
    binding_lock_raw=inputs.bind(CURRENT_HALF2_BINDING/"source-lock.json",
        "7905ff525e714c8692939978bb5a4befcc6daf31f3ddd21483ee08cda41be041")
    require(binding_lock_raw==inputs.bind(HERE/"basis-current-half2-custody/source-lock.json"),"whole current Half2 binding lock")
    binding_lock=json.loads(binding_lock_raw)
    for row in binding_lock["files"]:
        path=CURRENT_HALF2_BINDING/row["path"]
        value=inputs.bind(path,row["sha256"])
        require(len(value)==row["bytes"]and stat.S_IMODE(path.stat().st_mode)==row["mode"]==0o644 and
                value==inputs.bind(HERE/"basis-current-half2-custody"/row["path"]),"all current binding source bytes and modes")
    binding_gate=module(CURRENT_HALF2_BINDING/"source_check.py","typedrelu776_current_half2_binding_gate",inputs,
        "16e724f9db5bb08f0b54bf45ade14a951a678613f34bc2696f2a001205257c1d").verify()
    restoration_raw=inputs.bind(FACTORY.parent/"report.json","03a168d288bc95234dd47c692a06a555e840c6214de939d4f1eb5ca8752dab5a")
    require(restoration_raw==inputs.bind(HERE/"half2-actual-restoration-report.json"),"whole actual current physical restoration report")
    restoration=json.loads(restoration_raw)
    require(restoration["status"]=="PASS_COMPLETE_ORIGINAL_HALF2_REFERENCE_CURRENT_PHYSICAL_RESTORATION"and
        restoration["original_population"]==18867 and restoration["restored_from_exact_donor"]==161 and
        restoration["immutable_wheel_members"]==12567 and restoration["original_eleven_predicates"]is True and
        restoration["original_candidate_modified"]is restoration["donor_modified"]is restoration["old_physical_identity_reused"]is
        restoration["Torch_executed"]is restoration["native_executed"]is restoration["reference_resampled"]is False,
        "explicit current physical evidence does not replace the historical process or numerical reference")
    for name,key in (("reference-admission.json","full_current_reference_admission"),("copy-index.json","copy_index")):
        value=inputs.bind(FACTORY.parent/name,restoration[key]["sha256"])
        require(len(value)==restoration[key]["bytes"],"every complete actual restoration record")
    current_half2=dict(report=restoration,source_gate=binding_gate,
        original_reference_is_revalidated_by_unchanged_custody=True,original_math_reference_resampled=False)
    lineage=module(HERE/"lineage.py","typedrelu776_actual_selected_lineage",inputs)
    ancestry=lineage.verify(inputs,ORIGINAL,old)
    return dict(consumer_inverse=proof,comparator_inverse=comparator,coordinator_inverse=coordinator,
                factory_inverse=factoryproof,helper_inverse=selfproof,actual_selected_lineage=ancestry,current_half2_custody=current_half2)
def factory_native(inputs):
    return module(HERE/"factory.py","typedrelu776_complete_factory_native",inputs,
                  "20dfbb2609d32ef38ddcea6d9ca2ad0aa00f0a29eaad2640be17b99aa16f4d10")
def admit(build,inputs):
    proof=original_sources(inputs)
    raw=inputs.bind(Path(build)/"runtime.hepta",SOURCE)
    contract_raw=inputs.bind(UNARY/"tests/original35_wide_unary_controls4/source-contract.json",
                             "51da81e4e73dcd7de031503f0cbdd9d9e7bfee3721b55ee0c5c5e19e57025540")
    require(contract_raw==inputs.bind(HERE/"basis/basis-reference4/source-contract.json"),"complete original fixed Wide4 source contract")
    contract=json.loads(contract_raw)
    require(len(raw)==contract["source_bytes"] and contract["source_sha256"]==SOURCE and contract["native_sha256"]==IMAGE,"whole actual b689 source")
    marks=list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(",raw))
    require(len(marks)==3632,"complete actual retained800 function census")
    bodies={m[1].decode():raw[m.start():marks[i+1].start()if i+1<len(marks)else len(raw)]for i,m in enumerate(marks)}
    for row in contract["functions"]:
        value=bodies[row["name"]]
        require(value==row["text"].encode() and len(value)==row["bytes"] and sha(value)==row["sha256"],"complete actual unary dispatch body")
    factory=factory_native(inputs).admit_source(Path(build)/"runtime.hepta",inputs)
    require(factory["source_sha256"]==SOURCE and factory["native_sha256"]==IMAGE,"same complete constructor source")
    return dict(status="PASS_COMPLETE_TYPED_RELU776_SOURCE_AND_EXPLICIT_CONTROL_INVERSES_ONLY",proof=proof,
                source_sha256=SOURCE,native_sha256=IMAGE,constructor_source=factory,
                native_executed=False,Torch_executed=False)
def expected(reference,value):
    return {key:reference['blob'](item) if key in ('logical','storage') else item
            for key,item in value.items() if key not in ('tensor_identity','storage_identity')}
def read_reference(inputs):
    original_sources(inputs)
    oldpath=list(sys.path);sys.path.insert(0,str(UNARY/"tests"))
    try:
        reader=module(UNARY/"tests/original35_wide_unary_controls4/reader.py","typedrelu776_strict_unary4_reader",inputs,
                      "f19f76196ed5523ee9ef48055567acf3b843e79447d192424a3bcaa0ca3577dd")
        unary=reader.read_locator(UNARY,inputs)
    finally:sys.path[:]=oldpath
    require(unary["report_sha256"]==REFERENCE_SHA and unary["locator"]["process_sha256"]==
            "9595ef8115038c13411e9c30ac7afbec5c88f04ef7018694559e63b4772e2368",
            "one complete actual fixed four-case reference and supervisor")
    reader=module(ORIGINAL/"tests/f64_grad_factory_control/reader.py","typedrelu776_original_f64_factory_reader",inputs,
                  "6012c850fbd5c9559696606be07916865b60c20e17291f0ef556a8b5d5e84fae")
    f64=reader.read_locator(ORIGINAL,inputs)
    require(f64["report_sha256"]==FACTORY_SHA,"original actual single F64 factory reference unchanged")
    oldpath=list(sys.path);sys.path.insert(0,str(FACTORY/"tests"))
    try:
        reader=module(CURRENT_HALF2_BINDING/"reader.py","typedrelu776_original_half_factory_reader",inputs,
                      "4cbd02ce52a18d17710cf4ec39eb85478ee283f0268513adade250129c5ff6b0")
        half=reader.read_locator(FACTORY,inputs)
    finally:sys.path[:]=oldpath
    require(half["report_sha256"]==HALF_FACTORY_SHA and half["locator"]["process_sha256"]==
            "777cada7163bd13341dc5f6dfe983a650226db25b67e56b51b6acaed3d2fea42",
            "original actual two Half factories and original supervising process unchanged")
    cases=module(ORIGINAL/"tests/typed_relu/cases.py","typedrelu776_full_original_literal_cases",inputs,
                 "385968517dbd6f5ecd5606384fb8b8920544e0195fc4bf349dc0df76524538ac")
    require(len(cases.CASES)==776 and cases.CASE_SHA256==
            "117a548388a0ca08715e5922abb2ea0bf4b1d3b346ee3212238316400378367f",
            "all original776 literal recipes unchanged")
    original=cases.CASES[404];controls={};labels=[]
    literal=dict(dtype=4,shape=[2],strides=None,offset=0,storage_count=2,
                 words=[0x3ff0000000000000,0x8000000000000000])
    require(original==dict(name="relu-successor-unsupported-F64-neg",operation="relu",input=literal,controls=True),
            "every original case404 field equals the explicit input crosswalk")
    for index,(observed,operation)in enumerate(zip(unary["report"]["rows"],(12,13,14,15))):
        require(observed["group"]=="wide_neg" and observed["original_case_index"]==404 and
                observed["original_case_name"]=="successor-unsupported-F64-neg" and
                observed["original_request"]==dict(opcode=3,operation=operation,reserved=[0,0,0,0,0]) and
                observed["original_expected_status"]==7,
                "same actual unary request; preserve its original reference attribution")
        before=observed["stages"][0]["tensors"]["root"];after=observed["stages"][1]["tensors"]["result"]
        require(cases.raw_input(original["input"])==unary["blob"](before["logical"])==
                bytes.fromhex(observed["input"]["raw_hex"]) and observed["input"]==
                dict(native_dtype=4,shape=[2],requires_grad=False,raw_hex="000000000000f03f0000000000000080"),
                "all literal bits and dtype geometry including signed zero are identical")
        label="typed-relu-404-unary-"+str(operation)
        mapping=dict(group="typed_relu",label=label,original_case_index=404,original_case_name=original["name"],
            reference_case_index=index,reference_case_name=observed["name"],reference_original_group="wide_neg",
            opcode=3,operation=operation,native_dtype=4,shape=[2],strides=None,storage_offset=0,storage_count=2,
            element_size=8,raw_input_bytes=16,raw_input_sha256=sha(cases.raw_input(original["input"])),
            original_recipe_sha256=sha((json.dumps(original,sort_keys=True,separators=(",",":"))+"\n").encode()))
        controls[404,operation]=dict(original_spec=original,row=dict(input=before,result=after),mapping=mapping)
        labels.append(label)
    require(len(controls)==len(labels)==4,"all four and no additional original unary slots")
    for at,dtype,raw_hex,name in ((404,4,"000000000000f03f0000000000000080","relu-successor-unsupported-F64-neg"),
            (774,5,"003c0080","relu-successor-unsupported-half5-neg"),
            (775,6,"803f0080","relu-successor-unsupported-half6-neg")):
        raw=bytes.fromhex(raw_hex);width=2 if dtype in (5,6)else 8
        literal=dict(dtype=dtype,shape=[2],strides=None,offset=0,storage_count=2,
                     words=[int.from_bytes(raw[i:i+width],"little")for i in (0,width)])
        require(cases.CASES[at]==dict(name=name,operation="relu",input=literal,controls=True),
                "every original floating factory input recipe and actual typed-ReLU slot")
        reference=f64 if dtype==4 else half
        match=[r for r in reference["report"]["rows"]if r["factory"]==
               dict(native_dtype=dtype,shape=[2],requires_grad=True,raw_hex=raw_hex)]
        require(len(match)==1 and reference["blob"](match[0]["stages"][0]["tensors"]["root"]["logical"])==raw,
                "one complete independently observed identical factory input; no host values")
    return dict(unary=dict(unary,controls=controls,labels=labels),factory=dict(f64=f64,half=half))

def compare_unary(n, row, source, primary_result, generator, reference, operation):
    """Execute the original request and observe its explicit numerical successor."""
    from numeric_predicates.native import Memory
    require((row['index'], operation) in reference['controls'], 'only an admitted original F64 unary control')
    selected = reference['controls'][row['index'], operation]
    require(row['spec'] == selected['original_spec'], 'complete original primary_result recipe identity')
    successor, mapping = selected['row'], selected['mapping']
    original, _ = n.tensor(source)
    primary_value, _ = n.tensor(primary_result)
    n.check('original selected-unary operand equals actual independent Torch F64 unary input',
            original, expected(reference, successor['input']))
    n.check('the same input also equals the original Torch primary_result input', original, n.expected(row['input']))
    rng = n.one(63, generator)['payload']
    n.check('complete Generator bytes before the original F64 unary control', len(rng), 5056)
    request = n.wire.packet([(3, operation, source)])
    exact = b'HTORCH03'+struct.pack('<3Q', 1, 96, 0)+struct.pack('<8Q', 3, operation, source, 0, 0, 0, 0, 0)
    n.check('complete original selected-unary request envelope, capability and padding', request, exact)
    status, records, before, after = n.issue(request)
    n.check('original unary-selected-unary refusal now matches actual Torch F64 unary success', status, 0)
    n.check('the original F64 unary request returns one matching opcode', [item['opcode'] for item in records], [3])
    before_memory, after_memory = Memory(before['bytes']), Memory(after['bytes'])
    source_node, primary_result_node = before_memory.node(source), before_memory.node(primary_result)
    n.check('F64 unary preserves all84 original source descriptor words', after_memory.node(source), source_node)
    n.check('F64 unary preserves all84 live primary_result descriptor words', after_memory.node(primary_result), primary_result_node)
    n.check('F64 unary allocates only one fresh Tensor, Storage and Version',
            [new-old for old, new in zip(before_memory.live_counts(), after_memory.live_counts())],
            [1, 1, 1, 0, 0, 0, 0, 0])
    result = records[0]['value']
    actual, node = n.tensor(result)
    n.check('all original-control F64 unary bytes and metadata equal actual Torch',
            actual, expected(reference, successor['result']))
    n.check('F64 unary owns fresh Tensor Storage Version identities independent of both live tensors',
            [result not in (source, primary_result), node[27] not in (source_node[27], primary_result_node[27]),
             node[28] not in (source_node[28], primary_result_node[28])], [True]*3)
    no_edges = (32, 40, 48, 56, 72, 80, 88, 176, 184, 248, 280, 288, 296, 312, 360,
                384, 392, 400, 408, 584, 592, 600, 608, 616, 624, 640, 648, 656, 664)
    n.check('F64 unary retains no AD Saved input or view edges',
            [node[offset//8] for offset in no_edges], [0]*len(no_edges))
    n.one(41, result)
    released = Memory(n.s.owner()['bytes'])
    n.check('F64 unary-result release restores every original live object count',
            released.live_counts(), before_memory.live_counts())
    n.check('F64 unary-result release preserves all84 original source words', released.node(source), source_node)
    n.check('F64 unary-result release preserves all84 original primary_result words', released.node(primary_result), primary_result_node)
    n.check('both complete original tensors survive F64 unary-result release',
            [n.tensor(source)[0], n.tensor(primary_result)[0]], [original, primary_value])
    n.check('all complete Generator bytes survive F64 unary and result release', n.one(63, generator)['payload'], rng)
    n.check('original owner audit after releasing the F64 unary successor', n.one(53)['value'], 1)
    return dict(mapping, original_expected_status=7, actual_status=status,
        original_request_bytes=len(request), original_request_sha256=sha(request),
        original_request_hex=request.hex(), actual_source_capability=source,
        reference_sha256=reference['report_sha256'], elements=actual['numel'],
        result_logical_bytes=len(actual['logical']), result_logical_sha256=sha(actual['logical']),
        result_storage_bytes=len(actual['storage']), result_storage_sha256=sha(actual['storage']),
        fresh_tensor_storage_version=True, complete_source_and_primary_result_preserved=True,
        complete_generator_preserved=True, result_released=True,
        all_other_original_control_slots_retained=True, host_expected_values_computed=False)




def compare_factory(n,row,source,result,generator,request,reference):
    require(row["index"] in (404,774,775),"one of three exact original typed-ReLU factory controls")
    helper=sys.modules["typedrelu776_complete_factory_native"]
    selected=reference["f64"]if row["index"]==404 else reference["half"]
    return helper.compare(n,row,source,result,generator,request,selected,"typed_relu")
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
                and record["complete_source_and_primary_result_preserved"]is True
                and record["complete_generator_preserved"]is True
                and record["result_released"]is True and record["all_other_original_control_slots_retained"]is True
                and record["host_expected_values_computed"]is False,
                "complete literal mapping and every original owner predicate")
    require(len(factory_records)==3 and [r["original_case_index"]for r in factory_records]==[404,774,775],
            "all three original floating factories replayed in their original order")
    for row,dtype in zip(factory_records,(4,5,6)):
        selected=factory["f64"]if dtype==4 else factory["half"]
        require(row["group"]=="typed_relu" and row["native_dtype"]==dtype and row["actual_status"]==0
                and row["original_expected_status"]==5 and row["reference_sha256"]==selected["report_sha256"]
                and row["original_request_unchanged"]is True
                and row["complete_Tensor_Storage_Version_identity_and_release_checked"]is True
                and row["actual_gradient_absence_and_retain_flag_checked"]is True
                and row["complete_source_primary_result_and_generator_preserved"]is True
                and row["original_refusal_counted_as_pass"]is False,
                "complete actual original F64/F16/BF16 construction and release")
    return dict(original_cases=776,original_control_slots=90,actual_allocation_refusals_required=4,
        unary_cases=4,factory_cases=3,unary_records=unary_records,factory_records=factory_records,
        unary_reference_sha256=unary["report_sha256"],factory_f64_reference_sha256=factory["f64"]["report_sha256"],
        factory_half_reference_sha256=factory["half"]["report_sha256"],
        whole_original776_and_physical_replay_required=True,original_I64_and108_109_refusals_retained=True,
        source_proof=source,original_refusals_all_passed=False,backward_numerical_qualification=False,
        host_expected_values_computed=False,full_pytorch_rewrite_complete=False)
