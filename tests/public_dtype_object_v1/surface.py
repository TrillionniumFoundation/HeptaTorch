"""Pure whole-record comparison of actual dtype object observations."""
import hashlib
import json
from pathlib import Path
import re
import struct


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def same(left, right):
    return json.dumps(left, sort_keys=True, separators=(",", ":"), allow_nan=False) == \
           json.dumps(right, sort_keys=True, separators=(",", ":"), allow_nan=False)


def read_surface(path, inputs, observer):
    result = inputs.json(path)
    need(result["schema"] == "heptatorch.public-dtype-object.actual-surface.v1"
         and result["requests"] == observer.requests()
         and result["object_controls"] == len(result["observations"]) == 1252
         and result["raw_addresses_and_hashes_retained"] is True
         and result["cross_process_numeric_address_or_hash_equality_required"] is False
         and result["global_torch_installation_or_pickle_executed"] is False
         and result["static_type_or_immortal_reference_count_parity_qualified"] is False,
         "the complete bounded object population and explicit process-local identity scope")
    bindings = result["bindings"]
    need(len(bindings) == 57 and result["names"] == sorted(row[0] for row in observer.BINDINGS)
         and result["distinct_set_size"] == result["distinct_dict_keys"] == 47,
         "all actual57 names,47 identities and complete hash-table behavior")
    addresses, hashes = {}, {}
    primaries = {}
    for name, scalar in observer.BINDINGS:
        primaries.setdefault(scalar, name)
    for index, (row, request) in enumerate(zip(bindings, observer.BINDINGS)):
        name, scalar = request
        need(row["index"] == index and row["name"] == name and row["requested_dtype"] == scalar
             and row["canonical_indices"] == [scalar] and row["exact_dtype"] is True
             and row["python_type"] == dict(module="torch", name="dtype", qualname="dtype")
             and row["repr"] == row["str"] == "torch." + primaries[scalar]
             and type(row["address"]) is int and row["address"] > 0
             and re.fullmatch(r"-?(?:0|[1-9][0-9]*)", row["hash_decimal"])
             and row["hash_decimal"] == row["repeated_hash_decimal"]
             and row["hash_stable"] is True and row["set_retains_identity"] is True
             and row["dict_key_retains_identity"] is True,
             "every actual binding, canonical identity, repr and process-local stable hash")
        need(scalar not in addresses or addresses[scalar] == row["address"],
             "aliases refer to exactly the same actual address within this process")
        need(scalar not in hashes or hashes[scalar] == row["hash_decimal"],
             "aliases retain exactly the same actual hash within this process")
        addresses[scalar], hashes[scalar] = row["address"], row["hash_decimal"]
    need(len(set(addresses.values())) == 47 and len(addresses) == 47,
         "no distinct canonical dtype objects collapse to one actual identity")
    for key in ("identity", "equality", "inequality"):
        matrix = result[key]
        need(len(matrix) == 57 and all(len(row) == 57 for row in matrix),
             "the entire57-by57 object comparison matrix")
        for left in range(57):
            for right in range(57):
                wanted = observer.BINDINGS[left][1] == observer.BINDINGS[right][1]
                need(type(matrix[left][right]) is bool
                     and matrix[left][right] == (not wanted if key == "inequality" else wanted),
                     "every actual alias/nonalias identity and equality relationship")
    need(result["dtype_type"] == dict(
        python_type=dict(module="builtins", name="type", qualname="type"),
        module="torch", name="dtype", qualname="dtype", repr="<class 'torch.dtype'>"),
        "actual public dtype type spelling and metaclass identity")
    for index, (record, request) in enumerate(zip(result["observations"], observer.requests())):
        need(set(record) == {"index", "request", "outcome", "warnings"}
             and record["index"] == index and record["request"] == request
             and type(record["warnings"]) is list
             and record["outcome"]["kind"] in ("returned", "raised"),
             "every ordered whole actual object request/outcome/warning record")
        actual = record["outcome"]
        if actual["kind"] == "raised":
            error = actual["exception"]
            need(set(actual) == {"kind", "exception"}
                 and set(error) == {"python_type", "message", "message_utf8_hex", "repr",
                    "args_repr", "args", "attributes_repr", "traceback"}
                 and error["message_utf8_hex"] ==
                     error["message"].encode("utf-8", errors="surrogatepass").hex()
                 and error["traceback"].startswith("Traceback (most recent call last):\n")
                 and error["traceback"].endswith(error["python_type"]["name"] + ": " +
                     error["message"] + "\n"),
                 "the full literal exception, arguments, attributes and unfiltered traceback")
        else:
            need(set(actual) == {"kind", "result"} and type(actual["result"]) is dict,
                 "complete actual returned-object observation")
    return result


