"""R3 typed-descriptor proof for the complete actual18c source map.

The original F32 allocation budget, ten budget roots and six negative controls
remain required. This adapter preserves all 4171 actual functions and derives
only the original verifier's obsolete inventory-count guard. It does not run
tensor kernels or transfer native resource qualification.
"""
import hashlib,re,types
HEADER=b"hia-asm.v1 hepta.hia.program.v8 root_alpha_f64_draft_r39_v1\n"
NORMALIZED={"bytes":14044012,"sha256":"4a52f1e73c4b98a8e8e6c42a17ba76f18ee7058250c2d52f02b96d0640da5ee1"}
CURRENT={"bytes":2319,"sha256":"09f16580c71e008f21e382b13ea160fb9f3693388f35eac0b1b5f5f30c639638"}
HISTORICAL={"bytes":2049,"sha256":"95efe6a0948606c84fb22b5a4da6a30b029715b48d79ae46ed18dadf06e65807"}
ORIGINAL_DOMAIN={"bytes":17970,"sha256":"e47b3d345fdc78ec9a4be5da2f58bbab6771fab6a555b668302c576286e3afb2"}
OLD=b'  v8:bool = bool.and(v5,v7)\n'
NEW=b'''  ca_seven:u64 = const() {"value":7}
  ca_eight:u64 = const() {"value":8}
  ca_c64:bool = compare.eq(start_dtype,ca_seven)
  ca_c128:bool = compare.eq(start_dtype,ca_eight)
  ca_complex:bool = bool.or(ca_c64,ca_c128)
  ca_admitted:bool = bool.or(v5,ca_complex)
  v8:bool = bool.and(ca_admitted,v7)
'''
OLD_CENSUS=b' need(len(parsed)==lock["source"]["functions"],"complete 3950-function actual inventory")\n'
NEW_CENSUS=b' need(len(parsed)==4171,"complete 4171-function actual inventory bound by the outer actual-source proof")\n'
DELEGATE="unifiedhalf2876_previous_typed_descriptor"
def need(v,m):
 if not v:raise ValueError("R3 actual18c descriptor domain: "+m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def exact_replace(raw,before,after):
 need(raw.count(before)==1,"one entire delta anchor")
 result=raw.replace(before,after,1)
 need(result.count(after)==1 and result.replace(after,before,1)==raw,"complete byte-for-byte inverse")
 return result
def complete(actual):
 need(type(actual) is dict and len(actual)==4171,"all actual functions, without filtering")
 need(all(type(n) is str and type(b) is bytes and b.startswith(("fn "+n+"(").encode()) and b.endswith(b"end\n")for n,b in actual.items()),"entire named function bodies")
 raw=HEADER+b"".join(actual.values())
 need(pin(raw)==NORMALIZED,"entire ordered actual getw-normalized source")
 return raw
def equivalent(current,old,G):
 evidence=[];intervals=((0,0),(1,1),(2,G.U64_MAX))
 next_word=0
 for lo,hi in intervals:
  need(lo==next_word and lo<=hi,"contiguous unsigned requires partition");next_word=hi+1
 need(next_word==G.U64_MAX+1,"the entire unsigned requires domain")
 s=G.Symbol("arbitrary-original-state")
 rank=G.Symbol("arbitrary-rank");shape=G.Symbol("arbitrary-shape");own=G.Symbol("arbitrary-own")
 for lo,hi in intervals:
  requires=lo if lo==hi else G.Symbol("arbitrary-requires",minimum=lo,maximum=hi)
  args=(s,rank,shape,requires,own,0)
  returned=G.Symbol("arbitrary-allocation-result")
  rows=[]
  for label,body in (("actual",current),("historical",old)):
   effects=[]
   def allocate(a):
    need(a==args,"all six original allocation arguments and dtype unchanged")
    effects.append({"function":DELEGATE,"arguments":a,"return":returned})
    return returned
   vm=G.GuardVM({"typed_descriptor":body},delegates={DELEGATE:allocate})
   result=vm.run("typed_descriptor",args)
   need(vm.max_steps==4096 and vm.depth==0,"original evaluator budget")
   need(result==returned and len(effects)==1,"exact arbitrary original allocation return")
   need(vm.path==[("typed_descriptor","start"),("typed_descriptor","legacy")],"the complete original selected path")
   need(vm.calls==[{"function":DELEGATE,"arguments":args}],"one opaque effectful delegate, with no other reads or writes")
   rows.append((result,effects,vm.evidence()))
  need(rows[0][:2]==rows[1][:2],"same ordered effects, arguments and arbitrary returned word")
  evidence.append({"requires_interval":[lo,hi],"actual":rows[0][2],"historical":rows[1][2],"same_arbitrary_delegate_effects":True})
 return evidence
def project(actual,G,old):
 raw=complete(actual);current=actual["typed_descriptor"]
 need(pin(current)==CURRENT and pin(old)==HISTORICAL,"both entire descriptor functions")
 reconstructed=exact_replace(current,NEW,OLD)
 need(reconstructed==old and exact_replace(old,OLD,NEW)==current,"entire historical/current descriptor inverse")
 current_parse=G.parse(current);old_parse=G.parse(old)
 need(current_parse[:2]==old_parse[:2] and tuple(current_parse[2])==tuple(old_parse[2]),"all declared blocks and entry retained")
 for name in old_parse[2]:
  need(current_parse[2][name][0]==old_parse[2][name][0],"all block parameters retained")
  if name!="start":need(current_parse[2][name]==old_parse[2][name],"every complete continuation retained")
 evidence=equivalent(current,old,G)
 projected=dict(actual);projected["typed_descriptor"]=old
 need(tuple(projected)==tuple(actual) and len(projected)==4171,"same complete actual map order")
 need(all(projected[n]==b for n,b in actual.items()if n!="typed_descriptor"),"all other 4170 entire actual bodies unchanged")
 inverse=dict(projected);inverse["typed_descriptor"]=exact_replace(projected["typed_descriptor"],OLD,NEW)
 need(inverse==actual and HEADER+b"".join(inverse.values())==raw,"entire ordered source inverse")
 return projected,{"schema":"heptatorch.r46.r3-typed-descriptor-original-f32-domain.v1","status":"PASS_SOURCE_DOMAIN_ONLY",
  "actual_functions":4171,"unchanged_actual_bodies":4170,"actual_normalized_source":NORMALIZED,
  "actual_descriptor":CURRENT,"historical_descriptor":HISTORICAL,"dtype_domain":[0],
  "rank_shape_own_domain":"complete unsigned64; no selected-path comparisons or dereferences",
  "requires_partition":[[0,0],[1,1],[2,G.U64_MAX]],
  "allocation_result_domain":"arbitrary unsigned64",
  "allocation_effects":"arbitrary effects of the identical single delegate with identical six arguments",
  "all_blocks_and_continuations_preserved":True,"old_fragment":OLD.decode(),"new_fragment":NEW.decode(),
  "whole_function_and_complete_source_inverse_exact":True,"partitions":evidence,
  "original_guard_steps":4096,"original_guard_depth":128,
  "native_source_modified":False,"native_execution_performed":False,"native_resource7_qualified":False,
  "full_pytorch_rewrite_complete":False}
def derive_original(raw,path):
 need(pin(raw)==ORIGINAL_DOMAIN,"entire original budget verifier")
 derived=exact_replace(raw,OLD_CENSUS,NEW_CENSUS)
 need(exact_replace(derived,NEW_CENSUS,OLD_CENSUS)==raw,"entire original verifier inverse")
 module=types.ModuleType("r46_r3_original_budget_census4171");module.__file__=str(path)
 exec(compile(derived,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module,{"original":pin(raw),"derived":pin(derived),"old_inventory_guard":OLD_CENSUS.decode(),
  "new_inventory_guard":NEW_CENSUS.decode(),"only_one_census_guard_changed":True,
  "complete_original_verifier_inverse_exact":True,"historical_891aff_lock_unchanged":True,
  "original_10_budget_roots_and_112_16_limits_unchanged":True},derived
def outside_domain_counterexamples(current,old,G):
 rows=[]
 for dtype in (7,8):
  args=(G.Symbol("arbitrary-original-state"),G.Symbol("arbitrary-rank"),G.Symbol("arbitrary-shape"),1,1,dtype)
  traces=[]
  for label,body in (("actual",current),("historical",old)):
   effects=[]
   def allocate(a):effects.append(a);return 0
   vm=G.GuardVM({"typed_descriptor":body},delegates={DELEGATE:allocate})
   need(vm.run("typed_descriptor",args)==0,"concrete zero-result effect counterexample")
   traces.append({"label":label,"effects":effects,"evidence":vm.evidence()})
  need(len(traces[0]["effects"])==len(traces[1]["effects"])==1,"one allocation in each counterexample")
  need(traces[0]["effects"][0]==args[:3]+(0,)+args[4:] and traces[1]["effects"][0]==args,
       "non-F32 requires word really differs")
  need(traces[0]["effects"]!=traces[1]["effects"],"cannot widen the F32 proof to Complex")
  rows.append({"dtype":dtype,"widened_domain_rejected":True,"actual":traces[0]["evidence"],"historical":traces[1]["evidence"]})
 return rows
