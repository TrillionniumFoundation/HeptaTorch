"""Complete three release-caller prefix proof on the original rank0..4 domain."""
import hashlib,json,re
HEADER=b"hia-asm.v1 hepta.hia.program.v8 root_alpha_f64_draft_r39_v1\n"
NORMALIZED={"bytes":14044012,"sha256":"4a52f1e73c4b98a8e8e6c42a17ba76f18ee7058250c2d52f02b96d0640da5ee1"}
PINS={"tad218_previous_tensor_row_release":{"actual":{"bytes":2961,"sha256":"e6bde420aafde7730ec85d5d441897f796423caf3e1b7f8641b4adf40bb2114a"},"old":{"bytes":2238,"sha256":"eb9520a886181045c63d392330da6dfb459d3f4b33b9f50a4dd3d64d462047e2"}},"tb221_previous_tensor_row_release":{"actual":{"bytes":2960,"sha256":"2dfe8b1dccd5a199498a02c9c22349fae63d15384ffa0bc224a9c2160ab930ec"},"old":{"bytes":2237,"sha256":"71e541ab850daee79bb03d1d70ec782e88ce1f00cdf8674aec43f083b3f89425"}},"ua2019_tensor_row_release":{"actual":{"bytes":2952,"sha256":"672ac2685ad67ee3b50c2d57fd709bda5381602e35f88238f510d14b6539c777"},"old":{"bytes":2229,"sha256":"77b48aee39718ee04431307b589105e49d6cbba86e225e1752c9c49bff06086d"}}}

