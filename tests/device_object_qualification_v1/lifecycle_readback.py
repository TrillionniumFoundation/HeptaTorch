"""Pure full-trace readback of the two real device context operational controls.

All ordinary value words come from the authenticated complete actual reference.
The sole invalid-descriptor callback and six host callback failures are explicit
ABI/ownership controls, not additional Torch observations. Pickle bytes are
parsed as data and never executed by this reader.
"""
import hashlib
import io
import json
from pathlib import Path
import pickletools
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
U64 = (1 << 64)-1
LABELS = (
    "first-construct-cpu","activate-second","second-construct-cuda1","old-first-after-switch",
    "unbound-first-getter","second-getter","cross-context-equality",
    "reduce-first","copy-first","deepcopy-first",
    *(("pickle-first-protocol-"+str(index)) for index in range(6)),
    "second-construct-negative-wrapped","negative-reduce","negative-copy-preserves-error",
    *(("negative-pickle-preserves-error-"+str(index)) for index in range(6)),
    "nested-context-state","context-exception-unwind","six-partial-context-failures",
    *(("constructor-control-"+mode) for mode in ("raise","noninteger","invalid-descriptor","reentrant")),
    "bound-first-owner-survives","surviving-first-bound-reducer","drop-last-first-owner",
    "second-usable-after-first-close","deactivate-second","drop-last-second-owner",
    "bare-type-without-active-owner",
)


