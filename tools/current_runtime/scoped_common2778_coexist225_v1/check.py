#!/usr/bin/env python3
"""Admit the complete current-main225 source and sealed full source models without native execution."""
import argparse
import ast
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NAMESPACE = "tools/current_runtime/scoped_common2778_coexist225_v1/"
PARENT_NAMESPACE = "tools/current_runtime/scoped_common2778_union_v1/"
LOCAL_NAMES = ["README.md","compose.py","constructor-edits.json","contract.json","descriptor-closure.json","descriptor-model.json","legacy-release-model.json","patches.hepta","release-model.json","routing-model.json","source-edits.json","source-model-state.json"]
PINS = {
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
        "bytes": 6372,
        "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
        "bytes": 18770,
        "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
        "bytes": 23515,
        "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
        "bytes": 19708,
        "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    },
    "tools/current_runtime/scoped_complete2487_v1/compose.py": {
        "bytes": 34058,
        "sha256": "da10159e9583b0c8bd7af2801552592d1b897f103a0d4964f6dd2f56f1d87e29"
    },
    "tools/current_runtime/scoped_complete2487_v1/source-edits.json": {
        "bytes": 2014486,
        "sha256": "eb4b66b512b110e6bedef3e377d890d3df40ce662bad2ce5827c1e90dd4eece5"
    },
    "reports/scoped_common2778_source_recovery_v1/actual50006093153/root-complete-source-readback.json": {
        "bytes": 717710,
        "sha256": "bca4657367ae75fdda67f6ad0665cff53304a5f3a4a34713f83a033acb827f08"
    },
    "tools/current_runtime/scoped_common2778_union_v1/patches.hepta": {
        "bytes": 122617,
        "sha256": "c39c70a63ba7550e2dffe0ddc1296a47e4f4773c69a5acbc543c69629f7f1930"
    },
    "tools/current_runtime/scoped_common2778_union_v1/source-edits.json": {
        "bytes": 1339928,
        "sha256": "ddbea7c58373bfec3eb6bd401cce1b71cc0dbc5f3394c7d812e7572db00a0170"
    },
    "tools/current_runtime/scoped_common2778_union_v1/compose.py": {
        "bytes": 39301,
        "sha256": "0a4ee524825176f4f08229181989be093e8ac4346efe75d944410d600edd178f"
    },
    "tools/current_runtime/scoped_common2778_union_v1/constructor-edits.json": {
        "bytes": 70961,
        "sha256": "2ea3fa0ca950c97396f4ae24459c14d2d9db631ceb3a828245853a135b2ac4fe"
    },
    "tools/current_runtime/scoped_common2778_union_v1/model.py": {
        "bytes": 13691,
        "sha256": "a5dcf4c0dcd593fb7fdf7f67c8aca64547befc3c3d327e0376f7c9c2d87b5fbd"
    },
    "tools/current_runtime/scoped_common2778_union_v1/contract.json": {
        "bytes": 7745,
        "sha256": "9d84e34f20d2067fc9f1c8d5e4ced1e60b3bbec33cbe82acb13ffe23c38207a6"
    },
    "tools/current_runtime/scoped_common2778_union_v1/README.md": {
        "bytes": 6239,
        "sha256": "a6dabeac19d73a762779b1900cc265ffcdfcca4736d79ed91a41dc70fd500529"
    },
    "reports/scoped_common2778_union_v1/root-conditional-gradient-source-review.json": {
        "bytes": 252815,
        "sha256": "6e735bba00b483b6a86343068484b475c85aeaba9bc2952ff4ce3a3245e47907"
    },
    "tools/current_runtime/scoped_common2778_union_v1/check.py": {
        "bytes": 21211,
        "sha256": "d81d88f590226dac315a844289da87aa44983f8d771c04928b5079b261d658c4"
    },
    "tools/current_runtime/legacy_autograd_session_v1/source-edits.json": {
        "bytes": 96416,
        "sha256": "16ceac2c37761447d4c440993d7f1f7000c07db6f39eb5c0dbb146c33bdf6e7e"
    },
    "tools/current_runtime/legacy_autograd_session_v1/gateways.hepta": {
        "bytes": 9050,
        "sha256": "ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674"
    },
    "tools/current_runtime/unified_autograd_v1/gateways.hepta": {
        "bytes": 20427,
        "sha256": "e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c"
    },
    "tests/unified_autograd_isolation_v1/run.py": {
        "bytes": 25073,
        "sha256": "e88ae70119673dafd05104bedd28f5459cd4028ed8e3903a1010bc4f40dc2d12"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/compose.py": {
        "bytes": 10773,
        "sha256": "cb35defe0d2926719255deb0699402a3430ca64e59219c03e0358da5cf600f95"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json": {
        "bytes": 28465,
        "sha256": "428851e9c096d15551438f1003a7fb83f5d92b7f77d7cf9dd5d30fcefa62452c"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta": {
        "bytes": 1590,
        "sha256": "d276b12b6394866333f1031572d235fadabfab341c527f916f9623e09fe7f4cb"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/compose.py": {
        "bytes": 13327,
        "sha256": "0bfeb3580f93ad2c6180631702caef5a6f0bfdb2089a8b83e1c777bcaaa4c615"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/source-edits.json": {
        "bytes": 867253,
        "sha256": "b14e5218f07985c6cd8df3a9db003efb8d91c567111a13eb7c71875495b33320"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/patches.hepta": {
        "bytes": 14248,
        "sha256": "0d386c1ebd8df90bea5002e9bcd2e46157da96df69740cb2d40100e9afddb65f"
    },
    "tools/current_runtime/scoped_legacy_session_v1/compose.py": {
        "bytes": 14312,
        "sha256": "ec22565a215090a672ddd8f15dcd62cca547ab719286b62ae95d15b8525e95c4"
    },
    "tools/current_runtime/scoped_legacy_session_v1/source-edits.json": {
        "bytes": 965760,
        "sha256": "d42deb04add54d3bca7461255b2dea53ff8f9ae5b24055212b43ec428dc1db90"
    },
    "tools/current_runtime/scoped_legacy_session_v1/gateways.hepta": {
        "bytes": 9872,
        "sha256": "17849e67b49d189b8a7a192153d5b34cf9bdaae01e40a4288f80cd1d847a7450"
    },
    "reports/legacy_autograd_session_v1/original2483.hepta": {
        "bytes": 7734059,
        "sha256": "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
    },
    "reports/f32_factory_explicit_modes_v1/original2440.hepta": {
        "bytes": 7567571,
        "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
    },
    "reports/public_leaf_canonical_handle_v1/candidate2440.hepta": {
        "bytes": 7567779,
        "sha256": "56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e"
    },
    "tools/current_runtime/scoped_complete2487_v1/gateways.hepta": {
        "bytes": 9878,
        "sha256": "b057a2e3f440bad939bc90022da8a738b8169c43eec13f9ead5668bd7eeb7861"
    },
    "reports/scoped_complete2487_v1/original2487.hepta": {
        "bytes": 7743169,
        "sha256": "2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552"
    },
    "reports/scoped_complete2487_v1/candidate2487.hepta": {
        "bytes": 7744000,
        "sha256": "b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"
    },
    "tools/current_runtime/cross_family_contract_v1/compose.py": {
        "bytes": 8934,
        "sha256": "3e745400badf488cd0d254dd3825d8f648ac83c42ecd17bb2b42445c77cbb39c"
    },
    "tools/current_runtime/cross_family_views_v1/compose.py": {
        "bytes": 8192,
        "sha256": "7cbab8f54fce74bcc37683d8bfa6eb9c896aa998ba8ff73c8283d60b797ce750"
    },
    "tools/current_runtime/cross_family_views_v2/compose.py": {
        "bytes": 6351,
        "sha256": "aebbdc5d5a79764127e999f8c44522d8f4a190ff050ea74fbfe10ff1e2c8c418"
    },
    "tools/current_runtime/cross_family_views_v3/compose.py": {
        "bytes": 5763,
        "sha256": "9228a0596bb93f2e75cbf9f1987cbddc39768b50194d8116899073e33adb5fbf"
    },
    "tools/current_runtime/cross_family_add_v1/compose.py": {
        "bytes": 8939,
        "sha256": "f1fd58d5edbdebf420142d4a777e981afa51f503120a07dec936e74edb47ccaf"
    },
    "tools/current_runtime/cross_family_add_v2/compose.py": {
        "bytes": 5253,
        "sha256": "b1de57d02145aa33114fb0c4658a55a7928e28bc24da1b462e7716e0112d88ee"
    },
    "tools/current_runtime/cross_family_add_v2/build.py": {
        "bytes": 4213,
        "sha256": "824c3a6eee219b6223d73a85802153d19452a9af0b3d5525f6952454d5b67a41"
    },
    "tools/current_runtime/cross_family_add_v1/emit.py": {
        "bytes": 12291,
        "sha256": "bd0127ac2cabdaa3be7118900d8b30cb2b0681425c5b365fbab279e0d9a9c025"
    },
    "tools/current_runtime/cross_family_add_v1/contracts.py": {
        "bytes": 3886,
        "sha256": "a82d9ad8eb6ef2f5de55f1aaed2716374d6cf37c92cca5010d3a569db6c2df82"
    },
    "tools/current_runtime/cross_family_views_v1/emit.py": {
        "bytes": 18150,
        "sha256": "9f8a7a5526762a40236d7ca7fcc18b4acb9417a8ea57a8c1edd1469c180d7dfb"
    },
    "reports/cross_family_add_v2/README.md": {
        "bytes": 4477,
        "sha256": "0c69200a8ba74c28ca962e7c51168f89942ee635cbc9ec05579e7c2a7685065d"
    },
    "compatibility/rankn-extension-protocols.json": {
        "bytes": 21021,
        "sha256": "e3daaf191cdbee65ac0783f27b67be5159f6c49d235f8185b34628c3c8c792e4"
    },
    "tools/current_runtime/typed_view_coexistence_v1/compose.py": {
        "bytes": 35502,
        "sha256": "1eab15ba33f4a30cc92b654d9aa233c7ec293c6a013c6a6a3c05e869fd05c949"
    },
    "tools/current_runtime/typed_view_coexistence_v1/source-edits.json": {
        "bytes": 2642090,
        "sha256": "2319b8f4b99217ec744ef72d0b89c34cf7b860f90e33d7601fdd650c140b7498"
    },
    "tools/current_runtime/typed_view_coexistence_v1/gateways.hepta": {
        "bytes": 20534,
        "sha256": "75c027b3d22cfbf96ef8c48ae9f1dd010d6cbd25a2604b79d9b80030fefead1e"
    },
    "tools/current_runtime/typed_view_coexistence_v1/protocol.json": {
        "bytes": 142292,
        "sha256": "c490729a2c30ed52506b43395aea9a0166d770647453f798063a5e689bf2c6fc"
    },
    "tools/current_runtime/typed_view_coexistence_v1/constructor-edits.json": {
        "bytes": 102665,
        "sha256": "5b96013a6a866e06058d6f694c0ae22daa1e48b694e289bdf3675559beca228a"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/README.md": {
        "bytes": 7923,
        "sha256": "d77ba3a03fbbb7a9237374e6fd2d87f5559a50581e5bd086b6049506b916a0d0"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/compose.py": {
        "bytes": 49216,
        "sha256": "9c8a5da8a7028416942da093bb057ab0b81c7364f4859f0bf61b1072e965491a"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/constructor-edits.json": {
        "bytes": 138493,
        "sha256": "132dd10a01920e71b962f8d4dbb36312051e53d096527311e96babc70e136298"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/contract.json": {
        "bytes": 6965,
        "sha256": "2dca6a48d4c31bba7cefb7fb75ed328aa8ea4fb952273765fd26c98574ae051f"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/descriptor-closure.json": {
        "bytes": 2406680,
        "sha256": "2133e2198be632ec3e20a90aa2ecdb56c07e2a41d309da7cd8ce30d9b28c7888"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/descriptor-model.json": {
        "bytes": 210770,
        "sha256": "a9176d0dcb4550a8ee8d26c8499c5d45ea66822d4a24bb03c242099030cee1ea"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/legacy-release-model.json": {
        "bytes": 24238,
        "sha256": "0c77ce979058da1a09d98c909d28675d90f50f1b8e96237de8597f8f6e006acb"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/patches.hepta": {
        "bytes": 83416,
        "sha256": "d2520b82721df4744dff549a22ff65fd9495627677c04dfdd765198697342547"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/release-model.json": {
        "bytes": 1535373,
        "sha256": "d5521b2175425609ff9f62b49c75b3734a5ed87e356727e2425084363ed3ea3f"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/routing-model.json": {
        "bytes": 58237,
        "sha256": "21f3afae693aafae0523bc4f05dd2483adf2c0c16c82517462c8d3d397d95b03"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/source-edits.json": {
        "bytes": 1210758,
        "sha256": "c605bf6226e9c19fa042981b86d948721e6c6eacff529ef7ef58ce91b4187ad9"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/source-model-state.json": {
        "bytes": 4903230,
        "sha256": "73967dd17210c0be1713bbd231c577df0c3ce6c09fbe5b38d7be00383bf83855"
    }
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    need(type(raw) is bytes, "complete ordinary bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def same(raw, pin):
    need(identity(raw) == {key:pin[key] for key in ("bytes", "sha256")},
         "complete exact source bytes and digest")


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "regular physical source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and len(raw) == before.st_size, "whole stable physical source")
    return raw


def load(path, raw, name):
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "complete loaded module source remains fixed")
    return module


def code_value(code):
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
              "co_stacksize", "co_flags", "co_code", "co_names", "co_varnames",
              "co_filename", "co_name", "co_qualname", "co_firstlineno", "co_linetable",
              "co_exceptiontable", "co_freevars", "co_cellvars")
    return (tuple(getattr(code, name) for name in fields),
            tuple(code_value(value) if isinstance(value, types.CodeType) else value
                  for value in code.co_consts))


