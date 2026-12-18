"""Source-only proof of the actual3485 argument chain in the original domain.

The complete old scalar resolver and typed-detach predicate remain consumers.
Conditional lookups preserve their original effect; none is called a reader
merely because its name contains valid or lookup.
"""
import hashlib
import itertools
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
SOURCE="8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
HELPERS={
 "command_routes_basis.py":"75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9",
 "bounded_guard.py":"573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6",
 "basis-command_dispatch.py":"ad8c2971af709df045075c062b938d16a7e7e5d50335636ba6d750377fb7fb75",
 "binary_domain_basis.py":"85ea7c95315907e900140e3285c0a8fea9fb52ac4a0916835d54a1eb48502b69",
 "publication_domain_basis.py":"7dfeabd45e7fab249a79d8cca7a2a74554f7b80ceddc0a959b88133ffb6b461c",
 "fe_partition.py":"d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b",
}
SCALAR="scalar_previous_command_argument"
RETAINED="unifiedhalf2876_previous_command_argument"
SPINE=("command_argument","ranknf64legacy3_previous_command_argument",
 "rankndetach3227_previous_command_argument","ranknmmad3128_previous_command_argument",
 "f64zero3143_previous_argument","f64clonejoin_previous_argument",
 "f64sgd2971_previous_command_argument","ranknmm_restore_v1_previous_argument",
 "int64mm_v1_previous_argument","halfmmad2962_previous_command_argument",
 "trainingf64_previous_command_argument",RETAINED)
NODE_VALID=("f64ad_node_valid","f64binaryad_previous_f64ad_node_valid",
 "f64inplacead_previous_f64ad_node_valid","f64mmad2806_previous_f64ad_node_valid",
 "f64mmad2806_node_valid","f64mmad2806_clone_valid","f64inplacead_node_valid",
 "f64elementary3112_local_node_valid","f64binaryad_node_valid")
U64_MAX=(1<<64)-1

def need(ok,message):
 if not ok:raise ValueError("actual3485 argument domain: "+message)
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(b):return dict(bytes=len(b),sha256=sha(b))
def functions(raw):
 matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S))
 result={m[1].decode():m[0] for m in matches}
 need(matches and len(matches)==len(result),"all complete unique bodies")
 return result
def rename(raw,a,b):
 a,b=("fn "+a+"(").encode(),("fn "+b+"(").encode()
 need(raw.startswith(a) and raw.count(a)==1,"exact declaration-only alias")
 out=b+raw[len(a):];need(a+out[len(b):]==raw,"whole alias inverse")
 return out
def load(name,tag):
 p=HERE/name;b=p.read_bytes();need(sha(b)==HELPERS[name],"whole frozen helper "+name)
 m=types.ModuleType("_argument3485_"+tag);m.__file__=str(p);sys.modules[m.__name__]=m
 exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__)
 need(p.read_bytes()==b,"helper physically unchanged through import")
 return m
def helpers():
 basis=load("command_routes_basis.py","basis")
 command=load("basis-command_dispatch.py","command")
 guard=command.load(HERE/"bounded_guard.py",HELPERS["bounded_guard.py"],"_argument3485_boolean_guard",command.boolean_vm_source)
 return basis,command,guard,load("binary_domain_basis.py","binary"),load("publication_domain_basis.py","publication"),load("fe_partition.py","partition")

