#!/usr/bin/env python3
"""Actual CPython SOURCE gate for conditional tracked-metadata Owner preservation."""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import tempfile
import traceback
import types

FIXED = json.loads("{\"component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8\",\"bytes\":83478,\"sha256\":\"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159\"},\"construction_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/construction-input.json\",\"blob_sha\":\"15fa25c84f94ebc72a643906aee7414cfdd61931\",\"bytes\":52269,\"sha256\":\"e080dc3f2e20fd5cd4c47caa3621b1456394af5e33c606c53ea09df66fad7c0f\"},\"constructor\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/construct-owner-repair.js\",\"blob_sha\":\"4f48bf95fbdade76ef135fe70885fb10476fa099\",\"bytes\":12569,\"sha256\":\"0ef2f44dbb173cab96f0bce264a6bcd8976cfc6eb3a5d5aef34b66aafa19713a\"},\"source_audit\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/hosted-source-construction-review.json\",\"blob_sha\":\"856d46beb5a4ab719e34fbf8a4c3f4c6a9cc9896\",\"bytes\":107660,\"sha256\":\"e4813fcdc554f0a7ac99d82b10f827157d789309d96f71086e4a88de63a1d3ce\"},\"units\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"638f87aedf5d2df45785e81ba50bb8ac40079c8b\",\"bytes\":126272,\"sha256\":\"6f83aeb2ab553076e889dfdd56490ffb1db68199f7229f7acbbdffa05747f583\"},\"new_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"e84820628940751660b3177396da965985b38339\",\"bytes\":152908,\"sha256\":\"e1b472cb6c6514bd6ebda7a176d177ca9848618854efcded5f0df9da891d2ac4\"},\"parent\":{\"path\":\"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta\",\"blob_sha\":\"e13e41741953fbf0e00f2c330bebcf660b8c57ed\",\"bytes\":26483,\"sha256\":\"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19\"},\"candidate\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"8c60cbb880203af9ba579b31567e7e11d6b6cf5c\",\"bytes\":50575,\"sha256\":\"232bab5da26d0868a603e5949cef32fd5aae0ad3cfc2d52c995fbdd18b5e46c7\"},\"portable\":{\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/portable.py\",\"blob_sha\":\"2c5fc4ea5d306941ad89de7f2f9a0a95659191eb\",\"bytes\":18797,\"sha256\":\"9182c60bff15e42343438154b2e771caff311241e57f2286b163d91f9037957d\"},\"portable_candidate\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/portable.py\",\"blob_sha\":\"9e6bf85f59cb39ea199c29093026f06f68cda91e\",\"bytes\":18797,\"sha256\":\"d9c38ca51f964b7e798b144303f76521425440c69448a3dd501c280951f6fb74\"},\"portable_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/portable-identity-derivation.json\",\"blob_sha\":\"1cb4315eef2c876ae4ce5434a0a103058bf80c88\",\"bytes\":5323,\"sha256\":\"625c01dbfbd36267ad70a8a26d8c3ef636e891d5f6aeb0496a4d83e1a7cb7496\"},\"probe_composer\":{\"path\":\"tools/current_runtime/main3908_generator_probe64_v1/compose.py\",\"blob_sha\":\"5af5922835636962a98b0b9141ac6e4c496cf43a\",\"bytes\":15786,\"sha256\":\"0ad8a725b5138cb475ecda758d386c2c5fa276d816c0e32c542e48548fe00b89\"},\"probe_composer_candidate\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/probe_composer.py\",\"blob_sha\":\"a5a95772cab10bf1356b0464f284416e596e7d4d\",\"bytes\":15785,\"sha256\":\"37e0b1ad90b1e4fd51d7758ac9567407f3046ba6d8ef768591b024adda9098bf\"},\"probe_composer_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/probe-composer-derivation.json\",\"blob_sha\":\"7f9464659e1e8d7bda2acf2991952666aaa056ef\",\"bytes\":3081,\"sha256\":\"a3f34151383d85a77e38ca2038c846a38f2319ceaff84ca1a15cf59d23350fd8\"},\"probe\":{\"path\":\"tools/current_runtime/main3908_linear_f64_native_v1/probe.hepta\",\"blob_sha\":\"5fc2130bf0858326eb24bec60e596d18a3aced25\",\"bytes\":2659,\"sha256\":\"d9fe0187c86792d8ddfbbd1c85d5916ce8c88eb46e9698bc8760ea4d4bf66111\"},\"source_baseline\":{\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json\",\"blob_sha\":\"191540daad5585891282fffd02662cdc661b0a61\",\"bytes\":252799,\"sha256\":\"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c\"},\"construction_parent\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/construction.json\",\"blob_sha\":\"089d9b1a8dab05379b73262a33ea444ebd80582a\",\"bytes\":338149,\"sha256\":\"060a160e29bd5fd010c167bc9a330da114734af34333b0124681140e36fb5277\"},\"plan_manifest\":{\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/complete-plan.json.parts-manifest.json\",\"blob_sha\":\"eda313485ff85b8214029e293ba19eb374168240\",\"bytes\":3254,\"sha256\":\"a84a92dcca0cea380f75c4f9e96360a85292ea940d2ca9c3f825398a35922033\"},\"structure\":{\"path\":\"tools/current_runtime/main3908_unified_f64_cumsum_v1/checkers/structure.py\",\"blob_sha\":\"e9df6ff3ea4a94f1cdb9f5e5b68d72e64a8d2e56\",\"bytes\":9493,\"sha256\":\"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7\"},\"SSA\":{\"path\":\"tools/current_runtime/main3908_unified_f64_cumsum_v1/checkers/ssa.py\",\"blob_sha\":\"fdd8acf28fee1fcdbda103a949219073e50695b4\",\"bytes\":3762,\"sha256\":\"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7\"},\"typed_calls\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/typed_calls.py\",\"blob_sha\":\"73ecc1fbd1e38512084668c93a6cd7876a83dd65\",\"bytes\":3731,\"sha256\":\"133ae54dbbbd3661a6753332ca3a2df334301c5a76b97b89c742dce1d9dc82c2\"},\"classifier_cases\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-classifier-cases.json\",\"blob_sha\":\"fcc4cc927e28747f5921f7f4aacdd7aca6bde305\",\"bytes\":115995,\"sha256\":\"3d199d2ecae441a03822c3f53e4fdb88faff2db55546b3ee733827ddfc5db1db\"},\"scalar_parent_owner\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owners.hepta\",\"blob_sha\":\"c7cc035dc34abf1015f264d3cae42cda02a1a1f2\",\"bytes\":47630,\"sha256\":\"1be678d28bb9893a92d0b9f0b832e60481e74735a8c081e2a0a2ef885e5ad8cd\"},\"scalar_parent_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owner-repair-component.json\",\"blob_sha\":\"4452cdd92f1cfded69a1c1da724e323a0d67929c\",\"bytes\":36221,\"sha256\":\"a0d3f53d9ebb9b08bfa49009d357f800429c0efe3ce23c4f404ad217d2f6c1f0\"},\"scalar_parent_cases\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source-classifier-cases.json\",\"blob_sha\":\"6f630e4b1b4f0ed9c2243b263494fb5ae63ff5d2\",\"bytes\":21959,\"sha256\":\"20e972be9427b56e644b28bcc5ab04fce954f15b3fe4ff5bf2e0f37041924b48\"},\"scalar_parent_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source_controls.py\",\"blob_sha\":\"21eadf6254a9b803dfe4b067220e70d99af5e111\",\"bytes\":46255,\"sha256\":\"c1323db6184bbca21a6a0f9e883aa13925e61fc1dda098481294353b0a895be2\"},\"scalar_parent_construction\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/construction-input.json\",\"blob_sha\":\"631f8cf60b5ec67d23c8439769447b766587a88c\",\"bytes\":24224,\"sha256\":\"a7f57077dc2008e94e1900ec3f210d5aa96d1b0bd3d8768181a4f32e3e49ce4a\"},\"f64_parent_owner\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"8438302f616cb34c2ff245ce0839422509a3fb73\",\"bytes\":49169,\"sha256\":\"97deafd2dd8161954ac4949247b48346d617e0ac929dc129d30791e6599a145e\"},\"f64_parent_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"a7f3d5c089fc45af60d4e0cbee08f73a8dc2643f\",\"bytes\":44146,\"sha256\":\"66a44e4573658e7fe42e2b4001cd9bf3e18c488bc4352ce51cbd3ce77902adc1\"},\"f64_parent_construction\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/construction-input.json\",\"blob_sha\":\"5e99d46619aba278b720e865616a43f2f570eeda\",\"bytes\":27482,\"sha256\":\"9275aa1ff849dea0fae92de5c20a0dcc5a2c8ed4babf8863a2a0e89b3c0d97ce\"},\"f64_parent_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"ef86ee20a394baf1a5fe5c876ca7ede1884b05bf\",\"bytes\":152900,\"sha256\":\"c5be0a8852991322c5891abb1fee2ca344f99bf42aa783232db24e558b568e60\"},\"f64_parent_cases\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source-classifier-cases.json\",\"blob_sha\":\"85a40afcad69d5bd894d16d9085a63bfcce3c195\",\"bytes\":34351,\"sha256\":\"dfa94a6a45952088be46f81692d735bed7a584ec306d9f5b9c40fd09f54a5c6d\"},\"f64_parent_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source_controls.py\",\"blob_sha\":\"6d1121705a767680ba8a705d87459af992685256\",\"bytes\":52841,\"sha256\":\"e0c066e793ce3329c78f945260ec7b7b92202d3f05848c45be9ec79bab149b4d\"},\"f64_parent_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"d8936b9a927af27a507e4f8989b972cb529e5176\",\"bytes\":46727,\"sha256\":\"e770361ac1daaeb0a04ef33032157def4ed35b389ea2352a3b49b2d9cc47482b\"},\"f64_parent_portable\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/portable.py\",\"blob_sha\":\"9e4bb204b64dc15b5b0f96b6a3f0a2a6215c081a\",\"bytes\":18797,\"sha256\":\"28e7b820ed8aaddcf52a6f7c5b46686b9b51e8568826a77ba035c44044c9fd63\"},\"f64_parent_portable_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/portable-identity-derivation.json\",\"blob_sha\":\"12c3033da71240e29dbc9644fd0596f59847e177\",\"bytes\":4994,\"sha256\":\"9b4b53604591a45335b66a334152d4399c8c479d0af6d49644c53d6f353714fd\"},\"current_dtype_runtime\":{\"path\":\"continuation/predicate_public_extension_v1/public-admission-v1/candidate-tensors.py\",\"blob_sha\":\"45f911c140b53f7b78d4732ad49acba087101609\",\"bytes\":159041,\"sha256\":\"68604d6415a7fe10681069b073043d11cec02741bae00f25b920b4698740a7e0\"},\"floating_parent_owner\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/floating-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"a626b5c0bf2b1092cb5cc66424fa6e7d6c4d10ef\",\"bytes\":50085,\"sha256\":\"b0e97fdf6a6cb7ae867d7e95da58a47d3129b59785e87dbe4d5fe106df4cd65b\"},\"floating_parent_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/floating-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"89dd8abc617f7b31aaf1e20abede597c8def246d\",\"bytes\":67485,\"sha256\":\"fee24b28088710f97b7e75d01fc8c9ea73241a45a2b0c822738eae0d8b5f20c6\"},\"floating_parent_construction\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/floating-metadata-owner-preservation-v1/construction-input.json\",\"blob_sha\":\"d92ea278fc3655f527b8973372ebc7ab061cdc3e\",\"bytes\":39444,\"sha256\":\"a449708ccbac9190ca2f121d71160203b0887e71913067e575193aa43b166945\"},\"floating_parent_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/floating-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"73399064e9c743d172dfac062b3ec139ca685bea\",\"bytes\":152910,\"sha256\":\"df057349fb6941f23c2b7e1d36c43e1ec4226952fe5807d41d2ebf412884c31f\"},\"floating_parent_cases\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/floating-metadata-owner-preservation-v1/source-classifier-cases.json\",\"blob_sha\":\"0949c0ffa19c73aa731306c30ff352299f8cb3c8\",\"bytes\":73559,\"sha256\":\"c2c3c471fd63088f4a7d06f359d49a5340959ab2c2a4059b9d9a349803d3a3b3\"},\"floating_parent_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/floating-metadata-owner-preservation-v1/source_controls.py\",\"blob_sha\":\"a623cf344ed0c3ba23aa9f0b79a5b61ee906385e\",\"bytes\":69143,\"sha256\":\"3808782335a99f5bb71535c683d6e56e4d974d0131ca968e09c1fb1e8caa43a3\"},\"floating_parent_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/floating-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"37de1eda6c5b1eb4eaec513d43b3ac13a9e73a2a\",\"bytes\":54299,\"sha256\":\"b2401c824b96f4f88f82f5223c8d86259c329002b4149150cd807e4459e179b3\"},\"floating_parent_portable\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/floating-metadata-owner-preservation-v1/portable.py\",\"blob_sha\":\"be3a6920f182550f84bc995a41335ab6fb4ce412\",\"bytes\":18797,\"sha256\":\"62fc6a73821110f47af12fad1b377f5663d6c5e3bccb487d66e4c327981f7169\"},\"floating_parent_portable_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/floating-metadata-owner-preservation-v1/portable-identity-derivation.json\",\"blob_sha\":\"1fd47eecb5f68eff8a857ef33a9f05056fd40597\",\"bytes\":5303,\"sha256\":\"de4dd5e384bc29894afbc4a895e0f0604ccaa0c14cc1bf738ca867ec5f1d3845\"},\"semantic_evidence\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/tracked-metadata-semantic-evidence.json\",\"blob_sha\":\"a35bb226688c67d7075397bdbccb707f240e7926\",\"bytes\":150771,\"sha256\":\"313537ff8dbbc7328e3d2242566b867329e218ef59ac5965287dbdebac7784f0\"},\"logical_cases\":{\"path\":\"tests/logical_reductions/cases.py\",\"blob_sha\":\"e97a81d78e365fe0b1ea962421b9802f2b7df732\",\"bytes\":5689,\"sha256\":\"347bb0d518fc34d589a6018a49729a18f62ce0b29cc2cc028952da38c64b57a5\"},\"logical_runtime\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/candidate-tensors.py\",\"blob_sha\":\"c656d162145bb3c7358473aae51b8e51d6f9444d\",\"bytes\":163938,\"sha256\":\"5f7613dc886c9f2930aca05db332486184cd3490baa2a75066190b5cc3351ee6\"},\"actual_floating_gate\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/floating-metadata-owner-source/153ad167b274644f0a5bf974c40b5851b3961b77/actual-source-gate.json\",\"blob_sha\":\"eb262501826b3048c562a6da2554f6c5e0c957d2\",\"bytes\":1191,\"sha256\":\"5dd5e04593f3ca5946e804a71451b5fa303809ab169bfb243436b64edb457e49\"},\"actual_floating_report\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/floating-metadata-owner-source/153ad167b274644f0a5bf974c40b5851b3961b77/decoded/report.json\",\"blob_sha\":\"3f58bc023e37ecb6338033d0217fa449812cd4a5\",\"bytes\":1027595,\"sha256\":\"2042af0f17e77fad516e8c3e8ad203a65f901144c9ae15f5611aea507af19c78\"},\"actual_floating_finding\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/floating-metadata-owner-source/153ad167b274644f0a5bf974c40b5851b3961b77/root-source-finding.json\",\"blob_sha\":\"bea9515a4c44f6c6b816bf82de191cdba9e7569b\",\"bytes\":4018,\"sha256\":\"280afb842afbd8f814b9d75ec1f4e55ca43fd0aa5ff3293ed0958cd818408dbf\"}}")
NAME = r"[A-Za-z_][A-Za-z_0-9]*"
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")
MISSING_EXPORTS = ("f64mean_avx2_layout_v1", "f64mean_avx2_load_v1",
                   "f64mean_avx2_partial_v1", "f64mean_avx2_scalar_row_v1",
                   "f64mean_avx2_vector_lane_v1", "f64mean_avx2_vector_row_v1")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "whole immutable bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "unique JSON key")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def path_under(root, relative):
    need(type(relative) is str and relative and "\\" not in relative, "relative physical path")
    parts = Path(relative).parts
    need(not Path(relative).is_absolute() and Path(relative).as_posix() == relative
         and all(part not in ("", ".", "..") for part in parts), "normalized relative path")
    path = root
    for part in parts:
        path = path / part
        need(not path.is_symlink(), "no symlink in physical input")
    return path


