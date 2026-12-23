"""Current no-gradient error category adapter for the frozen PR38 reader.

The entire original Driver.issue executes first, including every full owner,
pointer, and rollback assertion. This adapter changes no native response bytes,
no reference values, no native source, and no original reader file. Only the
recorded current status 12 for this exact requires_grad=False request is mapped
to the original reader's semantic error category 5.
"""
import hashlib
import json
import lzma
from pathlib import Path

def require(ok, rule):
    if not ok:
        raise AssertionError(rule)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def install(native, contract):
    require(native.Driver.issue.__name__ == "issue", "original issue method selected")
    original = native.Driver.issue
    reference_raw = Path(contract["reference"]["path"]).read_bytes()
    require(sha(reference_raw) == contract["reference"]["sha256"], "exact actual Torch reference")
    reference = json.loads(reference_raw)
    expected_message = "element 0 of tensors does not require grad and does not have a grad_fn"
    mappings = []

    def issue(driver, command, label, *, partial=False):
        effective, record = original(driver, command, label, partial=partial)
        if label != "backward_without_requires":
            return effective, record
        require(partial is True and tuple(command) == (58, driver.live["result"], driver.live["seed"], 0),
                "only original explicit-seed no-gradient partial request")
        operation = driver.operations[-1]
        require(operation["label"] == label and operation["frame_status"] ==
                operation["normalized_status"] == effective == 12 and record is None,
                "current no-gradient error must be exact atomic status12")
        index = int(driver.directory.name.removeprefix("case-"))
        require(driver.directory.name == "case-%02d" % index and 0 <= index < 17,
                "only original seventeen cases")
        row = reference["rows"][index]
        event, = [x for x in row["operations"] if x["label"] == label]
        require(event["accepted"] is False and event["error"] ==
                {"type":"RuntimeError","message":expected_message}
                and event["warnings"] == [] and native.normalized(event) == 5,
                "unaltered actual Torch error and original semantic classifier")
        before_ref, after_ref = operation["before_owner"], operation["after_owner"]
        snapshots = []
        raw_values = []
        for ref in (before_ref, after_ref):
            packed = (driver.directory / "complete-owner" / (ref["sha256"] + ".bin.xz")).read_bytes()
            dec = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
            raw = dec.decompress(packed)
            require(dec.eof and not dec.unused_data and len(raw) == ref["length"]
                    and sha(raw) == ref["sha256"], "exact complete frozen owner bytes")
            snap = driver.owner.decode_owner(raw, ref["pointer"])
            require(driver.owner.verify_snapshot(snap) == ref["verified_summary"],
                    "original complete owner verifier repeated without mutation")
            snapshots.append(snap)
            raw_values.append(raw)
        require(raw_values[0] == raw_values[1] and before_ref["pointer"] == after_ref["pointer"],
                "atomic native error preserves every physical owner byte and pointer")
        target = driver.owner.public_node(snapshots[0], command[1])
        seed = driver.owner.public_node(snapshots[0], command[2])
        t = snapshots[0]["nodes"][str(target)]
        g = snapshots[0]["nodes"][str(seed)]
        require(len(t) == len(g) == 84 and len(snapshots[0]["tables"]) == 8,
                "complete descriptors and all eight tables")
        require(0 <= t[0] <= 4 and t[4] == t[5] == t[72] == 0
                and t[24] == command[1] and t[25] == t[30] == t[38] == 1,
                "actual published untracked F32 result root")
        require(g[0] == t[0] and g[1] == t[1] and g[4] == g[5] == g[72] == 0
                and g[12:12+t[0]] == t[12:12+t[0]]
                and g[24] == command[2] and g[25] == g[30] == g[38] == 1,
                "actual original F32 seed shape and publication")
        binding = dict(schema="heptatorch.current-no-grad-error-category.r43.v1",
            case_index=index, case_name=row["name"], native_frame_status=12,
            reference_semantic_category=5, actual_reference_error=event,
            target_node=target, seed_node=seed, complete_target84=list(t), complete_seed84=list(g),
            request_hex=operation["request_hex"], response_hex=operation["response_hex"],
            before_owner=before_ref, after_owner=after_ref,
            original_issue_executed=True, original_normalized_unchanged=True,
            original_reader_bytes_unchanged=True, native_response_bytes_unchanged=True,
            original_numerical_and_lifetime_assertions_unchanged=True,
            source_contract_sha256=contract["source_contract_sha256"])
        operation["current_no_grad_error_category"] = binding
        mappings.append(binding)
        return 5, record

    native.Driver.issue = issue
    return mappings