def readonly_closure(actual,seeds,basis,guard):
 allowed={"const","int.add.wrap","int.sub.wrap","int.mul.wrap","int.shl.checked",
  "int.shr.checked","int.cast","bit.and","bit.or","compare.eq","compare.ne",
  "compare.lt","compare.le","compare.gt","compare.ge","bool.and","bool.or",
  "bool.not","select","buffer.load","buffer.len"}
 pending=list(seeds);checked={}
 while pending:
  name=pending.pop()
  if name in checked:continue
  need(name in actual,"all read closure definitions present: "+name)
  declared,entry,blocks=guard.parse(actual[name]);need(declared==name,"full read declaration")
  calls=set();ops=set()
  for label,(params,lines) in blocks.items():
   need(lines,"complete nonempty read block")
   for position,line in enumerate(lines):
    edge=guard.EDGE.fullmatch(line);ret=re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n',line)
    if edge or ret:
     need(position==len(lines)-1,"read block terminal position")
     continue
    _,_,op,_,extra=basis.instruction(line);ops.add(op)
    if op=="call":
     need(set(extra)=={"function"},"explicit read closure call")
     calls.add(extra["function"]);pending.append(extra["function"])
    else:need(op in allowed,"no write/allocation/unknown primitive in read closure: "+name+"/"+op)
   need(guard.EDGE.fullmatch(lines[-1]) or re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n',lines[-1]),"read block termination")
  checked[name]=dict(body=identity(actual[name]),complete_calls=sorted(calls),complete_operations=sorted(ops))
 visiting=set();done=set()
 def visit(name):
  need(name not in visiting,"acyclic complete read call graph")
  if name in done:return
  visiting.add(name)
  for child in checked[name]["complete_calls"]:visit(child)
  visiting.remove(name);done.add(name)
 for name in checked:visit(name)
 return checked

def lookup_contract(actual,old,basis,guard,pub):
 need(actual["public_optional"]==old["public_optional"],"whole original optional-null guard")
 need(actual["resolve_handle"]==old["resolve_handle"],"whole original handle resolver")
 need(actual["terror"]==old["terror"],"whole original first-error writer")
 restored=rename(actual["rankn_previous_public_node"],"rankn_previous_public_node","public_node")
 after=(b'  public_count:u64 = call(v86) {"function":"native_softmin_protocol_public_count"}\n'
        b'  v87:u64 = const() {"value":0}\n'
        b'  v88:bool = compare.eq(public_count,v87)\n')
 before=(b'  v87:u64 = const() {"value":1}\n'
         b'  v88:bool = compare.ne(v86,v87)\n')
 need(restored.count(after)==1 and restored.replace(after,before,1)==old["public_node"],
      "complete retained public lookup inverse")
 need(old["public_node"].replace(before,after,1)==restored,"complete public lookup forward identity")
 visibility=[]
 for count in (0,1):
  vm=guard.GuardVM(actual,max_steps=128);v=vm.run("native_softmin_protocol_public_count",(count,))
  need((v==0)==(count!=1),"all original public-count outcomes")
  visibility.append(dict(original_public_count=count,actual=vm.evidence()))
 reads=readonly_closure(actual,["getw","dptr","tensor_dtype","so_uget","so_tensor_live",
       "native_softmin_protocol_public_count"],basis,guard)
 # Every potential direct error exit has the original literal-zero terror result.
 _,_,resolve=guard.parse(actual["resolve_handle"])
 for label,(params,lines) in resolve.items():
  for line in lines[:-1]:
   target,_,op,_,extra=basis.instruction(line)
   if op=="call":
    need(extra["function"] in reads or extra["function"]=="terror","only original resolver error write")
    if extra["function"]=="terror":
     need(lines[-1]==f"  ret({target})\n","every resolver error exits with zero")
 state=guard.Symbol("original-state");handle=guard.Symbol("full64-original-handle")
 zero=guard.GuardVM(actual,inline={"so_slot_lookup"},max_steps=256)
 need(zero.run("so_tensor_live",(state,0))==0,"zero handle cannot produce a live tensor row")
 need(not any(c["function"] in ("terror","putw") for c in zero.calls),"zero live lookup is read-only")
 _,entry,blocks=guard.parse(actual["rankn_previous_public_node"])
 exits={};calls=[]
 for label,(params,lines) in blocks.items():
  definitions={}
  for line in lines[:-1]:
   target,kind,op,args,extra=basis.instruction(line);definitions[target]=(kind,op,args,extra)
   if op=="call":
    name=extra["function"];calls.append(name)
    need(name in reads or name in ("resolve_handle","terror"),"all retained lookup effects accounted")
    if name=="terror":need(lines[-1]==f"  ret({target})\n","direct public lookup error exits zero")
  m=re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n',lines[-1])
  if m:exits[label]=dict(returned=m[1],definition=definitions.get(m[1]))
 need(set(exits)=={"b1","b3","b7","b13","b14"} and exits["b14"]["returned"]=="v97",
      "complete original public lookup return sites")
 # A resolver failure cannot be followed by a nonzero public result.
 def status(args):need(args==(state,0),"only the existing status word before resolution");return 0
 def resolved_zero(args):need(args==(state,handle),"same handle on failing original resolver");return 0
 errors=[]
 def error(args):need(args==(state,1),"same original error code");errors.append(args);return 0
 vm=guard.GuardVM(actual,readers={"getw":status},delegates={"resolve_handle":resolved_zero,"terror":error},
                  inline={"so_tensor_live","so_slot_lookup"},max_steps=512)
 need(vm.run("rankn_previous_public_node",(state,handle))==0 and len(errors)==1,
      "the only nested writer's zero result cannot reach public success")
 # The actual low-rank public wrapper preserves both zero and opaque nonzero results.
 wrapper=[]
 for success in (False,True):
  node=guard.Symbol("original-resolved-node",minimum=1,maximum=U64_MAX-1) if success else 0
  ptr=guard.Symbol("original-resolved-descriptor")
  def original(args):need(args==(state,handle),"unchanged public handle arguments");return node
  def dptr(args):need(success and args==(state,node),"only successful resolved node");return ptr
  def getw(args):need(success and args==(state,ptr),"only successful original rank");return guard.Symbol("all-original-ranks",minimum=0,maximum=4)
  g=guard.GuardVM(actual,readers={"dptr":dptr,"getw":getw},delegates={"rankn_previous_public_node":original},max_steps=128)
  need(g.run("public_node",(state,handle))==node and sum(c["function"]=="rankn_previous_public_node" for c in g.calls)==1,
       "whole current public wrapper keeps original low-rank result and effect")
  wrapper.append(g.evidence())
 return dict(actual_alias=identity(actual["rankn_previous_public_node"]),original=identity(old["public_node"]),
  complete_alias_and_public_count_inverse=True,visibility=visibility,complete_readonly_closure=reads,
  complete_public_return_sites=exits,zero_tensor_live=zero.evidence(),resolved_error_returns_zero=vm.evidence(),
  actual_public_wrapper=wrapper,
  original_public_counts=[0,1],original_rank_interval=[0,4],
  first_failed_lookup_kept_as_opaque_original_effect=True,
  nonzero_lookup_cannot_have_executed_error_writer=True,
  repeated_success_on_unchanged_Owner_is_deterministic_readonly=True,
  successful_lookup_error_status_is_zero=True,
  arbitrary_failed_lookup_never_declared_reader=True,
  other_original_owner_domain_gates_still_required=True)

def selector_contracts(actual,old,basis,guard,binary,pub,partition):
 reads=binary.readonly_closure(actual,old,basis,guard)
 valid=binary.original_validity_contract(actual,old,basis,guard,reads)
 readonly=pub.readonly_valid_contract(actual,old,basis,guard,reads)
 detach=pub.candidate_contract(actual,basis,guard,reads)
 dtype=pub.dtype_contracts(actual,basis,guard)
 state=guard.Symbol("original-state");node=guard.Symbol("original-resolved-node",minimum=1,maximum=U64_MAX-1)
 ptr=guard.Symbol("original-resolved-descriptor")
 rank=guard.Symbol("all-original-ranks",minimum=0,maximum=4)
 nextnode=guard.Symbol("opaque-original-next-node",minimum=1)
 live=guard.Symbol("opaque-original-live-word")
 reports=[]
 for dtype_value in range(4):
  def readers():
   def dptr(args):need(args==(state,node),"selector retains original node");return ptr
   def tensor_dtype(args):need(args==(state,node),"selector retains dtype origin");return dtype_value
   def getw(args):
    need(args[0]==state,"selector keeps original Owner")
    where=args[1]
    if where==8:return nextnode
    if where==ptr:return rank
    if where==guard.add(ptr,576):return dtype_value
    if where==guard.add(ptr,304):return live
    raise ValueError("actual3485 argument domain: unproved selector field")
   return {"dptr":dptr,"getw":getw,"tensor_dtype":tensor_dtype}
  geometry=partition.complete(guard,lambda:guard.GuardVM(actual,readers=readers(),max_steps=256),
    "f64ad_geometry",(state,node),lambda value,vm:(need(value==0,"old dtype rejects full F64 geometry before tensor validation") or dict(rejected=True)),
    maximum_leaves=16,maximum_attempts=31)
  for target in ("halfclone2806_selected","f64sgd2971_selected"):
   proof=partition.complete(guard,lambda:guard.GuardVM(actual,readers=readers(),max_steps=256),
     target,(state,node),lambda value,vm:(need(value==0,"whole old-dtype selector returns zero") or dict(rejected=True)),
     maximum_leaves=32,maximum_attempts=63)
   reports.append(dict(dtype=dtype_value,function=target,whole_actual=identity(actual[target]),proof=proof))
  def geometry_zero(args):need(args==(state,node),"proved F64 geometry arguments");return 0
  vf=guard.GuardVM(actual,readers=readers(),delegates={"f64ad_geometry":geometry_zero},inline=NODE_VALID,max_steps=2048)
  need(vf.run("f64ad_node_valid",(state,node))==0,"complete F64 node-valid chain is excluded by its actual geometry")
  need(all(c["function"] in set(NODE_VALID)|{"f64ad_geometry"} for c in vf.calls),
       "no hidden node-validation calls after old dtype exclusion")
  reports.append(dict(dtype=dtype_value,function="f64ad_node_valid",whole_actual=identity(actual["f64ad_node_valid"]),
                      geometry=geometry,complete_validator_closure={n:identity(actual[n]) for n in NODE_VALID},
                      whole_actual_path=vf.evidence(),zero=True))
 return dict(original_validation=valid,readonly_validation=readonly,detach=detach,dtype_classifiers=dtype,
             complete_old_dtype_selector_partitions=reports,all_return_zero_without_writes_in_original_domain=True,
             conditional_read_contract_requires_prior_original_lookup_success=True)

def retained_typed(actual,old,basis,command):
 raw=actual[RETAINED];normalized=rename(raw,RETAINED,"command_argument")
 need(rename(normalized,"command_argument",RETAINED)==raw,"whole retained typed header-only roundtrip")
 current=dict(actual);current["command_argument"]=normalized
 report=command.command_argument_domain(current,old,basis)
 need(report["complete_cases"]==480 and report["shared_guard_modified"] is False,
      "unchanged original480 typed-detach guard predicate")
 return dict(actual_name=RETAINED,actual=identity(raw),header_only_inverse=identity(normalized),
             original480_predicate=report,alias_not_presented_as_actual_root=True)

def position_classes(guard):
 return [("zero",0),("first",1),("second",2),("third",3),
         ("all_other_u64",guard.Symbol("all-positions-4-through-u64max",minimum=4,maximum=U64_MAX))]

def original_roles(actual,old,guard):
 need(actual[SCALAR]==old[SCALAR],"whole original scalar resolver untouched")
 state=guard.Symbol("original-state");raw=guard.Symbol("opaque-original-raw-u64")
 result=guard.Symbol("opaque-original-resolved-value")
 rows=[]
 for opcode in range(120):
  for label,position in position_classes(guard):
   operations=[]
   def required(args):need(args==(state,raw),"required argument identity");operations.append("required");return result
   def optional(args):need(args==(state,raw),"optional argument identity");operations.append("optional");return result
   vm=guard.GuardVM(actual,delegates={"public_node":required,"public_optional":optional},max_steps=256)
   returned=vm.run(SCALAR,(state,opcode,position,raw))
   need(len(operations)<=1,"at most one original argument resolution role")
   role=operations[0] if operations else "raw"
   need(returned==(result if operations else raw),"original scalar resolver return identity")
   rows.append(dict(opcode=opcode,position_class=label,role=role,actual=vm.evidence()))
 need(len(rows)==600,"all120 opcodes and five complete u64-position classes")
 return rows

def argument_cells(actual,guard,roles):
 state=guard.Symbol("original-state")
 node=guard.Symbol("original-resolved-node",minimum=1,maximum=U64_MAX-1)
 ptr=guard.Symbol("original-resolved-descriptor")
 rank=guard.Symbol("all-original-ranks",minimum=0,maximum=4)
 roles_by={(r["opcode"],r["position_class"]):r["role"] for r in roles}
 zero_selectors={"rankndetach3227_candidate","halfclone2806_selected","f64sgd2971_selected","f64ad_node_valid"}
 rows=[]
 for opcode in range(120):
  for position_label,position in position_classes(guard):
   role=roles_by[opcode,position_label]
   scenarios=[("zero",0,False if role=="required" else None)]
   nonzero=guard.Symbol("all-nonzero-original-raw-u64",minimum=1)
   scenarios.extend([("nonzero",nonzero,False),("nonzero",nonzero,True)] if role!="raw" else [("nonzero",nonzero,None)])
   for dtype_value in range(4):
    for handle_label,raw,lookup_success in scenarios:
     results=[]
     for target in (RETAINED,"command_argument"):
      lookups=[];effects=[];selector_calls=[]
      def lookup(args,name):
       need(args==(state,raw) and role!="raw","no lookup of raw fields; exact original handle")
       legacy_seen=any(fn==SCALAR for fn,_ in vm.path)
       if not legacy_seen:need(role=="required","every additional prefix lookup has an original required role")
       else:need(role in ("required","optional"),"only original tensor roles resolve")
       need(not (role=="optional" and raw==0),"optional null must not be looked up")
       if lookups:
        need(lookup_success is True and not effects,"only repeated successful unchanged lookups are readonly")
       lookups.append(dict(function=name,legacy_scalar_resolver_seen=legacy_seen))
       if not lookup_success:
        effects.append("entire first original failed public lookup including original error effects")
        return 0
       return node
      def public(args):return lookup(args,"public_node")
      def prior(args):return lookup(args,"rankn_previous_public_node")
      def valid_context(args):
       need(args==(state,node) and lookup_success is True and lookups and not effects,
            "conditional reader only after same original successful lookup and unchanged Owner")
      def dptr(args):valid_context(args);return ptr
      def tensor_dtype(args):valid_context(args);return dtype_value
      def getw(args):
       need(lookup_success is True and lookups and not effects and args[0]==state,"only successful original argument state reads")
       if args[1]==0:return 0
       need(args[1]==ptr,"only original descriptor rank in the actual argument spine")
       return rank
      def terror(args):
       need(args==(state,7) and lookup_success is True and lookups and not effects,
            "only original retained typed-dtype refusal")
       effects.append("entire original terror(state,7) effect")
       return 0
      def selector(name):
       def reject(args):
        valid_context(args);need(role=="required","original required role for new selector")
        selector_calls.append(name);return 0
       return reject
      delegates={"public_node":public,"rankn_previous_public_node":prior,"terror":terror}
      delegates.update({name:selector(name) for name in zero_selectors})
      vm=guard.GuardVM(actual,readers={"dptr":dptr,"tensor_dtype":tensor_dtype,"getw":getw},
          delegates=delegates,inline=set(SPINE)|{SCALAR,"public_optional","ranknmm_restore_v1_dtype"},max_steps=4096)
      returned=vm.run(target,(state,opcode,position,raw))
      if role=="raw":
       need(not lookups and not selector_calls and not effects and returned==raw,"raw full-u64 identity has no new lookup/write")
      if role=="optional" and raw==0:
       need(not lookups and not selector_calls and not effects and returned==0,"optional null remains side-effect free")
      if lookup_success is False and (role=="required" or (raw!=0 and role=="optional")):
       need(len(lookups)==1 and returned==0 and effects==["entire first original failed public lookup including original error effects"],
            "first original lookup failure preserved exactly once")
      need(not ({"putw","alloc","so_uput"} & {c["function"] for c in vm.calls}),"no added mutation primitive")
      results.append(dict(returned=returned,effects=list(effects),lookup_count=len(lookups),
                          lookup_calls=lookups,selector_calls=selector_calls,evidence=vm.evidence()))
     need(results[0]["returned"]==results[1]["returned"] and results[0]["effects"]==results[1]["effects"],
          "actual twelve-stage root preserves complete retained return and effect")
     rows.append(dict(opcode=opcode,position_class=position_label,raw_class=handle_label,dtype=dtype_value,
       original_role=role,original_lookup_success=lookup_success,
       retained={k:v for k,v in results[0].items() if k!="returned"},
       actual={k:v for k,v in results[1].items() if k!="returned"},
       returned=(
         dict(symbol=results[1]["returned"].name,minimum=results[1]["returned"].minimum,maximum=results[1]["returned"].maximum)
         if isinstance(results[1]["returned"],guard.Symbol) else results[1]["returned"])))
 expected=4*sum(2 if r["role"]=="raw" else 3 for r in roles)
 need(len(rows)==expected,"all role-specific complete raw/lookup partitions, none discarded")
 return dict(complete_cases=len(rows),expected_from_original_role_partition=expected,cases=rows,
             complete_opcode_interval=[0,119],complete_u64_positions=[[0,0],[1,1],[2,2],[3,3],[4,U64_MAX]],
             complete_original_dtypes=[0,1,2,3],complete_original_rank_interval=[0,4],
             complete_raw_u64_partition=[[0,0],[1,U64_MAX]],all_zero_nonzero_lookup_results=True,
             actual_twelve_stage_chain_proven=True,original_optional_null_and_raw_never_gain_lookup=True)

def prove_bodies(actual,old):
 basis,command,guard,binary,pub,partition=helpers()
 need(len(SPINE)==12 and all(n in actual for n in SPINE),"entire actual twelve-stage chain")
 for n in SPINE:guard.parse(actual[n])
 old_failure=None
 try:command.command_argument_domain(actual,old,basis)
 except ValueError as exc:old_failure=str(exc)
 need(old_failure is not None and "entire command_argument differs only" in old_failure,
      "retain original reader's real root/alias mismatch")
 retained=retained_typed(actual,old,basis,command)
 lookup=lookup_contract(actual,old,basis,guard,pub)
 selectors=selector_contracts(actual,old,basis,guard,binary,pub,partition)
 roles=original_roles(actual,old,guard)
 cells=argument_cells(actual,guard,roles)
 return dict(schema="heptatorch.f64-factory3485.original-argument-domain.v1",
  status="PASS_CONDITIONAL_ORIGINAL_ARGUMENT_SOURCE_ONLY",actual_root=identity(actual["command_argument"]),
  complete_actual_spine={n:identity(actual[n]) for n in SPINE},
  original_reader_failure_preserved=old_failure,retained_typed=retained,lookup_contract=lookup,
  excluded_original_domain_selectors=selectors,complete_original_scalar_roles=roles,actual_arguments=cells,
  original_validated_Owner_and_unchanged_successful_lookup_state_required=True,
  numeric_execution=False,Torch_executed=False,native_executed=False,full_original35_qualified=False,
  whole_HIA_SSA_DAG_and_cold_qualification_not_granted_by_this_reader=True)

def prove(source,canonical):
 need(sha(source)==SOURCE and sha(canonical)==CANONICAL,"complete explicit current source identities")
 actual,old=functions(source),functions(canonical)
 need(len(actual)==3485 and len(old)==800,"complete function populations")
 r=command_argument_domain(actual,old);r.update(actual_source=identity(source),canonical_source=identity(canonical))
 return r

def command_argument_domain(actual,old,basis=None):
 """Compose the actual chain certificate with the untouched original predicate.

 A caller-supplied basis is neither trusted nor modified. The exact frozen
 original helper bytes are loaded independently by prove_bodies. Whole-source
 binding and every other original Owner domain remain caller obligations.
 """
 return prove_bodies(actual,old)

def source_paths():
 """Every physical producer/helper resource used or retained by this module."""
 return [Path(__file__).resolve(),HERE/"body-pins.json"]+[HERE/n for n in HELPERS]

def snapshot(p):
 before=p.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"one regular physical source")
 raw=p.read_bytes();after=p.lstat()
 names=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
 need(all(getattr(before,n)==getattr(after,n) for n in names),"physical source unchanged during full read")
 return dict(path=str(p),**identity(raw),physical={n:getattr(after,n) for n in names})

def main():
 import argparse
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--source",type=Path,required=True);p.add_argument("--canonical",type=Path,required=True)
 p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and sys.version_info[:2]==(3,12) and sys.implementation.name=="cpython","isolated asserted CPython3.12")
 need(not a.output.exists(),"fresh source-only report")
 paths=[a.source,a.canonical,*source_paths()]
 before={str(x):snapshot(x) for x in paths};r=prove(a.source.read_bytes(),a.canonical.read_bytes())
 after={str(x):snapshot(x) for x in paths};need(before==after,"all physical source inputs unchanged")
 r.update(whole_inputs_before=before,whole_inputs_after=after,all_inputs_unchanged=True)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open("x") as f:f.write(json.dumps(r,indent=2,sort_keys=True)+"\n")
 print(json.dumps(dict(status=r["status"],actual_source=r["actual_source"],
  original_roles=len(r["complete_original_scalar_roles"]),complete_argument_cells=r["actual_arguments"]["complete_cases"],
  original_typed_guard_cells=r["retained_typed"]["original480_predicate"]["complete_cases"]),sort_keys=True))

if __name__=="__main__":main()

