"""Pure source admission, native-result and actual-loader readback helpers."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "tools/current_runtime/inference_mode_state_v1"
TESTS = ROOT / "tests/inference_mode_state_v1"
ENVIRONMENT = {"PATH":"/usr/bin:/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8","TZ":"UTC"}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False) == \
           json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def admit(inputs):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.platform == "linux" and platform.machine() == "x86_64",
         "isolated unoptimized fixed native qualification host")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "the host imports no Torch")
    contract = inputs.json(CORE / "native-contract.json")
    need(contract["schema"] == "heptatorch.inference-mode-state.native-contract.v1"
         and contract["public_acceptance"] == "HOLD"
         and contract["requests"] == 477339 and contract["response_words"] == 2055627
         and contract["native_export_calls_per_load"] == 1531359,
         "complete bounded native contract")
    for path,fact in contract["sources"].items():
        raw = inputs.read(ROOT / path,fact)
        if path.endswith(".py"):
            ast.parse(raw,filename=str(ROOT / path))
            compile(raw,str(ROOT / path),"exec",dont_inherit=True,optimize=0)
    old_path = ROOT / "tools/current_runtime/autograd_boolean_state_v1/native-contract.json"
    old_raw = inputs.read(old_path, contract["complete_original_native_contract"])
    original_contract = json.loads(old_raw)
    need(all(contract["sources"].get(path) == fact for path, fact in original_contract["sources"].items())
         and contract["original_limits"] == original_contract["original_limits"]
         and contract["original_parent"] == original_contract["original_parent"]
         and contract["complete_original_boolean_population"] == dict(
             requests=original_contract["requests"], response_words=original_contract["response_words"],
             native_export_calls=original_contract["native_export_calls_per_load"],
             input=original_contract["request_identity"], groups=original_contract["request_groups"]),
         "every original source, resource deadline, ancestor gate and whole Boolean input remains required")
    source = inputs.read(CORE / "exports.hepta")
    meaning = inputs.json(CORE / "source-contract.json")
    need(identity(source) == meaning["source"] and meaning["default_word"] == 45
         and meaning["default_values"] == [True,False,True,True,False,True]
         and meaning["public_acceptance"] == "HOLD",
         "whole authored HIA and explicit six-field projection")
    upstream = inputs.read(CORE / "upstream-source.json")
    need(identity(upstream) == meaning["upstream"], "whole original primary-source packet")
    for row in json.loads(upstream)["files"]:
        need(identity(row["text"].encode("utf-8")) == {key:row[key] for key in ("bytes","sha256")},
             "every complete upstream source text")
    return contract


def source_binding(inputs, contract):
    path = CORE / "compose.py"
    raw = inputs.read(path, contract["sources"][path.relative_to(ROOT).as_posix()])
    specification = importlib.util.spec_from_file_location("inference_complete_source_constructor", path)
    composer = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), composer.__dict__)
    parent_path = ROOT / "tools/current_runtime/autograd_boolean_state_v1/exports.hepta"
    parent = inputs.read(parent_path, contract["sources"][parent_path.relative_to(ROOT).as_posix()])
    candidate, proof = composer.compose(parent)
    need(candidate == inputs.read(CORE / "exports.hepta")
         and proof["schema"] == "heptatorch.inference-mode-state.source-admission.v1"
         and proof["status"] == "PASS_COMPLETE_ORIGINAL_BOOLEAN_AND_INFERENCE_MODE_SOURCE_INVERSES_ONLY"
         and proof["functions"] == 9 and proof["original_functions_preserved"] == 5
         and proof["added_functions"] == 4 and proof["source"] == identity(candidate)
         and proof["parent"] == proof["complete_parent_inverse"] == identity(parent)
         and proof["complete_parent_forward_equal"] is True
         and proof["complete_parent_positioned_inverse_equal"] is True
         and proof["complete_parent_global_inverse_equal"] is True
         and proof["native_or_Torch_executed"] is False,
         "complete current source equals the actual constructor and every original Boolean source byte is restored")
    for name, fact in proof["complete_inputs"].items():
        inputs.read(ROOT / name, fact)
    need(inputs.read(path, contract["sources"][path.relative_to(ROOT).as_posix()]) == raw,
         "the whole constructor stays unchanged after complete source reconstruction")
    return candidate, proof


def answers(raw, actual, cases):
    need(len(actual) == cases.RESPONSE_WORDS*8 and len(raw) == len(actual),
         "every actual reference and native result word remains present")
    need(raw == actual, "complete actual HIA results equal every independent actual C10/wrapper word")
    return dict(response_words=cases.RESPONSE_WORDS,complete_identity=identity(raw),
                entire_raw_sequence_equal=True,expected_answers_not_loaded_by_candidate=True)


def maps(directory, library, caller, inspection, inputs):
    library,caller = Path(library).resolve(strict=True),Path(caller).resolve(strict=True)
    report = inputs.json(directory / "report.json")
    need(report["schema"] == "heptatorch.inference-mode-state.actual-native-caller.v1"
         and len(report["loads"]) == 2 and report["actual_HIA_exports_executed"] is True,
         "complete actual two-load native caller record")
    result = []
    for phase in range(2):
        row = report["loads"][phase]
        need(row["phase"] == phase and row["requests"] == 477339
             and row["response_words"] == 2055627 and row["native_export_calls"] == 1531359
             and row["complete_original_boolean"] == dict(requests=272389,
                 response_words=364549, native_export_calls=346117)
             and row["symbols"] == [dict(name=item["name"],relative_address=item["value"])
                                   for item in inspection["exports"]],
             "every actual dlsym offset belongs to its exact nine-export HIA image")
        for suffix in ("before","after","unloaded"):
            path = directory / ("maps-"+str(phase)+"-"+suffix+".txt")
            raw = inputs.read(path)
            records,selected,executable = [],[],[]
            for line in raw.decode("utf-8").splitlines():
                parts = line.split(maxsplit=5)
                need(len(parts) >= 5 and re.fullmatch(r"[0-9a-f]+-[0-9a-f]+",parts[0]) is not None,
                     "complete actual process mapping line")
                if len(parts)!=6 or not parts[5].startswith("/"):
                    continue
                label=parts[5]
                need(not label.endswith(" (deleted)"), "all mapped files remain readable")
                target=Path(label).resolve(strict=True)
                need(str(target)==label, "actual mapped file has its canonical path")
                fact=identity(inputs.read(target))
                need(not target.name.startswith(("libtorch","libc10")),
                     "candidate native caller did not load Torch implementation libraries")
                item=dict(line=line,path=label,identity=fact,permissions=parts[1])
                records.append(item)
                if target==library:
                    need(not ("w" in parts[1] and "x" in parts[1]), "actual HIA mapping preserves W xor X")
                    selected.append(item)
                if target==caller:
                    executable.append(item)
            need(executable, "actual caller executable is mapped")
            if suffix=="unloaded":
                need(not selected, "the actual HIA handle unload releases every mapping")
            else:
                need(selected and any("x" in item["permissions"] for item in selected),
                     "the exact native HIA image is mapped executable during all calls")
            result.append(dict(phase=phase,suffix=suffix,maps=identity(raw),
                               all_file_mappings=records,HIA_mappings=selected))
    return dict(actual_report=report,complete_maps=result,actual_dlopen=2,actual_dlclose=2,actual_dlsym=18)


def negative_answer_controls(raw, actual, cases):
    rejected=[]
    for name,changed in (("changed-genuine-state-byte",bytes([raw[0]^1])+raw[1:]),
                         ("missing-final-genuine-word",raw[:-8])):
        try:
            answers(changed,actual,cases)
        except ValueError:
            rejected.append(dict(name=name,changed=identity(changed),rejected=True))
        else:
            raise ValueError("complete native-result corruption accepted: "+name)
    need(len(rejected)==2, "both independent actual-byte corruption controls reject")
    return rejected
