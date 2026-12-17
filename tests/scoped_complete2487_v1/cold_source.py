"""Read every complete2487 source and replay complete historical receiver inverses."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PINS = {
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
    "tools/current_runtime/linker_input32_v1/portable.py": {
        "bytes": 18771,
        "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
    },
    "tools/current_runtime/linker_image16_v1/portable.py": {
        "bytes": 3844,
        "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
    },
    "tools/current_runtime/linker_image16_v1/native-lock.json": {
        "bytes": 1029,
        "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
    },
    "tools/stack_budget/inspect_stack.py": {
        "bytes": 4962,
        "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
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
    "tools/current_runtime/scoped_view_positive_depth64_v1/constructor-edits.json": {
        "bytes": 26448,
        "sha256": "cc54aee6c063dc94d048c47e62cf502cb5731054a093ab47c6e284c2d083b355"
    },
    "reports/f32_factory_explicit_modes_v1/original2440.hepta": {
        "bytes": 7567571,
        "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
    },
    "reports/public_leaf_canonical_handle_v1/candidate2440.hepta": {
        "bytes": 7567779,
        "sha256": "56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e"
    },
    "reports/scoped_view_positive_depth64_v1/candidate2440.hepta": {
        "bytes": 7567782,
        "sha256": "4218262ea9225cb826701e5bf736248c499c3d7bdab8d1811aa1de465ef6ffb8"
    },
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
    "tools/current_runtime/legacy_autograd_session_v1/gateways.hepta": {
        "bytes": 9050,
        "sha256": "ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674"
    },
    "tools/current_runtime/unified_autograd_v1/gateways.hepta": {
        "bytes": 20427,
        "sha256": "e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c"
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
    "reports/scoped_legacy_session_v1/parent2444.hepta": {
        "bytes": 7577708,
        "sha256": "e28312eed4dbc3e74cd26e588a2b888f4419be8066e5f2fdd160776efd38b335"
    },
    "reports/scoped_legacy_session_v1/candidate2444.hepta": {
        "bytes": 7577711,
        "sha256": "865e1749b336e74e6284ffd3d663448406c8d7d76809a197e843e53874b62422"
    },
    "tools/current_runtime/legacy_autograd_session_v1/source-edits.json": {
        "bytes": 96416,
        "sha256": "16ceac2c37761447d4c440993d7f1f7000c07db6f39eb5c0dbb146c33bdf6e7e"
    },
    "tests/unified_autograd_isolation_v1/run.py": {
        "bytes": 25073,
        "sha256": "e88ae70119673dafd05104bedd28f5459cd4028ed8e3903a1010bc4f40dc2d12"
    },
    "reports/legacy_autograd_session_v1/original2483.hepta": {
        "bytes": 7734059,
        "sha256": "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
    },
    "tools/current_runtime/scoped_complete2487_v1/compose.py": {
        "bytes": 34058,
        "sha256": "da10159e9583b0c8bd7af2801552592d1b897f103a0d4964f6dd2f56f1d87e29"
    },
    "tools/current_runtime/scoped_complete2487_v1/source-edits.json": {
        "bytes": 2014486,
        "sha256": "eb4b66b512b110e6bedef3e377d890d3df40ce662bad2ce5827c1e90dd4eece5"
    },
    "tools/current_runtime/scoped_complete2487_v1/gateways.hepta": {
        "bytes": 9878,
        "sha256": "b057a2e3f440bad939bc90022da8a738b8169c43eec13f9ead5668bd7eeb7861"
    },
    "tools/current_runtime/scoped_complete2487_v1/constructor-edits.json": {
        "bytes": 59492,
        "sha256": "6ea84ba3d7731f3189bcdda78dd07314b350c7559cd54ce4e165e89dc03f6794"
    },
    "reports/scoped_complete2487_v1/parent2487.hepta": {
        "bytes": 7743997,
        "sha256": "a1ecae31e33faca0edbc76ae2b54387c36ba1f007e372f7ab8aabd20e299cffc"
    },
    "reports/scoped_complete2487_v1/candidate2487.hepta": {
        "bytes": 7744000,
        "sha256": "b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"
    },
    "reports/scoped_complete2487_v1/original2487.hepta": {
        "bytes": 7743169,
        "sha256": "2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552"
    },
    "tools/current_runtime/scoped_complete2487_v1/build.py": {
        "bytes": 31897,
        "sha256": "029cae023510b85728b4d5cca02306f2ed7016a781d9076d1c34f5764769b1ab"
    },
    "tools/current_runtime/scoped_complete2487_v1/build-edits.json": {
        "bytes": 63417,
        "sha256": "d934e0e403b822b619478fff149a22f45f0cf64c21cb4beeeb448220a43b56ac"
    },
    "tests/scoped_complete2487_v1/admission.py": {
        "bytes": 27135,
        "sha256": "255adeff1f404c88beef8e314d1b07b35f1d88914ea03856bbf454c4e9aea2de"
    },
    "tests/scoped_complete2487_v1/admission-edits.json": {
        "bytes": 45806,
        "sha256": "c569a1f6e3a2aa056790a4fb64b5d43aa532fdd0535e829dfc6136663ba02823"
    },
    "tests/scoped_complete2487_v1/native_admission.py": {
        "bytes": 24295,
        "sha256": "712b8342e013df4f7d21521bf40e28583131c586ba5e37d9308ba86ca3de65e8"
    },
    "tests/scoped_complete2487_v1/native-admission-edits.json": {
        "bytes": 39063,
        "sha256": "cf585da9d9edaa4bd3a9eed655d5bed8307376f8ffb88fc8d715a729360e2b90"
    },
    "tools/current_runtime/scoped_legacy_session_v1/build.py": {
        "bytes": 23322,
        "sha256": "57dcbf2642c1ae001a8a4190f36b526bfe2cb34ab549b573696ba36895e443fe"
    },
    "tests/scoped_legacy_session_v1/admission.py": {
        "bytes": 24603,
        "sha256": "839675bf2470b98a1adea7e72c46d9d66d934174801e8560aaad8ec3e8f1a88a"
    },
    "tests/scoped_legacy_session_v1/native_admission.py": {
        "bytes": 23672,
        "sha256": "6863ea1b735a9d2c782e6aa63a0b0c0c178defcbb1f69c773f9f04d49244c0e2"
    }
}

def need(value, message):
    if not value:
        raise AssertionError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def positions(text, word):
    need(word != "", "nonempty literal edit")
    found = []
    offset = 0
    while True:
        index = text.find(word, offset)
        if index < 0:
            return found
        found.append(index)
        offset = index + len(word)

def inverse(inputs, path):
    ledger = json.loads(inputs[path])
    original = inputs[ledger["original_path"]].decode("ascii")
    current = inputs[ledger["path"]].decode("ascii")
    need(ledger["original_text"] == original, "complete historical original file")
    need(identity(original.encode("ascii")) == ledger["original"]
         and identity(current.encode("ascii")) == ledger["current"], "full original and current identities")
    value = original
    counts = 0
    for edit in ledger["edits"]:
        before, after = edit["before"], edit["after"]
        need(identity(value.encode("ascii")) == edit["input"], "whole sequential edit input")
        found = positions(value, before)
        need(found == edit["positions_before"] and len(found) == edit["count"], "every exact old occurrence")
        value = value.replace(before, after)
        need(positions(value, after) == edit["positions_after"] == edit["positions"],
             "every exact new occurrence and recorded output position")
        need(identity(value.encode("ascii")) == edit["output"], "whole sequential edit output")
        counts += len(found)
    need(value == current, "complete forward receiver reconstruction")
    positional = global_value = current
    for edit in reversed(ledger["edits"]):
        before, after = edit["before"], edit["after"]
        for index in reversed(edit["positions_after"]):
            need(positional[index:index+len(after)] == after, "complete positional inverse block")
            positional = positional[:index] + before + positional[index+len(after):]
        need(global_value.count(after) == edit["count"], "complete global inverse occurrence count")
        global_value = global_value.replace(after, before)
    need(positional == global_value == original, "whole original restored by both inverses")
    return dict(path=ledger["path"], original=ledger["original"], current=ledger["current"],
                edits=len(ledger["edits"]), positions=counts, whole_forward=True,
                whole_position_inverse=True, whole_global_inverse=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh source proof destination")
    inputs = {}
    for relative, expected in PINS.items():
        value = (ROOT / relative).read_bytes()
        need(identity(value) == expected, "complete fixed source: " + relative)
        inputs[relative] = value
    results = [inverse(inputs, path) for path in (
        "tools/current_runtime/scoped_complete2487_v1/build-edits.json",
        "tests/scoped_complete2487_v1/admission-edits.json",
        "tests/scoped_complete2487_v1/native-admission-edits.json")]
    relative = "tools/current_runtime/scoped_complete2487_v1/compose.py"
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location("complete2487_cold_source_constructor", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(inputs[relative], str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    parent, candidate, proof = module.compose(
        inputs["reports/scoped_complete2487_v1/original2487.hepta"], "2487")
    need(parent == inputs["reports/scoped_complete2487_v1/parent2487.hepta"]
         and candidate == inputs["reports/scoped_complete2487_v1/candidate2487.hepta"],
         "both complete2487 HIA sources reconstructed from full historical sources")
    need(proof["schema"] == "heptatorch.scoped-complete2487.paired-source.v1"
         and proof["profile"] == "scoped_complete2487" and proof["functions"] == 2487
         and proof["original_parent_functions"] == 2487
         and proof["source"] == identity(candidate)
         and proof["original_source"] == identity(parent)
         and proof["base_parent"] == PINS["reports/scoped_complete2487_v1/original2487.hepta"],
         "actual complete composer interface and complete source identities")
    need(len(proof["complete_typed_SSA"]["parent"]) == 9
         and len(proof["complete_typed_SSA"]["candidate"]) == 9
         and proof["unchanged_function_count"] == 2482
         and proof["public_qualification"] == "HOLD"
         and proof["runtime_qualified"] is False, "complete scoped source gates, source-only scope")
    for relative, raw in inputs.items():
        need((ROOT / relative).read_bytes() == raw, "complete fixed source unchanged after all replay")
    result = dict(schema="heptatorch.scoped-complete2487.cold-workflow-source.v1",
        status="PASS_COMPLETE_SOURCE_AND_RECEIVER_INVERSES_ONLY",
        complete_source_inputs=PINS, complete_source_files=len(inputs), complete_receiver_inverses=results,
        actual_complete_source_proof=proof, Python_source_controls_executed=True,
        native_executed=False, Torch_executed=False, numerical_qualification=False,
        public_qualification="HOLD", full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="ascii") as output:
        json.dump(result, output, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        output.write("\n")
    print(json.dumps(dict(status=result["status"], complete_source_files=len(inputs),
        receiver_inverses=3, functions=2487, native_executed=False, public_qualification="HOLD"),
        sort_keys=True))

if __name__ == "__main__":
    main()
