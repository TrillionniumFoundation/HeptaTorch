"""Pure replay of every actual device-object callback and every original request.

Expected values come from all three authenticated actual-reference streams.
Parser intermediate words are opaque: only the actual dependency chain and its
actual-reference final result are checked. This reader never imports a candidate
bridge, dispatcher, native library, HIA source or source-result model.
"""
import hashlib
import json
import struct

U64 = (1 << 64) - 1
COMPARISONS = dict(eq=0, ne=1, lt=2, le=3, gt=4, ge=5)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def decimal(value):
    need(type(value) is str and str(int(value)) == value, "complete canonical decimal data")
    return int(value)


def message(row, kind):
    outcome = row["outcome"]
    need(outcome["kind"] == "raised", "entire independent actual exception outcome")
    error = outcome["exception"]
    need(error["python_type"] == dict(module="builtins", name=kind, qualname=kind)
         and bytes.fromhex(error["message_utf8_hex"]) ==
             error["message"].encode("utf-8", errors="surrogatepass"),
         "complete actual exception type and original bytes")
    return bytes.fromhex(error["message_utf8_hex"])


def descriptor(kind, index):
    need(type(kind) is int and 0 <= kind < 21
         and type(index) is int and -128 <= index <= 127,
         "actual C10 DeviceType and signed DeviceIndex domains")
    return (kind << 16) | (index & 255)


def shape(request):
    """Classify declared argument shapes before consulting any actual result."""
    args, pairs = request["args"], request["kwargs"]
    if request["operation"] != "construct":
        return None
    if any(key["kind"] not in ("str", "str_subclass") for key,value in pairs):
        return None
    kwargs = {key["value"]:value for key,value in pairs}
    if len(kwargs) != len(pairs):
        raise ValueError("frozen recipes unexpectedly contain duplicate keyword names")
    device_kinds = {"str", "str_subclass", "bytes", "int", "int_subclass", "device_ref"}
    if len(args) <= 1 and set(kwargs) <= {"device"} and not (args and kwargs):
        argument = args[0] if args else kwargs.get("device")
        if argument is not None and argument["kind"] in device_kinds:
            return dict(first=True, argument=argument, index=None)
    if len(args) > 2 or set(kwargs) - {"type", "index"}:
        return None
    if (args and "type" in kwargs) or (len(args) == 2 and "index" in kwargs):
        return None
    argument = args[0] if args else kwargs.get("type")
    index = args[1] if len(args) == 2 else kwargs.get("index", {"kind":"none"})
    if (argument is None or argument["kind"] not in ("str", "str_subclass", "bytes")
        or index["kind"] not in ("none", "int", "int_subclass")):
        return None
    return dict(first=False, argument=argument, index=index)


def word(selector, a, b, c, expected, reason, previous=False):
    need(type(selector) is int and 0 <= selector < 8
         and all(type(value) is int and 0 <= value <= U64 for value in (a,b,c))
         and (expected is None or type(expected) is int and 0 <= expected <= U64),
         "entire independent callback obligation")
    return dict(selector=selector, args=(a,b,c), expected=expected,
                reason=reason, previous=previous)


