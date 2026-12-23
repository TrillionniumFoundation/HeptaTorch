"""Pure admission for the immutable actual integral24 and all frozen source inputs.

This module performs byte/schema/source/provenance validation only. It never
imports Torch, launches a process or evaluates Tensor arithmetic.
"""
import hashlib
import itertools
import json
from pathlib import Path, PurePosixPath
import re
import stat
import struct

REFERENCE_SHA = "6c9df4b579664c89c200b9d796367dd6d41f93f8260e8ff012f17d5041d2278b"
PROBE_SHA = "2a735361fd263c08f2932a10e253360ba2a86e976653905abad8321c3ef2077c"
CONTRACT_SHA = "9a225a36915650ba805c019b8d97046e7027ca8a8a2b2e246010b9554a3ef4f7"
MANIFEST_SHA = "9ba25bc05fbfef0827641b0efb6075a75ed30495e3f75a09cb72828fc37a2bbe"
SUPPORT_SHA = "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"
LOCK_SHA = "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
PIP_SHA = "35ad4841c2f2f94be7ded7f1bcc97f9592f806658ff660bfac5bdc3b0cf986ef"
INVENTORY_SHA = "d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49"
UPSTREAM = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
CHECK_NAMES = {
    "python_matches", "platform_matches", "version_backend_matches",
    "git_matches_oracle_build_pin", "distribution_version_matches",
    "direct_url_matches", "direct_url_archive_sha256_matches",
    "pip_report_url_matches", "pip_report_archive_sha256_matches",
    "pip_report_version_matches", "pip_report_requested"}
TENSOR_KEYS = {
    "tensor_identity", "storage_identity", "dtype", "device", "element_size",
    "shape", "strides", "numel", "storage_bytes", "storage_offset_elements",
    "storage_offset_bytes", "storage_raw_hex", "storage_sha256",
    "logical_bytes_hex", "logical_sha256", "binary_words", "version",
    "requires_grad", "is_view", "base_tensor_identity"}
SNAPSHOT_KEYS = {
    "tensor_getter_order", "tensors", "relations", "saved_getters_after_tensor_getters",
    "edge_getters", "edges_after_all_tensor_getters", "expired", "state", "tensor_weak_alive"}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def require(condition, assertion_label, **facts):
    if not condition:
        raise AssertionError({"reference_rule": assertion_label, **facts})

def product(shape):
    out = 1
    for item in shape:
        out *= item
    return out

