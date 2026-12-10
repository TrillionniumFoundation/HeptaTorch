#!/usr/bin/env python3
"""Execute the new pure Owner-window guards and retain every original resource predicate."""
import ast,copy,hashlib,types
def need(value,message):
 if not value:raise AssertionError(message)
def function_text(source,name):
 tree=ast.parse(source);nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name]
 need(len(nodes)==1,"one complete original predicate block: "+name)
 return ast.get_source_segment(source,nodes[0])
def run(module,parent_gate,reader_source):
 source=module.__file_source__
 names=("cases","parse_limits","gradient_snapshot","ResourceProxy")
 for name in names:
  need(function_text(source,name)==function_text(parent_gate,name),"unchanged entire original "+name)
 old=function_text(parent_gate,"pressure")
 before='    filler = prod.create(wire, native, 0, (8192,), struct.pack("<f", 0.5) * 8192, 0)\n'
 after='    filler = prod.create(wire, native, 0, (PRESSURE_FILLER_ELEMENTS,),\n                         struct.pack("<f", 0.5) * PRESSURE_FILLER_ELEMENTS, 0)\n'
 need(old.count(before)==1 and function_text(source,"pressure")==old.replace(before,after),
  "whole original pressure predicate changes only the fixed filler size")
 spec=dict(schema="heptatorch.complete-owner-pressure-window.v4",owner_alignment_bytes=65536,
  transaction_owner_copies=1,trailing_headroom_bytes=65536,pressure_filler_elements=65536,
  pressure_min_successful_allocations=1,pressure_max_allocations=128,bound_to_complete_owner_before_restriction=True)
 need(module.budget_specification()==spec,"entire explicit pressure budget contract")
 controls=[]
 def check(name,fn,accepted):
  try:value=fn()
  except AssertionError as exc:
   need(not accepted,"unexpected guard rejection: "+name)
   controls.append(dict(name=name,accepted=False,error=str(exc)));return None
  need(accepted,"unexpected accepted control: "+name)
  controls.append(dict(name=name,accepted=True));return value
 def owner(size,byte=113):
  return dict(pointer=4096,length=size,live=1,bytes=bytes([byte])*size)
 for size in (1,65535,65536,65537,8563344):
  original=owner(size);value=check("complete_owner_boundary_"+str(size),lambda:module.owner_budget(original),True)
  aligned=((size+65535)>>16)<<16
  need(value==dict(specification=spec,owner_bytes=size,owner_sha256=hashlib.sha256(original["bytes"]).hexdigest(),
   aligned_owner_bytes=aligned,extra_window_bytes=aligned+65536),"every computed budget field")
 valid=owner(65537)
 mutations=[
  ("missing_bytes",lambda x:x.pop("bytes")),("unknown_key",lambda x:x.update(unknown=1)),
  ("zero_pointer",lambda x:x.update(pointer=0)),("boolean_pointer",lambda x:x.update(pointer=True)),
  ("zero_live",lambda x:x.update(live=0)),("boolean_live",lambda x:x.update(live=True)),
  ("length_mismatch",lambda x:x.update(length=x["length"]+1)),("boolean_length",lambda x:x.update(length=True)),
  ("mutable_payload",lambda x:x.update(bytes=bytearray(x["bytes"])))]
 for name,mutate in mutations:
  changed=copy.copy(valid);mutate(changed);check("owner_"+name,lambda x=changed:module.owner_budget(x),False)
 initial=owner(8563344);vm=23708*1024;pid=540372;expected_limit=vm+8585216+65536
 before=b"Limit Soft Hard Units\nMax address space unlimited unlimited bytes\n"
 restricted=("Limit Soft Hard Units\nMax address space %d unlimited bytes\n"%expected_limit).encode()
 files={"limits-before.txt":before,"status-before.txt":("Pid:\t%d\nVmSize:\t23708 kB\n"%pid).encode(),
  "limits-restricted.txt":restricted,"limits-after.txt":before}
 valid_record=check("complete_four_OS_records_and_full_owner_budget",lambda:module.os_record(files,pid,initial),True)
 need(valid_record["native_vm_bytes"]==vm and valid_record["native_limit_bytes"]==expected_limit
  and valid_record["restricted_limit"]==[expected_limit,-1] and valid_record["initial_owner_budget"]==module.owner_budget(initial),
  "complete OS and actual Owner budget values")
 for name in module.OS_FILES:
  changed=files.copy();del changed[name]
  check("missing_OS_"+name,lambda x=changed:module.os_record(x,pid,initial),False)
 bads=[
 ("unknown_OS_file",lambda x:x.update(extra=b"x")),
 ("restoration_changes_unrelated_bytes",lambda x:x.update({"limits-after.txt":before+b"x"})),
 ("wrong_PID",lambda x:x.update({"status-before.txt":b"Pid:\t1\nVmSize:\t23708 kB\n"})),
 ("missing_PID",lambda x:x.update({"status-before.txt":b"VmSize:\t23708 kB\n"})),
 ("duplicate_PID",lambda x:x.update({"status-before.txt":files["status-before.txt"]+("Pid:\t%d\n"%pid).encode()})),
 ("missing_VM",lambda x:x.update({"status-before.txt":("Pid:\t%d\n"%pid).encode()})),
 ("duplicate_VM",lambda x:x.update({"status-before.txt":files["status-before.txt"]+b"VmSize:\t23708 kB\n"})),
 ("negative_VM",lambda x:x.update({"status-before.txt":("Pid:\t%d\nVmSize:\t-1 kB\n"%pid).encode()})),
 ("old_unfunded_64KiB_window",lambda x:x.update({"limits-restricted.txt":("Max address space %d unlimited bytes\n"%(vm+65536)).encode()})),
 ("extra_unbound_byte",lambda x:x.update({"limits-restricted.txt":("Max address space %d unlimited bytes\n"%(expected_limit+1)).encode()})),
 ("changed_hard_limit",lambda x:x.update({"limits-restricted.txt":("Max address space %d %d bytes\n"%(expected_limit,expected_limit)).encode()})),
 ("duplicate_address_limit",lambda x:x.update({"limits-restricted.txt":restricted+restricted.splitlines()[-1]+b"\n"})),
 ]
 for name,mutate in bads:
  changed=files.copy();mutate(changed);check(name,lambda x=changed:module.os_record(x,pid,initial),False)
 tree=ast.parse(reader_source);node=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="RecordedLimits")
 ns=dict(need=need);exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),
  "actual-RecordedLimits-source-AST","exec",dont_inherit=True,optimize=0),ns)
 class Directory:
  def iterdir(self):return [types.SimpleNamespace(name=n) for n in module.OS_FILES]
  def __truediv__(self,name):return name
 calls=[]
 native=types.SimpleNamespace(pid=pid,owner=lambda:(calls.append("owner"),initial)[1])
 recorded=ns["RecordedLimits"](module,native,Directory(),types.SimpleNamespace(read=lambda name:files[name]))
 need(calls==[] and recorded.record is None,"recorded budget observes no earlier Owner at construction")
 check("result_before_enter",recorded.result,False)
 check("restore_before_enter",recorded.restore,False)
 recorded.enter();need(calls==["owner"] and recorded.record==valid_record,"enter binds the entire current recorded Owner")
 check("repeated_enter",recorded.enter,False)
 recorded.restore();need(recorded.result()==valid_record,"complete actual RecordedLimits result object")
 check("repeated_restore",recorded.restore,False)
 return dict(status="PASS_OWNER_BUDGET_OS_GUARDS_AND_COMPLETE_ORIGINAL_PREDICATES_SOURCE_ONLY",
  cases=len(controls),controls=controls,budget_specification=spec,large_fixture_budget=module.owner_budget(initial),
  complete_original_predicate_blocks=list(names),pressure_predicates_unchanged_except_filler_size=True,
  actual_RecordedLimits_AST_executed=True,full_four_OS_records_preserved=True,
  native_executed=False,Torch_executed=False,live_process_limits_read_or_modified=False)