def read_whole(root, pin):
    need(set(pin) == set(PIN_FIELDS) and type(pin["bytes"]) is int
         and 0 <= pin["bytes"] <= 1 << 20, "exact bounded physical pin")
    path = path_under(root, pin["path"])
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"],
             "whole regular physical file has the declared size")
        raw = stream.read((1 << 20) + 1)
        need(stream.read(1) == b"", "physical input EOF")
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    fact = {key: getattr(before, key) for key in fields}
    need(fact == {key: getattr(after, key) for key in fields}
         and identity(raw) == wanted(pin), "complete physical identity and stable read")
    return raw, fact


class Inputs:
    def __init__(self, root, pins, external=None):
        self.root, self.external = root, external
        self.registry, self.rows, self.raws = {}, {}, {}
        for pin in pins:
            need(set(pin) == set(PIN_FIELDS), "declared pin has exactly four fields")
            previous = self.registry.setdefault(pin["path"], pin)
            need(previous == pin, "one complete identity per declared path")

    def read(self, pin):
        need(type(pin) is dict and set(pin) == set(PIN_FIELDS)
             and self.registry.get(pin["path"]) == pin, "exact declared physical input")
        raw, physical = read_whole(self.root, pin)
        if self.external is not None:
            need(self.external(pin) == raw, "external custody reads the same complete bytes")
        row = dict(pin=pin, physical=physical)
        need(pin["path"] not in self.rows or self.rows[pin["path"]] == row,
             "repeated complete input remains unchanged")
        self.rows[pin["path"]], self.raws[pin["path"]] = row, raw
        return raw

    def finish(self):
        need(set(self.rows) == set(self.registry), "every declared complete input was read")
        before = copy.deepcopy(self.rows)
        for pin in self.registry.values():
            self.read(pin)
        need(self.rows == before, "all complete original inputs unchanged after source execution")
        return [self.rows[path] for path in sorted(self.rows)]


def module(inputs, pin, label):
    raw = inputs.read(pin)
    value = types.ModuleType(label)
    value.__file__ = str(path_under(inputs.root, pin["path"]))
    exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def unit_pin(row, role):
    pin = row[role]
    need(type(pin) is dict and set(pin) in (set(PIN_FIELDS), set(PIN_FIELDS) | {"name"}),
         "only the complete fixed unit row may carry a name annotation")
    if "name" in pin:
        need(pin["name"] == row["name"], "whole unit name annotation agrees")
    return {key: pin[key] for key in PIN_FIELDS}


def original_plan_part(inputs, parts, row):
    fields = set(PIN_FIELDS) | {"ordinal", "start", "end_exclusive"}
    need(type(row) is dict and set(row) == fields and type(row["ordinal"]) is int
         and 0 <= row["ordinal"] < len(parts) and parts[row["ordinal"]] == row
         and type(row["start"]) is int and type(row["end_exclusive"]) is int
         and row["start"] >= 0 and row["end_exclusive"] - row["start"] == row["bytes"],
         "exact complete annotated original plan part")
    raw = inputs.read({key: row[key] for key in PIN_FIELDS})
    need(len(raw) == row["end_exclusive"] - row["start"],
         "whole original plan part occupies its complete fixed interval")
    return raw


def plan_pin_boundary_controls(inputs, parts):
    row = copy.deepcopy(parts[0])
    plain = {key: row[key] for key in PIN_FIELDS}
    saved = inputs.read(plain)
    need(original_plan_part(inputs, parts, row) == saved,
         "actual complete annotated and plain plan reads agree")
    result = [dict(name="exact-annotated-and-plain-whole-file-agree", status="PASS",
                   annotated=row, physical_pin=plain, complete_file=identity(saved),
                   actual_file_IO=True)]
    try:
        inputs.read(row)
    except ValueError as error:
        need(str(error) == "exact declared physical input",
             "the original strict four-field registry guard remains exact")
        result.append(dict(name="unchanged-registry-rejects-annotated-direct-read",
                           status="REJECTED", complete_error=str(error)))
    else:
        raise ValueError("annotated direct read bypassed the original registry guard")
    changes = (("ordinal", row["ordinal"] + 1), ("start", row["start"] + 1),
               ("end_exclusive", row["end_exclusive"] + 1),
               ("path", row["path"] + ".unbound"), ("bytes", row["bytes"] + 1),
               ("blob_sha", "0" * 40), ("sha256", "0" * 64),
               ("unexpected_metadata", True))
    for field, value in changes:
        changed = dict(row)
        changed[field] = value
        try:
            original_plan_part(inputs, parts, changed)
        except ValueError as error:
            need(str(error) == "exact complete annotated original plan part",
                 "only the exact immutable part row may cross the metadata boundary")
            result.append(dict(name="reject-changed-plan-part-" + field,
                               status="REJECTED", original=row, changed=changed,
                               complete_error=str(error)))
        else:
            raise ValueError("changed annotated plan part was admitted: " + field)
    need(inputs.read(plain) == saved and original_plan_part(inputs, parts, row) == saved,
         "both complete original physical reads remain unchanged after all controls")
    need(len(result) == 10, "one whole-file agreement and nine exact plan-pin refusals")
    return result


