#!/usr/bin/env python3
"""Full source and workflow admission; no actual reference process is run here."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PINS = {
  ".github/workflows/hia-public-dtype-reference.yml": {
    "bytes": 15908,
    "sha256": "dd4373f2bfacbe2332e21a99836d528f1f1e1e2998295fac0ecf013069e1caaf"
  },
  "compatibility/pytorch-official-wheel-members.json": {
    "bytes": 2227036,
    "sha256": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
  },
  "compatibility/pytorch-oracle-lock.json": {
    "bytes": 5018,
    "sha256": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
  },
  "compatibility/pytorch-reference-requirements.txt": {
    "bytes": 447,
    "sha256": "cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89"
  },
  "tests/current_runtime_process.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/device_value_reference_v1/README.md": {
    "bytes": 7288,
    "sha256": "2778cac24b073d23ee46df4b739abfea9d4c9aca3ff0eeec4584d21871cffa34"
  },
  "tests/device_value_reference_v1/cases.py": {
    "bytes": 6877,
    "sha256": "19e52903598582226a569d53e9c66f2e9872a6b3e9bdcf5542ac353a48c2ce59"
  },
  "tests/device_value_reference_v1/collect.py": {
    "bytes": 19264,
    "sha256": "dbee6258aaa1498ddd35d97b2af482a8a95f68928da4dda928513b85070b7dba"
  },
  "tests/device_value_reference_v1/common.py": {
    "bytes": 5265,
    "sha256": "af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"
  },
  "tests/device_value_reference_v1/cpp_readback.py": {
    "bytes": 18610,
    "sha256": "444a18062aa107d5af8fd6a079ed8fcc590fb4b5a113ddf76eaf0518c3641b2c"
  },
  "tests/device_value_reference_v1/cpp_rows.py": {
    "bytes": 6311,
    "sha256": "a03de17ada4ea99f47bb435d44e63c497f3efa95beda36e6685f539bba754795"
  },
  "tests/device_value_reference_v1/output-contract.json": {
    "bytes": 7499,
    "sha256": "a3b1bc530cff0d18b317da7f6dbb439ebaeedf41040e29f0e58682b9d23cef57"
  },
  "tests/device_value_reference_v1/readback.py": {
    "bytes": 9579,
    "sha256": "651fbd10dd4e57e9ef807e3476c9510213aa5015ac4c21f528393cae84ad93b3"
  },
  "tests/device_value_reference_v1/reference-contract.json": {
    "bytes": 15362,
    "sha256": "65223a5e8c7e01e9adc0e47621c10c3d8dabac36401f474f5c8870ed36dce670"
  },
  "tests/device_value_reference_v1/reference.py": {
    "bytes": 20023,
    "sha256": "78ee49006828e6c12ebe9026459bd7d649957a9e1ab94e51382e30d0f8318a17"
  },
  "tests/device_value_reference_v1/reference_rows.py": {
    "bytes": 13529,
    "sha256": "001a0901f4fbda005968678f1438c1322579c2f01c8811ab0c2e454e1191e229"
  },
  "tests/device_value_reference_v1/source-edits.json": {
    "bytes": 212116,
    "sha256": "769329dedaa5b6193cf364a66c5c4faecdcbe9a420516fbf310478c9254725ff"
  },
  "tests/device_value_reference_v1/sources.py": {
    "bytes": 8738,
    "sha256": "0bf48d51f04338a34aa458bd660b6c1702a84f4b3f4051ac1745d799abab3920"
  },
  "tests/device_value_reference_v1/subset.py": {
    "bytes": 2189,
    "sha256": "22a9bbdc871eb184ace98de18a39c1510e53cdc97c26c7a06a8a57f9e129ce92"
  },
  "tests/device_value_reference_v1/upstream-source-agreement.json": {
    "bytes": 2886,
    "sha256": "c70b071c30bfceae26ed8e51bcd8388e27df6b9b28361329888ce602b212d62d"
  },
  "tests/device_value_reference_v1/upstream.py": {
    "bytes": 8699,
    "sha256": "47be4428266d5f1f38004c4bd146c64830bf6e87a5cd247dc9cb4d7ac98ca7c8"
  },
  "tests/dtype_native_domain_qualification_v1/reference.py": {
    "bytes": 19895,
    "sha256": "a980e565b4aa7ec13f566dc5fd8de8ce1ee57a5b9db5e93779c5102e89e6fb70"
  },
  "tests/dtype_native_domain_v1/CMakeLists.txt": {
    "bytes": 1751,
    "sha256": "ab1798b23030aad4ac447a469a5a63d4621674a5692d8d053475a372bd22a406"
  },
  "tests/dtype_native_domain_v1/reference-contract.json": {
    "bytes": 9175,
    "sha256": "7b2b3bda8866ab7456f6db5b499894ebe0221116332100ab00231cfba709d0e2"
  },
  "tests/dtype_native_domain_v1/reference.cpp": {
    "bytes": 8002,
    "sha256": "dc6161edbde4a65443920fa865ebb109313273907be6b398f4d87a849d435c22"
  },
  "tests/dtype_native_domain_v1/reference.py": {
    "bytes": 23509,
    "sha256": "0e7a11760f04a6384979266c02ad3db623385744904657f14c3fb40b2d062448"
  },
  "tests/dtype_properties_v1/cases.py": {
    "bytes": 2366,
    "sha256": "21db4467669d7ba6ef8b3dbf84d6c3cf663722bd3a4f067f68ab9d2381b8f498"
  },
  "tests/dtype_properties_v1/collect.py": {
    "bytes": 18351,
    "sha256": "4431b6ab3013fa40dda167bb7e9656242297eb05f06fcb8338a76ed55e819f9e"
  },
  "tests/dtype_properties_v1/common.py": {
    "bytes": 5265,
    "sha256": "af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"
  },
  "tests/dtype_properties_v1/reference-contract.json": {
    "bytes": 14762,
    "sha256": "c1cee74a067dcba3902c1f87b5a9afa433c27b7acbbb98a63ff4ec6bc71709b1"
  },
  "tests/dtype_properties_v1/reference.py": {
    "bytes": 15817,
    "sha256": "ff6553cfd7b98df67a2ef87001f13aee74606dbc812da1bd1057cb18ff108f34"
  },
  "tests/dtype_properties_v1/reference_rows.py": {
    "bytes": 10627,
    "sha256": "a0848e069d65fea87799ddc6ef7c2c8eca4a9b08ca6f4bfb711af1708d5d722d"
  },
  "tests/dtype_properties_v1/upstream-source-agreement.json": {
    "bytes": 8080,
    "sha256": "d9184e088486c48fddf607326f683e3d1c8641c30838e1bbe14335cfa75f5c2d"
  },
  "tests/dtype_properties_v1/upstream.py": {
    "bytes": 8655,
    "sha256": "182279f76ab9f25d25e0c62e49cfe0dfdce6fc4d6704a36a7ebf4e617e4e554a"
  },
  "tests/layout_extensions_v1/oracle.py": {
    "bytes": 4610,
    "sha256": "d6bc53798ee258018e752466a9567ae44aa804bcd38b1e0e5cec805c6a02c566"
  },
  "tests/pinned_reference_custody.py": {
    "bytes": 52536,
    "sha256": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
  },
  "tests/public_dtype_reference_v1/cases.py": {
    "bytes": 20424,
    "sha256": "b0ef84cc68f1a32cdf3cdb70f81759591d931d8d6195718f22aa3c70dc83bf40"
  },
  "tests/public_dtype_reference_v1/check.py": {
    "bytes": 22716,
    "sha256": "d4b27fb1c7f48ddb83b6de77bd7bdae6e549aabbfff29b70793e9d3c7d695786"
  },
  "tests/public_dtype_reference_v1/observe.py": {
    "bytes": 25915,
    "sha256": "40b20cfee741cedff1e1dff71972892e7e0d217ebac302ea61ab4ce07dd5656b"
  },
  "tests/public_dtype_reference_v1/source-edits.json": {
    "bytes": 30249,
    "sha256": "eb5a9176668efa214b4357f3b6f70c61a131a5b2cd69a06f0bcf490f259c0111"
  },
  "tests/public_dtype_reference_v1/upstream-source-agreement.json": {
    "bytes": 8192,
    "sha256": "38f7a2378261ddc12b406478022895b7e039e2474b4f2026ed8e2c35c4eded23"
  },
  "tests/public_dtype_reference_v1/upstream.py": {
    "bytes": 6651,
    "sha256": "1dcb136071d274b961c6cde66707fbd9fea72e40b1c65d425749dd1deba65ece"
  },
  "tests/rankn_expand_v1/reference.py": {
    "bytes": 19646,
    "sha256": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"
  },
  "tests/rankn_float_copysign_v1/reference_environment.py": {
    "bytes": 7644,
    "sha256": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
  },
  "tests/rankn_triangle_autograd_v1/reference_rows.py": {
    "bytes": 14821,
    "sha256": "ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df"
  },
  "tests/typed_triangle60011_version_probe_v1/observe.py": {
    "bytes": 31798,
    "sha256": "fec1cb33909d14a93e43ba28d3f672b2a386d629bb9063c5bc5e3bf8d022de63"
  },
  "tools/archive_evidence.py": {
    "bytes": 10190,
    "sha256": "5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"
  },
  "tools/current_runtime/public_dtype_rules_v1/domain.json": {
    "bytes": 11537,
    "sha256": "3de92979559283c0b6ff2add04ea89f61263137477c667ccd89ebeb38bcd76e1"
  },
  "tools/device_value_reference_v1/CMakeLists.txt": {
    "bytes": 1986,
    "sha256": "b21624192472b1abfcc2bec7ecd076d64b84d9c317ab17cb8243b6aa8ed711a6"
  },
  "tools/device_value_reference_v1/collect.py": {
    "bytes": 20200,
    "sha256": "31bc95a1962cf1f487709e6af7b47bc946bec8851695de7364f16bf6956891b2"
  },
  "tools/device_value_reference_v1/reference.cpp": {
    "bytes": 10833,
    "sha256": "94dea05e415a06e35dd606daa370759ff5d90a1a63f3342f85f70c0e15048673"
  },
  "tools/device_value_reference_v1/run.py": {
    "bytes": 6821,
    "sha256": "b598b743d4fa01c19d072ca0b09fc2716baefb45e61f71fdcf7abf0d77809f22"
  },
  "tools/strict_private_reference_v1/dependencies.py": {
    "bytes": 8480,
    "sha256": "e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c"
  },
  "tools/strict_private_reference_v1/prepare.py": {
    "bytes": 8270,
    "sha256": "e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d"
  },
  "tools/strict_private_reference_v1/private-site-packages.pth": {
    "bytes": 31,
    "sha256": "586e739fb2f30a054df7954e630ead1d21d902186fcabb58dfd02eb309dc0f5d"
  },
  ".github/workflows/hia-device-value-reference.yml": {
    "bytes": 23727,
    "sha256": "067551209c0c8852ce26d068616aad7c6b67144dc5bbf04e5ebf60b1543bd8a7"
  },
  "tests/layout_memory_format_reference_v1/cases.py": {
    "bytes": 7925,
    "sha256": "4559ed8454f1ddd505d7571bdd72502dea8b24b532610843116de51714d0b70c"
  },
  "tests/layout_memory_format_reference_v1/output-contract.json": {
    "bytes": 6756,
    "sha256": "dd3f09b6897fa6bfb1c1224f703051b43101d653dd98017e9fffd102a7658a4a"
  },
  "tests/layout_memory_format_reference_v1/common.py": {
    "bytes": 5265,
    "sha256": "af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"
  },
  "tests/layout_memory_format_reference_v1/upstream.py": {
    "bytes": 10576,
    "sha256": "a32afac1a948c4e780d2da817c4188399f5699a16c46c7ac765763ab3c421c3f"
  },
  "tests/layout_memory_format_reference_v1/upstream-source-agreement.json": {
    "bytes": 5507,
    "sha256": "9f4f73617666984c01014d696364d2da9d5e368eedbe3cae2e69bee3cd7e1f8b"
  },
  "tests/layout_memory_format_reference_v1/reference-contract.json": {
    "bytes": 18102,
    "sha256": "649bee4ff2bf04a0e63f459e238892ca408f0bcf89c7a24cb448417d59769ac9"
  },
  "tests/layout_memory_format_reference_v1/reference.py": {
    "bytes": 32395,
    "sha256": "fc8865465ccf3027e5ef4550969e2b930597cd6781bf46114a77ea3cfbf42b85"
  },
  "tests/layout_memory_format_reference_v1/reference_rows.py": {
    "bytes": 28219,
    "sha256": "76dcbd9fdbffe48ff55ea9570839b3076bd8d583464fd2239cd4fd6ca443b349"
  },
  "tests/layout_memory_format_reference_v1/collect.py": {
    "bytes": 19639,
    "sha256": "933f6151d0dd2e72aa2c726c5951337b8fea0d94dc1ff410bf0a71e971c7b651"
  },
  "tests/layout_memory_format_reference_v1/cpp_rows.py": {
    "bytes": 5963,
    "sha256": "a0ac8dd37aefcc7af569c0790e2c91a7829bac7e62d892507c468424a7163641"
  },
  "tests/layout_memory_format_reference_v1/cpp_readback.py": {
    "bytes": 19004,
    "sha256": "9b92fc1a460356205829fb81da1d7ace299cee764bf1a4e6631dbc9faac3d009"
  },
  "tools/layout_memory_format_reference_v1/reference.cpp": {
    "bytes": 14157,
    "sha256": "ad2f73afff7939975453f63207612c59e71c5a68f73a9f9ddf96f4b0e0273582"
  },
  "tools/layout_memory_format_reference_v1/CMakeLists.txt": {
    "bytes": 2058,
    "sha256": "035dc440ff9d60540aed1836143523f1365b08d1fbca3d0acd6f15361669dfe4"
  },
  "tools/layout_memory_format_reference_v1/collect.py": {
    "bytes": 20521,
    "sha256": "4003fb34213733ba4b5a35dac2dd81bd84e9bbd70407a5fe4c1a93e71393f4c0"
  },
  "tests/layout_memory_format_reference_v1/source-edits.json": {
    "bytes": 489681,
    "sha256": "da754203c6ca4fd7de3597a95f742d45c0a0deef786785aa1a371a392899a28e"
  },
  "tests/layout_memory_format_reference_v1/sources.py": {
    "bytes": 9422,
    "sha256": "318a1aedf503e4554aecc725c93bd207b24317ed7f1a5414a535b46c2375216f"
  },
  "tests/layout_memory_format_reference_v1/readback.py": {
    "bytes": 10043,
    "sha256": "1092ccc9f03990932249b1d0188bc9fce5dda1e3983d352586ec3e58b7ff6d17"
  },
  "tests/layout_memory_format_reference_v1/README.md": {
    "bytes": 5825,
    "sha256": "ebb2bcd400138fbcf4a8a4d8ff5eed178b9bae020f5a70c1369c2d62eb684e45"
  },
  "tools/layout_memory_format_reference_v1/run.py": {
    "bytes": 6989,
    "sha256": "55afb88d5572f6ee48fcf1944218bd42d1e445529e11a281ee3702dac44db5df"
  }
}
CURRENT_WORKFLOW = ".github/workflows/hia-layout-memory-format-reference.yml"
ORIGINAL_WORKFLOW = ".github/workflows/hia-device-value-reference.yml"
WORKFLOW_LEDGER = "tests/layout_memory_format_reference_v1/workflow-edits.json"
ROOT_BEFORE = "hia-device-value-reference"
ROOT_AFTER = "hia-layout-memory-format-reference"


def need(ok, reason):
    if not ok:
        raise ValueError("layout-memory-format source preflight: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, inputs, name):
    selected = ROOT / path
    raw = inputs.read(selected, PINS[path])
    specification = importlib.util.spec_from_file_location(name, selected)
    value = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(selected), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(inputs.read(selected, PINS[path]) == raw, "whole source stable through actual module load")
    return value


def steps(text):
    markers = list(re.finditer(r"^      - name: (.+)$", text, re.M))
    names = [match.group(1) for match in markers]
    need(len(names) == len(set(names)), "unique complete named workflow steps")
    return {name:text[match.start():markers[index+1].start() if index+1<len(markers) else len(text)]
            for index,(name,match) in enumerate(zip(names,markers))}


def receiving(inputs):
    """Replay the whole four surrounding readers/checkers without executing an original file."""
    path = ROOT / "tests/layout_memory_format_reference_v1/receiving-edits.json"
    raw = inputs.read(path)
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.layout-memory-format.reference-receiving-edits.v1"
         and ledger["no_reference_or_native_execution"] is True and len(ledger["files"]) == 4,
         "complete outer reader/driver source derivation")
    rows = []
    for row in ledger["files"]:
        before_raw = inputs.read(ROOT / row["original_path"], row["original"])
        after_raw = inputs.read(ROOT / row["path"], row["current"])
        before, after = before_raw.decode("utf-8"), after_raw.decode("utf-8")
        need(before == row["original_text"], "whole frozen original receiver source")
        forward = before
        for edit in row["edits"]:
            positions, offset = [], 0
            need(edit["before"] and edit["after"] and type(edit["count"]) is int and edit["count"] > 0,
                 "entire nonempty receiver edit with exact census")
            while True:
                offset = forward.find(edit["before"], offset)
                if offset < 0:
                    break
                positions.append(offset)
                offset += len(edit["before"])
            need(positions == edit["positions"] and len(positions) == edit["count"],
                 "every literal receiver edit position")
            forward = forward.replace(edit["before"], edit["after"])
        need(forward == after, "complete receiver forward identity")
        positioned, global_text = after, after
        for edit in reversed(row["edits"]):
            for index in reversed(range(edit["count"])):
                offset = edit["positions"][index]+index*(len(edit["after"])-len(edit["before"]))
                need(positioned[offset:offset+len(edit["after"])] == edit["after"],
                     "whole positioned receiver inverse context")
                positioned = positioned[:offset]+edit["before"]+positioned[offset+len(edit["after"]):]
            need(global_text.count(edit["after"]) == edit["count"],
                 "whole global receiver inverse census")
            global_text = global_text.replace(edit["after"], edit["before"])
        need(positioned == global_text == before, "all bytes of the original receiver recovered twice")
        rows.append(dict(path=row["path"], original_path=row["original_path"],
            original=row["original"], current=row["current"], edits=len(row["edits"]),
            whole_forward=True, whole_positioned_inverse=True, whole_global_inverse=True))
    need({row["path"] for row in rows} == {
        "tests/layout_memory_format_reference_v1/sources.py",
        "tests/layout_memory_format_reference_v1/readback.py",
        "tools/layout_memory_format_reference_v1/run.py",
        "tests/layout_memory_format_reference_v1/check.py"},
        "every actual surrounding source is covered exactly once")
    return dict(ledger=identity(raw), files=rows,
                original_files_executed=False, reference_processes_executed=0)


def workflow(inputs):
    original_raw = inputs.read(ROOT / ORIGINAL_WORKFLOW, PINS[ORIGINAL_WORKFLOW])
    current_raw = inputs.read(ROOT / CURRENT_WORKFLOW)
    ledger_raw = inputs.read(ROOT / WORKFLOW_LEDGER)
    original, current = original_raw.decode("utf-8"), current_raw.decode("utf-8")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.layout-memory-format.reference-workflow-edits.v1"
         and ledger["original_path"] == ORIGINAL_WORKFLOW and ledger["path"] == CURRENT_WORKFLOW
         and ledger["original"] == identity(original_raw) and ledger["current"] == identity(current_raw)
         and ledger["original_text"] == original,
         "entire original private-reference workflow and current complete workflow")
    derived = original
    for edit in ledger["edits"]:
        before, after = edit["before"], edit["after"]
        need(before and after and type(edit["count"]) is int and edit["count"] > 0,
             "positive exact complete workflow edit")
        positions, offset = [], 0
        while True:
            offset = derived.find(before, offset)
            if offset < 0:
                break
            positions.append(offset)
            offset += len(before)
        need(positions == edit["positions"] and len(positions) == edit["count"],
             "every literal workflow edit occurrence")
        derived = derived.replace(before, after)
    need(derived == current, "whole original workflow derives every current byte")
    positioned, global_text = current, current
    for edit in reversed(ledger["edits"]):
        before, after = edit["before"], edit["after"]
        for index in reversed(range(len(edit["positions"]))):
            offset = edit["positions"][index] + index*(len(after)-len(before))
            need(positioned[offset:offset+len(after)] == after, "full positioned workflow inverse")
            positioned = positioned[:offset]+before+positioned[offset+len(after):]
        need(global_text.count(after) == edit["count"], "full global workflow inverse occurrence")
        global_text = global_text.replace(after, before)
    need(positioned == global_text == original, "both whole workflow inverses restore every original byte")
    old_steps, new_steps = steps(original), steps(current)
    preserved = (
        ("Prepare and verify every private Python support file, locked dependency and original wheel member",
         "Prepare and verify every private Python support file, locked dependency and original wheel member"),
        ("Recheck the complete private interpreter and dependencies after both actual device collectors",
         "Recheck the complete private interpreter and dependencies after both actual layout and memory-format collectors"),
        ("Upload all complete actual observations and private custody",
         "Upload all complete actual observations and private custody"),
        ("Retry a failed artifact upload once", "Retry a failed artifact upload once"),
    )
    full_blocks = []
    for old_name,new_name in preserved:
        before = old_steps[old_name].split("\n",1)[1].replace(ROOT_BEFORE,ROOT_AFTER)
        after = new_steps[new_name].split("\n",1)[1]
        need(before == after, "entire original private/custody/upload step body: "+old_name)
        full_blocks.append(dict(original=old_name,current=new_name,body=identity(after.encode("utf-8"))))
    old_final = old_steps["Require a finalized artifact identity"]
    new_final = new_steps["Require a finalized artifact identity"]
    old_guard = old_final[:old_final.index("          printf 'Actual device-value reference:")]
    need(new_final.startswith(old_guard.replace(ROOT_BEFORE,ROOT_AFTER)),
         "complete original artifact-finalization guard retained")
    need(len(old_steps) == 13 and len(new_steps) == 13
         and "timeout-minutes: 60\n" in current and "cancel-in-progress: false\n" in current,
         "one independent reference job retains original job budget and no automatic cancellation")
    pin_lines = re.findall(r"^          pins = (\{[^\n]*\})$", current, re.M)
    need(len(pin_lines) == 1, "one complete literal source pin table")
    expected = dict(PINS)
    expected["tests/layout_memory_format_reference_v1/check.py"] = identity(inputs.read(Path(__file__)))
    expected["tests/layout_memory_format_reference_v1/receiving-edits.json"] = identity(inputs.read(
        HERE / "receiving-edits.json"))
    need(json.loads(pin_lines[0]) == expected, "all actual bytes and SHA pins including this whole checker")
    checkout = re.search(r"(?ms)^          sparse-checkout: \|\n(.*?)(?=^      - name:)",current)
    need(checkout is not None, "explicit complete source checkout")
    selected = [line.strip()[1:] for line in checkout.group(1).splitlines() if line.strip().startswith("/")]
    archived = re.findall(r"--include workspace/([^\s\\]+)",current)
    def covered(path, roots):
        return any(path == root.rstrip("/") or path.startswith(root.rstrip("/")+"/") for root in roots)
    for path in (*expected, CURRENT_WORKFLOW, WORKFLOW_LEDGER):
        need(covered(path,selected) and covered(path,archived),
             "every fixed source and source ledger is both checked out and wholly archived: "+path)
    need('for part in reference wheels private-reference evidence; do' in current,
         "whole original public installation, wheel, private installation and all output data retained")
    return dict(original=identity(original_raw),current=identity(current_raw),
        ledger=identity(ledger_raw),edits=len(ledger["edits"]),
        complete_forward=True,complete_positioned_inverse=True,complete_global_inverse=True,
        complete_original_step_bodies=full_blocks,complete_original_artifact_guard=True,
        complete_source_pins=len(expected),old_steps=len(old_steps),current_steps=len(new_steps),
        all_fixed_paths_checked_out_and_archived=True)


def check(inputs=None):
    bootstrap = ROOT / "tests/layout_memory_format_reference_v1/common.py"
    raw = bootstrap.read_bytes()
    need(identity(raw) == PINS[bootstrap.relative_to(ROOT).as_posix()], "complete unchanged common source")
    specification = importlib.util.spec_from_file_location("device_reference_source_common",bootstrap)
    common = importlib.util.module_from_spec(specification)
    exec(compile(raw,str(bootstrap),"exec",dont_inherit=True,optimize=0),common.__dict__)
    outer = common.Inputs() if inputs is None else inputs
    source = module("tests/layout_memory_format_reference_v1/sources.py",outer,"device_reference_source_inverses")
    captured = source.Capture(outer)
    captured.read(Path(__file__))
    python_sources = []
    for path,expected in PINS.items():
        full = captured.read(ROOT/path,expected)
        if path.endswith(".py"):
            tree = ast.parse(full,filename=str(ROOT/path))
            compile(full,str(ROOT/path),"exec",dont_inherit=True,optimize=0)
            python_sources.append(path)
            if path in ("tests/layout_memory_format_reference_v1/readback.py",
                        "tests/layout_memory_format_reference_v1/cpp_readback.py"):
                for node in ast.walk(tree):
                    if (isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
                            and isinstance(node.func.value,ast.Name)
                            and node.func.value.id == "inputs" and node.func.attr == "json"):
                        need(len(node.args) == 1 and not node.keywords,
                             "external Inputs.json is called with exactly its single supported path")
    full_source = source.check(captured)
    whole_receiving = receiving(captured)
    whole_workflow = workflow(captured)
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "source admission imports no Torch and starts no reference child")
    return dict(schema="heptatorch.layout-memory-format.reference-preflight.v1",
        status="PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_REFERENCE_SOURCE_AND_WORKFLOW_ONLY",
        complete_source_proof=full_source,complete_workflow_inverse=whole_workflow,
        complete_receiving_source_inverses=whole_receiving,
        complete_python_sources=python_sources,complete_inputs=captured.recheck(),
        source_only=True,reference_processes_executed=0,HIA_executed=False,Torch_executed=False,
        actual_reference_qualified=False,public_acceptance_promoted=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    proof = check()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x",encoding="utf-8") as stream:
        json.dump(proof,stream,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)
        stream.write("\n")
    print(json.dumps(dict(status=proof["status"],
        complete_original_source_inverses=len(proof["complete_source_proof"]["whole_source_inverses"]),
        workflow_edits=proof["complete_workflow_inverse"]["edits"],
        complete_pinned_files=proof["complete_workflow_inverse"]["complete_source_pins"],
        reference_processes_executed=0),sort_keys=True,separators=(",",":")),flush=True)


if __name__ == "__main__":
    main()
