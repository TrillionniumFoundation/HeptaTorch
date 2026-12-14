#!/usr/bin/env python3
"""Identity refusals for the exact18 changed/new bodies; no semantic-kill claim."""
import hashlib
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def run(project,inputs,candidate):
 before=project.functions(inputs[project.HERE/"origin/parent1555.hepta"]);after=project.functions(candidate)
 need(project.verify_captured(candidate,inputs)["functions"]==1565 and project.recover_captured(candidate,inputs)==inputs[project.HERE/"origin/parent1555.hepta"],"both complete source checks accept exact source")
 variants=[]
 for name in project.CONFIG["changed"]:
  need(candidate.count(after[name])==1,"one complete changed body")
  variants.append(("restore-parent-body:"+name,candidate.replace(after[name],before[name],1)))
 for name in project.CONFIG["added"]:
  need(candidate.count(after[name])==1,"one complete added body")
  variants.append(("omit-new-body:"+name,candidate.replace(after[name],b"",1)))
 need(len(variants)==len({n for n,b in variants})==len({sha(b)for n,b in variants})==18 and all(b!=candidate for n,b in variants),"all18 distinct fixed source variants")
 rows=[]
 for label,bad in variants:
  refusals=[]
  for name,checker in [("verify_captured",project.verify_captured),("recover_captured",project.recover_captured)]:
   try:checker(bad,inputs)
   except (ValueError,AssertionError)as e:refusals.append(dict(checker=name,type=type(e).__name__,message=str(e)))
   else:raise AssertionError("bad complete source accepted: "+label+" "+name)
  need(len(refusals)==2,"both complete source checks refuse")
  rows.append(dict(label=label,bytes=len(bad),sha256=sha(bad),refusals=refusals))
 return dict(schema="heptatorch.overlap-view-vjp1565.source-identities.v1",status="PASS_18_COMPLETE_BODY_IDENTITIES_36_REFUSALS_ONLY",source_variants=18,source_identity_refusals=36,controls=rows,captured_positive_checks=2,inputs_previously_admitted=True,final_full_physical_recheck_required=True,semantic_mutation_kills_claimed=False,native_executed=False,HIA_executed=False)
