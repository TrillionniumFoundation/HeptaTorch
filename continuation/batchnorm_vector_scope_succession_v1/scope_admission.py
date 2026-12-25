"""Independent BatchNorm scope subcheck for the proven transparent vector_shape successor.

This module reads small fixed SOURCE originals only. It does not materialize a source
tree, invoke the historical whole-parent rebuild, compile HIA, or qualify a runtime.
The eventual producer must supply both complete current physical source gates.
"""
import collections
import hashlib
import json
import os
import stat
import sys
import types
from pathlib import Path, PurePosixPath

PREFIX = "continuation/batchnorm_vector_scope_succession_v1"
BATCHNORM = "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1"
TRANSPARENT = "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1"
INPUT_SCHEMA = "heptatorch.batchnorm-vector-scope-succession.input.v1"
FIXED = {
  "continuation/batchnorm_vector_scope_succession_v1/vector-arbitrary-prefix.json": {
    "blob_sha": "98e5ce572cde142135f4d2055c4214afd48b3f8c",
    "bytes": 942,
    "sha256": "9a42b869bfe8e3a1d67f8fa5d4152f7563e511a7e8c5324c40417be5a8b1f6f8"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/ALL_UNIT_CALLERS.json": {
    "blob_sha": "add92e3b1b1904168cba987bf5132c220cf84afc",
    "bytes": 378,
    "sha256": "345bab62db29fcabeb1314ff88c53bbb84fa08cf0631a6eb5735774916e05b93"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/effects/batchnorm_eval.json": {
    "blob_sha": "50606b7048a34e1e3a337f5ac27ce3c8f2fe98fb",
    "bytes": 33333,
    "sha256": "5fb8e5b8daa6b8cee58e32121f7c8915b1b077ced927a5cd7a5693af0a31c72d"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/F32_SCOPE.json": {
    "blob_sha": "6692e021ac64c97bb107869f863849d0a0ca973f",
    "bytes": 5286,
    "sha256": "af35f20e05ecb2f0aa6459b561f7ce31947b17c014f5c52f418f3b3755b0b76f"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/functions/after/batchnorm_eval.hepta": {
    "blob_sha": "0964e0f49821509fab7a038d7272cf917efa3d34",
    "bytes": 6333,
    "sha256": "7d1ca7b6b4230e0137c706ef4622cfa8a6265554be7dd156251184539ec99b3b"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/functions/before/batchnorm_eval.hepta": {
    "blob_sha": "7c58fd9450ad1f8e0fed8e0df73e78a38e83b62c",
    "bytes": 7119,
    "sha256": "f42518df2e1588a5d072b59704fed558564f3731b0a1f71e521c30f27da2895e"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/HISTORY.json": {
    "blob_sha": "6a0c519a0507a6e08a3d49b852b8a54cc5e47fb4",
    "bytes": 3612,
    "sha256": "ecd6d5e73b69fa8397bd7db9e76a2ae401221143be4e4f6f3a9deb4aa73c4924"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/history/intake_failed_v1.stderr.txt": {
    "blob_sha": "11078b73e638d1b43e387d77fbde25d9e8fc64f9",
    "bytes": 169,
    "sha256": "e41ee129bcb22e03fd64e4d65b28fc858867ff45f80dcf719940b2a6b2afa313"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/rebuild.py": {
    "blob_sha": "6cc2359c8679c890d8efb55bebe4cff54a57d11b",
    "bytes": 17978,
    "sha256": "391a2046ca949f3f7b410d202f83547d6034f43cc61ed04b8eae22f69d54e24b"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/absf.hepta": {
    "blob_sha": "b28c2f819b5caca047e8d507a392ea66fcb45edd",
    "bytes": 157,
    "sha256": "fa162c7353bffa29697dcacb1a149eb451c724055a347c057a4fc1b565a47350"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/binary.hepta": {
    "blob_sha": "9ba1278b232e348e58c7e2dd103b46d17603e7cd",
    "bytes": 2144,
    "sha256": "8ea9325fb04ef416f7542241ba5f8f1dadc7c1823b2e6480d992b25924ce4384"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/channel_view.hepta": {
    "blob_sha": "d796199f8de343ca6e1b2c584e5e60e4eee3146a",
    "bytes": 1010,
    "sha256": "dc7460b21f5a403e82445c02ffda0270c7b2ded10beaed6bb2f9900aca03070e"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/constant_tensor.hepta": {
    "blob_sha": "b465eb2984f821179dc80404ca2b24849e8f87bb",
    "bytes": 477,
    "sha256": "377f29715d3321f76b1f72dc47b7d5fff86fe17bd1c4b3ecfb0529faf531ffca"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/dptr.hepta": {
    "blob_sha": "5b91116e3d8f316fdb9748d6fde20d7e00e2c908",
    "bytes": 475,
    "sha256": "627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/ltf.hepta": {
    "blob_sha": "1505332e004b71ff03a04f2e43c84a76a2e05ac2",
    "bytes": 1572,
    "sha256": "3eafda2e76380164cc4a24fa0c4854565a4bd0e2e453d18d6fecd8e24699d220"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/normalization_output_layout.hepta": {
    "blob_sha": "97013b8161182153cb73b1d3e1c6341e2c1e9a72",
    "bytes": 1281,
    "sha256": "4405e11c2a1d41fe705a391f680c0b5f8406c005a280787ce512a0916fc5df1d"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/r43_local_getw_scan3920v1_19.hepta": {
    "blob_sha": "162008ec3e6d6c94c8e0a6f9323c0c25ddc6d846",
    "bytes": 833,
    "sha256": "39f5310dcc69a3adfc1e93d14bd688b53d17044a12711bb8b5d62a6c2785ad43"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/softmin_protocol_previous_command.hepta": {
    "blob_sha": "f8817049c30449b0015c2be271f9cb9e7185fdf4",
    "bytes": 42479,
    "sha256": "0fcbf95188e594a34f95aa12e5c5688b21e06e57975c5b2bae3040191f4fe11b"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/tensor_dtype.hepta": {
    "blob_sha": "ae36ea936c5c69d8367a2f14eefeeabef4814255",
    "bytes": 306,
    "sha256": "b96d8562f1423ef873cc8f94a9a876ef3351bca1416a16e1a50affc03cd70012"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/terror.hepta": {
    "blob_sha": "52a7d3a21e885a1d888690314f6cb22677a413de",
    "bytes": 449,
    "sha256": "8058f63f3042632c66768e0b52bf010559082fe9debaa9e967f69650e8673f7c"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/unary.hepta": {
    "blob_sha": "3a91c3bf6e1e7d607d455c98e699b0e6c58c2770",
    "bytes": 3116,
    "sha256": "68a96192e55f01fc1dc3da204819a75593c7f92cc3b23fae7c64eb45ca35f551"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/valid_f32.hepta": {
    "blob_sha": "737f43c3e7becc6f6bcff92755d3f59cc5f52d10",
    "bytes": 648,
    "sha256": "717927aa8a92d458f5f16a88f83bc59a91c52f452adc68f08aeb2798f7258bbd"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/valid.hepta": {
    "blob_sha": "dea3348b9a7d9fb73637dacbbdc25ae5b16b82ce",
    "bytes": 913,
    "sha256": "d25c91444200d2e713d4b206137ff67bac1b028991d6b818d4966a157ebe2151"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/scope-functions/vector_shape.hepta": {
    "blob_sha": "8f394f8c3f7a49dd7b73ffb4a3228dea3af97a0e",
    "bytes": 1042,
    "sha256": "dba59397bf54ed8f435ba4bc3ced6824b4c801a35518d2c3f1ce5ad5fc806f99"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/SOURCE_INDEX.json": {
    "blob_sha": "e3ef5076e80dd31c248391ce026745e8340d35fc",
    "bytes": 60658,
    "sha256": "ad1c05d223e1cbd8e01181f0cbb985d78687b268f10fb604c06af52bac783ab3"
  },
  "tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/TRANSFORM.py": {
    "blob_sha": "4bf2cd1dea8a941f455c94a1a1001d1195a76cd9",
    "bytes": 7622,
    "sha256": "1488fa568eaf40830eb7355b6dfcbc0437f25673e754a6a11f42a37aa1319dd2"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/effects/vector_shape.json": {
    "blob_sha": "8b36f6bb6f0bc88d4a650e4559ba77ad5b1832a9",
    "bytes": 8381,
    "sha256": "52bc5c9382da8bcb8ca910233811ad06b581a64115ca15823ba65bd44cc189cb"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/functions/after/vector_shape.hepta": {
    "blob_sha": "c7f64948a34951712a7516d1d4cde1d34972b005",
    "bytes": 989,
    "sha256": "c5f38ec7c88b82741a4dbf88af5fe2abe762a73c1898a94dd248353b34625479"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/functions/before/vector_shape.hepta": {
    "blob_sha": "8f394f8c3f7a49dd7b73ffb4a3228dea3af97a0e",
    "bytes": 1042,
    "sha256": "dba59397bf54ed8f435ba4bc3ced6824b4c801a35518d2c3f1ce5ad5fc806f99"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/guards/tensor_dtype.hepta": {
    "blob_sha": "ae36ea936c5c69d8367a2f14eefeeabef4814255",
    "bytes": 306,
    "sha256": "b96d8562f1423ef873cc8f94a9a876ef3351bca1416a16e1a50affc03cd70012"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/guards/valid_f32.hepta": {
    "blob_sha": "737f43c3e7becc6f6bcff92755d3f59cc5f52d10",
    "bytes": 648,
    "sha256": "717927aa8a92d458f5f16a88f83bc59a91c52f452adc68f08aeb2798f7258bbd"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/guards/valid.hepta": {
    "blob_sha": "dea3348b9a7d9fb73637dacbbdc25ae5b16b82ce",
    "bytes": 913,
    "sha256": "d25c91444200d2e713d4b206137ff67bac1b028991d6b818d4966a157ebe2151"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/rebuild.py": {
    "blob_sha": "6dea02562a1af24ad17c7088d11dc7a3280045fc",
    "bytes": 17945,
    "sha256": "2b62019c1808b58ebdd5f7821d439e45c16254d3de186f387835649f70ff92db"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/scopes/vector_shape.json": {
    "blob_sha": "148f2ed51bf4dde37b99e4462fb5e83baf444ba2",
    "bytes": 3548,
    "sha256": "1729760185ea45d9c081875654bdfd4e5047ddbd9c2f4ec2ba3a78a5d3d36833"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/SOURCE_INDEX.json": {
    "blob_sha": "029ed75b7ccf953f174e70a7992d5862a7a87676",
    "bytes": 67393,
    "sha256": "d0484ba4c01c206c3f24e49e9fbafdf09a17d95ba8b5f0ec7e97a3ac640fbd11"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/SPECIFICATIONS.json": {
    "blob_sha": "d351c2daa4b4fc2c97b60a1b7f1501647522abe4",
    "bytes": 2408,
    "sha256": "27a373af14165bf62dce64700878b94cb52144b6a2ddf1872731de0efde0c8b3"
  },
  "tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/TRANSFORM.py": {
    "blob_sha": "2802d523d91ae57dfeaa637c07b039027600ae82",
    "bytes": 13804,
    "sha256": "96292ef9913680ee79c0cb6ccd42d8afdd0fc89ea75a9a3f5a6ce65c978d6985"
  }
}
CONTRACT = {
    "original_scope_functions": 15,
    "physical_units_required_by_scope_subcheck": 64,
    "original_limits": 14,
    "historical_vector_bytes": 1042,
    "current_vector_bytes": 989,
    "only_scope_helper_succession": "vector_shape",
    "target": "batchnorm_eval",
    "future_producer_before_after_physical_gates_required": True,
    "final_parent_bound": False,
    "SOURCE_or_native_qualification": False,
}

def need(value, message):
    if not value:
        raise ValueError("BatchNorm vector scope succession: " + message)

def identity(raw):
    return {
        "blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }

def parse_json(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)

def read_file(path, expected=None, limit=2 * 1024 * 1024):
    path = Path(path)
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)), "absolute nonsymlink file")
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid", "st_size", "st_mtime_ns", "st_ctime_ns")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= limit, "complete regular single-link bounded file")
        state = tuple(getattr(before, k) for k in fields)
        raw = stream.read(limit + 1)
        need(len(raw) == before.st_size and len(raw) <= limit, "complete bounded file bytes")
        need(state == tuple(getattr(os.fstat(stream.fileno()), k) for k in fields), "open file unchanged")
    need(state == tuple(getattr(path.stat(), k) for k in fields), "path unchanged")
    if expected is not None:
        need(identity(raw) == {k: expected[k] for k in ("blob_sha", "bytes", "sha256")}, "complete file three identities")
    return raw