def need(ok,reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def arguments(directory,first,second,library_sha,adapter):
    return [str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B",str(HERE / "lifecycle.py"),
        "--first",str(first),"--second",str(second),"--library-sha256",library_sha,
        "--object-adapter",adapter["path"],"--object-adapter-sha256",adapter["sha256"],
        "--output",str(Path(directory) / "observed")]


def unpack(item,observed,owners):
    kind = item["kind"]
    if kind == "device":
        need(set(item) == {"kind","owner","descriptor","type","index","hash","str","repr"}
             and item["owner"] in owners and item["descriptor"] in observed.values,
             "complete actual device result and exact live owner label")
        value = observed.values[item["descriptor"]]
        props,texts = value["properties"],value["texts"]
        signed = props[1] if props[1] < (1 << 63) else props[1]-(1 << 64)
        need(item["type"] == texts[2].decode("ascii")
             and item["index"] == (signed if props[2] else None)
             and item["hash"] == props[3] and item["str"] == texts[0].decode("ascii")
             and item["repr"] == texts[1].decode("ascii"),
             "every packed real operational device result equals independent actual properties")
        return item
    if kind == "static-device-type":
        need(item == dict(kind=kind,repr="<class 'torch.device'>",owns_backend=False),
             "the bare shared static type has no owned backend")
        return item
    if kind == "context":
        need(set(item) == {"kind","owner"} and item["owner"] in owners,
             "actual adapter activation returns the prior exact context")
        return item
    if kind in ("tuple","list"):
        need(set(item) == {"kind","items"},"entire returned ordinary sequence")
        values = [unpack(value,observed,owners) for value in item["items"]]
        return tuple(values) if kind == "tuple" else values
    if kind == "dict":
        need(set(item) == {"kind","items"} and
             len({key for key,value in item["items"]}) == len(item["items"]),
             "entire unique ordinary dictionary result")
        return {key:unpack(value,observed,owners) for key,value in item["items"]}
    if kind == "bytes":
        need(set(item) == {"kind","hex"},"complete actual pickle bytes")
        return bytes.fromhex(item["hex"])
    types = {"NoneType":type(None),"bool":bool,"int":int,"str":str}
    need(kind in types and set(item) == {"kind","value"} and type(item["value"]) is types[kind],
         "whole primitive actual control result")
    return item["value"]


def pickle_data(raw,protocol):
    need(type(raw) is bytes and raw,"whole real pickle output retained")
    stream = io.BytesIO(raw)
    operations = list(pickletools.genops(stream))
    need(operations and operations[-1][0].name == "STOP" and stream.tell() == len(raw),
         "all actual pickle bytes parsed as data through exact EOF")
    need(all(item[0].name not in ("PERSID","BINPERSID","EXT1","EXT2","EXT4",
                                  "NEXT_BUFFER","READONLY_BUFFER") for item in operations),
         "ordinary device reduction has no external storage/persistent object")
    globals_seen = [argument for operation,argument,position in operations if operation.name == "GLOBAL"]
    need(all(name == "torch device" for name in globals_seen),
         "every actual pickle global names only the public device constructor")
    if protocol >= 2:
        need(operations[0][0].name == "PROTO" and operations[0][1] == protocol,
             "exact requested actual pickle protocol")
    else:
        need(operations[0][0].name != "PROTO","original old-protocol encoding remains actual")
    need(globals_seen or any(operation.name == "STACK_GLOBAL" for operation,argument,position in operations),
         "the complete actual pickle records its public reconstruction callable")
    return dict(whole_pickle=identity(raw),protocol=protocol,opcodes=len(operations),
                pickle_executed_by_reader=False)


def value_trace(raw,events,rows,name,observed,protocol):
    need(len(raw) % 56 == 0,"whole exact uint64 callback words")
    cursor,event_cursor,chain = 0,0,None
    pending_text = []
    counts = [0]*8
    comparison = {}
    explicit = {}
    for row in observed.rows:
        request = row["request"]
        if request["operation"] in protocol.COMPARISONS and \
           all(item["kind"] == "device_ref" for item in request["args"]):
            left,right = [observed.returned[item["value"]] for item in request["args"]]
            expected = int(row["outcome"]["result"]["value"]) if row["outcome"]["kind"] == "returned" else 14 << 32
            key = (left,right,protocol.COMPARISONS[request["operation"]])
            need(key not in comparison or comparison[key] == expected,"complete actual comparison repeats agree")
            comparison[key] = expected
        selected = protocol.shape(request)
        if selected is None or selected["first"]:
            continue
        argument = selected["argument"]
        raw_input = observed.string_bytes(argument,row)
        if raw_input is None or raw_input not in observed.parse:
            continue
        base = observed.parse[raw_input]
        if base >> 32:
            continue
        if observed.values[base]["properties"][2]:
            key,expected = (base,0,0),6 << 32
        else:
            item = selected["index"]
            present = item["kind"] != "none"
            number = protocol.decimal(item["value"]) if present else 0
            if not -(1 << 63) <= number < (1 << 63):
                continue
            key = (base,number & U64,int(present))
            if row["outcome"]["kind"] == "returned":
                expected = observed.returned[row["index"]]
            else:
                need(protocol.message(row,"RuntimeError") == b"Device index must not be negative",
                     "the independent complete actual negative-index exception")
                expected = 7 << 32
        need(key not in explicit or explicit[key] == expected,"entire actual explicit-index observations agree")
        explicit[key] = expected
    def consume(index,label):
        nonlocal cursor,chain,pending_text
        need((cursor+1)*56 <= len(raw),"complete real control trace has no early EOF")
        case,position,selector,a,b,c,value = struct.unpack_from("<7Q",raw,cursor*56)
        need(position == cursor and case == index and 0 <= selector < 8,
             "whole control request/position/export identity")
        if pending_text:
            wanted = pending_text.pop(0)
            need((selector,a,b,c,value) == wanted,"all actual text bytes in order through their full length")
        elif selector == 0:
            if chain is None:
                need(a == 0,"actual parser begins with its declared initial state")
                chain = (bytearray(),value)
            else:
                need(a == chain[1],"actual parser forwards its complete previous opaque word")
                chain = (chain[0],value)
            need(b < 256 and c == 0,"one exact complete parser byte")
            chain[0].append(b)
        elif selector == 1:
            raw_input = bytes(chain[0]) if chain is not None else b""
            need(a == (chain[1] if chain is not None else 0) and b == c == 0
                 and raw_input in observed.parse and value == observed.parse[raw_input],
                 "full opaque chain final equals its independent actual parser observation")
            chain = None
        else:
            need(chain is None,"no ordinary control skips a pending parser final")
            if selector == 2:
                need(a in observed.by_name.values() and c in (0,2),
                     "these controls only use independently observed raw/absent constructors")
                expected = observed.raw_index[(a,b & 255)] if c == 0 else observed.raw_index[(a,255)]
                need(value == expected,"complete actual C10 descriptor constructor result")
            elif selector == 3:
                need((a,b,c) in explicit and value == explicit[(a,b,c)],
                     "whole actual public explicit-index result or exception")
            elif selector == 4:
                if label == "constructor-control-invalid-descriptor" and a == U64:
                    need(b == c == 0 and value == 10 << 32,
                         "explicit invalid-descriptor ABI control is separately declared")
                else:
                    need(a in observed.values and b in observed.values[a]["properties"] and c == 0
                         and value == observed.values[a]["properties"][b],
                         "every real ordinary property word equals its actual independent observation")
                    if b in (5,6,7):
                        style = {5:0,6:1,7:2}[b]
                        text = observed.values[a]["texts"][style]
                        pending_text = [(5,a,style,offset,byte) for offset,byte in enumerate(text)]
            elif selector == 5:
                raise ValueError("an actual text byte lacks its complete length transaction")
            elif selector == 6:
                need((a,b,c) in comparison and value == comparison[(a,b,c)],
                     "complete independently observed real device comparison")
            elif selector == 7:
                expected = len(observed.registered) if a == 0 else observed.registered[b] \
                           if a == 1 and b < len(observed.registered) else None
                need(c == 0 and expected is not None and value == expected,
                     "actual registration metadata agrees with the whole observed source order")
            else:
                raise ValueError("undeclared ordinary callback")
        counts[selector] += 1
        cursor += 1
    consume(U64,"initial-context")
    for index,row in enumerate(rows):
        need(row["before"][name] == [cursor,event_cursor],"whole original control start cursors")
        target,after_events = row["after"][name]
        need(type(target) is int and target >= cursor,"actual nondecreasing complete control extent")
        while cursor < target:
            consume(index,row["label"])
        expected_events = []
        if row["label"] == "nested-context-state":
            expected_events = [("context-enter",1 if name == "first" else 2),
                               ("context-exit",0 if name == "first" else 1)]
        elif row["label"] == "context-exception-unwind" and name == "first":
            expected_events = [("context-enter",1),("context-exit",0)]
        for kind,depth in expected_events:
            fields = dict(depth=depth)
            if kind == "context-exit":
                fields.update(popped_owner_is_receiver=True,popped_instance_is_receiver=True)
            need(event_cursor < len(events) and events[event_cursor] ==
                 dict(index=event_cursor,case=index,kind=kind,fields=fields),
                 "every actual push/pop/unwind event preserves its complete real owner")
            event_cursor += 1
        need(event_cursor == after_events and chain is None and not pending_text,
             "every full operational control consumes its complete parser/text/event transaction")
    need(cursor*56 == len(raw) and event_cursor == len(events),
         "both entire control traces reach exact EOF")
    return dict(raw=identity(raw),actual_native_calls=cursor,actual_state_events=event_cursor,
        by_selector=counts,all_actual_words_compared=True,
        opaque_parser_intermediates_not_modeled=True,
        all_text_transactions_complete=True,invalid_descriptor_raw_ABI_controls_separate=True)


def read(directory,record,first,second,inspections,adapter,actual,inputs,builder,shared_reader,upstream,modules):
    directory = Path(directory).resolve(strict=True)
    first,second = Path(first).resolve(strict=True),Path(second).resolve(strict=True)
    output = directory / "observed"
    library = identity(inputs.read(first))
    need(inputs.read(second) == inputs.read(first) and first.stat().st_ino != second.stat().st_ino,
         "both actual cold HIA libraries are distinct complete same-byte files")
    argv = arguments(directory,first,second,library["sha256"],adapter)
    need(record["argv"] == argv and record["directory"] == str(directory),
         "whole operational producer command and fresh output binding")
    stdout = shared_reader.owned(directory,record["receipt"],inputs,builder,argv,directory.parent,180,upstream)
    report = inputs.json(output / "operational-report.json")
    need(report["schema"] == "heptatorch.public-device-object.operational-controls.v1"
         and report["status"] == "PASS_REAL_TWO_CONTEXT_LIFETIMES_AND_ALL_OPERATIONAL_CONTROLS"
         and report["actual_contexts"] == 2 and report["actual_control_operations"] == len(LABELS) == 39
         and report["complete_partial_context_failures"] == 6 and report["complete_constructor_controls"] == 4,
         "complete actual context and partial-construction operational controls")
    need(report["process"] == dict(pid=record["receipt"]["qualification_pid"],ppid=report["process"]["ppid"],
         argv=argv,executable=argv[0],cwd=str(directory.parent),
         environment=dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",TZ="UTC")),
         "actual whole operational child process and original Owner PID")
    for key,path in (("producer_source",HERE / "lifecycle.py"),
                     ("bridge_source",ROOT / "tools/public_device_object_v1/bridge.py"),
                     ("dispatch_source",ROOT / "tools/public_device_object_v1/dispatch.py")):
        need(report[key] == identity(inputs.read(path)),"whole current operational source: "+key)
    need(report["libraries"] == [dict(path=str(path),**identity(inputs.read(path))) for path in (first,second)]
         and report["adapter"] == adapter,"both actual cold images and the exact C-API transport")
    for path,expected in report["all_inputs"].items():
        inputs.read(path,expected)
    files = {path.relative_to(output).as_posix() for path in output.rglob("*") if path.is_file()}
    expected = {"operations.jsonl"} | {name+"-native/"+file for name in ("first","second")
        for file in ("device-calls.raw","state-events.jsonl","native-close.json",
                     "maps-before.txt","maps-loaded.txt","maps-after.txt")}
    need(files == expected | {"operational-report.json"} and set(report["retained_outputs"]) == expected,
         "all actual operational output files, without an omitted subset")
    for path in sorted(expected):
        need(report["retained_outputs"][path] == identity(inputs.read(output / path)),
             "every actual operational artifact retained in full")
    raw = inputs.read(output / "operations.jsonl")
    need(raw.endswith(b"\n") and raw.count(b"\n") == 39,"every operational JSON row through full EOF")
    rows = [json.loads(line) for line in raw.splitlines()]
    need([row["label"] for row in rows] == list(LABELS)
         and [row["index"] for row in rows] == list(range(39)),
         "complete fixed operational population and order")
    names,registered,_ = modules["metadata"].registration(actual)
    observed = modules["protocol"].Actual(actual,names,registered)
    owner_values = {}
    outcomes = {}
    for index,row in enumerate(rows):
        need(set(row) == {"index","label","before","after","outcome"}
             and set(row["before"]) == set(row["after"]) == {"first","second"},
             "every complete operational result envelope")
        label,outcome = row["label"],row["outcome"]
        if outcome["kind"] == "returned":
            need(set(outcome) == {"kind","result"},"whole actual operational return")
            outcomes[label] = unpack(outcome["result"],observed,("first","second"))
        else:
            need(set(outcome) == {"kind","exception"} and outcome["kind"] == "raised"
                 and (label == "negative-copy-preserves-error" or
                      label.startswith("negative-pickle-preserves-error-") or
                      label == "bare-type-without-active-owner"),
                 "only explicitly declared actual controls may fail")
            error = outcome["exception"]
            wanted = "no active HIA device context" if label == "bare-type-without-active-owner" else \
                     "Device index must not be negative"
            need(error["type"] == dict(module="builtins",name="RuntimeError",qualname="RuntimeError")
                 and error["message"] == wanted and error["message_utf8_hex"] == wanted.encode().hex()
                 and error["repr"] == repr(RuntimeError(wanted)) and error["args_repr"] == repr((wanted,))
                 and error["attributes_repr"] == "{}" and error["traceback"],
                 "full original negative outcome and complete retained traceback")
    for label,owner in (("first-construct-cpu","first"),("old-first-after-switch","first"),
                        ("second-construct-cuda1","second"),("copy-first","second"),("deepcopy-first","second"),
                        ("second-construct-negative-wrapped","second"),("second-usable-after-first-close","second")):
        need(outcomes[label]["kind"] == "device" and outcomes[label]["owner"] == owner,
             "real per-instance original context retained for "+label)
    first_value = outcomes["first-construct-cpu"]
    second_value = outcomes["second-construct-cuda1"]
    need(first_value["type"] == "cpu" and first_value["index"] is None
         and second_value["type"] == "cuda" and second_value["index"] == 1
         and outcomes["old-first-after-switch"] == first_value
         and outcomes["unbound-first-getter"] == first_value["type"]
         and outcomes["second-getter"] == second_value["index"]
         and outcomes["cross-context-equality"] is False,
         "actual original-owner values remain unchanged after the context switch")
    need(outcomes["activate-second"] == dict(kind="context",owner="first")
         and outcomes["deactivate-second"] == dict(kind="context",owner="second"),
         "both real activation calls return the exact prior owner")
    static_type = dict(kind="static-device-type",repr="<class 'torch.device'>",owns_backend=False)
    need(outcomes["reduce-first"] == outcomes["surviving-first-bound-reducer"] ==
         (static_type,("cpu",)) and outcomes["negative-reduce"] == (static_type,("cuda",-128)),
         "whole actual source-defined reduction callable and signed argument tuple")
    pickles = []
    for protocol in range(6):
        value = outcomes["pickle-first-protocol-"+str(protocol)]
        need(set(value) == {"protocol","pickle","value"} and value["protocol"] == protocol
             and value["value"] == dict(first_value,owner="second"),
             "actual pickle reconstructs the same independently observed value in the active second context")
        pickles.append(pickle_data(value["pickle"],protocol))
    need(outcomes["nested-context-state"] is outcomes["context-exception-unwind"] is True,
         "actual nested context and exception-unwind state controls")
    partial = outcomes["six-partial-context-failures"]
    modes = ("raise","noninteger","negative","zero","too-many","status")
    expected_errors = {
        "raise":("RuntimeError","original device context construction failure raise"),
        "noninteger":("RuntimeError","native HIA result is not an exact integer"),
        "negative":("OverflowError","can't convert negative int to unsigned"),
        "zero":("RuntimeError","invalid complete HIA registration count"),
        "too-many":("RuntimeError","invalid complete HIA registration count"),
        "status":("RuntimeError","unexpected HIA device value status"),
    }
    need([item["mode"] for item in partial] == list(modes),"all six actual partial failure modes")
    for item in partial:
        name,message = expected_errors[item["mode"]]
        error = item["exception"]
        need(item["actual_callbacks"] == [[7,0,0,0]]
             and item["partial_backend_released"] is True and len(item["collections"]) == 3
             and all(type(count) is int and count >= 0 for count in item["collections"])
             and error["type"] == dict(module="builtins",name=name,qualname=name)
             and error["message"] == message and error["message_utf8_hex"] == message.encode().hex()
             and error["traceback"]
             and item["original_exception_identity_preserved"] ==
                 (True if item["mode"] == "raise" else None),
             "entire actual partial callback failure, exact exception identity and released owner")
    for mode in ("raise","noninteger","invalid-descriptor","reentrant"):
        item = outcomes["constructor-control-"+mode]
        need(item["mode"] == mode and item["temporary_context_released"] is True
             and len(item["collections"]) == 3,"every complete constructor control releases its temporary owner")
        if mode == "reentrant":
            need(item["successful_reentrant_owner_preserved"] is True,
                 "actual reentrant construction retains its pre-callback context")
        else:
            error = item["exception"]
            expected_message = {"raise":"original actual constructor callback failure",
                "noninteger":"device constructor returned noninteger descriptor",
                "invalid-descriptor":"unexpected HIA device value status"}[mode]
            need(error["type"] == dict(module="builtins",name="RuntimeError",qualname="RuntimeError")
                 and error["message"] == expected_message and error["traceback"]
                 and item["original_exception_preserved"] == (True if mode == "raise" else None),
                 "all original constructor failure outcomes and identity are retained")
    need(outcomes["bound-first-owner-survives"]["alive"] is True
         and outcomes["drop-last-first-owner"]["released"] is True
         and outcomes["drop-last-second-owner"]["released"] is True
         and outcomes["second-usable-after-first-close"] == second_value,
         "ordinary bound/instance ownership determines the actual independent native close order")
    traces = {}
    for name,library_path,inspection in zip(("first","second"),(first,second),inspections):
        folder = output / (name+"-native")
        event_raw = inputs.read(folder / "state-events.jsonl")
        need(not event_raw or event_raw.endswith(b"\n"),"whole actual event journal")
        events = [json.loads(line) for line in event_raw.splitlines()]
        proof = value_trace(inputs.read(folder / "device-calls.raw"),events,rows,name,observed,modules["protocol"])
        close = inputs.json(folder / "native-close.json")
        need(close["schema"] == "heptatorch.public-device-object.native-lifetime.v1"
             and close["status"] == "CLOSED_COMPLETE_REAL_NATIVE_DEVICE_HANDLE"
             and close["library"] == str(library_path) and close["library_identity"] == library
             and close["actual_native_calls"] == proof["actual_native_calls"]
             and close["actual_state_events"] == proof["actual_state_events"]
             and close["by_export"] == dict(zip([item["name"] for item in inspection["exports"]],
                                               [0]*8+proof["by_selector"]))
             and close["actual_dlopen_calls"] == close["actual_dlclose_calls"] == 1
             and close["actual_dlsym_export_calls"] == 16
             and report["complete_final_cursors"][name] ==
                 [proof["actual_native_calls"],proof["actual_state_events"]],
             "all real final native counts and each exact actual close")
        need(close["directory"] == str(folder)
             and close["trace"] == str(folder / "device-calls.raw")
             and close["state_events"] == str(folder / "state-events.jsonl")
             and close["complete_maps"] == {label:identity(inputs.read(folder / ("maps-"+label+".txt")))
                                            for label in ("before","loaded","after")}
             and close["actual_accelerator_backends_installed"] == 0
             and close["tensor_factory_context_dispatch_qualified"] is False
             and close["private_backend_rename_qualified"] is False
             and close["adapter_shared_object_lifetime_is_separate"] is True,
             "all original full native lifetime paths, map identities and limited operational scope")
        mapping = modules["loader"].verify_bridge(folder,library_path,inspection,close,inputs)
        traces[name] = dict(complete_trace=proof,complete_close=close,complete_mapping=mapping,
                           complete_events=identity(event_raw))
    for key in ("no_backend_owner_in_static_type_or_unbound_descriptor",
                "per_instance_and_bound_method_original_owner_retained",
                "creating_second_context_does_not_activate_it","cross_context_switches_preserve_old_objects",
                "ordinary_GC_releases_both_backends","actual_context_push_pop_and_exception_unwind",
                "additional_controls_are_receiver_operational_contracts"):
        need(report[key] is True,"complete explicit ownership/control scope: "+key)
    for key in ("explicit_close_used_on_success","actual_independent_Torch_surface_reference_collected",
                "original43688_reference_population_replaced","tensor_factory_context_dispatch_qualified",
                "accelerator_execution_qualified","private_backend_rename_qualified",
                "full_torch_device_API_qualified"):
        need(report[key] is False,"unclaimed larger frontend surface: "+key)
    need(report["actual_pickle_protocols"] == report["actual_negative_pickle_protocols"] == list(range(6))
         and report["public_qualification"] == "HOLD",
         "actual complete operational pickle domain without an unobserved full API claim")
    summary = dict(status=report["status"],actual_contexts=2,actual_control_operations=39,
                   complete_partial_context_failures=6)
    need(stdout == (canonical(summary)+"\n").encode("ascii"),"entire operational child stdout")
    return dict(schema="heptatorch.public-device-object.operational-readback.v1",
        status="PASS_COMPLETE_REAL_CONTEXT_OWNERSHIP_CONTROLS_AND_ALL_CALLBACK_WORDS",
        complete_actual_report=report,complete_operations=rows,complete_operation_file=identity(raw),
        complete_native_traces=traces,complete_pickle_data=pickles,
        complete_original_process_receipt=record["receipt"],complete_stdout=identity(stdout),
        actual_Torch_surface_observations_added=0,operational_controls_are_separate=True,
        native_executed_by_reader=False,pickle_executed_by_reader=False,
        full_torch_device_API_qualified=False,public_qualification="HOLD")
