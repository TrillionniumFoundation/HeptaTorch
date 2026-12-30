"""Read fresh logical_not110 source/object bytes and decode every original64 machine frame.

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


CURRENT_NATIVE = {'bytes': 16773120, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-actual-v1/cold/heptatorch', 'sha256': '58adc45296b425a4895d26431acb0c192ba417ab30a70fa1cbb25a7ee3a1d9d4'}
SMALLINT_COLD_REQUEST = parse('{"builder":{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"builder_inverse":{"bytes":40526,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/BUILDER_WHOLE_INVERSE.json","sha256":"fe0ce6e3b20fcf850897e63a8d759cefde5d815297717132e75789648f2f57da"},"candidate":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/candidate","compiler":{"bytes":729088,"path":"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-module-compiler","sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"complete_source_custody":{"bytes":161284,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/COMPLETE110_SOURCE_RELATION.json","sha256":"f5b8a08ae6550866602f1b058ceb7c8447be5a12809a4b405ba5d2ee53938304"},"composition_index":{"bytes":20712,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/COMPOSITION_INDEX.json","sha256":"24a361eacadd00926c83c66427aed82b36230912d184d9f573ca34e662f409fa"},"composition_inverse":{"bytes":46761,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/COMPOSITION_WHOLE_INVERSE.json","sha256":"ed407183e03224b79c3f0e5b56879b374007cf76a98d88c425198fa3b3a2cbcf"},"controller":{"bytes":13037,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/SUPERVISED_ORIGINAL65.py","sha256":"972214f4b83fc386016fdab20e07cc3b3c58fcbcd28ea6c79ae963f22ac32571"},"controller_adaptation":{"bytes":55368,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/COMPLETE_CONTROLLER_INVERSE.json","sha256":"a0acd34f97416d9f2e02ed9b56ae20315ace669c21a4de74ba820c0883c0d288"},"derived_builder":{"bytes":18797,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/tools/current_runtime/build.py","sha256":"1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717"},"derived_inspector":{"bytes":4962,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/tools/stack_budget/inspect_stack.py","sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"expected_source_counts":{"blocks":44363,"external_calls":26479,"functions":4470,"instructions":211338,"unit_count":64},"full_SOURCE_admission":null,"header_candidate_source":{"bytes":309879,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/CANDIDATE_SOURCE.hepta","sha256":"0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"},"header_model":{"bytes":24974,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/CHECK_COMPLETE_ORIGINAL_HEADER.py","sha256":"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"},"header_parent_source":{"bytes":307129,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/PARENT_SOURCE.hepta","sha256":"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"},"header_source_derivation":{"bytes":7824,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/page_stack_source.py","sha256":"d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"linker":{"bytes":450560,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-build-actual-v1/candidate-linker","sha256":"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"},"materializer":{"bytes":48140,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/MATERIALIZE_LOGICAL_NOT_SOURCE110.py","sha256":"0c1564f086d7ae6e52bd27eb606884459e4a03715d735944f093421c7b793b23"},"materializer_packet":{"bytes":228366,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/LOGICAL_NOT_MATERIALIZER_PACKET.json","sha256":"6a960b3f160023e6a09a2e14e1714afecb0be798426b9a845abad800eac7b173"},"member_path_map":{"bytes":91018,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/MEMBER_PATH_MAP.json","sha256":"ed3a890b180ccb69c707498372d9982a890e239b27bc41d489c80072ee444842"},"origin_index":{"bytes":41275,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/ORIGIN_SOURCE_INDEX.json","sha256":"cc960070affbc42875d65d3751eb0b2ddfd9183e4fcf36d765b412aa05a8d044"},"original_controller":{"bytes":19396,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/ORIGINAL_PAGE_CURSOR_SUPERVISED65.py","sha256":"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"},"output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-actual-v1","qualification":null,"ready":true,"resource":{"memory_max_bytes":4294967296,"timeout_seconds":600},"schema":"r54.logical-not.complete110.supervised-original65-request.v1","source_binding":{"bytes":35063,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/LOGICAL_NOT_SOURCE_BINDING.py","sha256":"ee2892a425d33cfb103c41863b760c895d7157d74b0fd5c6b5a48ae9cba12fee"},"source_index":{"bytes":41254,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/SOURCE_INDEX.json","sha256":"f7ecf1f932293354c7e696b9d2376f19e3755b8dac9ef84bd9dd467f8c79540e"},"source_preparation_handoff":{"bytes":1028,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/HANDOFF.json","sha256":"b8d4a7e7d504626a233de1770c2c0b33cc9b8ce9e51e5767c459ddb478201884"},"source_preparation_report":{"bytes":452678,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/REPORT.json","sha256":"473f087203b867da2227223e559cabf98de6ec1b323331546c16a91691872425"},"tool_authority":{"custody":{"bytes":22644,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-build-actual-v1/custody.json","sha256":"72baff0a38d994f38a97df4d4f717a0c9fa9bc78717ec587fcc66575c623ce72"},"h_start":{"bytes":1631,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/H_LINKER_START.raw.json","sha256":"5daa3aa2d16c06561c47660a06e8616b9967c4d8bc27cd33511e82a4f763050f"},"h_status":{"bytes":730,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/H_LINKER_STATUS.raw.json","sha256":"a93060d14c3e181c66b9b751a73bbc6aebcd3678a94f088fe20958eecb207ff8"},"h_streams":{"bytes":2315,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/H_LINKER_STREAMS.raw.json","sha256":"c171ae6d25a50c979d92fa9785b755615b7173c5604b3381554af48f40ffc95d"},"launch":{"bytes":927,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1/BUILD_LAUNCH.ready.json","sha256":"da00f9c7402ac4a84c478034dbaa8057295404c8e49c176f7172618db50233ad"},"ready":true,"report":{"bytes":15588,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-build-actual-v1/build.json","sha256":"8bd7445d586de7679a6c287b4ccb54a073ab9bde23fb6382f9cdb93313cc57b6"}},"tool_authority_module":{"bytes":33024,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-controls-v1/TOOL_AUTHORITY.py","sha256":"fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422"}}')
SMALLINT_COLD_REQUEST_PIN = {'bytes': 9663, 'sha256': '1880a5e289a622ac6f4d7c1a4801e9c756842a98c2c23ff083b75b3f8f559a9b'}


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
    return {"schema": "r54.logical-not.machine-complete-tool-builder-image-authority.v1",
            "actual_linker_authority": expected_authority, "actual_builder_relation": expected_relation,
            "whole_image_relation": expected_image_relation, "whole_image": image_relation,
            "old_object_equality_required": False, "old_native_equality_required": False,
            "all_original_builder_algorithms_unchanged": True,
            "complete64_machine_replay_required": True,
            "original24MiB_resource_test_qualification": None, "native_executed": False}


def verify_logical_not_complete_products(Q, CR, J, objects, link, image):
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
    return {"schema": "r54.logical-not.machine-complete-current-products-and-startup.v1",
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
    need(CR["schema"] == "r54.logical-not.supervised-original65-build.v1"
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
                "all3_source_changes_and107_unchanged_checked", "all2_logical_not_function_changes_replayed",
                "original65_child_argv_cwd_env_runtime_observed", "new_native_identity_observed",
                "all28_client_members_byte_identical", "complete64_machine_replay_required"):
        need(CR[key] is True, "complete original smallint cold property: " + key)
    need(CR["source_binding"] == SMALLINT_COLD_REQUEST["source_binding"],
         "actual original65 report binds the complete reviewed source verifier")
    need(CR["changed_client_files"] == 0 and CR["unchanged_client_files"] == 28
         and CR["all64_imported_call_occurrences"] == 26479
         and CR["source_counts"] == Q["expected_source_counts"]
         and CR["previous_native_identity_inherited"] is False,
         "exact smallint cold population without prior native identity transfer")
    execution = Q["cold_execution"]
    controller = read(execution["controller"])
    need(pin(controller) == {'bytes': 13037, 'sha256': '972214f4b83fc386016fdab20e07cc3b3c58fcbcd28ea6c79ae963f22ac32571'},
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
        "idempotency_key": 'r54-logical-not-supervised-original65-v1'}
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
    need(request["schema"] == "r54.logical-not.complete110.supervised-original65-request.v1"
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
         and len(adaptation["edits"]) == 50, "entire original supervised65 and fifty exact adaptations")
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
                {'bytes': 35063, 'sha256': 'ee2892a425d33cfb103c41863b760c895d7157d74b0fd5c6b5a48ae9cba12fee'})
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
    input_binding = dict(schema="r54.logical-not.supervised65.complete-input-binding.v1",
         source_index=request["source_index"], origin_index=request["origin_index"],
         member_path_map=request["member_path_map"], composition_index=request["composition_index"],
         source_relation=expected_relation, actual_source_preparation=expected_preparation,
         whole_input_rows=prepared["watched_inputs"], ordered_readback=prepared["ordered_readback"],
         source_only=True, full_SOURCE_admission=None, qualification=None)
    input_binding_raw = encode(input_binding)
    need(CR["complete_input_binding"] == {"path": str(source_root / "COMPLETE110_SOURCE_READBACK.json"), **pin(input_binding_raw)}
         and read(CR["complete_input_binding"]) == input_binding_raw,
         "all493 whole inputs and2168 ordered binding reads equal original65 actual bytes")
    need(len(prepared["watched_inputs"]) == 493 and len(prepared["ordered_readback"]) == 2168,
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
    logical_relation = prepared["source_relation"]
    need(logical_relation["current_summary"] == checked_summary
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

def verify_readonly_replay_adaptation(Q):
    original = read(Q["original_wrapper"])
    need(pin(original) == {'bytes': 58905, 'sha256': 'c492224e86d41342c711ee177499784301db408593d81310c470d6751a44bb07'},
         "whole original executed machine wrapper")
    actual = read(Q["replay_controller"])
    need(actual == sys.orig_argv[-1].encode(), "whole executed readonly replay wrapper")
    change = parse(read(Q["wrapper_inverse"]))
    need(change["before"] == dict(**pin(original), whole_utf8=original.decode())
         and change["after"] == dict(**pin(actual), whole_utf8=actual.decode())
         and change["whole_forward_and_reverse"] is True and len(change["edits"]) == 2,
         "complete readonly wrapper inverse endpoints")
    forward = original
    for edit in change["edits"]:
        before, after, at = edit["before_utf8"].encode(), edit["after_utf8"].encode(), edit["offset"]
        need(pin(forward) == edit["input"] and forward[at:at + len(before)] == before,
             "exact readonly wrapper forward input")
        forward = forward[:at] + after + forward[at + len(before):]
        need(pin(forward) == edit["output"], "exact readonly wrapper forward output")
    need(forward == actual, "entire readonly wrapper forward")
    for edit in reversed(change["edits"]):
        before, after, at = edit["before_utf8"].encode(), edit["after_utf8"].encode(), edit["offset"]
        need(pin(forward) == edit["output"] and forward[at:at + len(after)] == after,
             "exact readonly wrapper reverse input")
        forward = forward[:at] + before + forward[at + len(after):]
        need(pin(forward) == edit["input"], "exact readonly wrapper reverse output")
    need(forward == original, "every original standalone wrapper byte recovered")
    need(original[:42913] == actual[:42913]
         and pin(actual[:42913]) == {'bytes': 42913, 'sha256': '343196eb257e36400b4886b817864060398cdab143ef4e3fa0247074d59aa6d7'},
         "entire original machine definitions retained")
    start, end = b"\nneed(sys.flags.isolated and sys.flags.no_site", b"R = {"
    a = original[original.index(start):original.index(end, original.index(start))]
    b = actual[actual.index(start):actual.index(end, actual.index(start))]
    need(a == b, "entire original isolation resource create-only no-child wrapper retained")
    return dict(status="PASS_COMPLETE_ORIGINAL_MACHINE_WRAPPER_DERIVATION", before=pin(original),
                after=pin(actual), inverse_edits=2, original_definition_prefix=pin(actual[:42913]),
                complete_resource_and_IO_wrapper=pin(a))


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
R = {"schema": "r54.logical-not.h-original65-readonly-replay.v1",
     "status": "STARTED", "units_decoded": 0, "compiler_executed": False,
     "linker_executed": False, "native_executed": False, "torch_executed": False,
     "full_SOURCE_admission": None, "numerical_qualification": None,
     "standalone_resource_wrapper_executed": True, "readonly_physical_replay_completed": False}
try:
    need(Q["schema"] == "r54.logical-not.h-original65-readonly-replay-request.v1"
         and Q["ready"] is True and Q["full_SOURCE_admission"] is None
         and Q["numerical_qualification"] is None, "explicit complete readonly replay scope")
    R["controller_adaptation"] = verify_readonly_replay_adaptation(Q)
    put("CONTROLLER_ADAPTATION_RECHECK.json", encode(R["controller_adaptation"]))
    observed = {"address_space_limit_bytes": list(resource.getrlimit(resource.RLIMIT_AS)),
                "cpu_limit_seconds": list(resource.getrlimit(resource.RLIMIT_CPU)),
                "cwd": os.getcwd(), "environment": dict(os.environ), "pid": os.getpid(),
                "process_group": os.getpgrp(), "isolated": sys.flags.isolated,
                "no_site": sys.flags.no_site, "dont_write_bytecode": sys.flags.dont_write_bytecode,
                "assertions_enabled": not sys.flags.optimize}
    need(observed["address_space_limit_bytes"] == [4294967296, 4294967296]
         and observed["cpu_limit_seconds"] == [600, 600]
         and observed["cwd"] == Q["execution"]["cwd"]
         and observed["environment"] == Q["execution"]["environment"],
         "readonly process directly observes original POSIX AS CPU cwd environment profile")
    R["observed_execution"] = observed
    factory = module("_smallint_readonly_factory", Q["factory"], ident(Q["factory"]))
    factory_request = parse(read(Q["factory_request"]))
    bound = factory.bind(read, factory_request)
    need(set(bound) == set(Q["factory_outputs"]), "complete actual factory output population")
    for name, raw in bound.items():
        need(read(Q["factory_outputs"][name]) == raw, "entire deterministic actual readonly binding: " + name)
        put("factory-recheck/" + name, raw)
    need(Q["readonly"] == Q["factory_outputs"]["CURRENT_READONLY_MACHINE_BINDING.py"]
         and Q["readonly_request"] == Q["factory_outputs"]["READONLY_REQUEST.ready.json"],
         "same installed factory-produced readonly endpoints")
    readonly = module("_smallint_readonly_machine", Q["readonly"], ident(Q["readonly"]))
    frozen = parse(read(Q["readonly_request"]))
    need(frozen == readonly.FROZEN and frozen["native"] == Q["native"]
         and frozen["source_index"] == Q["source_index"], "same readonly native source and whole request")
    index, fact = readonly.verify_machine_only(read, frozen)
    need(fact["status"] == "PASS_CURRENT_READONLY_ORIGINAL65_MACHINE_REBIND_ONLY"
         and fact["all110_whole_files_checked"] is True and fact["all65_record_bytes_checked"] is True
         and fact["all64_machine_frames_redecoded"] is True and fact["all_stack_paths_recomputed"] is True
         and fact["native"] == Q["native"] and fact["source_index"] == Q["source_index"]
         and fact["original_actual_proof"] == factory_request["complete_machine_proof"]
         and fact["exact_recomputed_proof"] == factory_request["complete_machine_proof"]["decoded"]
         and fact["full_SOURCE_admission"] is None and fact["numerical_qualification"] is None
         and fact["native_executed"] is False and fact["compiler_executed"] is False
         and fact["linker_executed"] is False and fact["resource_wrapper_reexecuted"] is False,
         "entire original readonly computation completed without inherited qualification")
    raw = encode(fact)
    packed = zlib.compress(raw, 9)
    need(zlib.decompress(packed) == raw, "complete readonly fact compression is lossless")
    result = {"compressed": put("COMPLETE_READONLY_MACHINE_FACT.json.zlib", packed), "decoded": pin(raw)}
    R.update(status="PASS_COMPLETE_ORIGINAL64_READONLY_MACHINE_REPLAY_ONLY", units_decoded=64,
             source_index=Q["source_index"], native=Q["native"], complete_readonly_fact=result,
             complete_machine_proof=fact["original_actual_proof"], exact_recomputed_proof=fact["exact_recomputed_proof"],
             original_machine_job=factory_request["job_id"], stack=fact["stack"], source_summary=fact["source_summary"],
             original_definition_prefix=fact["original_definition_prefix"],
             original_verbatim_spans=fact["verbatim_computational_spans"],
             readonly_physical_replay_completed=True, all110_whole_files_checked=True,
             all65_record_bytes_checked=True, all64_machine_frames_redecoded=True,
             all_stack_paths_recomputed=True, original_resource_profile_record_preserved=True,
             cgroup_qualification=None)
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_READONLY_MACHINE_REPLAY", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc())
try:
    for row in list(WATCH.values()):
        read(row)
    R["all_inputs_unchanged"] = True
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_READONLY_MACHINE_REPLAY", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc(), all_inputs_unchanged=False)
R.update(elapsed_seconds=time.monotonic() - started, cpu_seconds=time.process_time() - cpu, watched_inputs=WATCH)
report = put("REPORT.json", encode(R))
handoff = put("HANDOFF.json", encode({"status": R["status"], "report": report, "native": Q["native"],
              "source_index": Q["source_index"], "complete_machine_proof": R.get("complete_machine_proof"),
              "complete_readonly_fact": R.get("complete_readonly_fact"),
              "full_SOURCE_admission": None, "numerical_qualification": None}))
print(json.dumps({"status": R["status"], "report": report, "handoff": handoff,
                  "units_decoded": R["units_decoded"], "stack": R.get("stack"), "error": R.get("error")}, sort_keys=True))
raise SystemExit(0 if R["status"] == "PASS_COMPLETE_ORIGINAL64_READONLY_MACHINE_REPLAY_ONLY" else 1)
