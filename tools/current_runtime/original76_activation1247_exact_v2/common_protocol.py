#!/usr/bin/env python3
"""Add one declared legacy proof alias for the exact common1217 candidate."""
import copy,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
FUNCTIONS=1217
ORIGINAL="439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c"
def need(value,message):
 if not value:raise AssertionError(message)
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def original():
 path=HERE/"source_protocol.py";raw=path.read_bytes()
 need(hashlib.sha256(raw).hexdigest()==ORIGINAL,"complete original source tuple protocol")
 spec=importlib.util.spec_from_file_location("rsqrt_common1217_frozen_protocol",path)
 m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def validate(result,source_sha256,functions):
 need(source_sha256==SOURCE and type(functions)is int and functions==FUNCTIONS,"only the declared actual common1217 source")
 need(type(result)is tuple and len(result)==2,"entire actual two-tuple")
 canonical,proof=result
 need(isinstance(proof,dict),"entire actual common proof")
 need("native_qualification_transferred"in proof and proof["native_qualification_transferred"]is False,"actual native qualification field present and exact False")
 need("numerical_qualification_transferred"not in proof,"old numerical alias absent from actual common proof")
 augmented=dict(proof)
 augmented["numerical_qualification_transferred"]=proof["native_qualification_transferred"]
 return original().validate((canonical,augmented),source_sha256,functions)
def refusal_controls(result,source_sha256,functions):
 """The original eleven controls receive the actual augmented profile tuple."""
 return original().refusal_controls(result,source_sha256,functions)
def adapter_controls(actual,source_sha256,functions):
 canonical,proof=actual;before=copy.deepcopy(proof);raw_before=encoded(proof)
 adapted=validate(actual,source_sha256,functions)
 need(adapted[0]is canonical and adapted[1]is not proof,"same canonical bytes and distinct augmented proof")
 restored=dict(adapted[1]);del restored["numerical_qualification_transferred"]
 need(restored==proof and encoded(restored)==raw_before and proof==before,"all actual proof fields preserved and original proof unmodified")
 need(set(adapted[1])==set(proof)|{"numerical_qualification_transferred"},"only one declared alias added")
 malformed=[]
 for value in(True,0,None,"false"):
  p=dict(proof);p["native_qualification_transferred"]=value
  malformed.append(("native-field-"+repr(value),(canonical,p),source_sha256,functions))
 p=dict(proof);del p["native_qualification_transferred"]
 malformed.append(("missing-native-field",(canonical,p),source_sha256,functions))
 for value in(False,True):
  p=dict(proof);p["numerical_qualification_transferred"]=value
  malformed.append(("unexpected-original-numerical-field-"+repr(value),(canonical,p),source_sha256,functions))
 malformed.extend([("wrong-requested-source",actual,"0"*64,functions),
  ("wrong-requested-count",actual,source_sha256,functions+1),
  ("boolean-requested-count",actual,source_sha256,True),
  ("non-tuple",list(actual),source_sha256,functions),
  ("three-return-roles",(canonical,proof,None),source_sha256,functions),
  ("missing-proof",(canonical,),source_sha256,functions)])
 rejected=[]
 for label,result,source,count in malformed:
  try:validate(result,source,count)
  except(AssertionError,KeyError,TypeError):rejected.append(label)
  else:raise AssertionError("invalid actual proof alias domain admitted: "+label)
 need(len(rejected)==13 and encoded(proof)==raw_before,"all thirteen adapter refusals and unchanged original proof")
 return dict(status="PASS_EXPLICIT_COMMON_PROOF_ALIAS_AND13_DOMAIN_REFUSALS_ONLY",
  actual_proof_sha256=hashlib.sha256(raw_before).hexdigest(),
  augmented_proof_sha256=hashlib.sha256(encoded(adapted[1])).hexdigest(),
  actual_proof_fields_preserved=True,actual_proof_object_modified=False,
  canonical800_bytes_object_preserved=True,legacy_alias_explicitly_added=True,
  refusal_count=len(rejected),refusals=rejected,native_executed=False,numerical_qualification=False)
