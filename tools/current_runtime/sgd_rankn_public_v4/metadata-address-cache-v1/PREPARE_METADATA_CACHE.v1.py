#!/usr/bin/env python3
"""Prepare a guarded address-only SGD metadata cache; no VM/native execution."""
import argparse, hashlib, json, os, re, resource, signal, time, types
from pathlib import Path

OLD_RUNTIME = (15733074, "af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129")
OLD_UNIT = (211780, "cade81a31579ccba933bfbb683644353cec00d339dc366e7a36aad2793f10e1a")
PERMUTATION = "r56_sgd_rankn_shared_cached_permutation_v4"
HELPER = "r56_sgd_rankn_guarded_metadata_address_v5"
RUNTIME_PATH = "source82/tools/current_runtime/source/runtime.hepta"
UNIT_PATH = "source82/tools/current_runtime/source/units/scan3920v1_24.hepta"
FUNCTION = re.compile(r"^fn ([A-Za-z0-9_]+)\([^\n]* entry\([^\n]*\)\n.*?^end\n", re.M | re.S)

NEW_HELPER = '''fn r56_sgd_rankn_guarded_metadata_address_v5(s:mutbuf,address:u64,words:u64,avoid_capacity:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,address:u64,words:u64,avoid_capacity:u64)
  limit:u64 = const() {"value":64}
  header_end:u64 = const() {"value":139288}
  length:usize = buffer.len(s)
  length64:u64 = int.cast(length) {"mode":"wrap"}
  bounded:bool = compare.le(words,limit)
  header_readable:bool = compare.ge(length64,header_end)
  admitted:bool = bool.and(bounded,header_readable)
  branch admitted logical(s,address,words,avoid_capacity,length64) absent()
block logical(lo_s:mutbuf,lo_address:u64,lo_words:u64,lo_avoid:u64,lo_length:u64)
  word_bytes:u64 = const() {"value":8}
  sign:u64 = const() {"value":9223372036854775808}
  zero:u64 = const() {"value":0}
  span:u64 = int.mul.wrap(lo_words,word_bytes)
  logical_end:u64 = int.add.wrap(lo_address,span)
  no_wrap:bool = compare.ge(logical_end,lo_address)
  changed_bits:u64 = bit.xor(lo_address,logical_end)
  changed_tag:u64 = bit.and(changed_bits,sign)
  same_tag:bool = compare.eq(changed_tag,zero)
  logical_safe:bool = bool.and(no_wrap,same_tag)
  branch logical_safe physical(lo_s,lo_address,span,lo_avoid,lo_length) absent()
block physical(ph_s:mutbuf,ph_address:u64,ph_span:u64,ph_avoid:u64,ph_length:u64)
  absolute:u64 = call(ph_s,ph_address) {"function":"object_address"}
  physical_end:u64 = int.add.wrap(absolute,ph_span)
  physical_sign:u64 = const() {"value":9223372036854775808}
  physical_zero:u64 = const() {"value":0}
  capacity_start:u64 = const() {"value":139280}
  capacity_end:u64 = const() {"value":139288}
  physical_no_wrap:bool = compare.ge(physical_end,absolute)
  low_start:bool = compare.lt(absolute,physical_sign)
  low_end:bool = compare.lt(physical_end,physical_sign)
  inside:bool = compare.le(physical_end,ph_length)
  range_a:bool = bool.and(physical_no_wrap,low_start)
  range_b:bool = bool.and(low_end,inside)
  range_safe:bool = bool.and(range_a,range_b)
  before_capacity:bool = compare.le(physical_end,capacity_start)
  after_capacity:bool = compare.ge(absolute,capacity_end)
  disjoint:bool = bool.or(before_capacity,after_capacity)
  no_write_guard:bool = compare.eq(ph_avoid,physical_zero)
  header_safe:bool = bool.or(no_write_guard,disjoint)
  complete:bool = bool.and(range_safe,header_safe)
  branch complete accepted(absolute) absent()
block accepted(ac_address:u64)
  ret(ac_address)
block absent()
  unavailable:u64 = const() {"value":0}
  ret(unavailable)
end
'''