def actual_code(module, path, raw):
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    expected = {}
    def collect(code):
        if code.co_name != "<module>":
            key = (code.co_qualname, code.co_firstlineno, code.co_name)
            expected.setdefault(key, []).append(code_value(code))
        for value in code.co_consts:
            if isinstance(value, types.CodeType):
                collect(value)
    collect(compiled)
    observed = {}
    for name, value in vars(module).items():
        if isinstance(value, types.FunctionType) and value.__module__ == module.__name__:
            observed[name] = value.__code__
        elif isinstance(value, type) and value.__module__ == module.__name__:
            for method_name, method in vars(value).items():
                if isinstance(method, (staticmethod, classmethod)):
                    method = method.__func__
                if isinstance(method, types.FunctionType):
                    observed[name+"."+method_name] = method.__code__
    tree = ast.parse(raw, filename=str(path))
    declared = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            declared.append(node.name)
        elif isinstance(node, ast.ClassDef):
            declared.extend(node.name+"."+method.name for method in node.body
                            if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)))
    need(set(observed) == set(declared), "every actual complete module/class function is accounted")
    for code in observed.values():
        key = (code.co_qualname, code.co_firstlineno, code.co_name)
        need(code_value(code) in expected.get(key, []),
             "entire actual CodeType including every nested code object equals complete physical source")
    return dict(path=str(path), source=identity(raw), actual_functions=sorted(observed),
                every_complete_actual_code_object_equal=True)


