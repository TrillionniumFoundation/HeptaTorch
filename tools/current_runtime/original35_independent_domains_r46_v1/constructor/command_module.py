"""Move two guarded command hooks in a source-proof body only.

Selected hook continuations are opaque effects with arbitrary returns. Every
unsigned opcode interval and every response branch is checked; all native
source bytes remain untouched and numerical/journal checks remain mandatory.
"""
import hashlib,json,re
HEADER=b"hia-asm.v1 hepta.hia.program.v8 root_alpha_f64_draft_r39_v1\n"
NORMALIZED={"bytes":14044012,"sha256":"4a52f1e73c4b98a8e8e6c42a17ba76f18ee7058250c2d52f02b96d0640da5ee1"}
PINS={
"command":{"bytes":14285,"sha256":"f50e42e595163b08fedc6d0beb2d03d36f3050b837c040c2bfb462a3f15eb736"},
"r43_copy_command_v1":{"bytes":3236,"sha256":"3ffd94f89454b4c2620e1623d840231645ed347bc6354c7561c362aace0d28b1"},
"r41_selfmul_command":{"bytes":5791,"sha256":"26cb87d7e878fffcadddbefd17515c9da805bb7faf1d0f9167f4f62b6e231318"},
"getr":{"bytes":758,"sha256":"7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a"}}
def need(x,m):
 if not x:raise ValueError("command dispatch commutation: "+m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def block(raw,label):
 marker=("block "+label+"(").encode();need(raw.count(marker)==1,"unique complete block "+label)
 at=raw.index(marker);end=raw.find(b"\nblock ",at+1)
 return raw[at:(end+1 if end>=0 else len(raw)-4)]
def cut(raw,label,delegate):
 region=block(raw,label);header=region.splitlines(True)[0]
 params=re.fullmatch(rb"block [A-Za-z_][A-Za-z0-9_]*\(([^\n]*)\)\n",header)[1]
 args=b",".join(x.split(b":")[0]for x in params.split(b",")if x)
 replacement=header+b"  r46_cut_result:u64 = call("+args+b') {"function":"'+delegate.encode()+b'"}\n  ret(r46_cut_result)\n'
 need(raw.count(region)==1,"one complete cutpoint region")
 projected=raw.replace(region,replacement,1)
 need(projected.replace(replacement,region,1)==raw,"whole cutpoint inverse")
 return projected,{"actual_body":pin(raw),"projection_body":pin(projected),"label":label,
                   "entire_actual_region":region.decode(),"projection":replacement.decode(),
                   "whole_inverse_exact":True,"source_projection_only":True}
def transform(raw):
 projected=raw;edits=[]
 def replace(before,after):
  nonlocal projected
  need(projected.count(before)==1,"one exact command edit")
  projected=projected.replace(before,after,1);edits.append((before,after))
 region=block(raw,"f64selection_kind");before=region.splitlines(True)[-1]
 need(before.count(b") r43_copy_dispatch(")==1,"one original first hook edge")
 replace(before,before.replace(b") r43_copy_dispatch(",b") r41_selfmul_previous_command(",1))
 region=block(raw,"saved_failure_dispatch");before=region.splitlines(True)[-1]
 need(before.count(b") r41_selfmul_previous_command(")==1,"one original second hook continuation")
 replace(before,before.replace(b") r41_selfmul_previous_command(",b") r46_original_session_mode(",1))
 before=block(raw,"session_mode_command").splitlines(True)[0]
 args=b",".join(x.split(b":")[0]for x in re.fullmatch(rb"block session_mode_command\(([^\n]*)\)\n",before)[1].split(b","))
 after=before+b"  jump r43_copy_dispatch("+args+b")\n"+before.replace(b"block session_mode_command(",b"block r46_original_session_mode(",1)
 replace(before,after)
 inverse=projected
 for a,b in reversed(edits):
  need(inverse.count(b)==1,"one exact command reverse edit");inverse=inverse.replace(b,a,1)
 need(inverse==raw,"entire original command inverse exact")
 return projected,{"actual":pin(raw),"projection":pin(projected),"edits":[{"before":a.decode(),"after":b.decode()}for a,b in edits],
                   "entire_actual_command_reconstructed":True,"all_hook_and_continuation_instruction_bytes_preserved":True}
def intervals(points,maximum):
 out=[];previous=0
 for p in sorted(points):
  if previous<p:out.append((previous,p-1))
  out.append((p,p));previous=p+1
 if previous<=maximum:out.append((previous,maximum))
 need(out[0][0]==0 and out[-1][1]==maximum and all(out[i][1]+1==out[i+1][0]for i in range(len(out)-1)),
      "disjoint complete unsigned64 opcode partition")
 return out

def project(actual,G,P):
 need(len(actual)==4171 and pin(HEADER+b"".join(actual.values()))==NORMALIZED,"entire getw-normalized actual18c source")
 for n,p in PINS.items():need(pin(actual[n])==p,"whole actual command dependency "+n)
 raw=actual["command"];moved,inverse=transform(raw)
 # Only one original dispatch body is relocated; all callbacks stay unchanged.
 original_cut,original_receipt=cut(raw,"session_mode_command","r46_original_session_effect")
 moved_cut,moved_receipt=cut(moved,"r46_original_session_mode","r46_original_session_effect")
 copy_cut,copy_receipt=cut(actual["r43_copy_command_v1"],"kind","r46_selected_copy_effect")
 mul_cut,mul_receipt=cut(actual["r41_selfmul_command"],"fields","r46_selected_mul_effect")
 # The guard bodies leading to the opaque effect cutpoints remain byte exact.
 copy_start=block(actual["r43_copy_command_v1"],"start")
 mul_start=block(actual["r41_selfmul_command"],"start")
 need(copy_start==b'''block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64)
  ls1:u64 = call(r,rec) {"function":"getr"}
  ls2:u64 = const() {"value":3}
  ls3:bool = compare.eq(ls1,ls2)
  branch ls3 kind(r,o,s,rec,at) absent()
''' and mul_start==b'''block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  two:u64 = const() {"value":2}
  selected:bool = compare.eq(opcode,two)
  branch selected fields(r,o,s,rec,at) no()
''',"the complete two read-only opcode discriminator blocks")
 need(block(actual["r43_copy_command_v1"],"absent")==b'''block absent()
  ls52:u64 = const() {"value":0}
  ret(ls52)
''' and block(actual["r41_selfmul_command"],"no")==b'''block no()
  nzero:u64 = const() {"value":0}
  ret(nzero)
''',"both unselected hooks return literal0 without any calls or writes")
 prefix=raw[:raw.index(b"block session_mode_command(")]
 constants=set(int(x)for x in re.findall(rb'const\(\) \{"value":([0-9]+)\}',prefix+copy_start+mul_start))
 points=constants|set(range(57));ranges=intervals(points,G.U64_MAX)
 # These are arbitrary effect continuations, never read-only input handlers.
 # Every complete actual callback body remains unchanged in the native image.
 callbacks=set(x.decode()for x in re.findall(rb'"function":"([^"]+)"',prefix))
 callbacks-={"getr","r43_copy_command_v1","r41_selfmul_command"}
 callbacks|={"r46_original_session_effect","r46_selected_copy_effect","r46_selected_mul_effect"}
 state=G.Symbol("unchanged-state");request=G.Symbol("immutable-original-request")
 response=G.Symbol("unchanged-response");record=G.Symbol("complete-record-offset",maximum=G.U64_MAX-64)
 at=G.Symbol("original-output-offset");floor=G.Symbol("original-floor")
 args=(request,response,state,record,at,floor);rows=[]
 for low,high in ranges:
  opcode=low if low==high else G.Symbol("all-opcodes-in-interval",minimum=low,maximum=high)
  def make_vm(body):
   effects=[];reads=[]
   def getr(read_args):
    need(read_args==(request,record),"only the immutable first request word is read before effect cutpoints")
    reads.append(read_args);return opcode
   def effect(name):
    def call(call_args):
     effects.append({"function":name,"arguments":call_args})
     return G.Symbol("arbitrary-effect-return-"+name)
    return call
   vm=G.GuardVM({"command":body,"r43_copy_command_v1":copy_cut,"r41_selfmul_command":mul_cut},
       inline={"r43_copy_command_v1","r41_selfmul_command"},
       readers={"getr":getr},delegates={n:effect(n)for n in callbacks},max_steps=4096)
   vm.observable_effects=effects;vm.immutable_reads=reads;return vm
  def check(value,vm):
   other=make_vm(moved_cut);other_value=other.run("command",args)
   need(value==other_value and vm.observable_effects==other.observable_effects,
        "same complete ordered effect calls, arguments and arbitrary final return")
   need(all(x==(request,record)for x in vm.immutable_reads+other.immutable_reads),
        "all commuting reads use the same full immutable request word")
   return {"projected":other.evidence(),"observable_effects":vm.observable_effects,
           "same_arbitrary_return":True,"same_effects_in_order":True,
           "actual_pure_opcode_reads":len(vm.immutable_reads),"projected_pure_opcode_reads":len(other.immutable_reads)}
  proof=P.complete(G,lambda:make_vm(original_cut),"command",args,check,
                   maximum_leaves=64,maximum_attempts=255)
  for leaf in proof["leaves"]:
   for choice in leaf["choices"]:
    expression=json.dumps(choice["expression"],sort_keys=True)
    need("all-opcodes-in-interval"not in expression,
         "all opcode comparisons decided by complete interval bounds, never arbitrary representatives")
  rows.append({"minimum":low,"maximum":high,"whole_interval_covered":True,"proof":proof})

 return moved,{"schema":"heptatorch.original35.actual18c.command-dispatch-commutation.v1",
  "whole_input_pins":PINS,"whole_command_inverse":inverse,
  "cutpoints":{"original_session":original_receipt,"projected_session":moved_receipt,
               "copy_selected_effect":copy_receipt,"mul_selected_effect":mul_receipt},
  "guarded_hook_opcodes":{"r43_copy_command_v1":3,"r41_selfmul_command":2},
  "actual_prefix_constants":sorted(constants),"complete_unsigned_opcode_intervals":rows,
  "interval_count":len(rows),"original0_56_singletons":57,
  "completed_leaves":sum(r["proof"]["leaf_count"]for r in rows),
  "unfinished_branches":0,"discarded_branches":0,"opcode_samples_substituted_for_intervals":False,
  "all_effect_callbacks":sorted(callbacks),"all_effect_returns":"arbitrary complete u64 domain",
  "same_complete_effect_calls_in_order":True,"same_arguments_and_arbitrary_returns":True,
  "only_commuting_reads":"getr(immutable readbuf request, complete 64-byte record start)",
  "request_contract":{"immutable_readbuf":True,"complete_record_bytes":64,
                      "request_separate_from_state_and_response":True},
  "pure_getr_whole_body":PINS["getr"],"pure_getr_byte_loop_iterations":8,
  "all_actual_handlers_and_hook_continuations_unchanged":True,
  "guard_max_steps":4096,"guard_max_depth":128,
  "partition_maximum_leaves":64,"partition_maximum_attempts":255,
  "original_constructor_predicates_modified":False,"source_projection_only":True,
  "native_source_modified":False,"native_execution_performed":False,
  "numeric_or_journal_results_transferred":False,
  "original35_numeric_owner_and_journal_gate_still_required":True,
  "full_pytorch_rewrite_complete":False}
