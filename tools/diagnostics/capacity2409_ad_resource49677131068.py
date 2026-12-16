#!/usr/bin/env python3
"""Read exact failed capacity2409 AD evidence and trace all unchanged20/128MiB resource cases."""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import tarfile
import traceback
import types
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
RUN = 49677131068
ARTIFACT = 16944234535
HEAD = "ad36ae564dbf79a18b18fb3c2e960f6d42a9bf28"
ZIP_BYTES = 2413380374
ZIP_SHA = "747fbc03d1b4614a9fe46dcc2e59e751b81a7950a53815bba563b556ee16d383"
TAR_BYTES = 4815759360
TAR_SHA = "2f264cb506e239674ea777215b219dc8d4366cfc75b17f6e36dfd6d5210a3871"
MEMBERS = 79772
ELF_BYTES = 9064448
ELF_SHA = "2651ef03ec1933effdab87b5de0156225ef46da4601fc79a8385740eea2b6de7"
SOURCE_SHA = "fbf366e66cb0f5d40b9dd854b07a1f12e97ef961f99db3c56f8de5a155d14169"
LOW, HIGH = 20 << 20, 128 << 20
PREFIX = "runner-temp/hia-capacity2409-triangle-autograd/"
QUALIFICATION = PREFIX + "evidence/triangle-qualification/"
RESOURCE = QUALIFICATION + "resource-native/"
MAX_SELECTED_BYTES = 64 << 20
PRODUCER_PINS = {
    "tests/capacity2409_triangle_autograd_v1/README.md": "b6705bf4b6507853528a7f7e4c00a83bcce557584d3fd60bb66ccb0f88dfc09c",
    "tests/capacity2409_triangle_autograd_v1/admission.py": "cfea81d43124d0e0535d180e37d92d7dbe36aee0df4c4a4375f575ed18edcd21",
    "tests/capacity2409_triangle_autograd_v1/check.py": "31cc3006e27e01ad26ab62b269bf50dcb507d33dc91ce6f5f4b5d308d6d3a536",
    "tests/capacity2409_triangle_autograd_v1/collect.py": "8be45e303068acf3e077d7c69c8d8df6c87bac417159114fbcf3128d68886018",
    "tests/capacity2409_triangle_autograd_v1/derive.py": "00a1d0e77a9ded0c9a3759b9990dceed28eb60b91aa624cfd28e406cf66b7c9b",
    "tests/capacity2409_triangle_autograd_v1/edits.json": "79e5d7083c6cc0a59f7045e9ba04cb4cea82a41b80043d14d474027beb080a62",
    "tests/capacity2409_triangle_autograd_v1/launch.py": "98fc6c1e813785506516007dd1e55540c637482e086eaf8f60df6f91fdc27ebd",
    "tests/capacity2409_triangle_autograd_v1/native.py": "952e9941d56eb2fc72bc7b1cb1c5827832ef7c202722ab13d89ddafa8eb497ce",
    "tests/capacity2409_triangle_autograd_v1/negative.py": "e6e3b1c93bedfa4b84241921a44a29e727ed5f9bb88d7f906d972131c930e845",
    "tests/capacity2409_triangle_autograd_v1/qualify.py": "de7eacaed659a1aca51cda3899b524b8dcd3c8d62aefa358bf21f32203acceaa",
    "tests/capacity2409_triangle_autograd_v1/reference_custody.py": "a305365dbeafe5ff05614077d886b43164b93b8a2a25772fd783a02c647a2ece",
    "tests/capacity2409_triangle_autograd_v1/replay.py": "1c9257b3ca5e50b8815865b286e488490df55dfd62bb405d26ea782c426f8e7f",
    "tests/capacity2409_triangle_autograd_v1/resources.py": "3254dce6a75e465a8cd97062e55f764d68fe8fd336b68f4c38c94afaa44ef3e7",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/nested_options_int32_public_ad_capacity_v1/binding.py": "fe2a382e9c28943da15fe2aaa41d7bb983d6af5d9ba812fceff2073e015fe050",
    "tests/pinned_reference_custody.py": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e",
    "tests/rankn_expand_v1/fixed_cases.py": "fe5ef6e001fa683905daa89af648309a2c7261383c323093bbb07d0aee027a2f",
    "tests/rankn_expand_v1/reference.py": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd",
    "tests/rankn_expand_v1/run.py": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab",
    "tests/rankn_float_copysign_v1/reference_environment.py": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_triangle_autograd_v1/cases.py": "07946baf32345e4b7cc0099eda118a406dae92863d98390cee44da5330d16e80",
    "tests/rankn_triangle_autograd_v1/native.py": "ccc223ba9fd7e745f82d832f40b8ebec8d17c76bee0355b2a3f3a959e0dd10f9",
    "tests/rankn_triangle_autograd_v1/negative.py": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4",
    "tests/rankn_triangle_autograd_v1/observer.py": "c554f048723f5d2c2416693443348fced9c52270e81f2d42b8f09f304f6b0728",
    "tests/rankn_triangle_autograd_v1/reference.py": "3e2aa8abc51709c0d330e14f7df2b8b2c94f037425f047d020e3bb6aa1260179",
    "tests/rankn_triangle_autograd_v1/reference_rows.py": "ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df",
    "tests/rankn_triangle_autograd_v1/replay.py": "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945",
    "tests/rankn_triangle_autograd_v1/resources.py": "fe39b511fb42cf07c427ac0b5035fdce633a8316d3cb9207fc61fe3ee54beb03",
    "tests/rankn_triangle_v1/cases.py": "90ff2154d1ba195afad894e42bcf2d5885c5b4cfca15712cedbd5b0e00acf9b1",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/triangle_owned_training_v1/reference_custody.py": "e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04",
    "tools/current_runtime/rankn_triangle_autograd_v1/recheck.py": "5982f34e84bb534e6be36ac3b05f4a7e4b1d644a8257f0752425c17de0372751"
}
SOURCE_PINS = {
    "tests/capacity2409_triangle_autograd_v1/README.md": "b6705bf4b6507853528a7f7e4c00a83bcce557584d3fd60bb66ccb0f88dfc09c",
    "tests/capacity2409_triangle_autograd_v1/admission.py": "cfea81d43124d0e0535d180e37d92d7dbe36aee0df4c4a4375f575ed18edcd21",
    "tests/capacity2409_triangle_autograd_v1/check.py": "31cc3006e27e01ad26ab62b269bf50dcb507d33dc91ce6f5f4b5d308d6d3a536",
    "tests/capacity2409_triangle_autograd_v1/collect.py": "8be45e303068acf3e077d7c69c8d8df6c87bac417159114fbcf3128d68886018",
    "tests/capacity2409_triangle_autograd_v1/derive.py": "00a1d0e77a9ded0c9a3759b9990dceed28eb60b91aa624cfd28e406cf66b7c9b",
    "tests/capacity2409_triangle_autograd_v1/edits.json": "79e5d7083c6cc0a59f7045e9ba04cb4cea82a41b80043d14d474027beb080a62",
    "tests/capacity2409_triangle_autograd_v1/launch.py": "98fc6c1e813785506516007dd1e55540c637482e086eaf8f60df6f91fdc27ebd",
    "tests/capacity2409_triangle_autograd_v1/native.py": "952e9941d56eb2fc72bc7b1cb1c5827832ef7c202722ab13d89ddafa8eb497ce",
    "tests/capacity2409_triangle_autograd_v1/negative.py": "e6e3b1c93bedfa4b84241921a44a29e727ed5f9bb88d7f906d972131c930e845",
    "tests/capacity2409_triangle_autograd_v1/qualify.py": "de7eacaed659a1aca51cda3899b524b8dcd3c8d62aefa358bf21f32203acceaa",
    "tests/capacity2409_triangle_autograd_v1/reference_custody.py": "a305365dbeafe5ff05614077d886b43164b93b8a2a25772fd783a02c647a2ece",
    "tests/capacity2409_triangle_autograd_v1/replay.py": "1c9257b3ca5e50b8815865b286e488490df55dfd62bb405d26ea782c426f8e7f",
    "tests/capacity2409_triangle_autograd_v1/resources.py": "3254dce6a75e465a8cd97062e55f764d68fe8fd336b68f4c38c94afaa44ef3e7",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/nested_options_int32_public_ad_capacity_v1/binding.py": "fe2a382e9c28943da15fe2aaa41d7bb983d6af5d9ba812fceff2073e015fe050",
    "tests/pinned_reference_custody.py": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e",
    "tests/rankn_expand_v1/fixed_cases.py": "fe5ef6e001fa683905daa89af648309a2c7261383c323093bbb07d0aee027a2f",
    "tests/rankn_expand_v1/reference.py": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd",
    "tests/rankn_expand_v1/run.py": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab",
    "tests/rankn_float_copysign_v1/reference_environment.py": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_triangle_autograd_v1/cases.py": "07946baf32345e4b7cc0099eda118a406dae92863d98390cee44da5330d16e80",
    "tests/rankn_triangle_autograd_v1/native.py": "ccc223ba9fd7e745f82d832f40b8ebec8d17c76bee0355b2a3f3a959e0dd10f9",
    "tests/rankn_triangle_autograd_v1/negative.py": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4",
    "tests/rankn_triangle_autograd_v1/observer.py": "c554f048723f5d2c2416693443348fced9c52270e81f2d42b8f09f304f6b0728",
    "tests/rankn_triangle_autograd_v1/reference.py": "3e2aa8abc51709c0d330e14f7df2b8b2c94f037425f047d020e3bb6aa1260179",
    "tests/rankn_triangle_autograd_v1/reference_rows.py": "ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df",
    "tests/rankn_triangle_autograd_v1/replay.py": "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945",
    "tests/rankn_triangle_autograd_v1/resources.py": "fe39b511fb42cf07c427ac0b5035fdce633a8316d3cb9207fc61fe3ee54beb03",
    "tests/rankn_triangle_v1/cases.py": "90ff2154d1ba195afad894e42bcf2d5885c5b4cfca15712cedbd5b0e00acf9b1",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/triangle_owned_training_v1/reference_custody.py": "e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04",
    "tools/current_runtime/rankn_triangle_autograd_v1/recheck.py": "5982f34e84bb534e6be36ac3b05f4a7e4b1d644a8257f0752425c17de0372751",
    "tools/current_runtime/dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "tools/current_runtime/nested_options_triangle_capacity_v1/compose.py": "6d8f389a6ad8bd0e9ce207ae148714caec9a693a719966d05adbabc9e1de9b67",
    "tools/current_runtime/extent_tail_growth_v1/body-edit.json": "d117b0b41da82d38bd7c2547a44d98df915ea37105f0e2a810de3e5898c8f0a5",
    "tools/current_runtime/extent_tail_growth_v1/storage_capacity.hepta": "bb824fea8e66e3e5182cd80a01642d7e68d6b9d0994718dbbb2db3a98030b662",
    "tools/current_runtime/source/units/runtime800_00.hepta": "fc16ea8e128c192f7c1d353d636bf73ba67c574039ecdbf2733d59a3ef24b13d",
    "tools/current_runtime/source/units/runtime800_01.hepta": "26a2c3be048f07b1310500d52cdb5983e1ddf7626ba52bfae091e66f3aa33c2c",
    "tools/current_runtime/source/units/runtime800_08.hepta": "366db82fb76605b56f19332df25ba099652fd9606680168a554721d4a35b28c5",
    "tools/current_runtime/source/units/runtime800_12.hepta": "56969135c361828fdc3433dffc91066a2e9d5b1d2e94060b6dd608311cdda759",
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
}
SELECTED = {
    PREFIX + "application/candidate.json": "application-candidate.json",
    PREFIX + "application/native/build.json": "application-build.json",
    PREFIX + "application/native/heptatorch": "exact-image/heptatorch",
    PREFIX + "application/composed/aggregate.hepta": "exact-image/aggregate.hepta",
    PREFIX + "application/composed/source-admission.json": "source-admission.json",
    QUALIFICATION + "report.json": "coordinator-report.json",
    QUALIFICATION + "native/report.json": "original-numerical-report.json",
    QUALIFICATION + "replay/report.json": "original-numerical-replay.json",
    QUALIFICATION + "processes/resource-native/runner.json": "resource-process.json",
    QUALIFICATION + "processes/resource-native/runner.stderr": "resource-process.stderr",
    QUALIFICATION + "processes/resource-native/runner.stdout": "resource-process.stdout",
}
SELECTED.update({"workspace/" + path: "original-source/" + path for path in SOURCE_PINS})


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def emit(value):
    print(json.dumps(value, sort_keys=True, allow_nan=False), flush=True)


