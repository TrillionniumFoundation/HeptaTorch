"""Bind published complete release lemmas to this exact compiled population.

The four extent-release loops are reused, not replaced by a bounded execution.
Their complete published transition object and unchanged source are inputs.
The original complete caller derivation and frame/range composition are
re-executed and compared with their complete published proof bytes.
"""
import hashlib,json,sys
from pathlib import Path
from ssa_paths import need,pin
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'legacy_release/basis'))
sys.path.insert(0,str(HERE/'legacy_release'))
import release_callers as C
import caller_frame_composition as F
import caller_integer_bounds as B
import frame_bounds as FB
import caller_source_links as SL
import caller_phases as PH

def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def prove(definitions,resolutions,exports,root):
 root=Path(root);base=root/'inputs/release-legacy';ref=base/'reference'
 b={p.stem:p.read_bytes()for p in sorted((base/'current').glob('*.hepta'))}
 old={p.stem:p.read_bytes()for p in sorted((base/'previous').glob('*.hepta'))}
 need(len(b)==len(old)==29,'complete published caller population retained')
 bindings=[]
 for name,raw in sorted(b.items()):
  key=exports.get(name)
  if key is None:
   keys=[k for k in definitions if k[1]==name]
   need(len(keys)==1,'unambiguous whole compiled definition for private parent helper');key=keys[0]
  need(definitions[key]==raw,'published complete parent function equals actual compiled body: '+name)
  bindings.append(dict(function=name,compiled_key=key,whole_body=pin(raw),previous_whole_body=pin(old[name])))
 publication=json.loads((root/'inputs/upstream-publications/release-composition-root-review-v1/publication-manifest.json').read_bytes())
 source_bindings=[]
 for row in publication['files']:
  if not row['path'].startswith('source/'):continue
  p=HERE/'legacy_release'/row['path'][7:];raw=p.read_bytes()
  need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete unchanged published release checker source')
  need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob'],'whole published checker Git blob')
  source_bindings.append(dict(path=row['path'],git_blob=row['git_blob'],**pin(raw)))
 baseline=C.prove(b,old);baseline_raw=enc(baseline)
 need(baseline_raw==(ref/'caller-proof.json').read_bytes(),'complete original caller proof reproduced exactly')
 release_raw=(ref/'release-source-proof.json').read_bytes();release=json.loads(release_raw)
 need(release['source']==pin(definitions[exports['so_extent_release']]),'whole reused release source is the actual compiled function')
 frame=F.release_frame(release);remove=F.remove_source(b);lookup=C.A.run_slot_lookup(C.scalars(b))
 for path in lookup['source']['paths']:
  need(not path['writes'],'whole legacy lookup readonly')
  need(all(e['callee']in('so_uget','so_slot_at')for e in path['events']),'complete lookup read closure')
 ranges=B.prove();bounds=FB.prove();links=SL.prove(baseline)
 composed=dict(schema='heptatorch.release-caller-frame-composition.v1',status='PASS_CONDITIONAL_CALLER_RELEASE_FRAME_COMPOSITION',
  release_dependency=pin(release_raw),caller_dependency=pin(baseline_raw),complete_release_frame=frame,complete_remove_source=remove,complete_lookup_source=lookup,
  universal_caller_ranges=ranges,universal_frame_ranges=bounds,actual_source_links=links,caller_phases=PH.CONTRACT,mandatory_global_caller_duties=PH.DUTIES,
  extent_release_preserves_all_slot_families=True,storage_postread_conditionally_preserved=True,all_descriptor_lifetime_obligations_closed=False,
  migration_zero_tail_copy_exclusions_proved=False,global_memory_induction_complete=False,source33_admitted=False)
 composed=C.L.payload(composed);raw=enc(composed)
 need(raw==(ref/'composition-proof.json').read_bytes(),'complete original release/caller frame composition reproduced exactly')
 need(frame['write_records']==15 and frame['normal_return_phase_fixed_point']['all_normal_nonzero_returns_preserve_owner'],'all actual extent-release writes and failure phases retained')
 need(frame['conditional_frame']==dict(count=[139296,139304],free_start='H+128+512*S',free_end='H+144+528*S',
  preserves=['S and P headers','all eight families of complete slot rows','all data pool bytes','physical prefix before H'],
  premises=['admitted stable owner layout','legal initial free count and sorted disjoint free list','valid-index remove contract','exclusive mutable access throughout normal call']),
  'the full imported release frame has its original geometry and premises')
 return dict(status='PASS_EXACT_PUBLISHED_RELEASE_FRAME_REUSE',whole_compiled_bindings=bindings,complete_published_source_bindings=source_bindings,
  caller_proof=pin(baseline_raw),composition_proof=pin(raw),release_source_proof=pin(release_raw),complete_reproduced_composition=composed,
  reused_release_transition_object=release,complete_release_loops_replaced_by_samples=False,all_original_4096_step_and128_depth_budgets_unchanged=True,
  legacy_integer_bounds=pin((ref/'release-integer-bounds.json').read_bytes()),
  source33_admitted=False,native_executed=False)
