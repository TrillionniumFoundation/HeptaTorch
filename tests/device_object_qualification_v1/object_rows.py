"""Complete public observation comparison with explicit implementation-origin custody.

Every original request and returned/raised field is compared. Traceback frames
are validated against the entire respective physical source, retained and hashed;
they are not claimed to have identical implementation filenames. The one original
C++ warning-origin suffix is preserved in the reference and explicitly distinguished
from the receiving Python warning origin. No request or exception is discarded.
"""
import ast
import hashlib
import json
from pathlib import Path
import re


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def source_index(sources):
    result = {}
    for path,raw in sources.items():
        functions = {}
        for node in ast.walk(ast.parse(raw,filename=path)):
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
                functions.setdefault(node.name,[]).append((node.lineno,node.end_lineno))
        result[path] = dict(lines=raw.decode("utf-8").splitlines(),
                            functions=functions,source=identity(raw))
    return result


def trace(error, sources):
    text = error["traceback"]
    need(type(text) is str and text.startswith("Traceback (most recent call last):\n"),
         "the complete actual exception traceback is retained")
    suffix = error["python_type"]["qualname"] + (": "+error["message"] if error["message"] else "")+"\n"
    need(text.endswith(suffix),"the complete final traceback exception agrees with all preserved error fields")
    frames = []
    for match in re.finditer(r'^  File "([^"\n]+)", line ([0-9]+), in ([^\n]+)\n',text,re.M):
        path,number,name = match.groups()
        number = int(number)
        need(path in sources,"every traceback frame belongs to an authenticated physical producer source")
        indexed = sources[path]
        lines = indexed["lines"]
        need(1 <= number <= len(lines),"every traceback line is inside the entire original source")
        displayed = text[match.end():].splitlines()[0]
        need(displayed.startswith("    ") and displayed.strip() == lines[number-1].strip(),
             "the full traceback displays the corresponding real source line")
        need(any(first <= number <= last for first,last in indexed["functions"].get(name,())),
             "every actual traceback function/line belongs to the physical complete AST")
        frames.append(dict(path=path,line=number,function=name,source=indexed["source"]))
    need(frames,"a complete actual exception retains at least one physical observer frame")
    return dict(complete_traceback=identity(text.encode("utf-8",errors="surrogatepass")),
                complete_frames=frames,final_exception_fields_retained=True)


def returned(outcome):
    need(outcome["kind"] == "returned" and set(outcome) == {"kind","result"},
         "entire actual return envelope")
    return outcome["result"]


def outcome(left,right,left_sources,right_sources,origin_records,index,where):
    need(left["kind"] == right["kind"],"actual returned/raised branch at "+where)
    if left["kind"] == "returned":
        need(returned(left) == returned(right),"every actual returned public field at "+where)
        return
    need(set(left) == set(right) == {"kind","exception"} and left["kind"] == "raised",
         "complete original exception envelope at "+where)
    a,b = left["exception"],right["exception"]
    need(set(a) == set(b) == {"python_type","message","message_utf8_hex","repr",
                              "args_repr","args","attributes_repr","traceback"},
         "all original exception fields remain present at "+where)
    need({key:value for key,value in a.items() if key != "traceback"} ==
         {key:value for key,value in b.items() if key != "traceback"},
         "every original exception outcome field, without message normalization, at "+where)
    for error in (a,b):
        need(bytes.fromhex(error["message_utf8_hex"]) ==
             error["message"].encode("utf-8",errors="surrogatepass"),
             "full exception message and lossless original bytes at "+where)
    origin_records.append(dict(index=index,where=where,
        actual_reference=trace(a,left_sources),actual_HIA_object=trace(b,right_sources),
        implementation_tracebacks_are_not_claimed_identical=True))


def warning_lines(raw):
    result = set()
    for node in ast.walk(ast.parse(raw)):
        if isinstance(node,ast.Return) and isinstance(node.value,ast.Call):
            function = node.value.func
            if isinstance(function,ast.Attribute) and function.attr == "device" \
               and isinstance(function.value,ast.Name) and function.value.id == "torch":
                result.add(node.lineno)
    need(len(result) == 1,"one whole physical public constructor call site")
    return result


