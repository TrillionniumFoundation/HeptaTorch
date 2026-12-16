#!/usr/bin/env python3
"""Pure comparison of full actual public records and every real native bridge call."""
import gzip
import io
import json
from pathlib import Path
import re
import struct


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False) == \
           json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def result_word(bound,keyword_error,mode,primary):
    code = bound >> 32
    need(code in (0,8) and mode in (0,1),"complete admitted finish input")
    if code == 8:
        need(keyword_error in (23<<32,24<<32,25<<32,26<<32),
             "entire pending keyword error cannot disappear")
        return keyword_error
    need(keyword_error == 0,"complete binding has no unused keyword error")
    low = bound & 0xffffffff
    left,right,api = low & 255,(low>>8)&255,(low>>16)&1
    if mode or left == 129 or right == 129:
        return (9<<32)|low
    need(0 <= left < 47 and 0 <= right < 47,"actual complete ordinary native type IDs")
    return primary[(api,left,right)]


def invocation(arguments,api,mode,cases,primary):
    """All staged native operations implied by one exact frozen public invocation."""
    args,kwargs = arguments["args"],arguments["kwargs"]
    names = ("from_","to") if api == 0 else ("type1","type2")
    npos,nkw = len(args),len(kwargs)
    named = {key["value"]:value for key,value in kwargs if key["kind"] == "str"}
    result = []
    def bind(values):
        value = cases.binding_expected(values)
        result.append((2,tuple(values),value))
        return value
    first = bind((api,npos,nkw,130,130,130,130))
    if first >> 32 != 17:
        return result
    left_value = args[0] if npos else named.get(names[0])
    left = 130 if left_value is None else cases.tag(left_value)
    second = bind((api,npos,nkw,left if npos else 130,130,left if not npos else 130,130))
    if second >> 32 != 18:
        return result
    right_value = args[1] if npos == 2 else named.get(names[1])
    right = 130 if right_value is None else cases.tag(right_value)
    bound = bind((api,npos,nkw,left if npos else 130,right if npos == 2 else 130,
                  left if not npos else 130,right if npos < 2 else 130))
    if bound >> 32 not in (0,8):
        return result
    keyword_error = 0
    if bound >> 32 == 8:
        for key,value in kwargs:
            name = key["value"]
            kind = (4 if key["kind"] != "str" else
                    1 if name == names[0] else 2 if name == names[1] else 3)
            keyword_error = cases.keyword_expected(npos,kind)
            result.append((3,(npos,kind),keyword_error))
            if keyword_error:
                break
    result.append((4,(bound,keyword_error,mode),result_word(bound,keyword_error,mode,primary)))
    return result


def trace_plan(reference,cases,primary):
    recipe = reference["recipe"]
    api = 0 if recipe["function"] == "can_cast" else 1
    ordinary = dict(args=[dict(kind="dtype",id=6,name="float32",repr="torch.float32"),
                          dict(kind="dtype",id=4,name="int64",repr="torch.int64")],kwargs=[])
    before = invocation(ordinary,api,0,cases,primary)
    mode = recipe.get("mode")
    enabled = int(mode is not None and mode != "disabled")
    middle = invocation(reference["arguments"],api,enabled,cases,primary)
    if recipe["kind"] == "mode" and mode in ("delegate","nested-delegate-return"):
        middle += invocation(reference["arguments"],api,int(mode == "nested-delegate-return"),cases,primary)
    after = invocation(ordinary,api,0,cases,primary)
    need(len(before) == len(after) == 4,"full ordinary native pre/post calls")
    return before+middle+after


def population(references,primary_rows,cases):
    """Derive the complete call census from all authenticated actual records."""
    need(len(references) == 30186 and len(primary_rows) == 4418,
         "full original records before deriving the native call population")
    primary = {tuple(row["request"]):row["packed"] for row in primary_rows}
    need(len(primary) == 4418,"all independent primary pair outcomes")
    by_symbol,nonstring = [0]*5,[]
    for index,row in enumerate(references):
        need(row["recipe"]["index"] == index,"complete ordered public trace census")
        plan = trace_plan(row,cases,primary)
        for symbol,args,value in plan:
            by_symbol[symbol] += 1
        if any(key["kind"] != "str" for key,value in row["arguments"]["kwargs"]):
            middle = invocation(row["arguments"],
                0 if row["recipe"]["function"] == "can_cast" else 1,0,cases,primary)
            need(len(middle) == 2 and all(item[0] == 2 for item in middle)
                 and middle[-1][2] == 17<<32 and len(plan) == 10,
                 "both actual nonstring-key cases make both required-argument binding calls")
            nonstring.append(dict(index=index,native_calls=len(middle),whole_trace_calls=len(plan)))
    need(by_symbol == [0,0,271570,6,90290] and sum(by_symbol) == 361866
         and len(nonstring) == 2,
         "complete derived per-export call census includes both original nonstring rows")
    return dict(public_rows=len(references),ordinary_before_after_calls=2*len(references),
        actual_native_calls=sum(by_symbol),by_export=dict(zip(cases.SYMBOLS,by_symbol)),
        nonstring_keyword_rows=nonstring,all_original_public_rows_planned=True)


