"""Fresh complete caller/frame/integer composition with preserved unproved global premises."""
import argparse,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE/'basis'));sys.path.insert(0,str(HERE))
import prove_callers as IO
import release_callers as C
import caller_integer_bounds as B
import caller_frame_composition as F
import frame_bounds as FB
import frame_controls as FC
import caller_source_links as SL
import caller_phases as PH

def run(root,out):
 dep=root/'actual-release-dependency-v2/result';paths=sorted([p for p in(root/'inputs').rglob('*')if p.is_file()]+[root/'input-capture.json']+list(HERE.glob('*.py'))+list((HERE/'basis').glob('*.py'))+list((HERE/'dependency').glob('*.py'))+[dep/'source-proof.json',dep/'integer-bounds.json',dep/'report.json']);before=IO.snap(paths);IO.put(out/'inputs-before.json',IO.enc(before))
 for p in list(HERE.glob('*.py'))+list((HERE/'basis').glob('*.py'))+list((HERE/'dependency').glob('*.py')):IO.put(out/'executed-source'/p.relative_to(HERE),IO.read(p))
 b={p.stem:IO.read(p)for p in(root/'inputs/current').glob('*.hepta')};old={p.stem:IO.read(p)for p in(root/'inputs/previous').glob('*.hepta')}
 baseline=C.prove(b,old);baseline_raw=IO.enc(baseline);C.need(baseline_raw==IO.read(root/'inputs/callers/proof.json'),'whole baseline caller derivation remains identical');IO.put(out/'caller-source-proof.json',baseline_raw)
 rraw=IO.read(dep/'source-proof.json');iraw=IO.read(dep/'integer-bounds.json');C.need(rraw==IO.read(root/'inputs/release/source-proof.json')and iraw==IO.read(root/'inputs/release/integer-bounds.json'),'complete independently rerun release dependency');r=json.loads(rraw)
 C.need(r['source']==IO.pin(b['so_extent_release']),'release source belongs to the same complete current function')
 ranges=B.prove();frame=F.release_frame(r);remove=F.remove_source(b);lookup=C.A.run_slot_lookup(C.scalars(b));fb=FB.prove();links=SL.prove(baseline);controls=FC.prove(r)
 for path in lookup['source']['paths']:
  C.need(not path['writes'],'complete lookup readonly')
  for event in path['events']:C.need(event['callee']in('so_uget','so_slot_at'),'only source-bound lookup read closure')
 proof=dict(schema='heptatorch.release-caller-frame-composition.v1',status='PASS_CONDITIONAL_CALLER_RELEASE_FRAME_COMPOSITION',release_dependency=IO.pin(rraw),caller_dependency=IO.pin(baseline_raw),complete_release_frame=frame,complete_remove_source=remove,complete_lookup_source=lookup,universal_caller_ranges=ranges,universal_frame_ranges=fb,actual_source_links=links,caller_phases=PH.CONTRACT,mandatory_global_caller_duties=PH.DUTIES,extent_release_preserves_all_slot_families=True,storage_postread_conditionally_preserved=True,all_descriptor_lifetime_obligations_closed=False,migration_zero_tail_copy_exclusions_proved=False,global_memory_induction_complete=False,source33_admitted=False)
 proof=C.L.payload(proof);IO.put(out/'proof.json',IO.enc(proof));IO.put(out/'controls.json',IO.enc(controls));after=IO.snap(paths);IO.put(out/'inputs-after.json',IO.enc(after));C.need(before==after,'all complete composition inputs unchanged')
 report=dict(status=proof['status'],proof=IO.pin(IO.enc(proof)),controls=IO.pin(IO.enc(controls)),frame_writes=frame['write_records'],caller_integer_certificates=len(ranges['certificates']),frame_integer_certificates=len(fb['certificates']),source_interval_links=len(links['links']),controls_count=len(controls['controls']),all_inputs_unchanged=True,global_ownership_proved=False,source33_admitted=False);IO.put(out/'report.json',IO.enc(report));return report

def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a=argparse.ArgumentParser();a.add_argument('--inputs',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);sys.addaudithook(IO.audit)
 try:print(json.dumps(run(args.inputs.resolve(),out),sort_keys=True))
 except BaseException as e:IO.put(out/'failure.json',IO.enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()
