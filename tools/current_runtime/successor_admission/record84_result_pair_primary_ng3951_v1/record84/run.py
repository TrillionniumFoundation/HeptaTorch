import sys,json,argparse,hashlib,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'source'))
from ssa_paths import linked,unit_parse,need,pin
import descriptor_copy_ng as C
import record84_frames as P
import record84_entry as ENTRY
import record84_liveness as LIVE
import release_closure_inventory as INVENTORY
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 a=argparse.ArgumentParser();a.add_argument('--basis',required=True);a.add_argument('--output',required=True);o=a.parse_args()
 out=Path(o.output);out.mkdir(parents=True,exist_ok=False);b=Path(o.basis)
 source={p.name:p.read_bytes()for p in(b/'units').glob('*.hepta')}
 runtime=(b/'runtime.hepta').read_bytes();aggregate=(b/'full-aggregate.hepta').read_bytes();manifest=(b/'manifest.json').read_bytes()
 need(pin(runtime)['sha256']==C.ACTUAL and pin(aggregate)['sha256']==C.FULL,'exact complete NG source basis')
 D,Q,E,units,calls=linked(source,manifest);projected=unit_parse(runtime)[0]
 need(len(projected)==3747 and all(D[E[n]]==v for n,v in projected.items()),'complete projected-to-compiled identity')
 (out/'basis-binding.json').write_bytes(enc(dict(runtime=pin(runtime),aggregate=pin(aggregate),manifest=pin(manifest),units=units,all_external_calls=calls,compiled_definitions=len(D),projected_bodies_matched=len(projected))))
 t=time.monotonic()
 try:
  r=P.prove(D,Q,E)
  r['complete_upstream_entry_derivation']=ENTRY.prove(D,Q,E)
  r['complete_live_row_and_suffix_derivation']=LIVE.prove(D,Q,E)
  r['remaining_release_closure_inventory']=INVENTORY.inventory(D,Q,E)
 except BaseException:
  (out/'failure.txt').write_text(traceback.format_exc());raise
 r['basis']=dict(runtime=pin(runtime),aggregate=pin(aggregate),manifest=pin(manifest),units=units,complete_compiled_definitions=len(D),complete_projected_bodies_matched=len(projected),all_linked_calls=len(calls))
 raw=enc(r);(out/'proof.json').write_bytes(raw)
 print(json.dumps(dict(status=r['status'],proof=pin(raw),elapsed_s=time.monotonic()-t),sort_keys=True),flush=True)
if __name__=='__main__':main()
