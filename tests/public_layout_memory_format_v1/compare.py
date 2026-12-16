"""Pure full object comparison. Raw records are retained; only declared process identities differ."""
import json
import re

def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def same(left, right):
    return canonical(left) == canonical(right)


class Comparison:
    def __init__(self, expected, candidate, identities, source_paths):
        self.expected, self.candidate = expected, candidate
        self.source_paths = source_paths
        self.reference_map = {}
        self.expected_hashes, self.candidate_hashes = {}, {}
        self.address_observations = []
        need(len(expected["bindings"]) == len(candidate["bindings"]) == 13,
             "both complete actual binding populations")
        for left, right in zip(expected["bindings"], candidate["bindings"]):
            need(left["request_index"] == right["request_index"]
                 and left["request"] == right["request"]
                 and left["python_type"] == right["python_type"],
                 "the complete actual binding request/type association")
            original, current = left["object_ref"], right["object_ref"]
            need(current not in self.reference_map or self.reference_map[current] == original,
                 "each actual alias maps to its same independently observed canonical identity")
            self.reference_map[current] = original
        need(len(self.reference_map) == len(set(self.reference_map.values())) == 12,
             "all twelve canonical identities stay distinct in the cross-process relation")
        for name, source, destination in (("reference", expected, self.expected_hashes),
                                          ("candidate", candidate, self.candidate_hashes)):
            for entry in source["namespace_entries"]:
                selected = [row for row in entry["observations"] if row["operation"] == "hash"]
                need(len(selected) == 1 and selected[0]["outcome"]["kind"] == "returned",
                     "one actual initial public hash observation")
                value = selected[0]["outcome"]["result"]
                need(value["python_type"] == dict(module="builtins", name="int", qualname="int")
                     and value["value_kind"] == "integer" and value["repr"] == value["decimal"]
                     and re.fullmatch(r"-?(?:0|[1-9][0-9]*)", value["decimal"]) is not None,
                     "complete actual public hash is an ordinary integer")
                key = entry["object_ref"]
                need(key not in destination or destination[key] == value["decimal"],
                     "all aliases use their exact same stable process-local hash")
                destination[key] = value["decimal"]
        need(len(identities) == 12 and len({row["address"] for row in identities}) == 12,
             "all complete candidate raw addresses are retained and distinct")
        for index, row in enumerate(identities):
            need(set(row) == {"object_ref", "address", "hash_decimal", "repeated_hash_decimal", "family"}
                 and row["object_ref"] == index and type(row["address"]) is int and row["address"] > 0
                 and row["hash_decimal"] == row["repeated_hash_decimal"] == self.candidate_hashes[index]
                 and row["family"] in ("layout", "memory_format"),
                 "whole actual address/hash receipt agrees with raw namespace observations")
        need(all(set(row) == {"reference", "candidate", "source"}
                 and type(row["reference"]) is type(row["candidate"]) is str
                 and set(row["source"]) == {"bytes", "sha256"} for row in source_paths),
             "only complete separately byte-admitted source path pairs may differ")

    def public_ref(self, value, side):
        if side == "candidate":
            need(value in self.reference_map, "every current object relation has a real canonical binding")
            return self.reference_map[value]
        need(value in self.expected_hashes, "every reference object relation has a real canonical binding")
        return value

    def address_repr(self, text, kind, side):
        if kind == "callable":
            allowed = (r"<function [^<>]+ at 0x[0-9a-f]+>",
                       r"<built-in method [^<>]+ of [^<>]+ object at 0x[0-9a-f]+>",
                       r"<method-wrapper '[^']+' of [^<>]+ object at 0x[0-9a-f]+>")
        elif kind == "memoryview":
            allowed = (r"<memory at 0x[0-9a-f]+>",)
        else:
            return text
        if " at 0x" not in text:
            return text
        need(any(re.fullmatch(pattern, text) is not None for pattern in allowed),
             "only the complete ordinary callable/memoryview representation contains a process address")
        addresses = re.findall(r"0x[0-9a-f]+", text)
        need(len(addresses) == 1 and int(addresses[0], 16) > 0,
             "one complete actual nonzero process-local representation address")
        self.address_observations.append(dict(side=side, kind=kind, repr=text, address=addresses[0]))
        return text.replace(addresses[0], "<process-address>", 1)

    def result(self, value, side, public_hash=None):
        current = dict(value)
        kind = current["value_kind"]
        if kind == "public_value":
            current["object_ref"] = self.public_ref(current["object_ref"], side)
            return current
        if public_hash is not None:
            hashes = self.candidate_hashes if side == "candidate" else self.expected_hashes
            need(kind == "integer" and current["decimal"] == current["repr"] == hashes[public_hash],
                 "every repeated direct/snapshot hash equals this actual canonical object's original hash")
            relation = self.public_ref(public_hash, side)
            current["decimal"] = current["repr"] = "<public-hash:" + str(relation) + ">"
            return current
        if kind == "callable":
            current["repr"] = self.address_repr(current["repr"], kind, side)
            for field in ("bound_self", "declaring_type"):
                if current[field] is not None:
                    current[field] = self.result(current[field], side)
        elif kind == "bytes" and current["python_type"]["module"] == "builtins" and \
                current["python_type"]["name"] == "memoryview":
            current["repr"] = self.address_repr(current["repr"], "memoryview", side)
        elif kind in ("tuple", "list", "dict"):
            children = value["items"] if kind != "dict" else [item for pair in value["items"] for item in pair]
            changed = [self.result(item, side) for item in children]
            substitutions = {}
            for before, after in zip(children, changed):
                if before.get("repr") != after.get("repr"):
                    need(type(before.get("repr")) is str and type(after.get("repr")) is str,
                         "aggregate representation changes arise only from a complete admitted child repr")
                    need(before["repr"] not in substitutions or substitutions[before["repr"]] == after["repr"],
                         "one complete child representation has one exact process-local normalization")
                    substitutions[before["repr"]] = after["repr"]
            text = current["repr"]
            for before in sorted(substitutions, key=len, reverse=True):
                need(before in text, "the actual full aggregate representation contains its actual child")
                text = text.replace(before, substitutions[before])
            current["repr"] = text
            current["items"] = changed if kind != "dict" else [
                changed[index:index+2] for index in range(0, len(changed), 2)]
        return current

    def exception(self, value, side):
        result = dict(value)
        result["args"] = [self.result(item, side) for item in value["args"]]
        # Exception type/message/UTF8/repr/args_repr/attributes remain literal.
        # Only complete, byte-identical admitted files can have different host
        # installation paths inside a traceback; line numbers/source/carets stay.
        trace = result["traceback"]
        for index, row in enumerate(self.source_paths):
            marker = '  File "' + row[side] + '",'
            trace = trace.replace(marker, '  File "<identical-source:' + str(index) + '>",')
        result["traceback"] = trace
        return result

    def outcome(self, value, side, public_hash=None):
        if value["kind"] == "returned":
            return dict(kind="returned", result=self.result(value["result"], side, public_hash))
        return dict(kind="raised", exception=self.exception(value["exception"], side))

    def warning(self, value, side):
        current = dict(value)
        for index, row in enumerate(self.source_paths):
            if current["filename"] == row[side]:
                current["filename"] = "<identical-source:" + str(index) + ">"
                break
        return current

    def snapshots(self, rows, side, object_ref):
        return [dict(operation=row["operation"],
                     outcome=self.outcome(row["outcome"], side,
                         object_ref if row["operation"] == "hash" else None),
                     warnings=[self.warning(value, side) for value in row["warnings"]])
                for row in rows]

    def row(self, value, side):
        current = dict(value)
        request = value["request"]
        hash_ref = None
        if request["operation"] == "hash" and request["args"][0]["kind"] == "binding":
            bindings = self.expected["bindings"] if side == "reference" else self.candidate["bindings"]
            hash_ref = bindings[request["args"][0]["value"]]["object_ref"]
        current["arguments"] = dict(
            args=[self.result(item, side) for item in value["arguments"]["args"]],
            kwargs=[[self.result(item, side) for item in pair] for pair in value["arguments"]["kwargs"]])
        current["outcome"] = self.outcome(value["outcome"], side, hash_ref)
        current["warnings"] = [self.warning(item, side) for item in value["warnings"]]
        public = (value["outcome"]["kind"] == "returned"
                  and value["outcome"]["result"]["value_kind"] == "public_value")
        need(not value["snapshots"] or public, "only actual public-value snapshots occur in the object partition")
        current["snapshots"] = self.snapshots(value["snapshots"], side,
            value["outcome"]["result"]["object_ref"] if public else None)
        # Actual serialization bytes, subcalls and cleanup are retained exactly.
        current["details"] = dict(value["details"])
        current["details"]["cleanup"] = [dict(operation=item["operation"],
            outcome=self.outcome(item["outcome"], side),
            warnings=[self.warning(row, side) for row in item["warnings"]])
            for item in value["details"]["cleanup"]]
        return current

    def binding(self, value, side):
        result = dict(value)
        result["object_ref"] = self.public_ref(value["object_ref"], side)
        result["observations"] = self.snapshots(value["observations"], side, value["object_ref"])
        return result


