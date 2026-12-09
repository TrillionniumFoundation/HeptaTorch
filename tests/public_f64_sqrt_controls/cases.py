"""Two exact original case404 requests; every expected byte is observed by Torch."""
import copy
import hashlib
import json
from pathlib import Path
from wide_neg import cases as wide_inputs
from typed_relu import cases as relu_inputs

LITERAL_INPUT=dict(dtype=4,offset=0,shape=[2],storage_count=2,strides=None,
                   words=[0x3ff0000000000000,0x8000000000000000])
ORIGINAL_CASE_PINS={
 "wide_neg":("22063936e50a4e5da53be543fecc446a0fef529712da140a9afdb863b69da73a",405,"successor-unsupported-F64-neg"),
 "typed_relu":("117a548388a0ca08715e5922abb2ea0bf4b1d3b346ee3212238316400378367f",776,"relu-successor-unsupported-F64-neg"),
}
CASES=[]
for suite,module in (("wide_neg",wide_inputs),("typed_relu",relu_inputs)):
 digest,count,name=ORIGINAL_CASE_PINS[suite]
 assert module.CASE_SHA256==digest and len(module.CASES)==count
 row=module.CASES[404]
 assert row["name"]==name and row["controls"] is True and row["input"]==LITERAL_INPUT
 CASES.append(dict(name=suite+"-case404-public-f64-sqrt-successor",source_suite=suite,
  source_case_index=404,source_case_name=name,native_dtype=4,operation=11,torch_operation="sqrt",
  input=copy.deepcopy(LITERAL_INPUT)))
CASE_SHA256=hashlib.sha256(json.dumps(CASES,sort_keys=True,separators=(",",":")).encode()).hexdigest()
LOCATOR="build/canonical972-f64-sqrt-control-reference.json"
PACKAGE_FILES=("__init__.py","cases.py","reference.py","reader.py","native.py","run.py",
               "source-derivation.json","source-contract.json")
PER_SUCCESSOR_CENSUS=dict(frames=10,owner_reads=5,mapping_reads=0)

def producer_files(root,interpreter):
 names=(
  "tests/public_f64_sqrt_controls/__init__.py","tests/public_f64_sqrt_controls/cases.py",
  "tests/public_f64_sqrt_controls/reference.py","tests/typed_relu/__init__.py",
  "tests/typed_relu/cases.py","tests/typed_relu/reference.py",
  "tests/wide_neg/__init__.py","tests/wide_neg/cases.py",
  "tests/half_neg/__init__.py","tests/half_neg/cases.py",
  "tests/numeric_predicates/__init__.py","tests/numeric_predicates/cases.py",
  "tests/numeric_predicates/reference.py","tests/pytorch_oracle.py",
  "compatibility/pytorch-oracle-lock.json","compatibility/upstream-lock.json",
  "build/pytorch-install.json","build/pytorch-reference-support-install.json",
  "tests/pinned_reference_custody.py","compatibility/pytorch-reference-requirements.txt")
 return [Path(root)/name for name in names]+[Path(interpreter).resolve(strict=True)]