def compare_surfaces(reference, candidate):
    process_local = {"address", "hash_decimal", "repeated_hash_decimal"}
    for index, (left, right) in enumerate(zip(reference["bindings"], candidate["bindings"])):
        need(same({key: value for key, value in left.items() if key not in process_local},
                  {key: value for key, value in right.items() if key not in process_local}),
             "complete reference/candidate object binding differs at " + str(index))
    for key in reference:
        if key == "bindings":
            continue
        if key == "observations":
            for index, (left, right) in enumerate(zip(reference[key], candidate[key])):
                need(same(left, right), "literal object outcome/exception differs at " +
                     str(index) + ": " + json.dumps(dict(reference=left, candidate=right),
                         sort_keys=True, separators=(",", ":"), allow_nan=False))
        else:
            need(key in candidate and same(reference[key], candidate[key]),
                 "complete object surface differs at " + key)
    need(set(reference) == set(candidate), "no additional object report fields are ignored")
    return dict(actual_names=57, actual_canonical_identities=47,
        complete_identity_matrix_entries=3249, complete_equality_matrix_entries=3249,
        complete_inequality_matrix_entries=3249, actual_object_controls=1252,
        every_literal_outcome_exception_and_warning_equal=True,
        full_tracebacks_compared_without_normalization=True,
        raw_process_local_addresses_and_hashes_retained=True,
        process_local_identity_and_hash_stability_checked=True)


def metadata(surface, native_directory, native_proof, inputs):
    need(native_proof["status"] == "PASS_COMPLETE_NATIVE_CPP_REFERENCE_CUSTODY_4608"
         and native_proof["actual_independent_CPP_calls_observed"] == 4608,
         "the complete fresh official-ATen source/private/header/process/library reader ran first")
    raw = inputs.read(Path(native_directory) / "observed/rows.jsonl")
    need(native_proof["complete_actual_rows"] == dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()),
         "same complete actual C++ enum-name observation stream")
    rows = [json.loads(line) for line in raw.splitlines()]
    need(len(rows) == 4608, "all4608 actual C++ calls supply their original enum spellings")
    names = {}
    for index, row in enumerate(rows):
        api, left, right = row["request"]
        need(row["index"] == index == (api*48+left)*48+right,
             "complete ordered independent native reference population")
        for scalar, key in ((left, "left_name_hex"), (right, "right_name_hex")):
            value = bytes.fromhex(row[key])
            need(value.hex() == row[key] and value and all(33 <= byte <= 126 for byte in value)
                 and (scalar not in names or names[scalar] == value),
                 "every repeated actual native enum name is complete and consistent")
            names[scalar] = value
    need(set(names) == set(range(48)), "all48 actual native enum names, including Undefined")
    aliases = {scalar: [] for scalar in range(47)}
    for row in surface["bindings"]:
        aliases[row["canonical_indices"][0]].append(row["name"].encode("ascii"))
    strings = []
    for scalar in range(47):
        bound = aliases[scalar]
        need(len(bound) in (1, 2), "one actual primary name and at most one actual alias")
        strings.append((bound[0], bound[1] if len(bound) == 2 else b"", names[scalar]))
    records, packed = [], bytearray()
    for scalar, fields in enumerate(strings):
        for field, value in enumerate(fields):
            for operation, offset, word in [(2*field, 0, len(value))] + [
                    (2*field+1, offset, byte) for offset, byte in enumerate(value)]:
                index = len(records)
                records.append(dict(index=index, request=[operation, scalar, offset],
                    actual_packed=word, actual_source="Python singleton names" if field < 2 else "c10::toString",
                    actual_complete_text_hex=value.hex()))
                packed.extend(struct.pack("<5Q", index, operation, scalar, offset, word))
    return bytes(packed), dict(public_objects=47, actual_namespace_names=57,
        actual_metadata_lengths=141, actual_metadata_bytes=sum(len(value) for row in strings for value in row),
        actual_metadata_ABI_requests=len(records), complete_actual_metadata_expansion=records,
        lengths=[[len(value) for value in row] for row in strings],
        original_CPP_rows_bound=native_proof["complete_actual_rows"],
        all_values_from_fresh_actual_python_and_CPP_records=True,
        HIA_or_source_result_table_read=False)
