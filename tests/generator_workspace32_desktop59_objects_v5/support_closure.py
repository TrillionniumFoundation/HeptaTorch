"""Explicit support checkout closure derived from the complete original bootstrap package contracts."""
import hashlib
import json
from pathlib import Path

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw),
                git_blob_sha=hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest())

def load(path, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, "complete frozen original support closure")
    data = json.loads(raw)
    need(data["schema"] == "heptatorch.workspace32.original-bootstrap-support-closure.v1"
         and data["fixed_support_commit"] == "85e80dee5a72ec6d7dfd897b77e09555f8ca73d1",
         "original support commit retained")
    need(len(data["complete_original_manifests"]) == 7
         and len(data["original_primary_sources"]) == 6,
         "all seven original package lists and six exact parent build sources")
    need(data["original_primary_sources"]["tools/current_runtime/rankn_toolchain/bootstrap.py"]["sha256"]
         == "56aa4f1e61c4a33dc215ad0a6491e6a0542e1674ccb3797140f020c1c1e29ed4",
         "entire original twelve-phase bootstrap source")
    need(all(data[key] is False for key in ("original_59_CI_body_changed", "original_bootstrap_body_changed",
         "original_package_checks_changed", "original_full425_108_53_checks_changed")),
         "all original numerical, source and cold-pair predicates retained")
    return data

def derive(original, data):
    need(original == data["original_checkout_config"], "entire original support checkout plan")
    old = original["patterns"]
    need(old.count("/tools/\n") == 1, "one explicit broad tool-directory transport rule")
    new = old.replace("/tools/\n", "".join("/" + name + "\n" for name in data["complete_included_tool_families"]), 1)
    need(new == data["closure_patterns"], "whole exact support transport-only successor")
    current = dict(original, patterns=new)
    return current, dict(original_config=original, derived_config=current,
        original_patterns_sha256=sha(old.encode()), derived_patterns_sha256=sha(new.encode()),
        changed_rules=1, all_other_transport_patterns_unchanged=True,
        original_CI_and_bootstrap_sources_unchanged=True, original_package_checks_unchanged=True)

def declared_files(data):
    expected = {}
    def add(name, digest):
        path = Path(name)
        need(name and not path.is_absolute() and ".." not in path.parts and str(path) == name,
             "canonical complete original package member")
        need(len(digest) == 64 and all(c in "0123456789abcdef" for c in digest),
             "exact original full-source SHA256")
        need(name not in expected or expected[name] == digest, "all overlapping original package pins agree")
        expected[name] = digest
    for name, row in data["complete_original_manifests"].items():
        raw = row["content"].encode()
        need(pin(raw) == {key: row[key] for key in ("bytes", "sha256", "git_blob_sha")},
             "every entire frozen package-list byte")
        add(name, row["sha256"])
        for line in row["content"].splitlines():
            if not line or line.startswith("#"):
                continue
            digest, relative = line.split("  ", 1)
            add((Path(row["base"]) / relative).as_posix(), digest)
    record = data["complete_module_record"]
    add(record["path"], record["sha256"])
    for name, digest in record["packaged_tools_sha256"].items():
        add(name, digest)
    for name, row in data["original_primary_sources"].items():
        add(name, row["sha256"])
    return expected

def verify_files(root, data, selected, original, current):
    derived, proof = derive(original, data)
    need(derived == current, "same original support plan successor")
    expected = declared_files(data)
    need(set(expected) <= set(selected), "every original declared bootstrap input is present in the selected Git tree")
    pins = {}
    for name, wanted in sorted(expected.items()):
        raw = (root / name).read_bytes()
        need(sha(raw) == wanted, "entire original declared bootstrap input: " + name)
        current_pin = pin(raw)
        need(current_pin["git_blob_sha"] == selected[name]["blob"], "same actual complete fixed Git object")
        pins[name] = current_pin
    for name, row in data["complete_original_manifests"].items():
        need((root / name).read_bytes() == row["content"].encode(), "entire unmodified original package list")
    record = data["complete_module_record"]
    raw = (root / record["path"]).read_bytes()
    need(pin(raw) == {key: record[key] for key in ("bytes", "sha256", "git_blob_sha")}
         and json.loads(raw)["packaged_tools_sha256"] == record["packaged_tools_sha256"],
         "complete original module record and every declared authoring tool")
    for name, row in data["original_primary_sources"].items():
        need(pin((root / name).read_bytes()) == row, "all complete original parent builder bytes")
    return dict(proof, complete_original_declared_inputs=pins,
                declared_input_count=len(pins), original_manifest_count=7,
                original_module_record_whole_bytes=True, source_only_closure_check=True,
                original_bootstrap_execution_passed=False, original59_qualified=False)