class StripRedirectAuthorization(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, target):
        need(urllib.parse.urlsplit(target).scheme == "https", "HTTPS artifact redirect")
        redirected = super().redirect_request(request, response, code, message, headers, target)
        if redirected is not None:
            redirected.remove_header("Authorization")
        return redirected


class DigestReader:
    def __init__(self, stream):
        self.stream = stream
        self.hash = hashlib.sha256()
        self.size = 0

    def read(self, count=-1):
        data = self.stream.read(count)
        self.hash.update(data)
        self.size += len(data)
        return data


def elf_layout(raw):
    need(len(raw) == ELF_BYTES and digest(raw) == ELF_SHA
         and raw[:6] == b"\x7fELF\x02\x01", "entire original little-endian ELF64 image")
    values = struct.unpack_from("<16sHHIQQQIHHHHHH", raw)
    offset, stride, count = values[5], values[9], values[10]
    need(values[2] == 62 and stride == 56 and 0 < count <= 32
         and offset + stride * count <= len(raw), "bounded x86-64 program header table")
    result = []
    for index in range(count):
        fields = struct.unpack_from("<IIQQQQQQ", raw, offset + index * stride)
        names = ("type", "flags", "offset", "vaddr", "paddr", "filesz", "memsz", "align")
        row = dict(zip(names, fields))
        need(row["offset"] + row["filesz"] <= len(raw), "complete program file extent")
        result.append(row)
    return dict(entry=values[4], headers=result,
        load_file_bytes=sum(row["filesz"] for row in result if row["type"] == 1),
        load_memory_bytes=sum(row["memsz"] for row in result if row["type"] == 1))