def python_source(raw, path):
    tree = ast.parse(raw, filename=str(path))
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Name) and node.func.id == "need"]
    need(all(len(node.args) == 2 and not node.keywords for node in calls),
         "every actual source need call has both arguments")
    return dict(path=str(path), source=identity(raw), need_calls=len(calls),
                all_need_calls_have_two_arguments=True,
                complete_top_level_definitions=[node.name for node in tree.body
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))])


def constructor_inverse(producer, snapshots):
    row = json.loads(snapshots[NAMESPACE+"constructor-edits.json"])
    need(row["schema"] == "heptatorch.scoped-common2778-coexist225.constructor-edits.v1"
         and row["original_path"] == PARENT_NAMESPACE+"compose.py"
         and row["current_path"] == NAMESPACE+"compose.py"
         and len(row["edits"]) == 5,
         "the five whole original/current constructor edits")
    original,current = snapshots[row["original_path"]],snapshots[row["current_path"]]
    same(original,row["original"])
    same(current,row["current"])
    need(original == row["original_text"].encode("utf-8")
         and producer.rewrite(original,row) == current,
         "entire actual original source plus full forward/position/global inverse")
    before_tree,after_tree = ast.parse(original),ast.parse(current)
    before = {node.name:node for node in before_tree.body if isinstance(node,ast.FunctionDef)}
    after = {node.name:node for node in after_tree.body if isinstance(node,ast.FunctionDef)}
    protected = row["preserved_complete_definitions"]
    need(set(protected) == {"need","identity","same","positions","rewrite","load","typed_scope","source_graph"}
         and set(before)-set(after) == set(row["removed_complete_definitions"]) ==
             {"restore_complete","admit_main","admit_donor"}
         and set(after)-set(before) == set(row["added_complete_definitions"]) == {"closure_admission"},
         "exact eight preserved helpers, three delegated old admissions and one added full closure reader")
    for records,raw,tree in ((protected,original,before),(protected,current,after),
        (row["removed_complete_definitions"],original,before),
        (row["added_complete_definitions"],current,after)):
        for name,item in records.items():
            body = item["body"].encode("ascii")
            same(body,item)
            need(raw.count(body) == 1 and name in tree
                 and ast.get_source_segment(raw.decode("ascii"),tree[name]).encode("ascii") == body.rstrip(b"\n"),
                 "each complete declared actual helper/removal/addition including exact AST extent")
    changed = {name for name in set(before)&set(after)
               if ast.get_source_segment(original.decode("ascii"),before[name]) !=
                  ast.get_source_segment(current.decode("ascii"),after[name])}
    need(changed == {"apply_current","partition_source","compose","main"},
         "only the four complete explicitly adapted constructor functions change")
    return dict(original=identity(original),current=identity(current),edits=5,
        complete_preserved_helpers={name:{key:item[key] for key in ("bytes","sha256")}
                                    for name,item in protected.items()},
        complete_delegated_old_functions=sorted(set(before)-set(after)),
        complete_added_functions=sorted(set(after)-set(before)),
        complete_changed_functions=sorted(changed),
        original_parent_gate_still_executed_in_full=True,
        whole_forward=True,whole_position_inverse=True,whole_global_inverse=True)


