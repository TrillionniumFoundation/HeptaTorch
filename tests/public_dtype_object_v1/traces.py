"""Pure readback of every real object/property callback word and complete native lifetime."""
import hashlib
from pathlib import Path
import struct

U64 = 2**64-1
ARGUMENT_SYMBOLS = ("heptatorch_can_cast", "heptatorch_promote_types", "heptatorch_dtype_bind",
                    "heptatorch_dtype_keyword", "heptatorch_dtype_finish")
OBJECT_SYMBOLS = ("heptatorch_dtype_property", "heptatorch_dtype_object")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def expectations(property_packed, metadata_packed):
    result = {}
    for domain, raw in enumerate((property_packed, metadata_packed)):
        need(type(raw) is bytes and len(raw) % 40 == 0, "complete independent actual semantic word population")
        for wanted, (index, operation, scalar, offset, word) in enumerate(struct.iter_unpack("<5Q", raw)):
            key = (domain, operation, scalar, offset)
            need(index == wanted and key not in result and scalar < 47 and operation < (8 if domain == 0 else 6),
                 "one complete actual property/metadata request and word")
            result[key] = word
    need({key[1:3] for key in result if key[0] == 0 and key[1] < 7}
         == {(operation, scalar) for operation in range(7) for scalar in range(47)},
         "all329 independently observed property scalar results remain present")
    return result


def text(field, scalar, tag, words):
    operation = 2*field
    length = words[(1, operation, scalar, 0)]
    need(length >> 32 == 0 and length <= 16, "actual complete metadata text length")
    return [(tag, 1, operation, scalar, 0, length)] + [
        (tag, 1, operation+1, scalar, offset, words[(1, operation+1, scalar, offset)])
        for offset in range(length)]


def creation(tag, words):
    return [entry for scalar in range(47) for field in (0, 1)
            for entry in text(field, scalar, tag, words)]


def initial(words, with_bindings):
    result = creation(U64, words)
    result += [entry for scalar in range(47) for field in range(3)
               for entry in text(field, scalar, U64, words)]
    if with_bindings:
        result += [entry for scalar in range(47) for repeat in range(2)
                   for entry in text(0, scalar, U64, words)]
    return result


def object_plan(reference_rows, surface, words, partial):
    result = initial(words, True)
    for row in reference_rows:
        request = row["request"]
        tag, scalar, operation = request["index"], request["dtype"], request["operation"]
        word = words[(0, operation, scalar, 0)]
        result.append((tag, 0, operation, scalar, 0, word))
        if operation == 6:
            need(word >> 32 == 0, "actual abbreviation length")
            result += [(tag, 0, 7, scalar, offset, words[(0, 7, scalar, offset)]) for offset in range(word)]
        elif operation in (4, 5) and word >> 32 == 0:
            result += text(0, word, tag, words) * 2
        elif operation == 5 and word >> 32 == 4:
            result += text(2, scalar, tag, words)
    # Complete57-name binding repr/str observations precede the1252 controls.
    for binding in surface["bindings"]:
        result += text(0, binding["requested_dtype"], 328, words) * 2
    for row in surface["observations"]:
        request = row["request"]
        scalar, kind, tag = request["dtype"], request["kind"], 1000+request["index"]
        repetitions = 3 if kind in ("copy", "deepcopy") else 1 if kind in ("reduce", "reduce-ex") else 0
        if repetitions:
            result += text(0, scalar, tag, words) * repetitions
    need(partial["complete_partial_failure_controls"] == len(partial["failures"]) == 6
         and partial["complete_host_context_controls"] == len(partial["context_controls"]) == 2
         and partial["all_original_exception_identities_preserved"] is True
         and partial["all_partial_backend_references_released"] is True,
         "all independent host partial-construction and context controls actually completed")
    full = creation(10000, words)
    points = (1, 2, 17, 128, 256, len(full))
    need(partial["complete_successful_creation_metadata_calls"] == len(full),
         "complete initialization callback count derives from the actual independent names")
    for index, (row, at) in enumerate(zip(partial["failures"], points)):
        first = len(result)
        result += creation(10000+index, words)[:at-1]
        need(row["index"] == index and row["fail_at_actual_callback"] == at
             and row["actual_completed_HIA_callbacks"] == at-1
             and row["trace_extent"] == dict(first=first, after=len(result))
             and row["original_exception_identity_preserved"] is True
             and row["partial_backend_released"] is True and len(row["collections"]) == 3,
             "every original construction exception, exact native prefix and complete released host graph")
        message = "original partial object construction exception " + str(at)
        error = row["exception"]
        need(error["python_type"] == dict(module="builtins", name="RuntimeError", qualname="RuntimeError")
             and error["message"] == message and error["repr"] == "RuntimeError("+repr(message)+")"
             and error["args_repr"] == repr((message,)),
             "complete original host-infrastructure exception identity and literal fields")
    need(partial["actual_HIA_callbacks"] == sum(at-1 for at in points),
         "whole construction control native call census")
    return result