def file_bytes(path, expected=None, inputs=None):
    requested = Path(path)
    require(not requested.is_symlink(), "regular-input-no-symlink", path=str(requested))
    path = requested.resolve()
    before = path.stat()
    require(stat.S_ISREG(before.st_mode), "regular-input", path=str(path))
    raw = path.read_bytes()
    after = path.stat()
    require((before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
            (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
            "stable-input-read", path=str(path))
    record = {"path": str(path), "bytes": len(raw), "mode": stat.S_IMODE(after.st_mode),
              "sha256": sha(raw)}
    if expected is not None:
        require(record["sha256"] == expected, "exact-input-sha256", path=str(path))
    if inputs is not None:
        if str(path) in inputs:
            require(inputs[str(path)]["record"] == record and inputs[str(path)]["raw"] == raw,
                    "same-input-reread", path=str(path))
        else:
            inputs[str(path)] = {"record": record, "raw": raw}
    return raw, record

def check_capture(item, path):
    require(isinstance(item, dict) and type(item.get("accepted")) is bool, "capture", path=path)
    accepted = item["accepted"]
    require(item.get("outcome") == ("SUCCEEDED" if accepted else "RAISED"),
            "capture-outcome", path=path)
    if accepted:
        require(item.get("error") is None, "capture-success-error", path=path)
    else:
        error = item.get("error")
        require(isinstance(error, dict) and set(error) == {"type", "message"} and
                all(isinstance(error[x], str) and error[x] for x in error),
                "capture-error-record", path=path)
    warnings = item.get("warnings")
    require(isinstance(warnings, list), "capture-warnings", path=path)
    for warning in warnings:
        require(isinstance(warning, dict) and set(warning) == {"type", "message"} and
                all(isinstance(warning[x], str) for x in warning),
                "capture-warning-record", path=path)

def check_tensor(tensor, path):
    if tensor is None:
        return
    require(isinstance(tensor, dict) and set(tensor) == TENSOR_KEYS, "tensor-fields", path=path)
    width = {"torch.bool": 1, "torch.int64": 8}.get(tensor["dtype"])
    require(width is not None and tensor["device"] == "cpu" and
            tensor["element_size"] == width, "scoped-tensor-dtype-device", path=path)
    for field in ("tensor_identity", "storage_identity"):
        require(isinstance(tensor[field], str) and tensor[field].isdigit() and int(tensor[field]) > 0,
                "tensor-observed-identity", path=path, field=field)
    base = tensor["base_tensor_identity"]
    require(base is None or isinstance(base, str) and base.isdigit() and int(base) > 0,
            "base-observed-identity", path=path)
    shape, strides = tensor["shape"], tensor["strides"]
    require(isinstance(shape, list) and isinstance(strides, list) and len(shape) == len(strides) <= 4,
            "tensor-rank", path=path)
    require(all(type(v) is int and 0 <= v <= 262144 for v in shape) and
            all(type(v) is int and 0 <= v < (1 << 63) for v in strides),
            "tensor-geometry-values", path=path)
    require(tensor["numel"] == product(shape), "tensor-numel", path=path)
    for field in ("storage_bytes", "storage_offset_elements", "storage_offset_bytes", "version"):
        require(type(tensor[field]) is int and tensor[field] >= 0, "tensor-unsigned", field=field, path=path)
    require(tensor["storage_offset_bytes"] == tensor["storage_offset_elements"] * width,
            "tensor-byte-offset", path=path)
    for field in ("requires_grad", "is_view"):
        require(type(tensor[field]) is bool, "tensor-bool", field=field, path=path)
    require(tensor["is_view"] == (base is not None), "observed-base-view-consistency", path=path)
    physical = bytes.fromhex(tensor["storage_raw_hex"])
    logical = bytes.fromhex(tensor["logical_bytes_hex"])
    require(physical.hex() == tensor["storage_raw_hex"] and logical.hex() == tensor["logical_bytes_hex"],
            "canonical-byte-hex", path=path)
    require(len(physical) == tensor["storage_bytes"] and sha(physical) == tensor["storage_sha256"],
            "all-physical-bytes", path=path)
    require(len(logical) == width * tensor["numel"] and sha(logical) == tensor["logical_sha256"],
            "all-logical-bytes", path=path)
    # Integer address decoding of recorded bytes is an observer, not a sum kernel.
    copied = bytearray()
    for linear in range(tensor["numel"]):
        quotient = linear
        offset = tensor["storage_offset_elements"]
        for size, stride in zip(reversed(shape), reversed(strides)):
            offset += (quotient % size) * stride
            quotient //= size
        require(0 <= width*offset <= len(physical)-width, "observed-storage-bound", path=path)
        copied.extend(physical[width*offset:width*offset+width])
    require(bytes(copied) == logical, "logical-from-recorded-physical", path=path)
    words = [int.from_bytes(logical[i:i+width], "little") for i in range(0, len(logical), width)]
    require(words == tensor["binary_words"] and all(type(v) is int and 0 <= v < (1 << (8*width))
            for v in tensor["binary_words"]), "exact-recorded-integral-words", path=path)

def check_primitive(value, path):
    if value is None or type(value) in (bool, int, str):
        return
    if isinstance(value, list):
        for i, item in enumerate(value):
            check_primitive(item, path+"/"+str(i))
        return
    require(isinstance(value, dict), "primitive-schema", path=path)
    if set(value) == {"tensor"}:
        check_tensor(value["tensor"], path+"/tensor")
    elif set(value) == {"double_bits"}:
        require(type(value["double_bits"]) is int and 0 <= value["double_bits"] < (1 << 64),
                "primitive-double-bits", path=path)
    else:
        # Unexpected Python objects remain an explicit unsupported-observation
        # blocker in the native layer, while the original reference is preserved.
        require(set(value) == {"type", "diagnostic_repr"} and
                all(isinstance(v, str) for v in value.values()),
                "diagnostic-primitive-schema", path=path)

def check_node(node, depth, path):
    if node is None:
        return
    keys = {"kind"} | ({"next_edges"} if depth else set())
    if node.get("kind") == "AccumulateGrad":
        keys.add("variable")
    require(isinstance(node, dict) and set(node) == keys and isinstance(node["kind"], str),
            "node-fields", path=path)
    if "variable" in node:
        check_tensor(node["variable"], path+"/variable")
    if depth:
        require(isinstance(node["next_edges"], list), "node-next-edges", path=path)
        for i, edge in enumerate(node["next_edges"]):
            require(set(edge) == {"output_nr", "node"} and type(edge["output_nr"]) is int
                    and edge["output_nr"] >= 0, "edge-schema", path=path)
            check_node(edge["node"], depth-1, path+"/edge/"+str(i))

def check_snapshot(snapshot, states, path):
    require(isinstance(snapshot, dict) and set(snapshot) == SNAPSHOT_KEYS,
            "snapshot-fields", path=path)
    names = snapshot["tensor_getter_order"]
    require(isinstance(names, list) and len(names) == len(set(names)) and
            all(isinstance(name, str) and name for name in names), "snapshot-order", path=path)
    for field in ("tensors", "saved_getters_after_tensor_getters", "edge_getters",
                  "edges_after_all_tensor_getters"):
        require(set(snapshot[field]) == set(names), "snapshot-complete-name-set", field=field, path=path)
    for name in names:
        tensor = snapshot["tensors"][name]
        require(set(tensor) == {"before_grad_fn_getter", "grad_fn_getter",
                               "requires_grad_after_grad_fn_getter", "is_leaf_after_grad_fn_getter",
                               "retains_grad", "gradient"}, "tensor-getter-fields", path=path)
        check_tensor(tensor["before_grad_fn_getter"], path+"/"+name+"/before")
        require(type(tensor["requires_grad_after_grad_fn_getter"]) is bool,
                "requires-after-getter", path=path)
        for field in ("grad_fn_getter", "is_leaf_after_grad_fn_getter", "retains_grad", "gradient"):
            capture = tensor[field]
            check_capture(capture, path+"/"+name+"/"+field)
            suffix = ({"node"} if field == "grad_fn_getter" else
                      {"tensor"} if field == "gradient" else {"value"}) if capture["accepted"] else set()
            require(set(capture) == {"accepted", "outcome", "error", "warnings"} | suffix,
                    "getter-capture-fields", field=field, path=path)
            if capture["accepted"]:
                if field == "grad_fn_getter":
                    check_node(capture["node"], 4, path+"/"+name+"/fn")
                elif field == "gradient":
                    check_tensor(capture["tensor"], path+"/"+name+"/gradient")
                else:
                    require(type(capture["value"]) is bool, "getter-bool", path=path)
        check_capture(snapshot["edge_getters"][name], path+"/"+name+"/edge-getter")
        require(set(snapshot["edge_getters"][name]) == {"accepted", "outcome", "error", "warnings"},
                "edge-getter-fields", path=path)
        saved = snapshot["saved_getters_after_tensor_getters"][name]
        require(isinstance(saved, dict) and list(saved) == sorted(saved),
                "Saved-getter-order", path=path)
        for key, capture in saved.items():
            require(key.startswith("_saved_"), "Saved-getter-name", path=path)
            check_capture(capture, path+"/"+name+"/"+key)
            expected_keys = {"accepted", "outcome", "error", "warnings"} | (
                {"value"} if capture["accepted"] else set())
            require(set(capture) == expected_keys, "Saved-capture-fields", path=path)
            if capture["accepted"]:
                check_primitive(capture["value"], path+"/"+name+"/"+key)
        for i, edge in enumerate(snapshot["edges_after_all_tensor_getters"][name]):
            require(set(edge) == {"output_nr", "node", "matches_live_current_grad_fn"} and
                    type(edge["output_nr"]) is int and edge["output_nr"] >= 0,
                    "snapshot-edge-schema", path=path)
            check_node(edge["node"], 4, path+"/"+name+"/edge"+str(i))
            matches = edge["matches_live_current_grad_fn"]
            require(isinstance(matches, list) and len(matches) == len(set(matches)) and
                    set(matches) <= set(names), "edge-identity-names", path=path)
    pairs = [a+"|"+b for a, b in itertools.combinations(names, 2)]
    require(list(snapshot["relations"]) == pairs, "all-live-pair-relations", path=path)
    for pair, relations in snapshot["relations"].items():
        require(set(relations) == {"same_Python_object", "same_Tensor", "same_Storage",
                                   "same_current_Version_value"} and
                all(type(value) is bool for value in relations.values()),
                "relation-fields", path=path)
        # The wire has Tensor ownership, not arbitrary Python wrapper counts.
        require(relations["same_Python_object"] == relations["same_Tensor"],
                "unsupported-Python-wrapper-multiplicity", path=path, pair=pair)
        a, b = pair.split("|")
        left = snapshot["tensors"][a]["before_grad_fn_getter"]
        right = snapshot["tensors"][b]["before_grad_fn_getter"]
        require(relations["same_Tensor"] == (left["tensor_identity"] == right["tensor_identity"])
                and relations["same_Storage"] == (left["storage_identity"] == right["storage_identity"]),
                "relation-real-identities", path=path)
    require(isinstance(snapshot["expired"], dict) and
            all(isinstance(k, str) and type(v) is bool for k, v in snapshot["expired"].items()),
            "Weak-observation-fields", path=path)
    require(isinstance(snapshot["tensor_weak_alive"], dict) and
            all(isinstance(k, str) and type(v) is bool for k, v in snapshot["tensor_weak_alive"].items()),
            "Tensor-weak-observation-fields", path=path)
    require(snapshot["state"] in states, "snapshot-full-state", path=path)

def admit_provenance(data, lock, pip):
    provenance = data["oracle_provenance"]
    expected = lock["oracle"]
    require(provenance["status"] == "PASS" and provenance["expected"] == expected and
            provenance["metadata_error"] is None and provenance["lock_sha256"] == LOCK_SHA and
            provenance["release_source_equivalence"] == lock["release_source_equivalence"],
            "oracle-lock-complete")
    checks, observed = provenance["checks"], provenance["observed"]
    require(set(checks) == CHECK_NAMES and all(v is True for v in checks.values()), "eleven-checks")
    require(observed["python"]["implementation"] == expected["python"]["implementation"] and
            observed["python"]["version"] == expected["python"]["version"] and
            isinstance(observed["python"]["full_version"], str) and observed["python"]["full_version"],
            "actual-python")
    require(observed["platform"] == expected["platform"] and observed["version"] == expected["version"]
            and observed["git_commit"] == expected["git_commit"] and
            observed["backend_versions"] == expected["backend_versions"] and
            observed["distribution_version"] == expected["version"], "actual-installed-build")
    wheel = expected["wheel"]
    direct = {"url": wheel["url"], "archive_info": {
        "hash": "sha256="+wheel["sha256"], "hashes": {"sha256": wheel["sha256"]}}}
    require(observed["direct_url"] == direct, "complete-PEP610-origin")
    records = [row for row in pip["install"] if row.get("metadata", {}).get("name", "").lower() == "torch"]
    require(len(records) == 1, "single-Torch-install-record")
    installed = records[0]
    require(installed["requested"] is True and installed["metadata"]["version"] == expected["version"]
            and installed["download_info"] == direct, "complete-wheel-install-origin")
    wanted_report = {"path": expected["install_report"], "pip_version": pip.get("pip_version"),
                     "download_info": installed["download_info"],
                     "metadata_name": installed["metadata"]["name"],
                     "metadata_version": installed["metadata"]["version"],
                     "requested": installed["requested"]}
    require(observed["install_report"] == wanted_report, "complete-observed-install-report")
    return {"all_eleven_recomputed": True, "installed_distribution_and_full_origin_compared": True}

def admit_reference(binding_path, binding_sha256, inputs):
    require(re.fullmatch("[0-9a-f]{64}", binding_sha256) is not None, "actual-reference-binding-pin")
    binding_raw, _ = file_bytes(binding_path, binding_sha256, inputs)
    binding = json.loads(binding_raw)
    required = {"schema", "status", "actual", "reference_source_manifest",
                "parent_reference_manifest", "integral_source_manifest", "external_repo_files"}
    require(set(binding) == required and
            binding["schema"] == "heptatorch.sum-integral.actual-reference-binding.v1" and
            binding["status"] == "ACTUAL_REFERENCE_BOUND",
            "future-reference-placeholder-cannot-execute")
    local = {}
    def read_pin(pin, label):
        require(isinstance(pin, dict) and set(pin) == {"path", "bytes", "sha256", "mode"} and
                isinstance(pin["path"], str) and re.fullmatch("[0-9a-f]{64}", pin["sha256"]) is not None,
                "complete-real-reference-file-pin", label=label)
        raw, record = file_bytes(pin["path"], pin["sha256"], inputs)
        require(record == pin, "original-reference-full-byte-mode", label=label)
        local[record["path"]] = (raw, record)
        return raw, record

    actual_raw, actual_record = read_pin(binding["actual"], "actual")
    require(actual_record["sha256"] == REFERENCE_SHA and actual_record["bytes"] == 4586123 and
            actual_record["mode"] == 0o600, "immutable-original-actual24-bytes-and-mode")
    packages = {}
    for key, fixed, schema, count, mapping in [
        ("reference_source_manifest", MANIFEST_SHA,
         "heptatorch.sum-integral.reference24-source-manifest.v1", 8, False),
        ("parent_reference_manifest", "7db1e860e6387a0d48b98769eb9f124211a90b92bfb62a07e55eb294ab4ef780",
         "heptatorch.sum-dims-reference32-source-manifest.v1", 38, False),
        ("integral_source_manifest", "cbdb6b7331f1d4f4cf2e1d88cb9306cc17875d9051feca47c958646f04dec6a6",
         "heptatorch.sum-integral.source-handoff.v1", 26, True),
    ]:
        raw, record = read_pin(binding[key], key)
        require(record["sha256"] == fixed, "frozen-reference-package", label=key)
        package = json.loads(raw)
        require(package["schema"] == schema and len(package["files"]) == count,
                "complete-reference-source-package", label=key)
        root = Path(record["path"]).parent
        entries = package["files"].items() if mapping else ((e["path"], e) for e in package["files"])
        members = {}
        for name, pin in entries:
            rel = PurePosixPath(name)
            require(not rel.is_absolute() and ".." not in rel.parts and str(rel) == name,
                    "safe-reference-source-member", member=name)
            value, meta = read_pin({"path": str((root/name).resolve()),
                **{k:pin[k] for k in ("bytes", "sha256", "mode")}}, key+"/"+name)
            require(name not in members, "unique-reference-source-member")
            members[name] = (value, meta)
        packages[key] = members
    own, parent, integral = (packages[k] for k in
        ("reference_source_manifest", "parent_reference_manifest", "integral_source_manifest"))
    require(own["pytorch_sum_integral_probe.py"][1]["sha256"] == PROBE_SHA and
            own["case-contract.json"][1]["sha256"] == CONTRACT_SHA and
            own["case-contract.json"][0] == integral["case-contract.json"][0],
            "unchanged24-case-contract")
    contract = json.loads(own["case-contract.json"][0])
    require(contract["core_case_count"] == 24 and len(contract["cases"]) == 24 and
            [x["id"] for x in contract["cases"]] == list(range(24)) and
            all(x["expected_numeric_output"] is None and x["expected_error_text"] is None
                for x in contract["cases"]), "all24-input-only-cases")
    primary = json.loads(parent["primary-sources.json"][0])
    extra_primary = json.loads(own["integral-primary-sources.json"][0])
    require(primary["commit"] == extra_primary["commit"] == UPSTREAM and
            len(primary["files"]) == 12 and len(extra_primary["files"]) == 6,
            "complete-fixed-primary-source-sets")
    for members, index, prefix in ((parent, primary, "upstream/"), (integral, extra_primary, "")):
        for name, pin in index["files"].items():
            raw, meta = members[prefix+name]
            require(meta["bytes"] == pin["bytes"] and meta["sha256"] == pin["sha256"] and
                    hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == pin["git_blob_sha1"],
                    "full-primary-SHA-and-Git-blob", path=name)
    external = binding["external_repo_files"]
    require(isinstance(external, list) and len(external) == 2 and
            {p["sha256"] for p in external} == {PIP_SHA, INVENTORY_SHA},
            "exact-two-original-repo-inputs")
    for i, pin in enumerate(external):
        read_pin(pin, "external"+str(i))

    data = json.loads(actual_raw)
    require(data["schema"] == "heptatorch.sum-integral.reference24.v1" and data["status"] == "OBSERVED" and
            data["cases"] == data["planned_cases"] == 24 and len(data["rows"]) == 24,
            "complete24-actual-reference")
    require(data["probe_sha256"] == PROBE_SHA and data["case_contract_sha256"] == CONTRACT_SHA and
            data["source_manifest_sha256"] == MANIFEST_SHA and
            data["bound_parent_reference_manifest_sha256"] == binding["parent_reference_manifest"]["sha256"] and
            data["bound_integral_source_manifest_sha256"] == binding["integral_source_manifest"]["sha256"] and
            data["primary_source_ref"] == UPSTREAM and data["primary_source_pins"] == primary["files"] and
            data["additional_integral_primary_sources"] == extra_primary and
            data["primary_files_read_and_sha256_gitblob_verified"] is True,
            "all-actual-original-source-bindings")
    require(data["case_plan"] == contract["cases"] and data["probe_error_count"] == 0 and
            data["setup_error_count"] == 0 and not data["probe_errors"], "no-setup-or-probe-omission")
    require(data["torch_executed"] is True and data["native_executed"] is False and
            data["compiler_executed"] is False and data["native_qualified"] is False and
            data["closed_schema_count"] == 0 and data["pytorch_api_denominator"] == 2590 and
            data["project_gates_remain_hold"] is True and data["full_pytorch_rewrite_complete"] is False,
            "reference-not-native-or-schema-qualification")
    wanted_env = {"deterministic_algorithms": True, "deterministic_fill": True,
                  "grad_enabled": True, "num_threads": 1, "cpu_capability": "AVX512"}
    require(data["num_threads"] == 1 and data["cpu_capability"] == "AVX512" and
            data["environment_before"] == data["environment_after"] == wanted_env and
            data["environment_restored_within_probe"] is True and data["original_outer_rng_restored"] is True,
            "fixed-build-environment-and-full-RNG-restore")
    require(isinstance(data["build_configuration"], str) and data["build_configuration"],
            "actual-build-configuration")
    provenance = admit_provenance(data, json.loads(parent["inputs/pytorch-oracle-lock.json"][0]),
                                  json.loads(parent["inputs/pytorch-install.json"][0]))
    before, after = data["inputs_before"], data["inputs_after"]
    require(before == after and data["source_files_unchanged"] is True and not data["changed_inputs"],
            "every-original-input-unchanged")
    declared = {x["path"]: x for x in before}
    require(len(declared) == len(before), "unique-actual-input-records")
    expected_records = {name:record for name, (_,record) in local.items() if name != actual_record["path"]}
    require(declared == expected_records, "complete-input-set-and-original-mode-byte-equality")
    states = data["states"]
    require(isinstance(states, dict) and states and data["unique_complete_states"] == len(states),
            "complete-state-inventory")
    for key, state in states.items():
        raw = bytes.fromhex(state["hex"])
        require(set(state) == {"bytes", "hex"} and state["bytes"] == len(raw) == 5056 and sha(raw) == key,
                "complete5056-RNG-bytes")
    operations = {"attempted": 0, "succeeded": 0, "raised": 0}
    backwards = dict(operations)
    targets = {"attempted": 0, "accepted": 0, "raised": 0, "not_attempted": 0}
    snapshot_count = 0
    for index, (row, spec) in enumerate(zip(data["rows"], contract["cases"])):
        require(all(row[key] == value for key,value in spec.items()) and
                row["index"] == index == spec["id"] and row["name"] == spec["label"] and
                row["status"] == "OBSERVED" and row["setup_error"] is False and row["probe_error"] is None,
                "immutable-integral-case-inputs-and-status", index=index)
        require(row["state_before_setup"] in states and row["state_after"] in states,
                "case-full-RNG", index=index)
        target = [x for x in row["events"] if x["label"] == "sum_dim_IntList"]
        require(len(target) == 1 and row["target_attempted"] is True and
                target[0]["accepted"] is row["target_accepted"], "one-real-sum-target", index=index)
        targets["attempted"] += 1
        targets["accepted" if row["target_accepted"] else "raised"] += 1
        labels = ["construct_backing", "construct_strided_input", "sum_dim_IntList"]
        if row["target_accepted"]:
            labels += ["result_requires_grad_true", "construct_explicit_integer_seed",
                       "backward_integer_result", "hold_result"]
        labels += ["drop_input", "drop_backing"]
        if row["target_accepted"]:
            labels += ["drop_result", "drop_seed", "drop_held_result"]
        require([x["label"] for x in row["events"]] == labels,
                "complete-recipe-event-order-no-filter", index=index)
        weak_names, tensor_weak_names = [], []
        publications = {"construct_backing":"backing", "construct_strided_input":"input",
                        "sum_dim_IntList":"result", "construct_explicit_integer_seed":"seed",
                        "hold_result":"held_result"}
        for number, event in enumerate(row["events"]):
            require(list(event["before"]["expired"]) == weak_names and
                    list(event["before"]["tensor_weak_alive"]) == tensor_weak_names,
                    "complete-before-weak-name-inventory", index=index, event=number)
            if event["accepted"] and event["label"] in publications:
                name = publications[event["label"]]
                weak_names.append(name+"_storage")
                tensor_weak_names.append(name+"_tensor")
            require(list(event["after"]["expired"]) == weak_names and
                    list(event["after"]["tensor_weak_alive"]) == tensor_weak_names,
                    "complete-after-weak-name-inventory", index=index, event=number)
            path = "case%02d/event%03d/%s" % (index, number, event["label"])
            check_capture(event, path)
            for side in ("before", "after"):
                check_snapshot(event[side], states, path+"/"+side)
                snapshot_count += 1
            if event["accepted"]:
                require("returned" in event, "successful-return-record", path=path)
                check_primitive(event["returned"], path+"/return")
                if isinstance(event["returned"], dict) and "tensor" in event["returned"]:
                    require(set(event["returned_is_existing"]) == set(event["before"]["tensor_getter_order"]) and
                            all(type(v) is bool for v in event["returned_is_existing"].values()),
                            "returned-object-complete-relations", path=path)
            else:
                require("returned" not in event and "returned_is_existing" not in event,
                        "no-invented-return-after-error", path=path)
            operations["attempted"] += 1
            operations["succeeded" if event["accepted"] else "raised"] += 1
            if event["label"].startswith("backward_"):
                backwards["attempted"] += 1
                backwards["succeeded" if event["accepted"] else "raised"] += 1
        check_snapshot(row["before_final_drops"], states, "case%02d/before-final" % index)
        snapshot_count += 1
        require(list(row["final_expired"]) == list(row["before_final_drops"]["expired"]) == weak_names and
                list(row["final_tensor_weak_alive"]) == list(row["before_final_drops"]["tensor_weak_alive"]) == tensor_weak_names and
                all(type(v) is bool for v in row["final_expired"].values()) and
                all(type(v) is bool for v in row["final_tensor_weak_alive"].values()),
                "actual-final-weak-observations", index=index)
        require(row["events"][-1]["after"]["tensor_getter_order"] == [] and
                row["before_final_drops"]["tensor_getter_order"] == [],
                "all-final-public-roots-dropped", index=index)
    require(operations == data["operation_totals"] and backwards == data["backward_totals"] and
            targets == data["target_totals"] and targets["attempted"] == 24,
            "actual-totals-recomputed-not-guessed")
    return data, contract, {"status": "ADMITTED_ACTUAL_REFERENCE_ONLY", "case_count": 24,
        "snapshots_checked": snapshot_count, "operation_totals": operations, "backward_totals": backwards,
        "target_totals": targets, "all_input_records": len(expected_records),
        "source_payloads": [8,38,26], "primary_sources": [12,6], "provenance": provenance,
        "reference_sha256": sha(actual_raw), "actual_reference_binding_sha256": binding_sha256,
        "native_executed_here": False, "Torch_executed_here": False}