def hosted_model_admission(candidate, producer, snapshots):
    descriptor = json.loads(snapshots["descriptor-model.json"])
    release = json.loads(snapshots["release-model.json"])
    initial = json.loads(snapshots["source-model-state.json"])
    protocol = json.loads(snapshots["legacy-release-model.json"])
    routing = json.loads(snapshots["routing-model.json"])
    expected_source = identity(candidate)
    need(all(row["candidate"] == expected_source for row in (descriptor,release,initial,protocol,routing)),
         "every complete hosted source model binds the whole current2817 aggregate")
    for row in (descriptor,release,routing):
        need(row["native_executed"] is False and row["compiler_executed"] is False
             and row["Python_executed"] is False and row["Torch_executed"] is False,
             "hosted integer source models never claim native/reference execution")
    need(descriptor["actual_runtime_qualified"] is False and initial["source_only"] is True
         and routing["source_only"] is True,
         "all complete model observations retain source-only scope")
    engine = descriptor["complete_integer_source_interpreter"].encode("utf-8")
    same(engine,descriptor["complete_interpreter_identity"])
    need(release["complete_integer_source_interpreter"].encode("utf-8") == engine
         and routing["complete_integer_source_interpreter"].encode("utf-8") == engine,
         "the complete identical source engine for routing, mutations and release")
    same(engine,release["complete_interpreter_identity"])
    same(descriptor["complete_descriptor_source_model"].encode("utf-8"),
         descriptor["complete_descriptor_source_model_identity"])
    same(release["complete_release_order_interpreter"].encode("utf-8"),
         release["complete_traversal_identity"])
    control_inverse = routing["complete_controller_inverse"]
    original_controls = routing["complete_original_controls"].encode("utf-8")
    current_controls = routing["complete_controls"].encode("utf-8")
    need(producer.rewrite(original_controls,control_inverse) == current_controls,
         "entire old/current routing model and complete forward/position/global inverse")
    need([(row["before"],row["after"],row["count"]) for row in control_inverse["edits"]] == [
        ("legacy2483_frame_family","scoped2778_frame_family",2),
        ("legacy2483_previous_state_header","ua2019_state_header",2)],
         "only the two main callee names change; the full old control population and predicates remain")
    engine_inverse = routing["complete_interpreter_inverse"]
    need(engine_inverse == descriptor["complete_interpreter_inverse"],
         "one complete interpreter derivation for every descriptor and routing model")
    same(engine,engine_inverse["current"])
    original_engine = engine
    for row in reversed(engine_inverse["edits"]):
        before,after = row["before"].encode("ascii"),row["after"].encode("ascii")
        need(original_engine.count(after) == row["count"],"whole inverse interpreter operation")
        original_engine = original_engine.replace(after,before)
    same(original_engine,engine_inverse["original"])
    rebuilt = original_engine
    for row in engine_inverse["edits"]:
        before,after = row["before"].encode("ascii"),row["after"].encode("ascii")
        need(rebuilt.count(before) == row["count"],"whole original interpreter operation")
        rebuilt = rebuilt.replace(before,after)
    need(rebuilt == engine and len(engine_inverse["edits"]) == 2,
         "the full engine adds only the existing bounds-checked buffer.copy_range primitive")
    need(type(initial["state"]) is list and len(initial["state"]) == 699024
         and all(type(value) is int and 0 <= value <= 255 for value in initial["state"]),
         "every byte of the complete source-created finite model state")
    state = bytes(initial["state"])
    same(state,initial["report"]["state"])
    need(initial["report"] == descriptor["complete_construct_report"]
         and initial["handles"] == initial["report"]["handles"],
         "whole source-model construction and all five original handles")
    same(snapshots["source-model-state.json"],release["initial_state_checkpoint"])
    same(snapshots["source-model-state.json"],descriptor["complete_initial_construct_state_checkpoint"])
    rows = descriptor["complete_rows"]
    need(set(rows) == {"baseline","error","mutations-TB","mutations-TAD","mutations-root"}
         and [len(rows[name]["rows"]) for name in (
             "baseline","error","mutations-TB","mutations-TAD","mutations-root")] == [5,2,27,17,17],
         "all complete baseline/error/foreign-descriptor model records")
    names = sorted(initial["handles"])
    need(names == ["compat","root","view0","view1","view2"]
         and [row["name"] for row in rows["baseline"]["rows"]] == ["root","compat","view0","view1","view2"],
         "the exact five original source-created descriptor identities")
    for row in rows["baseline"]["rows"]:
        observed = row["observed"]
        need(row["handle"] == initial["handles"][row["name"]]
             and set(observed) == {"u1542_rankn_adview_header_valid","coexist2778_descriptor_valid",
                 "u1542_rankn_adview_descriptor_valid","u1542_rankn_adview_public_state_valid",
                 "u1542_rankn_adview_admit","tad218_node_valid","tb221_descriptor_valid"},
             "all seven complete original/current baseline validators")
        need(all(observed[name]["result"] == "1" and observed[name]["error"] == "0"
                 for name in observed if name not in ("tad218_node_valid","tb221_descriptor_valid"))
             and observed["tad218_node_valid"]["result"] == ("0" if row["name"] == "compat" else "1")
             and observed["tb221_descriptor_valid"]["result"] == ("1" if row["name"] == "compat" else "0"),
             "full matching TAD/TB lineage results, including their original foreign refusals")
    mutation_summary = {}
    for name in ("mutations-TB","mutations-TAD","mutations-root"):
        accepted,refused,unchanged = [],[],[]
        for row in rows[name]["rows"]:
            if row.get("unchanged_control") is True:
                unchanged.append(row["label"])
                continue
            need(row["actual"]["result"] == row["expected_matching_result"],
                 "exact full selected-validator result: "+row["label"])
            need(row["descriptor"]["result"] == (
                    row["actual"]["result"] if row["old_descriptor"]["result"] == "0"
                    else row["old_descriptor"]["result"])
                 and row["public"]["result"] == (
                    row["actual"]["result"] if row["old_public"]["result"] == "0"
                    else row["old_public"]["result"]),
                 "the complete original descriptor/public validator keeps priority")
            (accepted if row["actual"]["result"] != "0" else refused).append(row["label"])
        mutation_summary[name] = dict(accepted=accepted,refused=refused,unchanged_controls=unchanged)
    need(sum(len(row["unchanged_controls"]) for row in mutation_summary.values()) == 1
         and "canonical-tag-uses-complete-canonical-validator" in mutation_summary["mutations-TB"]["accepted"],
         "accepted complete-validator mutation and no-op control are retained, not relabeled refusals")
    errors = rows["error"]["rows"]
    need([row["initial_error"] for row in errors] == ["0","7"]
         and [row["error"] for row in errors] == ["1","7"]
         and all(row["result"] == "0" and row["only_error_word_changes"] is True for row in errors),
         "whole original tversion/terror first-error and prior-error preservation")
    route_rows = descriptor["complete_source_routing_models"]
    need(route_rows == routing["complete_model_reports"]
         and set(route_rows) == {"header","record-fresh","private-command","entry","active",
                            "inactive-0","inactive-1","inactive-2","inactive-3","inactive-mixed"}
         and sum(row["total_checks"] for row in route_rows.values()) == routing["total_checks"] == 109322
         and routing["all_previous_reports_completely_equal"] is True,
         "all ten complete independently replayed activation/all-version model reports")
    graph = release["complete_graph"]
    need(graph["initial"] == identity(state) and graph["handles"] == initial["handles"]
         and graph["protocol"] == [211,1,4]
         and graph["status"] == "PASS_COMPLETE_120_RELEASE_ORDERS_IN_INTEGER_SOURCE_MODEL_ONLY"
         and graph["exact_full_state_reuse_only"] is True
         and len(graph["nodes"]) == release["unique_complete_states"] == 32
         and len(graph["edges"]) == release["unique_source_entry_transitions"] == 80,
         "every exact-state release node and all80 complete source entry transitions")
    nodes,edges = graph["nodes"],graph["edges"]
    need(graph["cursor"] == len(graph["todo"]) == len(edges)
         and nodes[0]["remaining"] == names and nodes[0]["source"] == identity(state)
         and all(node["id"] == index and len(node["remaining"]) == len(set(node["remaining"]))
                 and set(node["remaining"]) <= set(names) for index,node in enumerate(nodes)),
         "the full completed traversal queue and all32 state identities")
    for edge in edges:
        before,after = nodes[edge["from"]],nodes[edge["to"]]
        need(edge["name"] in before["remaining"]
             and after["remaining"] == [name for name in before["remaining"] if name != edge["name"]]
             and edge["before"] == before["source"] and edge["after"] == after["source"]
             and edge["status"] == "0" and edge["value"] == "1"
             and type(edge["source_instructions"]) is int and 0 < edge["source_instructions"] <= 10000000
             and set(edge["complete_tracked_source"]) == {"blocks","edges","calls"},
             "each full entry/release edge and bounded tracked source traversal")
        words = [3688527548797375560,1,96,0,211,1,4,int(initial["handles"][edge["name"]]),0,0,0,0]
        same(b"".join(value.to_bytes(8,"little") for value in words),edge["request"])
    for node in nodes:
        need(sorted(edge["name"] for edge in edges if edge["from"] == node["id"]) == node["remaining"],
             "every remaining object is released from every complete source state")
    actual_paths = []
    def visit(node,indices):
        outgoing = [(index,edge) for index,edge in enumerate(edges) if edge["from"] == node]
        if not outgoing:
            need(nodes[node]["remaining"] == [],"a path terminates only after all five releases")
            actual_paths.append(dict(order=[edges[index]["name"] for index in indices],
                edge_indices=indices,final_node=node,final_state=nodes[node]["source"]))
        else:
            for index,edge in outgoing:
                visit(edge["to"],indices+[index])
    visit(0,[])
    need(actual_paths == graph["complete_orders"]
         and len(actual_paths) == release["complete_order_count"] == 120
         and len({tuple(row["order"]) for row in actual_paths}) == 120,
         "the whole graph independently enumerates all120 unique full release orders")
    final = base64.b64decode(release["complete_final_state_base64"],validate=True)
    need(base64.b64encode(final).decode("ascii") == release["complete_final_state_base64"]
         and len(graph["terminal_audits"]) == 1,
         "the entire canonical final byte stream and full original terminal audit")
    terminal = graph["terminal_audits"][0]
    need(terminal["result"] == "0" and terminal["error"] == "0"
         and nodes[terminal["node"]]["remaining"] == []
         and terminal["source"] == nodes[terminal["node"]]["source"] == identity(final)
         and set(terminal["descriptors"]) == set(names)
         and all(row["live"] == row["public"] == row["inbound"] == "0"
                 for row in terminal["descriptors"].values()),
         "all five counters are zero and the original full audit returns0/error0")
    need(protocol["report"]["source_only"] is True and protocol["report"]["complete_rows"] == 15
         and len(protocol["report"]["results"]) == 15
         and protocol["state_blob"] == "f0a3bdc750682a887f86e851098d843bde604f32",
         "all original legacy-version observations remain bound to the full initial source state")
    for row in (descriptor["legacy_protocol_matrix"],release["protocol_difference_matrix"]):
        same(snapshots["legacy-release-model.json"],row)
    return dict(source=expected_source,
        complete_descriptor_evidence=identity(snapshots["descriptor-model.json"]),
        complete_initial_state_evidence=identity(snapshots["source-model-state.json"]),
        complete_release_evidence=identity(snapshots["release-model.json"]),
        complete_legacy_protocol_evidence=identity(snapshots["legacy-release-model.json"]),
        complete_routing_evidence=identity(snapshots["routing-model.json"]),
        complete_routing_control_source=identity(current_controls),
        complete_integer_interpreter=identity(engine),
        baseline_rows=5,error_rows=2,foreign_mutation_rows=61,mutation_results=mutation_summary,
        original_activation_and_routing_source_checks=109322,
        complete_release_states=32,source_entry_transitions=80,complete_release_orders=120,
        complete_final_state=identity(final),actual_main_release_protocol=[211,1,4],
        legacy_protocol_rows=15,whole_admission_read_only_claimed=False,
        hosted_JS_models_replayed_here=False,complete_pinned_hosted_evidence_rebound=True,
        native_executed=False,compiler_executed=False,actual_runtime_qualified=False,
        unmodified_continuation3104_qualified=False)