def replay(before, after, edits):
    raw = before
    for edit in edits:
        left, right = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        at = edit["offset_in_current_before_bytes"]
        need(type(at) is int and at >= 0 and raw[at:at + len(left)] == left
             and raw.count(left) == 1, "exact complete forward literal")
        raw = raw[:at] + right + raw[at + len(left):]
    need(raw == after, "whole forward endpoint")
    for edit in reversed(edits):
        left, right = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        at = edit["offset_in_current_after_bytes"]
        need(type(at) is int and at >= 0 and raw[at:at + len(right)] == right,
             "exact complete inverse literal")
        raw = raw[:at] + left + raw[at + len(right):]
    need(raw == before, "whole inverse endpoint")


def definitions(raw):
    text = raw.decode("utf-8", "strict")
    parsed = ast.parse(text)
    return {node.name: "\n".join(text.splitlines()[node.lineno - 1:node.end_lineno]).encode("utf-8")
            for node in parsed.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


def portable_check(B, manifest, bodies, expected_failure=None):
    observed = {}
    expected = {path: identity(raw) for path, raw in bodies.items()}
    with tempfile.TemporaryDirectory(prefix="heptatorch-owner-query-source-") as name:
        root = Path(name).resolve(strict=True)
        for relative, raw in bodies.items():
            path = B.relative(root, relative)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                need(stream.write(raw) == len(raw), "complete isolated source write")
                stream.flush()
                os.fsync(stream.fileno())
        def bind(path, sha=None):
            relative = path.relative_to(root).as_posix()
            need(relative in expected and path == B.relative(root, relative),
                 "portable checker reads only the complete isolated source set")
            need(relative not in observed, "portable checker reads each declared source once")
            raw = B.read_file(path, sha)
            need(identity(raw) == expected[relative], "whole original portable physical read")
            observed[relative] = identity(raw)
            return raw
        try:
            runtime, units, facts = B.check_sources(copy.deepcopy(manifest), root, bind)
        except ValueError as error:
            need(expected_failure is not None and str(error) == expected_failure,
                 "only the exact unchanged portable predicate is an expected rejection")
            result = dict(status="REJECTED_BY_UNCHANGED_PORTABLE_GUARD_BODY",
                          exception_type=type(error).__name__, complete_error=str(error),
                          complete_read_source_identities=observed)
        else:
            need(expected_failure is None, "portable accepted a required rejection control")
            need(runtime == bodies["runtime.hepta"] and len(units) == 64
                 and len(observed) == len(bodies) == 65
                 and facts["functions"] == facts["complete_core_bodies_matched"] == 4019
                 and facts["global_exports"] == 4030, "whole64 portable source result")
            result = dict(status="PASS_ACTUAL_COMPLETE_PORTABLE_SOURCE_ONLY",
                          complete_result=facts, complete_read_source_identities=observed)
    need(not root.exists(), "whole temporary physical source tree removed")
    result.update(complete_temporary_tree_removed=True, original_check_sources_body_called=True,
                  actual_native=False, actual_HIA_compiler=False, actual_Torch=False)
    return result


def classifier_blocks(owner):
    source = owner["definitions"]["step_impl"].decode("ascii")
    matches = list(re.finditer(r"^block (" + NAME + r")\(([^\n]*)\)$", source, re.M))
    blocks = {}
    for number, match in enumerate(matches):
        name = match[1]
        if not (name.startswith("readonly_query_") or name == "commit"):
            continue
        end = matches[number + 1].start() if number + 1 < len(matches) else source.rfind("\nend\n")
        parameters = [part.split(":")[0] for part in match[2].split(",")] if match[2] else []
        lines = source[match.end() + 1:end].splitlines()
        blocks[name] = (parameters, [line.strip() for line in lines if line.strip()])
    need(len(blocks) == 14 and "readonly_query_header" in blocks
         and "readonly_query_preserve" in blocks and "commit" in blocks,
         "exact13 inserted blocks plus the complete original commit")
    return blocks


def classifier_case(blocks, plan, case):
    commands = copy.deepcopy(case["commands"]) * case.get("repeat", 1)
    records = b"".join(struct.pack("<8Q", *(tuple(int(x) for x in command)
                         + (0,) * (8 - len(command)))) for command in commands)
    magic = case.get("magic", "HTORCH03").encode("ascii")
    tail = bytes.fromhex(case.get("append_hex", ""))
    length = 32 + len(records) + len(tail)
    length = max(length, case.get("pad_to", length))
    packet = magic + struct.pack("<3Q", int(case.get("count_override", len(commands))),
                 int(case.get("declared_override", length)), int(case.get("header_reserved", 0)))
    packet += records + tail
    packet += bytes(length - len(packet))
    if "truncate_to" in case:
        packet = packet[:case["truncate_to"]]
    old_length = case.get("original_length", plan["default_original_length"])
    trial_length = case.get("trial_length", old_length)
    old_raw = bytes((index * 17 + 3) & 255 for index in range(old_length))
    trial_raw = bytearray((index * 17 + 3) & 255 for index in range(trial_length))
    for at in case.get("trial_flips", []):
        need(0 <= at < len(trial_raw), "fixture byte change is in the complete Owner")
        trial_raw[at] ^= 1
    trial_raw = bytes(trial_raw)
    old = dict(role="original", raw=old_raw, dropped=False)
    trial = dict(role="trial", raw=trial_raw, dropped=False)
    work = dict(role="explicit-work-fixture", raw=b"", dropped=False)
    handles = copy.deepcopy(plan["default_handles"])
    for handle, changes in case.get("handle_overrides", {}).items():
        need(handle in handles and set(changes) <= set(handles[handle]), "exact helper reply fixture fields")
        handles[handle].update(changes)
    values = {8: plan["node_limit"]}
    slots, descriptors = {}, {}
    for handle, row in handles.items():
        slots[row["slot"] + 48] = row["node"]
        descriptors[row["node"]] = row["descriptor"]
        for offset, key in ((576, "dtype"), (32, "requires_grad"), (40, "history")):
            values[row["descriptor"] + offset] = row[key]
    calls, dropped, steps, visited = {}, [], 0, {}
    def raw(value):
        return value if type(value) is bytes else value["raw"]
    def invoke(name, args):
        calls[name] = calls.get(name, 0) + 1
        if name == "getr":
            need(0 <= args[1] <= len(raw(args[0])) - 8, "actual classifier source makes a bounded request read")
            return struct.unpack_from("<Q", raw(args[0]), args[1])[0]
        if name == "so_slot_lookup":
            need(args[0] is trial and args[1] == 1, "explicit read-only trial slot lookup")
            return handles.get(str(args[2]), {}).get("slot", 0)
        if name == "so_uget":
            need(args[0] is trial and args[1] in slots, "explicit slot-to-node reply")
            return slots[args[1]]
        if name == "getw":
            need(args[0] is trial and args[1] in values, "explicit complete descriptor reply")
            return values[args[1]]
        if name == "dptr":
            need(args[0] is trial and args[1] in descriptors, "explicit descriptor-address reply")
            return descriptors[args[1]]
        raise ValueError("unexpected classifier callee: " + name)
    label, passed = "readonly_query_header", [packet, old, trial, plan["returned_output_bytes"], work]
    result = None
    while result is None:
        need(label in blocks, "classifier remains within its exact source control-flow subset")
        parameters, lines = blocks[label]
        need(len(parameters) == len(passed), "actual block argument count")
        env = dict(zip(parameters, passed))
        visited[label] = visited.get(label, 0) + 1
        transferred = False
        for line in lines:
            steps += 1
            need(steps <= 20000000, "bounded exact HIA-source control execution")
            branch = re.fullmatch(r"branch (" + NAME + r") (" + NAME + r")\(([^)]*)\) (" + NAME + r")\(([^)]*)\)", line)
            if branch:
                need(type(env[branch[1]]) is bool, "actual branch uses a Boolean")
                start = 2 if env[branch[1]] else 4
                label = branch[start]
                passed = [env[name] for name in branch[start + 1].split(",")] if branch[start + 1] else []
                transferred = True
                break
            jump = re.fullmatch(r"jump (" + NAME + r")\(([^)]*)\)", line)
            if jump:
                label, passed = jump[1], [env[name] for name in jump[2].split(",")] if jump[2] else []
                transferred = True
                break
            returned = re.fullmatch(r"ret\(([^)]*)\)", line)
            if returned:
                result = [env[name] for name in returned[1].split(",")]
                transferred = True
                break
            instruction = re.fullmatch(r"(.*?) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (.*))?", line)
            need(instruction is not None, "parse every actual classifier instruction")
            lhs, opcode, names, attributes = instruction.groups()
            args = [env[name] for name in names.split(",")] if names else []
            attrs = json.loads(attributes) if attributes else {}
            output = None
            if opcode == "const":
                output = attrs["value"]
            elif opcode == "call":
                output = invoke(attrs["function"], args)
            elif opcode == "buffer.len":
                output = len(raw(args[0]))
            elif opcode in ("borrow.mut", "borrow.read"):
                need(not args[0]["dropped"], "live source-model Owner loan")
                output = args[0]
            elif opcode == "loan.end":
                need(len(args) == 1, "one actual source loan ends")
            elif opcode == "owner.drop":
                need(not args[0]["dropped"] and args[0] in (old, trial), "one source-model Owner drop")
                args[0]["dropped"] = True
                dropped.append(args[0]["role"])
            elif opcode == "buffer.load":
                need(0 <= args[1] < len(raw(args[0])), "each exact whole-Owner byte read is bounded")
                output = raw(args[0])[args[1]]
            elif opcode.startswith("compare."):
                relation = opcode.split(".")[1]
                output = {"eq": lambda: args[0] == args[1], "ne": lambda: args[0] != args[1],
                          "lt": lambda: args[0] < args[1], "le": lambda: args[0] <= args[1],
                          "gt": lambda: args[0] > args[1], "ge": lambda: args[0] >= args[1]}[relation]()
            elif opcode == "bool.and":
                output = args[0] and args[1]
            elif opcode == "bool.or":
                output = args[0] or args[1]
            elif opcode == "bit.and":
                output = args[0] & args[1]
            elif opcode == "bit.or":
                output = args[0] | args[1]
            elif opcode == "int.cast":
                output = args[0]
            elif opcode == "int.add.wrap":
                output = args[0] + args[1]
            elif opcode == "int.sub.wrap":
                output = args[0] - args[1]
            elif opcode == "int.mul.wrap":
                output = args[0] * args[1]
            elif opcode == "int.div.checked":
                need(args[1] != 0, "checked source division")
                output = args[0] // args[1]
            elif opcode == "int.shr.checked":
                need(0 <= args[1] < 64, "checked source shift")
                output = args[0] >> args[1]
            else:
                raise ValueError("unsupported actual source instruction: " + opcode)
            if lhs != "_":
                name, kind = lhs.split(":")
                if kind in ("u64", "u32", "u8", "usize"):
                    output &= (1 << {"u64": 64, "u32": 32, "u8": 8, "usize": 64}[kind]) - 1
                env[name] = output
        need(transferred, "every executed block has a real terminator")
    expected = old if case["expected"] == "preserve" else trial
    need(result[0] is expected and result[1] == plan["returned_output_bytes"],
         "actual source classifier selects the expected original return path and output byte count")
    need(dropped == (["trial"] if expected is old else ["original"])
         and not expected["dropped"], "exact source-model ownership result")
    need(old["raw"] == old_raw and trial["raw"] == trial_raw,
         "classifier changes no original or trial bytes")
    return dict(name=case["name"], status="PASS", selected=case["expected"],
                packet=identity(packet), original_fixture=identity(old_raw),
                trial_fixture=identity(trial_raw), dropped=dropped,
                steps=steps, complete_block_visits=visited, complete_read_helper_call_counts=calls,
                helper_replies_are_explicit_fixtures=True, native_Owner_observed=False,
                HIA_compiler_executed=False, native_executed=False, Torch_executed=False)


def verify_dtype_evidence(inputs, B, component):
    evidence = component["dtype_evidence"]
    need(evidence["actual_mapping"] ==
         {"float32": 0, "bool": 1, "int64": 2, "float64": 4, "float16": 5, "bfloat16": 6}
         and evidence["descriptor_dtype_byte_offset"] == 576
         and evidence["requires_grad_byte_offset"] == 32
         and evidence["history_opcode_byte_offset"] == 40,
         "explicit supported public dtype and original descriptor field mapping")
    rows = evidence["complete_HIA_functions"]
    need([row["name"] for row in rows] ==
         ["dtype_width", "tensor_dtype", "typed_descriptor", "unifiedhalf2876_previous_typed_descriptor"],
         "four whole authoritative HIA provider functions")
    retained = []
    for row in rows:
        raw = inputs.read(row["provider"])
        parsed = B.parse_source(raw, unit=True)
        body = parsed["definitions"][row["name"]]
        need(body == row["source"].encode("ascii") and identity(body) == row["identity"],
             "whole fixed authoritative dtype provider body")
        retained.append(dict(name=row["name"], provider=row["provider"], body=identity(body)))
    runtime = evidence["current_runtime"]
    need(runtime["provider"] == FIXED["current_dtype_runtime"] and runtime["name"] == "_dtype_object",
         "complete current public dtype provider")
    raw = inputs.read(runtime["provider"])
    tree = ast.parse(raw)
    methods = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
               and node.name == "_dtype_object"]
    need(len(methods) == 1, "one actual current dtype method")
    method = methods[0]
    lines = raw.splitlines(keepends=True)
    body = b"".join(lines[method.lineno - 1:method.end_lineno]) + b"\n"
    need(body == runtime["source"].encode("ascii") and identity(body) == runtime["identity"],
         "whole current method plus its exact original one-line separator")
    assignments = [node for node in method.body if isinstance(node, ast.Assign)
                   and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                   and node.targets[0].id == "names"]
    need(len(assignments) == 1 and ast.literal_eval(assignments[0].value) ==
         {0: "float32", 1: "bool", 2: "int64", 4: "float64", 5: "float16", 6: "bfloat16"},
         "actual literal dtype mapping agrees with the HIA providers")
    return dict(complete_HIA_functions=retained, complete_current_Runtime_method=runtime,
                mapping=evidence["actual_mapping"], source_bodies_only=True,
                Runtime_constructed=False, actual_native=False, actual_Torch=False)