def warnings(left,right,left_path,right_path,left_source,right_source,records,index,where):
    need(type(left) is list and type(right) is list and len(left) == len(right),
         "every actual warning is retained at "+where)
    for a,b in zip(left,right):
        fields = {"category","message","message_utf8_hex","message_repr",
                  "filename","lineno","line","source_repr"}
        need(set(a) == set(b) == fields and a["category"] == b["category"] ==
             dict(module="builtins",name="UserWarning",qualname="UserWarning")
             and a["line"] == b["line"] and a["source_repr"] == b["source_repr"],
             "whole actual warning category and auxiliary fields")
        match = re.fullmatch(r"([\s\S]+) \(Triggered internally at ([^\n]+):([0-9]+)\.\)",a["message"])
        need(match is not None and match.group(2).endswith("/c10/core/Device.cpp")
             and int(match.group(3)) == 40,
             "the original actual warning retains its fixed C10 implementation-origin suffix")
        core = match.group(1)
        need(b["message"] == core and a["message_repr"] == repr(UserWarning(a["message"]))
             and b["message_repr"] == repr(UserWarning(core)),
             "same entire actual warning text with explicitly distinct real implementation origin")
        need(a["filename"] == left_path and b["filename"] == right_path
             and a["lineno"] in warning_lines(left_source)
             and b["lineno"] in warning_lines(right_source),
             "both actual warning sites bind their whole physical producer sources")
        for item in (a,b):
            need(bytes.fromhex(item["message_utf8_hex"]) ==
                 item["message"].encode("utf-8",errors="surrogatepass"),
                 "whole actual warning UTF8 is preserved")
        records.append(dict(index=index,where=where,reference=a,receiving=b,
            complete_reference_warning_retained=True,
            original_CPP_origin_not_fabricated=True,warning_diagnostic_bytes_identical=False))


def compare(raw, actual, bindings_raw, reference_source, capture_source, dispatch_source, bridge_source):
    """All reference rows are supplied by the entire original custody reader."""
    need(type(raw) is bytes and raw.endswith(b"\n") and raw.count(b"\n") == 43688,
         "complete43688 original-order receiving JSONL output")
    rows = [json.loads(line) for line in raw.splitlines()]
    need(len(rows) == len(actual) == 43688,"both complete public populations without a subset")
    left_path,left_raw = reference_source
    right_path,right_raw = capture_source
    left_sources = source_index({left_path:left_raw})
    right_sources = source_index({right_path:right_raw,dispatch_source[0]:dispatch_source[1],
                                  bridge_source[0]:bridge_source[1]})
    origins,warning_origins,bindings = [],[],[]
    operation_counts,snapshot_counts = {},{}
    objects = set()
    for index,(a,b) in enumerate(zip(actual,rows)):
        need(set(a) == set(b) == {"index","request","arguments","outcome","warnings","snapshots"}
             and a["index"] == b["index"] == index
             and a["request"] == b["request"] and a["arguments"] == b["arguments"],
             "every input, original argument type/identity and complete result envelope at "+str(index))
        operation = a["request"]["operation"]
        outcome(a["outcome"],b["outcome"],left_sources,right_sources,origins,index,"primary")
        warnings(a["warnings"],b["warnings"],left_path,right_path,left_raw,right_raw,
                 warning_origins,index,"primary")
        count = operation_counts.setdefault(operation,dict(returned=0,raised=0,warnings=0))
        count[b["outcome"]["kind"]] += 1
        count["warnings"] += len(b["warnings"])
        need(len(a["snapshots"]) == len(b["snapshots"]),"all five actual property snapshots retained")
        for old,new in zip(a["snapshots"],b["snapshots"]):
            need(set(old) == set(new) == {"operation","outcome","warnings"}
                 and old["operation"] == new["operation"],
                 "entire actual property snapshot envelope")
            where = old["operation"]
            outcome(old["outcome"],new["outcome"],left_sources,right_sources,origins,index,where)
            warnings(old["warnings"],new["warnings"],left_path,right_path,left_raw,right_raw,
                     warning_origins,index,where)
            count = snapshot_counts.setdefault(where,dict(returned=0,raised=0,warnings=0))
            count[new["outcome"]["kind"]] += 1
            count["warnings"] += len(new["warnings"])
        if b["outcome"]["kind"] == "returned" and b["outcome"]["result"]["value_kind"] == "device":
            ordinal = b["outcome"]["result"]["object_ref"]
            need(type(ordinal) is int and ordinal == len(objects) and ordinal not in objects,
                 "each actual constructor produces one distinct retained public object")
            objects.add(ordinal)
            bindings.append(dict(request_index=index,object_ref=ordinal))
    need(json.loads(bindings_raw) == bindings and objects == set(range(len(bindings))),
         "complete actual request-to-object identity bindings and no omitted returned object")
    return dict(schema="heptatorch.public-device-object.public-observation-readback.v1",
        status="PASS_ALL43688_PUBLIC_OUTCOMES_WITH_EXPLICIT_ORIGIN_DIFFERENCES",
        primary_requests=43688,actual_device_objects=len(objects),
        successful_device_results=len(bindings),
        actual_snapshot_calls=sum(row["returned"]+row["raised"] for row in snapshot_counts.values()),
        operation_counts=operation_counts,snapshot_counts=snapshot_counts,
        complete_rows=identity(raw),complete_bindings=identity(bindings_raw),
        complete_exception_origins=origins,complete_warning_origins=warning_origins,
        all_original_exception_fields_compared=True,
        exception_messages_compared_without_normalization=True,
        implementation_traceback_origin_separately_validated=True,
        warning_CPP_source_origin_preserved_not_forged=True,
        all43688_rows_compared=True,original1670_frontend_only_rows_not_filtered=True,
        byte_identical_warning_diagnostics_qualified=False,
        full_torch_device_API_qualified=False,public_qualification="HOLD")
