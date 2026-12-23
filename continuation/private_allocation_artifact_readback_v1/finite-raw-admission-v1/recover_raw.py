#!/usr/bin/env python3
"""Two bounded selection phases on one new original RangeFile.

Earlier bounded readback and discovery remain separate actual invocations.
Only current physical small members can supply the original raw CAS planner.
This program never executes native, Torch, the finite gate, or the old HELD replay.
"""
import argparse
import ast
import base64
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types

SOURCE_CAP = 1048576
REPORT_CAP = 68157440
PART = 24576
MARKER = "HEPTA_ALLOCATION_RAW_ADMISSION "
STABLE = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
PREFIX = "continuation/private_allocation_artifact_readback_v1/finite-raw-admission-v1/"
ROLES = json.loads(r'''{"held_producer":{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-producer-v1/produce_raw_closure.py","blob_sha":"4a68da0ee80ccdcd842eb3b3c3154e0486a04267","bytes":48955,"sha256":"f31f17d4a2d71c4b544f57a7a51b8a19ce1fdff328312a1c5ee9406ae8875478"},"held_producer_input":{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-producer-v1/producer-input.json","blob_sha":"c62d9354bc22cd86c1b8539187f58a76f267f2fe","bytes":4753,"sha256":"5a669cff194ccf38ad5dadc92d0c7838f75e17ef3309d5f68b101bc44ba3960f"},"producer":{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-admission-v1/admitted_producer.py","blob_sha":"149f57ae34c21328a371cffbc42b85c29f7c2492","bytes":55920,"sha256":"cc50111421d74bc78d5e8d16e1fefa0b94fe964f3188a6c3463aad7a2ffa5460"},"producer_input":{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-admission-v1/producer-input.json","blob_sha":"b16b0c044582c0950411c13aaf61e173bf88b057","bytes":5488,"sha256":"dc7b8ec5c35bb10a262d0075f4cc3851c4d6b9b01759b7da45e68cdc2eeacb6b"},"producer_proof":{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-admission-v1/producer-derivation.json","blob_sha":"b533f8ee3ae658f09e054f02ec5a9987cc027c69","bytes":145104,"sha256":"63f4351891af48a67b1ebd6adb1fb1f77895e50d428f9d3fb24b1b70aea6f1d6"},"actual_discovery_source":{"path":"continuation/actual_collector_terminal_recovery_v1/private-allocation-finite-discovery/eae90a77f5ea6eac2792d14bd2617c4ef98d435e/decoded-source-report.json","blob_sha":"7a34817e5dc773afb38c51cc611d1badac7a68df","bytes":20612,"sha256":"47121585195c6c01923a8423fbba4f814a9f1d6d44b7060d45bb23411ba27c53"},"actual_discovery_reader":{"path":"continuation/actual_collector_terminal_recovery_v1/private-allocation-finite-discovery/eae90a77f5ea6eac2792d14bd2617c4ef98d435e/decoded-diagnostic-report.json","blob_sha":"13c1b995de340e79a2ea082d344c0dae260f2261","bytes":841165,"sha256":"f521584eb18562dfa2fd97a41339ada421ee690c97749cabe6d74c0c75bc8226"},"actual_discovery_readback":{"path":"continuation/actual_collector_terminal_recovery_v1/private-allocation-finite-discovery/eae90a77f5ea6eac2792d14bd2617c4ef98d435e/decoded-discovery-report.json","blob_sha":"af4be9f8f58a3fa96891627595538f633c4ff0a0","bytes":40640,"sha256":"29d815fd88b3957adf5e2bc59a98c90d0588a7cb65c1c44589460596ea5a6563"}}''')
DEPENDENCIES = json.loads(r'''[{"path":".github/workflows/hia-nested-sub-allocation-qualification.yml","blob_sha":"8ffea0d7ff29024da003a6373ce1ca1aed2d682b","bytes":54322,"sha256":"155e49ca18287c9030bc47c651601a0f1a03bc7a440107bd456440fd825cee0b"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-allocation-finite-discovery/eae90a77f5ea6eac2792d14bd2617c4ef98d435e/decoded-diagnostic-report.json","blob_sha":"13c1b995de340e79a2ea082d344c0dae260f2261","bytes":841165,"sha256":"f521584eb18562dfa2fd97a41339ada421ee690c97749cabe6d74c0c75bc8226"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-allocation-finite-discovery/eae90a77f5ea6eac2792d14bd2617c4ef98d435e/decoded-discovery-report.json","blob_sha":"af4be9f8f58a3fa96891627595538f633c4ff0a0","bytes":40640,"sha256":"29d815fd88b3957adf5e2bc59a98c90d0588a7cb65c1c44589460596ea5a6563"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-allocation-finite-discovery/eae90a77f5ea6eac2792d14bd2617c4ef98d435e/decoded-source-report.json","blob_sha":"7a34817e5dc773afb38c51cc611d1badac7a68df","bytes":20612,"sha256":"47121585195c6c01923a8423fbba4f814a9f1d6d44b7060d45bb23411ba27c53"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-capacity-native/cb43218671edf7a2019cc080233ca19c671797cc/root-workflow-success-and-transport-stop.json","blob_sha":"3883ce320a88432847f51e851668a3029b18d365","bytes":7930,"sha256":"5ea8059cd874a860188eb9764a04b24ff8109d13e387c4171d8b34c19b9954bf"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-capacity-native/cb43218671edf7a2019cc080233ca19c671797cc/single-terminal-log-capture.json","blob_sha":"0076c38a71a811d1c831abb9301b45548609cf7e","bytes":1643,"sha256":"10fa41ff37633dd192d9918252ec956e60cd93748583d012da19370419f6b9c6"},{"path":"continuation/actual_collector_terminal_recovery_v1/private-capacity-native/cb43218671edf7a2019cc080233ca19c671797cc/single-terminal-log-intent.json","blob_sha":"9d287dfb2cbdcec14d3286f366f41442e23749e8","bytes":24221,"sha256":"ba396294906e74d49ff97acdf2c1f76a356481232b7331fb8fffec719f9ed8bc"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/allocation-input.json","blob_sha":"abafcb98cf10643e8412c886a85990d51e7d6e90","bytes":6543,"sha256":"963c567bcfd95facd288eca40b36fdd4258f0d754da207927aba99de3079f06c"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/gate_allocation.py","blob_sha":"21e34673d7c56523e8c8584b2bfd761d7dc50898","bytes":19230,"sha256":"9bd3a64ffd63e509f8d15ced5ee0e01132afd31b97f505363a6bf79056482197"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/admit_private_probe.py","blob_sha":"9ff99fa530b2293190a5b5f802dcf100cee1e0eb","bytes":13481,"sha256":"81ac9c9af7950839bb1be2b273484b3bdd843bc6481298110479a0a0cd120158"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/build_private_probe.py","blob_sha":"fda8aa9e11623368010d3c94aad40f4f39a36217","bytes":24450,"sha256":"7bead800f7d3758c37df2ab81d56af7da85b5d66779b4749a8a9553e3c8ebb00"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/ci-v1/supervise_private.py","blob_sha":"1a8ab71a926165915c406f60c0b7847cb451ae5b","bytes":6838,"sha256":"70fe8e441e507bdad9932a6cd0aa6df6a53040024bd76f270a1e49c55c25b9cc"},{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/run_allocation.py","blob_sha":"cdbe14ee5892e83954bc663c22c8db701cbeb3aa","bytes":31530,"sha256":"2b115c9ce93fb67a12a7b9d51f80624dcbcc369c6aa264c6c9c0f1189f52b9ca"},{"path":"continuation/f64_nested_sub_v1/native-qualification-v1/build.py","blob_sha":"dc440028090c899e1b8e338d1459c9f7df4f8a25","bytes":18393,"sha256":"e5ff0f8517c72fc2f230e6b1ca47b8da8a75ecd244ecce38db03e69a5ab6a50c"},{"path":"continuation/f64_nested_sub_v1/native-qualification-v1/fixture-input.json","blob_sha":"0d0e625000d3f7f1d1e5d5c881a6b05782caba9a","bytes":15422,"sha256":"c560fb546cd21988ba8c2d863ae036ee867dfeee006ae56911898e304f15a82b"},{"path":"continuation/f64_nested_sub_v1/native-qualification-v1/gate.py","blob_sha":"b774492f5e0fec3180d449a8fe815bb7290c8b3b","bytes":18597,"sha256":"c58a7eaf7952aff59f2d94e3459372ffdff75f8875636c01a1c0bfa203fdf1ec"},{"path":"continuation/f64_nested_sub_v1/native-qualification-v1/run.py","blob_sha":"250378247834a87912017a57c82c6a71eaa71127","bytes":23759,"sha256":"64e9a1bc4571efe3389517a13ede97fbe2a893244894ecc4f6f30e371e8eb777"},{"path":"continuation/native_failure_report_recovery_v1/optimizer30-bounded-v1/read_original_failure.py","blob_sha":"d2361bce05feb1ab92b0685086ea5f17897fcb7f","bytes":35074,"sha256":"7809709eea4e70b22d353ae884cbcf0534f2b4f8919a4aff2e33d943f3110e66"},{"path":"continuation/private_allocation_artifact_readback_v1/check_source.py","blob_sha":"bddd6713a9b3c161b58ab947c65f037408509321","bytes":10956,"sha256":"c752dcc8fb7392f08cac82b6746ff6ec4305bec8499ebba83b7dde876bb289c5"},{"path":"continuation/private_allocation_artifact_readback_v1/complete-reader-derivation.json","blob_sha":"03c98b812d1ad16b4bb87e62fa418ac6fc7df7be","bytes":80111,"sha256":"2bb996d1565dae293c1d5c0542e24a2b8fd300d52b05c72c59e9916fce86a901"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-evidence-discovery-v1/check_source.py","blob_sha":"4e44028a481c8de3548bdf7d474b787830cabc23","bytes":37372,"sha256":"90d27055447deea3a853d423e6937e63713f2ddcb8f9c44d301dad9b1c98f26a"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-evidence-discovery-v1/input.json","blob_sha":"a6b43ca27efe2c31dbb0e6adec18a0ab5b24e252","bytes":29719,"sha256":"49a7d305121da9939a9e43ab6ce49ac92c84c3cbad2fabd5dcbb91cb78a83889"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-owner-replay-design-v1/discovery-input.json","blob_sha":"15e6c47175e7bca9b74e58294c808fb6978cc6cd","bytes":29731,"sha256":"8dd792d1494781ca521f3915791133d1ec983e8ec812c5e16fcb1c7ba86641c5"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-owner-replay-v1/original-function-bodies.json","blob_sha":"3c3c1c5858765df9b07441fd74be1f481ddb0630","bytes":69698,"sha256":"66cebe3cfe3daf573e57b7ce967e09dcf2f973302781de8fc6efcae72abb5b49"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-owner-replay-v1/replay_finite.py","blob_sha":"d3dd8c391001b41aa0c75471145c4a56f1e01eef","bytes":60771,"sha256":"bfc2f33ee1c9d9071300de15a2bb56e10d0c4aeb93a2066176db244a20b11281"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-owner-replay-v1/replay-input.json","blob_sha":"fab12f14548d465e2b2188e70002f2c3f8c2362b","bytes":40309,"sha256":"28e65af5c3185a54872f9761c998ec1b0b7d958f402f3bb002a47e7d30d1b376"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-admission-v1/admitted_producer.py","blob_sha":"149f57ae34c21328a371cffbc42b85c29f7c2492","bytes":55920,"sha256":"cc50111421d74bc78d5e8d16e1fefa0b94fe964f3188a6c3463aad7a2ffa5460"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-admission-v1/producer-derivation.json","blob_sha":"b533f8ee3ae658f09e054f02ec5a9987cc027c69","bytes":145104,"sha256":"63f4351891af48a67b1ebd6adb1fb1f77895e50d428f9d3fb24b1b70aea6f1d6"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-admission-v1/producer-input.json","blob_sha":"b16b0c044582c0950411c13aaf61e173bf88b057","bytes":5488,"sha256":"dc7b8ec5c35bb10a262d0075f4cc3851c4d6b9b01759b7da45e68cdc2eeacb6b"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-producer-v1/original-prior-bounded-readback.json","blob_sha":"f962df332b2e9bc01b26b3b5972d6eb1e3cbbf80","bytes":26585,"sha256":"38aea0ab3671946754fd29a38689f8e6521bd47ee30ac064dbc5345724a995c9"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-producer-v1/produce_raw_closure.py","blob_sha":"4a68da0ee80ccdcd842eb3b3c3154e0486a04267","bytes":48955,"sha256":"f31f17d4a2d71c4b544f57a7a51b8a19ce1fdff328312a1c5ee9406ae8875478"},{"path":"continuation/private_allocation_artifact_readback_v1/finite-raw-producer-v1/producer-input.json","blob_sha":"c62d9354bc22cd86c1b8539187f58a76f267f2fe","bytes":4753,"sha256":"5a669cff194ccf38ad5dadc92d0c7838f75e17ef3309d5f68b101bc44ba3960f"},{"path":"continuation/private_allocation_artifact_readback_v1/input.json","blob_sha":"b5e1f9b2c3f28405b61253facd8910cca6506354","bytes":7210,"sha256":"3e45b963f75d9c16bcf31f49d4cd8491b8e948d754137edbfbe30903e5cf1301"},{"path":"continuation/private_allocation_artifact_readback_v1/original-artifact-metadata.json","blob_sha":"83d67aaf720f342ec6855e0db08fb712840428ea","bytes":976,"sha256":"3e1a05cfb67a5a173b3256ea08461d435c160198756cf508999bf4da17539b72"},{"path":"continuation/private_allocation_artifact_readback_v1/read_original_allocation.py","blob_sha":"745b0e55c29beaf93d78789b65ca5af34c939682","bytes":35862,"sha256":"12f141c0805c5df3508399cfc286767c54e163b5371c683c98311a53614e41a5"},{"blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"path":"tests/current_runtime_process.py","sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},{"blob_sha":"be3c2f608bea3971be3e0bd72a1322f5f64f2106","bytes":9780,"path":"tests/differentiable_view_native_review/owner_client.py","sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"},{"blob_sha":"89bae4e52991554e40824eb4abdafe2f6f9a29b7","bytes":4215,"path":"tests/differentiable_view_native_review/protocol.py","sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"},{"blob_sha":"6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e","bytes":6156,"path":"tests/rankn_tensor/observer.py","sha256":"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"},{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py","blob_sha":"dff5f44377b2885f8fa7ec3256d3b9281aa877c7","bytes":5155,"sha256":"3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605"},{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/observer.py","blob_sha":"2fa6da932ecff4e0134782bf75b88d13f0554129","bytes":4624,"sha256":"fd7153991c0453d455c222c7bf6d8fb2c517dfe2e06afa4d162d5cc66b2af76b"},{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/run.py","blob_sha":"da1b592235d3389bb39886530365674717c8e044","bytes":19680,"sha256":"3bf3a0493dad89d421a4a9fa66c20c25359e19a29df450a2681931108947ec9f"}]''')
ACTUAL_REPORTS = json.loads(r'''{"source":{"path":"continuation/actual_collector_terminal_recovery_v1/private-allocation-finite-discovery/eae90a77f5ea6eac2792d14bd2617c4ef98d435e/decoded-source-report.json","blob_sha":"7a34817e5dc773afb38c51cc611d1badac7a68df","bytes":20612,"sha256":"47121585195c6c01923a8423fbba4f814a9f1d6d44b7060d45bb23411ba27c53"},"reader":{"path":"continuation/actual_collector_terminal_recovery_v1/private-allocation-finite-discovery/eae90a77f5ea6eac2792d14bd2617c4ef98d435e/decoded-diagnostic-report.json","blob_sha":"13c1b995de340e79a2ea082d344c0dae260f2261","bytes":841165,"sha256":"f521584eb18562dfa2fd97a41339ada421ee690c97749cabe6d74c0c75bc8226"},"readback":{"path":"continuation/actual_collector_terminal_recovery_v1/private-allocation-finite-discovery/eae90a77f5ea6eac2792d14bd2617c4ef98d435e/decoded-discovery-report.json","blob_sha":"af4be9f8f58a3fa96891627595538f633c4ff0a0","bytes":40640,"sha256":"29d815fd88b3957adf5e2bc59a98c90d0588a7cb65c1c44589460596ea5a6563"}}''')