def verify_actual_floating_source(inputs):
    gate = decode(inputs.read(FIXED["actual_floating_gate"]))
    report = decode(inputs.read(FIXED["actual_floating_report"]))
    finding = decode(inputs.read(FIXED["actual_floating_finding"]))
    parent_input = decode(inputs.read(FIXED["floating_parent_input"]))
    expected_status = "PASS_ACTUAL_SOURCE_76C7_106F64_193CURRENT_127INPUT_19PY_12PORTABLE_10PIN_2EMITTER"
    need(gate["schema"] == "heptatorch.actual-source-result-gate.v1"
         and gate["status"] == finding["status"] == expected_status
         and gate["whole_report"] == finding["complete_report"] == FIXED["actual_floating_report"]
         and gate["whole_finding"] == FIXED["actual_floating_finding"]
         and all(value["run"] == 51409878436 and value["job"] == 158850964188
                 and value["head"] == "153ad167b274644f0a5bf974c40b5851b3961b77"
                 for value in (gate, finding)), "complete actual floating-parent execution identity")
    need(gate["source_only"] is True and gate["actual_CPython"] is True
         and gate["original_controls_preserved"] is True
         and gate["raw_outputs_complete"] == 6 and gate["index_only"] == gate["missing"] == 0
         and finding["raw_outputs_preserved_without_JSON_reserialization"] is True,
         "actual whole SOURCE report with six complete retained outputs")
    need(report["schema"] == "heptatorch.floating-metadata-owner-preservation.actual-source-admission.v1"
         and report["status"] == "PASS_ACTUAL_FLOATING_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
         and report["source_input"] == finding["source_input"] == FIXED["floating_parent_input"]
         and report["component"] == finding["component"] == FIXED["floating_parent_component"]
         and report["candidate_owner"] == finding["candidate_owner"] == FIXED["floating_parent_owner"]
         and report["actual_CPython"] is True
         and report["actual_HIA_source_control_flow_interpreted"] is True
         and report["primary_present"] is False and report["complete_retention_errors"] == [],
         "complete successful parent program, fixture, component and source-only report")
    for value in (gate, finding, report):
        need(value["actual_native"] is False and value["actual_Torch"] is False
             and value["full_PyTorch_qualification"] is False,
             "no parent SOURCE result transfers native or Torch qualification")
    need(report["actual_HIA_compiler"] is False and report["native_qualification_granted"] is False
         and finding["numeric_or_profile_activation"] is False
         and report["source_helper_replies_are_explicit_fixtures"] is True,
         "only actual CPython source interpretation was performed")
    rows = report["complete_source_inputs"]
    need(parent_input["program"] == FIXED["floating_parent_source"]
         and len(parent_input["files"]) == len(rows) == report["complete_source_input_count"] == 127
         and [row["pin"] for row in rows] == sorted(parent_input["files"], key=lambda pin: pin["path"]),
         "all127 actual whole input pins match the complete fixed parent input")
    for row in rows:
        physical = row["physical"]
        need(set(row) == {"pin", "physical"}
             and set(physical) == {"st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns"}
             and all(type(value) is int for value in physical.values())
             and physical["st_size"] == row["pin"]["bytes"],
             "complete original physical facts remain parsed by CPython without integer conversion loss")
    need(report["compiled_python_inputs"] == [pin for pin in parent_input["files"] if pin["path"].endswith(".py")]
         and len(report["compiled_python_inputs"]) == report["compiled_python_input_count"] == 19
         and report["complete_defined_functions"] == 4047 and report["complete_exported_functions"] == 4030
         and report["unchanged_units"] == report["f64_predecessor_unchanged_units"] == 63,
         "actual parent whole graph, compilation and unchanged-unit population")
    names = ["original-checker-rejects-new-Owner", "candidate-checker-rejects-old-Owner",
             "candidate-checker-rejects-current-c7-Owner", "candidate-checker-rejects-F64-only-Owner",
             "F64-only-checker-rejects-current-floating-Owner",
             "candidate-checker-rejects-changed-whole-support-body"]
    names += ["original-export-guard-rejects-" + name for name in MISSING_EXPORTS]
    negatives = report["complete_portable_rejections"]
    need([row["name"] for row in negatives] == names and len(negatives) == report["portable_rejection_control_count"] == 12
         and all(row["result"]["status"] == "REJECTED_BY_UNCHANGED_PORTABLE_GUARD_BODY"
                 and row["result"]["original_check_sources_body_called"] is True
                 and row["result"]["complete_temporary_tree_removed"] is True
                 and row["result"]["actual_native"] is False
                 for row in negatives), "all twelve complete actual original portable rejection records")
    pin_controls = report["complete_original_plan_pin_boundary_controls"]
    need(len(pin_controls) == report["original_plan_pin_boundary_control_count"] == 10
         and pin_controls[0]["name"] == "exact-annotated-and-plain-whole-file-agree"
         and pin_controls[0]["status"] == "PASS" and pin_controls[0]["actual_file_IO"] is True
         and all(row["status"] == "REJECTED" for row in pin_controls[1:]),
         "all ten actual original strict pin-boundary controls")
    for field, role, count, positive in (
            ("complete_predecessor_classifier_source_controls", "scalar_parent_cases", 76, 7),
            ("complete_f64_predecessor_classifier_source_controls", "f64_parent_cases", 106, 15),
            ("complete_classifier_source_controls", "floating_parent_cases", 193, 42)):
        plan = decode(inputs.read(FIXED[role]))
        recorded = report[field]
        need(len(recorded) == len(plan["cases"]) == count
             and [row["name"] for row in recorded] == [case["name"] for case in plan["cases"]]
             and sum(row["selected"] == "preserve" for row in recorded) == positive,
             "complete actual parent case population and original ordering")
        for row, case in zip(recorded, plan["cases"]):
            need(row["status"] == "PASS" and row["selected"] == case["expected"]
                 and row["helper_replies_are_explicit_fixtures"] is True
                 and row["native_Owner_observed"] is False and row["native_executed"] is False
                 and row["Torch_executed"] is False and row["HIA_compiler_executed"] is False,
                 "every original actual source-control result has an honest finite scope")
    need(report["source_classifier_control_count"] == 193
         and report["source_classifier_positive_count"] == 42
         and report["source_classifier_fallback_count"] == 151
         and report["explicit_domain_migration_count"] == len(report["complete_explicit_domain_migrations"]) == 6,
         "complete actual floating-parent population and six explicitly versioned migrations")
    return report, dict(gate=FIXED["actual_floating_gate"], report=FIXED["actual_floating_report"],
        finding=FIXED["actual_floating_finding"], run=51409878436, job=158850964188,
        head="153ad167b274644f0a5bf974c40b5851b3961b77", actual_parent_CPython=True,
        parent_compiled_Python=19, parent_inputs=127, original_classifier_populations=[76, 106, 193],
        complete_actual_report_read=True, parent_source_only=True, qualification_transfer=False)


def select_tracked_refusal_recipes(rows):
    expected_prefix_names = (
        "float32_grad_all", "float32_grad_no_axes", "float32_grad_transpose",
        "float32_grad_overlap", "float32_grad_empty", "float32_grad_duplicate_axis",
        "float32_grad_positive_axis_out_of_range", "float32_grad_negative_axis_out_of_range")
    expected_refusal_names = (
        "float32_grad_duplicate_axis", "float32_grad_positive_axis_out_of_range",
        "float32_grad_negative_axis_out_of_range")
    prefix = [row for row in rows if row["name"].startswith("float32_grad_")]
    need(tuple(row["name"] for row in prefix) == expected_prefix_names,
         "exact complete original eight tracked F32 recipe names and order")
    selected = [row for row in prefix if row["name"] in expected_refusal_names]
    need(tuple(row["name"] for row in selected) == expected_refusal_names,
         "exact closed three original tracked F32 invalid-axis recipe names and order")
    return prefix, selected


