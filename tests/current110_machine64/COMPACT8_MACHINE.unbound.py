"""Read fresh compact8/complex/copy110 source/object bytes and decode every original64 machine frame.

The original full machine algorithms remain byte-for-byte unchanged. The
current source relationship and genuine supervised original65 H records are
verified in full; no previous source, native or numerical qualification transfers.
"""
import ast
import hashlib
import json
import os
import resource
from pathlib import Path
import stat
import struct
import sys
import time
import traceback
import types
import zlib


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def ident(row):
    return {key: row[key] for key in ("bytes", "sha256")}


def unique(rows):
    value = {}
    for key, item in rows:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


WATCH = {}


def read(row):
    path = Path(row["path"])
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "ordinary absolute pinned path")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "regular single-link pinned input")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) == getattr(current, key)
             for key in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "complete input stable during read")
    need(pin(raw) == ident(row), "complete input identity: " + str(path))
    need(str(path) not in WATCH or ident(WATCH[str(path)]) == ident(row),
         "one identity for each physical input")
    WATCH[str(path)] = dict(row)
    return raw


def put(name, raw):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete durable output")
    return {"path": str(path), **pin(raw)}


def module(name, row, expected):
    raw = read(row)
    need(pin(raw) == expected, "unchanged original verification module")
    ast.parse(raw)
    value = types.ModuleType(name)
    value.__file__ = row["path"]
    sys.modules[name] = value
    exec(compile(raw, row["path"], "exec"), value.__dict__)
    return value


def audit(event, args):
    if (event == "subprocess.Popen" or event in ("os.system", "os.fork", "os.forkpty")
            or event.startswith(("socket.connect", "os.exec", "os.spawn"))):
        raise AssertionError("machine readback must not execute a child or network operation")


def tool_json(raw):
    value = parse(raw)
    if "content" in value:
        need(not value.get("isError", False), "successful archived tool response")
        texts = [item["text"] for item in value["content"] if item["type"] == "text"]
        need(len(texts) == 1, "one archived structured response")
        return parse(texts[0])
    return value


def verify_controller_adaptation(Q):
    original = read(Q["original_readback_controller"])
    need(pin(original) == {"bytes": 23945, "sha256": "cf6b0139ea8f580d8bb89c0cc4e7ff05f4c953ee9bd64fa7923ea81ae4dffc06"},
         "exact original complete machine reader used as source, without inheriting its native qualification")
    actual = read(Q["readback_controller"])
    need(actual == sys.orig_argv[-1].encode(), "whole executed adapted reader bytes")
    change = parse(read(Q["controller_adaptation"]))
    need(change["schema"] == "r54.c8fd.machine-reader-whole-reversible-adaptation.v1"
         and change["before"] == pin(original) and change["after"] == pin(actual),
         "complete original and adapted controller identities")
    forward = original
    for item in change["replacements"]:
        before, after = item["before_utf8"].encode(), item["after_utf8"].encode()
        need(before and after and before != after and forward.count(before) == 1,
             "one exact complete forward adapter replacement")
        forward = forward.replace(before, after, 1)
    need(forward == actual, "all adapted controller bytes reconstructed")
    reverse = actual
    for item in reversed(change["replacements"]):
        before, after = item["before_utf8"].encode(), item["after_utf8"].encode()
        need(reverse.count(after) == 1, "one exact complete inverse adapter replacement")
        reverse = reverse.replace(after, before, 1)
    need(reverse == original, "every original controller byte recovered")
    preserved = []
    for item in change["preserved_blocks"]:
        start, end = item["start_utf8"].encode(), item["end_utf8"].encode()
        def block(raw):
            need(raw.count(start) == 1 and raw.count(end) == 1, "unique complete core boundaries")
            left, right = raw.index(start), raw.index(end)
            need(left < right, "ordered complete core boundaries")
            return raw[left:right]
        before, after = block(original), block(actual)
        need(before == after and pin(before) == item["identity"], "whole machine core block unchanged")
        preserved.append({"name": item["name"], **pin(before)})
    need(len(preserved) == 4, "all four original computational core blocks retained")
    return {"status": "PASS_EXACT_CONTROLLER_ADAPTATION_AND_INVERSE",
            "before": pin(original), "after": pin(actual), "preserved_blocks": preserved,
            "replacement_count": len(change["replacements"]),
            "native_qualification_inherited": False}


def complete_zlib(row):
    packed = read(row["compressed"])
    limit = row["decoded"]["bytes"]
    need(type(limit) is int and 0 <= limit <= 134217728, "bounded complete source inverse/proof")
    decoder = zlib.decompressobj()
    raw = decoder.decompress(packed, limit + 1)
    need(len(raw) <= limit and not decoder.unconsumed_tail, "bounded complete zlib output")
    raw += decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and pin(raw) == row["decoded"], "single complete exact zlib stream")
    return raw


