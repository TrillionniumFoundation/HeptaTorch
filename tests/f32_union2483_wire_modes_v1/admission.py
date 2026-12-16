"""Admit the complete2483 union image with all frozen mode, cold-build and F32 lifecycle predicates."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "tests/f32_current_protocol_controls_v1/controls.py": {
        "bytes": 11065,
        "sha256": "43306aa41a6f4cefa7ade8ff7f51db501151ee461f36be295f63d255290f87e8"
    },
    "tests/f32_current_protocol_controls_v1/source-edits.json": {
        "bytes": 4033,
        "sha256": "00fb02b5a9f990a6af947c2653431763eec2d499fce53c4936947ab417e466ed"
    },
    "tests/acquire2440_f32_public_ad_lifecycle_v4/lifecycle.py": {
        "bytes": 66340,
        "sha256": "edb35e752bc3c0ea522cbd8a2858e3ef04108ba60d0222786abbfff61daa2bab"
    },
    "tests/acquire2440_f32_public_ad_lifecycle_v4/derive.py": {
        "bytes": 19710,
        "sha256": "9fbcd2d1ef06af47167f6b2e64928db98c8f4b81b69a977be9a7840c7f54a722"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/compose.py": {
        "bytes": 32042,
        "sha256": "2b37939c63b875b545bdd1a918b0b25a74bc64b995164bce4fe69ce9806aa4a5"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/build.py": {
        "bytes": 14815,
        "sha256": "677f7161ce08e8cda0ee6677daacff49ba3431b84553bdde07f50c6d7c93e646"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
        "bytes": 6372,
        "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
        "bytes": 18770,
        "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
    },
    "tools/current_runtime/linker_image16_v1/portable.py": {
        "bytes": 3844,
        "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
    },
    "tools/stack_budget/inspect_stack.py": {
        "bytes": 4962,
        "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
    },
    "tests/f32_explicit_factory_modes_v1/cases.py": {
        "bytes": 5649,
        "sha256": "49d8e8a8abd6017f6fa0c3c94158948187f185e74c063d0eed389bab4d9b7242"
    },
    "tests/f32_explicit_factory_modes_v1/reference.py": {
        "bytes": 23229,
        "sha256": "bf288824e3ccf3b02ad96fdb30d1c61f47d377f99bfb21df65336875ca28abaa"
    },
    "tests/f32_explicit_factory_modes_v1/reference_rows.py": {
        "bytes": 26700,
        "sha256": "2c33e8d83b23e2a0a777e35550659b78875b3d8ec0dac376daab6487c196d765"
    },
    "tests/f32_explicit_factory_modes_v1/reference-edits.json": {
        "bytes": 81622,
        "sha256": "eb85b531a84655720479ab8f84f6382b679a03f2417672eb2df80dda69a8169f"
    },
    "tests/f32_explicit_factory_modes_v1/admission.py": {
        "bytes": 28127,
        "sha256": "8f8c20d1819aca13ee444a470e613e86fd27e45b5f37fbff43395ee57322bead"
    },
    "tests/f32_explicit_factory_modes_v1/native.py": {
        "bytes": 8596,
        "sha256": "f7c3be83e039ebf079ddfbbc8ad51b80ab5545b9270cf292ba36d5856cccf615"
    },
    "tests/f32_explicit_factory_modes_v1/replay.py": {
        "bytes": 9863,
        "sha256": "aa3fc8ea30428a6bc3742c8caeb04a4187c0d5e8f4ee6806594b89940b2d1045"
    },
    "tests/f32_explicit_factory_modes_v1/negative.py": {
        "bytes": 4521,
        "sha256": "a466978d1690d58ac24624a2b3cca3520e4fdff743519ad511123f35ff33dc07"
    },
    "tests/f32_explicit_factory_modes_v1/collect.py": {
        "bytes": 6955,
        "sha256": "ae5e1602dfd9cd7dc460e6b37b9ab131a24af66eaac6536bf571e9e1c69c6fd0"
    },
    "tests/f32_explicit_factory_modes_v1/reference_custody.py": {
        "bytes": 10846,
        "sha256": "b4353a5df4832b8accaa9623fca7c29e6e8d19846e1d9e22420bad9f2ebe6bdd"
    },
    "tests/f32_explicit_factory_modes_v1/launch.py": {
        "bytes": 5407,
        "sha256": "c7bba94a4855bfe4cff3c673c0fae858e4fc3d2677b30e557ba11b08ee42d7b3"
    },
    "tests/f32_explicit_factory_modes_v1/qualify.py": {
        "bytes": 27236,
        "sha256": "a92996b839f7bdcdab93600be83c29c0da9c73d1d73fb007b9aafb8bf297f904"
    },
    "tests/f32_explicit_factory_modes_v1/qualification-edits.json": {
        "bytes": 16673,
        "sha256": "be4e09d90b1cb21c9f4363d9c786fb87575eced0b6c2cfa1be1baf11d1f48ced"
    },
    "tests/f32_explicit_wire_modes_v1/adapter.py": {
        "bytes": 10535,
        "sha256": "812a3ea4742ee7d26a038b9e62c1f3fee72745a49f83d46b4afa716b2598ae26"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/compose.py": {
        "bytes": 22752,
        "sha256": "0cd5d3f52382c696ab56ea0a332c44d9398a16f52e611fe4c2f76ac61aee24a8"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/build.py": {
        "bytes": 18269,
        "sha256": "0456ddba2cc56aaef71527f5fd422372520fa83137fd465b44e24bf426cbfd7a"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/changes.hepta": {
        "bytes": 7549,
        "sha256": "53342c1531668475e534282e46654b7930686bc9d633cbb92303ea7bf4412294"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/source-edits.json": {
        "bytes": 272172,
        "sha256": "99e3822bcde7052e97b91311a7c7068e2b7f36959835b7cc345e65e41a71a168"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
        "bytes": 23515,
        "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
        "bytes": 19708,
        "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    },
    "tools/current_runtime/linker_input32_v1/portable.py": {
        "bytes": 18771,
        "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/changes.hepta": {
        "bytes": 86837,
        "sha256": "6acfdee62ed171c5b9ef1684c677d12215f9be09262a32717db90041c5349d22"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/source-edits.json": {
        "bytes": 794263,
        "sha256": "f89e90790ca2c2fa333b3de916f34944efb1036ca9991e4ada5dd16f401e03a1"
    },
    "tools/current_runtime/linker_image16_v1/native-lock.json": {
        "bytes": 1029,
        "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/compose.py": {
        "bytes": 36602,
        "sha256": "cff0b44b4a5ba6d98720d3be24bb6257403e7b3c6910e7621f413d9285ee1ac9"
    },
    "reports/f32_factory_mode_transport_v1/complete-candidate2454.hepta": {
        "bytes": 7659142,
        "sha256": "34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314"
    },
    "reports/f32_factory_explicit_modes_v1/original2440.hepta": {
        "bytes": 7567571,
        "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/patch.py": {
        "bytes": 38249,
        "sha256": "0176571bd3d81c2fc9ac74348387e849b2a343994356c9dc663112637c385853"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/source-edits.json": {
        "bytes": 57886,
        "sha256": "afd5a463b75798e362d9bdec69e62b2dc9bdf02c807e1a80433194a82df01c7e"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/kernels.hepta": {
        "bytes": 44353,
        "sha256": "b34c4a6ba5fe8ccfbe38506bac2783f24ab71fcbcc25e3652e0975c145868f95"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/changes.hepta": {
        "bytes": 43686,
        "sha256": "36169e793b51de035f2589c15d5a144b0333d9f15070ec42e313eae0838e6e57"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/patch.py": {
        "bytes": 15950,
        "sha256": "6748297a0e540bd8cd8d00141213d4ae674a0e1d8412fe800be5628fc65a3a21"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/source-edits.json": {
        "bytes": 7653,
        "sha256": "550b7508a6091dca8e479421a4c90a9679b0244e8f2225504f8e3db7b159bb92"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/changes.hepta": {
        "bytes": 2140,
        "sha256": "11bec758c241f16c995ba522f79d9c038410b56b891fdb7a3ed198d55234b71b"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/patch.py": {
        "bytes": 19445,
        "sha256": "c62b49c5c0166c87e908fc9eb01de5279251f3f38ccc9867307a7c4c4d6b5fe5"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/source-edits.json": {
        "bytes": 12570,
        "sha256": "1fd73488a8680f7f8b070f9251ef5cbb70433ae9dc10ef435788ca1e1917a174"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/kernels.hepta": {
        "bytes": 4262,
        "sha256": "4e3a675ee76def44940a63a93b6d6a392a0d9e04d731487c4839240ee78a680e"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/changes.hepta": {
        "bytes": 10847,
        "sha256": "7bb16e8dfa322eb4ec5f48ae182a63d784b3b5db89f0cb6544157771a5b5e9f0"
    },
    "tools/current_runtime/rankn_int32_compare_v1/patch.py": {
        "bytes": 22521,
        "sha256": "0beb86f328997ec2156ebe507ee422920092572d88d4456402fd15f339702c26"
    },
    "tools/current_runtime/rankn_int32_compare_v1/source-edits.json": {
        "bytes": 15155,
        "sha256": "24cbd1872d52bad87015084cc68ae572da424a6f48b53780c83d07c40451d12d"
    },
    "tools/current_runtime/rankn_int32_compare_v1/kernels.hepta": {
        "bytes": 13606,
        "sha256": "fa646523bf0cac28e01161a0948c0a4a856bee47fe9b6bf31c73786be8f82097"
    },
    "tools/current_runtime/rankn_int32_compare_v1/command.hepta": {
        "bytes": 3778,
        "sha256": "b2f79542c62b9ad2e0b5f7dd841f652868bb41a3134cf61914ad35d656510263"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/patch.py": {
        "bytes": 29102,
        "sha256": "ffb19400dad6f6218d5efdfde704e0a5763f5db9a492d6dc710a12ab2e199ba1"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/source-edits.json": {
        "bytes": 15313,
        "sha256": "1645c1bc0a286fb0f713a77182f52f69f23934f8a7c669b4a059c3801580f2f0"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/kernels.hepta": {
        "bytes": 11427,
        "sha256": "88fabee987446d702f5151c24e8837fc379b95570f2b7f804546868b7323cac2"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/command.hepta": {
        "bytes": 3782,
        "sha256": "cdb8c55bbda3a3a7717c72acdc9c2a41f2eab71b50c7844d0c6ce3e42f78d2e7"
    },
    "tools/current_runtime/nested_options_f32_modes_union_v1/compose.py": {
        "bytes": 28603,
        "sha256": "fd7ae30ebbca60db8641cb3ed57e8da02fecc741425b5995b048fcac083af532"
    },
    "tools/current_runtime/nested_options_f32_modes_union_v1/source-edits.json": {
        "bytes": 24466,
        "sha256": "cb4c2d274596d12443c59ec3c8e478ea99d16790a4bf3047347ba5b89bb3b877"
    },
    "reports/nested_options_f32_modes_union_v1/original2469.hepta": {
        "bytes": 7642280,
        "sha256": "c05114cd1435e82c330ec6dd4e074aa40c3953c8fd82096cedbda2133f4db817"
    },
    "reports/nested_options_f32_modes_union_v1/complete-candidate2483.hepta": {
        "bytes": 7733851,
        "sha256": "d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0"
    },
    "tools/current_runtime/nested_options_f32_modes_union_v1/build.py": {
        "bytes": 31962,
        "sha256": "809416ad2fd96502060fa78e6a2c6803e37d9f089a66bf59c26db6e4435ecb95"
    },
    "tests/f32_explicit_wire_modes_v1/admission.py": {
        "bytes": 33689,
        "sha256": "3176f919304228dc978b225bfa02547a633161a14963901ece84fc59b6aac7c2"
    },
    "tests/f32_explicit_wire_modes_v1/qualification-edits.json": {
        "bytes": 140124,
        "sha256": "13646d6dd9d3e2dd1ade8918c24284c249b602be0885878bb8de2eac223745f4"
    },
    "tests/f32_union2483_wire_modes_v1/adapter.py": {
        "bytes": 10535,
        "sha256": "812a3ea4742ee7d26a038b9e62c1f3fee72745a49f83d46b4afa716b2598ae26"
    }
}
PROFILE = "nestedf32modesunion_2483"
PREFIX = "hianestedf32modesunion"
FUNCTIONS = 2483
PARENT = {"bytes":7567571,"sha256":"c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"}
MODE_PARENT = {"bytes":7653654,"sha256":"8383f0c7d5ce8d3075f41dc0ab4414ab8dd575b3367dbbe71ddb48bf3f87f3cd"}
RECEIVING_PARENT = {"bytes":7642280,"sha256":"c05114cd1435e82c330ec6dd4e074aa40c3953c8fd82096cedbda2133f4db817"}
WIRE_DONOR = {"bytes":7659142,"sha256":"34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314"}
CURRENT = {"bytes":7733851,"sha256":"d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0"}
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
BUILDER = "tools/current_runtime/nested_options_f32_modes_union_v1/build.py"
CONSTRUCTOR = "tools/current_runtime/nested_options_f32_modes_union_v1/compose.py"
PARENT_PATH = "reports/f32_factory_explicit_modes_v1/original2440.hepta"
RECEIVING_PARENT_PATH = "reports/nested_options_f32_modes_union_v1/original2469.hepta"
WIRE_DONOR_PATH = "reports/f32_factory_mode_transport_v1/complete-candidate2454.hepta"
RNG_PATH = "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"
OWNER_PATH = "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"


def need(ok, reason):
    if not ok:
        raise ValueError("complete2483 F32 wire admission: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def complete_read(path):
    need(path.is_file() and not path.is_symlink(), "ordinary nonsymlink file: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    need(all(getattr(before, key) == getattr(after, key) for key in
             ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode")),
         "unchanged complete physical read: " + str(path))
    return raw, stat.S_IMODE(before.st_mode)


class Inputs:
    def __init__(self):
        self.values = {}

    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw, mode = complete_read(path)
        fact = identity(raw)
        need(expected is None or (type(expected) is str and fact["sha256"] == expected)
             or (type(expected) is dict and fact == expected), "whole file identity: " + str(path))
        old = self.values.get(path)
        need(old is None or old == (raw, mode), "bound input changed: " + str(path))
        self.values[path] = (raw, mode)
        return raw

    def json(self, path):
        return json.loads(self.read(path))

    def recheck(self):
        result = {}
        for path, (raw, mode) in self.values.items():
            need(complete_read(path) == (raw, mode), "every complete input and mode unchanged")
            result[str(path)] = dict(mode=mode, **identity(raw))
        return result


def load_fixed(relative, name):
    path = ROOT / relative
    raw, mode = complete_read(path)
    need(identity(raw) == PINS[relative], "complete fixed module: " + relative)
    ast.parse(raw, filename=str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(complete_read(path) == (raw, mode), "fixed module source unchanged after import")
    return module


lifecycle = load_fixed("tests/acquire2440_f32_public_ad_lifecycle_v4/lifecycle.py",
                       "f32_union2483_original_complete_lifecycle")
derivation = load_fixed("tests/acquire2440_f32_public_ad_lifecycle_v4/derive.py",
                        "f32_union2483_original_complete_code_predicates")
constructor = load_fixed(CONSTRUCTOR, "f32_union2483_complete_constructor")
builder = load_fixed(BUILDER, "f32_union2483_complete_native_build_driver")
partitioner = load_fixed("tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
                         "f32_union2483_original_complete_partitioner")
portable_wrapper = load_fixed("tools/current_runtime/linker_image16_v1/portable.py",
                              "f32_union2483_original_complete_image16_wrapper")
inspector = load_fixed("tools/stack_budget/inspect_stack.py", "f32_union2483_original_complete_stack_reader")
parent_admission = load_fixed("tests/f32_explicit_factory_modes_v1/admission.py",
                              "f32_union2483_complete_default_source_parent")
wire_parent_admission = load_fixed("tests/f32_explicit_wire_modes_v1/admission.py",
                                   "f32_union2483_complete_wire_source_parent")
adapter = load_fixed("tests/f32_union2483_wire_modes_v1/adapter.py",
                     "f32_union2483_complete_per_call_adapter")


def source_binding(application, inputs):
    paths = dict(parent=ROOT / RECEIVING_PARENT_PATH, donor=ROOT / WIRE_DONOR_PATH,
                 common=ROOT / PARENT_PATH, rng=ROOT / RNG_PATH, owners=ROOT / OWNER_PATH)
    expected = dict(parent=RECEIVING_PARENT, donor=WIRE_DONOR, common=PARENT,
                    rng=parent_admission.constructor.SUPPORT["rng03"],
                    owners=parent_admission.constructor.SUPPORT["owners"])
    need(tuple(paths) == tuple(expected) == constructor.ARGUMENTS
         == ("parent", "donor", "common", "rng", "owners"),
         "all five complete current constructor inputs in the original declared order")
    raw = {name: inputs.read(path, expected[name]) for name, path in paths.items()}
    source, proof = constructor.compose(*(raw[name] for name in constructor.ARGUMENTS))
    constructor_raw = inputs.read(ROOT / CONSTRUCTOR, PINS[CONSTRUCTOR])
    proof["constructor"] = identity(constructor_raw)
    proof["input_paths"] = {name: str(path.resolve(strict=True)) for name, path in paths.items()}
    proof["input_identities"] = {name: identity(value) for name, value in raw.items()}
    source_raw = inputs.read(application / "composed/aggregate.hepta", CURRENT)
    actual = inputs.json(application / "composed/source-admission.json")
    need(source_raw == source and canonical(actual) == canonical(proof),
         "every field of the reexecuted complete2483 constructor and all three source inverses")
    need(proof["schema"] == "heptatorch.nested-options-f32-modes-union.source.v1"
         and proof["status"] == "PASS_COMPLETE2483_F32_MODE_UNION_SOURCE_AND_INVERSES"
         and proof["profile"] == PROFILE and proof["prefix"] == PREFIX
         and proof["functions"] == FUNCTIONS
         and proof["source"] == CURRENT and proof["parent"] == RECEIVING_PARENT
         and proof["donor"] == WIRE_DONOR and proof["common"] == PARENT
         and proof["complete_parent_inverse_identity"] == RECEIVING_PARENT
         and proof["complete_donor_inverse_identity"] == WIRE_DONOR
         and proof["complete_common_inverse_identity"] == PARENT,
         "complete exact current source and immutable2469,2454 and2440 ancestors")
    ledger_path = ROOT / "tools/current_runtime/nested_options_f32_modes_union_v1/source-edits.json"
    ledger_raw = inputs.read(ledger_path, PINS[ledger_path.relative_to(ROOT).as_posix()])
    ledger = json.loads(ledger_raw)
    need(proof["complete_fixed_source_ledger"] == identity(ledger_raw)
         and proof["complete_deterministic_partition"] == ledger["expected_partition"]
         and proof["required_same_image_tests"] == ledger["required_same_image_tests"]
         and proof["old_outer_cold_admission_reexecuted"] is False
         and proof["old_numerical_qualification_transferred"] is False
         and proof["runtime_qualified"] is False
         and proof["public_qualification"] == "HOLD",
         "entire current source-only ancestry, exact planner and untransferred numerical obligations")
    for path, fact in proof["inputs"].items():
        inputs.read(Path(path), fact)
    need(inputs.read(application / "source/runtime.hepta") == source,
         "whole partition runtime equals the current constructor result")
    units = partitioner.partition(source, raw["rng"], raw["owners"], PREFIX)
    parsed = partitioner.build.parse_source(source)
    manifest = dict(schema="heptatorch.complete-runtime-source.v1", name=PROFILE,
        runtime=dict(path="runtime.hepta", sha256=identity(source)["sha256"],
                     **{key: parsed[key] for key in ("functions", "blocks", "instructions")}),
        units=[dict(name=name, path="units/" + name + ".hepta", sha256=identity(value)["sha256"])
               for name, value in units])
    need(len(units) == proof["units"] == 44 and parsed["functions"] == FUNCTIONS
         and inputs.read(application / "source/manifest.json") == partitioner.build.json_bytes(manifest),
         "all44 full current source units and exact canonical manifest regenerated")
    for entry, (name, value), planned in zip(
            manifest["units"], units, proof["complete_deterministic_partition"]["units"]):
        need(entry["name"] == name == planned["name"]
             and identity(value) == {key: planned[key] for key in ("bytes", "sha256")}
             and inputs.read(application / "source" / entry["path"]) == value,
             "every complete current partition source equals the full original planner output")
    return source, proof, manifest, units


def cold_binding(application, label, source, manifest, units, inputs):
    directory = application / label
    raw = inputs.read(directory / "build.json")
    report = json.loads(raw)
    implementation, portable_source, portable_proof = portable_wrapper.module()
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["profile"] == PROFILE
         and report["functions"] == FUNCTIONS and report["units_planned"] == 44
         and report["source_sha256"] == CURRENT["sha256"]
         and report["compiler_sha256"] == COMPILER and report["linker_sha256"] == LINKER
         and report["limits"] == implementation.LIMITS
         and report["linker_image16_derivation"] == portable_proof
         and report["objects_reused"] is False and report["all_inputs_unchanged"] is True
         and report["historical_runtime_executed"] is report["result_executable_executed"] is False
         and report["torch_executed"] is report["runtime_qualified"] is False
         and report["full_pytorch_rewrite_complete"] is False and report["link_exit"] == 0,
         "entire current cold-build status, native tools, source scope and original fixed limits")
    runtime, checked, summary = implementation.check_sources(manifest, application / "source", inputs.read)
    need(runtime == source and all(report[key] == value for key, value in summary.items()),
         "all complete original portable source/module/call-graph predicates reexecuted")
    need(inputs.read(directory / "runtime.hepta") == source
         and inputs.read(directory / "manifest.json") == partitioner.build.json_bytes(manifest),
         "whole per-cold source and manifest snapshots")
    for path, expected in report["inputs"].items():
        inputs.read(Path(path), expected)
    for name, expected in (("stack-module-compiler", COMPILER), ("stack-linker-session", LINKER)):
        tool = directory / "toolchain" / name
        need(identity(inputs.read(tool))["sha256"] == expected and stat.S_IMODE(tool.stat().st_mode) == 0o500,
             "whole fixed executable native tool snapshot")
    need(len(report["units"]) == 44 and len(report["processes"]) == 45,
         "exact44 compiler plus1 linker processes")
    object_bytes, views = [], []
    for entry, expected_unit, (name, raw_source), (_, checked_source, parsed) in zip(
            manifest["units"], report["units"], units, checked):
        need(name == entry["name"] == expected_unit["name"] and raw_source == checked_source,
             "complete original unit order")
        need(inputs.read(directory / (name + ".hepta")) == raw_source,
             "whole cold input source copy")
        obj = inputs.read(directory / (name + ".o"))
        need(identity(obj) == dict(bytes=expected_unit["object_bytes"],
                                  sha256=expected_unit["object_sha256"])
             and expected_unit == dict(name=name, source_sha256=identity(raw_source)["sha256"],
                 object_sha256=identity(obj)["sha256"], object_bytes=len(obj),
                 functions=parsed["functions"], blocks=parsed["blocks"], instructions=parsed["instructions"],
                 compiler_exit=0, compiler_stderr_bytes=0)
             and len(obj) <= implementation.LIMITS["object_bytes"]
             and obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H", obj, 16)[0] == 1
             and struct.unpack_from("<H", obj, 18)[0] == 62,
             "every complete native object and all original parsed source/unit fields")
        object_bytes.append(obj)
        views.append(inspector.inspect(raw_source, obj))
    budget = inspector.longest(views)
    need(budget["maximum_path_bytes"] <= implementation.LIMITS["stack_path_bytes"]
         and report["stack"] == {key: value for key, value in budget.items() if key != "per_function_path_bytes"}
         and report["stack_inspector_sha256"] == PINS["tools/stack_budget/inspect_stack.py"]["sha256"],
         "complete actual native stack proof reexecuted with the original stack inspector")
    request = b"HIACGS01" + struct.pack("<3Q", len(object_bytes), 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in object_bytes)
    need(inputs.read(directory / "link.request.bin") == request
         and len(request) <= implementation.LIMITS["link_bytes"], "entire actual native link input")
    image = inputs.read(directory / "heptatorch")
    need(identity(image) == dict(bytes=report["native_bytes"], sha256=report["native_sha256"])
         and stat.S_IMODE((directory / "heptatorch").stat().st_mode) == 0o500
         and len(image) <= implementation.LIMITS["image_bytes"]
         and image[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H", image, 16)[0] == 2
         and struct.unpack_from("<H", image, 18)[0] == 62,
         "whole actual x86-64 executable and exact original mode")
    process_names = [name for name, _ in units] + ["link"]
    payloads = [raw_source for _, raw_source in units] + [request]
    products = object_bytes + [image]
    for row, name, payload, product in zip(report["processes"], process_names, payloads, products):
        need(row["name"] == name and row["started"] is True
             and row["exit_code"] == 0 and row["stdout_EOF"] is row["stderr_EOF"] is True
             and not row.get("timed_out", False)
             and row["input_bytes"] == len(payload) and row["input_sha256"] == identity(payload)["sha256"]
             and row["stdout_bytes"] == len(product) and row["stdout_sha256"] == identity(product)["sha256"]
             and row["stderr_bytes"] == 0 and row["stderr_sha256"] == identity(b"")["sha256"]
             and inputs.read(directory / (name + ".stderr")) == b"",
             "every actual compiler/linker input, output, EOF and failure predicate")
    return dict(label=label, report=identity(raw), source_sha256=report["source_sha256"],
        native=identity(image), units=report["units"], stack=report["stack"], limits=report["limits"],
        original_complete_portable_source_identity=identity(portable_source),
        original_complete_portable_derivation=portable_proof), object_bytes, image


def admit(binary, candidate):
    binary, candidate = Path(binary).resolve(strict=True), Path(candidate).resolve(strict=True)
    application = candidate.parent
    need(candidate == application / "candidate.json" and binary == application / "cold-a/heptatorch",
         "complete current candidate and first independently compiled native image")
    inputs = Inputs()
    report = inputs.json(candidate)
    for relative, expected in PINS.items():
        inputs.read(ROOT / relative, expected)
    source, proof, manifest, units = source_binding(application, inputs)
    donor_proof = proof["complete_F32_mode_and_wire_donor_admission"]
    need(report["schema"] == "heptatorch.nested-options-f32-modes-union.cold-build.v1"
         and report["status"] == "PASS_COMPLETE2483_F32_MODE_UNION_TWO_COLD_BUILDS_ONLY"
         and report["profile"] == PROFILE and report["functions"] == FUNCTIONS
         and report["parent_functions"] == 2469 and report["donor_functions"] == 2454
         and report["common_functions"] == 2440 and report["source"] == CURRENT
         and donor_proof["parent_functions"] == 2440 and donor_proof["functions"] == 2454
         and donor_proof["parent_source"] == MODE_PARENT
         and donor_proof["mode_parent_functions"] == 2452
         and report["wire_record"] == proof["wire_record"] == adapter.WIRE_RECORD
         and donor_proof["complete_factory_mode_source_admission"]["source"] == MODE_PARENT
         and donor_proof["changed_original_functions"] == ["backward_command", "command"]
         and donor_proof["unchanged_original_functions"] == 2438
         and donor_proof["unchanged_mode_parent_functions"] == 2451
         and all(donor_proof[key] is True for key in (
             "unchanged_original_entry_frame_Owner_transaction_and_post_command_sync",
             "unchanged_original221_handlers", "original_Owner_layout_unchanged",
             "no_new_Owner_mode_state", "no_new_allocator_or_Version_writes"))
         and report["common_source"] == donor_proof["original_source"] == PARENT
         and report["parent_source"] == RECEIVING_PARENT and report["donor_source"] == WIRE_DONOR
         and donor_proof["source"] == WIRE_DONOR
         and report["compiler_sha256"] == COMPILER
         and report["linker_sha256"] == LINKER
         and report["all_inputs_unchanged"] is report["complete_objects_and_native_reproduced"] is True
         and report["complete_original_portable_source_object_stack_and_process_predicates_executed"] is True
         and report["complete_object_count"] == 44 and report["native_tool_processes"] == 90
         and report["default_flags"] == dict(deterministic_algorithms=False, fill_uninitialized_memory=True)
         and report["native_runtime_executed"] is report["actual_Torch_executed"] is False
         and report["historical_runtime_or_objects_reused"] is report["numerical_qualification_transferred"] is False
         and report["runtime_qualified"] is report["full_pytorch_rewrite_complete"] is False
         and report["public_qualification"] == "HOLD",
         "complete actual2483 build and the entire immutable2454 mode/wire source scope")
    need(report["compose_host_timeout_seconds"] == 7200
         and report["native_resource_limits_changed"] is False
         and report["complete_current_ancestry_and_dependency_predicates_executed"] is True
         and report["complete_fixed_source_count"] == len(proof["inputs"])
         and proof["unchanged_parent_functions"] == 2467
         and proof["all_newer_parent_numeric_and_layout_bodies_byte_identical"] is True
         and proof["both_complete_parent_sources_independently_reconstructed"] is True,
         "all complete current ancestry and dependency predicates with unchanged native limits")
    cold, objects, images = [], [], []
    for label in ("cold-a", "cold-b"):
        fact, obj, image = cold_binding(application, label, source, manifest, units, inputs)
        cold.append(fact)
        objects.append(obj)
        images.append(image)
    need(objects[0] == objects[1] and images[0] == images[1]
         and report["native"] == identity(images[0])
         and [{key: value for key, value in row.items() if not key.startswith("original_complete_portable_")}
              for row in cold] == report["cold_builds"]
         and report["complete_source_admission"] == identity(inputs.read(application / "composed/source-admission.json"))
         and report["manifest"] == identity(inputs.read(application / "source/manifest.json")),
         "all88 objects, both whole native images and every reported cold-source field")
    expected_labels, expected_timeouts = ["compose", "partition", "cold-a", "cold-b"], [7200, 600, 7200, 7200]
    need(len(report["processes"]) == 4, "complete four supervised construction stages")
    python = report["processes"][0]["argv"][0]
    compiler = application.parent / "toolchain/hepta-stack-budget/native/stack-module-compiler"
    linker = application.parent / "linker16/generator-session-linker-image16"
    expected_argv = [
        [python, "-I", "-S", "-B", str(ROOT / CONSTRUCTOR),
         "--parent", str(ROOT / RECEIVING_PARENT_PATH),
         "--donor", str(ROOT / WIRE_DONOR_PATH), "--common", str(ROOT / PARENT_PATH),
         "--rng", str(ROOT / RNG_PATH),
         "--owners", str(ROOT / OWNER_PATH), "--output", str(application / "composed")],
        [python, "-I", "-S", "-B", str(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"),
         "--runtime", str(application / "composed/aggregate.hepta"), "--rng", str(ROOT / RNG_PATH),
         "--owners", str(ROOT / OWNER_PATH), "--name", PROFILE, "--prefix", PREFIX,
         "--output", str(application / "source")]]
    for label in ("cold-a", "cold-b"):
        expected_argv.append([python, "-I", "-S", "-B",
            str(ROOT / "tools/current_runtime/linker_image16_v1/portable.py"),
            "--manifest", str(application / "source/manifest.json"),
            "--source-root", str(application / "source"), "--compiler", str(compiler),
            "--linker", str(linker), "--output", str(application / label)])
    for row, label, timeout, argv in zip(report["processes"], expected_labels, expected_timeouts, expected_argv):
        directory = application / "processes" / label
        need(inputs.json(directory / "process.json") == row
             and row["label"] == label and row["timeout_seconds"] == timeout and row["argv"] == argv
             and row["started"] is True and type(row["pid"]) is int and row["pid"] > 0
             and row["exit_code"] == 0 and row["timed_out"] is False
             and row["stdout_EOF"] is row["stderr_EOF"] is True
             and row["cwd"] == str(ROOT)
             and identity(inputs.read(directory / "stdout.bin")) == row["stdout"]
             and inputs.read(directory / "stderr.bin") == b""
             and row["stderr"] == identity(b""),
             "all complete outer process receipts, argv and original declared deadlines")
    required = {str(ROOT / name) for name in builder.PINS}
    required.update((str(ROOT / BUILDER), str(Path(python).resolve(strict=True)),
                     str(ROOT / PARENT_PATH), str(ROOT / RECEIVING_PARENT_PATH),
                     str(ROOT / WIRE_DONOR_PATH), str(compiler), str(linker)))
    required.update(proof["inputs"])
    need(set(report["complete_inputs"]) == required,
         "the entire actual builder input census with no omitted or extra entries")
    for path, fact in report["complete_inputs"].items():
        expected = {key: fact[key] for key in ("bytes", "sha256")}
        original = inputs.read(Path(path), expected)
        need(stat.S_IMODE(Path(path).stat().st_mode) == fact["mode"]
             and inputs.read(application / fact["path"], expected) == original
             and stat.S_IMODE((application / fact["path"]).stat().st_mode) == 0o400,
             "all complete original build inputs and immutable retained copies")
    return dict(schema="heptatorch.f32-union2483-wire-modes.complete-runtime-admission.v1",
        functions=FUNCTIONS, source_sha256=CURRENT["sha256"], native_sha256=identity(images[0])["sha256"],
        paired_build_report=identity(inputs.read(candidate)), source_admission=identity(inputs.read(application / "composed/source-admission.json")),
        complete_original_source_restored=True, unchanged_receiving_parent_functions=2467,
        complete_common_source=PARENT, receiving_parent_source=RECEIVING_PARENT,
        wire_donor_source=WIRE_DONOR, donor_unchanged_original_functions=2438,
        mode_parent_source=MODE_PARENT, mode_parent_functions=2452,
        donor_unchanged_mode_parent_functions=2451, wire_record=adapter.WIRE_RECORD,
        complete_current_cold_builds=cold, complete_source_identity=identity(source),
        all88_objects_and_two_native_images_rechecked=True,
        complete_original_stack_and_process_predicates_rechecked=True,
        complete_inputs=inputs.recheck(), native_executed_by_admission=False,
        actual_Torch_executed_by_admission=False, historical_numerical_PASS_transferred=False)


def frozen_predicates():
    modules = dict(lifecycle.predicate_modules(), lifecycle=lifecycle,
        admission=lifecycle.admission, derive=derivation,
        frozen_lifecycle_admission=lifecycle.admission.core,
        current_acquire_image_admission=lifecycle.admission.current_core)
    return {name: derivation.assert_actual_module(module) for name, module in modules.items()}


def frozen_source_inverses():
    return dict(complete_current_source_derivations=qualification_source_inverses(),
                complete_wire_parent_source_derivations=wire_parent_admission.qualification_source_inverses(),
                complete_default_source_derivations=parent_admission.qualification_source_inverses(),
                complete_original_six_inverses=derivation.derive_all(),
                complete_frozen_lifecycle_inverses=lifecycle.admission.successor_source_proof(),
                complete_CodeType_reference_stability=derivation.code_reference_stability(),
                complete_typed_constant_controls=derivation.code_constant_controls())


def producer_paths():
    controls = constructor.check_sources()
    current_inputs = {Path(path).resolve(strict=True) for path in controls["inputs"]}
    need(all(path.is_relative_to(ROOT) for path in current_inputs),
         "all current complete constructor dependencies have physical repository paths")
    return sorted({*lifecycle.admission.producer_paths(), *wire_parent_admission.producer_paths(),
                   *current_inputs, *(ROOT / relative for relative in PINS),
                   *(HERE / name for name in ("admission.py", "adapter.py", "native.py", "replay.py", "negative.py", "launch.py", "qualify.py", "qualification-edits.json")),
                   ROOT / PARENT_PATH, ROOT / RECEIVING_PARENT_PATH, ROOT / WIRE_DONOR_PATH,
                   ROOT / RNG_PATH, ROOT / OWNER_PATH})


DEFAULT_MODE = dict(deterministic_algorithms=False, fill_uninitialized_memory=True, warn_only=False)


def query_abi(build):
    need(build["schema"] == "heptatorch.f32-union2483-wire-modes.complete-runtime-admission.v1"
         and build["functions"] == FUNCTIONS and build["source_sha256"] == CURRENT["sha256"]
         and build["complete_original_source_restored"] is True
         and build["all88_objects_and_two_native_images_rechecked"] is True
         and build["wire_record"] == adapter.WIRE_RECORD
         and build["mode_parent_source"] == MODE_PARENT
         and build["receiving_parent_source"] == RECEIVING_PARENT
         and build["wire_donor_source"] == WIRE_DONOR
         and build["complete_common_source"] == PARENT
         and build["unchanged_receiving_parent_functions"] == 2467
         and build["donor_unchanged_original_functions"] == 2438
         and build["donor_unchanged_mode_parent_functions"] == 2451,
         "complete admitted current source and all scoped ancestor predicates before physical observations")
    return dict(current_functions=FUNCTIONS, current_source=CURRENT,
        exact_receiving_parent=RECEIVING_PARENT, exact_wire_donor=WIRE_DONOR, exact_common_parent=PARENT,
        source_admission=build["source_admission"], native_sha256=build["native_sha256"],
        complete_current_cold_builds=build["complete_current_cold_builds"],
        all_three_complete_source_inverses_reexecuted=True,
        unchanged_receiving_parent_functions=2467,
        complete_donor_source_scope=dict(source=WIRE_DONOR,
            whole_original2440_source_restored=True, unchanged_original_functions=2438,
            complete_mode_parent_source=MODE_PARENT, mode_parent_functions=2452,
            unchanged_mode_parent_functions=2451, old_backward_ABI_preserved=True,
            all_original_getter_and_reference_count_bodies_unchanged=True,
            explicit_modes_only_in_new_function_arguments=True, no_new_Owner_storage=True),
        actual_explicit_wire_record=adapter.WIRE_RECORD,
        current_typed_IEEE_and_layout_parent_preserved=True,
        full_old_donor_transitive_closure_byte_identical=False,
        complete_current_F32_dependency_closure_bound_by_source_admission=True,
        current_numerical_equivalence_requires_complete_new_image_execution=True,
        default_factory_mode=DEFAULT_MODE, historical_numerical_qualification_transferred=False)

# These are unchanged process/custody helpers from the frozen lifecycle gate.
# They do not admit the old2440 image and do not transfer an old numerical result.
load = lifecycle.admission.load
sha = lifecycle.admission.sha
completed = lifecycle.admission.completed
current_binding = lifecycle.admission.current_binding
ORIGINAL_PINS = lifecycle.admission.ORIGINAL_PINS
bind = admit


DERIVATION_PARENT = "tests/f32_explicit_wire_modes_v1"
DERIVATION_PARENTS = {
    "admission.py": {
        "bytes": 33689,
        "sha256": "3176f919304228dc978b225bfa02547a633161a14963901ece84fc59b6aac7c2"
    },
    "adapter.py": {
        "bytes": 10535,
        "sha256": "812a3ea4742ee7d26a038b9e62c1f3fee72745a49f83d46b4afa716b2598ae26"
    },
    "native.py": {
        "bytes": 10488,
        "sha256": "a3d7ced1b00148cd860c74a13a7e11e66102bab52eacfd379cfddae192bfaf4d"
    },
    "replay.py": {
        "bytes": 12028,
        "sha256": "8a2e20019098c2de21335c80bd08419604bac4328016467db608a221eadb6c80"
    },
    "negative.py": {
        "bytes": 4689,
        "sha256": "df99ffc55725b3453c2b22b22c0fce191743f440b0118c48d4d18ea9bc03506c"
    },
    "launch.py": {
        "bytes": 5758,
        "sha256": "94cecb5eefd6c14922dc5973bccf95e4683da82d07a8bbe1486d182db568e5ce"
    },
    "qualify.py": {
        "bytes": 30519,
        "sha256": "761de778f7c3b5bb85e140e6ea23cbe0077e9496eab6c3c05269b5c900bb98a4"
    }
}

def qualification_source_inverses():
    """Check each complete physical successor source against its frozen full parent."""
    ledger_path = HERE / "qualification-edits.json"
    ledger_raw, ledger_mode = complete_read(ledger_path)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.f32-union2483-wire-modes.complete-qualification-source.v1"
         and set(ledger["derived"]) == set(DERIVATION_PARENTS)
         and set(ledger["authored"]) == set(),
         "entire independently declared current source census")
    result = {}
    for name, expected in DERIVATION_PARENTS.items():
        old = ROOT / DERIVATION_PARENT / name
        original, old_mode = complete_read(old)
        current, new_mode = complete_read(HERE / name)
        row = ledger["derived"][name]
        need(row["original"] == expected == identity(original)
             and row["derived"] == identity(current), "complete frozen and current source identity")
        forward = original
        journal = []
        for edit in row["edits"]:
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(set(edit) == {"before", "after", "count"} and before and after and before != after
                 and type(count) is int and count > 0 and forward.count(before) == count,
                 "exact positive complete-source edit multiplicity")
            positions, cursor = [], 0
            for index in range(count):
                position = forward.find(before, cursor)
                need(position >= 0, "complete forward edit position")
                positions.append(position + index * (len(after) - len(before)))
                cursor = position + len(before)
            journal.append((before, after, positions))
            forward = forward.replace(before, after)
        need(forward == current, "every current successor source byte reconstructed")
        position_inverse = current
        for before, after, positions in reversed(journal):
            for position in reversed(positions):
                need(position_inverse[position:position + len(after)] == after,
                     "complete exact-position inverse span")
                position_inverse = (position_inverse[:position] + before
                                    + position_inverse[position + len(after):])
        need(position_inverse == original, "every frozen source byte restored by position inverse")
        inverse = current
        for edit in reversed(row["edits"]):
            before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(inverse.count(after) == count, "exact full-source reverse multiplicity")
            inverse = inverse.replace(after, before)
        need(inverse == original and complete_read(old) == (original, old_mode)
             and complete_read(HERE / name) == (current, new_mode),
             "every original byte restored and both physical sources unchanged")
        result[name] = dict(original=expected, current=identity(current),
            complete_original_inverse=True, complete_position_inverse=True,
            complete_global_inverse=True, complete_edit_count=len(row["edits"]))
    authored = {}
    for name, expected in ledger["authored"].items():
        raw, mode = complete_read(HERE / name)
        need(identity(raw) == expected, "whole separately authored current source")
        ast.parse(raw, filename=str(HERE / name))
        need(complete_read(HERE / name) == (raw, mode), "authored source unchanged")
        authored[name] = expected
    need(complete_read(ledger_path) == (ledger_raw, ledger_mode), "entire source ledger unchanged")
    return dict(complete_ledger=identity(ledger_raw), derived=result, authored=authored,
        all_complete_current_source_bytes_bound=True, native_executed=False)


def source_preflight():
    """Read all current receiving sources and live fixed parents without constructing or executing native code."""
    inputs = Inputs()
    for relative, expected in PINS.items():
        inputs.read(ROOT / relative, expected)
    own, own_mode = complete_read(HERE / "admission.py")
    inverses = frozen_source_inverses()
    controls = constructor.check_sources()
    need(controls["schema"] == "heptatorch.nested-options-f32-modes-union.source-controls.v1"
         and controls["status"] == "PASS_COMPLETE2483_FIXED_NATIVE_BRANCH_SOURCE_CONTROLS"
         and controls["functions"] == FUNCTIONS
         and controls["source_only"] is True
         and controls["whole_source_constructed"] is False
         and controls["native_built"] is controls["native_executed"] is False
         and controls["actual_Torch_executed"] is controls["runtime_qualified"] is False
         and controls["old_image_qualification_transferred"] is False
         and controls["public_qualification"] == "HOLD",
         "entire current source-control API and its explicitly unexecuted qualification scope")
    for path, expected in controls["inputs"].items():
        inputs.read(Path(path), expected)
    current_controls = load_fixed("tests/f32_current_protocol_controls_v1/controls.py",
                                  "f32_union2483_current_protocol_control_source")
    protocol = current_controls.source_proof(lifecycle)
    modules = dict(complete_frozen_lifecycle=lifecycle, complete_original_derivation=derivation,
        current_constructor=constructor, current_builder=builder,
        complete_wire_parent=wire_parent_admission, complete_default_parent=parent_admission,
        current_adapter=adapter, current_protocol_controls=current_controls)
    actual = {name: derivation.assert_actual_module(module) for name, module in modules.items()}
    physical_current = {name: identity(inputs.read(HERE / name))
                        for name in (*DERIVATION_PARENTS, "qualification-edits.json")}
    need(qualification_source_inverses() == inverses["complete_current_source_derivations"]
         and current_controls.source_proof(lifecycle) == protocol
         and all(derivation.assert_actual_module(module) == actual[name]
                 for name, module in modules.items())
         and complete_read(HERE / "admission.py") == (own, own_mode),
         "all complete current sources, fixed protocol controls and actual parent CodeTypes unchanged")
    return dict(schema="heptatorch.f32-union2483-wire-modes.source-preflight.v1",
        status="PASS_COMPLETE2483_WIRE_RECEIVING_SOURCES_AND_ORIGINAL_INVERSES",
        profile=PROFILE, functions=FUNCTIONS, expected_current_source=CURRENT,
        receiving_parent=RECEIVING_PARENT, wire_donor=WIRE_DONOR, common_parent=PARENT,
        admission=identity(own), complete_source_inverses=inverses,
        complete_native_branch_source_controls=controls,
        complete_current_protocol_control_source=protocol,
        complete_actual_fixed_parent_CodeTypes=actual,
        complete_current_source_files=physical_current, complete_inputs=inputs.recheck(),
        all_complete_inputs_unchanged=True, current_source_count=len(physical_current),
        complete_cold_admission_executed_here=False, source_only=True,
        native_executed_here=False, actual_Torch_executed_here=False,
        old_numerical_qualification_transferred=False, public_qualification="HOLD")