def module_from_bytes(path, raw, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value

def bind_inputs(repository, input_path, input_sha256):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12), "actual CPython 3.12")
    need(sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.flags.ignore_environment == 1 and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0, "actual -I -S -B with assertions")
    root = Path(repository)
    need(root.is_absolute() and root.is_dir() and not any(p.is_symlink() for p in (root, *root.parents)), "absolute actual repository")
    input_path = Path(input_path)
    need(input_path == root / PREFIX / "input.json", "fixed input path")
    input_raw = read_file(input_path)
    need(hashlib.sha256(input_raw).hexdigest() == input_sha256, "external full input SHA256")
    I = parse_json(input_raw)
    need(set(I) == {"schema", "program", "files", "counts", "contract", "qualification"}, "exact input fields")
    need(I["schema"] == INPUT_SCHEMA and I["contract"] == CONTRACT and I["qualification"] is False, "separate source subcheck contract")
    need(I["program"]["path"] == PREFIX + "/scope_admission.py", "fixed program path")
    program_raw = read_file(root / I["program"]["path"], I["program"])
    need(Path(__file__).absolute() == root / I["program"]["path"], "actual fixed loaded program")
    expected_files = dict(FIXED)
    expected_files[I["program"]["path"]] = {k: I["program"][k] for k in ("blob_sha", "bytes", "sha256")}
    need(I["files"] == expected_files, "complete selected runtime mapping")
    bodies = {}
    for relative, expected in I["files"].items():
        path = PurePosixPath(relative)
        need(not path.is_absolute() and path.as_posix() == relative and all(x not in ("", ".", "..") for x in path.parts) and "\\" not in relative, "fixed safe source path")
        bodies[relative] = read_file(root / relative, expected)
    need(bodies[I["program"]["path"]] == program_raw, "program reread")
    counts = {"files": len(bodies), "python": sum(p.endswith(".py") for p in bodies), "bytes": sum(map(len, bodies.values()))}
    need(I["counts"] == counts, "complete selected runtime counts")
    J = module_from_bytes(root / BATCHNORM / "rebuild.py", bodies[BATCHNORM + "/rebuild.py"], "original_batchnorm_scope")
    T = module_from_bytes(root / TRANSPARENT / "TRANSFORM.py", bodies[TRANSPARENT + "/TRANSFORM.py"], "original_vector_transform")
    CJ = module_from_bytes(root / TRANSPARENT / "rebuild.py", bodies[TRANSPARENT + "/rebuild.py"], "original_vector_prefix")
    BG = module_from_bytes(root / BATCHNORM / "TRANSFORM.py", bodies[BATCHNORM + "/TRANSFORM.py"], "original_batchnorm_transform")
    E = J.parse(bodies[BATCHNORM + "/SOURCE_INDEX.json"])
    TE = J.parse(bodies[TRANSPARENT + "/SOURCE_INDEX.json"])
    need(len(E["limits"]) == 14 and E["limits"] == TE["limits"], "original fourteen limits agree")
    return {"root": root, "J": J, "T": T, "CJ": CJ, "BG": BG, "E": E, "TE": TE, "I": I, "bodies": bodies, "input_path": input_path, "input_identity": identity(input_raw)}

