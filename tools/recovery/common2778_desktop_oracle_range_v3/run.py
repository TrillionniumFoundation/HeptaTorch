"""Explicit recovery of a short official Range body; original v2 is retained."""
import argparse, ast, hashlib, importlib.util, json, types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL_SHA="510e73ce85bf55589c3f48df738630af59af54eef9d21538c3989f117f2bbf70"
OUTPUT=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v3")
def need(ok,message):
    if not ok: raise ValueError(message)
def load_base():
    path=HERE/"original-range.py";raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==ORIGINAL_SHA,"complete fixed original v2 Range producer")
    edits=[
        ('timeout_seconds=900))','timeout_seconds=7200))'),
        ('receipt=module.execute(argv,directory,900,cwd=output)','receipt=module.execute(argv,directory,7200,cwd=output)'),
        ('    initial=observe(output);save(output/"startup.json",dict(profile=PROFILE,observation=initial,source_inputs=source_inputs))',
         '    source_inputs.update(EXTRA_SOURCE_INPUTS())\n    initial=observe(output);save(output/"startup.json",dict(profile=PROFILE,observation=initial,source_inputs=source_inputs))'),
        ('        final=observe(output);need(violation(final) is None,"final full range resource reserves")',
         '        VERIFY_PRIOR_CENSUS()\n        final=observe(output);need(violation(final) is None,"final full range resource reserves")')]
    text=raw.decode()
    for a,b in edits:
        need(text.count(a)==1 and b not in text,"one explicit v3 supervision insertion")
        text=text.replace(a,b)
    inv=text
    for a,b in reversed(edits):
        need(inv.count(b)==1,"one whole original v2 inverse");inv=inv.replace(b,a)
    need(inv.encode()==raw,"all complete original v2 bytes restored")
    def bodies(s): return {x.name:ast.get_source_segment(s,x) for x in ast.parse(s).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
    old,new=bodies(raw.decode()),bodies(text)
    need(old.keys()==new.keys() and [n for n in old if old[n]!=new[n]]==["execute"],"all original HTTP, header, identity, and cleanup helper bodies retained")
    mod=types.ModuleType("complete_original_range_v2")
    mod.__file__=str(HERE/"run.py")
    exec(compile(text,str(HERE/"original-range.py")+":explicit-recovery-v3","exec",dont_inherit=True,optimize=0),mod.__dict__)
    original_profile=dict(mod.PROFILE)
    mod.PROFILE=dict(original_profile,schema="heptatorch.common2778.short-body-recovery.resources.v3",
        parent_deadline_seconds=7200,output_cap_bytes=800*(1<<20),stop_before_output_bytes=768*(1<<20),
        one_request_per_part=False,max_new_attempts_per_missing_part=2,retained_v2_successful_parts=38,
        transport_only_deadline=True,original_installation_and_numerical_deadlines_unchanged=True,
        basis=dict(original_worker_seconds=554.5958859678358,original_complete_parts=38,
            original_partial_bytes=1032192,missing_part_indices=162,
            conservative_total_deadline_seconds=7200,all_failed_attempt_bytes_retained=True))
    proof=dict(schema="heptatorch.common2778.range-v3.complete-original-inverse.v1",
        original_sha256=ORIGINAL_SHA,original_bytes=len(raw),effective_sha256=hashlib.sha256(text.encode()).hexdigest(),
        complete_original_inverse=True,changed_function_bodies=["execute"],changes=[dict(before=a,after=b) for a,b in edits],
        original_profile=original_profile,explicit_transport_profile=mod.PROFILE,
        original_HTTP_request_and_response_validation_bodies_unchanged=True,
        original_PID_starttime_pidfd_cleanup_and_EOF_unchanged=True,
        actual_worker_replacement="recovery.worker; copies only verified original successful bytes; at most two new attempts per missing range")
    spec=importlib.util.spec_from_file_location("official_short_body_recovery",HERE/"recovery.py")
    recovery=importlib.util.module_from_spec(spec);spec.loader.exec_module(recovery)
    return mod,recovery,proof
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    mode=p.add_mutually_exclusive_group(required=True);mode.add_argument("--execute",action="store_true");mode.add_argument("--worker",action="store_true")
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    need(a.output.absolute()==OUTPUT,"one fresh v3 namespace; never overwrite v1/v2")
    b,r,proof=load_base()
    b.EXTRA_SOURCE_INPUTS=lambda:r.prepare_inputs(HERE,a.output,b,proof)
    b.VERIFY_PRIOR_CENSUS=lambda:r.verify_prior(a.output,b)
    if a.worker:r.worker(a.output,b)
    else:
        check=json.loads((HERE/"source-check/report.json").read_bytes())
        need(check["status"]=="PASS_COMPLETE_ORIGINAL_V2_INVERSE_AND_BOUNDED_RECOVERY_FIXTURES"
             and check["HTTP_requests"]==0,"actual complete source fixture before any recovery request")
        for path,pin in check["source_inputs"].items():
            need(b.identity(Path(path))==pin,"all actual fixture producers physically unchanged")
        b.execute(a.output)
if __name__=="__main__":main()