def owner_plan(mode, words):
    result = initial(words, False)
    tag = 20000 + ("instance", "type", "descriptor", "bound-method").index(mode)
    item = (tag, 0, 3, 6, 0, words[(0, 3, 6, 0)])
    convert = (tag, 0, 4, 6, 0, words[(0, 4, 6, 0)])
    if mode == "instance":
        return result + text(0, 6, tag, words)*2 + [item, convert]
    if mode in ("type", "descriptor"):
        return result + [item] + text(0, 6, tag, words) + [convert]
    return result + [convert] + text(0, 6, tag, words) + [item]


def read(directory, library, inputs, words, *, expected=None, arguments=False, native_calls=0,
         by_export=None):
    directory = Path(directory).resolve(strict=True)
    library = Path(library).resolve(strict=True)
    raw = inputs.read(directory / "object-calls.raw")
    need(len(raw) % 56 == 0 and len(raw) > 0, "every complete seven-word object callback through exact EOF")
    count, by_domain = 0, [0, 0]
    prefix = initial(words, True) if arguments else None
    pending, last_tag, transactions = [], -1, 0
    for position, row in enumerate(struct.iter_unpack("<7Q", raw)):
        tag, index, domain, operation, scalar, offset, word = row
        need(index == position and (domain, operation, scalar, offset) in words
             and word == words[(domain, operation, scalar, offset)],
             "every actual HIA property/metadata result equals its independently observed exact word")
        complete = (tag, domain, operation, scalar, offset, word)
        if expected is not None:
            need(position < len(expected) and complete == expected[position],
                 "complete ordered object operation differs at native journal index " + str(position))
        if arguments:
            if position < len(prefix):
                need(complete == prefix[position], "whole native namespace and initial canonical binding construction")
            else:
                need(0 <= tag < 30186 and tag >= last_tag and domain == 1,
                     "all additional argument-row object calls retain their original case and metadata-only scope")
                last_tag = tag
                if not pending:
                    need(operation == 0 and offset == 0, "every complete repr/reduce begins with its actual primary length")
                    pending = text(0, scalar, tag, words)
                    transactions += 1
                need(complete == pending.pop(0), "every actual repr/reduce retains all primary-name bytes in order")
        count += 1
        by_domain[domain] += 1
    need((expected is None or count == len(expected))
         and (not arguments or (count >= len(prefix) and not pending)),
         "no missing complete namespace prefix, final native operation or partial text transaction")
    old = inputs.read(directory / "native-calls.raw")
    need(len(old) == native_calls*88, "the complete separate original argument journal is retained")
    declared_by_export = dict(zip(ARGUMENT_SYMBOLS, [0]*5)) if by_export is None else by_export
    close = inputs.json(directory / "native-close.json")
    need(close == dict(schema="heptatorch.public-dtype-object.native-lifetime.v1",
        status="CLOSED_COMPLETE_REAL_NATIVE_DTYPE_HANDLE",
        actual_native_calls=native_calls, by_export=declared_by_export,
        actual_object_native_calls=count, object_by_export=dict(zip(OBJECT_SYMBOLS, by_domain)),
        library=str(library), library_sha256=identity(inputs.read(library))["sha256"],
        argument_trace=str(directory / "native-calls.raw"), object_trace=str(directory / "object-calls.raw"),
        actual_dlopen_calls=1, actual_dlclose_calls=1, actual_dlsym_export_calls=7,
        native_export_counter_scope="five original argument exports plus property and metadata",
        CPython_adapter_loads_are_separate=True), "whole exact native handle, counters, streams and final close receipt")
    return dict(complete_raw=identity(raw), actual_object_native_calls=count,
        by_export=close["object_by_export"], native_close=close,
        complete_original_argument_calls=native_calls,
        every_actual_native_word_compared_to_independent_reference=True,
        all_complete_object_operations_ordered=(expected is not None),
        complete_argument_repr_transactions=transactions if arguments else None,
        original_argument_trace_not_filtered_or_renumbered=True)
