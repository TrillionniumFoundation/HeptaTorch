"""Three actual18c helper proofs on the unchanged original35 domain.

Source-proof projection only; the native image is unchanged. All original27
roots, six ViewInfo roots, leaf31 closure, budgets and numerical/journal
predicates remain mandatory.
"""
import hashlib,itertools,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
HEADER=b"hia-asm.v1 hepta.hia.program.v8 root_alpha_f64_draft_r39_v1\n"
NORMALIZED={"bytes":14044012,"sha256":"4a52f1e73c4b98a8e8e6c42a17ba76f18ee7058250c2d52f02b96d0640da5ee1"}
PINS={
"retainedlayout_leaf_valid":{"old":{"bytes":1207,"sha256":"6e2bf64ebc8c67c0bea2e412e51c24c6e96aad895a06b47c217c178dff861ecf"},"current":{"bytes":1713,"sha256":"37ca520dfe753a0e66ea601da6a4b3bb3f1b1c49a17a455ef5e15ad4840420ed"}},
"tmv_previous_views_base_private":{"old":{"bytes":3124,"sha256":"d33eb1ec207fda405e9e646333c576571a6f6a09625b0cd5d80fc5233a0a3f4c"},"current":{"bytes":3301,"sha256":"45481052ab0043bab3ba9089206c84f132f05fd70f52477d433dfdcaabca3351"}},
"scanad3845_basic":{"old":{"bytes":20681,"sha256":"2fccbfc349fb565ddffc09637e34c67323164fdac3860bcc84e88a5a0e87eeaa"},"current":{"bytes":21586,"sha256":"36bdb693b627cb503ba71f4c7896c39a7990228b1780e3e335201f291cf4c39c"}}}
READERS={
"tensor_dtype":{"bytes":269,"sha256":"357e064da75d4c12f9d75e51647b993a8465a50f8aa2640cd805536a227ecc18"},
"dptr":{"bytes":475,"sha256":"627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038"},
"getw":{"bytes":809,"sha256":"ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a"},
"object_address":{"bytes":607,"sha256":"84dcf6bf58740d7859664891ed463c1024a46c75d13c1364d372eef319afd549"},
"so_data_base":{"bytes":227,"sha256":"e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5"},
"so_uget":{"bytes":827,"sha256":"41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf"}}
CALL=re.compile(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"')
SCAN_OLD=b"  ngb_rv_f64_created:bool = bool.and(ngb_rv_f64,ngb_rv_created)\n"
SCAN_NEW=b'''  r41_rv_rank:u64 = call(rv_s,rv_pointer) {"function":"getw"}
  r41_rv_rank_min:bool = compare.gt(r41_rv_rank,ngb_rv_four)
  r41_rv_rank_maximum:u64 = const() {"value":64}
  r41_rv_rank_max:bool = compare.le(r41_rv_rank,r41_rv_rank_maximum)
  r41_rv_rank_ok:bool = bool.and(r41_rv_rank_min,r41_rv_rank_max)
  r41_rv_op_offset:u64 = const() {"value":40}
  r41_rv_op_at:u64 = int.add.wrap(rv_pointer,r41_rv_op_offset)
  r41_rv_op:u64 = call(rv_s,r41_rv_op_at) {"function":"getw"}
  r41_rv_pending:bool = compare.eq(r41_rv_op,rv_zero)
  r41_rv_as_strided:u64 = const() {"value":44}
  r41_rv_recorded:bool = compare.eq(r41_rv_op,r41_rv_as_strided)
  r41_rv_op_ok:bool = bool.or(r41_rv_pending,r41_rv_recorded)
  r41_rv_tracked_rank:bool = bool.and(r41_rv_rank_ok,rv_flags_one)
  r41_rv_tracked:bool = bool.and(r41_rv_tracked_rank,r41_rv_op_ok)
  r41_rv_admitted:bool = bool.or(ngb_rv_created,r41_rv_tracked)
  ngb_rv_f64_created:bool = bool.and(ngb_rv_f64,r41_rv_admitted)
'''
def need(value,message):
 if not value:raise ValueError("original35 three-helper domain: "+message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def calls(raw):return {m[1].decode()for m in CALL.finditer(raw)}
def symbols(G):
 return (G.Symbol("original-state"),G.Symbol("original-node",maximum=65535),
         G.Symbol("original-incarnation"),
         G.Symbol("complete-original-descriptor",minimum=1,maximum=G.U64_MAX-672))
def body_inverse(name,current,old,changes):
 rebuilt=old
 for before,after in reversed(changes):
  need(rebuilt.count(before)==1,"one inverse input "+name)
  rebuilt=rebuilt.replace(before,after,1)
 need(rebuilt==current,"entire actual body reconstructed "+name)
 return {"actual":pin(current),"historical":pin(old),"edits":[
  {"old":a.decode(),"actual":b.decode()}for a,b in changes],"whole_actual_inverse_exact":True}

def retained(actual,old,G,P):
 name="retainedlayout_leaf_valid";current=actual[name]
 marker=b"block start(start_s:mutbuf,start_node:u64)\n"
 old_head=old[:old.index(marker)];new_head=current[:current.index(marker)]
 need(current.count(marker)==old.count(marker)==1 and current[current.index(marker):]==old[old.index(marker):],
      "complete original retained continuation unchanged")
 expected=b'''fn retainedlayout_leaf_valid(r41_s:mutbuf,r41_node:u64) -> (u64) effects(read,write,trap) entry(r41_entry)
block r41_entry(r41_s:mutbuf,r41_node:u64)
  r41_dtype:u64 = call(r41_s,r41_node) {"function":"tensor_dtype"}
  r41_four:u64 = const() {"value":4}
  r41_double:bool = compare.eq(r41_dtype,r41_four)
  branch r41_double r41_f64(r41_s,r41_node) start(r41_s,r41_node)
block r41_f64(r41_fs:mutbuf,r41_fn:u64)
  r41_valid:u64 = call(r41_fs,r41_fn) {"function":"scanad3845_leaf_strict"}
  r41_one:u64 = const() {"value":1}
  r41_ok:bool = compare.eq(r41_valid,r41_one)
  branch r41_ok binding(r41_fs,r41_fn) no()
'''
 need(new_head==expected,"complete new dtype prefix, no hidden statements")
 inverse=body_inverse(name,current,old,[(old_head,new_head)])
 state,node,inc,descriptor=symbols(G);before=dict(actual);before[name]=old
 def vm_for(bodies):
  reads=[]
  def pointer(args):
   need(args==(state,node),"same original complete node")
   return descriptor
  def getw(args):
   need(args[0]==state and isinstance(args[1],G.Symbol)and args[1].name==descriptor.name,
        "only complete original descriptor reads")
   offset=args[1].offset
   need(offset in(576,8),"only dtype or original element count")
   value=0 if offset==576 else G.Symbol("original-element-count")
   reads.append((offset,value));return value
  def helper(helper_name):
   def call(args):
    need(args==(state,node),"all unchanged continuation helper arguments")
    return G.Symbol("same-original-return-"+helper_name)
   return call
  vm=G.GuardVM(bodies,readers={"getw":getw,"dptr":pointer},
      inline={"tensor_dtype"},delegates={n:helper(n)for n in
      ("strided60015_leaf_structure","retainedlayout_binding_valid","rankn_as_strided_vjp_nonoverlap")},
      max_steps=4096)
  vm.source_reads=reads;return vm
 def check(value,vm):
  previous=vm_for(before);expected_value=previous.run(name,(state,node))
  need(value==expected_value,"all original continuation outcomes are identical")
  prefix=[{"function":"tensor_dtype","arguments":(state,node)},
          {"function":"dptr","arguments":(state,node)},
          {"function":"getw","arguments":(state,G.add(descriptor,576))}]
  need(vm.calls[:3]==prefix and vm.calls[3:]==previous.calls,
       "one read-only dtype prefix followed by exactly the old calls in order")
  need(vm.source_reads[:1]==[(576,0)]and vm.source_reads[1:]==previous.source_reads,
       "only added read is the original F32 dtype word")
  need(not any(block=="r41_f64"for fn,block in vm.path),"F64 branch unreachable on original dtype0")
  return {"historical":previous.evidence(),"same_return":True,"same_original_calls":True,
          "added_reads":[576],"added_state_writes":0}
 proof=P.complete(G,lambda:vm_for(actual),name,(state,node),check,
                  maximum_leaves=64,maximum_attempts=255)
 return {"whole_body_inverse":inverse,"dtype":0,"rank_restriction_used":False,
         "original_helper_returns":"all opaque u64 values, no guessed numeric results",
         "complete_partition":proof,"all_original_ViewInfo_fields_unrestricted":True}

def tmv(actual,old,G,P):
 name="tmv_previous_views_base_private";current=actual[name]
 _,entry,new_blocks=G.parse(current);_,old_entry,old_blocks=G.parse(old)
 need(entry==old_entry=="start"and set(new_blocks)==set(old_blocks),
      "same complete private-view control-flow blocks")
 unchanged=("start","rank_check","old","bad")
 for block in unchanged:need(new_blocks[block]==old_blocks[block],"whole reachable old block "+block)
 need(new_blocks["rank_check"][1]==[
 '  rank:u64 = call(rc_s,rc_pointer) {"function":"getw"}\n',
 '  four:u64 = const() {"value":4}\n',
 '  inline:bool = compare.le(rank,four)\n',
 '  branch inline old(rc_s,rc_node,rc_inc) extended(rc_s,rc_node,rc_pointer)\n'],
 "complete original rank gate")
 a=old.index(b"block extended(");z=old.index(b"block good(")
 ca=current.index(b"block extended(");cz=current.index(b"block good(")
 need(old[:a]==current[:ca]and old[z:]==current[cz:],"all bytes outside unreachable extended region")
 inverse=body_inverse(name,current,old,[(old[a:z],current[ca:cz])])
 state,node,inc,descriptor=symbols(G);before=dict(actual);before[name]=old;parts=[]
 for present in(False,True):
  previous_pointer=descriptor if present else 0
  def vm_for(bodies):
   def previous(args):
    need(args==(state,node,inc),"entire old private arguments preserved")
    return previous_pointer
   def old_private(args):
    need(args==(state,node,inc),"unchanged continuation arguments")
    return G.Symbol("whole-original-private-return")
   def getw(args):
    need(args==(state,descriptor),"only original rank word read")
    return G.Symbol("original-rank",maximum=4)
   return G.GuardVM(bodies,readers={"getw":getw},
       delegates={"rankn_previous_private_tensor":previous,"private_tensor":old_private},max_steps=4096)
  def check(value,vm):
   previous=vm_for(before);expected=previous.run(name,(state,node,inc))
   need(value==expected and vm.calls==previous.calls,"complete original result and calls equal")
   need({b for f,b in vm.path}<=set(unchanged),"every extended branch remains unreachable")
   return {"historical":previous.evidence(),"same_return_and_calls":True,
           "unreachable_changed_blocks":["extended","root_fields","counts"]}
  proof=P.complete(G,lambda:vm_for(actual),name,(state,node,inc),check,
                   maximum_leaves=64,maximum_attempts=255)
  parts.append({"prior_result_nonzero":present,"complete_partition":proof})
 return {"whole_body_inverse":inverse,"rank_bounds":[0,4],"dtype_restriction_used":False,
         "opaque_pointer_and_return_domain":True,"partitions":parts,
         "no_ViewInfo_field_assumed_zero":True,"no_new_reads_or_writes_on_original_paths":True}

def scan_body(fragment):
 params="rv_s:mutbuf,rv_pointer:u64,rv_zero:u64,ngb_rv_four:u64,ngb_rv_f64:bool,ngb_rv_created:bool,rv_flags_one:bool"
 return ("fn r46_scan_fragment("+params+") -> (bool) effects(read,write,trap) entry(start)\nblock start("+params+")\n").encode()+fragment+b"  ret(ngb_rv_f64_created)\nend\n"

def scan(actual,old,G,P):
 name="scanad3845_basic";current=actual[name]
 need(current.count(SCAN_NEW)==old.count(SCAN_OLD)==1 and current.replace(SCAN_NEW,SCAN_OLD,1)==old,
      "the complete scanner differs by exactly one fully specified straight-line block")
 inverse=body_inverse(name,current,old,[(SCAN_OLD,SCAN_NEW)])
 _,entry,blocks=G.parse(current);_,old_entry,old_blocks=G.parse(old)
 need(entry==old_entry and set(blocks)==set(old_blocks),"whole scanner block census identical")
 for n,(params,lines)in blocks.items():
  need(params==old_blocks[n][0]and lines[-1]==old_blocks[n][1][-1],
       "all scanner parameters and complete branch/return terminators unchanged")
 need(calls(current)==calls(old),"entire read-only transitive call graph has no new target")
 stripped=current.replace(SCAN_NEW,b"",1);locals_added=set()
 for line in SCAN_NEW.decode().splitlines(True):
  match=G.ASSIGN.fullmatch(line);need(match is not None,"every added scanner instruction parsed")
  operation=match[3];extra=json.loads(match[5])if match[5]else{}
  need(operation in("call","const","compare.gt","compare.le","compare.eq","bool.and","bool.or","int.add.wrap"),
       "added scanner instructions are pure reads and unsigned boolean operations")
  if operation=="call":need(extra=={"function":"getw"},"only pinned read-only getw added")
  if match[1]!="ngb_rv_f64_created":locals_added.add(match[1])
 for name_local in locals_added:
  need(re.search(rb"\b"+name_local.encode()+rb"\b",stripped)is None,
       "new temporary has no uses outside the exact straight-line fragment")
 state,node,inc,descriptor=symbols(G);new_body=scan_body(SCAN_NEW);old_body=scan_body(SCAN_OLD);records=[]
 for f64,created,flags_one in itertools.product((False,True),repeat=3):
  args=(state,descriptor,0,4,f64,created,flags_one)
  def getw(read_args):
   need(read_args[0]==state and isinstance(read_args[1],G.Symbol)and read_args[1].name==descriptor.name,
        "same complete scanner descriptor")
   offset=read_args[1].offset
   need(offset in(0,40),"exactly new rank and op field reads")
   return G.Symbol("original-rank",maximum=4)if offset==0 else G.Symbol("arbitrary-original-op")
  def new_vm():return G.GuardVM({"r46_scan_fragment":new_body},readers={"getw":getw},max_steps=4096)
  def check(value,vm):
   previous=G.GuardVM({"r46_scan_fragment":old_body},max_steps=4096)
   expected=previous.run("r46_scan_fragment",args)
   need(value==expected==(f64 and created),"all externally used booleans exactly equal")
   need(vm.calls==[{"function":"getw","arguments":(state,descriptor)},
                  {"function":"getw","arguments":(state,G.add(descriptor,40))}],
        "exactly two bounded read-only extra fields; no calls or writes hidden")
   return {"historical":previous.evidence(),"same_boolean":True,"added_reads":[0,40],
           "only_exported_value":"ngb_rv_f64_created","added_state_writes":0}
  proof=P.complete(G,new_vm,"r46_scan_fragment",args,check,
                   maximum_leaves=64,maximum_attempts=255)
  records.append({"f64":f64,"created":created,"flags_one":flags_one,"complete_partition":proof})
 return {"whole_body_inverse":inverse,"rank_bounds":[0,4],"dtype_and_flags":"all boolean discriminator combinations",
         "op":"all u64 values with every undecided comparison branch retained",
         "blocks_and_terminators_unchanged":True,"new_loop_or_recursive_call":False,
         "original_root_scan_loop_bounds_unchanged":True,"complete_call_target_set_unchanged":True,
         "all_new_temporaries_local":sorted(locals_added),"partitions":records}

def project(actual,G,P):
 need(type(actual)is dict and len(actual)==4171 and pin(HEADER+b"".join(actual.values()))==NORMALIZED,
      "entire exact4171 getw-normalized18c source and definition order")
 originals={}
 for n,pins in PINS.items():
  need(pin(actual[n])==pins["current"],"whole current helper "+n)
  raw=(HERE/"original"/(n+".hepta")).read_bytes()
  need(pin(raw)==pins["old"],"whole original helper "+n);originals[n]=raw
 for n,p in READERS.items():need(pin(actual[n])==p,"whole newly read helper closure "+n)
 closure=set();pending=["tensor_dtype","getw"]
 while pending:
  n=pending.pop()
  if n in closure:continue
  need(n in READERS,"new reads have closed original helper dependency "+n)
  closure.add(n);pending.extend(calls(actual[n]))
 need(closure==set(READERS),"all and only six pinned additional-reader functions")
 proofs={"retainedlayout_leaf_valid":retained(actual,originals["retainedlayout_leaf_valid"],G,P),
         "tmv_previous_views_base_private":tmv(actual,originals["tmv_previous_views_base_private"],G,P),
         "scanad3845_basic":scan(actual,originals["scanad3845_basic"],G,P)}
 projected=dict(actual);projected.update(originals)
 need(list(projected)==list(actual)and all(projected[n]==actual[n]for n in actual if n not in PINS),
      "all other4168 complete bodies and definition order unchanged")
 for n,raw in originals.items():need((HERE/"original"/(n+".hepta")).read_bytes()==raw,"final complete original read "+n)
 return projected,{"schema":"heptatorch.original35.actual18c.three-helper-domain.v1",
  "actual_normalized_source":NORMALIZED,"projection_source":pin(HEADER+b"".join(projected.values())),
  "actual_function_count":4171,"changed_source_proof_helpers":list(PINS),"other_whole_bodies_unchanged":4168,
  "reader_dependency_closure":READERS,"proofs":proofs,
  "domain":{"dtype":0,"rank_minimum":0,"rank_maximum":4,"descriptor_bytes":672,
            "ViewInfo_markers":[0,1,3],"ViewInfo_fields_assumed_zero":False},
  "all_undecided_branches_explored":True,"discarded_branches":0,"unfinished_branches":0,
  "guard_max_steps":4096,"guard_max_depth":128,"partition_maximum_leaves":64,"partition_maximum_attempts":255,
  "original_27_roots_unchanged":True,"original_six_ViewInfo_roots_unchanged":True,
  "source_projection_only":True,"native_source_modified":False,"native_execution_performed":False,
  "numeric_predicates_changed":False,"numerical_qualification_transferred":False,
  "original35_full_numeric_owner_and_journal_gate_still_required":True,
  "full_pytorch_rewrite_complete":False}
