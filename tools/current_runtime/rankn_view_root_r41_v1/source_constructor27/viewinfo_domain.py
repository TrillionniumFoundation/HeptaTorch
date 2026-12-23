"""Explicit old-owner-domain inverses for all changed ViewInfo entry points."""
import difflib
import hashlib
import re

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError("original35 complete ViewInfo domain: "+msg)
def block(raw,name):
 text=raw.decode();start=text.index("block "+name+"(")
 stop=text.find("\nblock ",start+1)
 if stop<0:stop=text.index("\nend\n",start)
 return text[start:stop+1]
def inverse(before,after):
 edits=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(None,before,after,autojunk=False).get_opcodes():
  if tag!="equal":edits.append(dict(before_start=i,before_end=j,after_start=k,after_end=l,before=before[i:j].decode(),after=after[k:l].decode()))
 forward=before
 for e in reversed(edits):
  need(forward[e["before_start"]:e["before_end"]]==e["before"].encode(),"complete forward edit context")
  forward=forward[:e["before_start"]]+e["after"].encode()+forward[e["before_end"]:]
 reverse=after
 for e in reversed(edits):
  need(reverse[e["after_start"]:e["after_end"]]==e["after"].encode(),"complete inverse edit context")
  reverse=reverse[:e["after_start"]]+e["before"].encode()+reverse[e["after_end"]:]
 need(forward==after and reverse==before,"whole body forward and reverse bytes")
 return dict(before_sha256=sha(before),after_sha256=sha(after),edits=edits,whole_forward_exact=True,whole_reverse_exact=True)

def root_retain(a,h,G):
 name="to_view_root_retain";cur=a[name];old=h[name]
 first=cur.index(b"block b0(");end=cur.index(b"  ng_end_zero:u64")
 old_header=old.split(b"\n",1)[0]+b"\n"
 core,count=re.subn(rb",ng_b\d+(?::u64)?",b"",cur[first:end])
 restored=old_header+core+b"  ret(v317)\nend\n"
 need(count==71 and restored==old,"entire old b0..b33 body after exactly71 passthrough-argument erasures")
 need(b"ng_" not in core,"no hidden no-grad computation remains inside original core")
 proof_prefix=(cur[:first]+
  b"block b0(v0:mutbuf,v1:u64,v2:u64,ng_b0:u64)\n"
  b'  proof_return:u64 = call(v0,v1,v2,ng_b0) {"function":"original_core_cutpoint"}\n'
  b"  ret(proof_return)\nend\n")
 state=G.Symbol("complete-original-state");target=G.Symbol("output-node",minimum=1)
 source=G.Symbol("source-node",minimum=1);p=G.Symbol("complete-source-descriptor",minimum=1,maximum=G.U64_MAX-672)
 records=[]
 for flags in (0,1,3):
  seen=[]
  def dptr(args):
   need(args==(state,source),"same actual source descriptor");return p
  def getw(args):
   need(args[0]==state,"same complete original state")
   if args[1]==4080:return 0
   need(args[1]==G.add(p,664),"only complete source ViewInfo flags");return flags
  def old_core(args):
   need(args==(state,target,source,0),"all original core arguments and constant0 passthrough")
   seen.append(args);return 1
  vm=G.GuardVM({**a,name:proof_prefix},readers={"dptr":dptr,"getw":getw},delegates={"original_core_cutpoint":old_core})
  need(vm.run(name,(state,target,source))==1 and len(seen)==1,"actual complete prefix reaches original core once")
  records.append(dict(source_flags=flags,grad_mode_word4080=0,proof=vm.evidence()))
 tail=(b"fn root_tail_proof(v307:mutbuf,v310:u64,v311:u64,v317:u64,ng_b33:u64) -> (u64) effects(read,write,trap) entry(tail)\n"
       b"block tail(v307:mutbuf,v310:u64,v311:u64,v317:u64,ng_b33:u64)\n"+cur[end:])
 need(b'  v317:u64 = const() {"value":1}\n' in block(cur,"b33").encode(),"unchanged success return literal")
 vm=G.GuardVM({"root_tail_proof":tail});yp=G.Symbol("complete-output-descriptor");bp=G.Symbol("complete-base-descriptor")
 need(vm.run("root_tail_proof",(state,yp,bp,1,0))==1 and not vm.calls,"entire new tail has no read/write/call on old domain")
 return dict(inverse=inverse(old,cur),passthrough_argument_occurrences=71,original_core_whole_bytes_equal=True,
  prefix_partitions=records,tail_control_path=vm.evidence(),prefix_proof_body=proof_prefix.decode(),tail_proof_body=tail.decode(),
  required_source_flags=[0,1,3],required_grad_mode_word4080=0,
  all_original_early_returns_and_state_writes_unchanged=True,extra_success_writes=0,
  source_census_and_complete_original_owner_gate_still_required=True)