def recheck_inputs(binding):
    need(identity(read_file(binding["input_path"])) == binding["input_identity"], "whole input unchanged")
    for relative, expected in binding["I"]["files"].items():
        need(read_file(binding["root"] / relative, expected) == binding["bodies"][relative], "complete fixed input unchanged")

def verify_vector_projection(binding):
    recheck_inputs(binding)
    J, T, CJ = binding["J"], binding["T"], binding["CJ"]
    ns = binding["root"] / TRANSPARENT
    V = binding["TE"]["variants"]["ten-transparent-cfg"]
    row = V["changed"]["vector_shape"]
    before = J.get(ns, row["before"])
    after = J.get(ns, row["after"])
    original_helper = J.get(binding["root"] / BATCHNORM, binding["E"]["variants"]["batchnorm-branch"]["scope_functions"]["vector_shape"])
    need(before == original_helper and len(before) == 1042 and len(after) == 989, "historical helper and exact current successor")
    specifications = J.parse(J.get(ns, V["specifications"]))
    selected = [x for x in specifications if x["name"] == "vector_shape"]
    need(len(selected) == 1 and selected[0]["before"] == J.pin(before), "one complete original specification")
    projected, effect = T.apply(before, selected[0])
    need(projected == after and J.enc(effect) == J.get(ns, row["effect"]), "original complete transparent algorithm and exact whole effect")
    need(effect["whole_before"].encode() == before and effect["whole_after"].encode() == after and effect["complete_function_inverse"] is True, "whole before and inverse binding")
    h0, e0, b0 = T.parse(before, "vector_shape")
    h1, e1, b1 = T.parse(after, "vector_shape")
    T.typed(b0)
    T.typed(b1)
    T.dominators(b0, e0)
    T.dominators(b1, e1)
    need(h0 == h1 and e0 == e1, "full original ABI and entry")
    calls0 = [line for block in b0.values() for line in block["lines"][:-1] if " = call(" in line]
    calls1 = [line for block in b1.values() for line in block["lines"][:-1] if " = call(" in line]
    need(calls0 == calls1 and len(calls0) == 5, "all five whole calls in original order")
    prefix = CJ.arbitrary_prefix(T, before, after, effect)
    expected_prefix = binding["bodies"][PREFIX + "/vector-arbitrary-prefix.json"]
    need(J.enc(prefix) == expected_prefix, "original arbitrary-u64 zero partition proof")
    scope = J.parse(J.get(ns, row["scope"]))
    need(scope["complete_before"] == J.pin(before) and scope["complete_after"] == J.pin(after) and scope["gate_proof"] == effect["F32_gate"], "historical full vector scope and effect")
    guards = {}
    for name, pin in V["guards"].items():
        original = J.get(ns, pin)
        bn_original = J.get(binding["root"] / BATCHNORM, binding["E"]["variants"]["batchnorm-branch"]["scope_functions"][name])
        need(original == bn_original and J.pin(original) == scope["original_guard_helpers"][name], "complete original guard helper")
        guards[name] = identity(original)
    recheck_inputs(binding)
    return {
        "schema": "heptatorch.batchnorm-vector.local-transparent-proof.v1",
        "status": "PASS_LOCAL_VECTOR_TRANSPARENT_SCOPE_PREMISE",
        "before": identity(before),
        "after": identity(after),
        "whole_effect": identity(J.get(ns, row["effect"])),
        "complete_original_effect": effect,
        "complete_arbitrary_prefix": prefix,
        "original_guard_helpers": guards,
        "original_vector_scope": identity(J.get(ns, row["scope"])),
        "historical_vector_callers_are_not_current_parent_admission": True,
        "current_parent_bound": False,
        "current_all_unit_callers_checked": False,
        "SOURCE_or_native_qualification": False,
    }