def check_exception(outcome,exception_type,message):
    need(same(outcome,dict(kind="raised",exception=dict(module="builtins",name=exception_type,
         message=message,args=[dict(kind="str",value=message)]))),
         "entire actual exception class, message and args are retained")


def outcome(reference,actual,primary):
    recipe = reference["recipe"]
    wanted,seen = reference["outcome"],actual["outcome"]
    if recipe["kind"] == "mode" and recipe["mode"] == "notimplemented":
        prefix = ("Multiple dispatch failed for 'torch."+recipe["function"]
            +"'; all __torch_function__ handlers returned NotImplemented:\n\n"
            +"  - mode object <public_dtype_observation_cases.actual.<locals>.ObservingMode object at 0x")
        suffix = ">\n\nFor more information, try re-running with TORCH_LOGS=not_implemented"
        pointers = []
        for item in (wanted,seen):
            need(item["kind"] == "raised","actual notimplemented mode raises its complete error")
            message = item["exception"]["message"]
            check_exception(item,"TypeError",message)
            match = re.fullmatch(re.escape(prefix)+r"([0-9a-f]+)"+re.escape(suffix),message)
            need(match is not None and int(match.group(1),16) > 0,
                 "the sole allowed process-specific mode-address field has exact full framing")
            pointers.append(match.group(1))
        return dict(mode_address=dict(reference=pointers[0],candidate=pointers[1]),
                    internal_diagnostic=None)
    if recipe["kind"] == "pair":
        api = 0 if recipe["function"] == "can_cast" else 1
        code = primary[(api,recipe["left_id"],recipe["right_id"])] >> 32
        if code in (6,7):
            side = "a" if code == 6 else "b"
            message = ("ix_"+side+" != -1 INTERNAL ASSERT FAILED at HeptaTorch HIA dtype rules; "
                       "the input has no promotion-table index.")
            check_exception(seen,"RuntimeError",message)
            old = wanted["exception"]["message"]
            check_exception(wanted,"RuntimeError",old)
            need(re.fullmatch(r"ix_"+side+r" != -1 INTERNAL ASSERT FAILED at .+ScalarType\.cpp.+please report a bug to PyTorch\..*",
                 old,flags=re.S) is not None,
                 "original unnormalized wheel internal assertion and exact side remain intact")
            return dict(mode_address=None,internal_diagnostic=dict(index=recipe["index"],native_error=code,
                reference_message=old,candidate_message=message,
                wheel_build_pathname_not_invented=True,exception_type_and_assertion_side_preserved=True))
    need(same(seen,wanted),"complete actual public value or literal exception differs from frozen Torch")
    return dict(mode_address=None,internal_diagnostic=None)


