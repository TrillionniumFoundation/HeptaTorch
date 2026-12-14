#!/usr/bin/env python3
"""Exact source request and whole payload binding; no worker process is started."""
import hashlib
from pathlib import Path
import admission_io as io
import bootstrap

need = io.need
CONFIG_SCHEMA = "heptatorch.typed-vjp1555.producer-source-install-config.v1"
PAYLOAD_SCHEMA = "heptatorch.typed-vjp1555.complete-producer-source-payload.v1"
INTENT_SCHEMA = "heptatorch.typed-vjp1555.producer-source-exact-intent.v1"

def local(root, contract, name, inputs):
    return inputs.add(dict(path=str(root/name), **contract["files"][name]), body=True)

def configuration(root, contract, raw, contract_raw):
    value = io.parse(raw)
    need(set(value) == {"schema", "status", "paths", "python", "payload", "contract",
                        "complete_files", "source_resources", "source_request_key"}
         and value["schema"] == CONFIG_SCHEMA
         and value["status"] == "FROZEN_SOURCE_ONLY_INSTALLATION"
         and value["paths"] == contract["paths"] and value["python"] == contract["python"]
         and value["source_resources"] == contract["source_resources"]
         and value["source_request_key"] == contract["source_request_key"],
         "complete frozen SOURCE configuration, paths and original resource limits")
    need(value["contract"] == dict(io.identity(contract_raw), mode=0o600)
         and value["complete_files"] == len(contract["files"])+1,
         "one whole contract and every declared package member")
    io.pin(value["payload"])
    need(set(value["payload"]) == {"path", "bytes", "sha256", "git_blob_sha1", "mode"}
         and value["payload"]["path"] == contract["paths"]["payload"]
         and value["payload"]["mode"] == 0o600 and value["payload"]["bytes"] <= 16 << 20,
         "one bounded exact original source payload")
    return value

def expected_request(root, contract, config_raw, installer_raw):
    paths = contract["paths"]
    need(paths["package"] == str(root)
         and contract["source_resources"] == dict(timeout_seconds=600, cpu_quota_percent=100,
              memory_max_bytes=4*(1 << 30), env={}, Session_timeout_seconds=120),
         "unchanged source-only600/100/4GiB/env-empty/session120")
    return dict(host="ai395", executable=contract["python"]["path"],
        args=["-I", "-S", "-B", "-c", installer_raw.decode(), "--configuration", paths["configuration"],
              "--expected-configuration-sha256", io.identity(config_raw)["sha256"]],
        cwd=paths["repository"], env={}, idempotency_key=contract["source_request_key"],
        timeout_seconds=600, cpu_quota_percent=100, memory_max_bytes=4*(1 << 30))

def payload(root, contract, raw, contract_raw, inputs):
    value = io.parse(raw)
    need(set(value) == {"schema", "files"} and value["schema"] == PAYLOAD_SCHEMA,
         "complete textual source payload schema")
    expected = dict(contract["files"],
                    **{"source-contract.json": dict(io.identity(contract_raw), mode=0o600)})
    need(type(value["files"]) is dict and set(value["files"]) == set(expected),
         "exact whole payload set; no omitted or added member")
    for name, row in value["files"].items():
        io.relative(name)
        need(set(row) == {"text", "bytes", "sha256", "git_blob_sha1", "mode"}
             and type(row["text"]) is str and {key: row[key] for key in expected[name]} == expected[name],
             ("whole original member record", name))
        body = row["text"].encode()
        need(io.identity(body) == {key: row[key] for key in ("bytes", "sha256", "git_blob_sha1")}
             and inputs.known(root/name) == body, ("whole installed source equals payload bytes", name))
    return value

def attach(root, contract, inputs, config_raw, contract_raw):
    cfg = configuration(root, contract, config_raw, contract_raw)
    cfg_pin = dict(path=contract["paths"]["configuration"], mode=0o600, **io.identity(config_raw))
    need(inputs.add(cfg_pin, body=True) == config_raw, "whole actual configuration readback")
    payload_raw = inputs.add(cfg["payload"], body=True)
    payload(root, contract, payload_raw, contract_raw, inputs)
    installer_raw = local(root, contract, "installer.py", inputs)
    request = expected_request(root, contract, config_raw, installer_raw)
    intent_path = io.absolute(contract["paths"]["source_intent"])
    # Its full identity is fixed in this actual SOURCE ledger; the whole request
    # is independently reconstructed, and the later H authority binds it again.
    raw, observed = bootstrap.read(intent_path, maximum=1 << 20)
    need(observed["mode"] == 0o600 and observed["bytes"] > 0, "bounded complete source intent")
    pin = dict(path=str(intent_path), **observed)
    need(inputs.add(pin, body=True) == raw, "same full intent through the stable reader")
    intent = io.parse(raw)
    need(set(intent) == {"schema", "status", "launch_state", "request",
                        "request_canonical_sha256", "Session_timeout_seconds", "actual_native"}
         and intent["schema"] == INTENT_SCHEMA
         and intent["status"] == "DRAFT_EXACT_SOURCE_REQUEST_REQUIRES_ROOT_APPROVAL"
         and intent["launch_state"] == "NOT_LAUNCHED" and intent["actual_native"] is None
         and intent["Session_timeout_seconds"] == 120 and intent["request"] == request
         and intent["request_canonical_sha256"] == hashlib.sha256(io.canonical(request)).hexdigest(),
         "whole original exact request, not a script-path-only binding")
    return dict(configuration=cfg, configuration_pin=cfg_pin, payload_pin=cfg["payload"],
        intent_pin=pin, intent=intent, request=request,
        request_canonical_sha256=intent["request_canonical_sha256"])
