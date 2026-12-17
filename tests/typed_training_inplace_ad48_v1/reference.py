"""Original complete48-row model and physical reader on the actual fresh H capture."""
import ast
import json
from pathlib import Path
import types
import binding as b
import derive

OLD = "tests/rankn_inplace_logical_ad_discovery_v2/model_v1/read_model.py"
OLD_SHA = "7cfed00195d0a120f6276dd6bb759e6047956172c6e28738a91d96125caa85d7"
REFERENCE = Path("/tmp/HeptaTorch-common2778-H-inplace-references-v2/AD48")
CONTROL = REFERENCE.with_name("AD48-control")
SOURCE_ROOT = Path("/tmp/HeptaTorch-common2778-desktop-discovery-source-v1/HeptaTorch")
ACTUAL_SOURCE = SOURCE_ROOT / "tests/rankn_inplace_logical_ad_discovery_v2"
P8 = Path("/tmp/HeptaTorch-common2778-desktop-oracle-v8/verification/report.json")
P8_PIN = dict(bytes=70046, sha256="1cbd1fea1d675b2bad8b0a9ea6675ccad977d32f00407161b880970f42bf06f8")


def custody_paths():
    report = json.loads(b.read(REFERENCE / "report.json", "06cd4b2d660d44959da096cc74a6fc5966bb2450dd4ba2513d470ff297d64214"))
    paths = {REFERENCE / "report.json", P8, SOURCE_ROOT / "derivation.json", SOURCE_ROOT.parent / "source-preflight.json"}
    paths.update(REFERENCE / name for name in report["outputs"])
    paths.update(Path(path) for path in report["physical_sources_before"])
    paths.update(p for p in CONTROL.rglob("*") if p.is_file())
    return paths