def verify_tracked_context(inputs, B, component, floating_owner, new_owner):
    need(component["tracked_metadata_semantic_evidence"] == FIXED["semantic_evidence"],
         "one complete semantic evidence declaration")
    evidence = decode(inputs.read(FIXED["semantic_evidence"]))
    need(evidence["schema"] == "heptatorch.tracked-metadata-owner-preservation.complete-semantic-source-evidence.v1"
         and evidence["floating_parent"] == FIXED["floating_parent_owner"]
         and evidence["candidate"] == FIXED["candidate"]
         and evidence["original_logical_recipes"] == FIXED["logical_cases"],
         "fixed original metadata, refresh, frontend and recipe context")
    expected_names = ["ua2019_entry", "inspect_command", "dtype_original_inspect_command",
        "publicmetadata3604_view", "to_view_refresh", "view_previous_typed_command", "tget",
        "to_view_sync_requires", "graph_collect_since", "history_original_record", "state_header",
        "so_slot_lookup", "dptr", "view_previous_inspect_command", "publicmetadata3604_node",
        "typed_command", "scalar_previous_typed_command"]
    need([row["name"] for row in evidence["whole_HIA_provider_functions"]] == expected_names,
         "all seventeen complete actual metadata/refresh/dispatch providers")
    providers = []
    for row in evidence["whole_HIA_provider_functions"]:
        body = B.parse_source(inputs.read(row["provider"]), unit=True)["definitions"][row["name"]]
        need(body == row["complete_body"].encode("ascii") and identity(body) == row["identity"],
             "whole original HIA provider source identity")
        providers.append(dict(name=row["name"], provider=row["provider"], body=identity(body)))
    block_names = ["execute", "ordinary_status", "readonly_query_header", "readonly_query_fields",
        "readonly_query_exact", "readonly_query_loop", "readonly_query_record", "readonly_query_slot",
        "readonly_query_node", "readonly_query_equal_sizes", "readonly_query_equal_loop",
        "readonly_query_equal_byte", "readonly_query_equal_next", "readonly_query_preserve",
        "commit", "semantic_header", "semantic_commit", "refusal", "retry", "failed"]
    need([row["name"] for row in evidence["complete_unchanged_Owner_blocks"]] == block_names,
         "twenty exact execution, frame, lifetime, equality and failure blocks")
    blocks = []
    for row in evidence["complete_unchanged_Owner_blocks"]:
        body = row["complete_body"].encode("ascii")
        need(body.startswith(("block " + row["name"] + "(").encode("ascii"))
             and identity(body) == row["identity"]
             and floating_owner.count(body) == new_owner.count(body) == 1,
             "each entire original Owner block survives unchanged")
        blocks.append(dict(name=row["name"], body=identity(body)))
    need([row["name"] for row in evidence["current_public_Runtime"]] ==
         ["_metadata_locked", "_logical_reduce"], "two unchanged public caller methods")
    runtime = inputs.read(FIXED["logical_runtime"])
    tree, lines = ast.parse(runtime), runtime.splitlines(keepends=True)
    methods = []
    for row in evidence["current_public_Runtime"]:
        nodes = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
                 and node.name == row["name"]]
        need(row["provider"] == FIXED["logical_runtime"] and len(nodes) == 1,
             "one complete fixed current public method")
        node = nodes[0]
        body = b"".join(lines[node.lineno - 1:node.end_lineno]) + b"\n"
        need(body == row["complete_body"].encode("ascii") and identity(body) == row["identity"],
             "whole caller method and exact original separator")
        methods.append(dict(name=row["name"], provider=row["provider"], body=identity(body)))
    recipes = module(inputs, FIXED["logical_cases"], "tracked_metadata_original_logical_recipes")
    need(len(recipes.RECIPES) == evidence["original_recipes"] == 49
         and len(recipes.CASES) == evidence["original_cases"] == 147,
         "entire original logical recipe and operation populations retained")
    tracked_prefix, tracked = select_tracked_refusal_recipes(recipes.RECIPES)
    need(tracked == evidence["expected_tracked_recipes"] and len(tracked) == 3,
         "all three original tracked F32 invalid-axis recipes are unchanged")
    recipe_controls = [dict(name="actual-eight-prefix-and-three-exact-invalid-recipes",
        status="PASS", complete_prefix_names=[row["name"] for row in tracked_prefix],
        selected_names=[row["name"] for row in tracked], actual_original_module=True)]
    need(len(tracked_prefix) == 8 and tracked_prefix != evidence["expected_tracked_recipes"],
         "original broad prefix selected eight actual rows rather than the three invalid-axis rows")
    recipe_controls.append(dict(name="original-broad-prefix-mismatch-reproduced", status="PASS",
        original_broad_count=len(tracked_prefix), required_invalid_count=len(tracked),
        original_broad_result_matches_three=False, actual_original_module=True))
    changed_recipes = copy.deepcopy(recipes.RECIPES)
    changed_rows = [row for row in changed_recipes if row["name"] == "float32_grad_empty"]
    need(len(changed_rows) == 1, "one original valid tracked row for the closed-selector control")
    changed_rows[0]["name"] = "float32_grad_empty_unexpected"
    need(len(changed_recipes) == len(recipes.RECIPES) == 49
         and len([row for row in changed_recipes if row["name"].startswith("float32_grad_")]) == 8,
         "changed-name control preserves full49 and prefix8 counts")
    try:
        select_tracked_refusal_recipes(changed_recipes)
    except ValueError as error:
        need(str(error) == "exact complete original eight tracked F32 recipe names and order",
             "closed selector rejects a changed valid recipe name despite unchanged counts")
        recipe_controls.append(dict(name="changed-valid-prefix-name-refused", status="PASS",
            complete_error=str(error), synthetic_changed_name=True, original_row_retained=True))
    else:
        raise ValueError("changed tracked F32 prefix name bypassed the exact selector")
    need(len(recipe_controls) == 3 and all(row["status"] == "PASS" for row in recipe_controls)
         and select_tracked_refusal_recipes(recipes.RECIPES) == (tracked_prefix, tracked),
         "all exact recipe selection controls and original complete rows remain unchanged")
    names = {row["name"] for row in tracked}
    logical_names = [row["name"] for row in recipes.CASES
                     if row["name"].split("/", 1)[-1] in names and row["operation"] in ("any", "all")]
    sum_names = [row["name"] for row in recipes.CASES
                 if row["name"].split("/", 1)[-1] in names and row["operation"] == "sum_bool"]
    need(logical_names == evidence["retained_any_all_refusal_names"]
         and sum_names == evidence["retained_sum_bool_refusal_names"],
         "six any/all and three sum_bool refusal recipes are preserved as evidence only")
    return dict(evidence=FIXED["semantic_evidence"], complete_HIA_providers=providers,
        complete_unchanged_Owner_blocks=blocks, complete_current_public_methods=methods,
        original_recipe_module=FIXED["logical_cases"], original_recipes=49, original_cases=147,
        complete_tracked_recipes=tracked, complete_tracked_prefix_recipes=tracked_prefix,
        tracked_recipe_selection_control_count=len(recipe_controls),
        complete_tracked_recipe_selection_controls=recipe_controls,
        retained_any_all_refusal_names=logical_names,
        retained_sum_bool_refusal_names=sum_names, actual_CPython_recipe_module_import=True,
        actual_metadata_or_logical_call=False, legitimate_refresh_changes_may_still_change_Owner=True,
        actual_native=False, actual_Torch=False, whole_call_refusal_qualification=False)


