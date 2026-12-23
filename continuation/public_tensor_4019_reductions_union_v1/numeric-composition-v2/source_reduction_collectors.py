#!/usr/bin/env python3
"""Replay the two reduction collectors and execute only their fixed CPython SOURCE modes."""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/"
FIXED = json.loads(r'''{"canonical_source_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/fixture-input.json","blob_sha":"eee4a640e24ab5da889545eaabc6ca01bc7282fd","bytes":195419,"sha256":"ba1a8cf976b21ddf5e7273fab6059c7e57ab688e721019b4bbd3941e11eb2d4e"},"canonical_source_program":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/source_controls.py","blob_sha":"e4d9a76bb1b80bb2b1ea254fb30b5de512d05870","bytes":29915,"sha256":"589c77a18c4abe119625ed438238934c00dbca5fae2f7ecc717444a0250e446e"},"source_program_parent":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/source_public_collectors.py","blob_sha":"48aca40575b20f79f194d72f043d04d24472f670","bytes":72502,"sha256":"9f62d819e2ba9c07f032a02d706b704ad133f0a640a6de4c70d5e326af0cfd8b"},"supervisor":{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"serialization_helper":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py","blob_sha":"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a","bytes":680,"sha256":"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f"},"serialization_controls":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/serialization_controls.py","blob_sha":"dd069e2c9dc8c518561def8cd03d118f73ff29db","bytes":30796,"sha256":"1c1aead81c71c70482733da76c64b6e097b55ffe224ede811fab9006f27e96d6"},"serialization_dependencies":{"contract":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py","blob_sha":"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a","bytes":680,"sha256":"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f"},"physical_common":{"blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"path":"tests/public_tensor_training_main3908_v1/common.py","sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"original_typed_driver":{"blob_sha":"87a7f8f3c0b66e34cc0d78f754c80d10f5a7ed6c","bytes":65762,"path":"continuation/typed_permute_noad_v1/native-qualification-v1/run_typed_permute.py","sha256":"8590f969f29eb74a30e74fc3b29c888f6971390bbf4508179d4b823656dd1ba2"},"original_typed_runtime":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/candidate-tensors.py","blob_sha":"66988834e91365f3619018258ea90df8f03642fb","bytes":122581,"sha256":"27d98b84fd1f160a614f243742cbffd5cf7e44bb1365a608051a8d5e5fafd3f0"},"original_typed_suite":{"blob_sha":"8684405b1b38638dc2acc1e7d7df621bafbe03fa","bytes":26283,"path":"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py","sha256":"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f"},"original_mean_native_adapter":{"path":"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py","blob_sha":"d83fbddd6567070bd500fa399cae40b15b319800","bytes":17542,"sha256":"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"},"original_typed_native_adapter":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py","blob_sha":"d27acbc84a946254d4330e04ea0b862b0fa3e4ae","bytes":17524,"sha256":"4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec"},"original_interfaces_native_adapter":{"path":"continuation/tensor_public_interfaces_v1/native-qualification-v1/native_adapter.py","blob_sha":"effae7b2be70f5b2e9803867ebddf576a9021ca7","bytes":17521,"sha256":"3487bce43f88fd0c8e925fbfb1952045020d6965ecd8fbd263ad2214bb5ecf33"},"original_request_journal":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/_module_journal.py","blob_sha":"239debce87f4813ea00963361fafb10428e016dc","bytes":10229,"sha256":"a440f5cb508ebf00d7cf8dae6d96f66c8753dc7ee57afa41f77cfd03f77eba2d"}},"serialization_control_contract":{"schema":"heptatorch.serialized-return.actual-cpython-source-controls.v1","status":"PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY","report":"serialization-report.json","drivers":2,"helper_positive":4,"helper_rejection":16,"original_guard":2,"progress_positive":8,"progress_rejection":2,"total":32,"compiled":12},"physical_common":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"f32_adapter_proof":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/f32_mean100_adapter_derivation.json","blob_sha":"5f51292380b36ef3fc30a034ff17049f2afb949c","bytes":2201,"sha256":"572b2320952fa31b173a3ea598019b0fe813fc09a00458e8da2733e52a383904"},"f32_adapter":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/f32_mean100_native_adapter.py","blob_sha":"a06f0798bde6bee6c37d97bfaffa7af7f7b58b45","bytes":17519,"sha256":"63e0c1a4d43283b984276df3ccee2981673fa4129e1f3ad9a42a8dafed2ad5d6"},"current_parent_routes":["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union"],"f32":{"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/run_f32_mean100.py","blob_sha":"45c56202c1bcb86af5a0ab35d6738507140a8d3a","bytes":76451,"sha256":"715299ad5b1ac86dbaf816b6381223d4e9481898a8ed1d73d51c4ea66573a462"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/f32-mean-fixture-input.json","blob_sha":"535f443c50dd4121808c108835169b9f0b0a9329","bytes":164539,"sha256":"5021311d349b283142a79463e292b5e98c8bdbc68003e8784068f9ce2536e0a5"},"parent_driver":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/run_mean.py","blob_sha":"d874bc86f5647edf2b488275000eb10ab7b6898b","bytes":69593,"sha256":"adb39f197632dc85feb9f76e58b2255eccf875f9df0e874754d024315759ae8f"},"parent_fixture":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/fixture-input.json","blob_sha":"9dfef194e8ec90a01ac18521d8499d707fc9d16c","bytes":23744,"sha256":"e78fe9d20fb19b16234ac31c83ee4f54de1016ed9869db330e1f4ea9918cf842"},"derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/derivation-f32-collector.json","blob_sha":"f5cb3baf964a69eb2d8a379bf4344b07bf742659","bytes":53440,"sha256":"de7e0c4a7536d055dbd759253fbd3b779e992577748ebdb4589b78ed62d635b5"},"fixture_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/derivation-f32-fixture.json","blob_sha":"73fe055bc5420dddf5a338060bca6d5280ef9e97","bytes":188517,"sha256":"273f9a442644b0752c419a27e384e1c7b4d248a5214b77625cdd68b06da1214d"},"declared_files":487,"declared_python":191,"source_schema":"heptatorch.public4019-reductions-union.f32-mean100.actual-source-preflight.v1","source_status":"PASS_COMPLETE_SUM_AND_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY","literal_edit_count":44,"protected_function_count":16,"fixture_literal_edits":14},"arg":{"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/run_arg164_scalar29.py","blob_sha":"31ec94cc0ab760ed9fb0a814ec3a7a48a6efb643","bytes":80508,"sha256":"d066daddaa6b0218483a46cad84e5a30169c03a7bf72bedd579ce1f905d0f0c4"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/arg-fixture-input.json","blob_sha":"e0eb51a23a4b5f76d9445561af95ff0c0c4372c6","bytes":162789,"sha256":"d7eb77a6e0d00c86701ef411bcc676e88809f10f644dd6ced9f3f44224516f14"},"parent_driver":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/run_arg_reduce.py","blob_sha":"55079e3768e01b9c362895c325a4bf1f966821a6","bytes":57391,"sha256":"819ca004b86db4f203f48bd4c99b8eacf309792b5ae5945d3935d51f41c68be9"},"parent_fixture":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/fixture-input.json","blob_sha":"c94123deabe9610b625b57cf9c0c8dd430336616","bytes":19042,"sha256":"8542e616d1c36510b8c782602a6a5037c906ca5669c773ccd3711be5fc6f3689"},"derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/derivation-arg-collector.json","blob_sha":"5d2d8f738d9d9ddad1b5986b870561a8529413d0","bytes":70381,"sha256":"416425ffd9197f0092987861a6fd2198393d1cf45136db82969d9784bd916116"},"fixture_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/derivation-arg-fixture.json","blob_sha":"d1b78d78d1c945deb2a50a675c7329691cd01536","bytes":184135,"sha256":"fd3404fa4f46ccc67862390755f233ee01ae47e66ac502267fe5b33e8919d266"},"declared_files":485,"declared_python":190,"source_schema":"heptatorch.public4019-reductions-scalar-composition.arg164-scalar29.actual-source-preflight.v1","source_status":"PASS_COMPLETE_ARG_REDUCE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY","literal_edit_count":59,"protected_function_count":15,"fixture_literal_edits":10}}''')
SOURCE_TIMEOUT_SECONDS = 900
SOURCE_REPORT_LIMIT = 16 * (1 << 20)


