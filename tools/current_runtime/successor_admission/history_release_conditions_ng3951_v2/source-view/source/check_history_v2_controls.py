"""Semantic source and model-binding controls added by history v2."""
import importlib.util
from pathlib import Path
import history_release_effects as M
from check_history_controls import constant,enc,pin,save

BUDGET_REASONS=('every admitted inner entry has the exact count<=16777216-seen source guard',
                'outer failure retains the exact over-budget branch')
CASES=[
 ('changed-edge-budget','history_rebind_captured_edges',*constant('v92',16777216,16777215),BUDGET_REASONS),
 ('reversed-remaining-budget','history_rebind_captured_edges',
  '  v93:u64 = int.sub.wrap(v92,v80)\n','  v93:u64 = int.sub.wrap(v80,v92)\n',BUDGET_REASONS),
 ('changed-budget-guard','history_rebind_captured_edges',
  '  v94:bool = compare.gt(v91,v93)\n','  v94:bool = compare.ge(v91,v93)\n',BUDGET_REASONS),
 ('next-node-header-replaced-with-tail','history_rebind_captured_edges',*constant('v14',8,3976),('next-node guard',)),
 ('object-tag-boundary-shift','object_address',*constant('v2',9223372036854775808,9223372036854775807),
  ('exact complete object-address tag guards and resolved formula',)),
 ('object-low-address-mask-shift','object_address',*constant('v13',9223372036854775807,9223372036854775806),
  ('exact complete object-address tag guards and resolved formula',)),
 ('object-resolver-reads-capacity','object_address',*constant('v9',16,24),
  ('exact complete object-address tag guards and resolved formula',)),
 ('dptr-descriptor-stride-shift','dptr',*constant('v10',672,664),('exact complete dptr page/address formula',)),
 ('release-forwards-pointer-not-node','node_release',
  '  v30:u64 = call(v19,v20) {"function":"gradient_gc_enqueue"}\n',
  '  v30:u64 = call(v19,v21) {"function":"gradient_gc_enqueue"}\n',
  ('metadata closure forwards the same admitted descriptor id',)),
 ('queue-tail-stores-header-address','retained_gc_enqueue_original',
  '  v143:u64 = call(v138,v142,v139) {"function":"putw"}\n',
  '  v143:u64 = call(v138,v142,v142) {"function":"putw"}\n',
  ('queue headers store the same admitted descriptor id',)),
 ('inner-loop-changes-used-budget','history_rebind_captured_edges',
  '  jump b12(v347,v348,v349,v350,v351,v352,v353,v355,v358)\n',
  '  jump b12(v347,v348,v349,v350,v351,v355,v353,v355,v358)\n',
  ('inner iteration advances exactly one edge and preserves parent count',)),
 ('queue-marker-overwrites-array-pointer','retained_gc_enqueue_original',*constant('v113',432,184),
  ('exact whole metadata write footprint retained_gc_enqueue_original',)),
]

def check(definitions,resolutions,exports,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False);rows=[]
    for index,(label,name,old,new,expected)in enumerate(CASES):
        case=out/('%02d-'%index+label);key=exports[name];original=definitions[key]
        old=old.encode();new=new.encode();assert original.count(old)==1
        changed=dict(definitions);changed[key]=original.replace(old,new)
        save(case/'original.hepta',original);save(case/'mutated.hepta',changed[key])
        reason=None
        try:M.effects(changed,resolutions,exports,include_closures=False)
        except ValueError as error:reason=str(error)
        assert reason is not None and any(x in reason for x in expected),(label,expected,reason)
        row=dict(case=label,function=name,original=pin(original),mutated=pin(changed[key]),
            expected_rejections=list(expected),observed_rejection=reason,
            semantic_rejection=True,source_hash_gate_not_used=True)
        save(case/'report.json',enc(row));rows.append(row)
    original_module=M.L;source=Path(original_module.__file__).read_bytes()
    for name,old,new in [('ARRAY_HEADER',8,0),('ARRAY_STRIDE',16,8),
                         ('DESCRIPTOR_BYTES',672,664),('RUNTIME_PREFIX',139264,139256)]:
        label='layout-source-constant-'+name.lower();case=out/label
        before=(name+'='+str(old)+'\n').encode();after=(name+'='+str(new)+'\n').encode()
        assert source.count(before)==1
        mutated=source.replace(before,after)
        save(case/'original.py',source);save(case/'mutated.py',mutated)
        spec=importlib.util.spec_from_file_location('layout_control_'+name,case/'mutated.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        reason=None
        try:
            M.L=module
            try:M.effects(definitions,resolutions,exports,include_closures=False)
            except ValueError as error:reason=str(error)
        finally:M.L=original_module
        expected='physical admission constants equal the complete source address/word formulas'
        assert reason is not None and expected in reason,(label,reason)
        row=dict(case=label,constant=name,old_value=old,new_value=new,original=pin(source),
            mutated=pin(mutated),complete_mutated_module_actually_imported=True,
            expected_rejections=[expected],observed_rejection=reason,
            semantic_rejection=True,source_hash_gate_not_used=True)
        save(case/'report.json',enc(row));rows.append(row)
    assert M.L is original_module
    report=dict(status='PASS_ALL_NEW_HISTORY_V2_SOURCE_AND_MODEL_BINDING_CONTROLS',
        controls=len(rows),new_hia_source_controls=len(CASES),
        complete_model_source_controls=len(rows)-len(CASES),complete_rows=rows,
        original_hia_modified=False,source_hash_failure_used_as_semantic_rejection=False,
        native_executed=False,Torch_executed=False,source33_admitted=False)
    save(out/'report.json',enc(report));return report
