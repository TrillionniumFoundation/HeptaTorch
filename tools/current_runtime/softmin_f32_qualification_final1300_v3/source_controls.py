#!/usr/bin/env python3
"""Source-only refusals for the explicit final1300 observer binding."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

def need(value, message):
    if not value:
        raise AssertionError(message)

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    sys.modules[name] = obj
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), obj.__dict__)
    return obj

def run(args):
    need(sys.version_info[:2] == (3, 12) and __debug__ and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
         and Path.cwd().resolve() == ROOT and "torch" not in sys.modules, "isolated source-only controls")
    common = module(HERE / "common.py", "softmin_final1300_source_common")
    need(common.sha((HERE / "common.py").read_bytes()) ==
         "555cd3bfce60f885b751c67f6e47582743e1b4f2f462b3de0f5edf1923c20bb0", "entire original common")
    raw_contract = (HERE / "source-contract.json").read_bytes()
    need(common.sha(raw_contract) == args.expected_source_contract_sha256, "external whole contract")
    contract = json.loads(raw_contract)
    need(common.sha((HERE / "source_controls.py").read_bytes()) == contract["local_inputs"]["source_controls.py"]
         and common.sha((HERE / "admission.py").read_bytes()) == contract["local_inputs"]["admission.py"],
         "complete executed control and admission files")
    admission = module(HERE / "admission.py", "softmin_final1300_source_admission")
    observed = {}
    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        digest = common.sha(raw)
        need(expected is None or digest == expected, "actual complete input identity")
        row = dict(bytes=len(raw), sha256=digest, mode=path.stat().st_mode & 0o777)
        need(str(path) not in observed or observed[str(path)] == row, "one source identity")
        observed[str(path)] = row
        return raw
    original = admission.verify(contract, common, bind)
    protocol = common.load(admission.ORIGINAL / "source_protocol.py", "softmin_original_protocol_controls",
                           original["local_inputs"]["source_protocol.py"])
    protocol.verify(original, lambda name: bind(admission.ORIGINAL / name), common.FIXED)
    old_producer = bind(admission.ORIGINAL / "qualify.py").decode()
    new_producer = bind(HERE / "qualify.py").decode()
    old_reader = bind(admission.ORIGINAL / "read_record.py").decode()
    new_reader = bind(HERE / "read_record.py").decode()
    def segment(text, start, end):
        need(text.count(start) == text.count(end) == 1, "one complete numerical segment")
        return text[text.index(start):text.index(end)]
    producer_numeric = segment(old_producer, '   with(args.output/"actual-cases.jsonl")',
                               '  common.need(counters["identity_returns"]==35')
    need(producer_numeric == segment(new_producer, '   with(args.output/"actual-cases.jsonl")',
                                     '  common.need(counters["identity_returns"]==35'),
         "every original1576/40/110 execution and actual Torch comparison unchanged")
    reader_numeric = segment(old_reader, "        cases = lib.jsonfile(directory / 'cases-input.json')",
                             "        custody = load(ROOT")
    need(reader_numeric == segment(new_reader, "        cases = lib.jsonfile(directory / 'cases-input.json')",
                                   "        custody = load(ROOT"), "all numeric/Owner/frame/counter replay unchanged")
    reader_custody = segment(old_reader, "        custody = load(ROOT", "        result = dict(schema=")
    need(reader_custody == segment(new_reader, "        custody = load(ROOT", "        result = dict(schema="),
         "complete original11/12567 custody and final byte rereads unchanged")
    refusals = []
    def refuse(label, call):
        try:
            call()
        except (AssertionError, KeyError, TypeError, ValueError):
            refusals.append(label)
            return
        raise AssertionError("bad binding accepted: " + label)
    mutations = [
        ("schema", "bad"), ("candidate_functions", 1299), ("candidate_functions", True),
        ("candidate_source_sha256", "0" * 64), ("native_sha256", "0" * 64),
        ("external_native_sha256_required", False), ("native_executed", True),
        ("qualification_of_other_candidates_transferred", True), ("source_binding_fresh800_required", False),
        ("independent_cold_builds", 2), ("independent_cold_builds", True),
        ("two_cold_qualification_claimed", True), ("original_qualification_directory", str(HERE)),
        ("original_qualification_contract_sha256", "0" * 64),
        ("scope", {}), ("cases_sha256", "0" * 64), ("lifecycle_sha256", "0" * 64),
        ("alias_specifications_sha256", "0" * 64), ("reference_contract_sha256", "0" * 64),
        ("shared_sources", {}), ("local_inputs", {}), ("profile_module", {}), ("profile_inputs", {}),
    ]
    for index, (key, value) in enumerate(mutations):
        item = copy.deepcopy(contract); item[key] = value
        refuse("contract-%02d-%s" % (index, key), lambda item=item: admission.verify(item, common, bind))
    derivation = json.loads(bind(HERE / "derivation.json"))
    for name, row in derivation["files"].items():
        before = bind(admission.ORIGINAL / name)
        after = bind(HERE / name)
        admission.inverse(before, after, row, common.sha)
        for role in ("original_sha256", "derived_sha256"):
            item = copy.deepcopy(row); item[role] = "0" * 64
            refuse(name + "-" + role, lambda item=item: admission.inverse(before, after, item, common.sha))
        refuse(name + "-full-before-byte", lambda: admission.inverse(before + b" ", after, row, common.sha))
        refuse(name + "-full-after-byte", lambda: admission.inverse(before, after + b" ", row, common.sha))
        item = copy.deepcopy(row); item["edits"][0]["count"] += 1
        refuse(name + "-edit-count", lambda item=item: admission.inverse(before, after, item, common.sha))
        item = copy.deepcopy(row); item["edits"][0]["after"] += " "
        refuse(name + "-edit-body", lambda item=item: admission.inverse(before, after, item, common.sha))
    profile = dict(build_directory=str(HERE), build_sha256="1" * 64, source_sha256=admission.SOURCE,
                   native_sha256="2" * 64, functions=1300)
    physical = dict(independent_cold_builds=1,
                    source_inverse=dict(whole_actual_to_original800_source_chain_verified=True))
    admission.check_profile(profile, physical, contract, HERE, "1" * 64, "2" * 64)
    for index, (field, value) in enumerate((("build_directory", str(ROOT)), ("build_sha256", "3" * 64),
                         ("source_sha256", "3" * 64), ("native_sha256", "3" * 64),
                         ("functions", 1247), ("functions", True))):
        item = copy.deepcopy(profile); item[field] = value
        refuse("profile-%d-%s" % (index, field),
               lambda item=item: admission.check_profile(item, physical, contract, HERE, "1" * 64, "2" * 64))
    for value in (0, 2, True):
        item = copy.deepcopy(physical); item["independent_cold_builds"] = value
        refuse("physical-cold-count-" + str(value),
               lambda item=item: admission.check_profile(profile, item, contract, HERE, "1" * 64, "2" * 64))
    item = copy.deepcopy(physical); item["source_inverse"]["whole_actual_to_original800_source_chain_verified"] = False
    refuse("physical-inverse-false", lambda: admission.check_profile(profile, item, contract, HERE, "1" * 64, "2" * 64))
    for index, (wrong_build, wrong_native) in enumerate((("", "2"*64), ("1"*64, ""), ("F"*64, "2"*64), ("1"*64, "F"*64))):
        refuse("invalid-hash-%d" % index,
               lambda a=wrong_build, b=wrong_native: admission.check_profile(profile, physical, contract, HERE, a, b))
    need(len(refusals) == len(set(refusals)) == 49, "all49 distinct actual source refusals")
    for path, row in observed.items():
        raw = Path(path).read_bytes()
        need(len(raw) == row["bytes"] and common.sha(raw) == row["sha256"]
             and Path(path).stat().st_mode & 0o777 == row["mode"], "all inputs unchanged")
    need("torch" not in sys.modules, "no Torch or native execution")
    args.output.mkdir(parents=True, exist_ok=False)
    result = dict(status="PASS_FINAL1300_SOURCE_BINDING_CONTROLS_ONLY",
                  candidate_source_sha256=admission.SOURCE, functions=1300,
                  original_qualification_contract_sha256=admission.ORIGINAL_CONTRACT,
                  source_contract_sha256=args.expected_source_contract_sha256,
                  refusals=len(refusals), refusal_labels=refusals,
                  original_producer_numeric_segment_sha256=common.sha(producer_numeric.encode()),
                  original_reader_numeric_segment_sha256=common.sha(reader_numeric.encode()),
                  original_reader_custody_segment_sha256=common.sha(reader_custody.encode()),
                  all_complete_inputs_unchanged=True, inputs=observed,
                  original17_source_protocol_executed=True,
                  new_profile_admission_executed=False,
                  original94_reference_controls_reexecuted=False,
                  native_executed=False, Torch_executed=False, numerical_qualification_transferred=False)
    common.dump(args.output / "report.json", result)
    print(json.dumps({key:result[key] for key in ("status", "candidate_source_sha256", "functions", "refusals")},
                     sort_keys=True), flush=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-source-contract-sha256", required=True)
    run(parser.parse_args())
