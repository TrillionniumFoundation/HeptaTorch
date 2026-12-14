#!/usr/bin/env python3
"""Read the complete actual fixed24 SOURCE lineage; never start its Oracle."""
from pathlib import Path
import hashlib
import admission_io as io
import authority

need = io.need
SOURCE_ROLES = ("source_report", "source_proof", "source_manifest", "source_controls",
                "source_H", "root_SOURCE_review")

def local(root, contract, name, inputs):
    return inputs.add(dict(path=str(root/name), **contract["files"][name]), body=True)

def declared(c, contract_raw):
    root = Path(c["paths"]["package"])
    result = {str(root/name): dict(path=str(root/name), **pin)
              for name, pin in c["local_inputs"].items()}
    result[str(root/"reference-contract.json")] = dict(
        path=str(root/"reference-contract.json"), mode=0o600, **io.identity(contract_raw))
    for path, pin in c["external_sources"].items():
        need(path not in result, "one original reference source path")
        result[path] = dict(path=path, **pin)
    need(len(result) == 35 and len(c["local_inputs"]) == 24
         and len(c["external_sources"]) == 10, "the complete original25 plus10 source domain")
    return result

def admit(root, contract, inputs, spec, activation_pin):
    contract_raw = local(root, contract, "reference-source-contract.json", inputs)
    need(io.identity(contract_raw) == spec["original_contract"], "unchanged original54 static contract")
    retained = io.module(root/"retained_reference_admission.py", "vjp1555_retained_reference_admission",
                         contract["files"]["retained_reference_admission.py"], inputs)
    c = retained.contract(io.parse(contract_raw))
    need(c["source_request"] == spec["source_request"]
         and hashlib.sha256(io.canonical(c["source_request"])).hexdigest() ==
             spec["source_request_canonical_sha256"], "one whole original SOURCE request")
    need(activation_pin["path"] == c["paths"]["activation"] == spec["external_paths"]["activation"]
         and activation_pin["mode"] == 0o600, "only the predeclared actual activation")
    activation_raw = inputs.add(activation_pin, body=True)
    active = retained.activation(io.parse(activation_raw), io.identity(contract_raw))
    source_root = Path(c["paths"]["source_output"])
    role_paths = dict(source_report=str(source_root/"report.json"),
        source_proof=str(source_root/"source-input-proof.json"),
        source_manifest=str(source_root/"source-input-manifest.json"),
        source_controls=str(source_root/"source-controls.json"),
        source_H=spec["external_paths"]["source_H"],
        root_SOURCE_review=spec["external_paths"]["root_SOURCE_review"])
    bodies = {}
    for role in SOURCE_ROLES:
        actual = active[role]
        need(actual["path"] == role_paths[role] and actual["mode"] == 0o600,
             ("the exact original SOURCE physical role", role))
        row = dict(io.physical(actual), git_blob_sha1=actual["git_blob_sha1"])
        bodies[role] = inputs.add(row, body=True)
    report = io.parse(bodies["source_report"]); proof = io.parse(bodies["source_proof"])
    manifest = io.parse(bodies["source_manifest"]); controls = io.parse(bodies["source_controls"])
    source_bind = retained.bind_actual_source(c["paths"]["package"], c, contract_raw, activation_raw)
    actual_source = spec["actual_reference_SOURCE"]
    need(actual_source["source_only"] is True and actual_source["Oracle_executed"] is False
         and io.identity(bodies["source_H"]) == actual_source["authority"]
         and io.identity(bodies["root_SOURCE_review"]) == actual_source["root_review"],
         "the exact complete actual18421 SOURCE authority, without Oracle credit")
    for role, key in (("source_report", "report"), ("source_proof", "proof"),
                      ("source_manifest", "manifest"), ("source_controls", "controls")):
        fixed = actual_source["physical"][key]
        need(fixed["path"] == role_paths[role] and fixed["mode"] == 0o600
             and io.identity(bodies[role]) == {name: fixed[name] for name in
                  ("bytes", "sha256", "git_blob_sha1")},
             ("whole independently captured18421 SOURCE body", role))
    need(actual_source["physical"]["contract"]["path"] == c["paths"]["package"]+"/reference-contract.json"
         and io.identity(contract_raw) == {name: actual_source["physical"]["contract"][name]
                                          for name in ("bytes", "sha256", "git_blob_sha1")},
         "the exact actual18421 contract remains the complete original static contract")
    stdout, original_H = authority.admit(bodies["source_H"], spec["source_request"],
                                         actual_source["job_id"])
    need(io.parse(stdout) == report, "complete actual SOURCE stdout and whole physical report")
    expected = declared(c, contract_raw); source_only = dict(expected)
    for row in spec["source_C"]:
        need(row["path"] not in source_only, "all four original SOURCE staging inputs are distinct")
        source_only[row["path"]] = row
    need(set(manifest) == set(source_only) and len(manifest) == 39
         and report["complete_source_input_count"] == proof["complete_source_input_count"] == 39
         and report["local_sources"] == proof["local_sources"] == 24
         and report["external_sources"] == proof["external_sources"] == 10,
         "all39 exact original SOURCE inputs, never a count-only admission")
    output_files = {Path(role_paths[role]).relative_to(source_root).as_posix():
                    {key: active[role][key] for key in ("bytes", "sha256", "git_blob_sha1", "mode")}
                    for role in SOURCE_ROLES[:4]}
    for path, pin in source_only.items():
        old = manifest[path]
        need(all(old[key] == pin[key] for key in pin), ("whole original SOURCE input pin", path))
        raw = inputs.add(pin, body=True)
        name = "source-inputs/"+pin["sha256"]+".bin"
        snapshot_pin = dict(path=str(source_root/name), bytes=pin["bytes"],
                            sha256=pin["sha256"], git_blob_sha1=pin["git_blob_sha1"], mode=0o400)
        need(inputs.add(snapshot_pin, body=True) == raw, "complete original SOURCE snapshot bytes")
        output_files[name] = {key: snapshot_pin[key] for key in
                              ("bytes", "sha256", "git_blob_sha1", "mode")}
    io.manifest(source_root, output_files, inputs)
    py = spec["source_python"]; py_pin = {key: py[key] for key in ("path", "bytes", "sha256", "mode")}
    inputs.add(py_pin)
    need(all(proof["source_interpreter"][key] == py_pin[key] for key in py_pin)
         and report["source_interpreter"] == proof["source_interpreter"],
         "complete original SOURCE interpreter identity, without historical inode reassignment")
    need(report["source_rejections"] == controls["rejection_count"] == 9
         and report["actual_reference_result"] is None and report["root_SOURCE_review"] is None,
         "all original9 SOURCE refusals and no future result in static SOURCE output")
    for key in ("original_HIA_model_replayed", "Torch_executed", "compiler_executed",
                "native_executed", "HIA_executed"):
        need(proof[key] is False, ("the actual SOURCE-only proof boundary", key))
    return dict(contract=c, contract_raw=contract_raw, original_activation=active,
        activation_raw=activation_raw, source_bind=source_bind, source_sources=expected,
        summary=dict(original_H=original_H, source_contract=io.identity(contract_raw),
            activation=io.identity(activation_raw), exact_original_SOURCE_inputs=39,
            source_outputs_and_snapshots=len(output_files), original9_SOURCE_refusals=True,
            complete_SOURCE_snapshots_verified=True,
            root_review=io.identity(bodies["root_SOURCE_review"])))
