#!/usr/bin/env python3
"""Restore and qualify cumulative V25r2 error-gradient HIA support.

Keep all thirty-six V24 phases and their frozen numerical references. Add a
forty-six-file source forward/reverse and all sixteen original error-gradient
cases with thirty-two actual-Torch error events. Explicit metadata bindings
retain complete original qualifier and predecessor-entry byte inverses.
"""
import argparse
import ast
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import sys
import traceback
import types


PACKAGE = 'tools/current_runtime/rankn_error_grad_r41_v2'
TRACKED_PACKAGE = "tools/current_runtime/rankn_tracked_seed_r41_v1"
AXES_PACKAGE = "tools/current_runtime/rankn_seed_axes_r41_v1"
AXES_NATIVE_INPUTS = {'bytes': 912, 'sha256': 'ad791638fcb55faa47ad27394e4f9152c4c3ccc04a53ecdaeaef34f4080d8cb6'}
PREVIOUS_ENTRY_PATH = 'tools/current_runtime/rankn_leaf_selfmul_r41_v1/reproduce.py'
PRIOR_PUBLIC_PINS = {'tools/current_runtime/rankn_seed_axes_r41_v1/reproduce.py': {'bytes': 46500, 'sha256': '17ccf58fa13bec6341133da51f9bfb5bf4ddd25ace9d8a83f66057eca4f6666d'}, 'tools/current_runtime/rankn_seed_axes_r41_v1/test_launcher.py': {'bytes': 14663, 'sha256': '85504411386165c307a00ebcbab2a8a01bb8f2955794434dcf0921357d5548ff'}, 'tools/current_runtime/rankn_seed_axes_r41_v1/ENTRY_BINDING.json': {'bytes': 31401, 'sha256': 'd53ea7c9f011f90c4f188f0a9155833c865e4fb9030bcf76b512402b523eca84'}, 'tools/current_runtime/rankn_seed_axes_r41_v1/LAUNCHER_BINDING.json': {'bytes': 3114, 'sha256': '16dc2b453e8051eedd9d49ad84a2838d2253c897ee28ac90729e8a669f924220'}, 'tools/current_runtime/rankn_seed_axes_r41_v1/FINISH_BINDING.json': {'bytes': 1375, 'sha256': 'be2e6c5d7c2e8c85150a0e42b94d6f193b77bf943e913c38fc9291b71b147c8e'}, 'tools/current_runtime/rankn_seed_axes_r41_v1/qualify_complex.py': {'bytes': 48695, 'sha256': 'eec7b3ff9f817f1781364cb29d531b45395da04f12588734cdfe3053e66c533c'}, 'tools/current_runtime/rankn_seed_axes_r41_v1/COMPLEX_BINDING.json': {'bytes': 4921, 'sha256': '95d83a3235c51819a0c52c7e11003eeb2f760dffb797cade83ce21715900327e'}, 'tools/current_runtime/rankn_seed_axes_r41_v1/frontend-after-index.json': {'bytes': 1649, 'sha256': '749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813'}, 'tools/current_runtime/rankn_view_seed_r41_v1/reproduce.py': {'bytes': 51286, 'sha256': 'ba82e52e8408190716f632403fa407c46696a9cc6748ad10246d60d4efe7a6e1'}, 'tools/current_runtime/rankn_view_seed_r41_v1/test_launcher.py': {'bytes': 14663, 'sha256': 'cc338de1c9123e1b760944762241e69de89709cfa0a26fa120685847f015b026'}, 'tools/current_runtime/rankn_view_seed_r41_v1/ENTRY_BINDING.json': {'bytes': 17770, 'sha256': 'a190fe3be8f7160004dad19dd4400be2873f4daad231a0ad24f2b56853fe60e1'}, 'tools/current_runtime/rankn_view_seed_r41_v1/LAUNCHER_BINDING.json': {'bytes': 3018, 'sha256': 'e6a2dd41dfdf7f62b2f1d947a532f2fcf04d068a5db84c376825e86e673bb9f8'}, 'tools/current_runtime/rankn_view_seed_r41_v1/FINISH_BINDING.json': {'bytes': 1375, 'sha256': 'be2e6c5d7c2e8c85150a0e42b94d6f193b77bf943e913c38fc9291b71b147c8e'}, 'tools/current_runtime/rankn_view_seed_r41_v1/qualify_complex.py': {'bytes': 48703, 'sha256': '43da1c351e205d1571f139551eeaa87f8d910117b5f5e87d031522c7726016d7'}, 'tools/current_runtime/rankn_view_seed_r41_v1/COMPLEX_BINDING.json': {'bytes': 4941, 'sha256': 'd29e7a33cd56b3123886ad49ddadb807cd7e56a4186e9a37fd26547633001031'}, 'tools/current_runtime/rankn_view_seed_r41_v1/frontend-after-index.json': {'bytes': 1649, 'sha256': '749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813'}, 'tools/current_runtime/rankn_leaf_selfmul_r41_v1/reproduce.py': {'bytes': 61498, 'sha256': 'f5fec975df069af5e653e09325017a6e58f21148ea49ce4c58120528a646ac46'}, 'tools/current_runtime/rankn_leaf_selfmul_r41_v1/test_launcher.py': {'bytes': 14669, 'sha256': '4e9d713ec7954a2fa2f383401e3c7d56db6c3880d07ff38f1f1e50f671652db1'}, 'tools/current_runtime/rankn_leaf_selfmul_r41_v1/ENTRY_BINDING.json': {'bytes': 28585, 'sha256': '8a3777685455532e42061b7491bcc249b710921e5f925862eb920a834fee31b4'}, 'tools/current_runtime/rankn_leaf_selfmul_r41_v1/LAUNCHER_BINDING.json': {'bytes': 3025, 'sha256': '0b4bc23a2c08c97fb2f3a818dfd6fed9409247dcf034f8bfb6f01539670a479a'}, 'tools/current_runtime/rankn_leaf_selfmul_r41_v1/FINISH_BINDING.json': {'bytes': 1375, 'sha256': 'be2e6c5d7c2e8c85150a0e42b94d6f193b77bf943e913c38fc9291b71b147c8e'}, 'tools/current_runtime/rankn_leaf_selfmul_r41_v1/qualify_complex.py': {'bytes': 48678, 'sha256': 'f4e58967c803411fe5170aa0cfc03ad0a5c5b19441cc997268f14dd8a7ddfdaf'}, 'tools/current_runtime/rankn_leaf_selfmul_r41_v1/COMPLEX_BINDING.json': {'bytes': 4892, 'sha256': '57674a22095e74aba7694b39c38d94ce60a7fba979a6da68d48444b72a2b4740'}, 'tools/current_runtime/rankn_leaf_selfmul_r41_v1/frontend-after-index.json': {'bytes': 1649, 'sha256': '749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813'}}
VIEW_QUALIFIER_PIN = {'bytes': 19213, 'sha256': 'f800a11b0980647ee6dbd1eaabfc3e2270b1f8312f4e268888366df5704ec4c9'}
VIEW_RESOURCE_PIN = {'bytes': 2123, 'sha256': '2b360c2a7155e6a5aabf43ae255ec6d51562eacd5fb3672fb211fc644f0f298e'}
VIEW_BINDING_PIN = {'bytes': 3403, 'sha256': 'b8cc4dbeee1c95acd40dacd8e9665a9a74248f1f0b69e6e30fefb0c09babbadf'}
VIEW_PACKAGE = "tools/current_runtime/rankn_view_seed_r41_v1"
VIEW_NATIVE_INPUTS = {'bytes': 911, 'sha256': '0cf2b5d5f611c31118383ecc1ba35cc9ba1d4ea0e217e651e50a78894f68e8dd'}
ADDITIONAL_QUALIFICATION_PINS = {'qualify_leaf.py': {'bytes': 5548, 'sha256': '4ce48d455313b0e27836e11df3a1b1dad8ae512a0f4917a62c633ad31c4790be'}, 'LEAF16_SOURCE_INPUTS.json': {'bytes': 2951, 'sha256': 'f3e32d23d75fd06a7ba8b81a4af0edbb0dace94d0bc5dcfb36309b101ac3092a'}, 'LEAF16_QUALIFIER_BINDING.json': {'bytes': 1241, 'sha256': '20588b063486011582acf46ba1d08bb827cfe5afdb29e7d6efd293b75ba9073c'}, 'qualify_computed.py': {'bytes': 19373, 'sha256': 'cdbc4095c7bb3288eb2188432461a008e590a01d250700f2e568f69dea04ed1c'}, 'COMPUTED6_SOURCE_INPUTS.json': {'bytes': 2468, 'sha256': '51e8686bd263187366d8d5caa31086a9a0546e6414235f348b24630b4d15109f'}, 'COMPUTED6_BINDING.json': {'bytes': 2780, 'sha256': '6e39fb32f0342b032025be3cf50c88bdbc2c882b70f0e8cbf7bd2816a9fcd112'}}
LEAF_PACKAGE = "tools/current_runtime/rankn_leaf_selfmul_r41_v1"
LEAF_NATIVE_INPUTS = {'bytes': 915, 'sha256': '0bff6b8bf813f746fe65d431e2fe0b40b5d88bda46a8dd1509e11f8c5a760162'}
QUALIFIER_METADATA_PINS = {'qualify_seed.py': {'bytes': 19246, 'sha256': '6bada0bd89c95aa9e4c43f2010a6aff3522bb6c94c21658aa68431e78aeb8edd'}, 'qualify_view.py': {'bytes': 19243, 'sha256': '10d299603670d571b8a02038761443988fce2910441ab0a2351025b0a3ef3e74'}, 'qualify_computed.py': {'bytes': 19406, 'sha256': '8d8963810a45d26ab278234d7f4bc43b57a31b9fb76c0dae5e0fc80c2be766f4'}, 'METADATA_BINDINGS.json': {'bytes': 3975, 'sha256': '9f2134d6d4f8babd659ca6f0add5a68865715b1dbf581bdb174912fbb6cdb051'}}
ERROR_QUALIFICATION_PINS = {'qualify_error.py': {'bytes': 20528, 'sha256': '76ed405ea17913fe097f329a6b4f51ce2e790f629db864c68bd90c854b826357'}, 'ERROR16_SOURCE_INPUTS.json': {'bytes': 2911, 'sha256': 'e143bb1bf732944977da0a138b8b0e6af6a56ee2e5600b716eb30b55fffaab91'}, 'ERROR16_QUALIFIER_BINDING.json': {'bytes': 13249, 'sha256': '8b9cd30000181c548129ccde514d2ba7ef96761549fa638cb4a675c85c601f18'}}
ERROR_ORIGINAL_PACKAGE = "tools/current_runtime/rankn_error_grad_r41_v1"
COMPLEX_PACKAGE = "tools/current_runtime/rankn_f64_complex_joint_r41_v1"
CAPACITY_PACKAGE = "tools/current_runtime/rankn_capacity_r41_v1"
ENGINE = "tools/current_runtime/rankn_f64_entry_r41_v1/run.py"
ENGINE_PIN = {"bytes": 35999, "sha256": "26fd8de9b26751a2606e78c0ede9e2b122116234850a60ce136ed67bcb8b618b"}
NATIVE_INPUTS = {'bytes': 917, 'sha256': 'cd7380c8e866a2d3e6b42760e387268c10f7d3795b6d027764bc8f717759117b'}
TRACKED_NATIVE_INPUTS = {"bytes": 914, "sha256": "c176ae9f06293c9180883370d54c7431e777a7e58b017de34b3708c77d81b497"}
COMPLEX_NATIVE_INPUTS = {"bytes": 921, "sha256": "d40dae1be8e46854eedf206cf0eea121e528dd785683325254465c88a9bc4230"}
CAPACITY_NATIVE_INPUTS = {"bytes": 907, "sha256": "c8ec206c9dd9a77b480c78ff5e115987748d20fd91b7895b5c843d5feed70e80"}
FRONTEND_INPUTS = {"bytes": 1116, "sha256": "57543d16b9605ba35fec6fa00c6d2e6c37f187b20bfdf0a95d5d356bbec5856d"}
CLIENT_INDEX = {"bytes": 1649, "sha256": "749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813"}
QUALIFIER_PIN = {'bytes': 48702, 'sha256': '07d1f67f9e2904b7a54a221ea3d4753ce065fe821bec2370086bdbf9e976900a'}
PREVIOUS_QUALIFIER_PIN = {"bytes":48682,"sha256":"37c99ec7ceb9dc32fa6a0e32b40010836f8d2affd3c606f63d2ee2146ebe4963"}
ORIGINAL_COMPLEX_QUALIFIER_PIN = {'bytes': 48584, 'sha256': '6c837cceb4197b86c82bdf8d392dcc439e0846673dc6cdece0d7679430bd7fc3'}
COMPLEX_BINDING_PIN = {'bytes': 5384, 'sha256': '052c2c1b196bfe65d822738fa259e0e87500551725b6a8b5218ca4339c3bfa1f'}
PREVIOUS_ENTRY_PIN = {'bytes': 61498, 'sha256': 'f5fec975df069af5e653e09325017a6e58f21148ea49ce4c58120528a646ac46'}
FINISH_BINDING_PIN = {'bytes': 1375, 'sha256': 'be2e6c5d7c2e8c85150a0e42b94d6f193b77bf943e913c38fc9291b71b147c8e'}
AXES_INPUTS = {
    "REFERENCE.json": {
        "bytes": 851,
        "sha256": "19333c9fe21b9fd3d30208967d6d6a079a7c4e208e12832e7fbd4b6d3122845d"
    },
    "TRANSITION_REFERENCE.json": {
        "bytes": 548,
        "sha256": "a76b6528c617f2cbacab1352a666a8dc37f020a3093637489b1d7cb22e2fc4ae"
    },
    "cases.json": {
        "bytes": 108131,
        "sha256": "493b078d2fe7bde67628c929042d8ee5d3dc03bd657bb99f43312f448a3f38f2"
    },
    "run.py": {
        "bytes": 6342,
        "sha256": "484daac4ea2b440cfd7016bad976c47d4b13bf9f4a1436870498aaf87d6f90c3"
    },
    "torch-reference-capture.json": {
        "bytes": 3344,
        "sha256": "2f89a16da4f13781129123afd45e5cef8e5f03261523f2d679d800972fd7403c"
    },
    "torch-reference.json.gz.b64": {
        "bytes": 23413,
        "sha256": "0b662da940b241669f7ad8815ffbd06536e017111e0ea53e1825ed1054dc3298"
    },
    "torch_reference.py": {
        "bytes": 7146,
        "sha256": "b3c4bdf65ed96fefabf52d268f83188500a004cef935d32926878979c1e41d51"
    },
    "transition-reference.json": {
        "bytes": 34855,
        "sha256": "0dcbd2ab8dbd2f2b7afee884ce21f2faa509b13681361f39321e2ad7712fa4ed"
    },
    "transition-torch-report.json": {
        "bytes": 4339,
        "sha256": "6a753f8447875151f3035c374e3a793123460398e67bfef68412d7003a296ebc"
    },
    "transition.py": {
        "bytes": 9289,
        "sha256": "c2c943ac0b60a7ae47ad9b32eafc2c8145b4c240d978522bc5f6ba875869ac2d"
    },
    "transition_inputs.py": {
        "bytes": 2438,
        "sha256": "a558acefedefc226230e299cc75c47c33a6a52fc9b9355ed9e4fc0d6ff88c695"
    },
    "transition_torch.py": {
        "bytes": 4575,
        "sha256": "4850cc6eeac3e54cc0962db4a0cee1bf0346141d03f6273868d3c200f9daee0e"
    }
}
SEED_QUALIFIER_PIN = {"bytes":19213,"sha256":"1db7ff8e639c962767e87211309aa92bbc2e7fa2e2a1984a9af174d2fe5c3a1b"}
SEED_RESOURCE_INDEX = "SEED6_SOURCE_INPUTS.json"
SEED_RESOURCE_PIN = {"bytes":1815,"sha256":"b65886afb1774c3d12b23ca52148790cda86bab929f046421ad2fa773857667a"}
ORIGINAL_LAUNCHER_PIN = {"bytes": 14382, "sha256": "a7f2babfade0f8c1cadab3dab2f1c2dc4fa4e49b4bbf2f15c0afa94af38aa534"}
LAUNCHER_PIN = {'bytes': 14665, 'sha256': 'ba2243fe4565a321483af8d19a521c28252f88fb4ffc6b80e586277486c8ab80'}
LAUNCHER_BINDING_PIN = {'bytes': 2994, 'sha256': 'd514bcd95198ba168e8fd82a7eb4022fa0296b2dc02e5e5f5bdceecd0eff9e95'}
PRODUCTS = {'image': {'bytes': 15040512, 'sha256': '5d75eeff6dd88fabc25b2bf68b72024a59e852f9c170494721a95122543f2592'}, 'runtime': {'bytes': 13117584, 'sha256': '243b65c551def304e8de563097a2d5dea13277b2bca1b0dcad0b8a878cd76d41'}, 'manifest': {'bytes': 7984, 'sha256': '7222bb986820e8725852a586e9ca35d3d71536c2d6c4f83515b47d243df73721'}}
POPULATIONS = {
    "complex_construction_and_refusal32": 32,
    "complex_alias64": 64,
    "complex_fill16": 16,
    "complex_fill_capacity72": 72,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def engine_module():
    path = Path(__file__).absolute().parent.parent / "rankn_f64_entry_r41_v1/run.py"
    require(not any(p.is_symlink() for p in (path, *path.parents)), "direct published engine path")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular engine file")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
              "st_size", "st_mtime_ns", "st_ctime_ns")
    require(all(getattr(before, field) == getattr(after, field) == getattr(path.lstat(), field)
                for field in fields), "stable complete published engine read")
    require({"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()} == ENGINE_PIN,
            "exact published v18 entry engine required")
    module = types.ModuleType("heptatorch_cumulative_f64_entry_engine")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


e = engine_module()
# Preserve the original finish function global bindings without changing its flow.
ENTRY, read = e.ENTRY, e.read


class JointEntryRun(e.EntryRun):
    def __init__(self, args):
        super().__init__(args)
        self.report.update(
            schema="heptatorch.rankn-error-grad.end-to-end.r41.v2",
            source_recovery_basis="recovery-r2",
            source_generation="error-grad-v25-r2",
            source_chain=["v18-f64", "v19-complex", "v20-capacity", "v21-tracked-seed", "v22-seed-axes", "v23-view-seed", "v24-leaf-selfmul", "v25-error-grad-r2"],
            changed_runtime_function_bodies_from_v24=5,
            added_runtime_function_bodies_from_v24=1,
            expected_supervised_phases=39 if args.compiler is None else 38,
            expected_error_gradient_cases=16,
            expected_actual_torch_error_events=32,
            expected_original_leaf_selfmul_cases=16,
            expected_original_computed_seed_cases=6,
            expected_tracked_view_seed_cases=6,
            expected_seed_axes_reference_cases=14,
            expected_original_seed6_passed=4,
            expected_original_seed6_domain_failures=2,
            expected_seed_transition_positive_cases=2,
            expected_external_calls=32087,
            expected_remaining_external_call_capacity=681,
            expected_complex_populations=POPULATIONS,
            expected_tracked_leaf_seed_cases=6,
            expected_products=PRODUCTS,
            published_f64_engine=ENGINE_PIN)

    def preflight(self):
        super().preflight()
        repo = self.args.repository
        require(repo / PACKAGE / "reproduce.py" == Path(__file__).absolute(),
                "execute the error-gradient v2 public entry belonging to the selected repository")
        self.checked(repo / ENGINE, ENGINE_PIN)
        self.checked(repo / "Makefile")
        self.checked(repo / PACKAGE / "reproduce.py")
        native_indexes = {}
        for package, expected_index, expected_manifest in (
            (COMPLEX_PACKAGE, COMPLEX_NATIVE_INPUTS,
             {"bytes": 7992, "sha256": "5d6b5b280cc218f4f436da33b3f06a56f211b9958e5fda2cbd01e5b5781ac3f0"}),
            (CAPACITY_PACKAGE, CAPACITY_NATIVE_INPUTS,
             {"bytes": 7992, "sha256": "b02d2a50e6c342e738384af5e804715fcae9f566ba8392466eceebf17a441d4d"}),
            (TRACKED_PACKAGE, TRACKED_NATIVE_INPUTS,
             {"bytes": 7986, "sha256": "90967427942c6dd20b6b54e8a077883b61467b9f24d0bf7c3dcbee9427068bdf"}),
            (AXES_PACKAGE, AXES_NATIVE_INPUTS,
             {"bytes": 7983, "sha256": "2d83187954a061746ce1672283d491fcf704cfa57b1e63b0359f62f9d451d534"}),
            (VIEW_PACKAGE, VIEW_NATIVE_INPUTS,
             {"bytes": 7983, "sha256": "764daff596c99c92bc15bdb0808bc284073cc2c82c119545337a799a6901db48"}),
            (LEAF_PACKAGE, LEAF_NATIVE_INPUTS,
             {"bytes": 7986, "sha256": "ef9f21f189388c45eab96c354f83dd9852379eb3379c59706ee3f77db03a886e"}),
            (PACKAGE, NATIVE_INPUTS, PRODUCTS["manifest"]),
        ):
            native, native_pin = self.json_report(repo / package / "INPUTS.json", expected_index)
            require(set(native["files"]) == {
                "apply.py", "CONTRACT.json", "functions.json", "manifest-before.json",
                "manifest-after.json", "unit-layout.json.gz.b64"},
                "complete six-file native delta: " + package)
            for name, identity in native["files"].items():
                self.checked(repo / package / name, identity)
            self.checked(repo / package / "manifest-after.json", expected_manifest)
            native_indexes[package] = native_pin
        frontend, frontend_pin = self.json_report(
            repo / COMPLEX_PACKAGE / "frontend-inputs.json", FRONTEND_INPUTS)
        require(set(frontend["files"]) == {
            "frontend_apply.py", "frontend-before-index.json", "frontend-after-index.json",
            "frontend-inverse-proof.json", "frontend-provenance.json",
            "original-r40-before-rankn.py", "original-r40-after-rankn.py"},
            "complete seven-file paired frontend delta")
        for name, identity in frontend["files"].items():
            self.checked(repo / COMPLEX_PACKAGE / name, identity)
        self.checked(repo / COMPLEX_PACKAGE / "frontend-after-index.json", CLIENT_INDEX)
        self.checked(repo / PACKAGE / "frontend-after-index.json", CLIENT_INDEX)
        self.checked(repo / TRACKED_PACKAGE / "qualify_complex.py", PREVIOUS_QUALIFIER_PIN)
        self.checked(repo / PACKAGE / "qualify_complex.py", QUALIFIER_PIN)
        self.checked(repo / PACKAGE / "COMPLEX_BINDING.json", COMPLEX_BINDING_PIN)
        self.checked(repo / TRACKED_PACKAGE / "qualify_seed.py", SEED_QUALIFIER_PIN)
        self.checked(repo / TRACKED_PACKAGE / SEED_RESOURCE_INDEX, SEED_RESOURCE_PIN)
        self.checked(repo / e.ENTRY / "test_launcher.py", ORIGINAL_LAUNCHER_PIN)
        self.checked(repo / PACKAGE / "test_launcher.py", LAUNCHER_PIN)
        self.checked(repo / PACKAGE / "LAUNCHER_BINDING.json", LAUNCHER_BINDING_PIN)
        for relative, expected in PRIOR_PUBLIC_PINS.items():
            self.checked(repo / relative, expected)
        self.checked(repo / TRACKED_PACKAGE / "run.py",
                     {"bytes": 26101, "sha256": "11cce7b9c1fb6d8993096b5b22226f76ff04211ea760015296d24d76cdcb1932"})
        self.checked(repo / VIEW_PACKAGE / "qualify_view.py", VIEW_QUALIFIER_PIN)
        self.checked(repo / VIEW_PACKAGE / "VIEW6_SOURCE_INPUTS.json", VIEW_RESOURCE_PIN)
        self.checked(repo / VIEW_PACKAGE / "QUALIFIER_BINDING.json", VIEW_BINDING_PIN)
        for name, expected in ADDITIONAL_QUALIFICATION_PINS.items():
            self.checked(repo / LEAF_PACKAGE / name, expected)
        for name, folder in (("LEAF16_SOURCE_INPUTS.json", "frozen-leaf16"),
                             ("COMPUTED6_SOURCE_INPUTS.json", "frozen-computed6")):
            index, _ = self.json_report(repo / LEAF_PACKAGE / name, ADDITIONAL_QUALIFICATION_PINS[name])
            for relative, expected in index["files"].items():
                require(not Path(relative).is_absolute() and ".." not in Path(relative).parts,
                        "direct original qualification resource")
                self.checked(repo / LEAF_PACKAGE / folder / relative, expected)
            if name == "COMPUTED6_SOURCE_INPUTS.json":
                self.checked(repo / LEAF_PACKAGE / folder / "INPUTS.json", index["original_index"])
                require(index["cases"] == 6
                        and index["original_controller_helper_reference_plan_bytes_unchanged"] is True,
                        "complete unchanged original computed seed population")
            else:
                require(index["original_controller_unchanged"] is True
                        and index["original_exact_binary64_oracle_unchanged"] is True,
                        "complete unchanged original leaf self-multiply population")
        original_view, _ = self.checked(repo / VIEW_PACKAGE / "qualify_view.py", VIEW_QUALIFIER_PIN)
        computed, _ = self.checked(repo / LEAF_PACKAGE / "qualify_computed.py",
                                   ADDITIONAL_QUALIFICATION_PINS["qualify_computed.py"])
        binding, identity = self.json_report(repo / LEAF_PACKAGE / "COMPUTED6_BINDING.json",
                                             ADDITIONAL_QUALIFICATION_PINS["COMPUTED6_BINDING.json"])
        require(binding["source_qualifier"] == e.pin(original_view)
                and binding["derived_qualifier"] == e.pin(computed)
                and binding["whole_source_byte_inverse"] is True
                and binding["algorithm_and_population_assertions_unchanged"] is True
                and binding["original_observer_reference_controller_bytes_unchanged"] is True,
                "explicit unchanged original computed qualifier resource binding")
        restored_computed = computed
        for change in reversed(binding["changes"]):
            old, new = change["before_utf8"].encode(), change["after_utf8"].encode()
            require(restored_computed.count(new) == change["count"],
                    "exact complete computed qualifier inverse count")
            restored_computed = restored_computed.replace(new, old)
        require(restored_computed == original_view, "entire original view qualifier recovered")
        self.report["computed_qualifier_binding"] = identity
        self.verify_extended_qualification_inputs()
        self.verify_public_bindings()
        self.report["fixed_inputs"].update(native_package_indexes=native_indexes,
                                           complex_frontend_package_index=frontend_pin)
        self.save()

    def verify_extended_qualification_inputs(self):
        repo = self.args.repository
        for name, expected in QUALIFIER_METADATA_PINS.items():
            self.checked(repo / PACKAGE / name, expected)
        binding, binding_pin = self.json_report(repo / PACKAGE / "METADATA_BINDINGS.json",
                                                QUALIFIER_METADATA_PINS["METADATA_BINDINGS.json"])
        require(binding["status"] == "PASS_COMPLETE_ORIGINAL_QUALIFIER_BYTE_INVERSES"
                and binding["expected_cold_functions"] == 3965
                and set(binding["qualifiers"]) == {"qualify_seed.py", "qualify_view.py", "qualify_computed.py"}
                and binding["all_original_numerical_and_population_assertions_unchanged"] is True,
                "explicit complete original qualifier metadata bindings")
        for name, record in binding["qualifiers"].items():
            require(Path(name).name == name and not Path(record["original_path"]).is_absolute()
                    and ".." not in Path(record["original_path"]).parts,
                    "contained fixed qualifier binding")
            original, _ = self.checked(repo / record["original_path"], record["original"])
            bound, _ = self.checked(repo / PACKAGE / name, record["bound"])
            require(record["whole_original_byte_inverse"] is True
                    and record["original_observer_reference_controller_bytes_unchanged"] is True
                    and record["expected_cold_functions"] == 3965,
                    "original numerical and lifetime logic remains unchanged")
            restored = bound
            for item in reversed(record["changes"]):
                old = base64.b64decode(item["old_base64"], validate=True)
                new = base64.b64decode(item["new_base64"], validate=True)
                require(restored.count(new) == 1, "unique complete qualifier metadata inverse")
                restored = restored.replace(new, old)
            require(restored == original, "entire original qualifier bytes recovered")
        self.report["qualification_metadata_bindings"] = binding_pin

        seed, _ = self.json_report(repo / TRACKED_PACKAGE / SEED_RESOURCE_INDEX, SEED_RESOURCE_PIN)
        self.checked(repo / TRACKED_PACKAGE / "frozen-v7/INPUTS.json", seed["original_index"])
        require(len(seed["files"]) == 9, "complete original tracked-leaf resource closure")
        for relative, expected in seed["files"].items():
            require(not Path(relative).is_absolute() and ".." not in Path(relative).parts,
                    "contained original tracked-leaf resource")
            self.checked(repo / TRACKED_PACKAGE / "frozen-v7" / relative, expected)
        view, _ = self.json_report(repo / VIEW_PACKAGE / "VIEW6_SOURCE_INPUTS.json", VIEW_RESOURCE_PIN)
        self.checked(repo / VIEW_PACKAGE / "frozen-view6/INPUTS.json", view["original_input_index"])
        require(len(view["selected_files"]) == 11, "complete original tracked-view resource closure")
        for relative, expected in view["selected_files"].items():
            require(not Path(relative).is_absolute() and ".." not in Path(relative).parts,
                    "contained original tracked-view resource")
            self.checked(repo / VIEW_PACKAGE / "frozen-view6" / relative, expected)

        for name, expected in ERROR_QUALIFICATION_PINS.items():
            self.checked(repo / PACKAGE / name, expected)
        resources, _ = self.json_report(repo / PACKAGE / "ERROR16_SOURCE_INPUTS.json",
                                       ERROR_QUALIFICATION_PINS["ERROR16_SOURCE_INPUTS.json"])
        require(resources["cases"] == 16 and resources["error_retries_per_case"] == 2
                and resources["origin_package"] == ERROR_ORIGINAL_PACKAGE
                and resources["current_torch_execution"] is False
                and resources["observer_reference_controller_changes"] == []
                and len(resources["files"]) == 16,
                "complete original actual-Torch error population and source closure")
        origin, _ = self.json_report(repo / ERROR_ORIGINAL_PACKAGE / "OBSERVATION_INPUTS.json",
                                     resources["origin_index"])
        require(origin["files"] == resources["files"], "entire original frozen resource inventory")
        for relative, expected in resources["files"].items():
            require(not Path(relative).is_absolute() and ".." not in Path(relative).parts,
                    "contained frozen error-gradient source")
            self.checked(repo / ERROR_ORIGINAL_PACKAGE / relative, expected)
        proof, proof_pin = self.json_report(repo / PACKAGE / "ERROR16_QUALIFIER_BINDING.json",
                                            ERROR_QUALIFICATION_PINS["ERROR16_QUALIFIER_BINDING.json"])
        original, _ = self.checked(repo / VIEW_PACKAGE / "qualify_view.py", proof["basis_qualifier"])
        bound, _ = self.checked(repo / PACKAGE / "qualify_error.py", proof["qualifier"])
        require(proof["whole_qualifier_source_inverse"] is True
                and proof["frozen_error16_observer_reference_controller_bytes_unchanged"] is True
                and proof["expected_cold_functions"] == 3965
                and proof["new_qualifier_population"] == 16 and proof["expected_error_events"] == 32,
                "explicit original error16 qualifier binding")
        restored = bound
        for item in reversed(proof["changes"]):
            old, new = item["before_utf8"].encode(), item["after_utf8"].encode()
            require(restored.count(new) == item["count"], "complete original error qualifier inverse count")
            restored = restored.replace(new, old)
        require(restored == original, "entire frozen original view qualifier recovered")
        self.report["error16_qualifier_binding"] = proof_pin
        self.report["full_frozen_qualification_closures_verified_before_cold_build"] = True

    def phase(self, name, argv):
        if name == "launcher-controls":
            position = len(self.python)
            original = self.args.repository / e.ENTRY / "test_launcher.py"
            bound = self.args.repository / PACKAGE / "test_launcher.py"
            require(argv[:position] == self.python and argv[position] == original,
                    "exact original launcher phase before explicit cumulative factory binding")
            self.report["launcher_controller_binding"] = {
                "original": self.checked(original, ORIGINAL_LAUNCHER_PIN)[1],
                "bound": self.checked(bound, LAUNCHER_PIN)[1],
                "proof": self.checked(self.args.repository / PACKAGE / "LAUNCHER_BINDING.json",
                                      LAUNCHER_BINDING_PIN)[1],
                "original_argv": [str(item) for item in argv],
                "whole_original_controller_byte_inverse": True,
                "all_six_case_bodies_and_acceptance_assertions_unchanged": True,
            }
            argv = list(argv)
            argv[position] = bound
        return super().phase(name, argv)

    def client(self):
        modules, _ = self.json_report(self.args.repository / COMPLEX_PACKAGE / "frontend-after-index.json", CLIENT_INDEX)
        folder = self.args.output / "client/heptatorch"
        require(len(modules) == 13 and {path.name for path in folder.iterdir()} == set(modules),
                "exact complete thirteen-module cumulative client")
        for name, expected in modules.items():
            require(Path(name).name == name and name.endswith(".py"), "client module basename")
            self.checked(folder / name, expected)
        return modules

    def source_application(self, folder):
        report, identity = self.json_report(folder / "apply-report.json")
        require(report["status"] == "PASS" and report["complete_aggregate_inverse"] is True
                and report["unchanged_unrelated_bodies"] is True and len(report["outputs"]) == 46,
                "complete forty-six-file native application and aggregate inverse")
        for path, expected in report["outputs"].items():
            self.checked(Path(path), expected)
        return report, identity

    def cold_result(self):
        products = super().cold_result()
        for key, expected in PRODUCTS.items():
            require({field: products[key][field] for field in ("bytes", "sha256")} == expected,
                    "exact error-gradient v25r2 cold product required: " + key)
        require(self.report["functions"] == 3965, "complete cumulative function population")
        return products

    def complex_qualification(self, products):
        args, repo, output = self.args, self.args.repository, self.args.output
        folder = output / "complex184"
        self.phase("complex184", self.python + [repo / PACKAGE / "qualify_complex.py",
                   "--repository", repo, "--client", output / "client/heptatorch",
                   "--native", output / "native", "--output", folder,
                   "--supervisor-children", args.supervisor_children,
                   "--timeout", str(math.ceil(args.timeout))])
        report, identity = self.json_report(folder / "report.json")
        require(report["status"] == "PASS"
                and report["cases"] == report["passed"] == report["lifetime_passed"]
                == report["wire_replay_passed"] == 184 and report["failed"] == 0,
                "all 184 original complex contracts, lifetimes and saved-wire replays")
        rows = report["populations"]
        require(len(rows) == len(POPULATIONS)
                and {row["name"]: row["cases"] for row in rows} == POPULATIONS,
                "exact complete original four complex populations")
        for row in rows:
            require(row["passed"] == row["lifetime_passed"] == row["wire_replay_passed"]
                    == row["cases"] and row["failed"] == 0, "complete original complex group")
        require(report["image"] == PRODUCTS["image"] and report["client"] == self.client()
                and report["all_input_bytes_and_nine_fields_unchanged"] is True
                and report["all_inputs_unchanged"] is True
                and report["immutable_original_torch_reference_used"] is True
                and report["torch_executed"] is False,
                "same image/client and unchanged exact original complex reference")
        for key, expected in PRODUCTS.items():
            require({field: report["products"][key][field] for field in ("bytes", "sha256")}
                    == expected, "same complete product identity for complex and F64")
        inputs_pin = report["inputs"]
        inputs, _ = self.json_report(folder / "inputs-after.json", inputs_pin)
        require(bool(inputs), "complete complex input inventory")
        for path, expected in inputs.items():
            require(self.checked(Path(path), expected)[1] == expected,
                    "complex inputs remain physically unchanged before legacy qualification")
        self.report.update(complex184=identity, complex_cases_passed=184,
                           complex_lifetime_cases_passed=184, complex_wire_replay_cases_passed=184,
                           complex_populations={row["name"]: row["cases"] for row in rows})
        self.save()

    def tracked_seed_qualification(self, products):
        args, repo, output = self.args, self.args.repository, self.args.output
        folder = output / "tracked-leaf-seed6"
        self.phase("tracked-leaf-seed6", self.python + [repo / PACKAGE / "qualify_seed.py",
                   "--repository", repo, "--client", output / "client/heptatorch",
                   "--native", output / "native", "--output", folder,
                   "--supervisor-children", args.supervisor_children,
                   "--timeout", str(math.ceil(args.timeout))])
        report, identity = self.json_report(folder / "report.json")
        require(report["status"] == "PASS"
                and report["cases"] == report["passed"] == report["lifetime_passed"]
                == report["wire_replay_passed"] == 6 and report["failed"] == 0,
                "all six original tracked leaf seed numerical/lifetime/wire contracts")
        require(report["image"] == PRODUCTS["image"] and report["client"] == self.client()
                and report["all_inputs_unchanged"] is True,
                "same native image, complete paired client and original tracked seed inputs")
        inputs, _ = self.json_report(folder / "inputs-after.json", report["inputs"])
        require(bool(inputs), "complete tracked seed input inventory")
        for path, expected in inputs.items():
            require(self.checked(Path(path), expected)[1] == expected,
                    "tracked seed inputs remain physically unchanged before legacy qualification")
        self.report.update(tracked_leaf_seed6=identity, tracked_leaf_seed_cases_passed=6,
                           tracked_leaf_seed_lifetime_passed=6, tracked_leaf_seed_wire_passed=6)
        self.save()

    def verify_public_bindings(self):
        repo = self.args.repository
        previous, _ = self.checked(repo / PREVIOUS_ENTRY_PATH, PREVIOUS_ENTRY_PIN)
        current, _ = self.checked(repo / PACKAGE / "reproduce.py")
        proof, identity = self.json_report(repo / PACKAGE / "ENTRY_BINDING.json")
        require(proof["status"] == "PASS_COMPLETE_PREDECESSOR_BYTE_INVERSE"
                and proof["original"] == e.pin(previous)
                and proof["result"] == e.pin(current)
                and proof["expected_supervised_phases"] == 39,
                "complete V24-to-V25r2 public-entry binding")
        restored = current
        for change in reversed(proof["changes"]):
            old, new = change["old"].encode(), change["new"].encode()
            require(restored.count(new) == 1, "unique complete entry inverse")
            restored = restored.replace(new, old)
        require(restored == previous, "entire previous public entry recovered")
        self.report["entry_derivation"] = identity
        for filename, target, original_path, original_pin in (
            ("LAUNCHER_BINDING.json", "test_launcher.py",
             repo / e.ENTRY / "test_launcher.py", ORIGINAL_LAUNCHER_PIN),
            ("COMPLEX_BINDING.json", "qualify_complex.py",
             repo / COMPLEX_PACKAGE / "qualify_complex.py", ORIGINAL_COMPLEX_QUALIFIER_PIN),
        ):
            bound, _ = self.checked(repo / PACKAGE / target)
            derivation, record = self.json_report(repo / PACKAGE / filename)
            original, _ = self.checked(original_path, original_pin)
            require(derivation["bound"] == e.pin(bound)
                    and derivation["original"] == e.pin(original),
                    "complete fixed original and bound bytes: " + filename)
            reversed_bytes = bound
            for change in reversed(derivation["changes"]):
                old = base64.b64decode(change["old_base64"], validate=True)
                new = base64.b64decode(change["new_base64"], validate=True)
                require(reversed_bytes.count(new) == 1, "unique full inverse: " + filename)
                reversed_bytes = reversed_bytes.replace(new, old)
            require(reversed_bytes == original, "whole original controller inverse: " + filename)
            self.report[filename] = record
            if filename == "COMPLEX_BINDING.json":
                require(derivation["products"] == PRODUCTS and derivation["original_scope"] == [32, 64, 16, 72]
                        and derivation["all_observers_references_comparators_and_population_unchanged"] is True,
                        "complete V25r2 products and exact 3965 metadata binding in original complex qualifier")
        finish_binding, identity = self.json_report(repo / PACKAGE / "FINISH_BINDING.json", FINISH_BINDING_PIN)
        engine, _ = self.checked(repo / ENGINE, ENGINE_PIN)
        def function(raw, classname, name):
            owner = next(node for node in ast.parse(raw).body
                         if isinstance(node, ast.ClassDef) and node.name == classname)
            node = next(node for node in owner.body if isinstance(node, ast.FunctionDef) and node.name == name)
            return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
        original_finish = function(engine, "EntryRun", "finish")
        bound_finish = function(current, "JointEntryRun", "finish")
        require(e.pin(original_finish) == finish_binding["original_function"]
                and e.pin(bound_finish) == finish_binding["bound_function"],
                "exact original finish flow and explicit summary binding")
        restored_finish = bound_finish
        for change in reversed(finish_binding["changes"]):
            old, new = change["old"].encode(), change["new"].encode()
            require(restored_finish.count(new) == 1, "unique finish summary inverse")
            restored_finish = restored_finish.replace(new, old)
        require(restored_finish == original_finish
                and finish_binding["all_original_execution_and_acceptance_checks_unchanged"] is True,
                "whole finish flow inverse; only original seed-domain summary changes")
        self.report["finish_summary_binding"] = identity
        for name, expected in AXES_INPUTS.items():
            self.checked(repo / AXES_PACKAGE / name, expected)
        self.checked(repo / e.REGRESSION / "seed_controls.py",
                     {"bytes": 14509, "sha256": "42a0df1d3a9b51003dd40443c45db752177c524831ac2b43c7d01e36aa1e3c29"})
        self.checked(repo / e.REGRESSION / "run.py",
                     {"bytes": 19219, "sha256": "acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b"})
        self.checked(repo / e.REGRESSION / "reduce.py",
                     {"bytes": 16631, "sha256": "ed51aabf18ba2d40a8c0e25f2f4067b959f4792a5802aba218e29b6ed0e9f200"})

    def accept_population_inputs_and_files(self, folder, recorded):
        require(bool(recorded), "complete exact population input inventory")
        for path, expected in recorded.items():
            _, actual = self.checked(Path(path), expected)
            require({key: actual[key] for key in expected} == expected,
                    "population input bytes and all nine fields unchanged: " + path)
        files = {}
        for path in sorted(folder.rglob("*")):
            require(not path.is_symlink(), "direct population evidence tree")
            if path.is_file():
                files[str(path.relative_to(folder))] = self.checked(path)[1]
        require(bool(files), "complete population evidence files")
        return {"files": len(files), "bytes": sum(item["bytes"] for item in files.values())}

    def seed_axes_qualification(self, products):
        repo, output = self.args.repository, self.args.output
        folder = output / "seed-axes14"
        self.phase("seed-axes14", self.python + [repo / AXES_PACKAGE / "run.py",
                   "--repository", repo, "--client", output / "client",
                   "--binary", output / "native/heptatorch",
                   "--expected-image-sha256", products["image"]["sha256"], "--output", folder])
        report, identity = self.json_report(folder / "report.json")
        reference, _ = self.json_report(repo / AXES_PACKAGE / "REFERENCE.json", AXES_INPUTS["REFERENCE.json"])
        require(report["status"] == "PASS" and report["cases"] == report["passed"]
                == report["lifetime_passed"] == report["wire_replay_passed"] == 14
                and report["failed"] == 0 and len(report["results"]) == 14,
                "all fourteen actual-Torch seed-axis numerical/lifetime/wire cases")
        require(report["image"] == PRODUCTS["image"] and report["client"] == self.client()
                and report["reference"] == reference["reference"]
                and report["complete_actual_torch_population"] is True
                and report["torch_executed"] is False and report["diagnostic_image"] is False
                and report["all_input_bytes_and_nine_fields_unchanged"] is True,
                "same image/client and complete frozen actual-Torch oracle")
        require(all(row["status"] == "PASS" and row["lifetime"]["status"] == "PASS"
                    and row["wire_replay"] is True and row["completed_backward_rounds"] == 3
                    and row["failed_comparisons"] == [] for row in report["results"]),
                "all three rounds and exact binary64 comparisons retained")
        evidence = self.accept_population_inputs_and_files(folder, report["inputs_after"])
        self.report.update(seed_axes14=identity, seed_axes_actual_torch_cases_passed=14,
                           seed_axes_lifetime_passed=14, seed_axes_wire_passed=14,
                           seed_axes_evidence=evidence)
        self.save()

    def seed_domain_transition(self, products):
        repo, output = self.args.repository, self.args.output
        folder = output / "seed-domain-transition"
        self.phase("seed-domain-transition", self.python + [repo / AXES_PACKAGE / "transition.py",
                   "--repository", repo, "--client", output / "client",
                   "--binary", output / "native/heptatorch",
                   "--expected-image-sha256", products["image"]["sha256"], "--output", folder])
        report, identity = self.json_report(folder / "report.json")
        changed = {"external-seed-rank5-noncontiguous_three_axes",
                   "external-seed-rank64-noncontiguous_three_axes"}
        require(report["status"] == "PASS_DOMAIN_TRANSITION" and report["image"] == PRODUCTS["image"]
                and report["legacy_suite_status_retained"] == "FAILURES_PRESERVED"
                and report["legacy_semantic_passed"] == report["legacy_unchanged_safety_cases_passed"] == 4
                and set(report["legacy_changed_domain_cases"]) == changed
                and report["legacy_lifetime_passed"] == report["legacy_wire_replay_passed"] == 6
                and report["original_driver_expectations_changed"] is False,
                "preserve all original six results with only the two explicit changed admissions")
        require(report["positive_actual_torch_cases"] == report["positive_passed"]
                == report["positive_lifetime_passed"] == report["positive_wire_replay_passed"] == 2
                and report["torch_executed"] is False
                and report["all_input_bytes_and_nine_fields_unchanged"] is True,
                "both newly accepted original geometries pass independent actual-Torch and lifetime/wire")
        old, old_pin = self.json_report(folder / "original-seed6/report.json", report["legacy_run"]["report"])
        require(report["legacy_run"]["exit_code"] == 2
                and report["legacy_run"]["original_driver_unmodified"] is True
                and old["status"] == "FAILURES_PRESERVED" and old["cases"] == 6
                and old["passed"] == 4 and old["failed"] == 2 and old["complete_population"] is True
                and old["image"] == PRODUCTS["image"] and old["client"] == self.client(),
                "actual original six-case process and exact four-pass/two-failure report")
        require({row["id"] for row in old["results"] if row["status"] == "FAIL"} == changed,
                "precisely the original two changed-domain failures")
        for row in old["results"]:
            require(row["lifetime"]["status"] == "PASS" and row["wire_replay"] is True,
                    "all six original cleanup and replay results remain valid")
            if row["id"] in changed:
                require(row["error"]["type"] == "AssertionError"
                        and row["error"]["native_status"] is None
                        and row["error"]["message"] == "unsupported external seed: operation unexpectedly succeeded",
                        "only original refusal assertion fails after the new admission")
            else:
                require(row["status"] == "PASS" and row["error"] is None,
                        "all four unchanged original safety controls")
        require(len(report["results"]) == 2
                and {row["id"] for row in report["results"]} == changed
                and all(row["status"] == "PASS" and row["lifetime"]["status"] == "PASS"
                        and row["wire_replay"] is True and row["failed_comparisons"] == []
                        for row in report["results"]), "all exact positive reference controls")
        evidence = self.accept_population_inputs_and_files(folder, report["inputs_after"])
        self.report.update(seed_domain_transition=identity, original_seed6_report=old_pin,
                           original_seed6_status="FAILURES_PRESERVED",
                           original_seed6_passed=4, original_seed6_failed=2,
                           original_seed6_lifetime_passed=6, original_seed6_wire_passed=6,
                           original_seed6_expectations_changed=False,
                           seed_domain_positive_actual_torch_cases_passed=2,
                           seed_domain_positive_lifetime_passed=2, seed_domain_positive_wire_passed=2,
                           seed_domain_evidence=evidence)
        self.save()

    def finish(self, products):
        args, repo, output = self.args, self.args.repository, self.args.output
        self.phase("legacy2130-protocol14", self.python + [repo / ENTRY / "legacy.py",
                   "--repository", repo, "--client", output / "client/heptatorch", "--native", output / "native",
                   "--output", output / "legacy2130", "--timeout", str(math.ceil(args.timeout)),
                   "--supervisor-children", args.supervisor_children])
        legacy, legacy_pin = self.json_report(output / "legacy2130/report.json")
        require(legacy["status"] == "PASS_ORIGINAL_2130_AND_14_ON_EXPLICIT_42_UNIT_BINDING"
                and legacy["original_numerical_cases"] == 2130 and legacy["declared_protocol_cases"] == 14
                and legacy["numerical_fields"] == 358756
                and legacy["all_input_product_bytes_and_nine_fields_unchanged"] is True,
                "all original 2130 numerical cases and 14 protocol checks must pass")
        self.report["legacy2130_protocol14"] = legacy_pin
        self.install_launcher(products)
        phase = self.phase("paired-client-example", self.python + [output / "python.py", output / "example.py",
                           output / "example-native"])
        example = json.loads(self.checked(phase / "stdout.bin")[0])
        require(example["status"] == "PASS", "actual paired-client example must pass")
        transport, _ = self.json_report(output / "example-native/transport.json")
        require(transport["clean_eof"] is True and transport["exit_code"] == 0
                and transport["process_stopped"] is True and transport["cleanup_errors"] == [],
                "paired-client native process must terminate with real clean EOF")
        self.phase("launcher-controls", self.python + [repo / ENTRY / "test_launcher.py",
                   "--repository", repo, "--native", output / "native", "--client", output / "client/heptatorch",
                   "--output", output / "launcher-controls", "--timeout", str(min(args.timeout, 60.0)),
                   "--supervisor-children", args.supervisor_children])
        launcher, launcher_pin = self.json_report(output / "launcher-controls/report.json")
        require(launcher["status"] == "PASS" and launcher["cases_passed"] == len(launcher["cases"]) == 6
                and launcher["ordinary_native_sessions_passed"] == 4
                and launcher["single_byte_refusals_before_native_start"] == 2
                and launcher["original_inputs_unchanged"] is True
                and launcher["native_image_sha256"] == products["image"]["sha256"]
                and all(row["status"] == "PASS" for row in launcher["cases"]),
                "all real paired-launcher sessions and single-byte startup refusals must pass")
        self.report["launcher_controls"] = launcher_pin
        for path, expected in self.inputs.items():
            require(read(Path(path))[1] == expected, "accepted input changed: " + path)
        self.report.update(status="PASS", original32_passed=32, lifetime32_passed=32, multiview8_passed=8,
                           independent_regression16_passed=16, lifted_reduction6_passed=6,
                           seed_admission_controls6_passed=4, seed_admission_controls6_failed=2,
                           seed_admission_controls6_status="FAILURES_PRESERVED",
                           seed_admission_controls6_domain_transition_verified=True,
                           seed_domain_transition_positive_cases_passed=2,
                           self_multiply_controls16_passed=16,
                           legacy_numerical_cases=2130, declared_protocol_cases=14, legacy_numerical_fields=358756,
                           paired_client_example_passed=True,
                           launcher_positive_sessions_passed=4, launcher_startup_refusal_controls_passed=2,
                           all_accepted_input_bytes_and_physical_fields_unchanged=True,
                           actual_elf_external_calls=legacy["actual_elf_external_calls"],
                           remaining_external_call_capacity=legacy["remaining_external_call_capacity"],
                           input_files=self.inputs)
        self.save()

    def view_seed_qualification(self, products):
        args, repo, output = self.args, self.args.repository, self.args.output
        folder = output / "tracked-view-seed6"
        self.phase("tracked-view-seed6", self.python + [repo / PACKAGE / "qualify_view.py",
                   "--repository", repo, "--client", output / "client/heptatorch",
                   "--native", output / "native", "--output", folder,
                   "--supervisor-children", args.supervisor_children,
                   "--timeout", str(math.ceil(args.timeout))])
        report, identity = self.json_report(folder / "report.json")
        require(report["status"] == "PASS"
                and report["cases"] == report["passed"] == report["lifetime_passed"]
                == report["wire_replay_passed"] == 6 and report["failed"] == 0,
                "all six original tracked view seed numerical/lifetime/wire contracts")
        require(report["image"] == PRODUCTS["image"] and report["client"] == self.client()
                and report["all_inputs_unchanged"] is True,
                "same native image, complete paired client and original tracked view seed inputs")
        inputs, _ = self.json_report(folder / "inputs-after.json", report["inputs"])
        require(bool(inputs), "complete tracked view seed input inventory")
        for path, expected in inputs.items():
            require(self.checked(Path(path), expected)[1] == expected,
                    "tracked view seed inputs remain physically unchanged before legacy qualification")
        self.report.update(tracked_view_seed6=identity, tracked_view_seed_cases_passed=6,
                           tracked_view_seed_lifetime_passed=6, tracked_view_seed_wire_passed=6)
        self.save()


    def leaf_selfmul_qualification(self, products):
        repo, output = self.args.repository, self.args.output
        folder = output / "leaf-selfmul16"
        self.phase("leaf-selfmul16", self.python + [repo / LEAF_PACKAGE / "qualify_leaf.py",
                   "--repository", repo, "--client", output / "client",
                   "--binary", output / "native/heptatorch",
                   "--expected-image-sha256", products["image"]["sha256"], "--output", folder])
        report, identity = self.json_report(folder / "report.json")
        require(report["status"] == "PASS" and report["cases"] == report["passed"]
                == report["lifetime_passed"] == report["wire_replay_passed"] == 16
                and report["failed"] == 0 and report["driver_exit_code"] == 0
                and len(report["results"]) == 16,
                "all original sixteen leaf self-multiply numerical/lifetime/replay cases")
        require(report["image"] == PRODUCTS["image"] and report["client"] == self.client()
                and report["controller_unchanged"] is True and report["oracle_unchanged"] is True
                and report["current_torch_execution"] is False and report["diagnostic"] is False
                and report["all_inputs_unchanged"] is True,
                "same cold image/client and complete unchanged original leaf oracle")
        original, original_pin = self.json_report(folder / report["driver_report"]["path"],
                                                  report["driver_report"])
        require(original["status"] == "PASS" and original["cases"] == original["passed"] == 16
                and original["failed"] == 0 and original["complete_population"] is True
                and original["native_sessions_attempted"] == 32,
                "complete original sixteen cases and sixteen saved-wire sessions")
        require(all(row["status"] == "PASS" and row["lifetime"]["status"] == "PASS"
                    and row["lifetime"]["all_public_handles_revoked"] is True
                    and not row["lifetime"]["errors"] and row["wire_replay"] is True
                    for row in report["results"]),
                "every original leaf numerical result, handle cleanup and replay")
        evidence = self.accept_population_inputs_and_files(folder, report["inputs"])
        self.report.update(leaf_selfmul16=identity, original_leaf_selfmul_report=original_pin,
                           original_leaf_selfmul_cases_passed=16,
                           original_leaf_selfmul_lifetime_passed=16,
                           original_leaf_selfmul_wire_passed=16, leaf_selfmul_evidence=evidence)
        self.save()

    def computed_seed_qualification(self, products):
        args, repo, output = self.args, self.args.repository, self.args.output
        folder = output / "computed-seed6"
        self.phase("computed-seed6", self.python + [repo / PACKAGE / "qualify_computed.py",
                   "--repository", repo, "--client", output / "client/heptatorch",
                   "--native", output / "native", "--output", folder,
                   "--supervisor-children", args.supervisor_children,
                   "--timeout", str(math.ceil(args.timeout))])
        report, identity = self.json_report(folder / "report.json")
        require(report["status"] == "PASS"
                and report["cases"] == report["passed"] == report["lifetime_passed"]
                == report["wire_replay_passed"] == 6 and report["failed"] == 0,
                "all six original computed seed numerical/lifetime/wire contracts")
        require(report["image"] == PRODUCTS["image"] and report["client"] == self.client()
                and report["all_inputs_unchanged"] is True,
                "same native image, complete paired client and original computed seed inputs")
        inputs, _ = self.json_report(folder / "inputs-after.json", report["inputs"])
        require(bool(inputs), "complete computed seed input inventory")
        for path, expected in inputs.items():
            require(self.checked(Path(path), expected)[1] == expected,
                    "computed seed inputs remain physically unchanged before legacy qualification")
        self.report.update(computed_seed6=identity, computed_seed_cases_passed=6,
                           computed_seed_lifetime_passed=6, computed_seed_wire_passed=6)
        self.save()


    def error_gradient_qualification(self, products):
        args, repo, output = self.args, self.args.repository, self.args.output
        folder = output / "error-gradient16"
        self.phase("error-gradient16", self.python + [repo / PACKAGE / "qualify_error.py",
                   "--repository", repo, "--client", output / "client/heptatorch",
                   "--native", output / "native", "--output", folder,
                   "--supervisor-children", args.supervisor_children,
                   "--timeout", str(math.ceil(args.timeout))])
        report, identity = self.json_report(folder / "report.json")
        require(report["schema"] == "heptatorch.frozen-error-gradient16.qualification.r41.v2"
                and report["status"] == "PASS" and report["complete_population"] is True
                and report["cases"] == report["passed"] == report["lifetime_passed"]
                == report["wire_replay_passed"] == 16 and report["failed"] == report["not_run"] == 0
                and report["expected_error_attempts"] == report["observed_error_attempts"]
                == report["matched_error_events"] == 32 and len(report["results"]) == 16,
                "all sixteen original cases, thirty-two actual-Torch error events and lifetime/wire checks")
        require(report["image"] == PRODUCTS["image"] and report["client"] == self.client()
                and report["all_inputs_unchanged"] is True
                and report["all_input_bytes_and_nine_fields_unchanged"] is True
                and report["current_torch_execution"] is False
                and report["original_observer_reference_controller_bytes_unchanged"] is True
                and report["whole_original_byte_inverse"] is True
                and report["native_sessions_attempted"] == 32
                and report["original_result_exit_code"] == 0,
                "same cold image/client, original complete observer and error-reference bytes")
        for name, expected in PRODUCTS.items():
            key = "image" if name == "image" else name
            require({field: report["products"][key][field] for field in ("bytes", "sha256")} == expected,
                    "same complete error16 cold product: " + name)
        resources, _ = self.json_report(repo / PACKAGE / "ERROR16_SOURCE_INPUTS.json",
                                       ERROR_QUALIFICATION_PINS["ERROR16_SOURCE_INPUTS.json"])
        require(report["reference"] == resources["files"]["torch-reference.json"]
                and report["runner"] == resources["files"]["native.py"]
                and report["unchanged_regression_helper"] == resources["files"]["original_helper.py"],
                "fixed original sixteen-case oracle, driver and helper")
        require(all(row["status"] == "PASS" and row["lifetime"]["status"] == "PASS"
                    and row["lifetime"]["all_public_handles_revoked"] is True
                    and not row["lifetime"]["errors"] and row["wire_replay"] is True
                    for row in report["results"]), "each original error case and handle cleanup")
        original, original_pin = self.json_report(folder / "observations/report.json", report["original_report"])
        require(original["status"] == "PASS" and original["complete_population"] is True
                and original["cases"] == original["passed"] == 16 and original["failed"] == 0
                and original["image"] == PRODUCTS["image"] and original["client"] == self.client(),
                "complete original frozen observer terminal")
        inputs, _ = self.json_report(folder / "inputs-after.json", report["inputs"])
        evidence = self.accept_population_inputs_and_files(folder, inputs)
        self.report.update(error_gradient16=identity, original_error_gradient16_report=original_pin,
                           error_gradient_cases_passed=16, actual_torch_error_events_matched=32,
                           error_gradient_lifetime_passed=16, error_gradient_wire_passed=16,
                           error_gradient_evidence=evidence)
        self.save()

    def execute(self):
        self.preflight()
        self.prepare_supervisor()
        compiler, linker = self.tools()
        repo, output = self.args.repository, self.args.output
        basis, previous, joint, capacity_source, tracked_source, axes_source, view_source, leaf_source, source = (
            output / "capacity-source", output / "source-v18", output / "source-v19",
            output / "source-v20", output / "source-v21", output / "source-v22",
            output / "source-v23", output / "source-v24", output / "source")
        self.phase("restore-capacity-source", self.python + [repo / e.CAPACITY / "restore.py",
                   "--repository", repo, "--output", basis, "--inputs-sha256", e.CAPACITY_INPUTS])
        restored, restored_pin = self.json_report(basis / "restore-report.json")
        require(restored["status"] == "PASS_EXACT_60_FILE_CAPACITY_RECONSTRUCTION" and restored["files"] == 60,
                "complete fixed capacity source restoration")
        for relative, expected in self.capacity["source_outputs"].items():
            self.checked(basis / relative, expected)
        self.report["capacity_restore"] = restored_pin
        self.phase("apply-native-v18", self.python + [repo / e.NATIVE_PATCH / "apply.py",
                   "--basis", basis, "--output", previous])
        _, self.report["v18_native_apply"] = self.source_application(previous)
        self.report["native_apply_chain"] = {}
        self.report["source_reverse46_by_stage"] = {}
        for label, package, incoming, destination in (
            ("complex-native", COMPLEX_PACKAGE, previous, joint),
            ("capacity-native", CAPACITY_PACKAGE, joint, capacity_source),
            ("tracked-seed-native", TRACKED_PACKAGE, capacity_source, tracked_source),
            ("seed-axes-native", AXES_PACKAGE, tracked_source, axes_source),
            ("view-seed-native", VIEW_PACKAGE, axes_source, view_source),
            ("leaf-selfmul-native", LEAF_PACKAGE, view_source, leaf_source),
            ("error-gradient-native", PACKAGE, leaf_source, source),
        ):
            original_report, _ = self.source_application(incoming)
            self.phase("apply-" + label, self.python + [repo / package / "apply.py",
                       "--basis", incoming, "--output", destination])
            forward_report, forward_pin = self.source_application(destination)
            self.report["native_apply_chain"][label] = forward_pin
            reversed_source = output / (label + "-roundtrip")
            self.phase("reverse-" + label, self.python + [repo / package / "apply.py",
                       "--basis", destination, "--output", reversed_source, "--reverse"])
            reverse_report, reverse_pin = self.source_application(reversed_source)
            original_paths = {str(Path(path).relative_to(incoming)): expected
                              for path, expected in original_report["outputs"].items()}
            reverse_paths = {str(Path(path).relative_to(reversed_source)): expected
                             for path, expected in reverse_report["outputs"].items()}
            require(set(original_paths) == set(reverse_paths) and len(original_paths) == 46,
                    "complete forty-six-file source inverse membership: " + label)
            for relative, expected in original_paths.items():
                original_bytes, _ = self.checked(incoming / relative, expected)
                reverse_bytes, _ = self.checked(reversed_source / relative, reverse_paths[relative])
                require(original_bytes == reverse_bytes, "complete source/tool inverse: " + label + "/" + relative)
            if label == "capacity-native":
                require(forward_report["changed_functions"] == []
                        and forward_report["added_functions"] == [],
                        "capacity placement must preserve every complete runtime function")
            if label == "seed-axes-native":
                require(len(forward_report["changed_functions"]) == 2
                        and forward_report["added_functions"] == [],
                        "only two original seed-axis function bodies change")
            if label == "view-seed-native":
                require(len(forward_report["changed_functions"]) == 1
                        and forward_report["added_functions"] == [],
                        "only the original external seed validator changes")
            if label == "leaf-selfmul-native":
                require(len(forward_report["changed_functions"]) == 3
                        and forward_report["added_functions"] == [],
                        "three existing complete functions and no added function")
            if label == "error-gradient-native":
                require(set(forward_report["changed_functions"]) == {
                            "dtype_original_object_command", "gradient_assign", "native_f32_nograd_fill_admit_v1",
                            "native_targeted_grad_commit_error", "r41_selfmul_backward"}
                        and forward_report["added_functions"] == ["r41_selfmul_saved_check"],
                        "exact five original bodies and one explicit helper in V25r2")
            self.report["source_reverse46_by_stage"][label] = reverse_pin
            self.report["native_apply"] = forward_pin
            self.save()
        self.phase("apply-core-frontend", self.python + [repo / e.FRONTEND / "apply.py",
                   "--basis", basis / "client/heptatorch", "--output", output / "rankn-client"])
        frontend, frontend_pin = self.json_report(output / "rankn-client/frontend-report.json")
        require(frontend["status"] == "PASS" and frontend["direction"] == "forward"
                and frontend["proof"]["complete_tensor_byte_inverse"] is True,
                "whole paired core frontend inverse")
        self.report["core_frontend_apply"] = frontend_pin
        self.phase("apply-self-mul-frontend", self.python + [repo / e.FRONTEND / "self_mul.py",
                   "--basis", output / "rankn-client/heptatorch", "--output", output / "self-mul-client"])
        frontend, frontend_pin = self.json_report(output / "self-mul-client/frontend-self-mul-report.json")
        require(frontend["status"] == "PASS" and frontend["direction"] == "forward"
                and frontend["proof"]["complete_tensor_byte_inverse"] is True,
                "whole explicit self-multiply frontend inverse")
        self.report["self_mul_frontend_apply"] = frontend_pin
        for phase, incoming, destination, reverse in (
            ("apply-complex-frontend", output / "self-mul-client/heptatorch", output / "client", False),
            ("reverse-complex-frontend", output / "client/heptatorch", output / "client-roundtrip", True),
        ):
            argv = self.python + [repo / COMPLEX_PACKAGE / "frontend_apply.py", "--basis", incoming,
                                  "--output", destination]
            self.phase(phase, argv + (["--reverse"] if reverse else []))
            frontend, frontend_pin = self.json_report(destination / "frontend-report.json")
            require(frontend["status"] == "PASS" and frontend["modules"] == 13
                    and frontend["direction"] == ("reverse" if reverse else "forward")
                    and frontend["full_thirteen_module_byte_inverse"] is True
                    and frontend["all_input_bytes_and_nine_fields_unchanged"] is True,
                    "complete explicit cumulative frontend byte inverse")
            self.report[phase] = frontend_pin
            for record in frontend["outputs"].values():
                self.checked(Path(record["path"]), record)
        before, _ = self.json_report(repo / COMPLEX_PACKAGE / "frontend-before-index.json")
        for name, expected in before.items():
            require(self.checked(output / "self-mul-client/heptatorch" / name, expected)[0]
                    == self.checked(output / "client-roundtrip/heptatorch" / name, expected)[0],
                    "complete client module byte inverse: " + name)
        self.client()
        for relative in ("tools/current_runtime/build.py", "tools/stack_budget/inspect_stack.py"):
            self.checked(source / relative, self.capacity["source_outputs"][relative])
        self.phase("cold-native-build", self.python + [source / "tools/current_runtime/build.py",
                   "--manifest", source / e.SOURCE / "manifest.json", "--source-root", source / e.SOURCE,
                   "--compiler", compiler, "--linker", linker, "--output", output / "native"])
        products = self.cold_result()
        self.phase("restore-capacity-evidence", self.python + [repo / e.CAPACITY / "restore_evidence.py",
                   "--output", output / "capacity-evidence", "--inputs-sha256", e.CAPACITY_EVIDENCE])
        self.phase("restore-reference-evidence", self.python + [repo / e.REFERENCE / "restore_evidence.py",
                   "--output", output / "reference-evidence"])
        self.checked(output / "reference-evidence/reference32-case-results.jsonl", {"sha256": e.REFERENCE_CASES})
        self.phase("original32-multiview8", self.python + [repo / e.ENTRY / "qualify.py",
                   "--repository", repo, "--client", output / "client/heptatorch", "--native", output / "native",
                   "--capacity-evidence", output / "capacity-evidence",
                   "--reference-evidence", output / "reference-evidence", "--output", output / "qualification32-8"])
        qualified, qualified_pin = self.json_report(output / "qualification32-8/qualification.json")
        require(qualified["status"] == "PASS" and qualified["passed32"] == qualified["lifetime32"] == 32
                and qualified["passed8"] == 8 and qualified["all_wire_equal32"] is True
                and qualified["all_wire_equal8"] is True and qualified["all_inputs_unchanged"] is True,
                "all original frozen 32 and multiview 8 cases must pass unchanged")
        self.report["original32_multiview8"] = qualified_pin
        self.regression("run.py", "regression16", 16, products)
        self.regression("reduce.py", "reduction6", 6, products)
        self.seed_domain_transition(products)
        self.regression("self_mul_controls.py", "self-mul16", 16, products)
        self.complex_qualification(products)
        self.tracked_seed_qualification(products)
        self.view_seed_qualification(products)
        self.leaf_selfmul_qualification(products)
        self.computed_seed_qualification(products)
        self.seed_axes_qualification(products)
        self.error_gradient_qualification(products)
        self.finish(products)
        require(len(self.report["phases"]) == self.report["expected_supervised_phases"]
                and all(phase["status"] == "PASS" and phase["exit_code"] == 0 for phase in self.report["phases"]),
                "all thirty-nine actual supervised phases completed successfully")
        require(self.report["actual_elf_external_calls"] == 32087
                and self.report["remaining_external_call_capacity"] == 681,
                "actual final ELF call census with unchanged external-call limit")
        self.report["complete_phase_population_verified"] = True
        self.save()


def main():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--timeout", type=float, default=1800, help="Maximum seconds per outer phase")
    parser.add_argument("--supervisor-children", choices=("native", "proc-stat"), default="native")
    args = parser.parse_args()
    args.repository, args.output = e.direct(args.repository), e.direct(args.output)
    require(args.repository.is_dir() and args.output.parent.is_dir() and not args.output.exists(),
            "existing repository and absent output with existing parent required")
    require((args.compiler is None) == (args.linker is None), "supply both native tools or neither")
    require(math.isfinite(args.timeout) and args.timeout > 0, "finite positive phase timeout required")
    if args.compiler is not None:
        args.compiler, args.linker = e.direct(args.compiler), e.direct(args.linker)
    os.umask(0o077)
    args.output.mkdir(mode=0o700)
    run = JointEntryRun(args)
    e.put(args.output / "request.json", e.encoded({
        "argv": sys.argv, "repository": str(args.repository), "output": str(args.output),
        "compiler": str(args.compiler) if args.compiler else None,
        "linker": str(args.linker) if args.linker else None,
        "timeout": args.timeout, "supervisor_children": args.supervisor_children,
        "python": sys.executable, "automatic_retry": False, "default_runtime_promoted": False}))
    run.checked(args.output / "request.json")
    run.save()
    try:
        run.execute()
    except BaseException as error:
        run.report.update(status="FAILURES_PRESERVED", error={"type": type(error).__name__,
            "message": str(error), "traceback": traceback.format_exc()}, input_files=run.inputs)
        if isinstance(error, e.PhaseFailure):
            run.report["failed_phase"] = error.phase
        run.save()
        print(json.dumps({"status": run.report["status"], "report": str(args.output / "report.json"),
                          "error": str(error)}, sort_keys=True), flush=True)
        return 2
    print(json.dumps({"status": run.report["status"], "report": str(args.output / "report.json"),
                      "launcher": str(args.output / "python.py"),
                      "image_sha256": run.report["products"]["image"]["sha256"]}, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