def base_node(a,h,G):
 name="to_view_base_node";cur=a[name];old=h[name]
 start=cur.index(b"block component_select(");stop=cur.index(b"block b11(",start)
 without=cur[:start]+cur[stop:]
 before=b"branch v85 b11(v80) component_select(v80,v82,v83,v84)"
 after=b"branch v85 b11(v80) b12(v80,v82,v83,v84)"
 need(without.count(before)==1,"one component selector introduced at the old cutpoint")
 restored=without.replace(before,after,1)
 oldcall=b'"function":"rankn_adview_common_private_base"';newcall=b'"function":"private_tensor"'
 need(restored.count(oldcall)==1 and newcall not in restored,"one previously proved common-private-base successor")
 restored=restored.replace(oldcall,newcall,1)
 need(restored==old,"every other complete base-node instruction unchanged")
 proof=(b"fn base_node_branch(v80:mutbuf,v82:u64,v83:u64,v84:u64,v85:bool) -> (u64) effects(read,write,trap) entry(b10)\n"+
  block(cur,"b10").encode()+cur[start:stop]+
  b"block b11(v91:mutbuf)\n"
  b'  old_fail:u64 = call(v91) {"function":"old_base_node_error"}\n'
  b"  ret(old_fail)\nblock b12(v96:mutbuf,v98:u64,v99:u64,v100:u64)\n"
  b'  old_next:u64 = call(v96,v98,v99,v100) {"function":"old_base_node_continue"}\n'
  b"  ret(old_next)\nblock b13(v109:mutbuf,v111:u64,v112:u64,v113:u64)\n"
  b'  forbidden:u64 = call(v109) {"function":"unadmitted_component_path"}\n'
  b"  ret(forbidden)\nend\n")
 state=G.Symbol("state");view=G.Symbol("complete-view-descriptor",minimum=1,maximum=G.U64_MAX-672)
 root=G.Symbol("root-node",minimum=1);base=G.Symbol("complete-root-descriptor")
 rows=[]
 for flags in (1,3):
  for bad in (False,True):
   calls=[]
   def getw(args):
    need(args==(state,G.add(view,664)),"only unchanged view flag reread");return flags
   def fail(args):need(args==(state,),"same old error state");calls.append("old_error");return 0
   def go(args):need(args==(state,view,root,base),"same old continuation arguments");calls.append("old_continue");return 1
   vm=G.GuardVM({"base_node_branch":proof},readers={"getw":getw},delegates={"old_base_node_error":fail,"old_base_node_continue":go})
   need(vm.run("base_node_branch",(state,view,root,base,bad))==(0 if bad else 1),"same original error/continuation")
   need(calls==["old_error" if bad else "old_continue"],"exactly one old branch")
   rows.append(dict(view_flags=flags,old_error_predicate=bad,proof=vm.evidence()))
 return dict(inverse=inverse(old,cur),selector_partitions=rows,proof_body=proof.decode(),
  required_view_flags=[1,3],flag0_takes_original_earlier_error=True,
  one_common_private_call_requires_separate_complete_equivalence=True,
  every_other_old_instruction_and_write_unchanged=True)

def release_callers(a,G):
 names=sorted(n for n,b in a.items() if b'"function":"to_view_base_release"' in b)
 expected=["tad218_previous_tensor_row_release","tb221_previous_tensor_row_release","ua2019_tensor_row_release"]
 need(names==expected,"all actual callers of changed release arity accounted for")
 reader=a["r41_rankn_getw_root"];decl=b"fn r41_rankn_getw_root("
 need(reader.startswith(decl) and b"fn getw("+reader[len(decl):]==a["getw"],"entire root reader declaration-only inverse")
 rows=[]
 for name in names:
  raw=a[name];start=raw.index(b"block b0(");prefix=raw[:start]
  proof=(prefix+b"block b0(v0:mutbuf,v1:u64,ng_root_b0:u64)\n"
   b'  prior:u64 = call(v0,v1,ng_root_b0) {"function":"original_release_core"}\n'
   b"  ret(prior)\nend\n")
  state=G.Symbol("complete-state");p=G.Symbol("complete-node-descriptor",minimum=1,maximum=G.U64_MAX-672)
  import itertools
  operations=(G.Symbol("old-operation-below-view",maximum=43),44,G.Symbol("old-operation-above-view",minimum=45,maximum=G.U64_MAX))
  for node,rank,flags,operation,required in itertools.product(
      (0,G.Symbol("original-node",minimum=1,maximum=65535)),range(5),(0,1,3),operations,(0,1)):
    calls=[]
    def dptr(args):need(args==(state,node),"same original node");return p
    def getw(args):
     need(args[0]==state and isinstance(args[1],G.Symbol) and args[1].name==p.name,"complete original descriptor")
     vals={0:rank,576:0,664:flags,
           40:operation,32:required}
     need(args[1].offset in vals,"only readonly classifier fields");return vals[args[1].offset]
    def core(args):need(args==(state,node,0),"all old release callers pass constant0");calls.append(args);return 1
    vm=G.GuardVM({**a,name:proof},readers={"dptr":dptr,"r41_rankn_getw_root":getw},delegates={"original_release_core":core})
    need(vm.run(name,(state,node))==1 and len(calls)==1,"complete caller prefix cannot select extended F64 branch")
    rows.append(dict(caller=name,node_domain=repr(node),rank=rank,flags=flags,operation=repr(operation),requires_grad=required,proof=vm.evidence()))
  core=raw[start:]
  need(core.count('  v24:u64 = call(v18,v19,ng_root_b3) {"function":"to_view_base_release"}\n'.encode())==1,
       "whole new third argument use")
  for fragment in (
   "branch v4 b1(v0) b2(v0,v1,v2,ng_root_b0)",
   "branch v17 b3(v8,v9,ng_root_b2) b4(v8,v10)"):
   need(core.count(fragment.encode())==1,"unchanged scalar carried on both original success edges")
  need(len(re.findall(rb"\bng_root_b\d+\b",core))==6,"no hidden reassignment or extra use of third argument")
 return dict(complete_callers=names,prefix_partitions=rows,all_original_domain_calls_pass_zero=True,
             whole_root_reader_declaration_inverse=True,required_rank=[0,4],required_dtype=0)

