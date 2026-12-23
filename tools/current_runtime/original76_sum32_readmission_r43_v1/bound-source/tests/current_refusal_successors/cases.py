"""Fourteen literal old requests; expected tensor bytes come only from real Torch."""
import copy
import hashlib
import json
from pathlib import Path
from half_neg import cases as half_inputs
from wide_neg import cases as wide_inputs
from typed_relu import cases as relu_inputs

SOURCE_PINS = {
 "half_neg": ("643da7cd50f0b9364444bac11a091b99b1fd6670b91979dca40e3227ee07cd69",371),
 "wide_neg": ("5796a0561637004f3cd5a5ac16cc0612e0ed51bd0c381c0440c2ced666ec0b84",405),
 "typed_relu": ("385968517dbd6f5ecd5606384fb8b8920544e0195fc4bf349dc0df76524538ac",776),
}
WIDTHS={4:8,5:2,6:2}
DTYPES={4:"torch.float64",5:"torch.float16",6:"torch.bfloat16"}
WORDS={4:[0x3ff0000000000000,0x8000000000000000],5:[0x3c00,0x8000],6:[0x3f80,0x8000]}
OPERATIONS=((12,"exp"),(13,"log"),(14,"sigmoid"),(15,"tanh"))
POSITIONS=(("half_neg",half_inputs,369,5),("half_neg",half_inputs,370,6),
           ("wide_neg",wide_inputs,404,4),("typed_relu",relu_inputs,404,4),
           ("typed_relu",relu_inputs,774,5),("typed_relu",relu_inputs,775,6))
CASES=[]
for suite,module,index,dtype in POSITIONS:
 digest,count=SOURCE_PINS[suite]
 assert hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()==digest and len(module.CASES)==count
 original=module.CASES[index]
 literal=dict(dtype=dtype,shape=[2],strides=None,offset=0,storage_count=2,words=WORDS[dtype])
 assert original["controls"] is True and original["input"]==literal
 common=dict(source_suite=suite,source_case_index=index,source_case_name=original["name"],
             native_dtype=dtype,input=copy.deepcopy(literal))
 if dtype==4:
  for operation,name in OPERATIONS:
   CASES.append(dict(common,name=suite+"-case404-"+name+"-successor",kind="unary",
                     opcode=3,operation=operation,torch_operation=name,old_expected_status=7))
 CASES.append(dict(common,name=suite+"-case%d-requires-factory-successor"%index,kind="factory",
                   opcode=97,operation=None,torch_operation="requires_grad_factory",old_expected_status=5))
assert len(CASES)==14 and len({row["name"]for row in CASES})==14
assert sum(row["kind"]=="unary"for row in CASES)==8 and sum(row["kind"]=="factory"for row in CASES)==6
CASE_SHA256=hashlib.sha256(json.dumps(CASES,sort_keys=True,separators=(",",":")).encode()).hexdigest()
LOCATOR="build/original35-current-refusal-successor-reference.json"
PACKAGE_FILES=("__init__.py","cases.py","reference.py","reader.py","native.py","run.py",
               "source-contract.json","source-derivation.json")
PER_SUCCESSOR_CENSUS={"unary":dict(frames=10,owner_reads=5,mapping_reads=0),
                     "factory":dict(frames=11,owner_reads=5,mapping_reads=0)}
def producer_files(root,interpreter):
 names=("tests/current_refusal_successors/__init__.py","tests/current_refusal_successors/cases.py",
        "tests/current_refusal_successors/reference.py","tests/typed_relu/__init__.py",
        "tests/typed_relu/cases.py","tests/typed_relu/reference.py",
        "tests/wide_neg/__init__.py","tests/wide_neg/cases.py",
        "tests/half_neg/__init__.py","tests/half_neg/cases.py",
        "tests/numeric_predicates/__init__.py","tests/numeric_predicates/cases.py",
        "tests/numeric_predicates/reference.py","tests/pytorch_oracle.py",
        "compatibility/pytorch-oracle-lock.json","compatibility/upstream-lock.json",
        "build/pytorch-install.json","build/pytorch-reference-support-install.json",
        "tests/pinned_reference_custody.py","compatibility/pytorch-reference-requirements.txt")
 return[Path(root)/name for name in names]+[Path(interpreter).resolve(strict=True)]