def tracked_classifier_controls(inputs, B, scalar_owner, f64_owner, floating_owner, new_owner, actual_parent):
    parent_module = module(inputs, FIXED["floating_parent_source"], "owner_query_exact_floating_parent_source")
    parent_input = decode(inputs.read(FIXED["floating_parent_input"]))
    need(parent_input["program"] == FIXED["floating_parent_source"]
         and parent_input["fixed"] == parent_module.FIXED
         and parent_module.FIXED["candidate"] == FIXED["floating_parent_owner"]
         and parent_module.FIXED["classifier_cases"] == FIXED["floating_parent_cases"]
         and parent_module.FIXED["f64_parent_owner"] == FIXED["f64_parent_owner"]
         and parent_module.FIXED["f64_parent_cases"] == FIXED["f64_parent_cases"]
         and parent_module.FIXED["scalar_parent_owner"] == FIXED["scalar_parent_owner"]
         and parent_module.FIXED["scalar_parent_cases"] == FIXED["scalar_parent_cases"],
         "complete unchanged floating-parent interpreter and all three original populations")
    predecessor_cases, f64_cases, floating_cases, floating_migrations = parent_module.floating_classifier_controls(
        inputs, B, scalar_owner, f64_owner, floating_owner)
    need(actual_parent["complete_predecessor_classifier_source_controls"] == predecessor_cases
         and actual_parent["complete_f64_predecessor_classifier_source_controls"] == f64_cases
         and actual_parent["complete_classifier_source_controls"] == floating_cases
         and actual_parent["complete_explicit_domain_migrations"] == floating_migrations,
         "all375 fresh original control rows and six migrations exactly replay the complete actual parent report")
    plan = decode(inputs.read(FIXED["floating_parent_cases"]))
    current = decode(inputs.read(FIXED["classifier_cases"]))
    need(current["predecessor_plan"] == FIXED["floating_parent_cases"]
         and current["exact_original_c7_plan"] == FIXED["scalar_parent_cases"]
         and current["exact_original_F64_plan"] == FIXED["f64_parent_cases"]
         and current["predecessor_case_count"] == len(plan["cases"]) == 193
         and current["exact_original_c7_case_count"] == 76
         and current["exact_original_F64_case_count"] == 106
         and current["unchanged_predecessor_cases"] == 180
         and current["additional_case_count"] == 84
         and len(current["cases"]) == len({case["name"] for case in current["cases"]}) == 277
         and current["positive_count"] == 97 and current["fallback_count"] == 180,
         "complete versioned tracked-metadata population; original cases remain separately executed")
    changes = current["versioned_predecessor_cases"]
    expected_ordinals = [61, 62, 87, 88, 113, 114, 133, 142, 143, 162, 171, 172, 191]
    expected_names = ["fallback-requires-gradient", "fallback-history-opcode",
        "fallback-F64-requires-gradient", "fallback-F64-history",
        "fallback-F32-requires-gradient", "fallback-F32-history-opcode",
        "fallback-F32-second-handle-requires-gradient", "fallback-F16-requires-gradient",
        "fallback-F16-history-opcode", "fallback-F16-second-handle-requires-gradient",
        "fallback-BF16-requires-gradient", "fallback-BF16-history-opcode",
        "fallback-BF16-second-handle-requires-gradient"]
    need([row["ordinal"] for row in changes] == expected_ordinals
         and [row["before"]["name"] for row in changes] == expected_names,
         "only thirteen closed predecessor metadata state exclusions migrate")
    by_index = {row["ordinal"]: row for row in changes}
    for number, before in enumerate(plan["cases"]):
        after = current["cases"][number]
        if number not in by_index:
            need(before == after, "all180 unaffected floating-parent rows remain entire JSON values")
        else:
            row = by_index[number]
            need(type(row["ordinal"]) is int and row["before"] == before and row["after"] == after
                 and before["expected"] == "commit" and after["expected"] == "preserve"
                 and {key: value for key, value in before.items() if key not in ("name", "expected")} ==
                     {key: value for key, value in after.items() if key not in ("name", "expected")},
                 "versioned metadata eligibility changes no complete packet/helper/Owner fixture")
    for field in ("integer_width", "returned_output_bytes", "default_original_length",
                  "default_owner_pattern", "default_handles", "node_limit"):
        need(current[field] == plan[field], "complete original classifier fixture geometry unchanged")
    need(sum(before == after for before, after in zip(plan["cases"], current["cases"][:193])) == 180,
         "complete unaffected predecessor row count")
    blocks = classifier_blocks(B.parse_source(new_owner, unit=True))
    current_cases = [classifier_case(blocks, current, case) for case in current["cases"]]
    migrations = []
    for row in changes:
        number = row["ordinal"]
        before, after = floating_cases[number], current_cases[number]
        need(before["selected"] == "commit" and after["selected"] == "preserve"
             and all(before[key] == after[key] for key in ("packet", "original_fixture", "trial_fixture")),
             "original and successor source select different lifetime paths on identical complete fixtures")
        migrations.append(dict(ordinal=number, before_name=before["name"], after_name=after["name"],
            before_selected=before["selected"], after_selected=after["selected"],
            packet=after["packet"], original_fixture=after["original_fixture"],
            trial_fixture=after["trial_fixture"], actual_native=False))
    for dtype, name in ((0, "F32"), (1, "Bool"), (2, "I64"), (4, "F64"), (5, "F16"), (6, "BF16")):
        group = [row for row in current_cases[193:]
                 if row["name"].startswith(("preserve-" + name + "-", "fallback-" + name + "-"))]
        need(len(group) == 14 and sum(row["selected"] == "preserve" for row in group) == 7
             and sum(row["selected"] == "commit" for row in group) == 7
             and current["per_supported_dtype"][str(dtype)] == dict(positive=7, fallback=7, total=14),
             "each supported dtype has tracked/history metadata positives and value/byte/length/mode negatives")
    need(all(row["selected"] == "commit" for row in current_cases
             if row["name"].startswith("fallback-") and "value98" in row["name"]),
         "all declared excluded value98 records preserve the original commit route")
    return predecessor_cases, f64_cases, floating_cases, current_cases, migrations, floating_migrations


