#!/usr/bin/env python3
"""Execute every unchanged original1445 source-refusal construction on its complete parent source."""
import json
def run(p,Q,O,parent,candidate,read,dump,need,sha):
  bodies=p.functions(candidate);before=read(Q/"before/rankn_i64_dims_fill.hepta");after=read(Q/"after/rankn_i64_dims_fill.hepta");previous=read(Q/"added/rankn_i64_dims_previous_fill.hepta");fast=read(Q/"added/rankn_i64_dims_singleton_copy.hepta")
  def one(raw,old,new):
   need(raw.count(old)==1,"one full control body");return raw.replace(old,new,1)
  variants=[("original1443-without-fix",parent),("remove-singleton-helper",one(candidate,fast,b"")),("remove-previous-fill",one(candidate,previous,b"")),("restore-old-fill",one(candidate,after,before)),("alter-general-alias",one(candidate,previous,previous.replace(b'"value":9',b'"value":7',1))),("alter-singleton-helper",one(candidate,fast,fast.replace(b'const() {"value":1}',b'const() {"value":0}',1))),("alter-wrapper",one(candidate,after,after.replace(b'const() {"value":1}',b'const() {"value":0}',1))),("drop-cumsum-command",one(candidate,bodies["rankn_i64_cumsum_command"],b"")),("drop-prod-command",one(candidate,bodies["rankn_i64_prod_command"],b"")),("drop-dims-command",one(candidate,bodies["rankn_i64_dims_command"],b"")),("extra-unparsed-byte",candidate+b" "),("truncate-final-newline",candidate[:-1])]
  inherited_controls=json.loads(read(Q/"origins/component1433-source-controls.json","a9166e6cb69f345aa6577560051b6f3091649229f16f243b7ed80519f6577de5"))
  inherited_labels=[row["label"]for row in inherited_controls["controls"]]
  need(len(inherited_labels)==12 and [label.replace("original1443-without-fix","original1431-without-fix")for label,_ in variants]==inherited_labels,"all12 original source-refusal constructions retained")
  component_bodies=p.functions(read(p.COMPONENT1433,p.CONFIG["component1433_source_sha256"]))
  variants.extend([
   ("drop-cumprod156-command",one(candidate,bodies["rankn_i64_cumprod_command"],b"")),
   ("drop-cumextrema157-command",one(candidate,bodies["rankn_i64_cumextrema_command"],b"")),
   ("alter-inherited156-dispatch",one(candidate,bodies["rankn_i64_cumextrema_previous_command"],one(bodies["rankn_i64_cumextrema_previous_command"],b'{"value":156}',b'{"value":155}'))),
   ("alter-inherited155-dispatch",one(candidate,bodies["rankn_i64_cumprod_previous_command"],one(bodies["rankn_i64_cumprod_previous_command"],b'{"value":155}',b'{"value":154}'))),
   ("restore-component1433-outer-command",one(candidate,bodies["command"],component_bodies["command"])),
   ("mistake-component1433-for-combined1445",read(p.COMPONENT1433,p.CONFIG["component1433_source_sha256"])),
   ("alter-singleton-constant-word",one(candidate,fast,one(fast,b"call(rs_s,rs_at,rs_value)",b"call(rs_s,rs_at,rs_index)"))),
   ("alter-inherited157-empty-output",one(candidate,bodies["rankn_i64_cumextrema_fill"],one(bodies["rankn_i64_cumextrema_fill"],b"branch is_empty done() geometry",b"branch is_empty corrupt(em_s) geometry")))
  ])
  need(len(variants)==20 and len({sha(v)for _,v in variants})==20 and all(v!=candidate for _,v in variants),"twenty distinct complete bad sources; original12 plus8 combined-core cases")
  negatives=[]
  for label,bad in variants:
   refusals=[]
   for name,checker in(("verify_source",p.verify_source),("recover_parent",p.recover_parent)):
    try:checker(bad,read)
    except (ValueError,AssertionError)as e:refusals.append(dict(checker=name,exception=type(e).__name__,reason=str(e)))
    else:raise AssertionError("bad source accepted: "+label+" "+name)
   negatives.append(dict(label=label,bytes=len(bad),sha256=sha(bad),refused=True,refusals=refusals))
  dump(O/"source-controls.json",dict(status="PASS_20_COMPLETE_SOURCE_VARIANTS_40_IDENTITY_REFUSALS_ONLY",controls=negatives,inherited_refusal_constructions=12,new_combined_core_constructions=8,refusals=sum(len(row["refusals"])for row in negatives),semantic_or_native_execution=False))
  return json.loads(read(O/"source-controls.json"))