OLD=b'  nf_created:bool = compare.eq(nf_flags,nf_nine)\n'
NEW=b'''  nf_created_nograd:bool = compare.eq(nf_flags,nf_nine)
  r41_one:u64 = const() {"value":1}
  r41_tracked_flags:bool = compare.eq(nf_flags,r41_one)
  r41_op_offset:u64 = const() {"value":40}
  r41_op_at:u64 = int.add.wrap(nf_pointer,r41_op_offset)
  r41_op:u64 = call(nfs,r41_op_at) {"function":"getw"}
  r41_view_tag:u64 = const() {"value":44}
  r41_view:bool = compare.eq(r41_op,r41_view_tag)
  r41_req_offset:u64 = const() {"value":32}
  r41_req_at:u64 = int.add.wrap(nf_pointer,r41_req_offset)
  r41_req:u64 = call(nfs,r41_req_at) {"function":"getw"}
  r41_tracked:bool = compare.eq(r41_req,r41_one)
  r41_pair:bool = bool.and(r41_tracked_flags,r41_view)
  r41_selected:bool = bool.and(r41_pair,r41_tracked)
  nf_created:bool = bool.or(nf_created_nograd,r41_selected)
'''
def need(x,m):
 if not x:raise ValueError("original35 release-caller prefix: "+m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def cut(raw):
 marker=b"block b0(";need(raw.count(marker)==1,"one complete original b0")
 start=raw.index(marker);end=raw.index(b"\nblock ",start)+1;region=raw[start:end]
 header=region.splitlines(True)[0]
 params=re.fullmatch(rb"block b0\(([^\n]*)\)\n",header)[1]
 args=b",".join(x.split(b":")[0]for x in params.split(b","))
 replacement=header+b'  r46_continuation:u64 = call('+args+b') {"function":"r46_original_release_continuation"}\n  ret(r46_continuation)\n'
 out=raw[:start]+replacement+raw[end:]
 need(out.replace(replacement,region,1)==raw,"whole cutpoint inverse")
 return out,{"actual":pin(raw),"projection":pin(out),"whole_actual_region":region.decode(),
             "projection_region":replacement.decode(),"whole_inverse_exact":True}
def project(actual,G,P):
 need(len(actual)==4171 and pin(HEADER+b"".join(actual.values()))==NORMALIZED,"complete actual getw-normalized source")
 callers=sorted(n for n,b in actual.items()if b'"function":"to_view_base_release"'in b)
 need(callers==sorted(PINS),"all actual release callers, none excluded")
 outputs={};proofs={}
 for name,pins in PINS.items():
  raw=actual[name];need(pin(raw)==pins["actual"]and raw.count(NEW)==1,"whole current release caller")
  old=raw.replace(NEW,OLD,1)
  need(pin(old)==pins["old"]and old.count(OLD)==1 and old.replace(OLD,NEW,1)==raw,
       "whole independently bound f846 caller and exact actual inverse")
  current_cut,current_receipt=cut(raw);old_cut,old_receipt=cut(old);records=[]
  state=G.Symbol("original-state");node=G.Symbol("original-view-node",minimum=1,maximum=65535)
  descriptor=G.Symbol("complete-original-view-descriptor",minimum=1,maximum=G.U64_MAX-672)
  result=G.Symbol("arbitrary-original-continuation-result")
  for null in(False,True):
   original_node=0 if null else node
   def vm_for(body):
    continuations=[];reads=[]
    def ptr(args):
     need(not null and args==(state,original_node),"the same complete nonnull original node")
     return descriptor
    def getw(args):
     need(args[0]==state and isinstance(args[1],G.Symbol)and args[1].name==descriptor.name,
          "same complete descriptor field origins")
     field=args[1].offset
     need(field in(0,576,664,40,32),"only complete rank/dtype/flag/op/requires fields")
     value=G.Symbol("original-rank",maximum=4)if field==0 else G.Symbol("arbitrary-original-word-"+str(field))
     reads.append((field,value));return value
    def frontier(args):
     need(args==(state,original_node,0),"exact original continuation tuple with zero third argument")
     continuations.append(args);return result
    vm=G.GuardVM({name:body},readers={"dptr":ptr,"getw":getw},
                 delegates={"r46_original_release_continuation":frontier},max_steps=4096)
    vm.continuations=continuations;vm.reads=reads;return vm
   def check(value,vm):
    previous=vm_for(old_cut);expected=previous.run(name,(state,original_node))
    need(value==expected==result and vm.continuations==previous.continuations==[(state,original_node,0)],
         "every arbitrary old continuation outcome and all arguments unchanged")
    def added(call):
     return(call["function"]=="getw"and isinstance(call["arguments"][1],G.Symbol)
            and call["arguments"][1].name==descriptor.name and call["arguments"][1].offset in(32,40))
    need([call for call in vm.calls if not added(call)]==previous.calls,
         "all original calls in order, with only two added pure descriptor reads")
    need([x for x in vm.reads if x[0]not in(32,40)]==previous.reads,
         "every original field value and order unchanged")
    need([x[0]for x in vm.reads if x[0]in(32,40)]==([]if null else[40,32]),
         "exact added read set for null/non-null cases")
    need(not any(label=="ng_root"for fn,label in vm.path),"extended base lookup unreachable for every rank0..4")
    return {"historical":previous.evidence(),"same_opaque_result":True,"same_continuation":True,
            "extra_read_fields":[]if null else[40,32],"state_writes_added":0}
   proof=P.complete(G,lambda:vm_for(current_cut),name,(state,original_node),check,
                    maximum_leaves=64,maximum_attempts=255)
   records.append({"node_is_null":null,"complete_partition":proof})
  outputs[name]=old
  proofs[name]={"whole_actual":pin(raw),"whole_historical":pin(old),
    "before":OLD.decode(),"after":NEW.decode(),"whole_inverse_exact":True,
    "current_cutpoint":current_receipt,"historical_cutpoint":old_receipt,"partitions":records}
 return outputs,{"schema":"heptatorch.original35.actual18c.release-prefix-domain.v1",
   "all_actual_release_callers":callers,"proofs":proofs,"rank_bounds":[0,4],
   "dtype_flags_op_requires":"all opaque unsigned64 values, no zero-field assumptions",
   "null_and_all_nonnull_original_nodes":True,"extra_fields_within_original_descriptor":[32,40],
   "ViewInfo_fields_assumed_zero":False,"all_original_continuation_bytes_unchanged":True,
   "guard_max_steps":4096,"guard_max_depth":128,"partition_maximum_leaves":64,
   "partition_maximum_attempts":255,"discarded_branches":0,"unfinished_branches":0,
   "source_projection_only":True,"native_source_modified":False,
   "native_execution_performed":False,"numerical_qualification_transferred":False,
   "original35_numeric_owner_journal_and_negative_controls_still_required":True}