def base_release(a,h,G):
 name="to_view_base_release";cur=a[name];old=h[name]
 begin=cur.index(b"  ng_pre_zero:u64");end=cur.index(b"  v74:u64",begin)
 erased=cur[begin:end]
 replacement=b'  v73:u64 = call(v62,v69,v72) {"function":"private_tensor"}\n'
 restored=cur[:begin]+replacement+cur[end:]
 for oldvar,newvar in (("njs","v62"),("njv","v64"),("njr","v69"),("njp","v73")):
  restored=re.sub(rb"\b"+oldvar.encode()+rb"\b",newvar.encode(),restored)
 restored,count=re.subn(rb",ng_root_b\d+(?::u64)?",b"",restored)
 need(restored==old,"whole original release body recovered")
 b10=cur.index(b"block b10(");join=cur.index(b"block ng_join(",b10)
 proof=(b"fn release_branch(v62:mutbuf,v64:u64,ng_root_b10:u64) -> (u64) effects(read,write,trap) entry(b10)\n"+
  cur[b10:join]+b"block ng_join(njs:mutbuf,njv:u64,njr:u64,njp:u64)\n"
  b'  same_join:u64 = call(njs,njv,njr,njp) {"function":"original_release_join"}\n'
  b"  ret(same_join)\n"+block(cur,"b13").encode()+b"end\n")
 state=G.Symbol("state");view=G.Symbol("complete-view",minimum=1,maximum=G.U64_MAX-672)
 node=G.Symbol("original-root-node",minimum=1);inc=G.Symbol("original-root-generation",minimum=1)
 rows=[]
 for ptr in (0,G.Symbol("complete-original-base-descriptor",minimum=1,maximum=G.U64_MAX-672)):
  calls=[]
  def getw(args):
   need(args[0]==state and args[1] in(G.add(view,640),G.add(view,648)),"same original ViewInfo root/incarnation reads")
   return node if args[1]==G.add(view,640) else inc
  def private(args):need(args==(state,node,inc),"same old private-base arguments");calls.append(("private",args));return ptr
  def join_old(args):need(args==(state,view,node,ptr),"same old release continuation arguments");calls.append(("join",args));return 1
  vm=G.GuardVM({"release_branch":proof},readers={"getw":getw},
    delegates={"rankn_adview_common_private_base":private,"original_release_join":join_old})
  need(vm.run("release_branch",(state,view,0))==1 and len(calls)==2,"same exact private call and original join")
  need(not any(c["function"] in("putw","terror","rankn_previous_private_tensor") for c in vm.calls),"no new stable-root branch/write/error")
  rows.append(dict(historical_private_result=repr(ptr),proof=vm.evidence()))
 return dict(inverse=inverse(old,cur),erased_third_argument_occurrences=count,
  specialization_argument=0,source_selector_partitions=rows,proof_body=proof.decode(),
  all_original_private_checks_and_final_owner_releases_unchanged=True,
  one_common_private_call_requires_separate_complete_equivalence=True)

def prove(a,h,G):
 for name in ("getw","dptr","node_retain","node_release"):
  need(a[name]==h[name],"entire old owner primitive "+name)
 return dict(schema="heptatorch.original35.complete-viewinfo-old-domain.v1",
  root_retain=root_retain(a,h,G),base_node=base_node(a,h,G),
  complete_release_caller_domain=release_callers(a,G),base_release=base_release(a,h,G),
  native_execution_performed=False,numerical_qualification_transferred=False,
  original35_full_owner_and_journal_gate_still_required=True)