def verify_current_scope(ns,V,G,old,new,units,owners,M,effects,*,binding):
 J=binding["J"];pin,parse,get,unit_callers,read,module=J.pin,J.parse,J.get,J.unit_callers,J.read,J.module
 need(Path(ns)==binding["root"]/BATCHNORM and V==binding["E"]["variants"]["batchnorm-branch"] and G is binding["BG"],"exact original BatchNorm scope objects")
 need(V["proof_kind"]=="batchnorm" and set(V["changed"])=={"batchnorm_eval"},"only BatchNorm target")
 need(M.LIMITS==binding["E"]["limits"] and len(M.LIMITS)==14,"original fourteen physical limits")
 need(len(units)==64 and len({u["name"] for u,raw,p in units})==64,"complete supplied sixty-four units")
 core={}
 for u,raw,p in units:
  if u["name"] in M.SUPPORT:continue
  for name,body in p["definitions"].items():
   need(name not in core and owners[name]==u["name"],"unique complete current core owner")
   core[name]=body
 need(core==old["definitions"] and set(owners)==set(core),"all supplied core unit bodies equal complete current before")
 need(set(old["definitions"])==set(new["definitions"]) and old["signatures"]==new["signatures"],"whole current definitions and typed ABI set")
 for name,body in old["definitions"].items():
  if name!="batchnorm_eval":need(new["definitions"][name]==body,"all other current functions unchanged")
 vector_proof=verify_vector_projection(binding)
 vector_before=binding["bodies"][TRANSPARENT+"/functions/before/vector_shape.hepta"]
 vector_after=binding["bodies"][TRANSPARENT+"/functions/after/vector_shape.hepta"]
 need(old["definitions"]["vector_shape"]==new["definitions"]["vector_shape"]==vector_after and owners["vector_shape"]=="scan3920v1_19","actual current vector retained without replacement")
 row=V["changed"]["batchnorm_eval"];body=old["definitions"]["batchnorm_eval"]
 need(body==get(ns,row["before"]) and new["definitions"]["batchnorm_eval"]==get(ns,row["after"]),"exact complete BatchNorm target before and after")
 projected,actual_effect=G.apply(body)
 need(projected==new["definitions"]["batchnorm_eval"] and J.enc(actual_effect)==get(ns,row["effect"]),"complete original BatchNorm algorithm and whole effect")
 need(set(effects)=={"batchnorm_eval"} and J.enc(effects["batchnorm_eval"])==J.enc(actual_effect),"exact caller-provided complete BatchNorm effect")
 scope=parse(get(ns,V["scope"]));callers=collections.defaultdict(set)
 for n,b in old["definitions"].items():
  for t in M.CALL.findall(b):callers[t.decode()].add(n)
 for n,e in V["scope_functions"].items():
  original=get(ns,e)
  if n=="vector_shape":assert original==vector_before and old["definitions"][n]==vector_after
  else:assert old["definitions"][n]==original
  if n not in V["changed"]:assert new["definitions"][n]==old["definitions"][n]
 actual={n:unit_callers(M,units,n)for n in V["changed"]}
 assert actual==parse(get(ns,V["all_unit_callers"]))
 if V["proof_kind"]=="batchnorm":
  assert set(V["changed"])=={"batchnorm_eval"}and scope["owner"]==owners["batchnorm_eval"]=="scan3920v1_19"
  body=old["definitions"]["batchnorm_eval"];after=new["definitions"]["batchnorm_eval"]
  assert scope["target"]==pin(body)
  assert body.split(b"block b4",1)[0]==after.split(b"block b4",1)[0]
  assert b'{"function":"valid_f32"}'in body.split(b"block b1",1)[0]
  assert b'v27:u64 = const() {"value":2}\n  v28:bool = compare.lt(v26,v27)\n  branch v28 b3(v17) b4('in body
  helper=old["definitions"]
  assert b'{"function":"valid"}'in helper["valid_f32"]and b'{"function":"tensor_dtype"}'in helper["valid_f32"]
  assert b'v11:u64 = const() {"value":0}\n  v12:bool = compare.ne(v10,v11)\n  branch v12 b3(v7) b4(v7)'in helper["valid_f32"]
  assert b'v6:u64 = const() {"value":4}\n  v7:bool = compare.gt(v5,v6)\n  branch v7 refuse(s_inspect)'in helper["valid"]
  assert b'v3:u64 = const() {"value":576}'in helper["tensor_dtype"]
  assert b'{"function":"valid_f32"}'in helper["vector_shape"]and b'v15:u64 = const() {"value":1}'in helper["vector_shape"]
  assert set(scope["scope_helpers"])==set(V["scope_functions"])and len(V["scope_functions"])==15
  for n,e in scope["scope_helpers"].items():
   if n=="vector_shape":assert e==pin(vector_before)and pin(helper[n])==pin(vector_after)
   else:assert e==pin(helper[n])
  assert len(actual["batchnorm_eval"])==1 and set(actual["batchnorm_eval"])==set(scope["all_actual_unit_callers"])
  for n,row in scope["all_actual_unit_callers"].items():assert actual["batchnorm_eval"][n]["function"]==row["function"]
  for n,row in scope["direct_protocol_caller"].items():
   assert row["function"]==pin(helper[n])and row["owner"]==owners[n]and row["direct_callers"]==sorted(callers[n])
   assert row["calls"]==sorted({t.decode()for t in M.CALL.findall(helper[n])})
  proof=effects["batchnorm_eval"]
  assert proof["before_nonterminator_instructions"]==proof["after_nonterminator_instructions"]==79
  assert proof["removed_blocks"]==["b6","b8","b12","b16"]and len(proof["changed_terminator_blocks"])==7
  assert all({"b0","b2","b4"}<=set(proof[d][n])for d in("before_dominators","after_dominators")for n in proof["changed_terminator_blocks"])
 else:
  assert V["proof_kind"]=="gather-concat"and set(V["changed"])=={"gather","concat_shape"}
  read(ns/V["scope_verifier"]["path"],V["scope_verifier"]);SG=module(ns/V["scope_verifier"]["path"],"original_gather_scope")
  assert SG.verify_scope(G,old["definitions"],callers)==scope["parent_scope"]
  assert scope["parent_scope"]==scope["common_scope"]
  for n,e in scope["support"].items():assert pin(old["definitions"][n])==e
 J.verify_history(ns,V)
 recheck_inputs(binding)
 return {"schema":"heptatorch.batchnorm-current-vector-scope-subcheck.v1","status":"PASS_CURRENT_BATCHNORM_SCOPE_SUBCHECK","whole_original_scope":V["scope"],"all_actual_unit_callers":actual,"scope_functions":len(V["scope_functions"]),"original_guard_helpers_unchanged":True,"only_scope_helper_succession":"vector_shape","complete_vector_proof":vector_proof,"current_vector_callers":unit_callers(M,units,"vector_shape"),"historical_vector_callers_reused_as_current":False,"whole_original_verify_scope_preserved":True,"complete_producer_before_after_physical_gates_required":True,"SOURCE_or_native_qualification":False}
