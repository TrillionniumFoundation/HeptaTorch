"""Actual semantic controls; source-hash rejection does not count."""
import hashlib,json,os
from pathlib import Path
import history_release_effects as M

def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
def constant(var,old,new):
    return ('  '+var+':u64 = const() {"value":'+str(old)+'}\n',
            '  '+var+':u64 = const() {"value":'+str(new)+'}\n')

CASES=[
 ('edge-kind-overlap','history_edge_address',*constant('v30',48,40),'exact kind-dependent edge address and guards'),
 ('dynamic-parent-stride','history_edge_address',*constant('v27',16,8),'exact kind-dependent edge address and guards'),
 ('dynamic-parent-overwrites-count','history_edge_address',*constant('v25',8,0),'exact kind-dependent edge address and guards'),
 ('ordinary-parent-count-three','gradient_parent_count',*constant('v34',2,3),'exact kind-dependent parent-count return and guards'),
 ('parent-read-does-not-match-write','graph_parent_at',*constant('v31',48,40),'parent lookup reads precisely the matching edge destination'),
 ('enabled-reads-kind','graph_edge_enabled',*constant('v43',72,40),'exact kind-dependent enabled lookup and guards'),
 ('release-writes-kind','node_release',*constant('v25',208,40),'non-kind descriptor write'),
 ('queue-marker-writes-kind','retained_gc_enqueue_original',*constant('v113',432,40),'non-kind descriptor write'),
 ('queue-tail-wrong-header','retained_gc_enqueue_original',*constant('v142',3976,40),'exact whole metadata write footprint retained_gc_enqueue_original'),
 ('rebind-counter-writes-kind','history_rebind_captured_edges',*constant('v302',88,40),'non-kind descriptor write'),
 ('inner-index-skips-edge','history_rebind_captured_edges',*constant('v357',1,2),'inner iteration advances exactly one edge and preserves parent count'),
 ('outer-index-does-not-advance','history_rebind_captured_edges',*constant('v367',1,0),'outer skip advances exactly one node and preserves all identities'),
 ('inner-guard-writes-exhausted-edge','history_rebind_captured_edges',
  '  v127:bool = compare.lt(v126,v125)\n','  v127:bool = compare.le(v126,v125)\n',
  'every edge write is guarded by the strict current-parent-count bound'),
 ('hold-drops-storage-family','hold_release',*constant('v35',6,2),'hold operations use family 6 and original handle'),
 ('hold-reads-wrong-storage-word','hold_release',*constant('v21',16,24),'hold reads storage handle from its exact row+16'),
 ('narrow-reference-arithmetic','node_release',
  '  v27:u64 = const() {"value":1}\n','  v27:u32 = const() {"value":1}\n',
  'only explicitly validated 64-bit arithmetic/bitwise operands and result'),
 ('unreachable-unchecked-effect','node_release','end\n',
  'block b999(v900:mutbuf)\n  v901:u64 = const() {"value":40}\n  v902:u64 = const() {"value":63320}\n  v903:u64 = call(v900,v901,v902) {"function":"putw"}\n  ret(v903)\nend\n',
  'every whole-source block covered by complete finite paths'),
 ('unregistered-release-effect','node_release',
  '  v30:u64 = call(v19,v20) {"function":"gradient_gc_enqueue"}\n',
  '  v30:u64 = call(v19,v20) {"function":"hold_release"}\n',
  'no unclassified memory operation or callee in node_release'),
]

def check(definitions,resolutions,exports,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False);rows=[]
    for index,(label,name,old,new,expected)in enumerate(CASES):
        case=out/('%02d-'%index+label);key=exports[name];original=definitions[key]
        old=old.encode();new=new.encode();assert original.count(old)==1
        mutated=original.replace(old,new);assert mutated!=original
        save(case/'original.hepta',original);save(case/'mutated.hepta',mutated)
        changed=dict(definitions);changed[key]=mutated;resolved=dict(resolutions)
        if label=='unregistered-release-effect':resolved[(key,'hold_release')]=exports['hold_release']
        reason=None
        try:M.effects(changed,resolved,exports,include_closures=False)
        except ValueError as e:reason=str(e)
        assert reason is not None and expected in reason,(label,reason,expected)
        row=dict(label=label,function=name,original=pin(original),mutated=pin(mutated),
            expected_rejection=expected,observed_rejection=reason,semantic_mutation_rejected=True,
            source_identity_gate_intentionally_not_used=True,
            extra_resolved_call='hold_release'if label=='unregistered-release-effect'else None)
        save(case/'report.json',enc(row));rows.append(row)
    report=dict(status='PASS_ALL_HISTORY_RELEASE_SEMANTIC_CONTROLS',controls=len(rows),complete_rows=rows,
        source_hash_failure_used_as_semantic_rejection=False,native_executed=False,
        source33_admitted=False,global_kind_invariant_proved=False)
    save(out/'report.json',enc(report));return report
