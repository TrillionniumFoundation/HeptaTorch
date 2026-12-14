#!/usr/bin/env python3
"""Materialize the explicitly reviewed product v2-to-v3 delta without running product code."""
import argparse
import hashlib
import os
from pathlib import Path
import sys
import traceback
import types

_COMMON_SHA = "1a3cf6de929a259cbbd7896f96607be4cdbd605ae3fe20b899bf6c1265824afb"
HERE = Path(__file__).resolve().parent
common_raw = (HERE / "ci_common.py").read_bytes()
if hashlib.sha256(common_raw).hexdigest() != _COMMON_SHA:
    raise RuntimeError("complete CI utility identity")
C = types.ModuleType("heptatorch_ci_common")
exec(compile(common_raw, str(HERE / "ci_common.py"), "exec"), C.__dict__)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, required=True)
    parser.add_argument("--lock-sha256", required=True)
    parser.add_argument("--base-package", type=Path, required=True)
    parser.add_argument("--base-auxiliary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    C.need(sys.platform == "linux" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and sys.flags.optimize == 0, "isolated independent CPython3.12")
    output = C.fresh_directory(args.output)
    state = dict(schema="heptatorch.own1565.ci-product-v3-materialization.v1",
                 status="STARTED", product_revision="dual-closure-v3",
                 environment_derivation_applied=False, HIA_executed=False,
                 SOURCE_executed=False, compiler_executed=False, native_executed=False, Torch_executed=False)
    C.save(output, "initial-product.json", state)
    try:
        lock_raw, lock_info = C.regular(args.lock, {"sha256": args.lock_sha256},
                                        keep=True, single_link=True, maximum=1048576)
        lock = C.decode(lock_raw)
        C.need(lock["schema"] == "heptatorch.own1565.ci-product-v3-lock.v1"
               and lock["product_revision"] == "dual-closure-v3"
               and set(lock["groups"]) == {"source", "auxiliary"},
               "reviewed fixed product revision")
        C.need(lock["candidate"]["bytes"] == 5119719
               and lock["candidate"]["sha256"] == "a45c015230aa3b449795c17f3e44b4f54c0c5a365b53ecc214ab890252925661",
               "complete unchanged own1565 HIA")
        components = {}
        def component(spec):
            path = args.lock.parent / C.relative(spec["file"])
            raw, info = C.regular(path, C.content_projection(spec), keep=True, single_link=True)
            components[str(path.absolute())] = info
            return raw
        changes = C.decode(component(lock["complete_product_delta"]))
        C.need(changes["schema"] == "heptatorch.own1565.product-v2-to-v3-complete-delta.v2"
               and changes["operation"] == "exact_whole_module_replace"
               and set(changes["groups"]) == {"source", "auxiliary"}
               and changes["HIA_candidate_changed"] is False,
               "separate complete product delta, no environment edit")
        roots = {"source": args.base_package.absolute(), "auxiliary": args.base_auxiliary.absolute()}
        destinations = {"source": C.fresh_directory(output / "package"),
                        "auxiliary": C.fresh_directory(output / "support")}
        original_inputs = {}
        installed = {}
        group_results = {}
        for group, denominator in (("source", 261), ("auxiliary", 9)):
            spec = lock["groups"][group]
            before, after = spec["before"], spec["after"]
            C.need(len(before) == denominator and set(before) == set(after)
                   and C.census(roots[group]) == set(before),
                   "whole fixed product source group: " + group)
            changed_names = sorted(name for name in before
                                   if C.identity_projection(before[name]) != C.identity_projection(after[name]))
            revised = changes["groups"][group]
            C.need(set(revised) == set(changed_names), "complete exact product delta set")
            for name in sorted(before):
                rel = C.relative(name)
                old, old_info = C.regular(roots[group] / rel,
                                         C.content_projection(before[name]), keep=True, single_link=True)
                original_inputs[str((roots[group] / rel).absolute())] = old_info
                if name in revised:
                    edit = revised[name]
                    C.need(old == edit["before_text"].encode()
                           and C.pin(old) == C.content_projection(before[name])
                           and C.content_projection(edit["before"]) == C.content_projection(before[name])
                           and C.content_projection(edit["after"]) == C.content_projection(after[name]),
                           "complete original product endpoint")
                    C.need(edit["operation"] == "exact_whole_module_replace", "fixed full-module product operation")
                    edits = [dict(before=edit["before_text"], after=edit["after_text"])]
                    new_text = C.apply_edits(edit["before_text"], edits)
                    C.need(new_text == edit["after_text"]
                           and C.apply_edits(new_text, edits, reverse=True) == edit["before_text"],
                           "complete product forward and reverse text")
                    new = new_text.encode()
                else:
                    new = old
                C.need(C.pin(new) == C.content_projection(after[name]), "whole product v3 endpoint")
                installed[group + "/" + name] = C.put(destinations[group], name, new, after[name]["mode"])
            C.need(C.census(destinations[group]) == set(after), "complete product output census")
            group_results[group] = dict(files=denominator, changed=changed_names,
                                        unchanged=denominator-len(changed_names),
                                        complete_forward_inverse=True)
        materials = lock["materials"]
        C.need(set(materials) == {"frozen-original-inputs.json", "source-config.json",
                                  "source-payload.json", "exact-source-intent.json"},
               "whole original v3 request material set")
        material_bodies = {}
        material_outputs = {}
        for name in sorted(materials):
            body = component(materials[name])
            material_bodies[name] = body
            material_outputs[name] = C.put(output, name, body, 0o600)
        frozen = C.decode(material_bodies["frozen-original-inputs.json"])
        config = C.decode(material_bodies["source-config.json"])
        payload = C.decode(material_bodies["source-payload.json"])
        intent = C.decode(material_bodies["exact-source-intent.json"])
        C.need(frozen["candidate"] == lock["candidate"]
               and frozen["source_files"] == lock["groups"]["source"]["after"]
               and frozen["auxiliary_files"] == lock["groups"]["auxiliary"]["after"],
               "complete fixed v3 package input lock")
        C.need(len(config["copy_files"]) == 231 and len(payload["inline_files"]) == 30
               and len(payload["auxiliary_files"]) == 9
               and set(config["copy_files"]) | set(payload["inline_files"]) == set(frozen["source_files"])
               and not set(config["copy_files"]) & set(payload["inline_files"]),
               "exact original 231+30 production decomposition")
        for name, row in payload["inline_files"].items():
            C.need((destinations["source"] / name).read_bytes() == row["text"].encode(),
                   "all complete product inline files")
        for name, row in payload["auxiliary_files"].items():
            C.need((destinations["auxiliary"] / name).read_bytes() == row["text"].encode(),
                   "all nine complete original auxiliary files")
        C.need(intent["request"] == frozen["original_source_request"]
               and intent["request_canonical_sha256"] == frozen["original_request_canonical_sha256"]
               and frozen["original_source_request"]["stdin"].encode() == material_bodies["source-config.json"]
               and frozen["product_revision"] == "dual-closure-v3"
               and frozen["original_source_request"]["args"] == ["-I", "-S", "-B",
                   next(row["path"] for row in frozen["original_four_C"] if row["kind"] == "controller"),
                   C.sha(material_bodies["source-config.json"])],
               "whole unchanged product v3 controller/config/payload/intent")
        C.need(frozen["limits"]["parameters"] == 16
               and frozen["source_counts"]["source_files"] == 261
               and frozen["source_counts"]["source_variants"] == 18
               and frozen["source_counts"]["source_identity_refusals"] == 36
               and frozen["source_counts"]["typed_SSA_bodies"] == 18
               and frozen["source_counts"]["fixed_parser_regression_refusals"] == 1
               and frozen["source_counts"]["partition_units"] == 30,
               "unchanged original functional denominators")
        for path, before in original_inputs.items():
            current = C.regular(Path(path), before, single_link=True)
            C.need(current["physical_metadata"] == before["physical_metadata"],
                   "whole original source file unchanged")
        for path, before in components.items():
            current = C.regular(Path(path), before, single_link=True)
            C.need(current["physical_metadata"] == before["physical_metadata"],
                   "whole original component unchanged")
        C.regular(args.lock, lock_info, single_link=True)
        for key, before in installed.items():
            group, name = key.split("/", 1)
            current = C.regular(destinations[group] / name, before, single_link=True)
            C.need(current["physical_metadata"] == before["physical_metadata"],
                   "installed product source complete and unchanged")
        state.update(status="PASS_COMPLETE_PRODUCT_V3_MATERIALIZED_NOT_EXECUTED",
                     product_lock=lock_info, product_lock_sha256=args.lock_sha256,
                     candidate=lock["candidate"], groups=group_results,
                     original_inputs=original_inputs, source_outputs=installed,
                     material_outputs=material_outputs, component_inputs=components,
                     original_v3_request_canonical_sha256=frozen["original_request_canonical_sha256"],
                     product_delta_is_separate_from_environment_derivation=True)
        C.save(output, "product-preparation.json", state)
        print(C.encoded(state).decode(), end="")
        return 0
    except BaseException as exc:
        state.update(status="FAIL_OR_UNCONFIRMED_PRODUCT_V3_MATERIALIZATION",
                     error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc())
        C.save(output, "product-failure.json", state)
        print(C.encoded(state).decode(), end="")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
