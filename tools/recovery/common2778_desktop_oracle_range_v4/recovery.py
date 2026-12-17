"""Whole original recovery body specialized only to the fixed last five ranges."""
import ast,hashlib,importlib.util,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREVIOUS_SOURCE=Path("/tmp/HeptaTorch-common2778-desktop-range-source-v3/recovery.py")
PREVIOUS_SHA="f09a32003b6a07787a3ab38727da50e164845335d3cd09837d6221721923a5d2"
def need(ok,message):
    if not ok:raise ValueError(message)
def build(b,original):
    raw=PREVIOUS_SOURCE.read_bytes()
    need(len(raw)==14442 and hashlib.sha256(raw).hexdigest()==PREVIOUS_SHA,"whole actual frozen W3 recovery source")
    spec=importlib.util.spec_from_file_location("whole_actual_W3_failure_check",HERE/"prior.py")
    prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
    old=raw.decode();tree=ast.parse(old)
    old_function=ast.get_source_segment(old,next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="validate_prior"))
    old_pins=ast.get_source_segment(old,next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="EXPECTED_PRIOR" for t in n.targets)))
    changes=[
     ('PRIOR=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v2")',
      'PRIOR=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v3")'),
     (old_pins,"EXPECTED_PRIOR=ACTUAL_PREVIOUS_FAILURE_PINS"),
     (old_function,"def validate_prior(b):\n    return NEW_PRIOR_CHECK(b)"),
     ('"original-v2-census.json"','"original-v3-census.json"'),
     ('"complete-v2-source-inverse.json"','"complete-v3-source-inverse.json"'),
     ('"REUSED_COMPLETE_V2_SUCCESS"','"REUSED_COMPLETE_V3_SUCCESS"'),
     ('i in set(range(39))-{8}','i in set(range(200))-{68,155,168,180,187}'),
     ('"only the 38 actual old successes"','"only the195 actual completed W3 ranges"'),
     ('reused_prior_successes=38','reused_prior_successes=195'),
     ('expected_new_ranges=162','expected_new_ranges=5'),
     ('original_failed_v2_preserved=True','original_failed_v3_preserved=True'),
     ('reused_successful_ranges=38','reused_successful_ranges=195'),
     ('new_range_indices=162','new_range_indices=5')]
    text=old;counts=[]
    for before,after in changes:
        count=text.count(before)
        need(count>0 and after not in text,"explicit complete finite-five source change")
        counts.append(count);text=text.replace(before,after)
    inverse=text
    for (before,after),count in reversed(list(zip(changes,counts,strict=True))):
        need(inverse.count(after)==count,"exact whole old recovery inverse multiplicity")
        inverse=inverse.replace(after,before)
    need(inverse.encode()==raw,"whole original W3 recovery restored, every old function byte retained")
    m=types.ModuleType("complete_original_recovery_v3_explicit_final_five")
    m.__file__=str(HERE/"recovery.py")
    m.__dict__.update(ACTUAL_PREVIOUS_FAILURE_PINS=prior.PINS,
        NEW_PRIOR_CHECK=lambda base:prior.validate(base,original))
    exec(compile(text,str(PREVIOUS_SOURCE)+":explicit-fixed-five","exec",dont_inherit=True,optimize=0),m.__dict__)
    def bodies(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    a,z=bodies(old),bodies(text)
    changed=[n for n in a if a[n]!=z[n]]
    need(a.keys()==z.keys() and changed==["validate_prior","prepare_inputs","verify_prior","provenance_check","worker"],
         "only prior admission, explicit labels/counts and selected reuse identity changed")
    proof=dict(original_bytes=len(raw),original_sha256=PREVIOUS_SHA,effective_bytes=len(text.encode()),
        effective_sha256=hashlib.sha256(text.encode()).hexdigest(),whole_original_inverse=True,
        changes=[dict(before=a,after=b,occurrences=n) for (a,b),n in zip(changes,counts,strict=True)],
        changed_functions=changed,unchanged_original_request_response_copy_retry_and_assembly_functions=True)
    return m,prior,proof
