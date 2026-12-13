#!/usr/bin/env python3
"""Inactive where162 control preparation; parser fixtures are not semantic mutant kills."""
from pathlib import Path
import hashlib,json,re
HERE=Path(__file__).resolve().parent
CATALOG_SHA="3f2a119554ab129929211f6cb3222607ddfc6a7e032c44cabfb3979295bc3662"
CANDIDATE_SHA="d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a"
CANDIDATE_BYTES=4868484
PARENT_SHA="a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a"
FUNCTIONS=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def catalog():
 raw=(HERE/"mutation-catalog.json").read_bytes()
 need(sha(raw)==CATALOG_SHA,"complete frozen36 fixture catalog")
 rows=json.loads(raw)
 need(len(rows)==36 and len({r["id"]for r in rows})==36,"exact36 denominator")
 for row in rows:
  before=row["before_body"].encode();after=row["after_body"].encode()
  need(len(before)==row["before_pin"]["bytes"]and sha(before)==row["before_pin"]["sha256"],"complete before body")
  need(len(after)==row["after_pin"]["bytes"]and sha(after)==row["after_pin"]["sha256"],"complete after body")
  old=row["before"].encode();new=row["after"].encode()
  need(before.count(old)==1 and new not in before,"exact full anchor")
  need(before.replace(old,new,1)==after and after.count(new)==1 and after.replace(new,old,1)==before,"whole before/after inverse")
 return rows
def variants(candidate):
 need(type(candidate)is bytes and len(candidate)==CANDIDATE_BYTES and sha(candidate)==CANDIDATE_SHA,"exact complete candidate")
 original={m[1].decode():m[0]for m in FUNCTIONS.finditer(candidate)}
 need(len(original)==1486,"complete candidate function denominator")
 for row in catalog():
  before=row["before_body"].encode();after=row["after_body"].encode()
  need(candidate.count(before)==1 and original[row["function"]]==before,"one complete function anchor")
  mutated=candidate.replace(before,after,1)
  changed={m[1].decode():m[0]for m in FUNCTIONS.finditer(mutated)}
  need(list(changed)==list(original)and [n for n in original if original[n]!=changed[n]]==[row["function"]],"exact single whole-body variant")
  need(mutated.replace(after,before,1)==candidate,"whole candidate inverse")
  yield row,mutated
def validate_parser_fixtures(candidate,parse_source):
 original=parse_source(candidate)
 need(original["functions"]==1486 and not original["imports"],"original complete parse")
 records=[]
 for row,mutant in variants(candidate):
  diagnostic=parse_source(mutant)
  need(diagnostic["functions"]==1486 and not diagnostic["imports"],"variant full parse")
  records.append(dict(id=row["id"],function=row["function"],bytes=len(mutant),sha256=sha(mutant),parsed_functions=diagnostic["functions"],blocks=diagnostic["blocks"],instructions=diagnostic["instructions"],whole_body_inverse=True,semantic_execution=False))
 return dict(schema="heptatorch.where162.parser-control-preparation.v1",variants=records,count=len(records),parser_well_formed_only=True,source_refusal_executed=False,semantic_mutants_executed=False)
def run_source_refusals(candidate,verify_source,recover_parent,record):
 # A future reviewed full SOURCE controller supplies the unchanged parent chain.
 # The positive admissions execute first; an inactive or broken baseline cannot pass.
 good=verify_source(candidate);parent=recover_parent(candidate)
 need(good["functions"]==1486 and good["source_sha256"]==CANDIDATE_SHA and sha(parent)==PARENT_SHA,"actual own positive SOURCE admission")
 rejected=[]
 for row,mutant in variants(candidate):
  for name,fn in(("verify_source",verify_source),("recover_parent",recover_parent)):
   try:fn(mutant)
   except ValueError as error:
    complete=dict(id=row["id"],entry=name,source_sha256=sha(mutant),error_type=type(error).__name__,error=str(error))
    record(complete);rejected.append(complete)
   else:raise ValueError("whole source mutation accepted: "+row["id"]+"/"+name)
 need(len(rejected)==72,"complete36 by2 source identity controls")
 return dict(variants=36,source_refusals=72,results=rejected,semantic_mutant_kills_claimed=False)