def need(condition, message):
    if not condition:
        raise ValueError("public collector SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key " + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda text: (_ for _ in ()).throw(ValueError("nonfinite JSON " + text)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def physical(row):
    return {name: getattr(row, name) for name in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}


def whole(path, expected=None, limit=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical regular whole file " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source/output link")
        if expected is not None:
            need(type(expected["bytes"]) is int and before.st_size == expected["bytes"],
                 "complete declared byte count " + str(path))
        if limit is not None:
            need(before.st_size <= limit, "complete report exceeds fixed local read bound " + str(path))
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole EOF " + str(path))
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.stat()),
         "complete physical file unchanged across read " + str(path))
    current = identity(raw)
    if expected is not None:
        need(all(current[key] == expected[key] for key in current if key in expected),
             "complete file identities " + str(path))
    return raw, dict(path=str(path), identity=current, physical=physical(after))


def stream_fact(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical complete original process stream")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular original process stream")
        sha256 = hashlib.sha256()
        sha1 = hashlib.sha1(b"blob " + str(before.st_size).encode("ascii") + b"\0")
        count = 0
        while True:
            block = stream.read(1 << 20)
            if not block:
                break
            sha256.update(block)
            sha1.update(block)
            count += len(block)
        after = os.fstat(stream.fileno())
    need(count == before.st_size and physical(before) == physical(after) == physical(path.stat()),
         "whole original stream read to stable EOF")
    return dict(path=str(path), identity=dict(blob_sha=sha1.hexdigest(), bytes=count,
                sha256=sha256.hexdigest()), physical=physical(after))


def write(path, value):
    raw = encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    saved, fact = whole(path, identity(raw))
    need(saved == raw and decode(saved) == value, "complete saved report readback")
    return fact


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__, message=str(error),
                traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", ())))


class SourceInterrupted(BaseException):
    pass


def interrupt(signum, frame):
    raise SourceInterrupted("received signal " + str(signum))


class Inputs:
    def __init__(self, root):
        self.root, self.rows, self.raw = root, {}, {}

    def read(self, pin):
        rel = Path(pin["path"])
        need(not rel.is_absolute() and rel.as_posix() == pin["path"]
             and ".." not in rel.parts and "." not in rel.parts,
             "exact source-owned relative input")
        path = self.root / rel
        raw, fact = whole(path, pin)
        key = str(path)
        if key in self.rows:
            need(self.rows[key] == dict(pin=pin, fact=fact) and self.raw[key] == raw,
                 "every repeated complete input pin and physical identity agree")
        else:
            self.rows[key] = dict(pin=pin, fact=fact)
            self.raw[key] = raw
        return raw

    def recheck(self):
        for key, row in self.rows.items():
            raw, fact = whole(Path(key), row["pin"])
            need(fact == row["fact"] and raw == self.raw[key], "all complete source inputs remain unchanged")
        return copy.deepcopy(self.rows)


def replay_route(inputs, route, expected_parent, expected_output):
    need(route["parent"] == expected_parent and route["output"] == expected_output,
         "exact whole parent and successor program roles")
    before = inputs.read(expected_parent)
    after = inputs.read(expected_output)
    edits = route["ordered_literal_edits"]
    need(type(edits) is list and edits, "complete nonempty ordered literal derivation")
    current = before
    for edit in edits:
        offset, old, new = edit["offset"], edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(type(offset) is int and offset >= 0 and current[offset:offset+len(old)] == old,
             "whole literal forward at the declared byte offset")
        current = current[:offset] + new + current[offset+len(old):]
    need(current == after, "entire derived file matches the current physical output")
    for edit in reversed(edits):
        offset, old, new = edit["offset"], edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(current[offset:offset+len(new)] == new, "whole literal inverse at the declared byte offset")
        current = current[:offset] + old + current[offset+len(new):]
    need(current == before, "entire original parent restored")
    return dict(parent=expected_parent, output=expected_output, literal_edits=len(edits),
                complete_forward_equal=True, complete_inverse_equal=True)


def definitions(raw):
    matches = list(re.finditer(rb"(?m)^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)\b", raw))
    parsed = ast.parse(raw)
    names = [node.name for node in parsed.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))]
    need([m.group(1).decode("ascii") for m in matches] == names
         and len(set(names)) == len(names), "actual top-level Python definition boundaries")
    return {name: raw[matches[index].start():matches[index+1].start() if index+1 < len(matches) else len(raw)]
            for index, name in enumerate(names)}


def segment(raw, start, end):
    first = raw.index(start)
    need(raw.find(start, first+len(start)) == -1, "one whole original comparison start")
    last = raw.index(end, first+len(start))
    return raw[first:last]


def original_process(receipt, command, directory):
    need(receipt["argv"] == command and receipt["timeout_seconds"] == SOURCE_TIMEOUT_SECONDS
         and receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and receipt.get("timed_out", False) is False
         and "execution_error" not in receipt and receipt["cleanup_errors"] == []
         and receipt["running_descendants_after_cleanup"] == [],
         "actual original supervisor completed the SOURCE child and cleaned all owned processes")
    runner_raw, runner_fact = whole(directory / "runner.json", limit=SOURCE_REPORT_LIMIT)
    need(decode(runner_raw) == receipt, "complete saved original supervisor receipt")
    streams = {}
    for role in ("stdout", "stderr"):
        fact = stream_fact(directory / ("runner." + role))
        need(fact["identity"]["bytes"] == receipt[role + "_bytes"]
             and fact["identity"]["sha256"] == receipt[role + "_sha256"],
             "complete unchanged original SOURCE process stream " + role)
        streams[role] = fact
    need(streams["stderr"]["identity"]["bytes"] == 0, "successful actual SOURCE child has empty stderr")
    return dict(receipt_file=runner_fact, complete_streams=streams)