class Actual:
    def __init__(self, actual, names, registered):
        need(set(actual) == {"cpp_descriptors","cpp_parser","python_rows"}
             and len(actual["cpp_descriptors"]) == 5376
             and len(actual["cpp_parser"]) == 1784
             and len(actual["python_rows"]) == 43688,
             "every independent original actual reference record remains present")
        self.rows = actual["python_rows"]
        self.names, self.registered = tuple(names), tuple(registered)
        need(len(names) == len(registered) == len(set(names)) == len(set(registered)),
             "complete actual registration order and enum binding")
        self.values, self.raw_index, self.by_name, self.returned, self.parse = {}, {}, {}, {}, {}
        for index,row in enumerate(actual["cpp_descriptors"]):
            need(row["index"] == index and row["request"] == [index//256,index%256],
                 "entire5376 actual C10 request order")
            item = row["actual"]
            value = descriptor(item["type"],item["index"])
            texts = {0:bytes.fromhex(item["str_hex"]),2:bytes.fromhex(item["lower_hex"]),
                     3:bytes.fromhex(item["upper_hex"])}
            need(type(item["has_index"]) is bool and type(item["supports_as_strided"]) is bool,
                 "complete actual C10 Boolean types")
            properties = {0:item["type"],1:item["index"] & U64,2:int(item["has_index"]),
                3:decimal(item["hash_decimal"]),4:int(item["supports_as_strided"]),
                5:len(texts[0]),7:len(texts[2])}
            need(value not in self.values, "one complete actual row per C10 descriptor")
            self.values[value] = dict(properties=properties,texts=texts)
            self.raw_index[tuple(row["request"])] = value
            name = texts[2].decode("ascii")
            need(self.by_name.setdefault(name,item["type"]) == item["type"],
                 "every actual descriptor spelling binds one enum")
        need(len(self.by_name) == 21 and set(self.by_name.values()) == set(range(21))
             and [self.by_name[name] for name in names] == list(registered),
             "registration comes from complete actual C10 names and exception order")
        warned_types = set()
        for index,row in enumerate(self.rows):
            need(row["index"] == row["request"]["index"] == index,
                 "all43688 actual Python rows in exact request order")
            if row["outcome"]["kind"] != "returned" or row["outcome"]["result"]["value_kind"] != "device":
                need(not row["snapshots"], "only actual returned devices have property snapshots")
                continue
            need([item["operation"] for item in row["snapshots"]] ==
                 ["type","index","hash","str","repr"], "all five actual Python snapshots")
            snapshots = {item["operation"]:item["outcome"] for item in row["snapshots"]}
            for item in snapshots.values():
                need(item["kind"] == "returned", "whole successful actual device property observations")
            name = snapshots["type"]["result"]["value"]
            index_result = snapshots["index"]["result"]
            if index_result["value_kind"] == "none":
                observed_index, present = -1,0
            else:
                need(index_result["value_kind"] == "integer", "whole actual public signed index")
                observed_index, present = decimal(index_result["decimal"]),1
            value = descriptor(self.by_name[name],observed_index)
            observed = self.values[value]
            texts = {0:snapshots["str"]["result"]["value"].encode("ascii"),
                     1:snapshots["repr"]["result"]["value"].encode("ascii"),2:name.encode("ascii")}
            properties = {0:self.by_name[name],1:observed_index & U64,2:present,
                3:decimal(snapshots["hash"]["result"]["decimal"]),
                5:len(texts[0]),6:len(texts[1]),7:len(texts[2])}
            for operation,result in properties.items():
                need(operation not in observed["properties"] or observed["properties"][operation] == result,
                     "independent actual Python/C10 property agreement")
                observed["properties"][operation] = result
            for style,result in texts.items():
                need(style not in observed["texts"] or observed["texts"][style] == result,
                     "independent actual Python/C10 complete text agreement")
                observed["texts"][style] = result
            self.returned[index] = value
            if row["warnings"]:
                warned_types.add(self.by_name[name])
        need(len(warned_types) == 1, "the actual complete population retains one deprecation source type")
        for value,observed in self.values.items():
            observed["properties"][8] = int(observed["properties"][0] in warned_types)
        for index,row in enumerate(actual["cpp_parser"]):
            need(row["index"] == index, "all1784 original actual parser rows")
            raw = bytes.fromhex(row["input_hex"])
            outcome = row["outcome"]
            if outcome["kind"] == "returned":
                item = outcome["actual"]
                expected = descriptor(item["type"],item["index"])
            else:
                need(outcome["kind"] == "raised" and outcome["exception"]["class"] == "c10::Error",
                     "entire actual C10 parser exception")
                expected = self.parser_error(raw,bytes.fromhex(outcome["exception"]["message_hex"]),False)
            need(raw not in self.parse, "unique original C++ parser byte request")
            self.parse[raw] = expected
        # The full Python population contributes actual UTF8, NUL and keyword
        # parser observations that are outside the old value-core partition.
        for row in self.rows:
            selected = shape(row["request"])
            if selected is None or not selected["first"]:
                continue
            argument = selected["argument"]
            if argument["kind"] not in ("str","str_subclass","bytes"):
                continue
            raw = self.string_bytes(argument,row)
            if raw is None:
                continue
            expected = self.returned[row["index"]] if row["outcome"]["kind"] == "returned" else \
                       self.parser_error(raw,message(row,"RuntimeError"),True)
            need(raw not in self.parse or self.parse[raw] == expected,
                 "entire actual Python/C10 final parser agreement")
            self.parse[raw] = expected
        self.stream_identities = {name:identity(canonical(rows).encode("ascii"))
                                  for name,rows in actual.items()}

    def parser_error(self, raw, observed, public):
        first,separator,suffix = raw.partition(b":")
        alternatives = {
            2:b"Device string must not be empty",
            3:b"Invalid device string: '"+raw+b"'",
            5:b"Expected one of "+", ".join(self.names).encode("ascii")+
              b" device type at start of device string: "+first,
        }
        if separator:
            alternatives[4] = b"Could not parse device index '"+suffix+b"' in device string '"+raw+b"'"
        matches = [status for status,text in alternatives.items()
                   if (text.split(b"\0",1)[0] if public else text) == observed]
        need(len(matches) == 1 and (matches[0] != 2 or raw == b""),
             "complete actually raised parser message determines one explicit ABI error")
        return matches[0] << 32

    def string_bytes(self, argument, row):
        if argument["kind"] == "bytes":
            return bytes.fromhex(argument["value"])
        try:
            return argument["value"].encode("utf-8")
        except UnicodeEncodeError:
            need(message(row,"RuntimeError") == b"error unpacking string as utf-8",
                 "actual surrogate conversion fails before any native parser call")
            return None

    def property(self, value, operation):
        need(value in self.values and operation in self.values[value]["properties"],
             "requested property has an independent complete actual observation")
        return word(4,value,operation,0,self.values[value]["properties"][operation],
                    "actual device property "+str(operation))

    def text(self, value, style):
        need(style in self.values[value]["texts"], "requested text has a complete actual observation")
        raw = self.values[value]["texts"][style]
        operation = 5 if style == 0 else 6 if style == 1 else 7
        yield self.property(value,operation)
        for offset,byte in enumerate(raw):
            yield word(5,value,style,offset,byte,"complete actual text byte")

    def registrations(self):
        yield word(7,0,0,0,len(self.registered),"actual parser registration count")
        for index,kind in enumerate(self.registered):
            yield word(7,1,index,0,kind,"actual C10 registration order")
            value = self.raw_index[(kind,255)]
            yield word(2,kind,0,2,value,"actual absent-index descriptor")
            yield from self.text(value,2)

    def parser(self, raw):
        need(raw in self.parse, "every complete parser input has an actual final observation")
        for offset,byte in enumerate(raw):
            yield word(0,0,byte,0,None,"opaque actual parser transition",previous=bool(offset))
        expected = self.parse[raw]
        yield word(1,0,0,0,expected,"actual complete parser final",previous=bool(raw))
        if expected == 5 << 32:
            yield from self.registrations()

    def snapshots(self, value):
        yield from self.text(value,2)
        yield self.property(value,2)
        if self.values[value]["properties"][2]:
            yield self.property(value,1)
        yield self.property(value,3)
        yield from self.text(value,0)
        yield from self.text(value,1)

    def request(self, row):
        request = row["request"]
        if request["operation"] in COMPARISONS:
            args = request["args"]
            need(not request["kwargs"] and len(args) == 2, "whole original binary comparison recipe")
            if not all(argument["kind"] == "device_ref" for argument in args):
                return
            left,right = (self.returned[argument["value"]] for argument in args)
            if row["outcome"]["kind"] == "returned":
                result = row["outcome"]["result"]
                need(result["value_kind"] == "bool" and type(result["value"]) is bool,
                     "complete actual public comparison Boolean")
                expected = int(result["value"])
            else:
                need(message(row,"TypeError") == b"comparison not implemented",
                     "complete actual public ordering error")
                expected = 14 << 32
            yield word(6,left,right,COMPARISONS[request["operation"]],expected,
                       "actual public device comparison")
            return
        selected = shape(request)
        if selected is None:
            need(row["outcome"]["kind"] == "raised",
                 "a rejected declared Python argument shape has its full actual exception")
            return
        argument = selected["argument"]
        if argument["kind"] == "device_ref":
            value = self.returned[argument["value"]]
            need(self.returned[row["index"]] == value, "actual device copy retains its descriptor")
            yield self.property(value,0)
            yield from self.snapshots(value)
            return
        if argument["kind"] in ("int","int_subclass"):
            number = decimal(argument["value"])
            if not -(1 << 63) <= number < (1 << 63):
                need(message(row,"ValueError") == b"Overflow when unpacking long long",
                     "actual integer-first overflow before native callbacks")
                return
            kind = self.registered[0]
            yield word(7,1,0,0,kind,"actual first registered type for explicit-index validation")
            if number < 0:
                need(message(row,"RuntimeError") == b"Device index must not be negative",
                     "actual negative integer-first refusal before accelerator lookup")
                expected = 7 << 32
            else:
                need(message(row,"RuntimeError") ==
                     b"Cannot access accelerator device when none is available.",
                     "complete actual CPU-only accelerator absence")
                expected = self.raw_index[(kind,number & 255)]
            yield word(2,kind,number & U64,1,expected,"actual C10 explicit index or actual negative error")
            return
        raw = self.string_bytes(argument,row)
        if raw is None:
            return
        yield from self.parser(raw)
        value = self.parse[raw]
        if value >> 32:
            return
        yield self.property(value,8)
        if not selected["first"]:
            yield self.property(value,2)
            if self.values[value]["properties"][2]:
                need(message(row,"RuntimeError") ==
                     (b"type (string) must not include an index because index was passed explicitly: "+
                      raw).split(b"\0",1)[0],
                     "actual index-in-type error precedes index conversion")
                yield word(3,value,0,0,6 << 32,"actual index-in-type refusal")
                return
            index = selected["index"]
            present = index["kind"] != "none"
            number = decimal(index["value"]) if present else 0
            if not -(1 << 63) <= number < (1 << 63):
                need(message(row,"ValueError") == b"Overflow when unpacking long long",
                     "actual explicit-index overflow after successful parser")
                return
            if row["outcome"]["kind"] == "returned":
                expected = self.returned[row["index"]]
            else:
                need(message(row,"RuntimeError") == b"Device index must not be negative",
                     "actual negative explicit-index failure")
                expected = 7 << 32
            yield word(3,value,number & U64,int(present),expected,
                       "complete actual explicit-index outcome")
            value = expected
            if value >> 32:
                return
        need(self.returned[row["index"]] == value,
             "all actual returned devices bind their complete final native descriptor")
        yield self.property(value,0)
        yield from self.snapshots(value)

    def events(self, row):
        selected = shape(row["request"])
        if selected is not None and selected["first"] and \
           selected["argument"]["kind"] in ("int","int_subclass"):
            number = decimal(selected["argument"]["value"])
            if 0 <= number < (1 << 63):
                need(message(row,"RuntimeError") ==
                     b"Cannot access accelerator device when none is available.",
                     "actual integer-first absence accompanies one live backend-registry query")
                return [dict(kind="default-accelerator-query",
                             fields=dict(registered_backends=[],actual_result=None))]
        return []


def replay(raw, event_raw, extent_raw, actual, names, registered):
    """Consume the whole raw trace once, with no predicted parser state."""
    need(type(raw) is bytes and len(raw) % 56 == 0
         and type(event_raw) is bytes and type(extent_raw) is bytes
         and extent_raw.endswith(b"\n") and (not event_raw or event_raw.endswith(b"\n")),
         "whole binary callback words and complete JSONL boundaries")
    extents = [json.loads(line) for line in extent_raw.splitlines()]
    events = [json.loads(line) for line in event_raw.splitlines()]
    need(len(extents) == 43688, "every original request has exactly one complete callback extent")
    observed = Actual(actual,names,registered)
    counts, cursor, event_cursor, chain = [0]*8,0,0,None
    opaque, finals = 0,0
    per_request, reason_counts = [],{}
    def consume(tag, obligation):
        nonlocal cursor,chain,opaque,finals
        need((cursor+1)*56 <= len(raw), "complete actual callback trace has no early EOF")
        actual_tag,actual_index,selector,a,b,c,result = struct.unpack_from("<7Q",raw,cursor*56)
        expected_selector = obligation["selector"]
        arguments = list(obligation["args"])
        need(actual_tag == tag and actual_index == cursor and selector == expected_selector,
             "actual request tag, global callback order and exact exported operation")
        if expected_selector in (0,1):
            if obligation["previous"]:
                need(chain is not None, "actual parser chain retains a predecessor state")
                arguments[0] = chain
            else:
                need(chain is None, "new parser chain begins after its predecessor final")
            if expected_selector == 0:
                need(obligation["expected"] is None, "intermediate parser result is deliberately opaque")
                chain = result
                opaque += 1
            else:
                chain = None
                finals += 1
        else:
            need(chain is None, "ordinary callbacks cannot skip an unfinished parser final")
        need([a,b,c] == arguments, "all native input words equal actual observation obligations")
        if obligation["expected"] is not None:
            need(result == obligation["expected"],
                 "full actual native result equals independent actual reference: "+obligation["reason"])
        counts[selector] += 1
        reason = obligation["reason"]
        reason_counts[reason] = reason_counts.get(reason,0)+1
        cursor += 1
    consume(U64,word(7,0,0,0,len(registered),"complete actual context registration admission"))
    initialization_calls = cursor
    for index,(row,extent) in enumerate(zip(observed.rows,extents)):
        need(extent == dict(index=index,first_native=cursor,
                           after_native=extent["after_native"],first_event=event_cursor,
                           after_event=extent["after_event"]),
             "one exact original request starts at the current complete trace cursors")
        first = cursor
        for obligation in observed.request(row):
            consume(index,obligation)
        for event in observed.events(row):
            need(event_cursor < len(events)
                 and events[event_cursor] == dict(index=event_cursor,case=index,**event),
                 "actual state queries match every original integer-first observation")
            event_cursor += 1
        need(cursor == extent["after_native"] and event_cursor == extent["after_event"]
             and chain is None,
             "every request consumes its entire actual callback/event extent")
        per_request.append(dict(index=index,native_calls=cursor-first,
                                first_native=first,after_native=cursor,
                                first_event=extent["first_event"],after_event=event_cursor))
    need(cursor*56 == len(raw) and event_cursor == len(events) and chain is None,
         "whole native/event EOF with no omitted, extra or unfinished actual call")
    return dict(schema="heptatorch.public-device-object.complete-callback-readback.v1",
        status="PASS_COMPLETE43688_ACTUAL_CALLBACK_OBLIGATIONS",
        complete_actual_streams=observed.stream_identities,
        primary_requests=43688,original_frontend_only_rows_retained=1670,
        actual_initialization_calls=initialization_calls,actual_native_calls=cursor,
        actual_state_events=event_cursor,actual_callbacks_by_selector=counts,
        actual_opaque_parser_steps=opaque,actual_parser_finals=finals,
        complete_native_trace=identity(raw),complete_state_events=identity(event_raw),
        complete_request_extents=identity(extent_raw),
        complete_request_call_accounting=per_request,
        calls_by_obligation=reason_counts,
        expectations_from_complete_independent_actual_reference=True,
        parser_intermediate_results_used_as_expected_values=False,
        callback_property8_is_explicit_warning_source_ABI_metadata=True,
        property8_source_type_bound_to_actual_observed_warning=True,
        candidate_source_or_model_executed_by_reader=False,
        original43688_population_not_filtered=True,
        all_full_u64_words_consumed=True,
        tensor_factory_context_dispatch_qualified=False,
        accelerator_execution_qualified=False,private_backend_rename_qualified=False,
        full_torch_device_API_qualified=False,public_qualification="HOLD")
