import hashlib,json,os
from pathlib import Path
import page_allocation as M
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def constant(v,a,b):return('  '+v+':u64 = const() {"value":'+str(a)+'}\n','  '+v+':u64 = const() {"value":'+str(b)+'}\n')
CASES=[
 ('capacity-writes-unexpected-header','storage_capacity',*constant('v200',48,40),'capacity writes only requested geometry header'),
 ('capacity-returns-zero-error','storage_capacity',*constant('v235',3,0),'capacity failure has positive status three'),
 ('capacity-loop-does-not-grow','storage_capacity',*constant('v157',2,1),'exact guarded doubling backedge'),
 ('page-allocation-too-short','descriptor_page',*constant('v16',172032,171360),'allocate exactly one complete 256-descriptor page'),
 ('page-pointer-table-overlaps-owner-table','descriptor_page',*constant('v2',4096,6144),'page pointer table receives the exact allocation'),
 ('page-owner-table-overlaps-pointer-table','descriptor_page',*constant('v31',6144,4096),'ownership table receives the allocated hold handle'),
 ('page-publishes-on-allocation-error','descriptor_page','  v20:bool = compare.ne(v19,v18)\n','  v20:bool = compare.eq(v19,v18)\n','every exact page success/existing/failure path'),
 ('allocation-reuses-storage-family-for-hold-capacity','alloc',*constant('v11',6,2),'both resource capacity checks precede reservation'),
 ('allocation-fills-with-one','alloc',*constant('v82',0,1),'allocation clears exactly requested byte length'),
 ('allocation-returns-unfilled-pointer','alloc','  ret(v81)\n','  ret(v46)\n','successful returned pointer is the full zero-filled allocation'),
 ('allocation-tag-shifted','alloc',*constant('v79',9223372036854775808,9223372036854775824),'tagged pointer is extent-plus-one result minus one'),
 ('allocation-records-offset-in-wrong-word','alloc',*constant('v55',16,8),'exact offset, logical bytes, capacity, reference, hold and handle records'),
 ('descriptor-stride-too-small','dptr',*constant('v10',672,664),'exact dptr page and in-page offset formula'),
 ('tag-address-mask-loses-a-bit','object_address',*constant('v13',9223372036854775807,9223372036854775806),'exact physical resolution of tagged and untagged addresses'),
 ('sticky-error-guard-reversed','terror','  v4:bool = compare.eq(v3,v2)\n','  v4:bool = compare.ne(v3,v2)\n','sticky nonzero error or exact first status'),
 ('caller-admits-node-65536','history_snapshot','  v32:bool = compare.ge(v30,v31)\n','  v32:bool = compare.gt(v30,v31)\n','strict node<65536 guard false-edge dominates every page invocation'),
 ('caller-reads-wrong-next-node-header','history_snapshot',*constant('v29',8,16),'page node reads exact owner next-node header'),
 ('unreachable-page-write-unclassified','descriptor_page','end\n','block b999(v900:mutbuf)\n  v901:u64 = const() {"value":40}\n  v902:u64 = const() {"value":63320}\n  v903:u64 = call(v900,v901,v902) {"function":"putw"}\n  ret(v903)\nend\n','all complete function blocks covered')
]
def check(defs,res,exports,calls,out):
 out=Path(out);out.mkdir(parents=True,exist_ok=False);rows=[]
 for k,(label,name,old,new,expected)in enumerate(CASES):
  key=exports[name];original=defs[key];old=old.encode();new=new.encode();assert original.count(old)==1
  mutated=original.replace(old,new);changed=dict(defs);changed[key]=mutated;case=out/('%02d-'%k+label)
  save(case/'original.hepta',original);save(case/'mutated.hepta',mutated);reason=None
  resolved=dict(res)
  if label=='unreachable-page-write-unclassified':resolved[(key,'putw')]=exports['putw']
  try:M.effects(changed,resolved,exports,calls,include_callers=name=='history_snapshot')
  except ValueError as e:reason=str(e)
  assert reason is not None and expected in reason,(label,reason,expected)
  row=dict(case=label,function=name,original=pin(original),mutated=pin(mutated),expected_rejection=expected,observed_rejection=reason,source_hash_gate_used=False,native_executed=False)
  save(case/'report.json',enc(row));rows.append(row)
 report=dict(status='PASS_ALL_PAGE_ALLOCATION_SEMANTIC_CONTROLS',controls=len(rows),complete_results=rows,source_hash_rejection_not_used=True,source33_admitted=False)
 save(out/'report.json',enc(report));return report