def bridge(directory,library,inspection,references,primary_rows,cases,loader,capture,inputs,call_adapter,
           object_adapter,object_words,traces):
    directory = Path(directory).resolve(strict=True)
    library = Path(library).resolve(strict=True)
    report = inputs.json(directory / "report.json")
    adapter_path = Path(call_adapter["path"]).resolve(strict=True)
    need(call_adapter == dict(path=str(adapter_path),**cases.identity(inputs.read(adapter_path))),
         "entire independently compiled host adapter binary")
    object_path = Path(object_adapter["path"]).resolve(strict=True)
    need(object_adapter == dict(path=str(object_path),**cases.identity(inputs.read(object_path))),
         "entire independently compiled documented object adapter binary")
    source,proof = capture.derive()
    receiving = capture.load(capture.BRIDGE,"dtype_object_pure_argument_engine_check",
        inputs.read(capture.BRIDGE,capture.BRIDGE_PIN))
    _,engine_proof = receiving.engine()
    need(report["schema"] == "heptatorch.public-dtype-object.arguments-observation.v1"
         and report["status"] == "OBSERVED_COMPLETE30186_PUBLIC_DTYPE_BRIDGE_CALLS_WITH_NATIVE_TRACE"
         and report["actual_Torch_executed"] is False and report["actual_native_executed"] is True
         and report["explicit_Python_thin_bridge_used"] is True and report["pure_HIA_CPython_frontend"] is False
         and report["completed"] == 30186 and report["ordinary_before_after_calls"] == 60372
         and report["expected_values_loaded_by_candidate"] is False
         and report["public_API_qualified"] is False and report["production_registry_changed"] is False
         and report["all_complete_source_inputs_unchanged"] is True
         and report["host_assisted_C_API_infrastructure"] is True
         and report["call_adapter_source"] == capture.CALL_ADAPTER_SOURCE_PIN
         and report["call_adapter_binary"] == call_adapter
         and report["object_adapter_binary"] == object_adapter
         and report["object_adapter_source"] == capture.OBJECT_ADAPTER_SOURCE_PIN
         and report["argument_engine_source"] == engine_proof
         and report["native_loader_counter_scope"] == "five original argument exports plus property and metadata"
         and same(report["source_inverse"],proof) and report["bridge_source"] == capture.BRIDGE_PIN,
         "entire actual observation report retains its explicit host/native scope")
    need(report["library"] == str(library) and report["native_full_library"] == cases.identity(inputs.read(library))
         and report["complete_actual_rows"] == str(directory / "rows.jsonl.gz")
         and report["native_trace"] == str(directory / "native-calls.raw"),
         "exact source-bound native image and original complete observation locations")
    need(type(report["pid"]) is int and report["pid"] > 0
         and type(report["started_ns"]) is type(report["finished_ns"]) is int
         and report["finished_ns"] >= report["started_ns"]
         and report["argv"] == [str(capture.Path(capture.__file__).resolve()),"--library",str(library),
             "--sha256",report["native_full_library"]["sha256"],
             "--call-adapter",str(adapter_path),"--call-adapter-sha256",call_adapter["sha256"],
             "--object-adapter",str(object_path),"--object-adapter-sha256",object_adapter["sha256"],
             "--output",str(directory)],
         "full actual isolated bridge process identity, argv and ordered lifetime")
    for path,fact in report["inputs"].items():
        inputs.read(path,fact)
    need(set(report["inputs"]) == {str(Path(capture.__file__).resolve()),str(capture.REFERENCE.resolve()),
        str(capture.BRIDGE.resolve()),str(capture.CALL_ADAPTER_SOURCE.resolve()),
        str(adapter_path),str(library),report["Python_executable"],str(object_path),
        str(capture.OBJECT_ADAPTER_SOURCE.resolve()),*(str(path.resolve()) for path in capture.ENGINE_SOURCES)},
         "candidate input census contains all12 exact source/image/interpreter inputs and no oracle")
    need(report["call_adapter_load"] == dict(**call_adapter,API_version=1,
        calling_convention="METH_VARARGS|METH_KEYWORDS",documented_CPython_Limited_API=True,
        host_assisted_C_API_infrastructure=True,raw_call_objects_forwarded_positionally=True,
        native_dtype_decisions_in_adapter=False,pure_HIA_CPython_frontend_qualified=False),
        "complete ordinary extension load receipt retains its exact host-only scope")
    need(report["object_adapter_load"] == dict(**object_adapter,documented_CPython_Limited_API=True,
        host_assisted_C_API_object_transport=True,native_dtype_values_and_names_in_HIA=True,
        pure_HIA_CPython_frontend_qualified=False),
        "complete host object transport load remains distinct from HIA semantic execution")
    labels = [name+":"+label for name in ("can_cast","promote_types")
        for label in ("raw-nonstring-objects","empty-call-objects","exception-identity")]
    need(report["call_adapter_controls"] == dict(controls=labels,native_dtype_calls=0,
        host_assisted_C_API_infrastructure=True,pure_HIA_CPython_frontend_qualified=False),
        "all six actual host transport controls retain their separate non-HIA denominator")
    raw_rows = inputs.read(directory / "rows.jsonl.gz")
    raw_trace = inputs.read(directory / "native-calls.raw")
    need(report["rows"] == cases.identity(raw_rows) and report["trace"] == cases.identity(raw_trace),
         "all complete compressed observations and every native raw call retained")
    need(len(references) == 30186 and len(primary_rows) == 4418,
         "entire authenticated original public and primary reference populations")
    primary = {tuple(row["request"]):row["packed"] for row in primary_rows}
    need(len(primary) == 4418,"unique original actual dtype pair outcomes")
    expected_population = population(references,primary_rows,cases)
    original,_ = cases.originals()
    recipes = original.recipes()
    need([row["recipe"] for row in references] == recipes,
         "every original actual public recipe remains in exact source order")
    census = report["dtype_singletons"]
    need(census == dict(objects=47,names=sorted(name for name,number in original.names()),aliases=10,
        complete_dtype_property_method_API_qualified=False),"exact public singleton surface and honest property scope")
    cursor,index,by_symbol = 0,0,[0]*5
    mode_rows,internal_rows = [],[]
    kinds = {}
    with gzip.GzipFile(fileobj=io.BytesIO(raw_rows),mode="rb") as stream:
        for line in stream:
            need(line.endswith(b"\n") and line.strip() and index < 30186,
                 "complete ordered nonempty actual public observation line")
            actual = json.loads(line)
            reference = references[index]
            need(set(actual) == set(reference)|{"native_trace_extent"}
                 and actual["actual_torch_executed"] is False and actual["native_executed"] is True
                 and reference["actual_torch_executed"] is True and reference["native_executed"] is False,
                 "whole actual native and original Torch record fields remain distinctly attributed")
            for field in ("recipe","arguments","dispatch_events","plain_before","plain_after"):
                need(same(actual[field],reference[field]),
                     "whole public observation field differs: "+str(index)+"/"+field)
            need(same(actual["plain_before"],actual["plain_after"]),
                 "entire actual ordinary public result restored after callbacks and errors")
            original.validate_outcome(actual["outcome"])
            result = outcome(reference,actual,primary)
            if result["mode_address"] is not None:
                mode_rows.append(dict(index=index,**result["mode_address"]))
            if result["internal_diagnostic"] is not None:
                internal_rows.append(result["internal_diagnostic"])
            plan = trace_plan(reference,cases,primary)
            extent = actual["native_trace_extent"]
            need(set(extent) == {"first","after"}
                 and type(extent["first"]) is type(extent["after"]) is int
                 and extent == dict(first=cursor,after=cursor+len(plan)),
                 "every actual public row owns exactly its full expected native operation interval")
            for symbol,args,value in plan:
                need((cursor+1)*88 <= len(raw_trace),"complete eleven-word native trace extent")
                real = struct.unpack_from("<11Q",raw_trace,cursor*88)
                wanted = (index,cursor,symbol,*args,*([0]*(7-len(args))),value)
                need(real == wanted,"actual native argument/status/value differs at "+str(index)+"/"+str(cursor))
                by_symbol[symbol] += 1
                cursor += 1
            kind = actual["recipe"]["kind"]
            kinds[kind] = kinds.get(kind,0)+1
            index += 1
    need(index == 30186 and cursor == 361866 and len(raw_trace) == cursor*88
         and by_symbol == [0,0,271570,6,90290]
         and cursor == expected_population["actual_native_calls"]
         and dict(zip(cases.SYMBOLS,by_symbol)) == expected_population["by_export"]
         and kinds == original.counts(recipes)
         and len(mode_rows) == 8 and len(internal_rows) > 0,
         "complete actual public/native populations, all plain endpoints and every process-specific exception")
    close = report["native_close"]
    object_trace = traces.read(directory,library,inputs,object_words,arguments=True,
        native_calls=361866,by_export=dict(zip(cases.SYMBOLS,by_symbol)))
    need(close == object_trace["native_close"]
         and report["object_trace"] == object_trace["complete_raw"]
         and report["native_close_receipt"] == cases.identity(inputs.read(directory / "native-close.json")),
         "every separate metadata word and complete seven-symbol native lifetime is independently read")
    mappings = loader.verify_bridge(directory,library,inspection,report,inputs)
    need(capture.derive() == (source,proof),"entire original source receiving inverse unchanged")
    return dict(schema="heptatorch.public-dtype-object.arguments-readback.v1",
        status="PASS_COMPLETE30186_NATIVE_ARGUMENT_BRIDGE_AND_FULL_RAW_TRACE",
        actual_public_cases=30186,ordinary_before_after_calls=60372,actual_native_calls=361866,
        by_export=close["by_export"],groups=kinds,full_reference_rows_preserved=True,
        complete_trace_population=expected_population,host_assisted_C_API_infrastructure=True,
        call_adapter_binary=call_adapter,actual_host_adapter_controls=len(labels),
        object_adapter_binary=object_adapter,complete_object_native_trace=object_trace,
        argument_engine_complete_source_identity=engine_proof,
        native_loader_counter_scope="five original argument exports plus property and metadata",
        full_native_rows_preserved=True,full_native_trace_preserved=True,
        all_parse_callback_order_and_value_fields_equal=True,
        all_mode_repr_addresses_explicitly_bound=mode_rows,
        exact_internal_diagnostic_differences=internal_rows,
        wheel_internal_assert_build_pathname_reproduced=False,
        exact_exception_text_across_all_cases=False,explicit_Python_thin_bridge_used=True,
        pure_HIA_CPython_frontend_qualified=False,complete_dtype_property_API_qualified=False,
        public_API_total_qualified=False,production_registry_changed=False,
        source_inverse=proof,actual_loader=mappings,observed_report=report)