OLD_EDGE = "  jump position(sp_s,left_rank,left_shape,left_strides,right_rank,right_shape,right_strides,sp_rank,sp_shape,sp_perm,sp_position,shared_bytes_snapshot)\n"
NEW_EDGE = '''  mc_zero:u64 = const() {"value":0}
  mc_one:u64 = const() {"value":1}
  mc_perm:u64 = call(sp_s,sp_perm,sp_rank,mc_one) {"function":"r56_sgd_rankn_guarded_metadata_address_v5"}
  mc_lshape:u64 = call(sp_s,left_shape,left_rank,mc_zero) {"function":"r56_sgd_rankn_guarded_metadata_address_v5"}
  mc_lstrides:u64 = call(sp_s,left_strides,left_rank,mc_zero) {"function":"r56_sgd_rankn_guarded_metadata_address_v5"}
  mc_rshape:u64 = call(sp_s,right_shape,right_rank,mc_zero) {"function":"r56_sgd_rankn_guarded_metadata_address_v5"}
  mc_rstrides:u64 = call(sp_s,right_strides,right_rank,mc_zero) {"function":"r56_sgd_rankn_guarded_metadata_address_v5"}
  mc_shape:u64 = call(sp_s,sp_shape,sp_rank,mc_zero) {"function":"r56_sgd_rankn_guarded_metadata_address_v5"}
  mc_perm_ok:bool = compare.ne(mc_perm,mc_zero)
  mc_lshape_ok:bool = compare.ne(mc_lshape,mc_zero)
  mc_lstrides_ok:bool = compare.ne(mc_lstrides,mc_zero)
  mc_rshape_ok:bool = compare.ne(mc_rshape,mc_zero)
  mc_rstrides_ok:bool = compare.ne(mc_rstrides,mc_zero)
  mc_shape_ok:bool = compare.ne(mc_shape,mc_zero)
  mc_left_rank_ok:bool = compare.le(left_rank,sp_rank)
  mc_right_rank_ok:bool = compare.le(right_rank,sp_rank)
  mc_pair_a:bool = bool.and(mc_perm_ok,mc_lshape_ok)
  mc_pair_b:bool = bool.and(mc_lstrides_ok,mc_rshape_ok)
  mc_pair_c:bool = bool.and(mc_rstrides_ok,mc_shape_ok)
  mc_ranks_ok:bool = bool.and(mc_left_rank_ok,mc_right_rank_ok)
  mc_first_four:bool = bool.and(mc_pair_a,mc_pair_b)
  mc_last_two:bool = bool.and(mc_pair_c,mc_ranks_ok)
  mc_all:bool = bool.and(mc_first_four,mc_last_two)
  mc_selected_perm:u64 = select(mc_all,mc_perm,sp_perm)
  mc_selected_lshape:u64 = select(mc_all,mc_lshape,left_shape)
  mc_selected_lstrides:u64 = select(mc_all,mc_lstrides,left_strides)
  mc_selected_rshape:u64 = select(mc_all,mc_rshape,right_shape)
  mc_selected_rstrides:u64 = select(mc_all,mc_rstrides,right_strides)
  mc_selected_shape:u64 = select(mc_all,mc_shape,sp_shape)
  jump position(sp_s,left_rank,mc_selected_lshape,mc_selected_lstrides,right_rank,mc_selected_rshape,mc_selected_rstrides,sp_rank,mc_selected_shape,mc_selected_perm,sp_position,shared_bytes_snapshot)
'''

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return {"bytes":len(raw), "sha256":hashlib.sha256(raw).hexdigest(), "git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def functions(text):
    rows=list(FUNCTION.finditer(text));result={m.group(1):m.group(0) for m in rows}
    need(len(result)==len(rows),"unique complete function bodies")
    return result

def check_ssa(M, text):
    f=M.parse(text.strip());seen=set()
    need(f["params"]==f["blocks"][f["entry"]]["params"],"exact entry names types and order")
    need(len(f["params"])<=16 and len(f["returns"])<=3 and len(f["blocks"])<=256,"original signature and per-function block caps")
    for label,b in f["blocks"].items():
        need(len(b["params"])<=16,"original block parameter cap")
        scope=dict(b["params"])
        need(len(scope)==len(b["params"]),"unique block names")
        for name in scope:
            need(name not in seen,"global SSA block parameter identity");seen.add(name)
        for inst in b["code"]:
            if inst[0]=="op":
                for name in inst[3]:need(name in scope,"operation operand in actual block scope")
                for name,typ in inst[1]:
                    need(name not in seen,"global SSA operation name");seen.add(name);scope[name]=typ
            elif inst[0]=="jump":
                need(inst[1] in f["blocks"],"complete jump destination")
                actual=[scope[x]for x in inst[2]];formal=[t for n,t in f["blocks"][inst[1]]["params"]]
                need(actual==formal,"exact jump types and arity")
            elif inst[0]=="branch":
                need(scope[inst[1]]=="bool","actual branch condition")
                for target,names in ((inst[2],inst[3]),(inst[4],inst[5])):
                    need([scope[x]for x in names]==[t for n,t in f["blocks"][target]["params"]],"exact branch types and arity")
            elif inst[0]=="ret":need([scope[x]for x in inst[1]]==f["returns"],"exact return types")
    return f

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for k in ("package","vm","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args();need(not a.output.exists(),"new source identity")
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
    started=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True)
    raw=(a.package/RUNTIME_PATH).read_bytes();unit=(a.package/UNIT_PATH).read_bytes();vm_raw=a.vm.read_bytes()
    need((len(raw),pin(raw)["sha256"])==OLD_RUNTIME,"exact af72 parent runtime")
    need((len(unit),pin(unit)["sha256"])==OLD_UNIT,"exact final96 parent unit")
    need(len(vm_raw)==7092 and pin(vm_raw)["git_blob_sha"]=="be8f6ebdd2f7eed5d037abc773f4ba2374912f0e","whole fixed original VM")
    M=types.ModuleType("_original_parser_only");exec(compile(vm_raw,str(a.vm),"exec"),M.__dict__)
    original=functions(raw.decode());old=original[PERMUTATION]
    need(len(original)==4524 and HELPER not in original and old.count(OLD_EDGE)==1,"complete parent population and exact snapshot edge")
    new=old.replace(OLD_EDGE,NEW_EDGE);need(new.replace(NEW_EDGE,OLD_EDGE)==old,"whole inverse of sole original body")
    check_ssa(M,new);check_ssa(M,NEW_HELPER)
    candidate=raw.decode().replace(old,new)+NEW_HELPER+"\n"
    candidate_defs=functions(candidate)
    need(len(candidate_defs)==4525 and set(candidate_defs)==set(original)|{HELPER},"all new complete definitions")
    need(all(candidate_defs[n]==t for n,t in original.items() if n!=PERMUTATION),"all4523 other complete parent bodies unchanged")
    need(candidate.removesuffix(NEW_HELPER+"\n").replace(new,old)==raw.decode(),"complete runtime inverse")
    utext=unit.decode();need(utext.count(old)==1 and "fn object_address(" not in utext,"exact original unit and no existing import")
    export_line=utext.splitlines(keepends=True)[1];need(export_line.startswith("exports(")and export_line.endswith(")\n"),"whole original exports")
    next_export=export_line[:-2]+","+HELPER+")\n"
    declaration=original["object_address"].splitlines()[0].rsplit(" entry(",1)[0]+" external()\n"
    unit_candidate=utext.replace(export_line,next_export).replace(old,new)
    insert=unit_candidate.index("\n",unit_candidate.index("exports("))+1
    unit_candidate=unit_candidate[:insert]+declaration+unit_candidate[insert:]+NEW_HELPER+"\n"
    inverse=unit_candidate.removesuffix(NEW_HELPER+"\n").replace(declaration,"",1).replace(next_export,export_line,1).replace(new,old)
    need(inverse==utext,"complete unit/export/import inverse")
    # Every call reachable from comparison or write is retained in full; no host primitive cut.
    roots=["r56_sgd_rankn_shared_cached_compare_v4","putw",HELPER]
    closure={};pending=list(roots)
    while pending:
        name=pending.pop()
        if name in closure:continue
        text=candidate_defs[name];parsed=check_ssa(M,text);closure[name]=text
        for block in parsed["blocks"].values():
            for inst in block["code"]:
                if inst[0]=="op"and inst[2]=="call":pending.append(inst[4]["function"])
    writes={}
    for name,text in closure.items():
        f=M.parse(text.strip());rows=[]
        for label,block in f["blocks"].items():
            for i,inst in enumerate(block["code"]):
                if inst[0]=="op"and inst[2] in ("buffer.store","buffer.fill_range","buffer.copy_range"):rows.append({"block":label,"index":i,"instruction":inst})
        if rows:writes[name]=rows
    need(set(writes)=={"putw"} and len(writes["putw"])==1,"complete comparison/guard/write closure only original putw writes")
    relation={"schema":"heptatorch.private-SGD-guarded-metadata-address-source.v1","parent_runtime":pin(raw),"new_runtime":pin(candidate.encode()),"old_unit":pin(unit),"new_unit":pin(unit_candidate.encode()),"before_function":old,"after_function":new,"new_helper":NEW_HELPER,"snapshot_before":OLD_EDGE,"snapshot_after":NEW_EDGE,"old_exports":export_line,"new_exports":next_export,"new_existing_provider_import":declaration,"whole_runtime_inverse":True,"whole_unit_inverse":True,"other4523_bodies_equal":True,"original4524_ABI_unchanged":True,"closure":closure,"writes":writes,"guard_scope":{"u64_and_usize_bits":64,"maximum_rank":64,"capacity_word_half_open":[139280,139288],"only_addresses_cached":True,"metadata_values_still_loaded_at_every_original_comparison":True,"all_six_original_addresses_selected_if_any_guard_fails":True,"metadata_and_permutation_alias_is_not_excluded":True},"native_executed":False,"source_VM_executed":False,"runtime_qualification":False,"full_SOURCE_admission":None,"Core":False}
    files={"runtime.hepta":candidate.encode(),"unit24.hepta":unit_candidate.encode(),"BEFORE_PERMUTATION.hepta":old.encode(),"AFTER_PERMUTATION.hepta":new.encode(),"GUARDED_METADATA_ADDRESS.hepta":NEW_HELPER.encode(),"COMPLETE_SOURCE_RELATION.json":enc(relation),"COMPLETE_COMPARISON_AND_WRITE_CLOSURE.json":enc(closure)}
    rows={}
    for name,b in files.items():
        target=a.output/name
        with target.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
        need(target.read_bytes()==b,"whole output readback");rows[name]=pin(b)
    need((a.package/RUNTIME_PATH).read_bytes()==raw and(a.package/UNIT_PATH).read_bytes()==unit and a.vm.read_bytes()==vm_raw,"complete original inputs stable")
    report={"status":"PASS_SOURCE_ONLY_GUARDED_METADATA_ADDRESS_CANDIDATE","files":rows,"complete_functions":4525,"unit_definitions":97,"unit_imports":90,"maximum_block_parameters":max(len(b["params"])for t in [new,NEW_HELPER]for b in M.parse(t.strip())["blocks"].values()),"full_original14_gate_executed":False,"CPU_seconds":time.process_time()-cpu,"elapsed_seconds":time.monotonic()-started,"original_limits":{"CPU":10,"wall":15,"AS":268435456,"nice":19},"source_VM_executed":False,"native_executed":False,"runtime_qualification":False,"full_SOURCE_admission":None}
    need(report["CPU_seconds"]<=10 and report["elapsed_seconds"]<=15,"actual source preparation resource bounds")
    report_raw=enc(report);(a.output/"REPORT.json").write_bytes(report_raw);print(json.dumps({"status":report["status"],"report":pin(report_raw),"runtime":rows["runtime.hepta"],"unit":rows["unit24.hepta"],"CPU_seconds":report["CPU_seconds"],"elapsed_seconds":report["elapsed_seconds"]},sort_keys=True),flush=True)
    return 0

if __name__=="__main__":raise SystemExit(main())
