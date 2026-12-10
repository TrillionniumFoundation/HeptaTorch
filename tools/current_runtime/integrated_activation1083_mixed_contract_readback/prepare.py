#!/usr/bin/env python3
"""Explicit whole-file derivation of a supplemental pure reader; original producer files stay frozen."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"integrated_activation1052_mixed_ownership1083"
ORIGINAL_READER="daf6b7733e9d9854b4e00c0a6f3bfcf2c3fd5d953730fc31d8f11ee34b21cc8e"
PRODUCER_CONTRACT="dcb354c0d9d408d03578251ee35922bf5feb2a22e49519fec54d96661b7a609c"
CASES="6e137579a62f8ed40f0a8a9f08c0a908f308d2fa0bf9ca085469d07f09f64aed"
ORACLE="09edaa790a89ba130c22751ffef0e1ffab836f1396780ede1e77f99171c8257d"
SOURCE="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
NATIVE="672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289"
REPLACEMENTS=json.loads(r'''[["HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[2]\n","SUPPLEMENT = Path(__file__).resolve().parent\nHERE = SUPPLEMENT.parent / \"integrated_activation1052_mixed_ownership1083\"\nROOT = HERE.parents[2]\n"],["        this = lib.read(Path(__file__).resolve())\n","        this = lib.read(Path(__file__).resolve(), args.expected_reader_sha256)\n        supplement = lib.jsonfile(SUPPLEMENT / \"source-contract.json\", args.expected_reader_contract_sha256)\n        need(supplement[\"schema\"] == \"heptatorch.integrated1083-mixed-contract-reader.source.v1\"\n             and supplement[\"original_reader_sha256\"] == \"daf6b7733e9d9854b4e00c0a6f3bfcf2c3fd5d953730fc31d8f11ee34b21cc8e\"\n             and supplement[\"producer_source_contract_sha256\"] == \"dcb354c0d9d408d03578251ee35922bf5feb2a22e49519fec54d96661b7a609c\"\n             and supplement[\"source_sha256\"] == SOURCE and supplement[\"native_sha256\"] == NATIVE\n             and supplement[\"functions\"] == 1083 and supplement[\"cases\"] == 1092\n             and supplement[\"derived_reader_inside_original_producer_contract\"] is False\n             and set(supplement[\"inputs\"]) == {\"prepare.py\", \"source_controls.py\", \"read_record.py\", \"reader-derivation.json\"},\n             \"independently pinned supplemental reader; immutable original producer contract\")\n        original_reader = lib.read(HERE / \"read_record.py\", supplement[\"original_reader_sha256\"])\n        for name, digest in supplement[\"inputs\"].items():\n            lib.read(SUPPLEMENT / name, digest)\n        reader_bridge = load(SUPPLEMENT / \"prepare.py\", \"mixed1083_exact_contract_reader_derivation\",\n                             supplement[\"inputs\"][\"prepare.py\"])\n        source_derivation = reader_bridge.verify_source(original_reader, this)\n        need(supplement[\"inputs\"][\"read_record.py\"] == sha(this),\n             \"entire derived reader is independently declared before replay\")\n"],["             and own[\"inputs\"][\"read_record.py\"] == sha(this)\n","             and own[\"inputs\"][\"read_record.py\"] == supplement[\"original_reader_sha256\"] == sha(original_reader)\n             and sha(lib.read(own_path)) == supplement[\"producer_source_contract_sha256\"]\n"],["        need(contract == cases_module.contract() and contract[\"families\"] == FAMILIES\n","        cases_source = lib.read(HERE / \"cases.py\", producer.CASES)\n        expected_contract = reader_bridge.expected_oracle_contract(cases_module, cases_source)\n        need(reader_bridge.canonical_contract(contract) == reader_bridge.canonical_contract(expected_contract)\n             and contract[\"families\"] == FAMILIES\n"],["        cases = json.loads(cases_raw)\n","        reader_bridge.require_original_cases(contract, cases_raw, cases_module)\n        cases = json.loads(cases_raw)\n"],["        result = dict(schema=\"heptatorch.integrated1052-mixed.readback.v1\",\n","        result = dict(schema=\"heptatorch.integrated1083-mixed-contract-readback.v1\",\n"],["            native_report_sha256=args.expected_report_sha256, reader_sha256=sha(this),\n","            native_report_sha256=args.expected_report_sha256, reader_sha256=sha(this),\n            supplemental_reader_contract_sha256=args.expected_reader_contract_sha256,\n            complete_original_reader_inverse=source_derivation,\n            original_producer_source_contract_sha256=supplement[\"producer_source_contract_sha256\"],\n            derived_reader_inside_original_producer_contract=False,\n            oracle_contract_includes_actual_captured_cases_source_sha256=True,\n            oracle_contract_all_fields_compared_after_canonical_serialization=True,\n            unknown_oracle_contract_fields_accepted=False,\n"],["    parser.add_argument(\"--expected-report-sha256\", required=True)\n","    parser.add_argument(\"--expected-report-sha256\", required=True)\n    parser.add_argument(\"--expected-reader-sha256\", required=True)\n    parser.add_argument(\"--expected-reader-contract-sha256\", required=True)\n"]]''')
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary canonical complete source")
 raw=path.read_bytes();b=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"entire unchanged input: "+str(path))
 return raw
def replace(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one complete declared reader replacement")
 return raw.replace(before,after,1)
def derive(original):
 need(sha(original)==ORIGINAL_READER,"entire actual original1092 reader")
 result=original
 for before,after in REPLACEMENTS:result=replace(result,before.encode(),after.encode())
 return result
def verify_source(original,derived):
 need(len(REPLACEMENTS)==8 and derive(original)==derived,"all and only eight explicit source derivations")
 restored=derived
 for before,after in reversed(REPLACEMENTS):restored=replace(restored,after.encode(),before.encode())
 need(restored==original and sha(restored)==ORIGINAL_READER,"complete original reader inverse; no unaccounted predicate change")
 return dict(status="PASS_WHOLE_READER_SOURCE_INVERSE_ONLY",original_reader_sha256=sha(original),
  derived_reader_sha256=sha(derived),complete_original_reader_byte_inverse=True,
  declared_replacements=len(REPLACEMENTS),original1092_case_and_all_numeric_owner_custody_predicates_preserved=True,
  original_producer_contract_unchanged=True,derived_reader_inside_original_producer_contract=False,
  native_executed=False,Torch_executed=False,qualification_transferred=False)
def canonical_contract(value):
 need(type(value) is dict,"complete contract object")
 return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def expected_oracle_contract(cases_module,cases_source):
 need(sha(cases_source)==CASES,"actual captured complete cases.py source")
 expected=cases_module.contract()
 need(type(expected) is dict and "cases_sha256" not in expected,"original generated contract has no source-member anchor")
 expected=dict(expected,cases_sha256=sha(cases_source))
 return expected
def require_original_cases(contract,cases_raw,cases_module):
 expected=cases_module.cases();expected_raw=data(expected)
 need(contract["generated_cases_sha256"]==sha(expected_raw)==sha(cases_raw),"complete ordered original case byte identity")
 need(json.loads(cases_raw)==expected and len(expected)==1092,"all exact original case values and order")
 return True
def load_cases(raw):
 path=ORIGINAL/"cases.py";need(sha(raw)==CASES,"frozen original cases module")
 spec=importlib.util.spec_from_file_location("mixed1083_contract_original_cases",path)
 m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"isolated unoptimized CPython3.12 source admission")
 watched={ORIGINAL/"read_record.py":read(ORIGINAL/"read_record.py",ORIGINAL_READER),
  ORIGINAL/"source-contract.json":read(ORIGINAL/"source-contract.json",PRODUCER_CONTRACT),
  ORIGINAL/"oracle-contract.json":read(ORIGINAL/"oracle-contract.json",ORACLE),
  ORIGINAL/"cases.py":read(ORIGINAL/"cases.py",CASES)}
 current=read(HERE/"read_record.py");proof=verify_source(watched[ORIGINAL/"read_record.py"],current)
 module=load_cases(watched[ORIGINAL/"cases.py"])
 oracle=json.loads(watched[ORIGINAL/"oracle-contract.json"])
 expected=expected_oracle_contract(module,watched[ORIGINAL/"cases.py"])
 need(canonical_contract(oracle)==canonical_contract(expected),"entire fixed original oracle object including actual case source anchor")
 require_original_cases(oracle,data(module.cases()),module)
 derivation=dict(schema="heptatorch.integrated1083-mixed-contract-reader.derivation.v1",**proof,
  replacements=[dict(before=a,after=b,before_sha256=sha(a.encode()),after_sha256=sha(b.encode())) for a,b in REPLACEMENTS])
 with (HERE/"reader-derivation.json").open("xb") as f:f.write(data(derivation))
 inputs={name:sha(read(HERE/name)) for name in ("prepare.py","source_controls.py","read_record.py","reader-derivation.json")}
 contract=dict(schema="heptatorch.integrated1083-mixed-contract-reader.source.v1",
  inputs=inputs,original_reader_sha256=ORIGINAL_READER,producer_source_contract_sha256=PRODUCER_CONTRACT,
  original_cases_source_sha256=CASES,original_oracle_contract_sha256=ORACLE,
  source_sha256=SOURCE,native_sha256=NATIVE,functions=1083,cases=1092,
  original_producer_contract_unchanged=True,derived_reader_inside_original_producer_contract=False,
  numerical_predicates_changed=False,unknown_oracle_fields_accepted=False,
  native_executed=False,Torch_executed=False,qualification_transferred=False)
 with (HERE/"source-contract.json").open("xb") as f:f.write(data(contract))
 args.output.mkdir(parents=True,exist_ok=False)
 rows=[]
 for path,raw in watched.items():
  target=args.output/"original-inputs"/path.name;target.parent.mkdir(exist_ok=True)
  with target.open("xb") as f:f.write(raw)
  rows.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw),snapshot=str(target)))
 need(all(read(path)==raw for path,raw in watched.items()),"all original producer bytes untouched")
 result=dict(status="PASS_COMPLETE_SOURCE_ADMISSION_ONLY",source_contract_sha256=sha(read(HERE/"source-contract.json")),
  derived_reader_sha256=sha(current),whole_source_inverse=proof,original_inputs=rows,
  full_oracle_object_recomputed_from_frozen_module_and_source=True,unknown_fields_ignored=False,
  native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 with (args.output/"report.json").open("xb") as f:f.write(data(result))
 print(json.dumps({k:result[k] for k in ("status","source_contract_sha256","derived_reader_sha256")},sort_keys=True),flush=True)
if __name__=="__main__":main()
