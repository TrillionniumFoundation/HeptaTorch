#!/usr/bin/env python3
"""Expand only complete independently observed C++ and Python values into scalar ABI expectations."""
import hashlib
import json
import struct

JOIN_INPUTS = {
    "layout": (("Strided", "strided"), ("Sparse", "sparse_coo"),
               ("SparseCsr", "sparse_csr"), ("Mkldnn", "_mkldnn"),
               ("SparseCsc", "sparse_csc"), ("SparseBsr", "sparse_bsr"),
               ("SparseBsc", "sparse_bsc"), ("Jagged", "jagged")),
    "memory_format": (("Contiguous", "contiguous_format"), ("Preserve", "preserve_format"),
                      ("ChannelsLast", "channels_last"), ("ChannelsLast3d", "channels_last_3d")),
}
FAMILIES = ("layout", "memory_format")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def metadata(actual):
    need(type(actual) is dict and set(actual) == {"cpp_rows", "python_rows", "python_bindings"}
         and len(actual["cpp_rows"]) == 24 and len(actual["python_rows"]) == 7043,
         "the complete independent reference includes every C++ and Python outcome")
    observed = actual["python_bindings"]
    need(observed["schema"] == "heptatorch.layout-memory-format.actual-bindings.v1"
         and observed["metadata_complete"] is True and len(observed["bindings"]) == 13
         and observed["all_copy_pickle_outcomes_retained_in_python_rows"] is True,
         "all binding observations and every original copy/pickle outcome remain retained")
    entries = observed["namespace_entries"]
    keys = observed["complete_namespace_keys"]
    need(type(entries) is list and len(entries) == 13
         and len({row["binding_name"] for row in entries}) == len(entries)
         and [row["namespace_position"] for row in entries] ==
             sorted(row["namespace_position"] for row in entries)
         and all(type(row["namespace_position"]) is int
                 and keys[row["namespace_position"]] == row["binding_name"]
                 and row["family"] in FAMILIES for row in entries),
         "all actual namespace bindings retain their original full-module insertion positions")
    bindings = {(row["request"]["family"], row["request"]["name"]): row
                for row in observed["bindings"]}
    need(len(bindings) == 13 and set(bindings) ==
         {(row["family"], row["binding_name"]) for row in entries},
         "all input bindings agree with the complete actual namespace without selected-result filtering")
    cpp = {}
    for index, row in enumerate(actual["cpp_rows"]):
        need(row["index"] == index and row["request"]["index"] == index,
             "every actual C++ record remains at its original input position")
        request = row["request"]
        key = (request["kind"], request["family"],
               request.get("enumerator", request.get("expression")))
        need(key not in cpp, "all complete C++ input recipes are unique")
        cpp[key] = row
    packed, expansion, lengths, scalars, joined = [], [], [[], []], [[], []], []
    total_bytes = 0
    def add(family, operation, value, offset, word, text, scalar, binding_index, cpp_index):
        index = len(expansion)
        need(type(word) is int and 0 <= word < 2**32,
             "every independent semantic result fits the scalar ABI success value")
        expansion.append(dict(index=index, family=family, request=[operation, value, offset],
            actual_packed=word, actual_complete_text_hex=None if text is None else text.hex(),
            actual_observed_scalar=scalar, binding_request_index=binding_index,
            cpp_reference_index=cpp_index))
        packed.append(struct.pack("<6Q", index, family, operation, value, offset, word))
    for family, name in enumerate(FAMILIES):
        family_entries = [row for row in entries if row["family"] == name]
        references = []
        for row in family_entries:
            if row["object_ref"] not in references:
                references.append(row["object_ref"])
        actual_count = len(references)
        canonical_order = [row["binding_name"] for row in family_entries
            if bindings[(name, row["binding_name"])]["primary"] == row["binding_name"]]
        summary = observed["family_observations"][name]
        need(actual_count == len(JOIN_INPUTS[name]) == summary["count"]
             and len(canonical_order) == len(set(canonical_order)) == actual_count
             and summary["actual_registration_order"] == canonical_order
             and set(summary["unique_object_refs"]) == set(references),
             "family cardinality and primary registration order are rederived from actual object relationships")
        actual_values, by_value = set(), {}
        for enumerator, primary_name in JOIN_INPUTS[name]:
            native = cpp[("enum", name, enumerator)]
            need(native["outcome"]["kind"] == "returned",
                 "the corresponding complete C++ enumeration observation returned")
            result = native["outcome"]["result"]
            value = result["enum_value"]
            need(type(value) is int and 0 <= value < actual_count and value not in actual_values,
                 "the ABI value comes from the independently observed C++ enum")
            actual_values.add(value)
            binding = bindings[(name, primary_name)]
            matching = [row for row in family_entries if row["object_ref"] == binding["object_ref"]]
            names = [row["binding_name"] for row in matching]
            need(type(binding["repr"]) is str and binding["repr"].startswith("torch.")
                 and binding["repr"][6:] == binding["primary"] == primary_name
                 and primary_name in names and binding["python_type"]["module"] == "torch"
                 and binding["python_type"]["name"] == name,
                 "the actual repr identifies its exact canonical public binding and type")
            aliases = [entry for entry in names if entry != primary_name]
            need(len(aliases) <= 1 and binding["aliases"] == aliases
                 and binding["alias"] == (aliases[0] if aliases else ""),
                 "the optional alias is derived from all actual namespace identities")
            for alias in aliases:
                other = bindings[(name, alias)]
                need(other["object_ref"] == binding["object_ref"]
                     and other["repr"] == binding["repr"] and other["primary"] == primary_name
                     and other["python_type"] == binding["python_type"],
                     "every alias remains an actual identity of the same canonical object")
            texts = (binding["primary"], binding["alias"], result["stream"], binding["repr"])
            raw_texts = [value.encode("utf-8", "surrogatepass") for value in texts]
            need(all(raw.decode("ascii") == text for raw, text in zip(raw_texts, texts))
                 and result["stream_utf8_hex"] == raw_texts[2].hex()
                 and all(binding["text_utf8_hex"][field] == raw_texts[position].hex()
                         for position, field in ((0, "primary"), (1, "alias"), (3, "repr"))),
                 "all complete actual string bytes are preserved without truncation or normalization")
            need(type(binding["type_owns_reduce"]) is bool,
                 "actual own-method membership is a complete Boolean observation")
            reducer = int(binding["type_owns_reduce"])
            registration = canonical_order.index(primary_name)
            values = [reducer, registration, actual_count]
            need(binding["reducer_kind"] == reducer
                 and binding["registration_position"] == registration
                 and binding["family_count"] == actual_count,
                 "all three scalar facts are rederived from independent actual observations")
            by_value[value] = (binding, native, raw_texts, values, names)
        need(actual_values == set(range(actual_count)),
             "all actual enumeration values form the complete declared scalar ABI domain")
        count_row = cpp[("count", name, "NumOptions")]
        need(count_row["outcome"]["kind"] == "returned"
             and count_row["outcome"]["result"]["enum_value"] == actual_count,
             "actual C++ NumOptions and independently counted Python identities agree")
        for value in range(actual_count):
            binding, native, raw_texts, values, names = by_value[value]
            lengths[family].append([len(text) for text in raw_texts])
            scalars[family].append(values)
            for position, text in enumerate(raw_texts):
                add(family, 2*position, value, 0, len(text), text, None,
                    binding["request_index"], native["index"])
                for offset, byte in enumerate(text):
                    add(family, 2*position+1, value, offset, byte, text, None,
                        binding["request_index"], native["index"])
                total_bytes += len(text)
            for position, scalar in enumerate(values):
                add(family, 8+position, value, 0, scalar, None, scalar,
                    binding["request_index"], native["index"])
            joined.append(dict(family=name, actual_enum_value=value,
                binding_request_index=binding["request_index"], cpp_reference_index=native["index"],
                actual_namespace_names=names, actual_registration_position=values[1],
                actual_reducer_kind=values[0], actual_family_count=values[2]))
    raw = b"".join(packed)
    population = dict(public_objects=sum(len(row) for row in lengths),
        actual_namespace_names=len(entries), actual_family_counts=[len(row) for row in lengths],
        actual_metadata_lengths=4*sum(len(row) for row in lengths),
        actual_metadata_bytes=total_bytes, actual_metadata_scalars=3*sum(len(row) for row in lengths),
        actual_metadata_ABI_requests=len(expansion), lengths=lengths, scalars=scalars,
        complete_actual_metadata_expansion=expansion, complete_actual_value_joins=joined,
        complete_reference_identity=identity((canonical(actual)+"\n").encode("ascii")),
        complete_CPP_observations=len(actual["cpp_rows"]), complete_Python_observations=len(actual["python_rows"]),
        complete_actual_family_observations=observed["family_observations"],
        packed_identity=identity(raw), all_values_from_fresh_actual_python_and_CPP_records=True,
        HIA_or_source_result_table_read=False, actual_result_filtering=False,
        copy_pickle_success_inferred=False, raw_invalid_ABI_inputs_passed_to_Torch=0)
    need(len(raw) == 48*len(expansion)
         and len(expansion) == population["actual_metadata_lengths"] + total_bytes
             + population["actual_metadata_scalars"],
         "every complete actual semantic observation has exactly one retained packed record")
    return raw, population