def verify(repository, input_pin, external_bind=None, controls=True, output=None):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "actual isolated CPython3.12 execution with assertions")
    root = Path(repository).resolve(strict=True)
    input_raw, unused = read_whole(root, input_pin)
    I = decode(input_raw)
    need(I["schema"] == "heptatorch.tracked-metadata-owner-preservation.source-input.v1"
         and I["fixed"] == FIXED, "one exact successor source fixture")
    inputs = Inputs(root, I["files"], external_bind)
    compiled = []
    for pin in I["files"]:
        raw = inputs.read(pin)
        if pin["path"].endswith(".py"):
            compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(I["program"] in I["files"], "complete executing source program is pinned")
    actual_parent, actual_parent_receipt = verify_actual_floating_source(inputs)
    C = decode(inputs.read(FIXED["component"]))
    CI = decode(inputs.read(FIXED["construction_input"]))
    old_owner, new_owner = inputs.read(FIXED["parent"]), inputs.read(FIXED["candidate"])
    need(C["original_owner"] == FIXED["parent"] and C["candidate_owner"] == FIXED["candidate"]
         and C["construction_input"] == FIXED["construction_input"]
         and CI["parent_owner"] == FIXED["parent"] and CI["candidate_owner"] == FIXED["candidate"],
         "whole component/constructor/Owner source binding")
    replay(old_owner, new_owner, CI["ordered_literal_edits"])
    PC = decode(inputs.read(FIXED["scalar_parent_component"]))
    PCI = decode(inputs.read(FIXED["scalar_parent_construction"]))
    scalar_owner = inputs.read(FIXED["scalar_parent_owner"])
    FC = decode(inputs.read(FIXED["f64_parent_component"]))
    FCI = decode(inputs.read(FIXED["f64_parent_construction"]))
    f64_owner = inputs.read(FIXED["f64_parent_owner"])
    FLC = decode(inputs.read(FIXED["floating_parent_component"]))
    FLCI = decode(inputs.read(FIXED["floating_parent_construction"]))
    floating_owner = inputs.read(FIXED["floating_parent_owner"])
    need(C["schema"] == "heptatorch.tracked-metadata-owner-preservation.component.v1"
         and C["scalar_query_predecessor_component"] == FIXED["scalar_parent_component"]
         and C["scalar_query_predecessor_owner"] == FIXED["scalar_parent_owner"]
         and C["scalar_query_predecessor_construction"] == FIXED["scalar_parent_construction"]
         and C["f64_query_predecessor_component"] == FIXED["f64_parent_component"]
         and C["f64_query_predecessor_owner"] == FIXED["f64_parent_owner"]
         and C["f64_query_predecessor_construction"] == FIXED["f64_parent_construction"]
         and C["f64_query_predecessor_manifest"] == FIXED["f64_parent_units"]
         and C["floating_query_predecessor_component"] == FIXED["floating_parent_component"]
         and C["floating_query_predecessor_owner"] == FIXED["floating_parent_owner"]
         and C["floating_query_predecessor_construction"] == FIXED["floating_parent_construction"]
         and C["floating_query_predecessor_manifest"] == FIXED["floating_parent_units"],
         "explicit whole original/c7/F64/floating/tracked source ancestry")
    need(PC["candidate_owner"] == FIXED["scalar_parent_owner"]
         and PCI["parent_owner"] == FIXED["parent"]
         and PCI["candidate_owner"] == FIXED["scalar_parent_owner"]
         and FC["candidate_owner"] == FIXED["f64_parent_owner"]
         and FCI["parent_owner"] == FIXED["parent"]
         and FCI["candidate_owner"] == FIXED["f64_parent_owner"]
         and FCI["ordered_literal_edits"][:-1] == PCI["ordered_literal_edits"]
         and FCI["ordered_literal_edits"][-1:] == FC["direct_predecessor_literal_edits"]
         and C["scalar_parent_to_f64_literal_edits"] == FC["direct_predecessor_literal_edits"]
         and FLC["candidate_owner"] == FIXED["floating_parent_owner"]
         and FLCI["parent_owner"] == FIXED["parent"]
         and FLCI["candidate_owner"] == FIXED["floating_parent_owner"]
         and FLCI["ordered_literal_edits"][:-1] == FCI["ordered_literal_edits"]
         and FLCI["ordered_literal_edits"][-1:] == FLC["direct_predecessor_literal_edits"]
         and C["f64_parent_to_floating_literal_edits"] == FLC["direct_predecessor_literal_edits"]
         and CI["ordered_literal_edits"][:-1] == FLCI["ordered_literal_edits"]
         and CI["ordered_literal_edits"][-1:] == C["direct_predecessor_literal_edits"]
         and len(CI["ordered_literal_edits"]) == C["exact_literal_edit_count"] == 6,
         "five whole parent edits and only one tracked metadata complete-block replacement")
    replay(old_owner, scalar_owner, PCI["ordered_literal_edits"])
    replay(scalar_owner, f64_owner, FC["direct_predecessor_literal_edits"])
    replay(old_owner, f64_owner, FCI["ordered_literal_edits"])
    replay(f64_owner, floating_owner, FLC["direct_predecessor_literal_edits"])
    replay(old_owner, floating_owner, FLCI["ordered_literal_edits"])
    replay(floating_owner, new_owner, C["direct_predecessor_literal_edits"])
    need(C["changed_source_language"] == "HIA"
         and C["changed_compilation_unit"] == "owners"
         and C["original_no_grad_history_zero_domains_unchanged"] is True
         and C["original_Bool_I64_value98_domain_unchanged"] is True
         and C["tracked_metadata_domain_extended"] is True
         and C["query_domain"]["opcodes_by_dtype"] ==
             {"0": [13, 96], "1": [13, 96, 98], "2": [13, 96, 98],
              "4": [13, 96], "5": [13, 96], "6": [13, 96]}
         and C["query_domain"]["metadata_dtypes"] == [0, 1, 2, 4, 5, 6]
         and C["query_domain"]["metadata_requires_grad"] == "any original u64 value"
         and C["query_domain"]["metadata_history_opcode"] == "any original u64 value"
         and C["query_domain"]["value98_dtypes"] == [1, 2]
         and C["query_domain"]["value98_requires_grad"] == 0
         and C["query_domain"]["value98_history_opcode"] == 0
         and C["query_domain"]["original_trial_success_and_complete_equality_mandatory"] is True
         and C["query_domain"]["all_floating_value98_excluded"] is True
         and C["owner_preservation_condition"] == FLC["owner_preservation_condition"]
         and C["global_housekeeping"] == FLC["global_housekeeping"]
         and C["response_ownership"] == FLC["response_ownership"]
         and C["preserved_borders"] == FLC["preserved_borders"],
         "only metadata descriptor-state eligibility changes; original successful trial, equality and every value98 border remain")
    for proof_role, before_role, after_role in (
            ("portable_derivation", "portable", "portable_candidate"),
            ("probe_composer_derivation", "probe_composer", "probe_composer_candidate")):
        proof = decode(inputs.read(FIXED[proof_role]))
        before, after = inputs.read(FIXED[before_role]), inputs.read(FIXED[after_role])
        need(proof["before"] == FIXED[before_role] and proof["after"] == FIXED[after_role],
             "exact versioned original-module identity route")
        replay(before, after, proof["ordered_literal_edits"])
    original_B = module(inputs, FIXED["portable"], "owner_query_original_portable")
    B = module(inputs, FIXED["portable_candidate"], "owner_query_candidate_portable")
    F = module(inputs, FIXED["f64_parent_portable"], "owner_query_F64_parent_portable")
    FL = module(inputs, FIXED["floating_parent_portable"], "owner_query_floating_parent_portable")
    f64_portable_proof = decode(inputs.read(FIXED["f64_parent_portable_derivation"]))
    replay(inputs.read(FIXED["portable"]), inputs.read(FIXED["f64_parent_portable"]),
           f64_portable_proof["ordered_literal_edits"])
    current_portable_proof = decode(inputs.read(FIXED["portable_derivation"]))
    floating_portable_proof = decode(inputs.read(FIXED["floating_parent_portable_derivation"]))
    replay(inputs.read(FIXED["portable"]), inputs.read(FIXED["floating_parent_portable"]),
           floating_portable_proof["ordered_literal_edits"])
    need(current_portable_proof["current_predecessor"] == FIXED["floating_parent_portable"]
         and current_portable_proof["current_predecessor_owner"] == FIXED["floating_parent_owner"],
         "exact immediate portable support-identity parent")
    replay(inputs.read(FIXED["floating_parent_portable"]), inputs.read(FIXED["portable_candidate"]),
           current_portable_proof["direct_predecessor_literal_edits"])
    original_Q = module(inputs, FIXED["probe_composer"], "owner_query_original_probe_composer")
    Q = module(inputs, FIXED["probe_composer_candidate"], "owner_query_candidate_probe_composer")
    original_functions = definitions(inputs.read(FIXED["portable"]))
    candidate_functions = definitions(inputs.read(FIXED["portable_candidate"]))
    need(original_functions == candidate_functions == definitions(inputs.read(FIXED["f64_parent_portable"]))
         == definitions(inputs.read(FIXED["floating_parent_portable"]))
         and B.LIMITS == F.LIMITS == FL.LIMITS == original_B.LIMITS,
         "all complete original portable function bodies and strict limits are unchanged")
    need(original_B.SUPPORT["owners"] == FIXED["parent"]["sha256"]
         and B.SUPPORT["owners"] == FIXED["candidate"]["sha256"]
         and {k: v for k, v in original_B.SUPPORT.items() if k != "owners"} ==
             {k: v for k, v in B.SUPPORT.items() if k != "owners"},
         "only the exact explicitly versioned Owner source support identity changes")
    old_U, new_U = decode(inputs.read(FIXED["units"])), decode(inputs.read(FIXED["new_units"]))
    need(new_U["parent_complete_unit_inputs"] == FIXED["units"]
         and len(old_U["complete_units"]) == len(new_U["complete_units"]) == 64,
         "complete64 parent and candidate unit populations")
    bodies, old_bodies, core, records, routes = {}, {}, {}, [], []
    for before, after in zip(old_U["complete_units"], new_U["complete_units"]):
        name = before["name"]
        expected = copy.deepcopy(before)
        expected["parent_current"] = before["candidate"]
        expected["changed_from_current"] = name == "owners"
        if name == "owners":
            expected["candidate"] = dict(FIXED["candidate"], name="owners")
            for flag in ("changed_from_typed", "changed_from_mean", "changed_from_union"):
                expected[flag] = True
        need(after == expected, "entire successor unit row and all ancestry fields are exact")
        left, right = inputs.read(unit_pin(before, "candidate")), inputs.read(unit_pin(after, "candidate"))
        need((name == "owners" and left == old_owner and right == new_owner) or
             (name != "owners" and left == right), "exact one changed whole unit")
        parsed = B.parse_source(right, unit=True)
        relative = "units/" + name + ".hepta"
        bodies[relative], old_bodies[relative] = right, left
        records.append(dict(name=name, path=relative, raw=right, parsed=parsed))
        if name not in B.SUPPORT:
            for function, body in parsed["definitions"].items():
                need(function not in core, "one complete core function")
                core[function] = body
        routes.append(dict(name=name, before=identity(left), after=identity(right),
                           whole_equal=left == right))
    f64_U = decode(inputs.read(FIXED["f64_parent_units"]))
    need(len(f64_U["complete_units"]) == 64, "complete exact F64-only parent64")
    f64_routes = []
    for parent_row, current_row in zip(f64_U["complete_units"], new_U["complete_units"]):
        need(parent_row["name"] == current_row["name"], "same ordered F64/current unit")
        expected = copy.deepcopy(parent_row)
        if parent_row["name"] == "owners":
            expected["candidate"] = dict(FIXED["candidate"], name="owners")
        need(current_row == expected, "current manifest changes only the whole Owner candidate pin")
        before = inputs.read(unit_pin(parent_row, "candidate"))
        after = inputs.read(unit_pin(current_row, "candidate"))
        need((parent_row["name"] == "owners" and before == f64_owner and after == new_owner)
             or before == after, "all63 immediate-parent unit bodies are unchanged")
        f64_routes.append(dict(name=parent_row["name"], before=identity(before), after=identity(after),
                               whole_equal=before == after))
    floating_U = decode(inputs.read(FIXED["floating_parent_units"]))
    need(len(floating_U["complete_units"]) == 64, "complete exact floating parent64")
    floating_routes = []
    for parent_row, current_row in zip(floating_U["complete_units"], new_U["complete_units"]):
        need(parent_row["name"] == current_row["name"], "same ordered floating/current unit")
        expected = copy.deepcopy(parent_row)
        if parent_row["name"] == "owners":
            expected["candidate"] = dict(FIXED["candidate"], name="owners")
        need(current_row == expected, "current manifest changes only the whole Owner candidate pin")
        before = inputs.read(unit_pin(parent_row, "candidate"))
        after = inputs.read(unit_pin(current_row, "candidate"))
        need((parent_row["name"] == "owners" and before == floating_owner and after == new_owner)
             or before == after, "all63 immediate floating-parent unit bodies are unchanged")
        floating_routes.append(dict(name=parent_row["name"], before=identity(before), after=identity(after),
                                    whole_equal=before == after))
    dtype_evidence = verify_dtype_evidence(inputs, B, C)
    tracked_context = verify_tracked_context(inputs, B, C, floating_owner, new_owner)
    E, S = decode(inputs.read(FIXED["construction_parent"])), decode(inputs.read(FIXED["source_baseline"]))
    PM = decode(inputs.read(FIXED["plan_manifest"]))
    need(S["complete_plan_manifest"] == FIXED["plan_manifest"]
         and PM["complete_ordered_parts"] == I["plan_parts"], "complete original multipart aggregate-order source")
    plan_boundary = plan_pin_boundary_controls(inputs, PM["complete_ordered_parts"]) if controls else []
    plan_raw = b"".join(original_plan_part(inputs, PM["complete_ordered_parts"], pin)
                        for pin in I["plan_parts"])
    need(identity(plan_raw) == wanted(S["complete_plan_identity"]), "entire original aggregate-order plan")
    order = decode(plan_raw)[E["aggregate_reconstruction"]["base_order_field"]]
    order += E["aggregate_reconstruction"]["appended_functions"]
    need(len(order) == len(set(order)) == len(core) == 4019 and set(order) == set(core),
         "complete original aggregate order and all4019 function bodies")
    aggregate = E["aggregate_reconstruction"]["fixed_header"].encode("ascii") + b"".join(core[name] for name in order)
    need(identity(aggregate) == E["candidate_source"], "entire unchanged core aggregate")
    bodies["runtime.hepta"] = old_bodies["runtime.hepta"] = aggregate
    original_manifest = copy.deepcopy(E["manifest"])
    manifest = copy.deepcopy(original_manifest)
    owner_entry = next(row for row in manifest["units"] if row["name"] == "owners")
    owner_entry["sha256"] = FIXED["candidate"]["sha256"]
    parent_positive = portable_check(original_B, original_manifest, old_bodies)
    candidate_positive = portable_check(B, manifest, bodies)
    adapter = types.SimpleNamespace(need=need, identity=identity)
    graph = Q.check_global(B, records, adapter, dict(functions=256, blocks=2560, instructions=8192), 32768)
    need(graph["source_call_prediction"] == dict(all_calls=45478, external_calls=31889,
              strict_limit=32768, actual_ELF_rows_received=False)
         and graph["global_exports"] == 4030 and graph["total_native_defined_functions"] == 4047,
         "actual complete candidate graph with original strict external bound")
    original_probe = inputs.read(FIXED["probe"])
    old_joint, unused, old_inverse = original_Q.compose_sources(original_B, old_owner, original_probe, adapter)
    original_Q.check_inverse(old_joint, old_inverse, adapter)
    need(identity(old_joint) == wanted(E["probe"]["owner_probe"]), "whole original Owner/probe composition retained")
    joint, joint_parsed, inverse = Q.compose_sources(B, new_owner, original_probe, adapter)
    Q.check_inverse(joint, inverse, adapter)
    probe_records = records[:-1] + [dict(name="owners_probe", path="qualification/owners_probe.hepta",
                                         raw=joint, parsed=joint_parsed)]
    probe_graph = Q.check_global(B, probe_records, adapter,
                                dict(functions=256, blocks=2560, instructions=8192), 32768)
    need(probe_graph["source_call_prediction"] == dict(all_calls=45486, external_calls=31896,
              strict_limit=32768, actual_ELF_rows_received=False)
         and probe_graph["total_native_defined_functions"] == 4048,
         "whole separate unchanged original probe on the candidate Owner")
    structure = module(inputs, FIXED["structure"], "owner_query_original_structure")
    SSA = module(inputs, FIXED["SSA"], "owner_query_original_SSA")
    typed = module(inputs, FIXED["typed_calls"], "owner_query_original_typed_calls")
    modules = dict(aggregate=B.parse_source(aggregate))
    for record in records:
        if record["name"] in B.SUPPORT:
            modules[record["name"]] = record["parsed"]
    structure_rows = []
    for scope, parsed in modules.items():
        for name, body in parsed["definitions"].items():
            structure.check_function(name, body)
            header = B.HEADER.match(body)
            need(header is not None and header[1] == name.encode("ascii")
                 and header[5].startswith(b"entry("), "complete actual selected function header")
            prefix = b"block " + header[5][6:-1] + b"("
            entries = [line for line in body.splitlines() if line.startswith(prefix) and line.endswith(b")")]
            need(len(entries) == 1 and entries[0][len(prefix):-1] == header[2],
                 "function and entry names/types/order remain exact")
            highest = SSA.highest_slot(body)
            need(highest <= 2047, "unchanged original per-function SSA slot bound")
            structure_rows.append(dict(scope=scope, name=name, body=identity(body), highest_slot=highest))
    calls = typed.scoped_calls(modules)
    need(len(calls) == len(structure_rows) == 4047 and sum(row["calls"] for row in calls) == 45478,
         "all complete actual structural, SSA, typed-call and DAG results")
    negative, source_cases, predecessor_cases, f64_cases, floating_cases, migrations, floating_migrations = [], [], [], [], [], [], []
    if controls:
        negative.append(dict(name="original-checker-rejects-new-Owner",
            result=portable_check(original_B, manifest, bodies, "changed pinned support unit: owners")))
        negative.append(dict(name="candidate-checker-rejects-old-Owner",
            result=portable_check(B, original_manifest, old_bodies, "changed pinned support unit: owners")))
        scalar_bodies, scalar_manifest = dict(old_bodies), copy.deepcopy(original_manifest)
        scalar_bodies["units/owners.hepta"] = scalar_owner
        next(row for row in scalar_manifest["units"] if row["name"] == "owners")["sha256"] = FIXED["scalar_parent_owner"]["sha256"]
        negative.append(dict(name="candidate-checker-rejects-current-c7-Owner",
            result=portable_check(B, scalar_manifest, scalar_bodies, "changed pinned support unit: owners")))
        f64_bodies, f64_manifest = dict(old_bodies), copy.deepcopy(original_manifest)
        f64_bodies["units/owners.hepta"] = f64_owner
        next(row for row in f64_manifest["units"] if row["name"] == "owners")["sha256"] = FIXED["f64_parent_owner"]["sha256"]
        negative.append(dict(name="candidate-checker-rejects-F64-only-Owner",
            result=portable_check(B, f64_manifest, f64_bodies, "changed pinned support unit: owners")))
        negative.append(dict(name="F64-only-checker-rejects-current-floating-Owner",
            result=portable_check(F, manifest, bodies, "changed pinned support unit: owners")))
        floating_bodies, floating_manifest = dict(old_bodies), copy.deepcopy(original_manifest)
        floating_bodies["units/owners.hepta"] = floating_owner
        next(row for row in floating_manifest["units"] if row["name"] == "owners")["sha256"] = FIXED["floating_parent_owner"]["sha256"]
        negative.append(dict(name="candidate-checker-rejects-floating-Owner",
            result=portable_check(B, floating_manifest, floating_bodies, "changed pinned support unit: owners")))
        negative.append(dict(name="floating-checker-rejects-tracked-Owner",
            result=portable_check(FL, manifest, bodies, "changed pinned support unit: owners")))
        left = b'oq_sizes_zero:usize = const() {"value":0}'
        right = b'oq_sizes_zero:usize = const() {"value":1}'
        need(new_owner.count(left) == 1, "one exact mutated candidate support source control")
        variant = new_owner.replace(left, right, 1)
        variants, variant_manifest = dict(bodies), copy.deepcopy(manifest)
        variants["units/owners.hepta"] = variant
        next(row for row in variant_manifest["units"] if row["name"] == "owners")["sha256"] = identity(variant)["sha256"]
        negative.append(dict(name="candidate-checker-rejects-changed-whole-support-body",
            result=portable_check(B, variant_manifest, variants, "changed pinned support unit: owners")))
        unit_path = "units/main_callforward_3908_v1_57.hepta"
        unit = bodies[unit_path]
        export = re.search(rb"^exports\(([^)]*)\)\n", unit, re.M)
        names = export[1].decode("ascii").split(",")
        for missing in MISSING_EXPORTS:
            need(names.count(missing) == 1, "exact current required exported helper")
            changed_line = ("exports(" + ",".join(name for name in names if name != missing) + ")\n").encode("ascii")
            variant = unit[:export.start()] + changed_line + unit[export.end():]
            variants, variant_manifest = dict(bodies), copy.deepcopy(manifest)
            variants[unit_path] = variant
            next(row for row in variant_manifest["units"] if row["path"] == unit_path)["sha256"] = identity(variant)["sha256"]
            negative.append(dict(name="original-export-guard-rejects-" + missing,
                result=portable_check(B, variant_manifest, variants, "core unit must export all its functions")))
        predecessor_cases, f64_cases, floating_cases, source_cases, migrations, floating_migrations = tracked_classifier_controls(
            inputs, B, scalar_owner, f64_owner, floating_owner, new_owner, actual_parent)
    report = dict(schema="heptatorch.tracked-metadata-owner-preservation.actual-source-admission.v1",
        status="PASS_ACTUAL_TRACKED_METADATA_OWNER_CPYTHON_SOURCE_ONLY", source_input=input_pin,
        component=FIXED["component"], candidate_owner=FIXED["candidate"],
        parent_owner=FIXED["parent"], core_aggregate=identity(aggregate),
        compiled_python_inputs=compiled, compiled_python_input_count=len(compiled),
        complete_unit_routes=routes, unchanged_units=sum(row["whole_equal"] for row in routes),
        original_portable_positive=parent_positive, candidate_portable_positive=candidate_positive,
        portable_rejection_control_count=len(negative), complete_portable_rejections=negative,
        original_plan_pin_boundary_control_count=len(plan_boundary),
        complete_original_plan_pin_boundary_controls=plan_boundary,
        source_classifier_control_count=len(source_cases), source_classifier_positive_count=sum(row["selected"] == "preserve" for row in source_cases),
        source_classifier_fallback_count=sum(row["selected"] == "commit" for row in source_cases),
        complete_classifier_source_controls=source_cases, source_helper_replies_are_explicit_fixtures=True,
        predecessor_source_classifier_control_count=len(predecessor_cases),
        complete_predecessor_classifier_source_controls=predecessor_cases,
        predecessor_candidate_owner=FIXED["scalar_parent_owner"],
        current_predecessor_complete_inverse_verified=True,
        f64_predecessor_candidate_owner=FIXED["f64_parent_owner"],
        f64_predecessor_source_classifier_control_count=len(f64_cases),
        complete_f64_predecessor_classifier_source_controls=f64_cases,
        complete_f64_predecessor_unit_routes=f64_routes,
        f64_predecessor_unchanged_units=sum(row["whole_equal"] for row in f64_routes),
        floating_predecessor_candidate_owner=FIXED["floating_parent_owner"],
        floating_predecessor_source_classifier_control_count=len(floating_cases),
        complete_floating_predecessor_classifier_source_controls=floating_cases,
        complete_floating_predecessor_unit_routes=floating_routes,
        floating_predecessor_unchanged_units=sum(row["whole_equal"] for row in floating_routes),
        complete_floating_parent_domain_migrations=floating_migrations,
        floating_parent_domain_migration_count=len(floating_migrations),
        complete_actual_parent_SOURCE_prerequisite=actual_parent_receipt,
        actual_parent_all375_control_rows_replayed=bool(controls),
        explicit_domain_migration_count=len(migrations),
        complete_explicit_domain_migrations=migrations,
        complete_authoritative_dtype_evidence=dtype_evidence,
        complete_tracked_metadata_semantic_context=tracked_context,
        original_no_grad_history_zero_domains_unchanged=True,
        original_Bool_I64_value98_domain_unchanged=True,
        all_floating_value98_remain_fallback=True,
        tracked_metadata_dtypes=[0, 1, 2, 4, 5, 6],
        tracked_metadata_requires_grad_and_history_eligibility_extended=True,
        original_trial_execution_and_complete_byte_equality_unchanged=True,
        legitimate_refresh_changes_may_still_change_Owner=True,
        public_whole_call_refusal_qualification=False,
        same_job_native_execution_required_for_future_qualification=True,
        changed_source_language="HIA", changed_compilation_unit="owners",
        arithmetic_core_aggregate_changed=False, C11_execution_bridge_changed=False,
        native_failure_case_reexecuted=False,
        actual_HIA_source_control_flow_interpreted=bool(controls), actual_HIA_compiler=False,
        actual_native=False, actual_Torch=False, full_PyTorch_qualification=False,
        actual_CPython=True, native_qualification_granted=False,
        global_source_counts=graph["source_call_prediction"], probe_source_counts=probe_graph["source_call_prediction"],
        complete_defined_functions=4047, complete_exported_functions=4030,
        original_probe_source=FIXED["probe"], candidate_owner_probe=identity(joint),
        complete_original_probe_inverse=identity(encode(old_inverse)),
        complete_candidate_probe_inverse=identity(encode(inverse)),
        complete_structure_SSA=identity(encode(structure_rows)), complete_typed_calls=identity(encode(calls)),
        primary_present=False, complete_retention_errors=[])
    if controls:
        need(len(negative) == 14 and len(source_cases) == 277 and len(plan_boundary) == 10
             and len(predecessor_cases) == 76 and len(f64_cases) == 106 and len(floating_cases) == 193
             and len(migrations) == 13 and len(floating_migrations) == 6
             and report["f64_predecessor_unchanged_units"] == report["floating_predecessor_unchanged_units"] == 63
             and report["source_classifier_positive_count"] == 97
             and report["source_classifier_fallback_count"] == 180,
             "all actual new source controls complete")
    if output is not None:
        saved = {}
        for name, value in (("main-graph.json", graph), ("probe-graph.json", probe_graph),
                            ("owner-probe-inverse.json", inverse), ("original-probe-inverse.json", old_inverse),
                            ("structure-SSA.json", structure_rows), ("typed-calls.json", calls)):
            data = encode(value)
            path = output / name
            with path.open("xb") as stream:
                need(stream.write(data) == len(data), "whole supplemental source result write")
                stream.flush()
                os.fsync(stream.fileno())
            saved[name] = dict(path=name, **identity(data))
        report["complete_saved_outputs"] = saved
    report["complete_source_inputs"] = inputs.finish()
    report["complete_source_input_count"] = len(report["complete_source_inputs"])
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repository).resolve(strict=True)
    output = Path(args.output).absolute()
    need(output == output.resolve() and not output.exists(), "fresh normalized source output directory")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.tracked-metadata-owner-preservation.actual-source-admission.v1",
                  status="FAIL", actual_CPython=True, actual_HIA_compiler=False, actual_native=False,
                  actual_Torch=False, primary_present=False, complete_retention_errors=[])
    primary = None
    try:
        path = path_under(root, args.input)
        with path.open("rb") as stream:
            initial = os.fstat(stream.fileno())
            need(stat.S_ISREG(initial.st_mode) and 0 <= initial.st_size <= 1 << 20,
                 "bounded regular complete source input")
            raw = stream.read((1 << 20) + 1)
            need(stream.read(1) == b"" and len(raw) == initial.st_size,
                 "whole bounded source input and EOF")
            final = os.fstat(stream.fileno())
        fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(initial, key) == getattr(final, key) for key in fields)
             and identity(raw)["sha256"] == args.input_sha256,
             "stable whole source input and exact SHA")
        input_pin = dict(path=args.input, **identity(raw))
        report = verify(root, input_pin, controls=True, output=output)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        try:
            data = encode(report)
            need(len(data) <= 1 << 24, "bounded whole source report")
            path = output / "source-report.json"
            with path.open("xb") as stream:
                need(stream.write(data) == len(data), "complete source report write")
                stream.flush()
                os.fsync(stream.fileno())
            need(path.read_bytes() == data, "whole source report readback")
            summary = dict(status=report["status"], source_report=identity(data),
                primary_present=report["primary_present"], actual_CPython=True,
                actual_HIA_compiler=False, actual_native=False, actual_Torch=False)
            print(json.dumps(summary, sort_keys=True))
        except BaseException as retention:
            if primary is not None:
                primary.add_note("complete source retention also failed: " + repr(retention))
            else:
                raise


if __name__ == "__main__":
    main()