def source_identity(root):
    identities = {}
    for path, expected in SOURCE_PINS.items():
        target = root / path
        raw = target.read_bytes()
        need(digest(raw) == expected and target.is_file() and not target.is_symlink(),
             "entire pinned original dependency: " + path)
        identities[path] = dict(bytes=len(raw), sha256=expected, mode=stat.S_IMODE(target.stat().st_mode))
    return identities


def load_original(root, relative, name):
    path = root / relative
    raw = path.read_bytes()
    need(relative in SOURCE_PINS and digest(raw) == SOURCE_PINS[relative],
         "complete pinned actual source before import: " + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "complete imported source unchanged")
    return module


def verify_definitions(module, raw, filename):
    """Compare every actual top-level function and every directly defined method."""
    code = compile(raw, str(filename), "exec", dont_inherit=True, optimize=0)
    compiled = {child.co_name: child for child in code.co_consts
                if isinstance(child, types.CodeType)}
    definitions = {}
    for node in ast.parse(raw).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            actual = getattr(module, node.name)
            need(isinstance(actual, types.FunctionType)
                 and actual.__code__ == compiled[node.name],
                 "actual complete original function code: " + node.name)
            definitions[node.name] = "complete-original-function"
        elif isinstance(node, ast.ClassDef):
            cls = getattr(module, node.name)
            methods = {child.co_name: child for child in compiled[node.name].co_consts
                       if isinstance(child, types.CodeType)}
            for method in node.body:
                if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    actual = getattr(cls, method.name)
                    need(isinstance(actual, types.FunctionType)
                         and actual.__code__ == methods[method.name],
                         "actual complete original method code: " + node.name + "." + method.name)
                    definitions[node.name + "." + method.name] = "complete-original-method"
    return definitions


def original_module(root):
    identities = source_identity(root)
    relative = "tests/capacity2409_triangle_autograd_v1/resources.py"
    resource = load_original(root, relative, "exact_capacity2409_ad_resource_diagnostic")
    raw = (root / "tests/rankn_triangle_autograd_v1/resources.py").read_bytes()
    need(resource._source == raw
         and digest(raw) == "fe39b511fb42cf07c427ac0b5035fdce633a8316d3cb9207fc61fe3ee54beb03",
         "every original resource byte unchanged in the actual current wrapper")
    replay, native, s = resource.replay, resource.native, resource.s
    need(replay._source == (root / "tests/rankn_triangle_autograd_v1/replay.py").read_bytes()
         and digest(native._source) == "24e3193f4f7e7669ac2e63a4ea780d5f5ffbf6a7cb9d343fb17a0464f58da069"
         and native.ORIGINAL_SOURCE_DERIVATION["complete_original_source_inverse"]
         and native.ORIGINAL_SOURCE_DERIVATION["changed_complete_definitions"] == ["bind", "producer_paths"],
         "whole unchanged pure reader and exactly admitted native producer/source migration")
    contexts = [
        (resource, raw, Path(resource.__file__).with_name("derived-resources.py")),
        (replay, replay._source, Path(replay.__file__).with_name("derived-replay.py")),
        (native, native._source, Path(native.__file__).with_name("derived-native.py")),
    ]
    for module in (s, resource.storage, s.wire, s.wire.transport,
                   native.observer, native.observer.base, s.observer):
        path = Path(module.__file__).resolve(strict=True)
        rel = path.relative_to(root).as_posix()
        need(rel in SOURCE_PINS and digest(path.read_bytes()) == SOURCE_PINS[rel],
             "actual original transport/Owner dependency belongs to the complete source census")
        contexts.append((module, path.read_bytes(), path))
    live = {}
    for module, source, filename in contexts:
        name = Path(filename).relative_to(root).as_posix()
        need(name not in live, "distinct complete original executable source context")
        live[name] = dict(bytes=len(source), sha256=digest(source),
                         definitions=verify_definitions(module, source, filename))
    expected_producers = {str((root / path).resolve()) for path in PRODUCER_PINS}
    actual_producers = {str(path.resolve()) for path in native.producer_paths()}
    need(actual_producers == expected_producers and str(Path(resource.__file__).resolve()) in actual_producers,
         "all thirty-six actual numerical/resource producers are physically retained")
    rows = resource.recipes()
    need(resource.LOW == LOW and resource.HIGH == HIGH and len(rows) == 12
         and [row["address_limit"] for row in rows] == [LOW, HIGH] * 6
         and all(row["forward_side"] == 512 and row["backward_side"] == 128
                 and row["recovery_side"] == 32 for row in rows),
         "all original twelve recipes and their unchanged20/128MiB address limits")
    need(source_identity(root) == identities, "every complete source byte and mode unchanged after import")
    return resource, identities, live