CURRENT_NATIVE = None
SMALLINT_COLD_REQUEST = parse('{"actual_source_job":"1a2c8ca0075-49c7-278e6","builder":{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"builder_inverse":{"bytes":40526,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/BUILDER_WHOLE_INVERSE.json","sha256":"fe0ce6e3b20fcf850897e63a8d759cefde5d815297717132e75789648f2f57da"},"candidate":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-source110-v1/candidate","compiler":{"bytes":729088,"path":"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-module-compiler","sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"complete_source_custody":{"bytes":271367,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-source110-v1/COMPLETE110_SOURCE_RELATION.json","sha256":"cc56cb85a18bcce54899a1576708f5a299140a6c13b4525ed6f4a0fb21a58279"},"composition_index":{"bytes":20725,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-source110-v1/COMPOSITION_INDEX.json","sha256":"371e1d10a78874598f0a637e446aa53400309b1d38d4f197a1c60b10de7da86f"},"composition_inverse":{"bytes":46795,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/COMPOSITION_WHOLE_INVERSE.json","sha256":"bf924ec7c3c536528deb2d80c7bb6dfa59bb2c658486dad898283e61e1b0e448"},"controller":{"bytes":13728,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/SUPERVISED_ORIGINAL65.py","sha256":"9fd026cf338425b6dd54792b34ac0e43c5c55b319e7c084e51bf34caaa6d6e75"},"controller_adaptation":{"bytes":75107,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/COMPLETE_CONTROLLER_INVERSE.json","sha256":"c6398d961b3489f19f2621f369dc5620f12ef4cbad2d66077ddb0b99db858641"},"derived_builder":{"bytes":18797,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/tools/current_runtime/build.py","sha256":"1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717"},"derived_inspector":{"bytes":4962,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/tools/stack_budget/inspect_stack.py","sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"expected_source_counts":{"blocks":44441,"external_calls":26562,"functions":4470,"instructions":210404,"unit_count":64},"full_SOURCE_admission":null,"header_candidate_source":{"bytes":309879,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/CANDIDATE_SOURCE.hepta","sha256":"0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"},"header_model":{"bytes":24974,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/CHECK_COMPLETE_ORIGINAL_HEADER.py","sha256":"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"},"header_parent_source":{"bytes":307129,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/PARENT_SOURCE.hepta","sha256":"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"},"header_source_derivation":{"bytes":7824,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/page_stack_source.py","sha256":"d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"linker":{"bytes":450560,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-build-actual-v1/candidate-linker","sha256":"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"},"materializer":{"bytes":53490,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/MATERIALIZE_COMPACT8_SOURCE110.py","sha256":"1d5aebfad85d60cd1d7c50d1a40e103ca9ca38f3f5215927524b5213c69d77da"},"materializer_packet":{"bytes":856113,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/COMPACT8_MATERIALIZER_PACKET.json","sha256":"f7e6e226556cd4148c3b05fc3cd74c3774864b0257bd726f25da71729a3d7c93"},"member_path_map":{"bytes":92260,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-source110-v1/MEMBER_PATH_MAP.json","sha256":"525d15da7fad2a6c792f3caf8ba609b19417ee7ce1f28f4515169bab86d15ce7"},"origin_index":{"bytes":42709,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-source110-v1/ORIGIN_SOURCE_INDEX.json","sha256":"5e17c2087a62e84cf863dd75fbecce30649b0dcec631189cde30878829c5c8a3"},"original_controller":{"bytes":19396,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/ORIGINAL_PAGE_CURSOR_SUPERVISED65.py","sha256":"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"},"output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-actual-v1","qualification":null,"ready":true,"resource":{"memory_max_bytes":4294967296,"timeout_seconds":600},"schema":"r54.copy112-complex-compact8.complete110.supervised-original65-request.v1","source_binding":{"bytes":86883,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/COMPACT8_SOURCE_BINDING.py","sha256":"0748b6f048a857e0ce59b9e9187545751256aa63d9e83adcf505ec65da3afa1a"},"source_index":{"bytes":42712,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-source110-v1/SOURCE_INDEX.json","sha256":"b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"},"source_preparation_execution":{"job_id":"1a2c8ca0075-49c7-278e6","launch":{"bytes":1028047,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/SOURCE_MATERIALIZATION_LAUNCH.json","sha256":"24a129eb0abf4da29f45e0471cd0b60b6648635e41cd7fed4989097c11a87edd"},"start":{"bytes":57147,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/H_SOURCE_START.raw.json","sha256":"2dc159c97eb3df3fa9dd3468cf9b55476f075808181614403630eda0c9d89878"},"status":{"bytes":730,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/H_SOURCE_STATUS.raw.json","sha256":"eeffc0760efe172b769951942f842c27b1cd0f05b5ce736a027ec766e5393ea4"},"streams":{"bytes":2238,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/H_SOURCE_STREAMS.raw.json","sha256":"e9561499bb21fc20495ece9482754ede57269cb7af35a65589659209b0bb7e13"}},"source_preparation_handoff":{"bytes":1080,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-source110-v1/HANDOFF.json","sha256":"c6582fdfb95b526baf5e6c42149d218637c4ca464a531833ee1cd0611d05e078"},"source_preparation_report":{"bytes":453525,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-source110-v1/REPORT.json","sha256":"e5a5a8fe407ed4c11ebd7588b013c068b8458962c041506534773d2fc9907c82"},"tool_authority":{"custody":{"bytes":22644,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-build-actual-v1/custody.json","sha256":"72baff0a38d994f38a97df4d4f717a0c9fa9bc78717ec587fcc66575c623ce72"},"h_start":{"bytes":1631,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/H_LINKER_START.raw.json","sha256":"5daa3aa2d16c06561c47660a06e8616b9967c4d8bc27cd33511e82a4f763050f"},"h_status":{"bytes":730,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/H_LINKER_STATUS.raw.json","sha256":"a93060d14c3e181c66b9b751a73bbc6aebcd3678a94f088fe20958eecb207ff8"},"h_streams":{"bytes":2315,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/H_LINKER_STREAMS.raw.json","sha256":"c171ae6d25a50c979d92fa9785b755615b7173c5604b3381554af48f40ffc95d"},"launch":{"bytes":927,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/BUILD_LAUNCH.ready.json","sha256":"da00f9c7402ac4a84c478034dbaa8057295404c8e49c176f7172618db50233ad"},"ready":true,"report":{"bytes":15588,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-build-actual-v1/build.json","sha256":"8bd7445d586de7679a6c287b4ccb54a073ab9bde23fb6382f9cdb93313cc57b6"}},"tool_authority_module":{"bytes":33024,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-copy112-complex-compact8-supervised65-controls-v1/TOOL_AUTHORITY.py","sha256":"fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422"}}')
SMALLINT_COLD_REQUEST_PIN = {'bytes': 11226, 'sha256': '12a49bafca8a5d150b65d9b2738472302fed3a7215fcd2504e5a66a0abedd8b4'}


def verify_page_stack_authority(Q, CR, J, I):
    request = SMALLINT_COLD_REQUEST
    TB = module("_page_stack_complete_actual_tool_authority", request["tool_authority_module"],
                {'bytes': 33024, 'sha256': 'fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422'})
    authority = TB.verify(read, request["tool_authority"])
    need(authority["candidate"] == Q["linker"] == request["linker"],
         "new linker actual whole four-process authority matches original65")
    expected_authority = {"path": request["output"] + "/COMPLETE_ACTUAL_LINKER_AUTHORITY.json", **pin(encode(authority))}
    need(CR["actual_linker_authority"] == expected_authority
         and read(expected_authority) == encode(authority),
         "complete actual53 linker authority freshly reconstructed without inherited qualification")
    original_builder = read(I["source82"]["tools/current_runtime/build.py"])
    original_inspector = read(I["source82"]["tools/stack_budget/inspect_stack.py"])
    derived_builder, relation = TB.builder_relation(read, request, original_builder, original_inspector)
    expected_relation = {"path": request["output"] + "/COMPLETE_EXECUTED_BUILDER_RELATION.json", **pin(encode(relation))}
    need(CR["executed_builder_relation"] == expected_relation
         and read(expected_relation) == encode(relation)
         and CR["executed_builder"] == request["derived_builder"]
         and CR["all_original_builder_algorithms_unchanged"] is True,
         "entire executed builder differs only in actual linker constant")
    need(J["inputs"][request["derived_builder"]["path"]] == pin(derived_builder)
         and J["inputs"][request["derived_inspector"]["path"]] == pin(original_inspector),
         "actual original65 inputs name the real derived builder and unchanged inspector")
    image = read(Q["native"])
    image_relation = TB.fresh_image_stack(read, request, image,
                                         J["stack"]["maximum_path_bytes"], J["stack"]["required_stack_bytes"])
    expected_image_relation = {"path": request["output"] + "/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json",
                               **pin(encode(image_relation))}
    need(CR["complete_current_image_startup_stack"] == expected_image_relation
         and read(expected_image_relation) == encode(image_relation)
         and CR["actual_reserved_usable_stack_bytes"] == image_relation["reserved_usable_bytes"]
         and CR["original_24MiB_test_unchanged"] is True
         and CR["old_object_equality_required"] is False
         and CR["old_native_equality_required"] is False
         and CR["prior_native_execution_qualification_inherited"] is False
         and CR["complete64_machine_replay_required"] is True,
         "whole fresh image startup matches the actual HIA linker; full64 decoding remains required")
    return {"schema": "r54.copy112-complex-compact8.machine-complete-tool-builder-image-authority.v1",
            "actual_linker_authority": expected_authority, "actual_builder_relation": expected_relation,
            "whole_image_relation": expected_image_relation, "whole_image": image_relation,
            "old_object_equality_required": False, "old_native_equality_required": False,
            "all_original_builder_algorithms_unchanged": True,
            "complete64_machine_replay_required": True,
            "original24MiB_resource_test_qualification": None, "native_executed": False}