def compare(actual, rows, bindings, identities, source_paths, cases):
    need(set(actual) == {"cpp_rows", "python_rows", "python_bindings"}
         and len(actual["cpp_rows"]) == 24 and len(actual["python_rows"]) == 7043,
         "the complete independent CPP/Python reference is retained before object selection")
    requests = cases.requests()
    partition = cases.partition(requests)
    expected = [row for row in actual["python_rows"] if partition[row["index"]] == "object"]
    need(len(expected) == len(rows) == 6773
         and [row["index"] for row in expected] == [row["index"] for row in rows]
         and all(row["request"] == requests[row["index"]] for row in rows),
         "exact complete input-only object selection and original index/order")
    original = actual["python_bindings"]
    comparison = Comparison(original, bindings, identities, source_paths)
    mismatches = []
    def equal(label, left, right, normalized_left, normalized_right):
        if not same(normalized_left, normalized_right):
            mismatches.append(dict(label=label, reference=left, candidate=right,
                comparison_reference=normalized_left, comparison_candidate=normalized_right))
    for left, right in zip(original["bindings"], bindings["bindings"]):
        equal("binding:" + str(left["request_index"]), left, right,
              comparison.binding(left, "reference"), comparison.binding(right, "candidate"))
    original_entries, current_entries = original["namespace_entries"], bindings["namespace_entries"]
    need(len(original_entries) == len(current_entries) == 13,
         "all exact-type namespace bindings, including the legacy alias")
    for left, right in zip(original_entries, current_entries):
        # Absolute namespace positions include unrelated Torch globals. Both
        # complete raw sequences are validated and retained; only the complete
        # relative value binding sequence belongs to this private value API.
        a = {key: value for key, value in left.items() if key not in ("namespace_position", "observations")}
        b = {key: value for key, value in right.items() if key not in ("namespace_position", "observations")}
        b["object_ref"] = comparison.public_ref(b["object_ref"], "candidate")
        equal("namespace-entry:" + left["binding_name"], left, right, a, b)
    for family in ("layout", "memory_format"):
        left, right = original["family_observations"][family], bindings["family_observations"][family]
        current = dict(right)
        current["unique_object_refs"] = [comparison.public_ref(value, "candidate")
                                        for value in right["unique_object_refs"]]
        equal("family:" + family, left, right, left, current)
    expected_relations = [row for row in original["returned_value_relations"]
                          if partition[row["request_index"]] == "object"]
    actual_relations = [dict(request_index=row["request_index"],
                            object_ref=comparison.public_ref(row["object_ref"], "candidate"))
                        for row in bindings["returned_value_relations"]]
    equal("returned-identities", expected_relations, bindings["returned_value_relations"],
          expected_relations, actual_relations)
    for left, right in zip(expected, rows):
        equal("request:" + str(left["index"]), left, right,
              comparison.row(left, "reference"), comparison.row(right, "candidate"))
    return dict(schema="heptatorch.public-layout-memory-format.complete-object-comparison.v1",
        status=("PASS_COMPLETE6773_OBJECT_OUTCOMES" if not mismatches
                else "FAIL_COMPLETE_OBJECT_OUTCOME_DIFFERENCES"),
        complete_reference_rows_retained=7043, complete_CPP_rows_retained=24,
        actual_selected_primary_rows=6773, actual_binding_records=13, actual_canonical_identities=12,
        comparison_rows_completed=6773, mismatch_count=len(mismatches), mismatches=mismatches,
        complete_input_partition=partition,
        unimplemented_factory_rows_retained=270, factory_candidate_credit=0,
        raw_original_records_rewritten=False,
        raw_address_representations=comparison.address_observations,
        complete_identical_source_path_pairs=source_paths,
        only_process_local_repr_addresses_and_public_hash_values_normalized=True,
        raw_hashes_and_addresses_retained_and_intra_process_identity_checked=True,
        exceptions_messages_and_pickle_bytes_compared_without_rewriting=True,
        all_exception_and_warning_outcomes_kept=True,
        absolute_unrelated_Torch_namespace_positions_qualified=False,
        complete_relative_value_registration_order_compared=True,
        general_Torch_namespace_or_factory_qualified=False,
        full_static_type_or_immortal_refcount_parity_qualified=False,
        pure_HIA_CPython_frontend_qualified=False,
        candidate_extension_or_Torch_executed_by_reader=False)