def source_evidence(selected):
    root = selected / "original-source"
    primitives = load_original(root, "tools/current_runtime/dual_autograd_v1/compose.py",
                               "diagnostic_complete_2409_function_parser")
    capacity = load_original(root, "tools/current_runtime/nested_options_triangle_capacity_v1/compose.py",
                             "diagnostic_complete_separate_Owner_admission")
    portable = load_original(root, "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py",
                             "diagnostic_complete_portable_source_reader")
    raw = (selected / "exact-image/aggregate.hepta").read_bytes()
    need(digest(raw) == SOURCE_SHA, "complete actual compiled aggregate bytes")
    functions = primitives.functions(raw)
    whole = portable.parse_source(raw)
    need(len(functions) == whole["functions"] == 2409 and functions == whole["definitions"],
         "both whole-source readers agree on all2409 actual functions")
    ledger = json.loads((root / "tools/current_runtime/extent_tail_growth_v1/body-edit.json").read_bytes())
    baseline = {}
    for path, expected in ledger["whole_baseline_units"].items():
        body = (root / path).read_bytes()
        need(dict(bytes=len(body), sha256=digest(body)) == expected, "entire frozen allocator baseline unit")
        baseline[path] = portable.parse_source(body, unit=True)["definitions"]
    policies = {}
    for name, expected in ledger["preserved_source_roots"].items():
        body = baseline[expected["source"]][name]
        fact = dict(bytes=len(body), sha256=digest(body))
        need(fact == {key: expected[key] for key in ("bytes", "sha256")}
             and functions[name] == body, "entire retained actual allocator policy: " + name)
        policies[name] = fact
    replacement = (root / "tools/current_runtime/extent_tail_growth_v1/storage_capacity.hepta").read_bytes()
    need(functions["storage_capacity"] == replacement
         and digest(replacement) == "bb824fea8e66e3e5182cd80a01642d7e68d6b9d0994718dbbb2db3a98030b662",
         "actual source uses the exact previously qualified tail-aware planner body")
    owner_path = root / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"
    owner_raw = owner_path.read_bytes()
    owners = portable.parse_source(owner_raw, unit=True)
    need(owners["functions"] == 10 and len(owners["imports"]) == 19
         and owners["exports"] == ["step", "close"]
         and tuple(owners["definitions"]) == tuple(capacity.OWNER_FUNCTIONS)
         and not set(owners["definitions"]).intersection(functions),
         "complete separately compiled Owner unit without aggregate shadowing")
    for name, expected in capacity.OWNER_FUNCTIONS.items():
        body = owners["definitions"][name]
        need(dict(bytes=len(body), sha256=digest(body)) == expected
             and sorted(owners["calls"][name]) == capacity.OWNER_CALLS[name],
             "entire Owner body and complete local call set: " + name)
    imported = {}
    for name, signature in owners["imports"].items():
        need(name in functions and whole["signatures"][name] == signature,
             "complete actual aggregate ABI for every Owner import")
        imported[name] = dict(bytes=len(functions[name]), sha256=digest(functions[name]))
    admission = json.loads((selected / "source-admission.json").read_bytes())
    need(admission["source"] == dict(bytes=len(raw), sha256=SOURCE_SHA)
         and admission["functions"] == 2409
         and admission["complete_Owner_import_body_identities"] == imported
         and admission["complete_separately_compiled_owner_support"]["complete_functions"] == capacity.OWNER_FUNCTIONS,
         "original complete build source proof binds the same actual Owner bodies and imports")
    folder = selected / "actual-native-functions"
    folder.mkdir()
    names = sorted(set(policies) | set(imported) | {
        "storage_capacity", "entry", "gradient_present", "public_node", "object_command",
        "dtype_original_object_command", "to_view_sync_requires",
        "gradient_get_public", "backward_command"})
    facts = {}
    for name in names:
        body = functions[name]
        (folder / (name + ".hepta")).write_bytes(body)
        facts[name] = dict(bytes=len(body), sha256=digest(body), callees=primitives.direct(body))
    for name, body in owners["definitions"].items():
        (folder / ("owner-" + name + ".hepta")).write_bytes(body)
    result = dict(source_sha256=SOURCE_SHA, functions=2409,
        complete_function_identities={name:dict(bytes=len(body), sha256=digest(body)) for name, body in functions.items()},
        allocator_policies=policies, selected_complete_functions=facts,
        owner_unit=dict(bytes=len(owner_raw), sha256=digest(owner_raw)),
        complete_owner_functions=capacity.OWNER_FUNCTIONS, complete_owner_calls=capacity.OWNER_CALLS,
        complete_owner_import_bodies=imported, source_reconstructed_in_this_reader=False,
        full_compiler_or_cold_admission_reexecuted=False, native_qualification_transferred=False)
    dump(selected / "actual-native-function-identities.json", result)
    emit(dict(diagnostic="complete-actual-source-and-Owner-identities",
              source_sha256=SOURCE_SHA, functions=2409, selected_complete_functions=facts,
              owner_unit=result["owner_unit"], complete_owner_functions=capacity.OWNER_FUNCTIONS))
    return result