def check(main_source, donor_source):
    snapshots = {}
    for relative,pin in PINS.items():
        raw = read(ROOT/relative)
        same(raw,pin)
        snapshots[relative] = raw
    own_path = Path(__file__).resolve()
    own_raw = read(own_path)
    python_rows = [python_source(raw,ROOT/relative) for relative,raw in snapshots.items()
                   if relative.startswith(NAMESPACE) and relative.endswith(".py")]
    python_rows.append(python_source(own_raw,own_path))
    producer_path = ROOT/NAMESPACE/"compose.py"
    producer = load(producer_path,snapshots[NAMESPACE+"compose.py"],"coexist225_complete_source_producer")
    need(producer.SUPPORT == {key:PINS[key] for key in producer.SUPPORT}
         and set(producer.SUPPORT) == set(PINS)-{NAMESPACE+name for name in LOCAL_NAMES}
         and producer.LOCAL_INPUTS == {name:PINS[NAMESPACE+name] for name in producer.LOCAL_INPUTS}
         and set(producer.LOCAL_INPUTS) == {"source-edits.json","patches.hepta","descriptor-closure.json"},
         "all top-level producer dependencies and current physical source pins close exactly")
    inverse = constructor_inverse(producer,snapshots)
    candidate,source = producer.compose(main_source,donor_source)
    need(source["schema"] == "heptatorch.scoped-common2778-coexist225.source-admission.v1"
         and source["status"] == "PASS_COMPLETE_MAIN2778_UA225_SOURCE_INVERSES_ONLY"
         and source["functions"] == 2817 and source["parent_functions"] == 2809
         and source["main_functions"] == 2778 and source["donor_functions"] == 2492
         and source["source_only"] is True and source["native_executed"] is False
         and source["full_case12_native_qualified"] is False
         and source["unmodified_continuation3104_qualified"] is False,
         "the exact complete main-aware225 source-only admission")
    local = {name:snapshots[NAMESPACE+name] for name in LOCAL_NAMES}
    models = hosted_model_admission(candidate,producer,local)
    contract = json.loads(local["contract.json"])
    ledger = json.loads(local["source-edits.json"])
    need(contract["schema"] == "heptatorch.scoped-common2778-coexist225.contract.v1"
         and contract["source"] == identity(candidate)
         and contract["main"] == identity(main_source)
         and contract["donor2487"] == identity(donor_source)
         and contract["immediate_parent"] == source["immediate_parent"]
         and contract["donor2492"] == source["donor_coexistence_source"]
         and contract["functions"] == source["functions"]
         and contract["changed_functions"] == ledger["changed_names"]
         and contract["added_functions"] == ledger["added_names"]
         and contract["activation"] == source["activation"]
         and contract["existing_main_release_protocol"] == source["existing_main_release_protocol"]
         and contract["original_resource_limits_unchanged"] is True
         and contract["continuation221_version3_release_accepted"] is False
         and contract["whole_admission_read_only_claimed"] is False,
         "the full frozen contract agrees with the actual source/API/release boundaries")
    need(source["complete_partition"]["original"]["total_units"] == 53
         and source["complete_partition"]["current"]["total_units"] == 54
         and source["complete_partition"]["current"]["original_group_limits"] ==
             {"instructions":3600,"blocks":1000,"functions":65}
         and source["complete_descriptor_closure"]["complete_dependency_functions"] == 294
         and len(source["complete_descriptor_closure"]["complete_roots"]) == 20
         and source["complete_descriptor_closure"]["complete_admit_callers"] == producer.ADMIT_CALLERS,
         "all original partition limits, exact54 units and full20/294 dependency closures")
    actual_objects = [
        actual_code(producer,producer_path,snapshots[NAMESPACE+"compose.py"]),
        actual_code(types.SimpleNamespace(**globals()),own_path,own_raw)]
    for relative,raw in snapshots.items():
        need(read(ROOT/relative) == raw,"every complete source-gate input remains physically unchanged")
    need(read(own_path) == own_raw,"the whole running source checker remains unchanged")
    return dict(schema="heptatorch.scoped-common2778-coexist225.source-check.v1",
        status="PASS_COMPLETE_MAIN2778_UA225_SOURCE_GATE_ONLY",
        profile=source["profile"],functions=2817,
        original_source=identity(main_source),donor_source=identity(donor_source),
        source=identity(candidate),complete_source_admission=source,
        complete_constructor_inverse=inverse,complete_Python_source_checks=python_rows,
        complete_actual_module_code=actual_objects,complete_hosted_source_models=models,
        entire_original2809_source_gate_executed=True,
        entire_original2492_donor_constructor_executed=True,
        original_legacy_release_difference_retained=True,
        hosted_JS_models_replayed_here=False,
        source_only=True,compiler_executed=False,native_executed=False,
        runtime_qualified=False,full_case12_native_qualified=False,
        unmodified_continuation3104_qualified=False,public_qualification="HOLD",
        complete_inputs={str(ROOT/relative):identity(raw) for relative,raw in snapshots.items()},
        actual_checker=dict(path=str(own_path),source=identity(own_raw)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main",type=Path,required=True)
    parser.add_argument("--donor",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    main_path,donor_path = args.main.resolve(strict=True),args.donor.resolve(strict=True)
    main_raw,donor_raw = read(main_path),read(donor_path)
    proof = check(main_raw,donor_raw)
    need(read(main_path) == main_raw and read(donor_path) == donor_raw,
         "both entire aggregate inputs remain exact throughout the complete new gate")
    proof["input_paths"] = dict(main=str(main_path),donor=str(donor_path))
    output = args.output.resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("x",encoding="utf-8") as stream:
        stream.write(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:proof[key] for key in ("status","functions","original_source","donor_source",
        "source","source_only","runtime_qualified","unmodified_continuation3104_qualified",
        "public_qualification")},sort_keys=True))


if __name__ == "__main__":
    main()
