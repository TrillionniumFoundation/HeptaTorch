#!/usr/bin/env python3
"""Run the NLL4403 final stage and the same eight original SOURCE stages.

The PNLL ->70a4 ->5012 ->2025 parent path and both complete historical reports
remain explicit. All physical reads, checks, nine stages,600 seconds,
parse/CFG/Pool scoped reuse, failure retention and qualification gates remain.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import os
import signal
import stat
import sys
import time
import traceback
import types
import weakref
from pathlib import Path

PREFIX = "continuation/main64_scalar_identity_reuse_source_v1/source-cascade-v1"
SCHEMA = "heptatorch.main64-final-source-cascade.input.v1"
PROFILE = "main64-nll-public-api-nine-source-stages-v1"
READ_STATUS = "PASS_COMPLETE_STOPPED_NINE_SOURCE_STAGES"
SAVED_STATUS = "PASS_SAVED_NINE_SOURCE_STAGES_REQUIRING_INDEPENDENT_BATCH_READ"
BASE_DIRS = ("main-recovery", "source", "client", "adamw", "fourteen", "conv")
NAMES = ("remaining", "parameters", "pool", "dropout", "gather",
         "pure-shrink", "batchnorm", "closed-round", "shared-ua-entry")
STAGE_ROWS = (
    {"name":"remaining","program":{"path":"continuation/main_f32_current86_remaining_cfg_v1/apply_source.py","blob_sha":"eabcb25c676c03535db91400e45ac8ea2a32974b","bytes":26626,"sha256":"1244168f052cc2ddb675bfabebb748d73614a2d215eacc897c2723333cda213c"},"input":{"path":"continuation/main_f32_current86_remaining_cfg_v1/input.json","blob_sha":"3c4e59b2ab46ae818df1dabb2390182c11b3c6c0","bytes":156111,"sha256":"96caaa3adf87f58716359f64017ff759672db311709c734269f776dcc1ef36f1"},"ready":{"blob_sha":"fc4c81c5f37ceab6896659ae4ed8615d889f68c3","bytes":344558,"path":"continuation/main_f32_current86_remaining_cfg_v1/READY-source.json","sha256":"7c9ee1f6e141b75bf6fc56c2c2549de744922b0cfdc7154356bd3c38cf7cd34f"},"profile":"main-f32-current86-adamw-fourteen-conv-remaining-cfg9-public-source-v1","read_status":"PASS_COMPLETE_STOPPED_REMAINING_CFG_PUBLIC_SOURCE_READBACK"},
    {"name":"parameters","program":{"path":"continuation/main_f32_current86_conv_parameters_v1/apply_source.py","blob_sha":"627df7bc715cf43a6cfef098e65c0136b440b842","bytes":34773,"sha256":"883f6e957b9ecce418ae666a14af530f491b280eaaf613bc2acc22b661424a35"},"input":{"path":"continuation/main_f32_current86_conv_parameters_v1/input.json","blob_sha":"a18ec8c5267a73e1429869783f2bbb9c76ab1955","bytes":170364,"sha256":"4fb70539cc5242fd172455e9d6e78ae06c293f106717fc61e51280bd17b89808"},"ready":{"blob_sha":"e2721883a533a7c0657c8d3c9e2fc24b5174b64a","bytes":134186,"path":"continuation/main_f32_current86_conv_parameters_v1/READY-source.json","sha256":"2621411b8c01d3fd7918b98bb8568adf96ebda1e0fd3a1fe4dd4c30156ae2819"},"profile":"main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-public-source-v1","read_status":"PASS_COMPLETE_STOPPED_CONV_PARAMETERS_PUBLIC_SOURCE_READBACK"},
    {"name":"pool","program":{"path":"continuation/main_f32_current86_pool_rank4_v1/apply_source.py","blob_sha":"b900406b0847ab4f51cd2900111c79051903d7d3","bytes":32309,"sha256":"d64f789f789c23dd0e1e46576226f9fa0426d12f77805067d48092953d8e3688"},"input":{"path":"continuation/main_f32_current86_pool_rank4_v1/input.json","blob_sha":"c69aa8b9d53cd3925867ffa8ce5bb47ec3d063f3","bytes":180025,"sha256":"41107169f664e6539db01165aff77f2d1f7842895c85288dad08ec8d22f13fc0"},"ready":{"path":"continuation/main_f32_current86_pool_rank4_v1/READY-source.json","blob_sha":"495ffad52bbd6201bbc77d133fc14e1f95f11e7b","bytes":243164,"sha256":"df707a7a22b432793413dc16d3552c89ae6333116657a400da684b668c630d5f"},"profile":"main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-pool-rank4-public-source-v1","read_status":"PASS_COMPLETE_STOPPED_POOL_RANK4_PUBLIC_SOURCE_READBACK"},
    {"name":"dropout","program":{"path":"continuation/main_f32_current86_dropout_indexedadd_cfg_v1/apply_source.py","blob_sha":"ae8517d995305ec0594ce6b7765e437d5de08fc5","bytes":34561,"sha256":"cb052b981700143ec10b03aa9550f7b4fd4c280dfc3289cdd17f808d74edc79b"},"input":{"path":"continuation/main_f32_current86_dropout_indexedadd_cfg_v1/input.json","blob_sha":"64fce8f744c6ac36ccfafdf43939fac3334717f7","bytes":190363,"sha256":"cabff6472327ab775cbfcdc36fc1df7bb351eb28a14fc3f44234f1cbca5694e7"},"ready":{"path":"continuation/main_f32_current86_dropout_indexedadd_cfg_v1/READY-source.json","blob_sha":"f05faa4e1c09da82f1eebf1053b5101490e0cf82","bytes":68378,"sha256":"ae610be19c33fc63c9755ba37f8a778e7dd1af192a2ecc74582b5d5481ba9b38"},"profile":"main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-pool-rank4-dropout-indexedadd-public-source-v1","read_status":"PASS_COMPLETE_STOPPED_DROPOUT_INDEXEDADD_CFG_PUBLIC_SOURCE_READBACK"},
    {"name":"gather","program":{"path":"continuation/main_f32_current86_gather_concat_v1/apply_source.py","blob_sha":"31883bf7bfcdb71136472f6a556fd78068712080","bytes":35859,"sha256":"4010363bb9402bff76e6e5e41bad07ee6fbe402270e73cdec81c0610de28e1bc"},"input":{"path":"continuation/main_f32_current86_gather_concat_v1/input.json","blob_sha":"95fec72c3f9d854caca8d6d8f67ff0749b5fe967","bytes":204678,"sha256":"8548b421f9b146fea6c423b14ccf3e180bbe1aa070c90653e3c2cf0b1bb67ad3"},"ready":{"path":"continuation/main_f32_current86_gather_concat_v1/READY-source.json","blob_sha":"c5e1ab72fd111825caae2ec3c41517856e598072","bytes":224649,"sha256":"c35982c0208b3a7bfca9ca152e2144d230f47ef4857c106ce614468f461628fd"},"profile":"main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-pool-rank4-dropout-indexedadd-gather-concat-public-source-v1","read_status":"PASS_COMPLETE_STOPPED_GATHER_CONCAT_PUBLIC_SOURCE_READBACK"},
    {"name":"pure-shrink","program":{"path":"continuation/main_f32_current86_pure_shrink_v1/apply_source.py","blob_sha":"1110a4c6e16eab3b5c9a04fd8f0321432ae4273e","bytes":42033,"sha256":"62c7aede5e7df4124ca2c1796fb46e81a744719f357ce3af5cf596e1d5013a59"},"input":{"path":"continuation/main_f32_current86_pure_shrink_v1/input.json","blob_sha":"bc85bd451e699190d423ef1395f67794583f6adb","bytes":233940,"sha256":"43a258c922b2474cae35eb317d38b7cf3e49977aff8704eb6984729938c2680d"},"ready":{"path":"continuation/main_f32_current86_pure_shrink_v1/READY-source.json","blob_sha":"79eb874d22733eb8e16394a21afd961b22ba9f90","bytes":262201,"sha256":"edfebafc135c2a617421038c4fa89ec8d6e5ead226ad7d3bf717eb9730c2addf"},"profile":"main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-pool-rank4-dropout-indexedadd-gather-concat-pure-shrink-public-source-v1","read_status":"PASS_COMPLETE_STOPPED_PURE_SHRINK_PUBLIC_SOURCE_READBACK"},
    {"name":"batchnorm","program":{"path":"continuation/main_f32_current86_batchnorm_cfg_v1/apply_source.py","blob_sha":"378cd90d4cf8f9bbd9423550ad1a5bdd5b426206","bytes":38530,"sha256":"a25b6df9dc79d02af89f97153e0cf8e1e118f5f6c8a87f928ec3fc59ac9b612b"},"input":{"path":"continuation/main_f32_current86_batchnorm_cfg_v1/input.json","blob_sha":"9cd624a843e06b900e4c9d05020efba3f93ebbb0","bytes":247012,"sha256":"6049d164de744e526f3b1fc39cc445e825216ad65b942a811f4ac34bdd5a71b9"},"ready":{"path":"continuation/main_f32_current86_batchnorm_cfg_v1/READY-source.json","blob_sha":"54e368a9388c278418cdc5e4e702dae6452bf50d","bytes":294358,"sha256":"097407ba4f1ce38f2dab070839649b60e3b8a6c0048302da88f6076502d33fff"},"profile":"main-f32-current86-adamw-fourteen-conv-remaining-cfg9-parameters-pool-rank4-dropout-indexedadd-gather-concat-pure-shrink-batchnorm-public-source-v1","read_status":"PASS_COMPLETE_STOPPED_BATCHNORM_CFG_PUBLIC_SOURCE_READBACK"},
    {"name":"closed-round","program":{"path":"continuation/main_f32_current86_closed_round_v1/apply_source.py","blob_sha":"2025a0a878120c2ff452cd54b8714924f64aac78","bytes":49576,"sha256":"5eb6fe312cbbe4c7acded9cf5e47323b81565b6952ffd66af767c29dcf1e773c"},"input":{"path":"continuation/main_f32_current86_closed_round_v1/input.json","blob_sha":"9c4bfeb5ad9f79663e0a5ae1593a5a800f829451","bytes":263428,"sha256":"c693a8d5b98a6511db6bb2002fba427d45651a1520f4f0886afab2fd8b07199d"},"ready":{"path":"continuation/main_f32_current86_closed_round_v1/READY-source.json","blob_sha":"46a36ed19fce903fdd2eebb590e70d1448e9ae67","bytes":594943,"sha256":"ddc83207a6c773e0ba98c6a26a57ede90dadb3d0e36ad286313bfc630852500e"},"profile":"main-f32-current86-after-batchnorm-closed4-round3-public-source-v1","read_status":"PASS_COMPLETE_STOPPED_CLOSED_ROUND_PUBLIC_SOURCE_READBACK"},
    {"name":"shared-ua-entry","program":{"path":"continuation/main64_scalar_identity_reuse_source_v1/production-v1/apply_source.py","blob_sha":"45b36e76cef345ed04c8905a4a964c90f6cdea66","bytes":91802,"sha256":"a92db8025f7d7f6ce357e4d2bc93c352ac3d8778d61a812faf9107f1d5e10dd5"},"input":{"path":"continuation/main64_scalar_identity_reuse_source_v1/production-v1/input.json","blob_sha":"6196944104c0db1e2f311a50b35c4554e9de770e","bytes":387823,"sha256":"bfabb5b088f89737fe0692dfe775849ff3cd6f1d0c8519523974ac7531e283f5"},"ready":{"path":"continuation/main64_scalar_identity_reuse_source_v1/production-v1/READY-source.json","blob_sha":"734b28714c44ddc62e4eac8f1c1cac5aacff6f90","bytes":64577,"sha256":"e0b5b415fd03cba4eec86ebc894f0cfe08275d91b2db25b97fdf3430d032eb15"},"profile":"main64-nll-public-api-source-v1","read_status":"PASS_COMPLETE_STOPPED_NLL_PUBLIC_API_SOURCE_READBACK"},
)
RETAINED_FOUR_COMPONENT = {"name":"shared-ua-entry","program":{"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/apply_source.py","blob_sha":"70a4de8992437a436473fbb04580b8385ef3e242","bytes":53265,"sha256":"bd562dc3d4f4fb63d38129fcf393580030970c42f12674550008137fb920c989"},"input":{"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/input.json","blob_sha":"67e25af8816efbea0dadfa3ebdf8d6d8a1870e6a","bytes":324959,"sha256":"45b860969ceca83e76a42411d54cca09a76a007b406d562e1c183e07accba6eb"},"ready":{"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/READY-source.json","blob_sha":"45220a4360d1ba3adb992fa38da56f5ec2880e35","bytes":434875,"sha256":"72a231ffcec457140fe372a8c4db6abe72e300ae962eac08003e466f317e5890"},"profile":"main64-bn-nll-gather-affine-source-v1","read_status":"PASS_COMPLETE_STOPPED_BN_NLL_GATHER_AFFINE_PUBLIC_SOURCE_READBACK"}
RETAINED_SHARED_UA = {"name":"shared-ua-entry","program":{"path":"continuation/main64_shared_ua_entry_source_v1/apply_source.py","blob_sha":"5012e8c603ad20c51630bba4ea1c6d50bce9e1b0","bytes":43636,"sha256":"5a4487471673105366cacffc8942aa52cc87952317edadb9d2f88d42b7949dc0"},"input":{"path":"continuation/main64_shared_ua_entry_source_v1/input.json","blob_sha":"47bbc3de77ce5a6e600480b157fb3cd6ae500159","bytes":271683,"sha256":"f94ab2f1974d00cab65989242d396d9e7e0ce76918c4da437893ad35f211dca7"},"ready":{"path":"continuation/main64_shared_ua_entry_source_v1/READY-source.json","blob_sha":"e39664da273c8922cd707f7cccf188979a599d0e","bytes":972973,"sha256":"748bbdbbe54f8b16134d608169c3df53acc1ebfd088f0bd669fb7c2d82ea7cc2"},"profile":"main64-shared-ua-entry-public-source-v1","read_status":"PASS_COMPLETE_STOPPED_SHARED_UA_ENTRY_PUBLIC_SOURCE_READBACK"}
HISTORY_BASENAME = "shared-ua-entry-4397-history"
PARENT4400_HISTORY_BASENAME = "nll-public-4400-history"
BASE_CONV = {"program":{"path":"continuation/main_f32_current86_conv_pair_v1/apply_source.py","blob_sha":"9dea68c5feca74221d97c73ff7fb2b1a7965de8f","bytes":33106,"sha256":"5dce70cbdb64ce0af56028d17129611a8c2abda543e902a6201a3ef387a5dd39"},"input":{"path":"continuation/main_f32_current86_conv_pair_v1/input.json","blob_sha":"94dcf6ee8bb0e09692a4560fb4c069ad2f94d410","bytes":140447,"sha256":"0739604b411e0e2d2c0e9b93403347794df7c35775feab19843046e785ef527b"},"ready":{"path":"continuation/main_f32_current86_conv_pair_v1/READY-source.json","blob_sha":"be977fedbd582d609342e8533aadf14b12efaf96","bytes":296305,"sha256":"a5c819fc2efdeab7ce7407990038044e5a6364e29ad3ef575555307ced29d799"}}
ORIGINAL_LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
CAP_SECONDS = 600
PARSE_REUSE = {"path":"continuation/main64_source_batch_aggregate_parse_reuse_v1/exact_unit_parse.py","blob_sha":"7c05cca688e98234554c91610fbad6c5aa3a280b","bytes":7962,"sha256":"ce0367708c73b264dff2f642fb34d1344d2fa3f7daabce369134a1cf7d1d2dcf"}
CFG_REUSE = {"path": "continuation/main64_source_batch_cfg_lexical_reuse_v1/exact_cfg_lexemes.py", "blob_sha": "79602e773a936481f3710c69b97e50456a61d54c", "bytes": 14844, "sha256": "fab93a7daf4af0a91330e77a02a8b0911c823355fc94362163158c2c4cc4033c"}
POOL_REUSE = {"path": "continuation/main64_source_batch_pool_dominators_hoist_v1/scoped-module-v1/pool_dominators.py", "blob_sha": "a1877c24ac4df04b8ed66e7db03fc206f1485af1", "bytes": 13611, "sha256": "a57c4cd27019e449cdae33170572a01c86e2515af3a2e5167bb132878fc030b1"}
LOCAL_COMPUTATIONS = {"path":"continuation/main64_source_batch_local_compute_reuse_v1/local_computations.py","blob_sha":"8251c10415c2c1c2e8f9eb3e44cab79c25c02271","bytes":11441,"sha256":"c9336c039c9e9dbe41000925914cf6ce46386e6a998fa813963a751ae1f27cd4"}
FOURTEEN_TOKENS = {"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/scoped_fourteen_call_tokens.py","blob_sha":"ada50aff9bd477e25509ab198a1840ed0af9ff45","bytes":10012,"sha256":"6b236f86812013205697e92dfa427e2974686c74e2462ad1a74096d1d14535f8"}
FOURTEEN_TOKEN_SOURCE = {"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/candidate/fourteen_forward_source.py","blob_sha":"0bcc8c36b0ef321cbd716d5fb3b1b6a80e029de9","bytes":26718,"sha256":"ac2374aa8c2daa1d88bebfc8c4a1a2412ca821f4c0b66bdb236f20e9552842e9"}

LOCAL_IDENTITY_CSE = {"path":"continuation/main64_source_same_read_identity_cse_v1/scoped_local_identities.py","blob_sha":"471f28e43a003da3dce3ab2bb5cad3d14c41527c","bytes":8684,"sha256":"2d102b19abd199045ad8b9aaa202154d881b91940fe5e3550448f2244a03f2ce"}
LOCAL_IDENTITY_CANDIDATES = (
    {"path":"continuation/main64_source_same_read_identity_cse_v1/candidate/batchnorm_apply_source.py","blob_sha":"804a067f2ed52be812b64330a383b1f2f1b51e06","bytes":38584,"sha256":"b709c6aa86860946247feb731fb918355d6a709d0bd90855ee303e478cd2e362"},
    {"path":"continuation/main64_source_same_read_identity_cse_v1/candidate/pure-shrink_apply_source.py","blob_sha":"17c2d736fffae50e101813c5e596d4371482d263","bytes":42087,"sha256":"e62ca083b6e21848838d56d4806a124aa7da31d21217e47e255a55ad352e7424"},
)

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw

def module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def require_bound():
    require(len(STAGE_ROWS) == 9 and all(isinstance(row, dict) for row in STAGE_ROWS),
            "actual sealed nine-stage SOURCE producer rows are required")
    require(tuple(row["name"] for row in STAGE_ROWS) == NAMES,
            "fixed ordered nine-stage SOURCE domain")
    for row in (*STAGE_ROWS, BASE_CONV):
        for name in ("program", "input", "ready"):
            pin = row[name]
            require(isinstance(pin, dict)
                    and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                    and type(pin["bytes"]) is int and pin["bytes"] > 0,
                    "complete fixed program/input/READY identities")


@contextlib.contextmanager
def deadline():
    old_handler = signal.getsignal(signal.SIGALRM)
    old_timer = signal.getitimer(signal.ITIMER_REAL)
    require(old_timer == (0.0, 0.0), "no existing timer may be displaced")
    began = time.monotonic()
    expired = False

    def alarm_expired(signum, frame):
        nonlocal expired
        expired = True
        raise TimeoutError("complete SOURCE batch exceeded its 600-second process cap")

    signal.signal(signal.SIGALRM, alarm_expired)
    try:
        signal.setitimer(signal.ITIMER_REAL, CAP_SECONDS)
        yield
        if expired or time.monotonic() - began >= CAP_SECONDS:
            raise TimeoutError("SOURCE deadline remains failed after any caught alarm")
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0.0)
        signal.signal(signal.SIGALRM, old_handler)
        signal.setitimer(signal.ITIMER_REAL, *old_timer)


def bind(repository, input_path, input_sha256):
    require_bound()
    require(sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode
            and not sys.flags.optimize,
            "actual CPython3.12 -I -S -B with assertions enabled")
    root = Path(repository).resolve(strict=True)
    last = STAGE_ROWS[-1]
    path = root / last["program"]["path"]
    S = module(initial_read(path, last["program"]), path, "final_shared_ua_SOURCE")
    final_binding = S.bind(root, root / last["input"]["path"], last["input"]["sha256"])
    require(len(final_binding) == 6 and final_binding[0] == root,
            "complete original six-slot final SOURCE binding")
    R = final_binding[2]
    require(R.same(R.LIMITS, ORIGINAL_LIMITS) and len(R.LIMITS) == 14,
            "all original fourteen limits")
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"), "fixed complete batch input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "whole batch input SHA")
    I = R.decode(raw)
    require(set(I) == {"schema", "profile", "program", "files", "file_count",
                       "python_count", "full_file_bytes", "stage_rows", "base_conv",
                       "original14_limits", "process_seconds", "qualification"},
            "exact fixed SOURCE batch input fields")
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and R.same(I["stage_rows"], list(STAGE_ROWS))
            and R.same(I["base_conv"], BASE_CONV)
            and R.same(I["original14_limits"], ORIGINAL_LIMITS)
            and I["process_seconds"] == CAP_SECONDS,
            "whole fixed ordered stages, base SOURCE, limits and process cap")
    require(R.same(I["qualification"], {
                "actual_batch_runtime_measured": False,
                "cold_build_executed": False, "native_executed": False,
                "Torch_executed": False, "numerical_qualification": False,
                "compatibility_qualification": False, "qualification_transferred": False}),
            "SOURCE-only design qualification")
    stages = []
    current_binding = final_binding
    for index in range(8, -1, -1):
        row = STAGE_ROWS[index]
        require(len(current_binding) == 6 and current_binding[0] == root
                and current_binding[2] is R
                and R.same(current_binding[4]["program"], row["program"])
                and Path(S.__file__).resolve(strict=True) == root / row["program"]["path"],
                "every original bound SOURCE module and complete input")
        R.complete(root / row["program"]["path"], row["program"])
        _, fact = R.complete(root / row["input"]["path"], row["input"])
        require(R.same(fact, current_binding[5]), "original complete stage input custody")
        R.complete(root / row["ready"]["path"], row["ready"])
        parent = BASE_CONV if index == 0 else STAGE_ROWS[index - 1]
        if index == 8:
            require(R.same(S.PARENT, RETAINED_FOUR_COMPONENT["program"])
                    and R.same(S.PARENT_INPUT, RETAINED_FOUR_COMPONENT["input"])
                    and R.same(S.PARENT_READY, RETAINED_FOUR_COMPONENT["ready"])
                    and S.PROFILE == row["profile"]
                    and callable(S.run_stage) and callable(S.read_stage),
                    "actual NLL successor and complete retained SOURCE4400 parent")
            four_S, four_binding = current_binding[1], current_binding[3]
            require(len(four_binding) == 6 and four_binding[0] == root
                    and four_binding[2] is R
                    and R.same(four_binding[4]["program"], RETAINED_FOUR_COMPONENT["program"])
                    and Path(four_S.__file__).resolve(strict=True)
                        == root / RETAINED_FOUR_COMPONENT["program"]["path"],
                    "real six-slot retained70a4 module and original utility")
            R.complete(root / RETAINED_FOUR_COMPONENT["program"]["path"],
                       RETAINED_FOUR_COMPONENT["program"])
            _, four_fact = R.complete(root / RETAINED_FOUR_COMPONENT["input"]["path"],
                                      RETAINED_FOUR_COMPONENT["input"])
            require(R.same(four_fact, four_binding[5]),
                    "whole retained SOURCE4400 input custody")
            R.complete(root / RETAINED_FOUR_COMPONENT["ready"]["path"],
                       RETAINED_FOUR_COMPONENT["ready"])
            require(R.same(four_S.PARENT, RETAINED_SHARED_UA["program"])
                    and R.same(four_S.PARENT_INPUT, RETAINED_SHARED_UA["input"])
                    and R.same(four_S.PARENT_READY, RETAINED_SHARED_UA["ready"])
                    and four_S.PROFILE == RETAINED_FOUR_COMPONENT["profile"]
                    and callable(four_S.run_stage) and callable(four_S.read_stage),
                    "unchanged SOURCE4400 to retained5012 parent edge")
            retained_S, retained_binding = four_binding[1], four_binding[3]
            require(len(retained_binding) == 6 and retained_binding[0] == root
                    and retained_binding[2] is R
                    and R.same(retained_binding[4]["program"], RETAINED_SHARED_UA["program"])
                    and Path(retained_S.__file__).resolve(strict=True)
                        == root / RETAINED_SHARED_UA["program"]["path"],
                    "real six-slot retained5012 module and original utility")
            R.complete(root / RETAINED_SHARED_UA["program"]["path"],
                       RETAINED_SHARED_UA["program"])
            _, retained_fact = R.complete(root / RETAINED_SHARED_UA["input"]["path"],
                                          RETAINED_SHARED_UA["input"])
            require(R.same(retained_fact, retained_binding[5]),
                    "whole retained shared-UA input custody")
            R.complete(root / RETAINED_SHARED_UA["ready"]["path"],
                       RETAINED_SHARED_UA["ready"])
            require(R.same(retained_S.PARENT, parent["program"])
                    and R.same(retained_S.PARENT_INPUT, parent["input"])
                    and retained_S.PROFILE == RETAINED_SHARED_UA["profile"],
                    "unchanged original shared-UA to closed-round parent edge")
            next_module, next_binding = retained_binding[1], retained_binding[3]
        else:
            require(R.same(S.PARENT, parent["program"])
                    and R.same(S.PARENT_INPUT, parent["input"])
                    and S.PROFILE == row["profile"],
                    "exact original adjacent SOURCE stage")
            next_module, next_binding = current_binding[1], current_binding[3]
        stages.append((row, S, current_binding))
        S, current_binding = next_module, next_binding
    stages.reverse()
    require(len(current_binding) == 6 and current_binding[0] == root
            and R.same(current_binding[4]["program"], BASE_CONV["program"]),
            "the original Conv SOURCE is the unchanged batch parent")
    R.complete(root / BASE_CONV["program"]["path"], BASE_CONV["program"])
    _, base_input_fact = R.complete(root / BASE_CONV["input"]["path"], BASE_CONV["input"])
    require(R.same(base_input_fact, current_binding[5]), "whole original Conv input custody")
    R.complete(root / BASE_CONV["ready"]["path"], BASE_CONV["ready"])
    expected = {}

    def add(pin):
        prior = expected.get(pin["path"])
        require(prior is None or R.same(prior, pin), "single whole runtime identity per path")
        expected[pin["path"]] = pin

    for pin in final_binding[4]["files"]:
        add(pin)
    for row in (*STAGE_ROWS, RETAINED_FOUR_COMPONENT, RETAINED_SHARED_UA, BASE_CONV):
        for name in ("program", "input", "ready"):
            add(row[name])
    add(I["program"])
    add(PARSE_REUSE)
    add(CFG_REUSE)
    add(POOL_REUSE)
    add(LOCAL_COMPUTATIONS)
    add(FOURTEEN_TOKENS)
    add(FOURTEEN_TOKEN_SOURCE)
    add(LOCAL_IDENTITY_CSE)
    for pin in LOCAL_IDENTITY_CANDIDATES:
        add(pin)
    require([pin["path"] for pin in I["files"]] == sorted(expected)
            and all(R.same(pin, expected[pin["path"]]) for pin in I["files"])
            and len(I["files"]) == I["file_count"]
            and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"],
            "complete fixed final-runtime and all original SOURCE-input union")
    compiled = 0
    for pin in I["files"]:
        path = R.relative(root, pin["path"])
        raw, _ = R.complete(path, pin)
        if pin["path"].endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            compiled += 1
    require(compiled == I["python_count"], "every whole declared Python file compiled")
    require(R.relative(root, I["program"]["path"]) == Path(__file__).resolve(strict=True),
            "fixed executing whole SOURCE batch")
    return root, R, I, input_fact, tuple(stages)


def scope_paths(bound, scope, output):
    root, R = bound[:2]
    require(scope.is_dir() and not scope.is_symlink()
            and scope == scope.resolve(strict=True)
            and scope != root and scope not in root.parents and root not in scope.parents,
            "independent physical cold scope")
    require(output == scope / "source-cascade" and not output.is_symlink(),
            "one fixed independent batch-report directory")
    names = BASE_DIRS + NAMES + ("source-cascade",)
    paths = {name: R.relative(scope, name) for name in names}
    require(len(set(paths.values())) == len(names), "all SOURCE roots are distinct")
    for name in BASE_DIRS:
        path = paths[name]
        require(path.is_dir() and not path.is_symlink()
                and path == path.resolve(strict=True),
                "complete physical original parent directory: " + name)
    return paths


def stage_arguments(bound, scope, output, index):
    paths = scope_paths(bound, scope, output)
    previous = [paths[name] for name in BASE_DIRS + NAMES[:index]]
    for path in previous:
        require(path.is_dir() and not path.is_symlink()
                and path == path.resolve(strict=True), "actual physical stage predecessor")
    return (*bound[4][index][2], *previous, paths[NAMES[index]])


def checked_read(bound, scope, output, index):
    root, R, I, input_fact, stages = bound
    row, S, stage_binding = stages[index]
    reader = S.read_stage if index == 8 else S.read_source
    result = reader(*stage_arguments(bound, scope, output, index))
    require(result["status"] == row["read_status"]
            and result["profile"] == row["profile"]
            and result["public_source_merge_complete"] is True
            and all(result[key] is False for key in (
                "native_executed", "Torch_executed", "numerical_qualification",
                "compatibility_qualification", "qualification_transferred")),
            "complete original stopped SOURCE readback with no transferred qualification")
    report = result["report"]
    require(set(report) == {"fact", "value"}, "complete original report fact and value")
    path = scope / row["name"] / "REPORT.json"
    raw, fact = R.complete(path)
    require(R.same(fact, report["fact"]) and raw == R.encode(report["value"])
            and R.same(R.decode(raw), report["value"]),
            "every original whole report bytes, complete value and custody")
    require(report["value"]["cold_build_executed"] is False
            and report["value"]["source82_count"] == 82
            and report["value"]["client14_count"] == 14,
            "all original physical 82-source and 14-client domains")
    if index == 8:
        history_container = scope / PARENT4400_HISTORY_BASENAME
        history4400 = history_container / NAMES[-1]
        parent4400 = report["value"]["parent_complete4400_source_readback"]
        input4400 = stage_binding[3][4]
        require(history_container.is_dir() and not history_container.is_symlink()
                and history_container == history_container.resolve(strict=True)
                and history4400.is_dir() and not history4400.is_symlink()
                and history4400 == history4400.resolve(strict=True)
                and report["value"]["parent4400_output"] == str(history4400)
                and parent4400["status"] == RETAINED_FOUR_COMPONENT["read_status"]
                and parent4400["profile"] == RETAINED_FOUR_COMPONENT["profile"]
                and parent4400["public_source_merge_complete"] is True
                and all(parent4400[key] is False for key in (
                    "native_executed", "Torch_executed", "numerical_qualification",
                    "compatibility_qualification", "qualification_transferred")),
                "complete retained SOURCE4400 readback and actual nested history root")
        require(set(parent4400["report"]) == {"fact", "value"}
                and parent4400["report"]["fact"]["path"] == str(history4400 / "REPORT.json")
                and R.same(parent4400["report"]["value"]["source_runtime"],
                           input4400["source_runtime"])
                and R.same(parent4400["report"]["value"]["whole_client14"],
                           input4400["client14"])
                and parent4400["report"]["value"]["source82_count"] == 82
                and parent4400["report"]["value"]["client14_count"] == 14
                and parent4400["report"]["value"]["cold_build_executed"] is False,
                "whole original SOURCE4400 report and original client14 remain embedded")
        history = history_container / HISTORY_BASENAME
        parent = parent4400["report"]["value"]["parent_complete_shared_UA_source_readback"]
        parent_input = stage_binding[3][3][4]
        require(history.is_dir() and not history.is_symlink()
                and history == history.resolve(strict=True)
                and parent4400["report"]["value"]["parent_shared_UA_output"] == str(history)
                and parent["status"] == RETAINED_SHARED_UA["read_status"]
                and parent["profile"] == RETAINED_SHARED_UA["profile"]
                and parent["public_source_merge_complete"] is True
                and all(parent[key] is False for key in (
                    "native_executed", "Torch_executed", "numerical_qualification",
                    "compatibility_qualification", "qualification_transferred")),
                "complete retained original shared-UA readback and physical history root")
        require(set(parent["report"]) == {"fact", "value"}
                and parent["report"]["fact"]["path"] == str(history / "REPORT.json")
                and R.same(parent["report"]["value"]["source_runtime"],
                           parent_input["source_runtime"])
                and R.same(parent["report"]["value"]["whole_client14"],
                           parent_input["client14"])
                and parent["report"]["value"]["source82_count"] == 82
                and parent["report"]["value"]["client14_count"] == 14
                and parent["report"]["value"]["cold_build_executed"] is False,
                "whole original parent report remains embedded with exact authority")
    return result


def report_row(row, result):
    return dict(name=row["name"], program=row["program"], input=row["input"],
                ready=row["ready"], profile=row["profile"], status=result["status"],
                complete_original_report=result["report"]["fact"],
                original_full_value_recomputed=True,
                native_executed=False, Torch_executed=False,
                numerical_qualification=False, compatibility_qualification=False,
                qualification_transferred=False)


def assemble_value(bound, scope, complete):
    input_fact = bound[3]
    require(len(complete) == 9 and [row["name"] for row in complete] == list(NAMES),
            "all nine complete original readbacks in the fixed order")
    return dict(schema="heptatorch.main64-final-source-cascade.report.v1",
                profile=PROFILE, status="PASS_COMPLETE_NINE_ORIGINAL_SOURCE_STAGES",
                input=input_fact, stage_order=list(NAMES),
                stages=complete, original14_limits=ORIGINAL_LIMITS,
                original_stage_implementations_modified=False,
                unit_parse_reuse=parse_reuse_policy(),
                every_original_full_report_recomputed=True,
                every_original_physical_source82_client14_read=True,
                final_source_root=str(scope / NAMES[-1] / "source82"),
                final_client_root=str(scope / NAMES[-1] / "client14"),
                cold_build_executed=False, native_executed=False,
                Torch_executed=False, numerical_qualification=False,
                compatibility_qualification=False, qualification_transferred=False)


def calculate(bound, scope, output):
    root, R, I, input_fact, stages = bound
    scope_paths(bound, scope, output)
    require(output.is_dir() and not output.is_symlink()
            and R.inventory(output) == ["REPORT.json"],
            "exact complete saved batch-report directory")
    complete = []
    for index, (row, S, stage_binding) in enumerate(stages):
        result = checked_read(bound, scope, output, index)
        complete.append(report_row(row, result))
    return assemble_value(bound, scope, complete)


def _read_source(bound, scope, output):
    R = bound[1]
    value = calculate(bound, scope, output)
    raw, fact = R.complete(output / "REPORT.json")
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "whole independent batch report bytes and complete value")
    return dict(status=READ_STATUS, profile=PROFILE, report=dict(fact=fact, value=value),
                independent_batch_report_recomputed=True,
                native_executed=False, Torch_executed=False,
                numerical_qualification=False, compatibility_qualification=False,
                qualification_transferred=False)


def _run_source(bound, scope, output):
    root, R, I, input_fact, stages = bound
    paths = scope_paths(bound, scope, output)
    require(not output.exists() and not output.is_symlink()
            and all(not paths[name].exists() and not paths[name].is_symlink()
                    for name in NAMES), "fresh independent roots for every SOURCE stage")
    output.mkdir(mode=0o700)
    phase = "initial"
    complete = []
    try:
        for index, (row, S, stage_binding) in enumerate(stages):
            phase = row["name"] + "-run"
            runner = S.run_stage if index == 8 else S.run_source
            produced = runner(*stage_arguments(bound, scope, output, index))
            phase = row["name"] + "-independent-read"
            readback = checked_read(bound, scope, output, index)
            require(R.same(produced, readback),
                    "entire original run result and independent readback agree")
            complete.append(report_row(row, readback))
        phase = "save-complete-stage-readbacks"
        value = assemble_value(bound, scope, complete)
        encoded = R.encode(value)
        R.write_new(output / "REPORT.json", encoded)
        saved, fact = R.complete(output / "REPORT.json")
        require(saved == encoded and R.same(R.decode(saved), value),
                "whole saved batch report; independent batch reader is still required")
        return dict(status=SAVED_STATUS, profile=PROFILE,
                    report=dict(fact=fact, value=value),
                    independent_batch_report_recomputed=False,
                    native_executed=False, Torch_executed=False,
                    numerical_qualification=False, compatibility_qualification=False,
                    qualification_transferred=False)
    except BaseException as error:
        failure = dict(schema="heptatorch.main64-final-source-cascade.failure.v1",
                       status="FAIL", phase=phase, type=type(error).__name__,
                       message=str(error), traceback=traceback.format_exc(),
                       cold_build_executed=False, native_executed=False,
                       numerical_qualification=False, qualification_transferred=False)
        try:
            R.write_new(output / "FAILURE.json", R.encode(failure))
        except BaseException as secondary:
            if hasattr(error, "add_note"):
                error.add_note("Original failure preservation also failed: " + repr(secondary))
        raise


def parse_reuse_policy():
    return dict(helper=dict(PARSE_REUSE), complete_unit_bytes_key=True,
                successful_unit_parses_only=False, mutable_returns_isolated=True,
                aggregate_parse_reused=True, physical_reads_reused=False,
                parent_or_report_readback_reused=False,
                scope="one public batch run_source or read_source",
                raw_key_bytes_limit=33554432, entry_limit=128,
                raw_key_limit_domain="unit=True",
                aggregate_raw_key_bytes_limit=268435456, aggregate_entry_limit=16,
                independent_unit_and_aggregate_pools=True,
                exact_bool_mode_and_complete_bytes_key=True,
                successful_parses_only=True,
                raw_key_limit_is_total_heap_bound=False,
                cfg_lexical_reuse={"helper": {"path": "continuation/main64_source_batch_cfg_lexical_reuse_v1/exact_cfg_lexemes.py", "blob_sha": "79602e773a936481f3710c69b97e50456a61d54c", "bytes": 14844, "sha256": "fab93a7daf4af0a91330e77a02a8b0911c823355fc94362163158c2c4cc4033c"}, "sources": [{"path": "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/TRANSFORM.py", "blob_sha": "2802d523d91ae57dfeaa637c07b039027600ae82", "bytes": 13804, "sha256": "96292ef9913680ee79c0cb6ccd42d8afdd0fc89ea75a9a3f5a6ce65c978d6985"}, {"path": "tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/TRANSFORM.py", "blob_sha": "30846975eb01ba0dd7051258082949f851bf0ecd", "bytes": 16843, "sha256": "09fb56ee9c57bc4804f5be453b7d00dfe47758e80e43499e471ea78231d23c53"}], "functions": ["parse", "operation", "term", "edge"], "complete_arguments_kind_and_fixed_module_context_key": True, "successful_lexical_results_only": True, "fresh_nested_mutable_returns": True, "body_charged_bytes": 8388608, "body_entries": 256, "token_charged_bytes": 8388608, "token_entries": 32768, "max_body_input_bytes": 1048576, "max_token_input_bytes": 65536, "max_live_CFG_modules": 128, "charged_domain": "complete input plus frozen UTF8 value bytes; not measured Python heap", "physical_reads_or_typed_effect_ABI_checks_cached": False, "BN_private_loader_extended": False, "actual_performance_qualification": False},
                pool_dominators_reuse={"helper": {"path": "continuation/main64_source_batch_pool_dominators_hoist_v1/scoped-module-v1/pool_dominators.py", "blob_sha": "a1877c24ac4df04b8ed66e7db03fc206f1485af1", "bytes": 13611, "sha256": "a57c4cd27019e449cdae33170572a01c86e2515af3a2e5167bb132878fc030b1"}, "requires_recognized_CFG_lexical_context": True, "policy": {"schema": "heptatorch.fixed-pool-pure-dominators-reuse.v1", "fixed_transform": {"path": "tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/TRANSFORM.py", "blob_sha": "30846975eb01ba0dd7051258082949f851bf0ecd", "bytes": 16843, "sha256": "09fb56ee9c57bc4804f5be453b7d00dfe47758e80e43499e471ea78231d23c53"}, "complete_ordered_blocks_all_fields_and_entry_key": True, "function_and_dependency_identity_guard": True, "object_id_only_key": False, "last_successful_value_entries": 1, "mutable_return_containers_fresh": True, "exception_cached": False, "unsupported_context_calls_original": True, "reports_parent_readbacks_and_physical_facts_cached": False, "typed_effect_or_complete_scope_results_cached": False, "A_module_wrapper_installed_here": False, "weak_module_restoration_handles": 128, "argument_character_admission": 1048576, "value_character_admission": 1048576, "character_bounds_are_not_total_heap_bounds": True, "all_original_source_and_toolchain_limits_unchanged": True, "actual_performance_qualification": False}},
                local_computation_reuse=dict(helper=dict(LOCAL_COMPUTATIONS),
                    policy={"schema": "heptatorch.fixed-source-local-computation-reuse.v1", "three_fixed_complete_source_bodies_only": True, "compile_key": ["complete_bytes", "filename", "mode", "original_loader_future_flags", "interpreter_optimize"], "successful_code_objects_only": True, "fresh_original_module_and_globals_every_call": True, "no_executed_module_or_globals_cache": True, "maximum_key_bytes": 1048576, "maximum_entries": 32, "maximum_source_bytes": 65536, "key_bound_is_total_heap_bound": False, "CPython_version": "3.12", "unsupported_context_calls_original": True, "same_call_complete_identity_reused": True, "physical_reads_or_physical_facts_cached": False, "reports_or_validation_results_cached": False, "all_original_stage_run_read_and_checks_preserved": True, "all_original_toolchain_limits_preserved": True, "measured_600_second_fit": False, "compile_audit_event_count_is_not_preserved": True},
                    same_call_batch_report_encoding_reused=True),
                source_union_header_scan_reuse={
                    "fixed_union": dict(HEADER_UNION),
                    "fixed_builders": [dict(pin) for pin in HEADER_BUILDERS],
                    "whole_immutable_bytes_and_pattern_key": True,
                    "last_successful_complete_scan_entries": 1,
                    "input_byte_admission": HEADER_SCAN_RAW_BYTES,
                    "match_count_admission": HEADER_SCAN_MATCHES,
                    "weak_builder_restoration_handles": HEADER_SCAN_LIVE_BUILDERS,
                    "fresh_match_iterators": True,
                    "fixed_consumer_match_identity_unobserved": True,
                    "original_match_and_other_pattern_operations": True,
                    "original_module_load_and_exec_preserved": True,
                    "unsupported_calls_use_original": True,
                    "exceptions_cached": False,
                    "all_original_source_function_bytes_preserved": True,
                    "physical_reads_or_parent_readbacks_reused": False,
                    "bounds_are_not_a_total_heap_claim": True,
                    "actual_CPython312_or_600s_qualification": False},
                fourteen_call_tokens={
                    "helper": dict(FOURTEEN_TOKENS),
                    "candidate_source": dict(FOURTEEN_TOKEN_SOURCE),
                    "scope": "one fixed fourteen.verify_hia invocation",
                    "full_body_bytes_key": True,
                    "successful_ordered_tokens_only": True,
                    "maximum_entries": 13163,
                    "maximum_charged_body_and_token_bytes": 33554432,
                    "all14_sorted_three_domain_equalities_preserved": True,
                    "all_original_physical_reads_and_reports_preserved": True,
                    "fixed_original_file_retained": True,
                    "explicit_scoped_verifier_code_replacement": True,
                    "candidate_filename_for_changed_code": True,
                    "cross_verify_cache": False,
                    "exceptions_or_validation_results_cached": False,
                    "bounds_are_not_a_total_heap_claim": True,
                    "measured_600_second_fit": False},
                sole_A_module_wrapper=True, max_live_loaded_modules=256,
                exact_original_stage_sources_retained=True,
                actual_performance_qualification=False)

# This bounded reuse is restricted to the two exact builders loaded by U.module.
# U.construct and every original SOURCE reader retain their complete source bytes.
HEADER_UNION = {
    "path": "continuation/main_f32_current86_source_union_v1/apply_source.py",
    "blob_sha": "07feb5757ad443c497bc509b30634f490b1c97ec",
    "bytes": 18853,
    "sha256": "605f098e242b4bee88802e9db4c84d3741ee85d3d9e26059ab8067921edecefa",
}
HEADER_BUILDERS = (
    {
        "path": "continuation/main_f32_actual_source_recovery_v1/parts/318f01d8325f93a17b077856719c7fa4197c040e.txt",
        "blob_sha": "318f01d8325f93a17b077856719c7fa4197c040e",
        "bytes": 18797,
        "sha256": "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46",
    },
    {
        "path": "continuation/main_f32_current86_source_union_v1/after/tools/current_runtime/build.py",
        "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
        "bytes": 18797,
        "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be",
    },
)
HEADER_SCAN_RAW_BYTES = 1048576
HEADER_SCAN_MATCHES = 256
HEADER_SCAN_LIVE_BUILDERS = 128
HEADER_PATTERN_BYTES = (rb"fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) "
                        rb"effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n")


class _FixedHeaderView:
    __slots__ = ("_pattern", "_cache", "__weakref__")

    def __init__(self, pattern, cache):
        self._pattern = pattern
        self._cache = cache

    def __getattr__(self, name):
        # In the two fixed builders HEADER.match stays the original bound method.
        return getattr(self._pattern, name)

    def finditer(self, *args, **kwargs):
        return self._cache.finditer(self._pattern, args, kwargs)


class _LastCompleteHeaderScan:
    def __init__(self):
        self.active = True
        self.key = None
        self.matches = ()
        self.handles = []

    def finditer(self, pattern, args, kwargs):
        # All other signatures, mutable inputs and contexts go to re unchanged.
        if (not self.active or kwargs or len(args) != 1
                or type(args[0]) is not bytes
                or len(args[0]) > HEADER_SCAN_RAW_BYTES):
            return pattern.finditer(*args, **kwargs)
        raw = args[0]
        key = (pattern.pattern, pattern.flags, raw)
        if self.key == key:
            # Each consumer owns an independent iterator. Match objects and the
            # complete bytes they reference are immutable; the fixed consumer
            # observes only m[1].decode() and m.group(0), never object identity.
            return iter(self.matches)
        original = pattern.finditer(raw)

        def collect():
            rows = []
            admitted = True
            for item in original:
                # Keep first-use iteration lazy, including partial consumption.
                yield item
                if admitted:
                    if len(rows) < HEADER_SCAN_MATCHES:
                        rows.append(item)
                    else:
                        admitted = False
                        rows.clear()
            # Only exhaustion without an exception publishes a complete value.
            if self.active and admitted:
                self.key, self.matches = key, tuple(rows)
        return collect()

    def attach(self, value):
        self.handles[:] = [row for row in self.handles if row[0]() is not None]
        if not self.active or len(self.handles) >= HEADER_SCAN_LIVE_BUILDERS:
            return value
        pattern = value.__dict__.get("HEADER")
        if (type(pattern) is not value.re.Pattern
                or pattern.pattern != HEADER_PATTERN_BYTES or pattern.flags != 0):
            return value
        installed = _FixedHeaderView(pattern, self)
        self.handles.append((weakref.ref(value), pattern, weakref.ref(installed)))
        value.HEADER = installed
        return value

    def clear(self):
        self.active = False
        self.key, self.matches = None, ()
        for owner_ref, pattern, installed_ref in reversed(self.handles):
            owner, installed = owner_ref(), installed_ref()
            if (owner is not None and installed is not None
                    and owner.__dict__.get("HEADER") is installed):
                owner.HEADER = pattern
        self.handles.clear()


@contextlib.contextmanager
def source_union_header_scope(bound, A, C):
    root, R, I, input_fact, stages = bound
    cursor = stages[-1][2]
    client_binding = None
    for _ in range(32):
        require(type(cursor) is tuple and len(cursor) == 6
                and cursor[0] == root and cursor[2] is R,
                "the exact original six-slot path to the client SOURCE binding")
        if cursor[1] is C:
            client_binding = cursor[3]
            break
        cursor = cursor[3]
    require(type(client_binding) is tuple and len(client_binding) == 7
            and client_binding[0] == root and client_binding[2] is R,
            "the actual complete seven-slot client binding, never a rebound parent")
    U = client_binding[1]
    path = root / HEADER_UNION["path"]
    require(R.same(C.PARENT, HEADER_UNION)
            and Path(U.__file__).resolve(strict=True) == path
            and any(R.same(pin, HEADER_UNION) for pin in I["files"]),
            "the already bound complete source-union module")
    R.complete(path, HEADER_UNION)
    builder_raws = []
    for pin in HEADER_BUILDERS:
        require(any(R.same(item, pin) for item in I["files"]),
                "both original complete builder byte sources remain declared")
        raw, _ = R.complete(R.relative(root, pin["path"]), pin)
        builder_raws.append(raw)
    builder_raws = tuple(builder_raws)
    original_module = U.module
    require(type(original_module) is types.FunctionType
            and original_module.__globals__ is U.__dict__
            and original_module.__code__.co_name == "module"
            and Path(original_module.__code__.co_filename).resolve(strict=True) == path,
            "the original complete U.module loader before a bounded pure wrapper")
    cache = _LastCompleteHeaderScan()

    def scoped_module(raw, path, name):
        # Every actual module load and exec still occurs, before attachment.
        value = original_module(raw, path, name)
        if (type(raw) is bytes and raw in builder_raws
                and type(value) is types.ModuleType):
            cache.attach(value)
        return value

    try:
        U.module = scoped_module
        yield
    finally:
        try:
            U.module = original_module
        finally:
            cache.clear()


@contextlib.contextmanager
def fourteen_call_token_scope(bound):
    root, R, I, input_fact, stages = bound
    helper_path = R.relative(root, FOURTEEN_TOKENS["path"])
    helper_raw, _ = R.complete(helper_path, FOURTEEN_TOKENS)
    K = module(helper_raw, helper_path, "fixed_fourteen_call_tokens")
    require(R.same(K.AFTER, FOURTEEN_TOKEN_SOURCE)
            and K.MAX_LOCAL_ENTRIES == 13163
            and K.MAX_LOCAL_CHARGED_BYTES == 33554432,
            "the fixed same-verifier successful token policy")
    for pin in (K.BEFORE, K.AFTER, FOURTEEN_TOKENS):
        require(any(R.same(row, pin) for row in I["files"]),
                "all complete verifier source dependencies are declared")
    original_path = R.relative(root, K.BEFORE["path"])
    candidate_path = R.relative(root, K.AFTER["path"])
    original_raw, _ = R.complete(original_path, K.BEFORE)
    candidate_raw, _ = R.complete(candidate_path, K.AFTER)
    cursor = stages[-1][2]
    F = None
    for _ in range(32):
        require(type(cursor) is tuple and len(cursor) == 6
                and cursor[0] == root and cursor[2] is R,
                "the existing six-slot chain to the bound fourteen module")
        possible = cursor[1]
        if (type(possible) is types.ModuleType
                and Path(possible.__file__).resolve(strict=True) == original_path):
            require(R.same(cursor[4]["parent_program"], K.BEFORE),
                    "the actual Conv binding names the exact original fourteen parent")
            F = possible
            break
        cursor = cursor[3]
    require(F is not None, "the already bound original fourteen module")
    cache = K.ScopedFourteenTokens(
        original_raw, candidate_raw, str(original_path), str(candidate_path))
    try:
        require(cache.attach(F),
                "exact original verifier code/globals/future flags before scoped replacement")
        yield
    finally:
        cache.clear()


@contextlib.contextmanager
def local_identity_scope(bound):
    root, R, I, input_fact, stages = bound
    helper_path = R.relative(root, LOCAL_IDENTITY_CSE["path"])
    require(any(R.same(pin, LOCAL_IDENTITY_CSE) for pin in I["files"]),
            "fixed local-identity helper is a complete runtime input")
    helper_raw, _ = R.complete(helper_path, LOCAL_IDENTITY_CSE)
    K = module(helper_raw, helper_path, "fixed_local_identity_rows")
    require(K.MAX_MODULES == 2 and K.MAX_SOURCE_BYTES == 65536
            and K.NAME == "all_unit_callers"
            and R.same([row["after"] for row in K.SOURCES],
                       list(LOCAL_IDENTITY_CANDIDATES)),
            "exact two fixed SOURCE caller-function successors")
    local = K.ScopedLocalIdentities()
    try:
        for spec in K.SOURCES:
            for pin in (spec["before"], spec["after"]):
                require(any(R.same(row, pin) for row in I["files"]),
                        "whole original and candidate source remain runtime inputs")
            matching = [(row, S, binding) for row, S, binding in stages
                        if R.same(row["program"], spec["before"])]
            require(len(matching) == 1, "one actual bound stage per fixed function")
            row, S, binding = matching[0]
            original_path = R.relative(root, spec["before"]["path"])
            candidate_path = R.relative(root, spec["after"]["path"])
            require(type(S) is types.ModuleType and len(binding) == 6
                    and binding[0] == root and binding[2] is R
                    and Path(S.__file__).resolve(strict=True) == original_path,
                    "the original bound six-slot stage and common physical reader")
            original_raw, _ = R.complete(original_path, spec["before"])
            candidate_raw, _ = R.complete(candidate_path, spec["after"])
            require(local.attach(spec["label"], S, original_raw, candidate_raw,
                                 str(original_path), str(candidate_path)),
                    "whole original code and globals before scoped replacement")
        yield
    finally:
        local.clear()


@contextlib.contextmanager
def parser_scope(bound):
    root, R, I, input_fact, stages = bound
    require(any(R.same(pin, PARSE_REUSE) for pin in I["files"]),
            "the complete pure-parser helper is a declared runtime input")
    path = R.relative(root, PARSE_REUSE["path"])
    raw, _ = R.complete(path, PARSE_REUSE)
    K = module(raw, path, "complete_exact_unit_parse_reuse")
    require(any(R.same(pin, K.BUILDER) for pin in I["files"]),
            "the complete original builder remains a declared runtime input")
    builder_raw, _ = R.complete(R.relative(root, K.BUILDER["path"]), K.BUILDER)
    require(K.MAX_RAW_BYTES == 33554432 and K.MAX_ENTRIES == 128
            and K.MAX_AGGREGATE_RAW_BYTES == 268435456
            and K.MAX_AGGREGATE_ENTRIES == 16,
            "the exact runtime disclosure matches both scoped cache bounds")
    row, S, stage_binding = stages[-1]
    A, C = S.services(stage_binding[1], stage_binding[3])
    require(Path(A.__file__).resolve(strict=True)
                == root / "continuation/main_f32_current86_adamw_v1/apply_source.py",
            "the existing complete SOURCE service module")
    helper_modules = []
    for pin, label in ((CFG_REUSE, "complete_exact_CFG_lexical_reuse"),
                       (POOL_REUSE, "complete_fixed_Pool_dominators_reuse")):
        require(any(R.same(item, pin) for item in I["files"]),
                "every complete scoped helper is a declared runtime input")
        path = R.relative(root, pin["path"])
        raw, _ = R.complete(path, pin)
        helper_modules.append(module(raw, path, label))
    L, D = helper_modules
    policy = parse_reuse_policy()
    require(R.same(list(L.SOURCES), policy["cfg_lexical_reuse"]["sources"])
            and L.BODY_CHARGED_BYTES == L.TOKEN_CHARGED_BYTES == 8388608
            and L.BODY_ENTRIES == 256 and L.TOKEN_ENTRIES == 32768
            and L.MAX_BODY_INPUT_BYTES == 1048576
            and L.MAX_TOKEN_INPUT_BYTES == 65536 and L.MAX_LIVE_MODULES == 128
            and R.same(D.policy(), policy["pool_dominators_reuse"]["policy"]),
            "complete disclosed lexical and fixed Pool admission policy")
    cfg_raws = []
    for pin in L.SOURCES:
        require(any(R.same(item, pin) for item in I["files"]),
                "both complete original CFG modules remain fixed runtime inputs")
        raw, _ = R.complete(R.relative(root, pin["path"]), pin)
        cfg_raws.append(raw)
    cfg_raws = tuple(cfg_raws)
    K.require(type(builder_raw) is bytes
              and K.identity(builder_raw) == {key: K.BUILDER[key]
                                              for key in ("blob_sha", "bytes", "sha256")},
              "whole immutable builder bytes before parser reuse")
    require(any(R.same(pin, LOCAL_COMPUTATIONS) for pin in I["files"]),
            "the local computation helper is a complete declared runtime input")
    local_path = R.relative(root, LOCAL_COMPUTATIONS["path"])
    local_raw, _ = R.complete(local_path, LOCAL_COMPUTATIONS)
    J = module(local_raw, local_path, "complete_fixed_local_computations")
    require(J.MAX_KEY_BYTES == 1048576 and J.MAX_ENTRIES == 32
            and J.MAX_SOURCE_BYTES == 65536
            and R.same(J.policy(), policy["local_computation_reuse"]["policy"]),
            "complete disclosed bounded local computation policy")
    original_module = A.module
    original_whole_tree = A.whole_tree
    K.require(type(original_module) is types.FunctionType,
              "the existing physical SOURCE module loader")
    require(original_module.__globals__ is A.__dict__
            and original_module.__code__.co_name == "module"
            and Path(original_module.__code__.co_filename).resolve(strict=True)
                == Path(A.__file__).resolve(strict=True),
            "the fixed original A.module implementation before one scoped wrapper")
    # A3cc.module creates ModuleType, execs the exact bytes and returns it.
    # Cache attachment occurs immediately here, before any caller receives it.
    unit_cache = lexical_cache = pool_cache = local_cache = None
    installed_whole_tree = None
    unit_handles = []
    seen = weakref.WeakSet()

    def restore_units():
        first_error = None
        try:
            for module_ref, original_ref, installed_ref in reversed(unit_handles):
                try:
                    B, original, installed = module_ref(), original_ref(), installed_ref()
                    if (B is not None and original is not None and installed is not None
                            and B.__dict__.get("parse_source") is installed):
                        B.parse_source = original
                except BaseException as error:
                    if first_error is None:
                        first_error = error
        finally:
            unit_handles.clear()
            seen.clear()
        if first_error is not None:
            raise first_error

    def scoped_module(raw, path, name):
        value = local_cache.module(raw, path, name)
        if type(raw) is not bytes or type(value) is not types.ModuleType:
            return value
        builder = raw == builder_raw
        cfg = raw in cfg_raws
        if not builder and not cfg:
            return value
        # Installation bookkeeping only; parse-cache keys never use object id.
        if value in seen or len(seen) >= 256:
            return value
        seen.add(value)
        if builder:
            original = value.parse_source
            installed = unit_cache.wrap(value)
            unit_handles[:] = [row for row in unit_handles if row[0]() is not None]
            handle = (weakref.ref(value), weakref.ref(original), weakref.ref(installed))
            unit_handles.append(handle)
            try:
                value.parse_source = installed
            except BaseException:
                if value.__dict__.get("parse_source") is installed:
                    value.parse_source = original
                unit_handles.remove(handle)
                raise
        if cfg:
            context = lexical_cache.attach(value, raw)
            # A second attach or an unsupported lexical context never widens
            # admission into standalone Pool caching.
            if raw == cfg_raws[1] and context is not None:
                pool_cache.attach(value, raw, lexical_context=context)
        return value

    try:
        unit_cache = K.ExactUnitParses()
        lexical_cache = L.ExactCFGLexemes(cfg_raws)
        pool_cache = D.PoolDominators()
        local_cache = J.FixedLocalComputations(A, R, (builder_raw, *cfg_raws))
        installed_whole_tree = local_cache.whole_tree
        A.whole_tree = installed_whole_tree
        A.module = scoped_module
        with source_union_header_scope(bound, A, C):
            with fourteen_call_token_scope(bound):
                with local_identity_scope(bound):
                    yield
    finally:
        try:
            A.module = original_module
        finally:
            try:
                if (installed_whole_tree is not None
                        and A.__dict__.get("whole_tree") is installed_whole_tree):
                    A.whole_tree = original_whole_tree
            finally:
                try:
                    if local_cache is not None:
                        local_cache.clear()
                finally:
                    try:
                        if pool_cache is not None:
                            pool_cache.clear()
                    finally:
                        try:
                            if lexical_cache is not None:
                                lexical_cache.clear()
                        finally:
                            try:
                                if unit_cache is not None:
                                    unit_cache.clear()
                            finally:
                                restore_units()


def read_source(bound, scope, output):
    with parser_scope(bound):
        return _read_source(bound, scope, output)


def run_source(bound, scope, output):
    with parser_scope(bound):
        return _run_source(bound, scope, output)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    for name in ("repository", "input", "input-sha256", "scope", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    with deadline():
        bound = bind(args.repository, args.input, args.input_sha256)
        scope = Path(args.scope).resolve(strict=True)
        output = Path(args.output).resolve()
        result = (run_source if args.mode == "run" else read_source)(bound, scope, output)
    # Success is emitted only after the permanent global deadline gate has completed.
    sys.stdout.buffer.write(bound[1].encode(dict(status=result["status"],
        profile=PROFILE, report=result["report"]["fact"],
        unit_parse_reuse=result["report"]["value"]["unit_parse_reuse"],
        independent_batch_report_recomputed=result["independent_batch_report_recomputed"],
        native_executed=False, numerical_qualification=False)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
