"""Explicit whole-source metadata derivations for the complete resource domain."""
from prepare_base import *
OLD_RESOURCE_SOURCE="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
OLD_RESOURCE_IMAGE="adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
OLD_DOMAIN="tools/current_runtime/successor_image16_v1"
IMAGE16=INPUT/"image16"

def helper_derivation(ctx,name,before,after,proof):
 helper(ctx,DOMAIN+"/"+name,after)
 helper(ctx,DOMAIN+"/basis-"+name,before)
 helper(ctx,DOMAIN+"/"+name+".inverse.json",encoded(proof))
 return after

def metadata_derive(ctx,name,before,pairs,label):
 after,proof=edits_exact(before,pairs,label)
 return helper_derivation(ctx,name,before,after,proof)

def whole_named_metadata(ctx,name,before,translations,label):
 after=before
 rows=[]
 for old,new in translations:
  a,b=old.encode(),new.encode();count=after.count(a)
  assert count>0 and a!=b
  after=after.replace(a,b)
  rows.append(dict(before=old,after=new,count=count))
 proof=inverse(before,after,[dict(before=before.decode(),after=after.decode(),count=1)],label)
 proof["explicit_metadata_substitutions"]=rows
 return helper_derivation(ctx,name,before,after,proof)

def prepare_domains(ctx):
 for name in ("resource_lookup_domain.py","resource_owner_domain.py"):
  path=IMAGE16/name
  if not path.exists():path=INPUT/name
  helper(ctx,DOMAIN+"/"+name,path.read_bytes())
 for name in ("resource_r4_lookup_domain.py","resource_record_domain.py"):
  before=(IMAGE16/name).read_bytes()
  count_guard=("len(actual)==2831" if name=="resource_record_domain.py" else "len(actual) == 2831")
  metadata_derive(ctx,name,before,[
   (OLD_RESOURCE_SOURCE,NEW_SOURCE),
   (count_guard,count_guard.replace("2831","3397"))],
   "exact actual source identity and complete function denominator; all source-domain predicates retained")
 old_archive=(IMAGE16/"resource-audit-pins.json.gz").read_bytes()
 assert sha(old_archive)=="bf8389ac33cf84e4e1ba6ff8212c7d21bf0d6b50d9891be4179813620dfb97d6"
 old_raw=gzip.decompress(old_archive);old=json.loads(old_raw)
 assert pin(old_raw)==dict(bytes=521887,sha256="bb5432950df79384d7803c54d6031a717bcd8fa7da9bce789aa215b96f1ef90f")
 assert set(old)=={"actual_functions","canonical_functions"}
 actual={name:pin(body) for name,body in ctx["actual_functions"].items()}
 canonical={name:pin(body) for name,body in ctx["old_functions"].items()}
 assert canonical==old["canonical_functions"]
 new_raw=encoded(dict(actual_functions=actual,canonical_functions=canonical))
 new_archive=gzip.compress(new_raw,compresslevel=9,mtime=0)
 helper(ctx,DOMAIN+"/resource-audit-pins.json.gz",new_archive)
 helper(ctx,DOMAIN+"/basis-resource-audit-pins.json.gz",old_archive)
 helper(ctx,DOMAIN+"/resource-audit-pins.inverse.json",encoded(dict(
  schema="heptatorch.original35.a38-complete-body-census.r151.v1",
  original_archive=pin(old_archive),original_raw=pin(old_raw),
  actual_archive=pin(new_archive),actual_raw=pin(new_raw),
  source_sha256=NEW_SOURCE,canonical_source_sha256=CANONICAL,
  actual_functions=3397,canonical_functions=800,
  full_actual_function_bytes_reassembled=True,canonical_all_body_pins_unchanged=True,
  old_census_retained_exact=True,native_executed=False)))
 metadata_derive(ctx,"resource_audit_domain.py",(INPUT/"resource_audit_domain.py").read_bytes(),[
  (OLD_RESOURCE_SOURCE,NEW_SOURCE),
  (sha(old_raw),sha(new_raw)),(sha(old_archive),sha(new_archive)),
  ("PINS_BYTES = 521887","PINS_BYTES = "+str(len(new_raw)))],
  "bind complete actual source and every actual/canonical function body; preserve all audit predicates")
 new_r4=sha(ctx["overlay"][DOMAIN+"/resource_r4_lookup_domain.py"])
 new_record=sha(ctx["overlay"][DOMAIN+"/resource_record_domain.py"])
 extended=metadata_derive(ctx,"resource_extended_owner_domain.py",(IMAGE16/"resource_extended_owner_domain.py").read_bytes(),[
  ("80e521a1e3656f7d1e7407d0ea294b8f9bf504dda277371d33aeb3c4a731fede",new_r4),
  ("8a9906819d0396c29efd54615ca859cf683fe9e197c00588b710bac7d0de56da",new_record)],
  "same complete observed Owner predicates bound to current source-domain helpers")
 whole_named_metadata(ctx,"resource_owner_binding.py",(IMAGE16/"resource_owner_binding.py").read_bytes(),[
  (OLD_RESOURCE_SOURCE,NEW_SOURCE),(OLD_RESOURCE_IMAGE,NEW_IMAGE),(OLD_DOMAIN,DOMAIN),
  ("49646babb79d53853106d8cae10cca0ea5454d7fcce09d4b2bbf3911db3ec7d8",sha(extended))],
  "actual image/source identity and helper location only; original Owner decode and verify execute unchanged")
 route=whole_named_metadata(ctx,"command_route_domain.py",(IMAGE16/"command_route_domain.py").read_bytes(),[
  (OLD_RESOURCE_SOURCE,NEW_SOURCE),("2831","3397"),
  ("753fb63c8a8e0315864338a6b395a03cc0da4cec0cc2859a87936dd0db5102b5",
   sha(ctx["overlay"][DOMAIN+"/command_dispatch.py"])),
  ("75c8cf23b45148dfe134f88392b636893acd1f667487c168bc8ddf08a347f643",
   sha(ctx["overlay"][DOMAIN+"/resource_audit_domain.py"])),
  ("bf8389ac33cf84e4e1ba6ff8212c7d21bf0d6b50d9891be4179813620dfb97d6",sha(new_archive)),
  ("80e521a1e3656f7d1e7407d0ea294b8f9bf504dda277371d33aeb3c4a731fede",new_r4),
  ("8a9906819d0396c29efd54615ca859cf683fe9e197c00588b710bac7d0de56da",new_record)],
  "complete dispatch13 and original resource obligations with explicit a38 source identity")
 owner_source=whole_named_metadata(ctx,"resource_owner_sources.py",(IMAGE16/"resource_owner_sources.py").read_bytes(),[
  (OLD_DOMAIN,DOMAIN)],"explicit location of additional complete Owner observation helper")
 path=OUT/"source-helper-execution"/"resource_owner_sources.py"
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(owner_source)
 module=load(path,"a38_original7_owner_source_derivation")
 proof=module.apply(ctx["derived"],ctx["journal"],ctx["rewrite"])
 for rel,row in proof["source_derivations"].items():ctx["proofs"].setdefault(rel,[]).append(row)
 ctx["owner_source_derivation"]=proof
 return ctx