def verify_copy112_complete_products(Q, CR, J, objects, link, image):
    request = SMALLINT_COLD_REQUEST
    TB = module("_logical_not_complete_current_header", request["tool_authority_module"],
                {'bytes': 33024, 'sha256': 'fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422'})
    product = parse(read(Q["product_readback"]))
    need(len(objects) == len(J["units"]) == len(product["units"]) == 64,
         "all64 new objects retain their current actual65 products")
    for obj, unit, row, process in zip(objects, J["units"], product["units"], J["processes"][:64]):
        need(unit["name"] == row["name"] == process["name"]
             and pin(obj) == row["object"]
             == {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]}
             == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]},
             "each newly decoded whole object is this actual compiler's complete stdout")
    need(product["link_payload"] == pin(link)
         == {"bytes": J["processes"][-1]["input_bytes"], "sha256": J["processes"][-1]["input_sha256"]}
         and product["native"] == Q["native"]
         and pin(image) == ident(Q["native"])
         == {"bytes": J["native_bytes"], "sha256": J["native_sha256"]},
         "whole64 current link payload and current executable, without an old byte-equality assumption")
    relation = TB.fresh_image_stack(read, request, image,
                                   J["stack"]["maximum_path_bytes"], J["stack"]["required_stack_bytes"])
    expected = {"path": request["output"] + "/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json",
                **pin(encode(relation))}
    need(CR["complete_current_image_startup_stack"] == expected
         and read(expected) == encode(relation)
         and relation["current_native"] == pin(image)
         and relation["whole_actual_HIA_header_executed"] is True
         and relation["complete64_machine_replay_required"] is True
         and CR["old_object_equality_required"] is False
         and CR["old_native_equality_required"] is False
         and CR["prior_native_execution_qualification_inherited"] is False,
         "complete current HIA header is freshly re-executed after all64 machine computations")
    return {"schema": "r54.copy112-complex-compact8.machine-complete-current-products-and-startup.v1",
            "actual_relation": expected, "complete_relation": relation,
            "current_source_index": Q["source_index"], "current_native": Q["native"],
            "whole_current64_decoder_completed": True,
            "all64_current_products_checked": True, "whole_current_link_checked": True,
            "old_object_equality_required": False, "old_native_equality_required": False,
            "native_executed": False, "previous_qualification_inherited": False,
            "full_SOURCE_admission": None, "original32_qualification": None,
            "full3043_qualification": None}