def owner_geometry(raw):
    result = dict(bytes=len(raw), sha256=digest(raw),
                  header_words=list(struct.unpack_from("<" + "Q" * min(32, len(raw) // 8), raw)))
    if not raw:
        result["empty"] = True
        return result
    base = 139264
    need(len(raw) >= base + 144, "entire diagnostic Owner arena header")
    header = list(struct.unpack_from("<18Q", raw, base))
    slots, pool, count = header[2], header[3], header[4]
    data_start = base + 144 + 552 * slots
    free_start = base + 128 + 512 * slots
    need(0 < slots <= 65536 and data_start + pool == len(raw)
         and 0 <= count <= (data_start - free_start) // 16,
         "bounded original pool/free-table geometry from complete actual Owner")
    extents = [list(struct.unpack_from("<2Q", raw, free_start + index * 16))
               for index in range(count)]
    need(all(offset <= pool and size <= pool - offset for offset, size in extents)
         and all(extents[index][0] + extents[index][1] <= extents[index+1][0]
                 for index in range(len(extents)-1)),
         "every original free extent is ordered and within the physical pool")
    result.update(arena_header_words=header, slots=slots, pool_bytes=pool,
        data_start=data_start, free_extent_count=count, free_extents=extents,
        free_bytes=sum(size for _, size in extents),
        trailing_free_bytes=extents[-1][1] if extents and sum(extents[-1]) == pool else 0,
        requested_next_slots=result["header_words"][6], requested_next_pool=result["header_words"][7],
        clone_allocation_payload_bytes=len(raw), clone_mmap_bytes_at_page4096=(len(raw) + 16 + 4095) // 4096 * 4096,
        clone_mmap_rounding_assumption="observational estimate; complete buffer allocator remains in the unchanged ELF")
    return result


def original_failure(selected, resource):
    root = selected / "original-resource"
    failure = json.loads((root / "failure.json").read_bytes())
    need("no-partial-gradients" in failure["traceback"]
         and "'actual transaction status', 3, 0" in failure["traceback"],
         "preserved exact original gradient-absence query allocation failure")
    population = json.loads((root / "population.json").read_bytes())
    need(population == resource.recipes(), "entire unchanged original resource population")
    observed_directories = {path.name: path for path in root.iterdir()
                            if path.is_dir() and path.name.startswith("rank") and "-a" in path.name}
    need(0 < len(observed_directories) <= 12
         and set(observed_directories) == {row["id"] for row in population[:len(observed_directories)]},
         "retained directories are the exact attempted prefix of the unchanged original population")
    rows = []
    for index, recipe in enumerate(population[:len(observed_directories)]):
        path = observed_directories[recipe["id"]]
        final = index + 1 == len(observed_directories)
        frames = [json.loads(line) for line in (path / "frames.jsonl").read_bytes().splitlines() if line]
        witnesses = [json.loads(line) for line in (path / "owner-witnesses.jsonl").read_bytes().splitlines() if line]
        status = (path / "child-status-start.txt").read_text()
        limits = (path / "child-limits.txt").read_bytes()
        resource.verify_limit(limits, recipe["address_limit"])
        need(frames, "complete original frame receipts")
        if final:
            need(recipe["profile"] == "limited" and frames[-1]["label"] == "no-partial-gradients"
                 and frames[-1]["actual_status"] == 3 and frames[-1]["expected_status"] == 0,
                 "exact original failing frame is retained with its unmodified expected status")
        pure = resource.replay.Replay(path, dict(native_sha256=ELF_SHA))
        caught = None
        try:
            resource.execute(pure, recipe)
        except AssertionError as error:
            caught = error.args
        need(caught == ((("no-partial-gradients", "actual recorded transaction status", 3, 0),) if final else None),
             "the entire original pure reader rederives each completed prefix and the exact terminal assertion")
        need(pure.calls == len(frames) and pure.owners == len(witnesses)
             and pure.request_stream.read() == pure.response_stream.read() == b"",
             "every original request, response and complete Owner observation consumed exactly")
        pure.request_stream.close()
        pure.response_stream.close()
        owner_names = {item.stem for item in (path / "owner-cas/owners").glob("*.json")}
        block_names = {item.stem for item in (path / "owner-cas/blocks").glob("*.gz")}
        need(pure.reader.used_owners == owner_names and pure.reader.used_blocks == block_names,
             "every original full Owner manifest and compressed block re-read")
        owner_rows = {}
        for witness in witnesses:
            raw = pure.reader.get(witness["sha256"], witness["length"])
            owner_rows.setdefault(witness["sha256"], owner_geometry(raw))
        row = dict(directory=path.name, original_terminal_failure=final,
            original_frames=frames, original_owner_witnesses=witnesses,
            original_child_status=status, original_limits=limits.decode(),
            complete_original_owner_geometries=owner_rows,
            entire_original_pure_prefix_replayed=True,
            original_replayed_terminal_assertion=caught,
            complete_original_request_response_frames=pure.calls,
            complete_original_owner_observations=pure.owners,
            complete_original_owner_bytes_read=pure.logical_owner_bytes,
            original_failed_run_requalified=False)
        rows.append(row)
        emit(dict(diagnostic="entire-original-failed-session-records", **row))
    emit(dict(diagnostic="original-failure", **failure))
    dump(selected / "original-failed-prefix-readback.json", dict(
        status="PASS_EXACT_ORIGINAL_FAILURE_PREFIX_READBACK", original_resource_gate_remains_failed=True,
        original_failure=failure, original_rows=rows, native_executed_by_reader=False))
    return rows


def preserved_original_reports(selected):
    candidate = json.loads((selected / "application-candidate.json").read_bytes())
    numerical_raw = (selected / "original-numerical-report.json").read_bytes()
    numerical = json.loads(numerical_raw)
    replay = json.loads((selected / "original-numerical-replay.json").read_bytes())
    coordinator = json.loads((selected / "coordinator-report.json").read_bytes())
    process = json.loads((selected / "resource-process.json").read_bytes())
    for build in (candidate, numerical["build"], replay["build"]):
        need(build["functions"] == 2409 and build["native_sha256"] == ELF_SHA
             and build["source_sha256"] == SOURCE_SHA,
             "original candidate and both completed original readers bind the same actual image")
    need(numerical["status"] == "PASS_NATIVE_TRIANGLE_AUTOGRAD_ACTUAL_DIFFERENTIAL"
         and replay["status"] == "PASS_COMPLETE_TRIANGLE_AUTOGRAD_ACTUAL_DIFFERENTIAL_READBACK"
         and numerical["cases"] == replay["cases"] == 906
         and numerical["backward_successes"] == replay["backward_successes"] == 3624
         and numerical["frames"] == replay["frames"] == 29540
         and numerical["owner_observations"] == replay["owner_observations"] == 15448
         and numerical["rollback_frames"] == replay["rollback_frames"] == 924
         and replay["original_report"] == dict(bytes=len(numerical_raw), sha256=digest(numerical_raw)),
         "all original906/3624 and physical replay totals remain bound to complete actual reports")
    need(coordinator["status"] == "FAIL"
         and [row["name"] for row in coordinator["stages"]] == ["native", "replay"]
         and process["started"] is True and process["exit_code"] == 1
         and process["stdout_EOF"] is True and process["stderr_EOF"] is True
         and process["forced_cleanup"] is False and not process.get("timed_out")
         and not process.get("execution_error") and not process["cleanup_errors"]
         and not process["running_descendants_after_cleanup"] and not process["terminated_process_groups"],
         "original resource child completed with its real failing exit, without timeout or forced cleanup")
    for channel in ("stdout", "stderr"):
        raw = (selected / ("resource-process." + channel)).read_bytes()
        need(len(raw) == process[channel + "_bytes"]
             and digest(raw) == process[channel + "_sha256"],
             "entire original child " + channel + " matches its supervisor receipt")
    need(b"no-partial-gradients" in (selected / "resource-process.stderr").read_bytes(),
         "original child stderr carries the same exact failure label")
    result = dict(original_completed_numerical_cases=906, original_completed_backward_successes=3624,
        original_completed_raw_replay=True, original_resource_gate_conclusion="FAIL",
        original_final_qualification_completed=False, same_source_sha256=SOURCE_SHA,
        same_native_sha256=ELF_SHA, resource_child_exit_code=process["exit_code"],
        original_numerical_report=dict(bytes=len(numerical_raw), sha256=digest(numerical_raw)),
        numerical_gate_or_resource_predicates_changed=False, any_original_run_requalified=False)
    dump(selected / "preserved-original-report-scope.json", result)
    emit(dict(diagnostic="preserved-original-completed-and-failed-stage-scope", **result))
    return result


def trace_original_cases(selected, resource, sources, live, failed_id):
    """Only proc-file and whole-Owner observations bracket original numerical calls."""
    original_root = selected / "original-source"
    for path in PRODUCER_PINS:
        need((selected / "original-resource/producer" / path).read_bytes()
             == (original_root / path).read_bytes(),
             "actual retained producer equals every pinned current/original byte: " + path)
    binary = (selected / "exact-image/heptatorch").resolve(strict=True)
    raw_elf = binary.read_bytes()
    need(digest(raw_elf) == ELF_SHA and len(raw_elf) == ELF_BYTES, "exact retained native image")
    layout = elf_layout(raw_elf)
    dump(selected / "original-elf-layout.json", layout)
    emit(dict(diagnostic="complete-original-elf-program-headers", **layout))
    new_root = selected / "new-resource-observations"
    new_root.mkdir()
    original_execute = resource.execute
    original_call = resource.s.Runner.call
    original_init = resource.LimitedRunner.__init__
    outcomes = []
    process_images = {}

    class TracedRunner(resource.LimitedRunner):
        def __init__(self, runtime, output, limit):
            self.address_limit = limit
            self.trace_path = output / "proc"
            self.trace_path.mkdir()
            self.trace_sequence = 0
            original_init(self, runtime, output, limit)

        def snapshot(self, label, phase):
            state = self.session.owner()
            pid = self.session.pid
            process = Path("/proc") / str(pid)
            if pid not in process_images:
                actual = (process / "exe").read_bytes()
                need(len(actual) == ELF_BYTES and digest(actual) == ELF_SHA,
                     "actual executing proc executable equals the complete exact retained ELF")
                process_images[pid] = dict(bytes=len(actual), sha256=digest(actual))
            self.trace_sequence += 1
            folder = self.trace_path / f"{self.trace_sequence:04d}-{phase}"
            folder.mkdir()
            captured, proc_bytes = {}, {}
            for filename in ("maps", "smaps", "status", "limits", "syscall"):
                raw = (process / filename).read_bytes()
                (folder / filename).write_bytes(raw)
                proc_bytes[filename] = raw
                captured[filename] = dict(bytes=len(raw), sha256=digest(raw))
            resource.verify_limit(proc_bytes["limits"], self.address_limit)
            raw = state["bytes"]
            need(set(state) == {"pointer", "length", "live", "bytes"}
                 and len(raw) == state["length"] and state["live"] == 1,
                 "complete live physical diagnostic Owner without a projected state")
            compressed = gzip.compress(raw, compresslevel=6, mtime=0)
            (folder / "whole-owner.bin.gz").write_bytes(compressed)
            owner = dict(pointer=state["pointer"], length=state["length"], live=state["live"],
                         compressed_bytes=len(compressed), compressed_sha256=digest(compressed),
                         **owner_geometry(raw))
            mappings = []
            for line in proc_bytes["maps"].decode().splitlines():
                columns = line.split(maxsplit=5)
                low, high = (int(part, 16) for part in columns[0].split("-"))
                mappings.append(dict(start=low, end=high, bytes=high-low, permissions=columns[1],
                    file_offset=int(columns[2], 16), device=columns[3], inode=int(columns[4]),
                    name=columns[5] if len(columns) == 6 else ""))
            status = dict(line.split(":", 1) for line in proc_bytes["status"].decode().splitlines()
                          if ":" in line)
            fields = status["VmSize"].split()
            need(len(fields) == 2 and fields[1] == "kB", "exact Linux VmSize units")
            virtual_bytes = int(fields[0]) * 1024
            summary = dict(label=label, phase=phase, frame=self.calls, pid=pid,
                original_address_limit_bytes=self.address_limit, actual_proc_executable=process_images[pid],
                owner=owner, mappings=mappings, mapped_bytes=sum(row["bytes"] for row in mappings),
                mapped_regions=len(mappings), virtual_bytes=virtual_bytes,
                address_limit_minus_vm_size_bytes=self.address_limit - virtual_bytes,
                virtual_memory={key: value.strip() for key, value in status.items()
                                if key.startswith("Vm") or key in ("Threads", "State")},
                complete_proc_files=captured)
            dump(folder / "snapshot.json", summary)
            emit(dict(diagnostic="new-unchanged-limit-original-call-boundary", case=self.output.name,
                **{key:value for key, value in summary.items() if key != "mappings"}))
            return summary

        def call(self, commands, label, status=0):
            self.snapshot(label, "before")
            try:
                return original_call(self, commands, label, status)
            finally:
                self.snapshot(label, "after")

    def fresh_query_control(runner, row, include_medium_graph):
        # These two explicitly named diagnostic sessions are separate from all
        # twelve unchanged original cases. No original expected error is changed.
        rank = row["rank"]
        large = resource.leaf(runner, rank, row["forward_side"], "large-leaf")
        medium = resource.leaf(runner, rank, row["backward_side"], "medium-leaf")
        small = resource.leaf(runner, rank, row["recovery_side"], "small-leaf")
        seeds = runner.call([resource.s.create(resource.operand(rank, row["backward_side"])),
                             resource.s.create(resource.operand(rank, row["recovery_side"]))], "seeds")
        middle = None
        if include_medium_graph:
            middle = runner.call([resource.native.command(medium, row["action"], row["diagonal"])],
                                 "prepare-backward-graph")[0]["value"]
        present = runner.call([(59, h) for h in (large, medium, small)], "no-partial-gradients")
        resource.s.need([reply["value"] for reply in present] == [0, 0, 0],
                        "fresh original leaves have no published gradients")
        return dict(query_values=[reply["value"] for reply in present],
            source_handles=[large, medium, small], seed_handles=[reply["value"] for reply in seeds],
            committed_medium_graph=middle, failed_requests_submitted=0,
            include_medium_graph=include_medium_graph, diagnostic_only=True)

    def one(row, control=None):
        need(control in (None, "skip-failed-requests-keep-medium-graph",
                         "skip-failed-requests-and-medium-graph"), "one explicit diagnostic case kind")
        name = ("original-" if control is None else control + "-") + row["id"]
        output = new_root / name
        output.mkdir()
        runner = None
        result = dict(id=row["id"], directory=name, diagnostic_only=True,
                      original_address_limit_bytes=row["address_limit"],
                      unchanged_original_execute_called=control is None,
                      separate_fresh_query_control=control)
        try:
            runner = TracedRunner.__new__(TracedRunner)
            TracedRunner.__init__(runner, binary, output, row["address_limit"])
            need(resource.execute is original_execute and resource.s.Runner.call is original_call
                 and resource.LimitedRunner.__init__ is original_init,
                 "actual original numerical/Owner/limit callable identities remain unchanged")
            if control is None:
                result["observation"] = original_execute(runner, row)
            else:
                need(row["profile"] == "limited" and row["address_limit"] == LOW,
                     "separate fresh control uses the exact failed limited recipe")
                result["observation"] = fresh_query_control(
                    runner, row, control == "skip-failed-requests-keep-medium-graph")
            result["observed_outcome"] = "ORIGINAL_ASSERTIONS_RETURNED"
        except BaseException as error:
            result.update(observed_outcome="ORIGINAL_ASSERTION_OR_EXECUTION_FAILURE",
                          error_type=type(error).__name__, error=repr(error),
                          traceback=traceback.format_exc())
        finally:
            if runner is not None and hasattr(runner, "session"):
                result["frames"] = runner.calls
                result["pid"] = runner.session.pid
                try:
                    runner.snapshot("final-before-eof", "final")
                    runner.finish()
                    result["native_exit_code"] = runner.session.exit_code
                    result["complete_original_transport_retained"] = True
                except BaseException:
                    runner.session.close_input()
                    result["cleanup_traceback"] = traceback.format_exc()
            dump(output / "diagnostic-case.json", result)
            emit(dict(diagnostic="new-original-resource-observation", **result))
        need("cleanup_traceback" not in result, "diagnostic child must finish with complete original transport")
        return result

    recipes = resource.recipes()
    for row in recipes:
        outcomes.append(one(row))
    failed = [result for result in outcomes if result["observed_outcome"] != "ORIGINAL_ASSERTIONS_RETURNED"]
    control_row = next(row for row in recipes if row["id"] == failed_id)
    controls = [one(control_row, name) for name in (
        "skip-failed-requests-keep-medium-graph", "skip-failed-requests-and-medium-graph")]
    need(source_identity(original_root) == sources and binary.read_bytes() == raw_elf,
         "every complete actual observer source/mode and exact native image remains unchanged")
    need(len(outcomes) == 12 and [row["original_address_limit_bytes"] for row in outcomes] == [LOW, HIGH] * 6
         and len(controls) == 2, "all unchanged original cases and only two separate fresh controls")
    result = dict(schema="heptatorch.capacity2409.triangle-autograd.resource-diagnostic.v1",
        status="COMPLETE_DIAGNOSTIC_OBSERVATIONS_NO_RUNTIME_QUALIFICATION",
        original_run=RUN, original_artifact=ARTIFACT, native_sha256=ELF_SHA,
        source_sha256=SOURCE_SHA, original_low_address_limit_bytes=LOW,
        original_high_address_limit_bytes=HIGH, actual_original_resource_cases_attempted=len(outcomes),
        original_cases_with_all_assertions_returned=len(outcomes)-len(failed),
        original_cases_failed=len(failed), outcomes=outcomes,
        separate_fresh_query_controls=controls, actual_proc_executables=process_images,
        complete_original_observer_sources=sources, actual_original_executable_definition_census=live,
        all_inputs_unchanged=True, whole_original_execute_and_numerical_owner_predicates_unchanged=True,
        original_resource_limits_changed=False, original_failed_run_requalified=False,
        full_build_admission_reexecuted_in_diagnostic=False,
        complete_resource_gate_qualified=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    dump(selected / "new-resource-diagnostic.json", result)
    emit(dict(diagnostic="new-resource-diagnostic-complete", **result))
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "asserted isolated Python without site or bytecode")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "new canonical diagnostic output")
    output.mkdir(parents=True)
    selected_output = output / "selected"
    selected_output.mkdir()
    token = os.environ["GH_TOKEN"]
    need(bool(token), "read-only GitHub Actions token is present")
    opener = urllib.request.build_opener(StripRedirectAuthorization())

    def request(suffix):
        return urllib.request.Request(
            "https://api.github.com/repos/" + REPOSITORY + suffix,
            headers={"Authorization": "Bearer " + token,
                     "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28",
                     "User-Agent": "HeptaTorch-exact-failure-evidence-reader"})

    with opener.open(request("/actions/artifacts/" + str(ARTIFACT)), timeout=90) as response:
        raw_metadata = response.read((1 << 20) + 1)
    need(len(raw_metadata) <= 1 << 20, "bounded artifact identity response")
    metadata = json.loads(raw_metadata)
    need(metadata["id"] == ARTIFACT and metadata["name"] == "hia-capacity2409-triangle-autograd-49677131068-1"
         and metadata["size_in_bytes"] == ZIP_BYTES and not metadata["expired"]
         and metadata["digest"] == "sha256:" + ZIP_SHA
         and metadata["workflow_run"]["id"] == RUN
         and metadata["workflow_run"]["head_sha"] == HEAD
         and metadata["workflow_run"]["head_branch"] == "hia/continuation-20261215",
         "exact original failed run, commit and finalized artifact digest")
    print(json.dumps(dict(stage="download-original-artifact", run=RUN, artifact=ARTIFACT,
                          bytes=ZIP_BYTES, sha256=ZIP_SHA)), flush=True)
    zip_path = output / "original-artifact.zip"
    total, zip_hash = 0, hashlib.sha256()
    with opener.open(request("/actions/artifacts/" + str(ARTIFACT) + "/zip"), timeout=90) as response:
        with zip_path.open("xb") as destination:
            while block := response.read(1 << 20):
                total += len(block)
                need(total <= ZIP_BYTES, "artifact download stays within exact recorded length")
                zip_hash.update(block)
                destination.write(block)
    need(total == ZIP_BYTES and zip_hash.hexdigest() == ZIP_SHA,
         "complete original artifact ZIP bytes match GitHub's retained digest")
    print(json.dumps(dict(stage="zip-digest-verified", bytes=total, sha256=ZIP_SHA)), flush=True)

    saved, seen = {}, set()
    with zipfile.ZipFile(zip_path) as outer:
        infos = outer.infolist()
        need(len(infos) == 4 and {row.filename for row in infos} ==
             {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"},
             "exact four-file original transport envelope including complete native readback")
        need(all(not row.is_dir() and not row.flag_bits & 1 for row in infos),
             "ordinary unencrypted outer artifact members")
        need(outer.getinfo("manifest.json").file_size <= 64 << 20
             and outer.getinfo("SHA256SUMS").file_size <= 4096
             and outer.getinfo("native-member-readback.json").file_size <= 1 << 20,
             "bounded manifest, checksums and native readback")
        manifest_raw = outer.read("manifest.json")
        checksums_raw = outer.read("SHA256SUMS")
        expected_sums = (TAR_SHA + "  native-evidence.tar\n" + digest(manifest_raw) + "  manifest.json\n").encode()
        need(checksums_raw == expected_sums, "complete original archive and manifest checksum records")
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only"
             and manifest["missing_inputs"] == [] and len(manifest["members"]) == MEMBERS,
             "complete original transport manifest without missing inputs")
        archive = manifest["archive"]
        need(archive["path"] == "native-evidence.tar" and archive["sha256"] == TAR_SHA
             and archive["size"] == outer.getinfo("native-evidence.tar").file_size == TAR_BYTES,
             "exact nested archive size and originally logged digest")
        members = {row["path"]: row for row in manifest["members"]}
        need(len(members) == len(manifest["members"]), "unique complete original member names")
        for name in members:
            pure = PurePosixPath(name)
            need(not pure.is_absolute() and str(pure) == name and ".." not in pure.parts,
                 "normalized original archive member path")
        selected_names = dict(SELECTED)
        for name, value in members.items():
            if name.startswith(RESOURCE) and value["kind"] == "file":
                selected_names[name] = "original-resource/" + name[len(RESOURCE):]
        present = set(selected_names) & set(members)
        need(set(SELECTED) <= present and RESOURCE + "failure.json" in present
             and RESOURCE + "population.json" in present,
             "all fixed identities and original failed resource evidence retained")
        need(len(present) <= 2048 and sum(members[name]["size"] for name in present) <= 256 << 20,
             "bounded complete selected resource evidence and observer sources")
        for output_name in selected_names.values():
            pure = PurePosixPath(output_name)
            need(not pure.is_absolute() and str(pure) == output_name
                 and ".." not in pure.parts, "normalized selected output path")
        need(len(set(selected_names.values())) == len(selected_names),
             "distinct selected output names")
        readback_raw = outer.read("native-member-readback.json")
        readback = json.loads(readback_raw)
        need(readback["archive"] == dict(bytes=TAR_BYTES, sha256=TAR_SHA)
             and readback["complete_members"] == MEMBERS,
             "original complete native-member readback agrees with retained archive")
        (selected_output / "original-native-member-readback.json").write_bytes(readback_raw)
        for name in present:
            need(members[name]["kind"] == "file" and "hardlink_to" not in members[name]
                 and 0 <= members[name]["size"] <= MAX_SELECTED_BYTES,
                 "selected evidence is a bounded original regular file")
        with outer.open("native-evidence.tar") as nested:
            reader = DigestReader(nested)
            with tarfile.open(fileobj=reader, mode="r|") as tar:
                for member in tar:
                    need(member.name in members and member.name not in seen,
                         "every original tar member has one exact manifest entry")
                    seen.add(member.name)
                    if member.name not in present:
                        continue
                    expected = members[member.name]
                    need(member.isfile() and not member.islnk() and member.size == expected["size"],
                         "selected member is the original ordinary file")
                    stream = tar.extractfile(member)
                    need(stream is not None, "selected original member has a byte stream")
                    with stream:
                        raw = stream.read(MAX_SELECTED_BYTES + 1)
                    need(len(raw) == expected["size"] and digest(raw) == expected["sha256"],
                         "entire selected member bytes equal original transport manifest")
                    name = selected_names[member.name]
                    target = selected_output / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(raw)
                    mode = int(expected["mode"], 8)
                    need(member.mode == mode and not mode & 0o7000, "exact ordinary original file mode")
                    target.chmod(mode)
                    saved[member.name] = dict(output=name, bytes=len(raw), sha256=digest(raw), mode=mode)
            while reader.read(1 << 20):
                pass
            need(reader.size == archive["size"] and reader.hash.hexdigest() == TAR_SHA,
                 "complete nested archive read and digest, including unrelated payload bytes")
        need(seen == set(members) and set(saved) == present,
             "complete archive traversal with only the requested files materialized")
        (selected_output / "original-manifest.json").write_bytes(manifest_raw)
        (selected_output / "original-SHA256SUMS").write_bytes(checksums_raw)
    (selected_output / "artifact-metadata.json").write_bytes(raw_metadata)
    receipt = dict(schema="heptatorch.exact-failed-run-diagnostic.v1",
        status="PASS_EXACT_ARTIFACT_DIAGNOSTIC_READ_ONLY", repository=REPOSITORY,
        original_run=RUN, original_head=HEAD, original_artifact=ARTIFACT,
        original_zip=dict(bytes=total, sha256=ZIP_SHA), original_archive=archive,
        original_manifest=dict(bytes=len(manifest_raw), sha256=digest(manifest_raw)),
        selected=saved, missing_optional=[],
        unrelated_payloads_extracted=False, original_evidence_modified=False,
        numerical_tests_rerun_by_artifact_reader=False, original_failed_run_requalified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    dump(selected_output / "diagnostic-receipt.json", receipt)
    print(json.dumps(dict(stage="complete-original-evidence-verified", **receipt), sort_keys=True), flush=True)
    binary = selected_output / "exact-image/heptatorch"
    source = selected_output / "exact-image/aggregate.hepta"
    need(digest(binary.read_bytes()) == ELF_SHA and binary.stat().st_size == ELF_BYTES
         and digest(source.read_bytes()) == SOURCE_SHA, "complete exact original native image and HIA source")
    preserved_original_reports(selected_output)
    resource, sources, live = original_module(selected_output / "original-source")
    source_evidence(selected_output)
    original_rows = original_failure(selected_output, resource)
    receipt["original_failed_resource_directories"] = [row["directory"] for row in original_rows]
    dump(selected_output / "diagnostic-original-failure.json", receipt)
    trace_original_cases(selected_output, resource, sources, live, original_rows[-1]["directory"])
    for original_name, fact in saved.items():
        path = selected_output / fact["output"]
        raw = path.read_bytes()
        need(len(raw) == fact["bytes"] and digest(raw) == fact["sha256"]
             and stat.S_IMODE(path.stat().st_mode) == fact["mode"],
             "every complete selected original source, native image and evidence file remains unchanged")
    emit(dict(status="COMPLETE_EXACT_CAPACITY2409_AD_RESOURCE_DIAGNOSTIC",
        original_run_requalified=False, original_low_address_limit_bytes=LOW,
        original_high_address_limit_bytes=HIGH,
        note="The original failed resource verdict is preserved. All twelve original cases retain their exact20/128MiB limits and numerical/Owner/transport predicates. Two separate fresh-process query controls omit failed requests, with or without the medium graph; they diagnose allocation pressure without qualifying the runtime."))


if __name__ == "__main__":
    main()