def source_proof():
    preparation = SOURCE_ROOT.parent / "source-preflight.json"
    derivation = SOURCE_ROOT / "derivation.json"
    b.need(b.identity(preparation) == dict(bytes=24051, sha256="e46cdc74c270a5041f8e94e5074f9f61cdd686d30673fe77be1790dee4f4f312"), "entire actual fresh source preparation")
    b.need(b.identity(derivation) == dict(bytes=8506, sha256="47b0b2f7258b26fbb1cbca8020c661036a786c4aa4bad2606d6ebb7e3651f1d8"), "entire actual source relocation")
    pre, changes = json.loads(b.read(preparation)), json.loads(b.read(derivation))
    b.need(pre["status"] == "PASS_FULL_ORIGINAL_SOURCE_INVERSES_AND_ALL_POPULATIONS_SOURCE_ONLY" and pre["changes"] == changes,
           "complete actual source report correspondence")
    b.need(changes["actual_root"] == str(SOURCE_ROOT) and changes["all_original_numeric_function_bodies_unchanged"] is True
           and changes["all_original_resource_predicates_unchanged"] is True and changes["qualification_transferred"] is False,
           "only explicit source relocation, no reference projection")
    b.need({p: b.identity(p) for p in pre["source_inputs"]} == pre["source_inputs"], "all real original source-preflight input files")
    proofs, originals = {}, {}
    for relative, row in changes["changes"].items():
        old = SOURCE_ROOT.parent / "originals" / relative
        current = SOURCE_ROOT / relative
        raw = b.read(old)
        b.need(derive.pin(raw) == row["original"] and b.identity(current) == row["effective"], "whole original/effective collector source")
        effective, proof = derive.apply(raw, [(a, z, 1) for a, z in row["edits"]], relative)
        b.need(effective.encode() == b.read(current), "entire actual H file reconstructed")
        def definitions(text):
            return [ast.dump(n, include_attributes=False) for n in ast.parse(text).body
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        b.need(definitions(raw) == definitions(effective) and row["all_function_class_bodies_unchanged"] is True,
               "every original collector function/class body unchanged")
        proofs[relative], originals[relative] = proof, raw
    for old_path, row in changes["all_nine_original_captured_inputs_preserved"].items():
        b.need(b.identity(row["actual"]) == row["effective"], "whole explicitly relocated old dependency " + old_path)
    return originals, dict(complete_source_preflight=pre, complete_source_derivation=changes, complete_source_inverses=proofs)


def model_module(resource_original=None):
    raw = b.read(b.ROOT / OLD, OLD_SHA)
    edits = [
        ('REFERENCE = Path("/tmp/HeptaTorch-inplace-logical-ad-reference-v2")', 'REFERENCE = _ACTUAL_REFERENCE', 1),
        ('CONTROL = Path("/tmp/HeptaTorch-inplace-logical-ad-reference-control-v2")', 'CONTROL = _ACTUAL_CONTROL', 1),
        ('REPORT_SHA = "1ae4c32a47bd434ac3e36cb9f20e0ab5ff32fd8e6f5bd03e5a04a6cc7c57c3f7"',
         'REPORT_SHA = "06cd4b2d660d44959da096cc74a6fc5966bb2450dd4ba2513d470ff297d64214"', 1),
        ('RAW_SHA = "2429d14aa6b529ed63c83708eebed7feb3a1f9a0eff8cdffc566189ce1770a83"',
         'RAW_SHA = "2e627d2e54b8ce77a19ef480c0ea0fbacf7f6e30fac82c3637ffa5f79032fa12"', 1),
        ('PROCESS_SHA = "89aa40494c95b62ef0f350f36b67c75a7c077aba86d433c9256b5bc2cda8779c"',
         'PROCESS_SHA = "25d3efea5ea5be2c154134721afdc61b8e74add1388b50742011b29078c25c82"', 1),
        ('dict(bytes=25599,sha256=REPORT_SHA)', 'dict(bytes=47031,sha256=REPORT_SHA)', 1),
        ('dict(bytes=129387,sha256=RAW_SHA)', 'dict(bytes=129336,sha256=RAW_SHA)', 1),
        ('dict(bytes=1144,sha256=PROCESS_SHA)', 'dict(bytes=1223,sha256=PROCESS_SHA)', 1),
        ('exact(len(report["physical_sources_before"]),10,"all ten frozen sources")',
         'exact(len(report["physical_sources_before"]),28,"all twenty-eight actual H frozen sources")', 1),
        ('"/tmp/HeptaTorch-inplace-logical-ad-discovery-source-v2/producer.py"',
         'str(_ACTUAL_SOURCE / "producer.py")', 1),
        ('source=Path("/tmp/HeptaTorch-inplace-logical-ad-discovery-source-v2")', 'source=_ACTUAL_SOURCE', 1),
        ('resource_raw=(source/"resource.py").read_text()', 'resource_raw=_H_RESOURCE_ORIGINAL.decode()', 1),
    ]
    effective, proof = derive.apply(raw, edits, "complete original48 model physical H binding")
    proof["unchanged_complete_definitions"] = derive.unchanged_definitions(raw, effective, {"reference_read"})
    module = types.ModuleType("ad48_entire_original_model")
    module.__file__ = str(b.ROOT / OLD)
    module._ACTUAL_REFERENCE, module._ACTUAL_CONTROL = REFERENCE, CONTROL
    module._ACTUAL_SOURCE, module._H_RESOURCE_ORIGINAL = ACTUAL_SOURCE, resource_original
    exec(compile(effective, str(b.ROOT / OLD), "exec"), module.__dict__)
    return module, proof


def read_reference(path):
    b.need(Path(path).absolute() == REFERENCE, "actual fixed H capture root; no relocated physical identity")
    originals, source = source_proof()
    module, inverse = model_module(originals["tests/rankn_inplace_logical_ad_discovery_v2/resource.py"])
    b.need(b.identity(P8) == P8_PIN, "entire original actual installation report")
    installation = json.loads(b.read(P8))
    b.need(installation["schema"] == "heptatorch.reference2778.complete-fixed-installation.v1"
           and installation["status"] == "PASS_COMPLETE_FIXED_ORACLE_INSTALLATION"
           and installation["fresh_install"] is True and installation["copied_old_environment"] is False
           and installation["full_wheel_crc_verified"] is True and installation["full_wheel_member_count"] == 13337
           and installation["immutable_installed_members"] == 12567, "whole actual P8 original installation predicates")
    cases, rows, report, process, resource = module.reference_read()
    summaries = [module.check_row(row, case) for case, row in zip(cases, rows, strict=True)]
    controls = module.corruption_controls(cases, rows)
    b.need(len(cases) == len(rows) == len(summaries) == 48 and len(controls) == 12, "all original48 and12 actual corruptions")
    b.need(sum(len(row["graph_events"]) for row in rows) == 288 and sum(len(row["backwards"]) for row in rows) == 384
           and sum(event["status"] == "error" for row in rows for event in row["backwards"]) == 96,
           "complete original graph/backward/Saved-refusal population")
    proof = dict(schema="heptatorch.typed2990.ad48.complete-fresh-reference.v1",
        status="PASS_ALL48_ORIGINAL_MODEL_AND_ACTUAL_H_PHYSICAL_REFERENCE", complete_model_inverse=inverse,
        complete_source_proof=source, complete_original_report=report, complete_original_process=process,
        complete_original_resource=resource, original_model_summaries=summaries, original_corruption_controls=controls,
        whole_original_installation_report=installation, current_three_loaded_files_and28_sources_physically_rechecked=True,
        numerical_or_native_qualification_transferred=False)
    return cases, rows, proof