def verify_h_cold(Q, CR, J, I, M):
    need(CURRENT_NATIVE is not None and Q["native"] == CURRENT_NATIVE,
         "actual smallint original65 native must first bind this template")
    need(Q["source_index"] == SMALLINT_COLD_REQUEST["source_index"]
         and Q["expected_source_counts"] == SMALLINT_COLD_REQUEST["expected_source_counts"],
         "exact actual smallint source endpoint and complete population")
    need(CR["schema"] == "r54.copy112-complex-compact8.supervised-original65-build.v1"
         and CR["status"] == "PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"
         and CR["error"] is None, "successful current smallint original65 diagnostic record")
    need(CR["source_index"] == Q["source_index"] and CR["build"] == Q["build"]
         and CR["native"] == Q["native"] and CR["product_readback"] == Q["product_readback"]
         and CR["composition"] == Q["composition"] == SMALLINT_COLD_REQUEST["composition_index"],
         "current source, build, product, composition and native bindings")
    need(CR["native_execution"] is False and CR["torch_execution"] is False
         and CR["whole_machine_readback"] is False and CR["full_SOURCE_admission"] is None
         and CR["qualification"] is None, "cold build claims no prior native or numerical qualification")
    for key in ("all110_source_pins_verified", "all14_limits_unchanged", "all28_clients_bound",
                "all64_original_source_checks", "all65_children_completed", "all65_products_fully_read",
                "all3_source_changes_and107_unchanged_checked", "all8_compact_function_changes_replayed",
                "all7_copy112_after_bodies_unchanged", "all3_complex_after_bodies_unchanged",
                "original65_child_argv_cwd_env_runtime_observed", "new_native_identity_observed",
                "all28_client_members_byte_identical", "complete64_machine_replay_required"):
        need(CR[key] is True, "complete original smallint cold property: " + key)
    need(CR["source_binding"] == SMALLINT_COLD_REQUEST["source_binding"],
         "actual original65 report binds the complete reviewed source verifier")
    need(CR["changed_client_files"] == 0 and CR["unchanged_client_files"] == 28
         and CR["all64_imported_call_occurrences"] == 26562
         and CR["source_counts"] == Q["expected_source_counts"]
         and CR["previous_native_identity_inherited"] is False,
         "exact smallint cold population without prior native identity transfer")
    execution = Q["cold_execution"]
    controller = read(execution["controller"])
    need(pin(controller) == {'bytes': 13728, 'sha256': '9fd026cf338425b6dd54792b34ac0e43c5c55b319e7c084e51bf34caaa6d6e75'},
         "complete reviewed original65 cold controller")
    request_raw = read(Q["cold_request"])
    request = parse(request_raw)
    launch = tool_json(read(execution["launch"]))
    started = tool_json(read(execution["start"]))
    status = tool_json(read(execution["status"]))
    streams = tool_json(read(execution["streams"]))
    job = started["job"]
    job_id = job["id"]
    expected_launch = {
        "host": "ai395", "executable": "/usr/bin/python3",
        "args": ["-I", "-S", "-B", execution["controller"]["path"]],
        "cwd": str(Path(execution["controller"]["path"]).parent.parent), "env": {},
        "stdin": request_raw.decode(), "timeout_seconds": 600,
        "memory_max_bytes": 4294967296, "nice": 0,
        "idempotency_key": 'r54-copy112-complex-compact8-supervised-original65-v1'}
    need(launch == expected_launch, "entire exact H cold launch, limits and original request bytes")
    need(started["audit_recorded"] is True and started["reused"] is False
         and started["local_record_pending"] is False
         and type(execution["job_id"]) is str and job_id == execution["job_id"], "one actual original cold job, without restart")
    for key in ("host", "executable", "args", "cwd", "idempotency_key"):
        need(job[key] == launch[key], "H original job launch binding: " + key)
    need(job["env_keys"] == [] and job["execution_mode"] == "operator"
         and job["launch_error"] is None and job["launch_state"] == "launched"
         and started["launch"]["backend"] == "systemd" and started["launch"]["ok"] is True
         and job["unit"] == started["launch"]["unit"] == "hepta-runtime-job-" + job_id,
         "complete recorded H launch and durable unit identity")
    need(status["job_id"] == streams["job_id"] == job_id
         and status["state"] == "succeeded" and type(status["exit_code"]) is int and status["exit_code"] == 0
         and status["audit_recorded"] is True and streams["audit_recorded"] is True
         and status["timed_out"] is False and status["cancelled"] is False
         and status["automatic_retry"] is False and status["output_complete"] is True
         and status["output_durable"] is True and status["terminal_publication_confirmed"] is True,
         "authoritative complete actual H cold terminal")
    need(0 <= status["at_unix_ms"] - job["created_unix_ms"] <= 600000,
         "observed actual cold job completed within the unchanged 600-second limit")
    complete_streams = {}
    for name in ("stdout", "stderr"):
        stream = streams[name]
        raw = bytes.fromhex(stream["bytes_hex"])
        need(raw.decode() == stream["text"] and stream["offset"] == 0
             and stream["next_offset"] == stream["size"] == len(raw) and stream["eof"] is True,
             "complete exact archived cold stream: " + name)
        need(status["log_synced"][name] is True and status["log_truncated"][name] is False
             and status["log_errors"][name] is None
             and status["log_bytes"][name]["seen"] == status["log_bytes"][name]["stored"] == len(raw),
             "whole durable H log counters: " + name)
        complete_streams[name] = raw
    need(complete_streams["stderr"] == b"", "whole cold stderr empty")
    lines = [parse(line) for line in complete_streams["stdout"].splitlines()]
    need(len(lines) == 2, "whole original builder and cold-controller terminal lines")
    original_stdout, finish = lines
    need(original_stdout == {key: J[key] for key in
         ("status", "source_sha256", "functions", "units_planned", "native_sha256", "runtime_qualified")},
         "whole original builder stdout matches original build")
    need(finish == {"status": CR["status"], "report": Q["cold_report"], "native": Q["native"],
                    "error": None, "elapsed_seconds": CR["elapsed_seconds"]}
         and type(CR["elapsed_seconds"]) in (int, float) and 0 <= CR["elapsed_seconds"] <= 600,
         "whole cold-controller stdout binds exact actual report and native")
    need(request == SMALLINT_COLD_REQUEST and pin(request_raw) == SMALLINT_COLD_REQUEST_PIN,
         "whole frozen actual smallint supervised65 request retained without data substitution")
    need(request["schema"] == "r54.copy112-complex-compact8.complete110.supervised-original65-request.v1"
         and request["ready"] is True and request["controller"] == execution["controller"]
         and request["resource"] == {"timeout_seconds": 600, "memory_max_bytes": 4294967296}
         and request["source_index"] == Q["source_index"]
         and request["origin_index"] == I["original_index"]
         and request["complete_source_custody"] == I["composition"]
         and request["composition_index"] == Q["composition"]
         and request["limits"] == Q["limits"] == M.LIMITS
         and request["compiler"] == Q["compiler"] and request["linker"] == Q["linker"]
         and request["output"] == str(Path(Q["build"]["path"]).parent.parent),
         "entire original request bound to this physical110 and original toolchain")
    need(request["full_SOURCE_admission"] is None and request["qualification"] is None,
         "cold request is diagnostic only")
    product = parse(read(Q["product_readback"]))
    need(product["native"] == Q["native"] and product["all65_original_records"] == J["processes"]
         and product["children"] == CR["children"] and len(product["units"]) == 64
         and len(CR["children"]) == 65, "all original65 observed child and product records")
    cold = Path(Q["build"]["path"]).parent
    children = []
    for index, process in enumerate(J["processes"]):
        tool = str(cold / "toolchain" / ("stack-module-compiler" if index < 64 else "stack-linker-session"))
        expected_child = {"executable": tool, "argv": [tool], "cwd": str(cold), "env": {"PATH": ""}}
        need(CR["children"][index] == expected_child, "entire observed original child argv/cwd/env")
        need(process["started"] is True and type(process["exit_code"]) is int and process["exit_code"] == 0
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True
             and not process.get("timed_out", False) and process["stderr_bytes"] == 0,
             "all original65 complete successful process records")
        children.append(expected_child)
        if index < 64:
            row, unit = product["units"][index], J["units"][index]
            need(row["name"] == unit["name"] == process["name"]
                 and row["source"] == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]}
                 and row["object"] == {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]}
                 == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]}
                 and row["stderr"] == {"bytes": process["stderr_bytes"], "sha256": process["stderr_sha256"]},
                 "complete original65 product record pairing")
    need(product["link_payload"] == {"bytes": J["processes"][-1]["input_bytes"],
         "sha256": J["processes"][-1]["input_sha256"]}, "complete original link payload binding")
    adaptation = parse(read(request["controller_adaptation"]))
    original = read(request["original_controller"])
    need(pin(original) == {"bytes": 19396, "sha256": "fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"}
         and adaptation["before"] == pin(original) and adaptation["after"] == pin(controller)
         and adaptation["schema"] == "r54.page-stack.original65.whole-controller-inverse.v1"
         and len(adaptation["edits"]) == 81, "entire original supervised65 and eighty-one exact adaptations")
    transformed = original
    for edit in adaptation["edits"]:
        before, after = edit["before_utf8"].encode(), edit["after_utf8"].encode()
        need(transformed.count(before) == 1 and transformed.index(before) == edit["offset"]
             and pin(transformed) == edit["input"], "whole supervised65 adaptation input")
        transformed = transformed.replace(before, after, 1)
        need(pin(transformed) == edit["output"], "whole supervised65 adaptation output")
    need(transformed == controller, "complete supervised65 forward reconstruction")
    for edit in reversed(adaptation["edits"]):
        before, after = edit["before_utf8"].encode(), edit["after_utf8"].encode()
        at = edit["offset"]
        need(pin(transformed) == edit["output"] and transformed[at:at + len(after)] == after,
             "whole supervised65 inverse input")
        transformed = transformed[:at] + before + transformed[at + len(after):]
        need(pin(transformed) == edit["input"], "whole supervised65 inverse output")
    need(transformed == original, "every original supervised65 controller byte recovered")
    for preserved in adaptation["preserved_blocks"]:
        block = preserved["whole_utf8"].encode()
        need(original.count(block) == controller.count(block) == 1 and pin(block) == preserved["identity"],
             "whole original read/audit/build/product algorithm retained")
    need(len(adaptation["preserved_blocks"]) == 3, "all three complete supervised65 computational blocks")
    SB = module("_smallint_complete_source_binding", request["source_binding"],
                {'bytes': 86883, 'sha256': '0748b6f048a857e0ce59b9e9187545751256aa63d9e83adcf505ec65da3afa1a'})
    prepared = SB.verify(read, request)
    need(prepared["index"] == I and prepared["origin"] == parse(read(request["origin_index"]))
         and parse(read(request["composition_index"])) == parse(read(Q["composition"])),
         "all current sixteen fields and complete source preparation freshly recomputed")
    current_source_root = Path(I["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent
    def source_bind(path, expected):
        name = "tools/current_runtime/source/" + Path(path).relative_to(current_source_root).as_posix()
        raw = prepared["groups"]["source82"][name]
        need(pin(raw)["sha256"] == expected, "complete current manifest body binding")
        return raw
    checked_runtime, checked_units, checked_summary = M.check_sources(prepared["manifest"], current_source_root, source_bind)
    need(all(J[key] == value for key, value in checked_summary.items()), "whole supervised build source and ABI summary")
    need(prepared["source_relation"]["current_summary"] == checked_summary
         and len(checked_units) == 64, "whole4470 and all64 source relation rechecked")
    source_root = Path(request["output"])
    expected_relation = {"path": str(source_root / "COMPLETE110_SOURCE_RELATION.json"), **pin(encode(prepared["source_relation"]))}
    expected_preparation = {"path": str(source_root / "COMPLETE_ACTUAL_SOURCE_PREPARATION.json"), **pin(encode(prepared["actual_preparation"]))}
    need(CR["complete_source_relation"] == expected_relation
         and read(expected_relation) == encode(prepared["source_relation"]),
         "every current source relation byte freshly reconstructed")
    need(CR["actual_source_preparation"] == expected_preparation
         and read(expected_preparation) == encode(prepared["actual_preparation"]),
         "every complete original preparation byte freshly reconstructed")
    input_binding = dict(schema="r54.copy112-complex-compact8.supervised65.complete-input-binding.v1",
         source_index=request["source_index"], origin_index=request["origin_index"],
         member_path_map=request["member_path_map"], composition_index=request["composition_index"],
         source_relation=expected_relation, actual_source_preparation=expected_preparation,
         whole_input_rows=prepared["watched_inputs"], ordered_readback=prepared["ordered_readback"],
         source_only=True, full_SOURCE_admission=None, qualification=None)
    input_binding_raw = encode(input_binding)
    need(CR["complete_input_binding"] == {"path": str(source_root / "COMPLETE110_SOURCE_READBACK.json"), **pin(input_binding_raw)}
         and read(CR["complete_input_binding"]) == input_binding_raw,
         "all886 whole inputs and5522 ordered binding reads equal original65 actual bytes")
    need(len(prepared["watched_inputs"]) == 886 and len(prepared["ordered_readback"]) == 5522,
         "complete current source binding input population")
    numeric_preparation = {"path": str(source_root / "COMPLETE_NUMERIC_PARENT_PREPARATION.json"),
                           **pin(encode(prepared["numeric_parent_actual_preparation"]))}
    need(CR["complete_numeric_parent_actual_preparation"] == numeric_preparation
         and read(numeric_preparation) == encode(prepared["numeric_parent_actual_preparation"]),
         "entire original numeric actual preparation remains independently present")
    unified_preparation = {"path": str(source_root / "COMPLETE_UNIFIED_PARENT_PREPARATION.json"),
                           **pin(encode(prepared["unified_parent_actual_preparation"]))}
    need(CR["complete_unified_parent_actual_preparation"] == unified_preparation
         and read(unified_preparation) == encode(prepared["unified_parent_actual_preparation"]),
         "entire actual unified parent preparation remains independently present")
    logical_preparation = {"path": str(source_root / "COMPLETE_LOGICAL_NOT_PARENT_PREPARATION.json"),
                           **pin(encode(prepared["logical_not_parent_actual_preparation"]))}
    need(CR["complete_logical_not_parent_actual_preparation"] == logical_preparation
         and read(logical_preparation) == encode(prepared["logical_not_parent_actual_preparation"]),
         "entire real logical_not parent preparation remains independently present")
    copy_preparation = {"path": str(source_root / "COMPLETE_COPY112_PARENT_PREPARATION.json"),
                        **pin(encode(prepared["copy112_parent_actual_preparation"]))}
    need(CR["complete_copy112_parent_actual_preparation"] == copy_preparation
         and read(copy_preparation) == encode(prepared["copy112_parent_actual_preparation"]),
         "entire real copy112 parent source preparation remains independently present")
    complex_preparation = {"path": str(source_root / "COMPLETE_COMPLEX_PARENT_PREPARATION.json"),
                           **pin(encode(prepared["complex_parent_actual_preparation"]))}
    need(CR["complete_complex_parent_actual_preparation"] == complex_preparation
         and read(complex_preparation) == encode(prepared["complex_parent_actual_preparation"]),
         "entire real complex parent source preparation remains independently present")
    compact_relation = prepared["source_relation"]
    need(compact_relation["current_summary"] == checked_summary
         and compact_relation["all107_unchanged"] is True
         and compact_relation["all28_client_bytes_identical"] is True
         and compact_relation["all_seven_copy_bodies_retained"] is True
         and compact_relation["all_three_complex_bodies_retained"] is True
         and compact_relation["changed_source_files"] == 3
         and compact_relation["changed_functions"] == 8
         and len(compact_relation["complete110_relations"]) == 110
         and compact_relation["prior_object_equality_required"] is False
         and compact_relation["prior_native_qualification_inherited"] is False,
         "entire eight compact body inverses with all seven copy and three complex bodies unchanged")
    complex_relation = compact_relation["parent_source_relation"]
    need(complex_relation["current_summary"] == compact_relation["compact8_source_relation"]["original_summary"]
         and complex_relation["all107_unchanged"] is True
         and complex_relation["all28_client_bytes_identical"] is True
         and complex_relation["all_seven_copy_bodies_retained"] is True
         and complex_relation["changed_source_files"] == 3
         and complex_relation["changed_functions"] == 3
         and len(complex_relation["complete110_relations"]) == 110
         and complex_relation["prior_object_equality_required"] is False
         and complex_relation["prior_native_qualification_inherited"] is False,
         "entire three complex body inverses retain seven original copy fixes and independent parent counts")
    copy_relation = complex_relation["parent_source_relation"]
    need(copy_relation["current_summary"] == complex_relation["complex_logical_not_source_relation"]["original_summary"]
         and copy_relation["all104_unchanged"] is True
         and copy_relation["all28_client_bytes_identical"] is True
         and copy_relation["both_logical_not_bodies_retained"] is True
         and copy_relation["changed_source_files"] == 6
         and copy_relation["changed_functions"] == 7
         and len(copy_relation["complete110_relations"]) == 110
         and copy_relation["prior_object_equality_required"] is False
         and copy_relation["prior_native_qualification_inherited"] is False,
         "all seven complete copy function inverses and both logical_not bodies; no inherited native")
    logical_relation = copy_relation["parent_source_relation"]
    need(logical_relation["current_summary"] == copy_relation["copy112_source_relation"]["original_summary"]
         and logical_relation["all107_unchanged"] is True
         and logical_relation["all28_client_bytes_identical"] is True
         and logical_relation["changed_source_files"] == 3
         and logical_relation["changed_functions"] == 2
         and len(logical_relation["complete110_relations"]) == 110
         and logical_relation["prior_object_equality_required"] is False
         and logical_relation["prior_native_qualification_inherited"] is False,
         "entire new logical_not source relation and no prior object or native admission")
    unified_relation = logical_relation["parent_source_relation"]
    need(unified_relation["all82_physical_inputs_byte_identical"] is True
         and unified_relation["all14_canonical_clients_byte_identical"] is True
         and unified_relation["other13_matching_clients_byte_identical"] is True
         and unified_relation["new_matching_client_bytes"] == 199374
         and unified_relation["numeric_parent_source_relation"]["current_summary"]
             == logical_relation["logical_not_source_relation"]["original_summary"]
         and len(unified_relation["complete110_relations"]) == 110,
         "entire original numeric source and explicit one-file unified client relation")
    source_inverse = {"complete_source_relation": expected_relation, "source_binding": request["source_binding"],
         "actual_source_preparation": expected_preparation, "complete_input_binding": CR["complete_input_binding"],
         "all110_current_and_parent_bytes_checked": True, "all4470_functions_and64_units_recomputed": True,
         "original_classifier_and_copy_phase64_complete_edits_recomputed": True, "all6_changed_and104_unchanged_files_checked": True,
         "all2_changed_and26_unchanged_clients_checked": True, "all114_original_preparation_inputs_rechecked": True,
         "all342_original_preparation_reads_checked": True, "all120_original_derived_outputs_rechecked": True,
         "whole_source_relation_bytes_equal": True, "whole_source_preparation_bytes_equal": True,
         "whole_ordered_source_binding_bytes_equal": True, "prior_native_or_SOURCE_qualification_inherited": False}
    source_inverse["complete_unified110_relation"] = {
        "numeric_parent_actual_preparation": numeric_preparation,
        "all115_unified_preparation_inputs_rechecked": True,
        "all345_unified_preparation_reads_rechecked": True,
        "all120_unified_derived_outputs_rechecked": True,
        "all110_current_and_parent_bytes_checked": True,
        "one_matching_client_changed_and109_unchanged": True,
        "prior_SOURCE_or_native_qualification_inherited": False}
    source_inverse["historical_population_fields_describe_numeric_parent"] = True
    source_inverse["complete_logical_not110_relation"] = {
        "unified_parent_actual_preparation": unified_preparation,
        "all115_actual_preparation_inputs_rechecked": True,
        "all345_actual_preparation_reads_rechecked": True,
        "all121_current_derived_outputs_rechecked": True,
        "all110_current_and_parent_bytes_checked": True,
        "three_HIA_files_changed_and107_unchanged": True,
        "two_complete_function_edits_replayed": True,
        "all28_clients_unchanged": True,
        "prior_SOURCE_or_native_qualification_inherited": False}
    source_inverse["complete_copy112110_relation"] = {
        "logical_not_parent_actual_preparation": logical_preparation,
        "all115_actual_preparation_inputs_rechecked": True,
        "all345_actual_preparation_reads_rechecked": True,
        "all121_current_derived_outputs_rechecked": True,
        "all110_current_and_parent_bytes_checked": True,
        "six_HIA_files_changed_and104_unchanged": True,
        "seven_complete_function_edits_replayed": True,
        "both_logical_not_function_bodies_unchanged": True,
        "all28_clients_unchanged": True,
        "prior_SOURCE_or_native_qualification_inherited": False}
    source_inverse["complete_complex110_relation"] = {
        "copy112_parent_actual_preparation": copy_preparation,
        "all115_actual_preparation_inputs_rechecked": True,
        "all345_actual_preparation_reads_rechecked": True,
        "all121_current_derived_outputs_rechecked": True,
        "all110_current_and_parent_bytes_checked": True,
        "three_HIA_files_changed_and107_unchanged": True,
        "three_complete_function_edits_replayed": True,
        "all_seven_copy_bodies_retained": True,
        "all28_clients_unchanged": True,
        "prior_SOURCE_or_native_qualification_inherited": False}
    source_inverse["complete_compact8_110_relation"] = {
        "complex_parent_actual_preparation": complex_preparation,
        "all115_actual_preparation_inputs_rechecked": True,
        "all345_actual_preparation_reads_rechecked": True,
        "all121_current_derived_outputs_rechecked": True,
        "all110_current_and_parent_bytes_checked": True,
        "three_HIA_files_changed_and107_unchanged": True,
        "eight_complete_function_edits_replayed": True,
        "all_seven_copy_bodies_retained": True,
        "all_three_complex_bodies_retained": True,
        "all28_clients_unchanged": True,
        "prior_SOURCE_or_native_qualification_inherited": False}
    page_stack_authority = verify_page_stack_authority(Q, CR, J, I)
    del prepared, checked_runtime, checked_units, input_binding, input_binding_raw
    for row in CR["watched_inputs"].values():
        read(row)
    return {"status": "PASS_ACTUAL_H_ORIGINAL65_COMPLETE_RECORDS_AND_SOURCE110_INVERSE",
            "job_id": job_id, "actual_exit_code": 0, "elapsed_seconds": CR["elapsed_seconds"],
            "controller": execution["controller"], "launch": execution["launch"],
            "complete_stdout": pin(complete_streams["stdout"]), "complete_stderr": pin(complete_streams["stderr"]),
            "all_original65_process_records_present": True,
            "original65_child_argv_cwd_env_basis": "actual_cold_controller_subprocess_audit_and_pinned_builder_source",
            "original65_child_argv_cwd_env_runtime_observed": True,
            "all110_current_inputs_bound": True, "all110_parent_and_current_bytes_read": True,
            "page_stack_authority": page_stack_authority,
            "changed_files": 3, "unchanged_files": 107, "changed_client_files": 0,
            "unchanged_client_files": 28, "full_source_inverse": source_inverse,
            "current_endpoint": {key: request[key] for key in ("source_index", "origin_index", "member_path_map", "composition_index")},
            "previous_native_identity_inherited": False,
            "resource_profile": {"kind": "H_DURABLE_ORIGINAL65_REQUEST_AND_TERMINAL",
                "requested_memory_max_bytes": 4294967296, "requested_wall_limit_seconds": 600,
                "actual_cold_elapsed_seconds": CR["elapsed_seconds"],
                "actual_job_elapsed_ms": status["at_unix_ms"] - job["created_unix_ms"],
                "child_getrlimit_observed": False, "cgroup_limit_runtime_observed": False,
                "cgroup_qualification": None},
            "full_SOURCE_admission": None, "numerical_qualification": None}

need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
     and not sys.flags.optimize, "isolated interpreter with assertions enabled")
request_raw = sys.stdin.buffer.read()
Q = parse(request_raw)
need(Q.get("ready") is True and CURRENT_NATIVE is not None and Q.get("native") == CURRENT_NATIVE,
     "genuine smallint original65 must first bind this machine request")
need(Q["execution"]["environment"] == {"LC_ALL": "C", "PATH": ""}
     and Q["execution"]["wall_limit_seconds"] == 600, "fixed bounded reader profile")
resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
resource.setrlimit(resource.RLIMIT_CPU, (600, 600))
os.environ.clear()
os.environ.update(Q["execution"]["environment"])
OUT = Path(Q["output"])
need(OUT.is_absolute() and not any(p.is_symlink() for p in (OUT, *OUT.parents)),
     "ordinary output path")
OUT.mkdir(parents=True, exist_ok=False)
put("REQUEST.raw.json", request_raw)
put("CONTROLLER.py", sys.orig_argv[-1].encode())
sys.addaudithook(audit)
started = time.monotonic()
cpu = time.process_time()
R = {"schema": "r54.copy112-complex-compact8.h-original65-all64-diagnostic-machine-readback.v1",
     "status": "STARTED", "units_decoded": 0, "compiler_executed": False,
     "linker_executed": False, "native_executed": False, "torch_executed": False,
     "full_SOURCE_admission": None, "numerical_qualification": None}
try:
    need(Q["schema"] == "r54.copy112-complex-compact8.h-original65-all64-diagnostic-machine-request.v1",
         "explicit integrated diagnostic machine scope")
    need(read(Q["readback_controller"]) == sys.orig_argv[-1].encode(), "actual executed reader source pinned")
    R["controller_adaptation"] = verify_controller_adaptation(Q)
    put("CONTROLLER_ADAPTATION_RECHECK.json", encode(R["controller_adaptation"]))
    I = parse(read(Q["source_index"]))
    expected_counts = Q["expected_source_counts"]
    need(set(expected_counts) == {"functions", "blocks", "instructions", "external_calls", "unit_count"}
         and all(type(value) is int and value > 0 for value in expected_counts.values())
         and expected_counts["unit_count"] == 64, "explicit whole expected source population")
    for key, value in expected_counts.items():
        if key in I:
            need(I[key] == value, "source index count agrees with explicit request: " + key)
        if "counts" in I and key in I["counts"]:
            need(I["counts"][key] == value, "nested source count agrees with explicit request: " + key)
    groups = {}
    for group, count in (("source82", 82), ("client14", 14), ("canonical_client14", 14)):
        need(len(I[group]) == count, "complete physical source/client population")
        groups[group] = {name: read(row) for name, row in I[group].items()}
        root = Path(next(iter(I[group].values()))["path"])
        first = next(iter(I[group]))
        for part in Path(first).parts:
            root = root.parent
        found = set()
        for path in root.rglob("*"):
            need(not path.is_symlink(), "no symlink in source/client tree")
            if path.is_file():
                need(stat.S_ISREG(path.lstat().st_mode), "ordinary physical member")
                found.add(path.relative_to(root).as_posix())
        need(found == set(I[group]), "exact source/client tree membership")
    need(sum(map(len, groups.values())) == 110, "all110 complete physical input files")
    M = module("_channels_original_builder", I["source82"]["tools/current_runtime/build.py"],
               {"bytes": 18797, "sha256": "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"})
    inspector_row = I["source82"]["tools/stack_budget/inspect_stack.py"]
    inspector = module("_channels_original_stack_inspector", inspector_row,
                       {"bytes": 4962, "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"})
    need(M.LIMITS == Q["limits"] and len(M.LIMITS) == 14, "all14 unchanged original limits")
    for key in ("limits", "original_limits", "all14limits"):
        if key in I:
            need(I[key] == M.LIMITS, "source index retains original limits: " + key)
    observed = {"address_space_limit_bytes": list(resource.getrlimit(resource.RLIMIT_AS)),
                "cwd": os.getcwd(), "environment": dict(os.environ), "pid": os.getpid(),
                "process_group": os.getpgrp(), "isolated": sys.flags.isolated,
                "no_site": sys.flags.no_site, "dont_write_bytecode": sys.flags.dont_write_bytecode,
                "assertions_enabled": not sys.flags.optimize}
    need(observed["address_space_limit_bytes"] == [4294967296, 4294967296]
         and observed["cwd"] == Q["execution"]["cwd"]
         and observed["environment"] == Q["execution"]["environment"],
         "readback process directly observes the exact POSIX AS/cwd/environment profile")
    R["observed_execution"] = observed
    need(Q["execution"]["wall_limit_seconds"] == 600, "readback 600-second external timeout contract")
    CR = parse(read(Q["cold_report"]))
    J = parse(read(Q["build"]))
    need(J["status"] == "PASS_NATIVE_BUILD_ONLY" and J["all_inputs_unchanged"] is True
         and J["objects_reused"] is False and type(J["link_exit"]) is int and J["link_exit"] == 0,
         "completed original fresh build")
    need(J["limits"] == M.LIMITS and J["units_planned"] == 64
         and len(J["units"]) == 64 and len(J["processes"]) == 65,
         "complete original65 population")
    for path, value in J["inputs"].items():
        read({"path": path, **value})
    actual = verify_h_cold(Q, CR, J, I, M)
    put("ORIGINAL_COLD_H_RECORD_RECHECK.json", encode(actual))
    source_root = Path(I["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent
    physical = {row["path"]: row for row in I["source82"].values()}

    def bind(path, expected=None):
        need(str(path) in physical, "source validator reads only indexed physical members")
        row = physical[str(path)]
        if expected is not None:
            need(row["sha256"] == expected, "manifest source identity")
        return read(row)

    manifest_raw = groups["source82"]["tools/current_runtime/source/manifest.json"]
    manifest = parse(manifest_raw)
    runtime, checked_units, source_summary = M.check_sources(manifest, source_root, bind)
    need(all(J[key] == value for key, value in source_summary.items()),
         "complete source/runtime/ABI/module-DAG checks match original build")
    need(all(source_summary[key] == expected_counts[key] for key in ("functions", "blocks", "instructions")),
         "complete core counts match exact expected source population")
    C = Path(Q["build"]["path"]).parent
    need(read({"path": str(C / "manifest.json"), **pin(manifest_raw)}) == manifest_raw,
         "cold manifest has all original bytes")
    need(read({"path": str(C / "runtime.hepta"), **pin(runtime)}) == runtime,
         "cold aggregate runtime has all original bytes")
    views, units, objects = [], [], []
    imported_calls = 0
    whole_counts = {"functions": 0, "blocks": 0, "instructions": 0}
    for number, ((entry, source, parsed), row, process) in enumerate(
            zip(checked_units, J["units"], J["processes"][:64])):
        name = entry["name"]
        need(row["name"] == process["name"] == name, "complete unit ordering")
        tool = str(C / "toolchain/stack-module-compiler")
        launch_contract = {"argv": [tool], "executable": tool, "cwd": str(C), "env": {"PATH": ""},
                           "basis": "pinned_original_builder_source", "runtime_observed": False}
        need(process["started"] is True and type(process["exit_code"]) is int
             and process["exit_code"] == 0 and process["stdout_EOF"] is True
             and process["stderr_EOF"] is True and not process.get("timed_out", False),
             "complete actual compiler terminal state")
        need(pin(source) == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]}
             and row["source_sha256"] == pin(source)["sha256"], "whole original source input")
        need(all(parsed[key] == row[key] for key in whole_counts), "original unit source counts")
        for key in whole_counts:
            whole_counts[key] += parsed[key]
        imports = set(parsed["imports"])
        unit_imported_calls = sum(target.decode() in imports for target in M.CALL.findall(source))
        imported_calls += unit_imported_calls
        original_row = I["source82"]["tools/current_runtime/source/units/" + name + ".hepta"]
        source_row = {"path": str(C / (name + ".hepta")), **pin(source)}
        need(read(source_row) == source, "whole cold source snapshot")
        object_row = {"path": str(C / (name + ".o")), "bytes": row["object_bytes"],
                      "sha256": row["object_sha256"]}
        obj = read(object_row)
        need(pin(obj) == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]}
             and len(obj) <= M.LIMITS["object_bytes"], "whole compiler object stdout")
        need(obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", obj, 16) == (1, 62),
             "original x86-64 relocatable object")
        error_row = {"path": str(C / (name + ".stderr")), "bytes": process["stderr_bytes"],
                     "sha256": process["stderr_sha256"]}
        need(read(error_row) == b"", "complete empty compiler stderr")
        view = inspector.inspect(source, obj)
        need(view["source_sha256"] == original_row["sha256"]
             and view["object_sha256"] == object_row["sha256"], "complete decoded source/object pairing")
        views.append(view)
        objects.append(obj)
        units.append({"name": name, "original_source": original_row, "cold_source": source_row,
                      "object": object_row, "stderr": error_row, "counts": {k: parsed[k] for k in whole_counts},
                      "imported_call_occurrences": unit_imported_calls, "decoded": view,
                      "pinned_builder_launch_contract": launch_contract})
        R["units_decoded"] = len(units)
    need(imported_calls == expected_counts["external_calls"], "independent all64 imported-call census")
    budget = inspector.longest(views)
    stack = {key: value for key, value in budget.items() if key != "per_function_path_bytes"}
    need(stack == J["stack"] and stack["maximum_path_bytes"] <= M.LIMITS["stack_path_bytes"]
         and stack["required_stack_bytes"] <= M.LIMITS["stack_bytes"],
         "all64 independent complete machine stack longest path")
    link = b"HIACGS01" + struct.pack("<3Q", 64, 4, 0) + b"step"
    link += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    lp = J["processes"][-1]
    lt = str(C / "toolchain/stack-linker-session")
    linker_launch_contract = {"argv": [lt], "executable": lt, "cwd": str(C), "env": {"PATH": ""},
                              "basis": "pinned_original_builder_source", "runtime_observed": False}
    need(lp["name"] == "link" and type(lp["exit_code"]) is int and lp["exit_code"] == 0
         and lp["started"] is True and lp["stdout_EOF"] is True and lp["stderr_EOF"] is True
         and not lp.get("timed_out", False), "complete original linker terminal state")
    need(pin(link) == {"bytes": lp["input_bytes"], "sha256": lp["input_sha256"]}
         and len(link) <= M.LIMITS["link_bytes"], "all64 linker payload reconstructed")
    need(read({"path": str(C / "link.request.bin"), **pin(link)}) == link, "every original linker input byte")
    image = read(Q["native"])
    need(pin(image) == {"bytes": lp["stdout_bytes"], "sha256": lp["stdout_sha256"]}
         == {"bytes": J["native_bytes"], "sha256": J["native_sha256"]}, "complete image and stdout identity")
    need(image[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", image, 16) == (2, 62)
         and len(image) <= M.LIMITS["image_bytes"], "original executable ELF and 16-MiB bound")
    need(read({"path": str(C / "link.stderr"), "bytes": lp["stderr_bytes"],
               "sha256": lp["stderr_sha256"]}) == b"", "whole original linker stderr")
    for name, row in (("stack-module-compiler", Q["compiler"]), ("stack-linker-session", Q["linker"])):
        tool = read(row)
        need(read({"path": str(C / "toolchain" / name), **pin(tool)}) == tool,
             "unchanged original tool snapshot")
    proof = {"schema": "r54.copy112-complex-compact8.h-original65-complete64-decoded-machine-stack.v1",
             "source_index": Q["source_index"], "native": Q["native"],
             "original_build": Q["build"], "original_inspector": inspector_row,
             "original_limits": M.LIMITS, "units": units, "complete_stack": budget,
             "original_processes": J["processes"], "complete_link_payload": pin(link),
             "pinned_builder_linker_launch_contract": linker_launch_contract,
             "original65_child_argv_cwd_env_runtime_observed": True,
             "cold_resource_profile": actual["resource_profile"],
             "page_stack_authority": actual["page_stack_authority"],
             "all64_call_matrices_recomputed": True, "all64_machine_frames_decoded": True,
             "full_SOURCE_admission": None, "native_executed": False}
    proof["copy112_fresh65_product_relation"] = verify_copy112_complete_products(
        Q, CR, J, objects, link, image)
    raw = encode(proof)
    packed = zlib.compress(raw, 9)
    need(zlib.decompress(packed) == raw, "complete proof compression is lossless")
    proof_pin = {"compressed": put("COMPLETE64_MACHINE_STACK_PROOF.json.zlib", packed), "decoded": pin(raw)}
    R.update(status="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY", source_index=Q["source_index"], native=Q["native"], original65=Q["build"],
             expected_source_counts=expected_counts,
             source_summary=source_summary, whole_machine_counts=whole_counts, imported_call_occurrences=imported_calls,
             stack=stack, original_limits=M.LIMITS, original_cold_authority=actual,
             complete_machine_proof=proof_pin, all110_files_fully_read=True, all65_products_fully_read=True,
             all64_call_matrices_recomputed=True, all64_machine_frames_decoded=True,
             whole_stack_longest_path_recomputed=True, image_headroom_bytes=M.LIMITS["image_bytes"] - len(image),
             original_source_semantic_admission_inherited=False, all14_limits_unchanged=True,
             copy112_fresh65_product_relation=proof["copy112_fresh65_product_relation"],
             original65_process_records_fully_verified=True,
             original65_child_argv_cwd_env_basis="actual_cold_controller_subprocess_audit_and_pinned_builder_source",
             original65_child_argv_cwd_env_runtime_observed=True,
             cgroup_qualification=None)
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_MACHINE_READBACK", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc())
try:
    for row in list(WATCH.values()):
        read(row)
    R["all_inputs_unchanged"] = True
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_MACHINE_READBACK", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc(), all_inputs_unchanged=False)
R.update(elapsed_seconds=time.monotonic() - started, cpu_seconds=time.process_time() - cpu, watched_inputs=WATCH)
report = put("REPORT.json", encode(R))
handoff = put("HANDOFF.json", encode({"status": R["status"], "report": report, "native": Q["native"],
              "source_index": Q["source_index"], "complete_machine_proof": R.get("complete_machine_proof"),
              "full_SOURCE_admission": None, "numerical_qualification": None}))
print(json.dumps({"status": R["status"], "report": report, "handoff": handoff,
                  "units_decoded": R["units_decoded"], "stack": R.get("stack"), "error": R.get("error")}, sort_keys=True))
raise SystemExit(0 if R["status"] == "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY" else 1)