def fixed_pins(value):
    if isinstance(value, dict):
        if all(key in value for key in ("path", "blob_sha", "bytes", "sha256")):
            yield {key: value[key] for key in ("path", "blob_sha", "bytes", "sha256")}
        else:
            for child in value.values():
                yield from fixed_pins(child)
    elif isinstance(value, list):
        for child in value:
            yield from fixed_pins(child)


def source_module(inputs, pin, name):
    raw = inputs.read(pin)
    module = types.ModuleType(name)
    module.__file__ = str(inputs.root / pin["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(inputs.read(pin) == raw, "complete imported SOURCE helper unchanged")
    return module


def preflight(inputs, report):
    for pin in fixed_pins(FIXED):
        inputs.read(pin)
    S = decode(inputs.read(FIXED["canonical_source_fixture"]))
    need(S["schema"] == "heptatorch.public4019-reductions-union.public-surface-fixture.v1"
         and S["profile_contract"]["old_profile_fallback"] is False
         and S["programs"]["source_controls"] == FIXED["canonical_source_program"]
         and len(S["files"]) == 483
         and sum(pin["path"].endswith(".py") for pin in S["files"]) == 189,
         "one exact export-closed public package SOURCE and no loader fallback")
    fixtures, derivations = {}, {}
    for label in ("f32", "arg"):
        F = FIXED[label]
        I = decode(inputs.read(F["fixture"]))
        need(I["programs"]["driver"] == F["driver"]
             and I["public_source_fixture"] == FIXED["canonical_source_fixture"]
             and I["original_finite_fixture"] == F["parent_fixture"]
             and I["candidate"] == S["candidate"]
             and I["runtime_loading_component"] == S["runtime_loading_component"]
             and I["profile_contract"] == S["profile_contract"]
             and I["build_fixture"] == S["build_fixture"]
             and I["common_build_fixture"] == S["common_build_fixture"]
             and I["public_parent_routes_replayed"] == FIXED["current_parent_routes"]
             and I["numeric_activation"] == "HELD_UNTIL_CURRENT_SOURCE_AND_NATIVE_BUILD_GATES_PASS",
             "exact current public/source/build admission and original finite parent for " + label)
        need(len(I["files"]) == F["declared_files"]
             and len({pin["path"] for pin in I["files"]}) == F["declared_files"]
             and sum(pin["path"].endswith(".py") for pin in I["files"]) == F["declared_python"],
             "whole unique declared numerical source population")
        file_map = {pin["path"]: pin for pin in I["files"]}
        for pin in S["files"]:
            need(file_map.get(pin["path"]) == pin, "complete shared package file preserved")
        for pin in I["files"]:
            inputs.read(pin)
        D = decode(inputs.read(F["derivation"]))
        route = replay_route(inputs, D, F["parent_driver"], F["driver"])
        need(route["literal_edits"] == F["literal_edit_count"]
             and D["whole_forward_equal"] is True and D["whole_inverse_equal"] is True,
             "every exact whole collector edit and inverse")
        before, after = definitions(inputs.read(F["parent_driver"])), definitions(inputs.read(F["driver"]))
        protected = D["preserved_complete_functions"]
        need(len(protected) == F["protected_function_count"]
             and len({row["name"] for row in protected}) == len(protected),
             "the exact complete original protected definition population")
        for row in protected:
            name = row["name"]
            need(before[name] == after[name] and identity(after[name]) == wanted(row),
                 "complete original collector definition retained: " + name)
        FD = decode(inputs.read(F["fixture_derivation"]))
        fixture_route = replay_route(inputs, FD, F["parent_fixture"], F["fixture"])
        need(fixture_route["literal_edits"] == F["fixture_literal_edits"],
             "every complete numeric fixture top-level derivation")
        old_I = decode(inputs.read(F["parent_fixture"]))
        for name in FD["preserved_top_level_fields"]:
            need(old_I[name] == I[name], "whole original finite fixture role unchanged: " + name)
        need(all(I[key] is False for key in ("actual_CPython", "actual_native", "actual_Torch",
                                            "full_PyTorch_qualification", "canonical_installation_modified")),
             "numeric fixture declares no inherited execution or canonical replacement")
        driver = source_module(inputs, F["driver"], "current_reductions_SOURCE_" + label)
        need(driver.FIXED_SOURCE == FIXED["canonical_source_fixture"]
             and driver.PARENT_FIXTURE == F["parent_fixture"]
             and driver.public_source_inputs(inputs.root, I) == S,
             "the actual current driver reads its fixed canonical and finite input roles")
        fixtures[label] = I
        derivations[label] = dict(driver=route, fixture=fixture_route,
                                  complete_original_protected_functions=protected)
    need(fixtures["f32"]["paired_cases"] == 100 and fixtures["f32"]["native_only_controls"] == 4
         and fixtures["f32"]["full_comparisons_planned"] == 200
         and fixtures["f32"]["native_empty_Owner_proofs_per_cold_execution"] == 6
         and fixtures["f32"]["versioned_domain_expansion"]["original_three_refusals_claimed_passed"] is False,
         "the complete100 comparison scope and four applicable lifetime controls are versioned explicitly")
    need(fixtures["arg"]["paired_cases"] == 164 and fixtures["arg"]["native_only_controls"] == 4
         and fixtures["arg"]["programs"]["native_adapter"] ==
             decode(inputs.read(FIXED["arg"]["parent_fixture"]))["programs"]["native_adapter"]
         and fixtures["arg"]["scalar_index"]["paired_cases"] == 29
         and fixtures["arg"]["scalar_index"]["native_controls"] == 3
         and fixtures["arg"]["scalar_index"]["empty_Owner_proofs"] == 4
         and fixtures["arg"]["scalar_index"]["same_admitted_Runtime_required"] is True
         and fixtures["arg"]["scalar_index"]["original_native_adapter_count5_unchanged"] is True
         and fixtures["arg"]["scalar_index"]["original_164_suite_replaced"] is False
         and fixtures["arg"]["scalar_index"]["original_164_comparator_replaced"] is False,
         "the original164 and separate29 retain their two whole adapter scopes")
    A = decode(inputs.read(FIXED["f32_adapter_proof"]))
    adapter_route = dict(parent=A["parent"], output=A["candidate"], ordered_literal_edits=A["edits"])
    adapter_replay = replay_route(inputs, adapter_route, A["parent"], FIXED["f32_adapter"])
    need(adapter_replay["literal_edits"] == 2 and A["old_three_domain_refusal_controls_claimed_passed"] is False
         and A["original_empty_owner_count"] == 9 and A["versioned_empty_owner_count"] == 6
         and A["unchanged_paired_case_count"] == 100,
         "explicit original9-to-current6 adapter count derivation without reclassifying three old refusals")
    original_program = inputs.read(FIXED["source_program_parent"])
    current_program = Path(__file__).resolve(strict=True).read_bytes()
    old_defs, current_defs = definitions(original_program), definitions(current_program)
    preserved = ("need", "identity", "wanted", "decode", "encode", "physical", "whole", "stream_fact",
                 "write", "error_record", "SourceInterrupted", "interrupt", "Inputs", "replay_route",
                 "definitions", "segment", "original_process")
    for name in preserved:
        need(current_defs[name] == old_defs[name], "whole original source custody function unchanged: " + name)
    old_serial = old_defs["run_serialization_controls"]
    new_serial = current_defs["run_serialization_controls"]
    old_literal, new_literal = b'("mean", "interfaces")', b'("f32", "arg")'
    need(old_serial.count(old_literal) == 1
         and old_serial.replace(old_literal, new_literal) == new_serial
         and new_serial.count(new_literal) == 1
         and new_serial.replace(new_literal, old_literal) == old_serial,
         "all original32 actual serialization controls retained with only two explicit driver role labels")
    compiled = []
    for path, row in sorted(inputs.rows.items()):
        if path.endswith(".py"):
            compile(inputs.raw[path], path, "exec", dont_inherit=True, optimize=0)
            compiled.append(row["pin"])
    need("torch" not in sys.modules and "heptatorch" not in sys.modules,
         "source preflight did not instantiate a package Runtime or import Torch")
    report["driver_derivations"] = derivations
    report["f32_adapter_derivation"] = adapter_replay
    report["complete_preserved_source_functions"] = [
        dict(name=name, **identity(current_defs[name])) for name in preserved]
    report["serialization_driver_label_edit_only"] = True
    report["compiled_python"] = compiled
    report["complete_input_count_before_execution"] = len(inputs.rows)
    report["complete_inputs_before_execution"] = inputs.recheck()
    return fixtures


def validate_source_report(label, fixture, output):
    raw, fact = whole(output / "source-report.json", limit=SOURCE_REPORT_LIMIT)
    value = decode(raw)
    fixed = FIXED[label]
    need(value["schema"] == fixed["source_schema"] and value["status"] == fixed["source_status"]
         and value["fixture"] == fixed["fixture"] and value["actual_CPython"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "actual complete original SOURCE report and no numerical execution")
    expected = [row for row in fixture["files"] if row["path"].endswith(".py")]
    need(value["compiled"] == expected and len(expected) == fixed["declared_python"]
         and value["controlled_process_fixtures"] == 32
         and value["actual_supervised_smoke_processes"] == 1,
         "all declared current Python inputs and the unchanged original SOURCE process populations")
    boundary = value["complete_boundary_source_controls"]["value"]
    boundary_raw, boundary_fact = whole(output / "boundary-source-controls/report.json", limit=SOURCE_REPORT_LIMIT)
    need(decode(boundary_raw) == boundary
         and boundary["schema"] == "heptatorch.private-reference.explicit-cache.source-controls.v2"
         and boundary["status"] == "PASS32_CONTROLLED_PROCESS_REAL_FILE_IO_SOURCE_ONLY"
         and boundary["actual_CPython"] is True and boundary["actual_Torch"] is False
         and boundary["actual_native"] is False and boundary["actual_process_started"] is False
         and boundary["controlled_process_fixtures"] is True and boundary["real_file_IO"] is True
         and boundary["numeric_qualification"] is False and boundary["retention_errors"] == []
         and boundary["case_count"] == boundary["successful_cases"] == 32
         and boundary["positive_cases"] == 2 and boundary["expected_refusals"] == 30
         and len(boundary["cases"]) == len(boundary["case_files"]) == 32
         and all(row["passed"] is True and row["actual_Torch"] is False
                 and row["actual_native"] is False for row in boundary["cases"]),
         "all original32 controlled SOURCE cases including30 actual refusals")
    smoke_raw, smoke_fact = whole(output / "process-writer-reader-smoke/runner.json", limit=SOURCE_REPORT_LIMIT)
    smoke = decode(smoke_raw)
    need(smoke == value["complete_smoke_process"]
         and smoke["started"] is True and smoke["exit_code"] == 0
         and smoke["timeout_seconds"] == 600 and smoke["stdout_EOF"] is True
         and smoke["stderr_EOF"] is True and smoke["forced_cleanup"] is False
         and smoke.get("timed_out", False) is False and "execution_error" not in smoke
         and smoke["cleanup_errors"] == [] and smoke["running_descendants_after_cleanup"] == []
         and smoke["stdout_bytes"] == smoke["stderr_bytes"] == 0,
         "the separate real original supervisor SOURCE smoke completed cleanly")
    for role in ("stdout", "stderr"):
        stream = stream_fact(output / "process-writer-reader-smoke" / ("runner." + role))
        need(stream["identity"]["bytes"] == 0
             and stream["identity"]["sha256"] == smoke[role + "_sha256"],
             "whole empty original SOURCE smoke stream")
    summary = dict(original_source_report_file=fact, complete_boundary_report_file=boundary_fact,
                   original_supervised_smoke_file=smoke_fact, compiled_Python_files=fixed["declared_python"],
                   boundary_controlled_cases=32, boundary_positive_cases=2,
                   boundary_expected_refusals=30, actual_supervised_smoke_processes=1,
                   actual_CPython=True, actual_native=False, actual_Torch=False,
                   numerical_qualification=False)
    need(value["complete_boundary_source_controls"]["fact"]["path"] == str(output / "boundary-source-controls/report.json"),
         "the original returned boundary report has the exact local source path")
    need(all(boundary_fact["identity"][key] == number for key, number in
             value["complete_boundary_source_controls"]["fact"]["identity"].items()),
         "the complete returned boundary report identities match the whole local file")
    for row, pin in zip(boundary["cases"], boundary["case_files"], strict=True):
        path = Path(pin["path"])
        path.relative_to(output / "boundary-source-controls")
        saved, unused = whole(path, pin, SOURCE_REPORT_LIMIT)
        need(decode(saved) == row, "every complete original boundary case file equals the saved return")
    public_raw, public_fact = whole(output.parent.parent / "public-source/controls/source-controls-report.json",
                                    limit=SOURCE_REPORT_LIMIT)
    retained_public = value["complete_composed_public_SOURCE"]
    need(decode(public_raw) == retained_public["value"]
         and retained_public["fact"]["path"] == public_fact["path"]
         and retained_public["fact"]["physical"] == public_fact["physical"]
         and all(public_fact["identity"][key] == item for key, item in retained_public["fact"]["identity"].items()),
         "same complete fresh public package SOURCE report was admitted by this actual driver")
    group_specs = ([("dim_sum", 23, "dim-sum-source-controls", "dim-sum-source-process"),
                    ("mean", 49, "mean-source-controls", "mean-source-process")]
                   if label == "f32" else
                   [("arg_reduce", 46, "arg-reduce-source-controls", "arg-reduce-source-process")])
    groups = {}
    for name, count, subdir, process_dir in group_specs:
        record = value["complete_" + name + "_source_controls"]
        saved, actual = whole(output / subdir / "source-report.json", limit=SOURCE_REPORT_LIMIT)
        controlled = decode(saved)
        need(controlled == record["value"] and record["fact"]["path"] == actual["path"]
             and record["fact"]["physical"] == actual["physical"]
             and all(actual["identity"][key] == item for key, item in record["fact"]["identity"].items())
             and controlled["status"] == "PASS_SOURCE_CONTROLS"
             and value[name + "_SOURCE_controls"] == count
             and len(controlled["checks"]) == len({row["name"] for row in controlled["checks"]}) == count
             and all(row["status"] == "PASS" for row in controlled["checks"])
             and controlled["CPython_source_compiled"] is True
             and controlled["call_recorder_is_explicit_fixture"] is True
             and all(controlled[key] is False for key in ("numerical_tensor_math_performed",
                                                          "native_executed", "Torch_executed",
                                                          "HIA_compiler_executed"))
             and "failure" not in controlled,
             "complete original finite method SOURCE controls for " + name)
        process_raw, process_fact = whole(output / process_dir / "runner.json", limit=SOURCE_REPORT_LIMIT)
        process_value = decode(process_raw)
        need(process_value == value["complete_" + name + "_source_process"]
             and process_value["timeout_seconds"] == 600 and process_value["started"] is True
             and process_value["exit_code"] == 0 and process_value["stdout_EOF"] is True
             and process_value["stderr_EOF"] is True and process_value["forced_cleanup"] is False
             and process_value.get("timed_out", False) is False and "execution_error" not in process_value
             and process_value["cleanup_errors"] == [] and process_value["running_descendants_after_cleanup"] == [],
             "complete original supervised600-second source execution for " + name)
        streams = {}
        for role in ("stdout", "stderr"):
            stream = stream_fact(output / process_dir / ("runner." + role))
            need(stream["identity"]["bytes"] == process_value[role + "_bytes"]
                 and stream["identity"]["sha256"] == process_value[role + "_sha256"],
                 "all whole original method SOURCE output bytes remain retained")
            streams[role] = stream
        need(streams["stderr"]["identity"]["bytes"] == 0, "successful original method SOURCE has empty stderr")
        groups[name] = dict(complete_control_report=actual, control_count=count,
                           complete_process_receipt=process_fact, complete_process_streams=streams)
    for path, record in value["complete_original_inputs_after"].items():
        unused, actual = whole(Path(path), record["identity"])
        need(actual["path"] == record["path"] and actual["physical"] == record["physical"]
             and all(actual["identity"][key] == item for key, item in record["identity"].items()),
             "the actual driver's entire original source input population remains unchanged")
    summary["complete_original_method_source_groups"] = groups
    summary["complete_current_public_SOURCE"] = public_fact
    need("error" not in value and "complete_primary" not in value, "no hidden SOURCE primary error")
    need(whole(output / "source-report.json", fact["identity"])[1] == fact,
         "entire original SOURCE report remains unchanged through independent readback")
    return summary


def run_serialization_controls(inputs, root, output):
    pin = FIXED["serialization_controls"]
    module = types.ModuleType("public_collectors_actual_serialization_SOURCE_controls")
    module.__file__ = str(root / pin["path"])
    exec(compile(inputs.read(pin), module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(module.FIXED == FIXED["serialization_dependencies"]
         and module.SCHEMA == "heptatorch.serialized-return.actual-cpython-source-controls.v1"
         and module.STATUS == "PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY"
         and module.REPORT_NAME == "serialization-report.json",
         "the fixed complete shared serialization-control program and dependencies")
    drivers = {label: FIXED[label]["driver"] for label in ("f32", "arg")}
    directory = output / "serialization-controls"
    returned = module.run(root, drivers, directory)
    expected = encode(returned)
    saved, fact = whole(directory / "serialization-report.json", limit=SOURCE_REPORT_LIMIT)
    value = decode(saved)
    need(saved == expected and encode(value) == expected and encode(returned) == expected,
         "complete actual serialization report retained in its original JSON byte form")
    again, actual = whole(directory / "serialization-report.json", fact["identity"], SOURCE_REPORT_LIMIT)
    need(again == saved and actual == fact, "whole serialization report remains physically unchanged")
    need(value["schema"] == module.SCHEMA and value["status"] == module.STATUS
         and value["actual_CPython"] is True and value["actual_original_file_IO"] is True
         and value["actual_HIA_compiler"] is False and value["actual_native"] is False
         and value["actual_Torch"] is False and value["Tensor_methods_simulated"] is False
         and value["native_objects_constructed"] is False
         and value["full_PyTorch_qualification"] is False
         and value["old_image_qualification_transferred"] is False
         and value["historical_native_run_reclassified"] is False
         and value["historical_first_predicate_recorded"] is False,
         "actual file-retention controls have no native or historical qualification claim")
    need(value["immutable_dependencies"] == FIXED["serialization_dependencies"]
         and value["executing_module"] == wanted(pin)
         and value["actual_driver_count"] == 2 and set(value["helpers"]) == set(drivers)
         and value["helper_positive_control_count"] == 4
         and value["helper_rejection_control_count"] == 16
         and value["original_guard_control_count"] == 2,
         "both current drivers and every original positive/negative helper control")
    all_pins = [pin, *FIXED["serialization_dependencies"].values(), *drivers.values()]
    compiled = {str(root / row["path"]): wanted(row) for row in all_pins}
    need(value["complete_python_compile_count"] == len(compiled)
         and value["complete_compiled_python"] == compiled
         and set(value["whole_physical_inputs"]) == set(compiled),
         "every complete source was compiled and retained by the shared controls")
    for path, observed in value["whole_physical_inputs"].items():
        bound = inputs.rows[path]["fact"]
        need(observed["path"] == bound["path"] and observed["physical"] == bound["physical"]
             and observed["identity"] == {key: bound["identity"][key] for key in ("bytes", "sha256")},
             "every actual control source read matches the independently bound complete input")

    def check_file(record, within):
        path = Path(record["path"])
        path.relative_to(within)
        full, current = whole(path, record["identity"], SOURCE_REPORT_LIMIT)
        need(current["path"] == record["path"] and current["physical"] == record["physical"]
             and {key: current["identity"][key] for key in ("bytes", "sha256")} == record["identity"],
             "each complete actual control file remains physically identical")
        return full

    names = ["plain-json-positive", "tuple-metadata-positive", "same-bytes-replaced-file",
             "substituted-saved-value", "noncanonical-saved-bytes", "altered-decoded-projection",
             "returned-mutated-after-write", "expected-not-bytes", "saved-not-bytes",
             "duplicate-JSON-field"]
    messages = [None, None, module.PHYSICAL_MESSAGE, module.BYTES_MESSAGE, module.BYTES_MESSAGE,
                module.DECODE_MESSAGE, module.MUTATION_MESSAGE, module.TYPE_MESSAGE,
                module.TYPE_MESSAGE, "duplicate JSON field"]
    for label, helper in value["helpers"].items():
        need(helper["driver"] == drivers[label]
             and helper["entire_helper"] == wanted(FIXED["serialization_helper"])
             and helper["actual_helper_executed"] is True and helper["status"] == "PASS"
             and helper["native_objects_constructed"] is False
             and helper["positive_control_count"] == 2 and helper["rejection_control_count"] == 8
             and [row["name"] for row in helper["cases"]] == names,
             "the complete actual helper and every fixed case for " + label)
        for row, message in zip(helper["cases"], messages, strict=True):
            need(row["status"] == "PASS" and row["actual_original_file_IO"] is True
                 and row["native_objects_constructed"] is False
                 and row["expected_rejection_message"] == message,
                 "each actual file-IO control retains its original classification")
            observed = check_file(row["actual_physical_fact"], directory / label)
            if row["saved_argument"]["type"] == "bytes":
                record = row["saved_argument"]
                need(identity(observed) == record["identity"]
                     and module.base64.b64decode(record["complete_base64"], validate=True) == observed,
                     "every saved bytes argument is the complete actual retained control file")
            if message is None:
                need(row["rejection"] is None, "both positive serialization controls returned")
            else:
                need(row["rejection"]["type"] == "ValueError"
                     and message in row["rejection"]["message"],
                     "each negative control rejected at its fixed independent predicate")
    original = value["original_guard_controls"]
    need([row["name"] for row in original] ==
         ["original-plain-json-guard", "original-tuple-json-guard"]
         and value["controlled_original_first_predicate"] is True
         and value["controlled_original_tuple_second_predicate"] is False,
         "the complete original guard has two explicit source-only observations")
    for index, row in enumerate(original):
        need(row["status"] == "PASS" and row["actual_original_function_executed"] is True
             and row["original_file"] == str(root / FIXED["serialization_dependencies"]["original_typed_driver"]["path"])
             and row["original_first_predicate"] is True
             and row["original_second_predicate"] is (index == 0)
             and row["controlled_tuple_metadata"] is (index == 1)
             and row["historical_native_run_reclassified"] is False
             and row["historical_first_predicate_recorded"] is False
             and row["actual_native_or_Tensor_objects"] is False,
             "controlled original guard results never reclassify the historical native run")
        observed = check_file(row["actual_fact"], directory / row["name"])
        need(identity(observed) == row["saved"]
             and module.base64.b64decode(row["complete_saved_base64"], validate=True) == observed,
             "complete original guard source-control bytes are retained")
    progress_names = ["original-reference-ProgressAPI-initial",
                      "original-reference-ProgressAPI-atomic-replacement",
                      "original-native-file-writer-initial",
                      "original-native-file-writer-atomic-replacement",
                      "actual-request-event-encoder-is-not-progress"]
    need(value["actual_progress_positive_control_count"] == 8
         and value["actual_progress_rejection_control_count"] == 2
         and value["total_control_count"] == 32 and len(compiled) == 12,
         "all eight actual progress writer successes and both actual event-format refusals")
    for label, helper in value["helpers"].items():
        need(helper["actual_progress_positive_control_count"] == 4
             and helper["actual_progress_rejection_control_count"] == 1
             and [row["name"] for row in helper["original_progress_cases"]] == progress_names,
             "every original writer initial/replacement and event-format case for " + label)
        for index, row in enumerate(helper["original_progress_cases"]):
            need(row["status"] == "PASS" and row["actual_original_file_IO"] is True
                 and row["expected"]["type"] == row["saved_argument"]["type"] == "bytes",
                 "complete actual progress control bytes and classification")
            expected_bytes = module.base64.b64decode(row["expected"]["complete_base64"], validate=True)
            saved_bytes = module.base64.b64decode(row["saved_argument"]["complete_base64"], validate=True)
            need(identity(expected_bytes) == row["expected"]["identity"]
                 and identity(saved_bytes) == row["saved_argument"]["identity"]
                 and encode(row["returned_complete_JSON_projection"]) == expected_bytes,
                 "the complete frozen bytes and saved projection survive progress replacement")
            if index < 4:
                need(row["actual_original_writer_executed"] is True
                     and row["native_adapter_instance_constructed"] is False
                     and row["native_Runtime_or_Tensor_constructed"] is False
                     and row["rejection"] is None and saved_bytes == expected_bytes
                     and row["actual_physical_fact"] == row["original_physical_fact"]
                     and row["first_write"] is (index in (0, 2))
                     and row["previous_progress_checked"] is (index == 3),
                     "actual original writer bytes pass the same complete serialization helper")
                if index < 2:
                    need(row["original_writer"]["driver"] == str(root / drivers[label]["path"]),
                         "the actual current driver's complete original ProgressAPI was executed")
                else:
                    providers = row["original_writer"]["all_equivalent_original_providers"]
                    roles = ("original_mean_native_adapter", "original_typed_native_adapter",
                             "original_interfaces_native_adapter")
                    need(set(providers) == set(roles)
                         and all(providers[role]["source"] == FIXED["serialization_dependencies"][role]
                                 and providers[role]["entire_method"] == row["original_writer"]["complete_method"]
                                 for role in roles)
                         and row["original_writer"]["executed_source"] ==
                             str(root / FIXED["serialization_dependencies"]["original_mean_native_adapter"]["path"]),
                         "all three complete original native writer providers are bound")
                if index in (1, 3):
                    observed = check_file(row["actual_physical_fact"], directory / label / "original-progress")
                    need(observed == saved_bytes, "the complete final atomic progress replacement is unchanged")
                else:
                    # The original writer intentionally replaced this path later.
                    need(row["actual_physical_fact"]["identity"] ==
                         {key: identity(saved_bytes)[key] for key in ("bytes", "sha256")},
                         "initial progress bytes remain complete in the report after actual replacement")
            else:
                need(row["actual_original_encode_executed"] is True
                     and row["original_request_journal_file_created"] is False
                     and row["native_objects_constructed"] is False
                     and row["original_writer"] == FIXED["serialization_dependencies"]["original_request_journal"]
                     and row["rejection"]["type"] == "ValueError"
                     and module.BYTES_MESSAGE in row["rejection"]["message"]
                     and saved_bytes != expected_bytes and encode(decode(saved_bytes)) == expected_bytes,
                     "actual compact event formatting is rejected as complete suite progress")
                observed = check_file(row["actual_physical_fact"], directory / label / "original-progress")
                need(observed == saved_bytes, "complete rejected event-format bytes remain retained")

    need("torch" not in sys.modules, "serialization controls never imported Torch")
    return dict(program=pin, immutable_dependencies=FIXED["serialization_dependencies"],
                complete_report_file=fact, actual_CPython=True, actual_original_file_IO=True,
                actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                historical_native_run_reclassified=False, actual_driver_count=2,
                helper_positive_control_count=4, helper_rejection_control_count=16,
                original_guard_control_count=2, total_control_count=value["total_control_count"],
                complete_python_compile_count=len(compiled), fixed_case_names=names,
                actual_progress_positive_control_count=8, actual_progress_rejection_control_count=2,
                progress_case_names=progress_names)


def execute_public_source(inputs, root, output, supervisor):
    directory = output / "public-source"
    directory.mkdir()
    process = directory / "source-process"
    process.mkdir()
    target = directory / "controls"
    command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
               str(root / FIXED["canonical_source_program"]["path"]), "--repository", str(root),
               "--fixture", str(root / FIXED["canonical_source_fixture"]["path"]),
               "--fixture-sha256", FIXED["canonical_source_fixture"]["sha256"], "--output", str(target)]
    row = dict(status="ENTERED", program=FIXED["canonical_source_program"],
               fixture=FIXED["canonical_source_fixture"], argv=command,
               actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
               complete_retention_errors=[])
    primary = None
    try:
        row["intent_file"] = write(process / "source-intent.json",
            dict(argv=command, cwd=str(root), timeout_seconds=SOURCE_TIMEOUT_SECONDS,
                 mode="source", numerical_modes_invoked=False))
        receipt = supervisor.execute(command, process, SOURCE_TIMEOUT_SECONDS, cwd=root, mirror_stderr=False)
        row["original_supervisor_receipt"] = receipt
        row["complete_original_process"] = original_process(receipt, command, process)
        saved, fact = whole(target / "source-controls-report.json", limit=SOURCE_REPORT_LIMIT)
        value = decode(saved)
        S = decode(inputs.read(FIXED["canonical_source_fixture"]))
        expected = {pin["path"]: wanted(pin) for pin in S["files"]}
        need(value["schema"] == "heptatorch.public4019-reductions-union.source-controls.v1"
             and value["status"] == "PASS_SOURCE_IMPORT_CONTROLS_ONLY"
             and value["actual_CPython"] is True and value["primary_present"] is False
             and value["complete_fixture_identity"] == wanted(FIXED["canonical_source_fixture"])
             and value["complete_source_inputs"] == expected
             and value["complete_unique_input_paths"] == len(expected) == 483
             and {item["source"]["path"]: wanted(item["source"]) for item in value["complete_compiled_inputs"]} ==
                 {name: pin for name, pin in expected.items() if name.endswith(".py")}
             and len(value["complete_compiled_inputs"]) == 189
             and value["all_programs_fully_compiled"] is True
             and value["source_rejection_control_count"] == len(value["complete_negative_controls"]) == 9
             and all(item["status"] == "REJECTED" for item in value["complete_negative_controls"])
             and value["original_full_package_import_controls"] == 5
             and value["actual_class_source_checks"] == 44
             and value["scalar_behavior_source_controls"] == 75
             and value["original_scalar_behavior_groups"] == 46
             and value["additional_scalar_behavior_groups"] == 29
             and value["actual_staging_source_path_read"]["status"] == "PASS"
             and value["complete_cleanup_errors"] == value["complete_retention_errors"] == []
             and all(value[key] is False for key in ("actual_native", "actual_Torch", "actual_HIA_compiler",
                 "Runtime_instantiated", "Tensor_operations_executed", "original_comparator_executed",
                 "numerical_qualification_claimed", "manual_package_exports_assigned")),
             "fresh complete current public package SOURCE before either numerical collector")
        behavior_raw, behavior_fact = whole(target / "scalar-behavior/source-report.json", limit=SOURCE_REPORT_LIMIT)
        behavior = decode(behavior_raw)
        claimed = value["complete_scalar_behavior_report"]
        need(claimed["fact"]["path"] == behavior_fact["path"]
             and claimed["fact"]["physical"] == behavior_fact["physical"]
             and all(behavior_fact["identity"][key] == item for key, item in claimed["fact"]["identity"].items())
             and claimed["complete_utf8_identity"] == identity(behavior_raw)
             and behavior["status"] == "PASS_SOURCE_CONTROLS"
             and len(behavior["checks"]) == len({item["name"] for item in behavior["checks"]}) == 75
             and all(item["status"] == "PASS" for item in behavior["checks"]),
             "whole actual75 final-Runtime source method controls stay independently retained")
        imported = value["complete_original_five_control_report"]
        need(imported["status"] == "PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
             and len(imported["controlled_cases"]) == 5
             and all(item["status"] == "PASS" for item in imported["controlled_cases"]),
             "all five original complete package import controls remain successful")
        row["complete_report_file"] = fact
        row["complete_scalar_behavior_report_file"] = behavior_fact
        row["status"] = "PASS_ACTUAL_CURRENT_PUBLIC_SOURCE_ONLY"
    except BaseException as error:
        primary = error
        row["status"] = "FAIL_ACTUAL_CURRENT_PUBLIC_SOURCE"
        row["complete_primary"] = error_record(error)
    finally:
        retained = {}
        for name, path in (("receipt", process / "runner.json"), ("stdout", process / "runner.stdout"),
                           ("stderr", process / "runner.stderr"),
                           ("source_report", target / "source-controls-report.json"),
                           ("scalar_behavior_report", target / "scalar-behavior/source-report.json")):
            try:
                retained[name] = (dict(complete_file=stream_fact(path)) if os.path.lexists(path)
                                  else dict(path=str(path), observed_absent=True))
            except BaseException as error:
                row["complete_retention_errors"].append(dict(role=name, complete_error=error_record(error)))
                if primary is None:
                    primary = error
        row["complete_original_outputs_after_stop"] = retained
        if row["complete_retention_errors"]:
            row["status"] = "FAIL_ACTUAL_CURRENT_PUBLIC_SOURCE"
        try:
            write(directory / "source-verification.json", row)
        except BaseException as error:
            if primary is None:
                primary = error
    return row, primary


def execute_source(label, fixture, root, output, supervisor):
    directory = output / label
    directory.mkdir()
    process = directory / "source-process"
    process.mkdir()
    target = directory / "source-preflight"
    fixed = FIXED[label]
    command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
               str(root / fixed["driver"]["path"]), "source", "--repository", str(root),
               "--fixture-sha256", fixed["fixture"]["sha256"], "--output", str(target),
               "--public-source-report", str(output / "public-source/controls/source-controls-report.json")]
    row = dict(collector=label, status="ENTERED", driver=fixed["driver"], fixture=fixed["fixture"],
               argv=command, source_only=True, actual_native=False, actual_Torch=False,
               source_timeout_seconds=SOURCE_TIMEOUT_SECONDS, complete_retention_errors=[])
    primary = None
    try:
        row["intent_file"] = write(process / "source-intent.json",
            dict(argv=command, cwd=str(root), timeout_seconds=SOURCE_TIMEOUT_SECONDS,
                 mode="source", numerical_modes_invoked=False))
        receipt = supervisor.execute(command, process, SOURCE_TIMEOUT_SECONDS, cwd=root, mirror_stderr=False)
        row["original_supervisor_receipt"] = receipt
        row["complete_original_process"] = original_process(receipt, command, process)
        row["actual_source_validation"] = validate_source_report(label, fixture, target)
        row["status"] = "PASS_ACTUAL_FIXED_COLLECTOR_SOURCE_ONLY"
    except BaseException as error:
        primary = error
        row["status"] = "FAIL_ACTUAL_FIXED_COLLECTOR_SOURCE"
        row["complete_primary"] = error_record(error)
    finally:
        retained = {}
        for role, path in (("runner", process / "runner.json"), ("stdout", process / "runner.stdout"),
                           ("stderr", process / "runner.stderr"),
                           ("source_report", target / "source-report.json")):
            try:
                if not os.path.lexists(path):
                    retained[role] = dict(path=str(path), observed_absent=True)
                else:
                    retained[role] = dict(observed_absent=False, complete_file=stream_fact(path))
            except BaseException as error:
                row["complete_retention_errors"].append(dict(role=role, complete_error=error_record(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("SOURCE original output retention also failed: " + repr(error))
        row["complete_original_outputs_after_stop"] = retained
        if row["complete_retention_errors"]:
            row["status"] = "FAIL_ACTUAL_FIXED_COLLECTOR_SOURCE"
        try:
            row["verification_file"] = write(directory / "source-verification.json", row)
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("SOURCE verification retention also failed: " + repr(error))
            row["status"] = "FAIL_ACTUAL_FIXED_COLLECTOR_SOURCE"
            row["complete_retention_errors"].append(dict(role="verification_file", complete_error=error_record(error)))
    return row, primary


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--self-sha256", required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
         and sys.platform == "linux", "actual isolated unoptimized Linux CPython3.12 SOURCE")
    root, output = args.repository.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and root == Path(__file__).resolve(strict=True).parents[3],
         "exact fixed source checkout and current working directory")
    need(output.resolve(strict=True) == output and output.is_dir()
         and not output.is_relative_to(root)
         and {path.name for path in output.iterdir()} <= {"checker.stdout", "checker.stderr"},
         "fresh separate canonical SOURCE output with only its complete outer streams")
    need(len(args.self_sha256) == 64 and all(c in "0123456789abcdef" for c in args.self_sha256),
         "complete caller-bound source checker SHA256")
    report = dict(schema="heptatorch.public4019-reductions-scalar-composition.reduction-collectors-source.v1",
                  status="ENTERED", actual_CPython=True, source_only=True,
                  actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                  numerical_tensor_math_performed=False, numerical_modes_invoked=False,
                  full_PyTorch_qualification=False, source_only_qualification_transferred=False,
                  collectors=[], complete_retention_errors=[], primary_present=False,
                  all_serialization_controls_passed=False)
    inputs = Inputs(root)
    primary = None
    handlers = {sig: signal.getsignal(sig) for sig in (signal.SIGTERM, signal.SIGINT)}
    for sig in handlers:
        signal.signal(sig, interrupt)
    try:
        self_path = Path(__file__).resolve(strict=True)
        self_raw, self_fact = whole(self_path)
        need(self_fact["identity"]["sha256"] == args.self_sha256,
             "whole current source checker equals the workflow-fixed program")
        self_pin = dict(path=self_path.relative_to(root).as_posix(), **identity(self_raw))
        inputs.read(self_pin)
        report["source_checker"] = self_pin
        fixtures = preflight(inputs, report)
        checkpoint = dict(schema="heptatorch.reduction-collectors.complete-source-replay.v1",
                          status="PASS_ACTUAL_CPYTHON_WHOLE_LITERAL_REPLAY_AND_COMPILE_ONLY",
                          actual_CPython=True, actual_native=False, actual_Torch=False,
                          driver_derivations=report["driver_derivations"],
                          f32_adapter_derivation=report["f32_adapter_derivation"],
                          compiled_python=report["compiled_python"],
                          complete_inputs=report.pop("complete_inputs_before_execution"))
        report["complete_source_replay_file"] = write(output / "source-replay.json", checkpoint)
        serialization = run_serialization_controls(inputs, root, output)
        report["complete_serialization_controls"] = serialization
        report["all_serialization_controls_passed"] = True
        report["serialization_total_controls"] = serialization["total_control_count"]
        report["serialization_compiled_python"] = serialization["complete_python_compile_count"]
        supervisor = source_module(inputs, FIXED["supervisor"], "original_reduction_SOURCE_supervisor")
        public, error = execute_public_source(inputs, root, output, supervisor)
        report["complete_public_SOURCE"] = public
        if error is not None:
            raise error
        failures = []
        for label in ("f32", "arg"):
            row, error = execute_source(label, fixtures[label], root, output, supervisor)
            report["collectors"].append(row)
            if error is not None:
                failures.append(error)
                if isinstance(error, SourceInterrupted):
                    raise error
        if failures:
            raise failures[0]
        need(len(report["collectors"]) == 2
             and all(row["status"] == "PASS_ACTUAL_FIXED_COLLECTOR_SOURCE_ONLY" for row in report["collectors"]),
             "both distinct original finite SOURCE modes passed")
        report["actual_SOURCE_processes"] = 3
        report["original_boundary_controls_by_collector"] = dict(f32=32, arg=32)
        report["original_method_SOURCE_controls"] = dict(f32_sum=23, f32_mean=49, arg=46)
        report["actual_original_supervisor_smoke_processes"] = 2
        report["canonical_public_SOURCE_counts"] = dict(files=483, compiled=189, imports=5,
                                                        classes=44, refusals=9, scalar_behavior=75)
        report["originalF32_three_domain_refusals_claimed_passed"] = False
        report["numeric_Runtime_or_Tensor_constructed"] = False
        report["status"] = "PASS_ACTUAL_REDUCTION_COLLECTORS_CPYTHON_SOURCE_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_REDUCTION_COLLECTORS_CPYTHON_SOURCE"
        report["complete_primary"] = error_record(error)
    finally:
        try:
            after = inputs.recheck()
            report["complete_input_readback_file"] = write(output / "complete-input-readback.json",
                dict(schema="heptatorch.reduction-collectors.complete-source-input-readback.v1",
                     complete_inputs=after, actual_native=False, actual_Torch=False))
            report["all_complete_source_inputs_unchanged"] = True
        except BaseException as error:
            report["complete_retention_errors"].append(dict(role="source_input_readback",
                                                           complete_error=error_record(error)))
            if primary is None:
                primary = error
            else:
                primary.add_note("whole SOURCE input readback also failed: " + repr(error))
        report["primary_present"] = primary is not None
        if primary is not None or report["complete_retention_errors"]:
            report["status"] = "FAIL_REDUCTION_COLLECTORS_CPYTHON_SOURCE"
        try:
            write(output / "checked-source-report.json", report)
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("complete final SOURCE report retention also failed: " + repr(error))
            print(json.dumps(dict(final_report_error=error_record(error)), sort_keys=True), file=sys.stderr, flush=True)
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"], source_only=True, actual_CPython=True,
                          actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                          actual_SOURCE_processes=3, compiled_Python=len(report["compiled_python"]),
                          serialization_total_controls=report["serialization_total_controls"],
                          f32_boundary_controls=32, arg_boundary_controls=32,
                          original_method_SOURCE_controls=report["original_method_SOURCE_controls"]),
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