SOURCE_STATUS = "PASS_SOURCE_BOUND_RAW_CONTROLLER_SOURCE_ONLY"
RECOVERY_STATUS = "PASS_CURRENT_RAW_CAS_CLOSURE_ONLY_ORIGINAL_ADMISSION_BLOCKED"
SOURCE_SCHEMA = "heptatorch.private-allocation-current-raw-controller.source.v1"
RECOVERY_SCHEMA = "heptatorch.private-allocation-current-raw-controller.recovery.v1"

def need(condition, message):
    if not condition:
        raise ValueError("allocation raw producer: " + message)

def identity(raw):
    need(type(raw) is bytes, "whole bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def ids(pin):
    return {key:pin[key] for key in ("bytes", "sha256", "blob_sha")}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode("utf-8")

def decode(raw):
    def pairs(items):
        output = {}
        for key, value in items:
            need(key not in output, "duplicate-free original JSON")
            output[key] = value
        return output
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def relative(root, name):
    need(type(name) is str and name and "\\" not in name, "closed relative file path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix() == name
         and all(item not in (".", "..") for item in path.parts), "normalized relative file path")
    result = root.joinpath(*path.parts)
    need(result.resolve(strict=True) == result, "canonical physical file path")
    return result

def whole(path, expected=None, bound=SOURCE_CAP):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical whole input")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= bound, "bounded single-link regular file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(tuple(getattr(before, key) for key in STABLE) ==
             tuple(getattr(opened, key) for key in STABLE), "same opened original physical file")
        raw = stream.read(bound+1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole file through EOF")
        after_fd = os.fstat(stream.fileno())
    after = path.lstat()
    need(all(tuple(getattr(before, key) for key in STABLE) ==
             tuple(getattr(value, key) for key in STABLE) for value in (after_fd, after)),
         "complete stable physical read")
    pin = identity(raw)
    if expected is not None:
        need(pin == ids(expected), "whole three-identity equality")
    return raw, dict(path=str(path), identity=pin, complete_EOF=True,
                     physical={key:getattr(after, key) for key in STABLE})

def save(path, value, bound=REPORT_CAP):
    raw = value if type(value) is bytes else encode(value)
    need(len(raw) <= bound, "complete output within declared local report bound")
    path = Path(path).absolute()
    path.parent.mkdir(parents=True, exist_ok=True)
    need(path.parent.resolve(strict=True) == path.parent and not path.exists(), "fresh output file")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete file written")
        stream.flush()
        os.fsync(stream.fileno())
    checked, fact = whole(path, identity(raw), bound)
    need(checked == raw, "complete written bytes read back")
    return fact

def load_module(root, pin, raw, label):
    module = types.ModuleType(label)
    module.__file__ = str(root/pin["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), representation=repr(error),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)),
                notes=list(getattr(error, "__notes__", ())))

def emit(path):
    raw, fact = whole(path, bound=REPORT_CAP)
    if len(raw) > SOURCE_CAP:
        print(MARKER+json.dumps(dict(kind="index-only", name=path.name, identity=fact["identity"],
                                    complete_report_retained=True, partial_JSON_emitted=False),
                               sort_keys=True), flush=True)
        return
    count = (len(raw)+PART-1)//PART
    print(MARKER+json.dumps(dict(kind="begin", name=path.name, identity=fact["identity"],
                                part_count=count), sort_keys=True), flush=True)
    for ordinal in range(count):
        chunk = raw[ordinal*PART:(ordinal+1)*PART]
        print(MARKER+json.dumps(dict(kind="part", name=path.name, ordinal=ordinal, offset=ordinal*PART,
                                    identity=identity(chunk), base64=base64.b64encode(chunk).decode("ascii")),
                               sort_keys=True), flush=True)
    print(MARKER+json.dumps(dict(kind="end", name=path.name, identity=fact["identity"],
                                part_count=count), sort_keys=True), flush=True)


def invocation():
    values = {key:os.environ.get(key, "") for key in
              ("GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_SHA")}
    need(values["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and re.fullmatch(r"[1-9][0-9]*", values["GITHUB_RUN_ID"]) is not None
         and values["GITHUB_RUN_ATTEMPT"] == "1"
         and values["GITHUB_JOB"] == "recover"
         and re.fullmatch(r"[0-9a-f]{40}", values["GITHUB_SHA"]) is not None,
         "one exact first-attempt current repository/job/head context")
    need(int(values["GITHUB_RUN_ID"]) not in (51230088484, 51262525745, 51274929318),
         "current recovery is distinct from every recorded original/prior invocation")
    return dict(repository=values["GITHUB_REPOSITORY"], run_id=int(values["GITHUB_RUN_ID"]),
                run_attempt=1, job_name=values["GITHUB_JOB"], head_sha=values["GITHUB_SHA"])

def load_package(root, input_path, expected_sha256):
    input_raw, input_fact = whole(input_path)
    need(input_fact["identity"]["sha256"] == expected_sha256, "complete caller-bound input bytes")
    package = decode(input_raw)
    need(type(package) is dict and set(package) == {
        "schema", "status", "program", "source_roles", "complete_source_inputs",
        "original_target", "original_limits", "historical_usage", "initial_remaining_limits",
        "execution_protocol", "claim_boundary"}, "closed current controller input")
    need(package["schema"] == "heptatorch.private-allocation-current-raw-controller-input.v1"
         and package["status"] == "SOURCE_BOUND_CURRENT_RAW_RECOVERY_CANDIDATE"
         and package["source_roles"] == ROLES, "fixed current producer and actual complete report roles")
    program_pin = package["program"]
    need(set(program_pin) == {"path", "bytes", "sha256", "blob_sha"}
         and program_pin["path"] == PREFIX+"recover_raw.py"
         and Path(__file__).resolve(strict=True) == root/program_pin["path"],
         "one closed executing controller path")
    expected = sorted(DEPENDENCIES+[program_pin], key=lambda pin:pin["path"])
    need(package["complete_source_inputs"] == expected
         and len({pin["path"] for pin in expected}) == len(expected),
         "whole declared source closure with no missing or substituted path")
    bodies, facts, compiled = {}, [], []
    for pin in expected:
        raw, fact = whole(relative(root, pin["path"]), pin)
        bodies[pin["path"]] = raw
        facts.append(dict(pin=pin, physical_fact=fact))
        if pin["path"].endswith(".py"):
            compile(raw, str(root/pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    H = load_module(root, ROLES["held_producer"], bodies[ROLES["held_producer"]["path"]],
                    "unchanged_held_raw_producer")
    P = load_module(root, ROLES["producer"], bodies[ROLES["producer"]["path"]],
                    "fixed_current_raw_producer")
    context = P.load_context(root)
    held_manifest = decode(bodies[ROLES["held_producer_input"]["path"]])
    manifest = decode(bodies[ROLES["producer_input"]["path"]])
    H.validate_manifest(held_manifest)
    P.validate_manifest(manifest)
    need(H.ADMITTED_DISCOVERY_REPORTS is None
         and held_manifest["program"] == ROLES["held_producer"]
         and manifest["program"] == ROLES["producer"]
         and P.FIXED == H.FIXED
         and context["R"].ADMITTED_DISCOVERY_REPORTS is None
         and context["R"].ADMITTED_RAW_CLOSURE_REPORT is None,
         "all original HELD programs and admission barriers remain unchanged")
    declared = {pin["path"]:pin for pin in expected}
    for pin in list(P.FIXED.values()) + list(context["R"].FIXED.values()) + context["D"].PINS:
        need(declared.get(pin["path"]) == pin, "entire original producer/replay/discovery dependency bound")
    need(package["original_target"] == P.TARGET
         and package["original_limits"] == P.LIMITS
         and package["historical_usage"] == dict(
             attempted_selected_bytes=1704927, reserved_HTTP_response_read_bytes=35294968,
             HTTP_attempt_count=14), "original target, limits and both fixed past invocations")
    remaining = dict(P.LIMITS, max_selected_bytes=65403937,
                     max_transferred_bytes=98922760, max_requests=242)
    need(package["initial_remaining_limits"] == remaining,
         "three exact historical subtractions without changing any other cap")
    need(package["execution_protocol"] == dict(
        prior_distinct_invocations=2, current_range_file_instances=1,
        current_selection_calls=2, first_phase_selectors=111,
        first_phase_required_roles=30, first_phase_expected_complete_members=48,
        current_first_phase_recharged=True, original_reader_unchanged=True,
        original_current_cache_retained=True, all_failed_fetch_reservations_charged=True,
        no_retry=True, final_raw_selectors_only_from_current_physical_bodies=True,
        raw_input_not_predeclared=True, recovery_seconds=600, cleanup_seconds=30),
        "closed two-phase current read protocol")
    need(package["claim_boundary"] == dict(
        native_execution=False, Torch_execution=False, finite_replay=False,
        original_large_report_read=False, original_maximum_stdout_read=False,
        expected_bytes_substituted=False, original_qualification_granted=False,
        whole_original_archive_digest_verified=False, old_failure_reclassified=False,
        old_HELD_replay_admitted=False, historical_RangeFile_reuse_claimed=False),
        "closed claim boundary")
    context.update(controller_pin=program_pin, invocation=invocation())
    return dict(root=root, input_raw=input_raw, input_fact=input_fact, package=package,
                bodies=bodies, facts=facts, compiled=compiled, H=H, P=P, context=context,
                held_manifest=held_manifest, manifest=manifest)

def verify_producer_derivation(loaded):
    P, bodies = loaded["P"], loaded["bodies"]
    proof = decode(bodies[ROLES["producer_proof"]["path"]])
    before, after = bodies[ROLES["held_producer"]["path"]], bodies[ROLES["producer"]["path"]]
    need(proof["before"]["pin"] == ROLES["held_producer"]
         and proof["after"]["pin"] == ROLES["producer"]
         and proof["before"]["complete_source"].encode("utf-8") == before
         and proof["after"]["complete_source"].encode("utf-8") == after,
         "complete source-bound producer derivation inputs")
    current = before.decode("utf-8")
    edits = proof["ordered_literal_edits"]
    need(type(edits) is list and len(edits) == 15, "all fifteen closed producer edits")
    for edit in edits:
        need(current.count(edit["before"]) == 1, "one complete forward producer literal")
        current = current.replace(edit["before"], edit["after"])
    need(current.encode("utf-8") == after, "whole forward producer construction")
    for edit in reversed(edits):
        need(current.count(edit["after"]) == 1, "one complete inverse producer literal")
        current = current.replace(edit["after"], edit["before"])
    need(current.encode("utf-8") == before, "whole inverse producer construction")
    old_text, new_text = before.decode("utf-8"), after.decode("utf-8")
    old_nodes = {node.name:node for node in ast.parse(old_text).body if isinstance(node, ast.FunctionDef)}
    new_nodes = {node.name:node for node in ast.parse(new_text).body if isinstance(node, ast.FunctionDef)}
    protected = []
    for name in sorted(set(old_nodes)-{"derive", "construct", "verify"}):
        old_body = ast.get_source_segment(old_text, old_nodes[name]).encode("utf-8")
        new_body = ast.get_source_segment(new_text, new_nodes[name]).encode("utf-8")
        need(old_body == new_body, "unchanged complete original producer function "+name)
        protected.append(dict(name=name, identity=identity(old_body)))
    need(set(new_nodes)-set(old_nodes) == {"current_discovery_stage", "current_range_continuation"},
         "only two new current phase verification functions")
    old_input = decode(bodies[ROLES["held_producer_input"]["path"]])
    new_input = decode(bodies[ROLES["producer_input"]["path"]])
    need(proof["input"]["before"] == dict(pin=ROLES["held_producer_input"], value=old_input)
         and proof["input"]["after"] == dict(pin=ROLES["producer_input"], value=new_input),
         "complete physical old/new producer manifests")
    changes = proof["input"]["complete_top_level_edits"]
    need([row["key"] for row in changes] == ["status", "program", "admitted_discovery_reports", "scope"],
         "only the four explicit producer manifest fields")
    current_input = copy.deepcopy(old_input)
    for change in changes:
        need(current_input[change["key"]] == change["before"], "complete manifest forward field")
        current_input[change["key"]] = copy.deepcopy(change["after"])
    need(current_input == new_input, "complete manifest forward")
    for change in reversed(changes):
        need(current_input[change["key"]] == change["after"], "complete manifest inverse field")
        current_input[change["key"]] = copy.deepcopy(change["before"])
    need(current_input == old_input, "complete manifest inverse")
    return dict(proof=ROLES["producer_proof"], producer_literal_edits=15,
                complete_forward=True, complete_inverse=True,
                original_complete_functions_unchanged=protected,
                original_manifest_field_edits=4)


def verify_recorded_reports(loaded):
    P, context, bodies = loaded["P"], loaded["context"], loaded["bodies"]
    D, M = context["D"], context["M"]
    values = {role:decode(bodies[pin["path"]]) for role,pin in ACTUAL_REPORTS.items()}
    source, reader, readback = (values[key] for key in ("source", "reader", "readback"))
    need(source["schema"] == "heptatorch.private-allocation-finite-discovery.SOURCE.v1"
         and source["status"] == "PASS_PRIVATE_ALLOCATION_FINITE_DISCOVERY_SOURCE_ONLY"
         and source["actual_CPython"] is True and source["actual_HTTP"] is False
         and source["actual_native"] is False and source["actual_Torch"] is False
         and source["original_qualification_granted"] is False
         and source["original_full_admission_remains_blocked"] is True
         and source["error"] is None and source["whole_forward_inverse"] is True
         and source["all_source_inputs_unchanged"] is True
         and source["complete_source_inputs"] == D.PINS
         and source["whole_source_input_count"] == len(D.PINS) == 22
         and source["compiled_fixed_python_count"] == 12,
         "whole fixed actual discovery SOURCE status, closure and claim boundary")
    need(source["exact_target_controls"] == len(source["controls"]) == 18
         and source["exact_selector_controls"] == len(source["complete_selector_controls"]) == 17
         and [row["status"] for row in source["controls"]] == ["PASS"]+["PASS_REFUSAL"]*17
         and [row["status"] for row in source["complete_selector_controls"]] == ["PASS"]+["PASS_REFUSAL"]*16
         and source["selector_count"] == 111 and source["required_complete_member_count"] == 30,
         "all actual target and selector controls retained completely")
    ranges = source["complete_original_range_Zip32_Zip64_CRC_and_failed_fetch_controls"]
    need(source["original_range_controls"] == len(ranges["checks"]) == 12
         and ranges["status"] == "PASS" and ranges["actual_CPython"] is True
         and ranges["actual_HTTP"] is False and ranges["actual_native"] is False
         and [(row["case"],row["status"]) for row in ranges["checks"]] == [
             ("zip32","PASS"), ("zip64","PASS"),
             *[("invalid-range-%d"%index,"REJECTED") for index in range(6)],
             ("network-budget-before-fetch","REJECTED"),
             ("oversized-between-complete-diagnostics","PASS"),
             ("bad-crc-reserves-selected-budget-before-next-member","PASS"),
             ("failed-fetch-reservations-and-request-slots","PASS")],
         "all original twelve actual Range/ZIP/CRC records")
    need(reader["schema"] == "heptatorch.private-allocation-original-artifact-readback.v1"
         and reader["status"] == "PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED"
         and reader["error"] is None and reader["actual_native_executed"] is False
         and reader["actual_Torch"] is False and reader["original_native_reexecuted"] is False
         and reader["original_qualification_granted"] is False
         and reader["original_archive_complete_digest_verified"] is False
         and ids(reader["input"]) == ids(P.FIXED["discovery_input"])
         and reader["archive_declared_digest"] == P.TARGET["original_artifact_declared_digest"]
         and reader["archive_members"] == 67213,
         "exact whole historical bounded original reader report")
    need(readback["schema"] == "heptatorch.private-allocation-finite-discovery.readback.v1"
         and readback["status"] ==
             "PASS_COMPLETE_SMALL_ORIGINAL_MEMBERS_DISCOVERED_FULL_ADMISSION_BLOCKED"
         and readback["actual_CPython"] is True and readback["actual_HTTP"] is False
         and readback["actual_native"] is False and readback["actual_Torch"] is False
         and readback["original_qualification_granted"] is False
         and readback["original_full_admission_remains_blocked"] is True
         and readback["error"] is None and readback["all_source_inputs_unchanged"] is True
         and readback["complete_source_inputs"] == D.PINS and readback["whole_source_input_count"] == 22,
         "whole actual historical discovery readback without extending its scope")
    charged = P.ledger(reader, context["config"])
    need(charged["HTTP_attempt_count"] == 9
         and charged["reserved_HTTP_response_read_bytes"] == 19744638
         and charged["actual_archive_bytes_transferred"] == 19744629
         and charged["attempted_selected_bytes"] == charged["complete_selected_bytes"] == 1314489,
         "complete historical discovery request and member ledger")
    rows = reader["members"]
    complete = [row for row in rows if row["status"] == "COMPLETE_ORIGINAL_MEMBER"]
    absent = [row for row in rows if row["status"] == "ABSENT_IN_ORIGINAL_ARCHIVE"]
    refused = [row for row in rows if row["status"] == "NOT_READ_METADATA_BOUND"]
    need(len(rows) == 111 and len(complete) == 48 and len(absent) == 62 and len(refused) == 1
         and set(context["config"]["required_roles"]) <= {row["role"] for row in complete},
         "all actual111 selections and all30 required original small members")
    maximum = refused[0]
    need(maximum["role"] == "maximum-owner-capacity-stdout-bound"
         and maximum["original_bytes"] == 16777304 > P.MEMBER_CAP
         and maximum["attempted_member_read"] is False and maximum["complete_member_read"] is False
         and "retained" not in maximum, "maximum stdout remains unread by eighty-eight bytes")
    verification = readback["complete_discovery_verification"]
    recorded = [dict(role=row["role"], archive_path=row["archive_path"],
                     retained=row["retained"], zip_crc32=row["zip_crc32"],
                     actual_complete_local_read=True) for row in complete]
    need(verification["complete_original_reader_report"] == ids(ACTUAL_REPORTS["reader"])
         and verification["complete_original_members"] == recorded
         and verification["complete_member_count"] == 48
         and verification["complete_required_member_count"] == 30
         and verification["actual_private_process_counts"] == dict(a=17,b=17)
         and verification["complete_selected_bytes"] == verification["attempted_selected_bytes"] == 1314489
         and verification["reserved_HTTP_response_read_bytes"] == 19744638
         and verification["explicit_maximum_output_refusal"] == maximum
         and verification["original_limits"] == P.LIMITS
         and verification["original_full_admission_remains_blocked"] is True
         and all(verification[key] is False for key in (
             "original_qualification_granted", "original_gate_revalidated",
             "original_private_capacity_admission_revalidated", "original_two_cold_join_revalidated")),
         "complete recorded member/CRC table equals the historical whole reader")
    stages = [
        P.prior_stage(context),
        dict(stage="finite-discovery", original_report=P.ADMITTED_DISCOVERY_REPORTS["reader"],
             original_status=reader["status"], reader=P.FIXED["reader"], charged=charged,
             separate_original_reader_invocation=True)]
    consumed, remaining = P.remaining_limits(stages)
    need(consumed == loaded["package"]["historical_usage"]
         and remaining == loaded["package"]["initial_remaining_limits"],
         "both entire past ledgers independently produce exact remaining allowances")
    # This is a validation of a recorded ledger, not a claim that its bodies
    # have been fetched in this invocation. Current bodies are mandatory later.
    need(P.ledger(reader, dict(context["config"], limits=remaining)) == charged,
         "original ledger helper receives complete selectors and remaining limits")
    return dict(values=values, stages=stages, consumed=consumed, remaining=remaining,
                complete_member_pins=[row["retained"] for row in complete],
                maximum_stdout_refusal=maximum, current_original_member_bodies_verified=False)

def run_source_controls(loaded, output, report):
    need(not os.environ.get("GH_TOKEN"), "SOURCE has no HTTP token")
    H, P, context = loaded["H"], loaded["P"], loaded["context"]
    derivation = verify_producer_derivation(loaded)
    recorded = verify_recorded_reports(loaded)
    controls = []
    original = {}
    H.source_controls(context, loaded["held_manifest"],
                      types.SimpleNamespace(discovery_root=None, raw_recovery=None), original)
    need(original["status"] == "PASS_HELD_RAW_PRODUCER_SOURCE_ONLY"
         and original["actual_held_constructor_refusals"] == 4,
         "unchanged original four entry refusals actually executed")
    controls.extend(dict(group="original-held-entry", **row) for row in original["controls"])
    mutations = (
        ("missing-source-bound-report", lambda value:value.update(admitted_discovery_reports=None)),
        ("changed-report-identity", lambda value:value["admitted_discovery_reports"]["reader"].update(
            sha256="0"*64)),
        ("caller-supplied-final-selectors", lambda value:value.update(final_required_selectors=[])),
        ("enlarged-member-bound", lambda value:value["original_limits"].update(max_member_bytes=16777217)))
    for name, mutate in mutations:
        changed = copy.deepcopy(loaded["manifest"])
        mutate(changed)
        try:
            P.validate_manifest(changed)
        except ValueError as error:
            controls.append(dict(group="current-source-manifest", name=name, status="PASS_REFUSAL",
                                 actual_original_manifest_guard=True, HTTP_called=False,
                                 complete_error=error_record(error)))
        else:
            raise AssertionError("invalid current manifest was admitted")
    current_ranges = context["M"].selftest(P.LIMITS)
    need(current_ranges["status"] == "PASS" and len(current_ranges["checks"]) == 12,
         "all twelve unchanged Range/ZIP/CRC controls executed now")
    # The actual controls emit complete deterministic bytes at the same fixed
    # source path; the original discovery verifier requires this exact file.
    controls_raw = context["M"].encode(current_ranges)
    expected_controls = recorded["values"]["reader"]["controls"]
    need(identity(controls_raw) == ids(expected_controls),
         "fresh original twelve-control bytes match the recorded complete physical identity")
    controls_fact = save(output/"actual-original-range-controls.json", controls_raw, SOURCE_CAP)
    controls.extend(dict(group="original-range-zip-crc", name=row["case"],
                         status="PASS" if row["status"] == "PASS" else "PASS_REFUSAL",
                         complete_original_control=row) for row in current_ranges["checks"])
    controls.append(dict(group="complete-recorded-source", name="three-whole-actual-reports-and-two-ledgers",
                         status="PASS", complete_report_pins=ACTUAL_REPORTS,
                         complete_prior_stages=recorded["stages"],
                         original_member_bodies_verified_now=False))
    need(len(controls) == 21 and sum(row["status"] == "PASS" for row in controls) == 6
         and sum(row["status"] == "PASS_REFUSAL" for row in controls) == 15,
         "exact current SOURCE control population")
    report.update(status=SOURCE_STATUS, complete_controls=controls, controls_passed=21,
                  positive_controls=6, refusal_controls=15,
                  complete_original_held_controls=original,
                  complete_original_range_controls=dict(fact=controls_fact, value=current_ranges),
                  complete_producer_derivation=derivation,
                  complete_actual_report_bindings=ACTUAL_REPORTS,
                  complete_historical_stages=recorded["stages"],
                  complete_historical_usage=recorded["consumed"],
                  current_initial_allowance=recorded["remaining"],
                  maximum_stdout_refusal=recorded["maximum_stdout_refusal"],
                  actual_complete_small_population_verified=False,
                  actual_final_raw_plan_generated=False, actual_raw_closure_verified=False)
    return recorded

def require_source_report(loaded, path):
    raw, fact = whole(path, bound=REPORT_CAP)
    value = decode(raw)
    need(value["schema"] == SOURCE_SCHEMA and value["status"] == SOURCE_STATUS
         and value["mode"] == "source" and value["actual_CPython"] is True
         and value["actual_HTTP"] is False and value["actual_native"] is False
         and value["actual_Torch"] is False and value["actual_finite_replay"] is False
         and value["actual_final_raw_plan_generated"] is False
         and value["actual_complete_small_population_verified"] is False
         and value["actual_raw_closure_verified"] is False
         and value["original_qualification_granted"] is False
         and value["primary_present"] is False and value["complete_primary_error"] is None
         and value["complete_retention_errors"] == []
         and value["all_complete_source_inputs_unchanged"] is True
         and value["both_original_replay_barriers_still_None"] is True,
         "the same current fixed SOURCE process actually completed before HTTP")
    need(value["invocation"] == loaded["context"]["invocation"]
         and value["executing_controller"] == loaded["package"]["program"]
         and value["package_input"]["identity"] == loaded["input_fact"]["identity"]
         and value["complete_source_inputs"] == loaded["package"]["complete_source_inputs"]
         and value["compiled_python"] == loaded["compiled"]
         and value["compiled_python_count"] == len(loaded["compiled"])
         and value["controls_passed"] == len(value["complete_controls"]) == 21
         and value["positive_controls"] == 6 and value["refusal_controls"] == 15
         and sum(row["status"] == "PASS" for row in value["complete_controls"]) == 6
         and sum(row["status"] == "PASS_REFUSAL" for row in value["complete_controls"]) == 15,
         "complete current source/program/input/compile/control binding")
    expected_controls = [
        *[("original-held-entry", name, "PASS_REFUSAL") for name in (
            "no-actual-report", "empty-report-map", "forged-complete-report-map",
            "forged-complete-raw-admission")],
        *[("current-source-manifest", name, "PASS_REFUSAL") for name in (
            "missing-source-bound-report", "changed-report-identity",
            "caller-supplied-final-selectors", "enlarged-member-bound")],
        ("original-range-zip-crc", "zip32", "PASS"),
        ("original-range-zip-crc", "zip64", "PASS"),
        *[("original-range-zip-crc", "invalid-range-%d"%index, "PASS_REFUSAL") for index in range(6)],
        ("original-range-zip-crc", "network-budget-before-fetch", "PASS_REFUSAL"),
        ("original-range-zip-crc", "oversized-between-complete-diagnostics", "PASS"),
        ("original-range-zip-crc", "bad-crc-reserves-selected-budget-before-next-member", "PASS"),
        ("original-range-zip-crc", "failed-fetch-reservations-and-request-slots", "PASS"),
        ("complete-recorded-source", "three-whole-actual-reports-and-two-ledgers", "PASS")]
    need([(row["group"],row["name"],row["status"]) for row in value["complete_controls"]] ==
         expected_controls, "all twenty-one named actual SOURCE outcomes in exact order")
    return dict(fact=fact, value=value)

def range_snapshot(reader):
    return dict(
        complete_HTTP_range_attempts=copy.deepcopy(reader.attempts),
        complete_HTTP_range_receipts=copy.deepcopy(reader.ranges),
        requested_HTTP_range_bytes=reader.requested_bytes,
        reserved_HTTP_response_read_bytes=reader.reserved_body_bytes,
        HTTP_attempt_count=len(reader.attempts),
        actual_archive_bytes_transferred=reader.transferred,
        HTTP_budget_includes_failed_attempts=True,
        transferred_bytes_are_confirmed_successes_only=True)

def phase_delta(prefix, current):
    for key in ("complete_HTTP_range_attempts", "complete_HTTP_range_receipts"):
        need(current[key][:len(prefix[key])] == prefix[key],
             "actual current live ledger preserves its whole first-phase prefix")
    result = dict(
        complete_HTTP_range_attempts=current["complete_HTTP_range_attempts"][
            len(prefix["complete_HTTP_range_attempts"]):],
        complete_HTTP_range_receipts=current["complete_HTTP_range_receipts"][
            len(prefix["complete_HTTP_range_receipts"]):],
        HTTP_budget_includes_failed_attempts=True,
        transferred_bytes_are_confirmed_successes_only=True)
    for key in ("requested_HTTP_range_bytes", "reserved_HTTP_response_read_bytes",
                "HTTP_attempt_count", "actual_archive_bytes_transferred"):
        need(current[key] >= prefix[key], "monotone actual current range counters")
        result[key] = current[key]-prefix[key]
    return result


def base_claims():
    return dict(actual_CPython=True, actual_HTTP=False, actual_native=False, actual_Torch=False,
                actual_finite_replay=False,
                original_native_reexecuted=False, original_qualification_granted=False,
                original_archive_complete_digest_verified=False,
                original_full_admission_remains_blocked=True,
                complete_original_gate_replayed=False, complete_original_private_admission_replayed=False,
                original_large_reports_remain_unread=True, original_maximum_stdout_bytes=16777304,
                original_per_member_bound=16777216, expected_bytes_substituted=False,
                original_HELD_replay_modified=False, original_HELD_replay_admission=False,
                one_live_RangeFile_across_jobs_claimed=False, old_failure_statuses_unchanged=True)

def retain_historical_files(loaded, discovery_directory, controls_raw):
    P, context = loaded["P"], loaded["context"]
    saved = []
    for role,pin in ACTUAL_REPORTS.items():
        relative_name = P.REPORT_PATHS[role]
        raw = loaded["bodies"][pin["path"]]
        fact = save(discovery_directory/relative_name, raw, REPORT_CAP)
        need(fact["identity"] == ids(P.ADMITTED_DISCOVERY_REPORTS[role]),
             "whole immutable historical report copied without reencoding")
        saved.append(dict(role=role, historical_source_pin=pin, current_copy=fact,
                          historical_execution_not_claimed_current=True))
    raw = context["bodies"]["discovery_input"]
    fact = save(discovery_directory/"recovery"/"complete-input.json", raw, SOURCE_CAP)
    need(fact["identity"] == ids(P.FIXED["discovery_input"]), "whole fixed original discovery input")
    fact = save(discovery_directory/"recovery"/"source-controls.json", controls_raw, SOURCE_CAP)
    expected = decode(loaded["bodies"][ACTUAL_REPORTS["reader"]["path"]])["controls"]
    need(fact["identity"] == ids(expected), "fresh actual SOURCE controls retained at original verifier path")
    return saved

def fetch_current_metadata(loaded, directory, token, report):
    M, P = loaded["context"]["M"], loaded["P"]
    target = P.TARGET
    directory.mkdir(parents=True)
    pins = {}
    for role,name,endpoint in (
            ("original_run_metadata", "original-run.json",
             "/actions/runs/"+str(target["original_run"])),
            ("original_artifact_metadata", "original-artifact.json",
             "/actions/artifacts/"+str(target["original_artifact"])),
            ("original_jobs_metadata", "original-jobs.json",
             "/actions/runs/"+str(target["original_run"])+"/jobs?filter=latest&per_page=100")):
        report["actual_HTTP"] = True
        raw, value = M.api_json(target["repository"], endpoint, token)
        pins[role] = M.save(directory/name, raw)
        report.setdefault("complete_current_metadata_files", []).append(
            dict(role=role, endpoint=endpoint, pin=pins[role], complete_API_body_retained=True))
    labels = P.original_metadata_guards(loaded["context"], directory, pins, loaded["context"]["config"])
    return pins, labels

def run_recovery(loaded, args, report):
    P, context = loaded["P"], loaded["context"]
    M, D = context["M"], context["D"]
    need(args.source_report is not None, "complete same-invocation SOURCE receipt required")
    admitted_source = require_source_report(loaded, args.source_report)
    report["complete_actual_SOURCE_precondition"] = admitted_source["fact"]
    recorded = verify_recorded_reports(loaded)
    report["complete_historical_stages"] = recorded["stages"]
    report["complete_historical_usage"] = recorded["consumed"]
    report["current_initial_allowance"] = recorded["remaining"]
    report["complete_actual_report_bindings"] = ACTUAL_REPORTS
    original_controls_path = args.source_report.resolve(strict=True).parent/"actual-original-range-controls.json"
    controls_raw, controls_fact = whole(original_controls_path, recorded["values"]["reader"]["controls"])
    need(controls_fact == admitted_source["value"]["complete_original_range_controls"]["fact"]
         and decode(controls_raw) == admitted_source["value"]["complete_original_range_controls"]["value"],
         "same actual complete physical SOURCE controls, read with the same whole helper")
    token = os.environ.get("GH_TOKEN", "")
    need(bool(token), "read-only GitHub token in recovery phase only")
    discovery = args.output/"discovery"
    historical_copies = retain_historical_files(loaded, discovery, controls_raw)
    report["complete_historical_report_copies"] = historical_copies
    transport = args.output/"transport"
    metadata, labels = fetch_current_metadata(loaded, transport, token, report)
    report["complete_original_metadata_guard_labels"] = labels
    url = M.signed_artifact_url(P.TARGET["repository"], P.TARGET["original_artifact"], token)
    reader = M.RangeFile(P.TARGET["original_artifact_bytes"],
                         M.actual_fetch(url, P.TARGET["original_artifact_bytes"]), recorded["remaining"])
    # The one current object is never recreated, cleared, or given a historical
    # prefix. Its entire first-phase cache and failed reservations stay live.
    current_id = id(reader)
    report["current_range_file_instances"] = 1
    report["current_range_file_instance"] = current_id
    report["historical_RangeFile_prefix_imported"] = False
    try:
        phase = dict(
            schema="heptatorch.private-allocation-current-discovery-reread.v1",
            status="FAIL_CURRENT_COMPLETE_ORIGINAL_SMALL_MEMBERS_REREAD",
            **base_claims(), error=None, reader=P.FIXED["reader"],
            limits=recorded["remaining"], original_target=P.TARGET,
            historical_reader_report=P.ADMITTED_DISCOVERY_REPORTS["reader"],
            execution_controller=loaded["package"]["program"], invocation=context["invocation"],
            current_range_file_instance=current_id, current_range_file_instances=1,
            selected_members_calls_so_far=1, complete_original_metadata_guard_labels=labels,
            original_reader_main_executed=False, unchanged_original_selection_function_executed=True,
            complete_historical_report_copies=historical_copies, **metadata)
        phase["actual_HTTP"] = True
        primary = None
        try:
            selected = M.selected_members(reader, context["config"]["selectors"],
                                          recorded["remaining"], discovery/"recovery")
            phase.update(selected)
            present = {row["role"] for row in selected["members"]
                       if row["status"] == "COMPLETE_ORIGINAL_MEMBER"}
            need(set(context["config"]["required_roles"]) <= present,
                 "every required original current small body is complete")
            old_reader = recorded["values"]["reader"]
            need(encode(selected["members"]) == encode(old_reader["members"])
                 and selected["original_member_index"] == old_reader["original_member_index"]
                 and selected["archive_members"] == old_reader["archive_members"],
                 "all current111 member rows, CRCs and complete saved identities equal actual discovery")
            # This unchanged verifier reads each complete original body through
            # EOF and CRC. The immutable historical report remains identified
            # separately and does not supply any member bytes.
            checked = D.verify_discovery(discovery/"recovery", context["config"], M)
            need(encode(checked) ==
                 encode(recorded["values"]["readback"]["complete_discovery_verification"]),
                 "fresh physical original small files reproduce the full historical verification")
            phase["complete_current_physical_small_member_verification"] = checked
            phase["status"] = "PASS_CURRENT_COMPLETE_ORIGINAL_SMALL_MEMBERS_REREAD"
        except BaseException as error:
            primary = error
            phase["error"] = error_record(error)
            phase["selection_function_returned"] = "members" in phase
            phase["all_partial_files_retained"] = True
            phase["no_raw_phase_started"] = True
        finally:
            phase.update(range_snapshot(reader))
            phase_fact = save(args.output/"current-discovery-readback.json", phase)
            report["complete_current_small_phase"] = dict(fact=phase_fact, status=phase["status"])
        if primary is not None:
            raise primary
        report["actual_complete_small_population_verified"] = True
        prefix = range_snapshot(reader)
        constructor_directory = args.output/"constructor"
        constructor_directory.mkdir()
        constructed = dict(schema="heptatorch.private-allocation-current-raw-constructor.v1",
                           status="FAIL_CURRENT_RAW_CONSTRUCTOR", **base_claims(), error=None)
        try:
            derived = P.construct(context, loaded["manifest"],
                                  types.SimpleNamespace(output=constructor_directory,
                                                        discovery_root=discovery,
                                                        raw_recovery=None), constructed)
            need(derived["current_discovery_stage"]["charged"] ==
                 P.ledger(phase, dict(context["config"], limits=recorded["remaining"])),
                 "current first-phase actual selected and HTTP charges precede final raw plan")
        except BaseException as error:
            constructed["error"] = error_record(error)
            raise
        finally:
            report["complete_physical_raw_constructor"] = save(
                constructor_directory/"constructor-report.json", constructed)
        report["actual_final_raw_plan_generated"] = True
        report["final_raw_selector_count"] = len(derived["plan"])
        report["whole_raw_reference_bytes"] = derived["whole_raw_reference_bytes"]
        report["remaining_before_raw_phase"] = derived["remaining"]
        need(reader.limits == recorded["remaining"],
             "same live current RangeFile retains its original current aggregate allowance")
        raw_directory = args.output/"raw-recovery"
        raw_directory.mkdir()
        raw_report = dict(
            schema="heptatorch.private-allocation-current-raw-phase-readback.v1",
            status="FAIL_CURRENT_RAW_PHASE", **base_claims(), error=None,
            actual_native_executed=False, execution_controller=loaded["package"]["program"],
            invocation=context["invocation"], current_range_file_instance=current_id,
            current_range_file_instances=1, selected_members_calls_so_far=2,
            original_reader_main_executed=False, unchanged_original_selection_function_executed=True,
            limits_for_actual_raw_delta=derived["remaining"],
            live_RangeFile_aggregate_limits=recorded["remaining"],
            original_target=P.TARGET)
        raw_report["actual_HTTP"] = True
        raw_report["input"] = M.save(raw_directory/"complete-input.json", derived["input_raw"])
        raw_report["controls"] = M.save(raw_directory/"source-controls.json", controls_raw)
        for key,pin in metadata.items():
            body, unused = whole(transport/pin["path"], pin)
            raw_report[key] = M.save(raw_directory/pin["path"], body)
        primary = None
        try:
            selected = M.selected_members(reader, derived["input"]["selectors"],
                                          derived["remaining"], raw_directory)
            raw_report.update(selected)
            complete = {row["role"] for row in selected["members"]
                        if row["status"] == "COMPLETE_ORIGINAL_MEMBER"}
            need(set(derived["input"]["required_roles"]) == complete,
                 "every required original raw CAS body is completely recovered")
            raw_report["status"] = "PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED"
        except BaseException as error:
            primary = error
            raw_report["error"] = error_record(error)
            raw_report["selection_function_returned"] = "members" in raw_report
            raw_report["all_partial_files_retained"] = True
        finally:
            complete_current = range_snapshot(reader)
            raw_report.update(phase_delta(prefix, complete_current))
            raw_report["complete_current_invocation_HTTP_range_attempts"] = \
                complete_current["complete_HTTP_range_attempts"]
            raw_report["complete_current_invocation_HTTP_range_receipts"] = \
                complete_current["complete_HTTP_range_receipts"]
            raw_report["complete_current_invocation_usage"] = {
                key:complete_current[key] for key in (
                    "requested_HTTP_range_bytes", "reserved_HTTP_response_read_bytes",
                    "HTTP_attempt_count", "actual_archive_bytes_transferred")}
            raw_fact = save(raw_directory/"diagnostic-report.json", raw_report)
            report["complete_current_raw_phase"] = dict(fact=raw_fact, status=raw_report["status"])
        if primary is not None:
            raise primary
        verified = dict(schema="heptatorch.private-allocation-current-raw-verification.v1",
                        status="FAIL_CURRENT_RAW_CLOSURE", **base_claims(), error=None)
        try:
            P.verify(context, loaded["manifest"],
                     types.SimpleNamespace(output=args.output, discovery_root=discovery,
                                           raw_recovery=raw_directory), verified)
            need(verified["status"] == "PASS_COMPLETE_REQUIRED_ORIGINAL_RAW_CAS_MEMBERS_ONLY"
                 and verified["separate_bounded_reader_invocations"] == 3
                 and verified["old_HELD_replay_can_accept_this_report"] is False
                 and verified["separately_versioned_cross_run_consumer_still_required"] is True,
                 "only complete actual raw CAS closure; original qualification is still blocked")
        except BaseException as error:
            verified["error"] = error_record(error)
            raise
        finally:
            report["complete_current_raw_closure_verification"] = save(
                args.output/"raw-closure-report.json", verified)
        report.update(
            status=RECOVERY_STATUS, actual_complete_small_population_verified=True,
            actual_raw_closure_verified=True, complete_actual_stages=verified["complete_actual_stages"],
            complete_cumulative_actual_usage=verified["complete_cumulative_actual_usage"],
            complete_raw_member_count=verified["complete_raw_member_count"],
            maximum_stdout_refusal=recorded["maximum_stdout_refusal"],
            old_HELD_replay_can_accept_this_report=False,
            separately_versioned_cross_run_consumer_still_required=True)
    finally:
        report["complete_current_invocation_range_ledger"] = range_snapshot(reader)
        reader.close()
        need(reader.closed, "current original RangeFile actually closed")
        report["current_range_file_closed_after_both_phases_or_failure"] = True


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--mode", choices=("source", "recover"), required=True)
    parser.add_argument("--source-report", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "exact isolated CPython3.12 with assertions")
    root = args.repository.resolve(strict=True)
    args.input = args.input.absolute()
    need(root in args.input.parents and args.input.resolve(strict=True) == args.input,
         "fixed physical controller input inside the repository")
    args.output = args.output.absolute()
    need(args.output.resolve() == args.output and not args.output.exists()
         and args.output != root and root not in args.output.parents,
         "fresh controller output outside the repository")
    args.output.mkdir(parents=True)
    report = dict(schema=SOURCE_SCHEMA if args.mode == "source" else RECOVERY_SCHEMA,
                  mode=args.mode, status="FAIL_SOURCE_BOUND_CURRENT_RAW_CONTROLLER",
                  **base_claims(), primary_present=False, complete_primary_error=None,
                  complete_retention_errors=[], actual_final_raw_plan_generated=False,
                  actual_complete_small_population_verified=False, actual_raw_closure_verified=False)
    loaded, primary = None, None
    try:
        loaded = load_package(root, args.input, args.input_sha256)
        report.update(invocation=loaded["context"]["invocation"],
                      executing_controller=loaded["package"]["program"],
                      package_input=loaded["input_fact"],
                      complete_source_inputs=loaded["package"]["complete_source_inputs"],
                      complete_source_physical_readbacks=loaded["facts"],
                      compiled_python=loaded["compiled"], compiled_python_count=len(loaded["compiled"]),
                      original_read_only_functions=loaded["context"]["unchanged_bodies"])
        if args.mode == "source":
            need(args.source_report is None, "SOURCE does not consume a forged successful SOURCE receipt")
            run_source_controls(loaded, args.output, report)
        else:
            run_recovery(loaded, args, report)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_primary_error"] = error_record(error)
    finally:
        if loaded is not None:
            try:
                for pin in loaded["package"]["complete_source_inputs"]:
                    checked, unused = whole(root/pin["path"], pin)
                    need(checked == loaded["bodies"][pin["path"]],
                         "every complete fixed input remains physically unchanged")
                checked, unused = whole(args.input, loaded["input_fact"]["identity"])
                need(checked == loaded["input_raw"], "whole fixed controller input unchanged")
                context = loaded["context"]
                need(loaded["H"].ADMITTED_DISCOVERY_REPORTS is None
                     and context["R"].ADMITTED_DISCOVERY_REPORTS is None
                     and context["R"].ADMITTED_RAW_CLOSURE_REPORT is None,
                     "all original unadmitted source barriers remain None")
                report["all_complete_source_inputs_unchanged"] = True
                report["both_original_replay_barriers_still_None"] = True
            except BaseException as error:
                report["complete_retention_errors"].append(
                    dict(stage="final-whole-source-and-barrier-readback", complete_error=error_record(error)))
                if primary is None:
                    primary = error
                    report["primary_present"] = True
                    report["complete_primary_error"] = error_record(error)
                report["status"] = "FAIL_COMPLETE_SOURCE_RETENTION"
        if primary is not None and report["status"] in (SOURCE_STATUS, RECOVERY_STATUS):
            report["status"] = "FAIL_SOURCE_BOUND_CURRENT_RAW_CONTROLLER"
        name = "source-report.json" if args.mode == "source" else "recovery-report.json"
        target = args.output/name
        save(target, report)
        emit(target)
    if primary is not None:
        raise primary

if __name__ == "__main__":
    main()
