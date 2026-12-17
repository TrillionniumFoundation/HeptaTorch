#!/usr/bin/env python3
"""Extend typed direct-view clone capacity after verifying its existing write paths."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

PARENT_SHA256 = "35c5a04b8fa46cdb5536ce89c092a426b11410713fe3a7e74a0aa5cfefdcab46"
PARENT_FUNCTIONS = 2813
FUNCTIONS = 2815
LIMIT = 262144
FUNCTION = re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL = re.compile(r'"function"\s*:\s*"([^"]+)"')
CHANGES = {
    "typedview2765_view_valid":"typedcapacity2813_previous_view_valid",
    "typedclone2711_core_structure":"typedcapacity2813_previous_clone_core",
}

def need(ok,message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    if isinstance(raw,str):
        raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def functions(source,count):
    rows=list(FUNCTION.finditer(source))
    bodies={row[1]:row[0] for row in rows}
    need(len(rows)==len(bodies)==len(re.findall(r"^fn ",source,re.M))==count,"whole unique function population")
    return bodies

def rename(body,before,after):
    marker="fn "+before+"("
    need(body.startswith(marker) and body.count(marker)==1,"exact full old function declaration")
    return body.replace(marker,"fn "+after+"(",1)

def graph(bodies):
    edges={name:set(CALL.findall(body)) for name,body in bodies.items()}
    active=set();done=set()
    def visit(name):
        need(name not in active,"native call cycle: "+name)
        if name in done:
            return
        active.add(name)
        for target in sorted(edges[name]&bodies.keys()):
            visit(target)
        active.remove(name);done.add(name)
    for name in sorted(bodies):
        visit(name)
    return set().union(*edges.values())-bodies.keys()

def capacity_audit(bodies):
    required={
      "rankn_clone_ad_allocate":['"function":"rankn_i64_binary_count"','"function":"rankn_make_descriptor"'],
      "rankn_i64_binary_count":['limit:u64 = const() {"value":16777216}','maximum_factor:u64 = int.div.checked(limit,fa_count)',
                                'bounded:bool = compare.le(fa_size,maximum_factor)'],
      "rankn_make_descriptor":['v14:u64 = int.mul.wrap(storage_g13,width_g13)',
                               'v15:u64 = call(s_g13,v14) {"function":"alloc"}',
                               'v78:u64 = int.mul.wrap(storage_g74,width_g74)',
                               'v79:bool = compare.eq(v77,v78)'],
      "alloc":['"function":"storage_capacity"','"function":"so_extent_allocate"','"function":"so_align16"'],
      "storage_capacity":['{"value":1073741824}','{"value":65536}','"function":"so_extent_room"',
                           'v116:u64 = int.sub.wrap(v115,v104)','v117:bool = compare.gt(v114,v116)'],
      "so_align16":['{"value":15}','{"value":18446744073709551600}'],
      "so_extent_allocate":['v38:bool = compare.ge(v37,v25)','v72:u64 = int.sub.wrap(v65,v61)'],
      "rankn_clone_common_fill":['more:bool = compare.lt(lo_index,lo_count)',
                                 '"function":"rankn_checked_linear_offset"',
                                 '"function":"rankn_clone_common_store"'],
      "rankn_clone_common_store":['"function":"rankn_checked_linear_offset"','"function":"typed_store"'],
      "rankn_clone_common_available":['bounded:bool = compare.le(offset,length)',
                                      'remaining:u64 = int.sub.wrap(ca_length,ca_offset)',
                                      'available:u64 = int.div.checked(remaining,ca_width)'],
      "rankn_checked_linear_offset":['remaining:u64 = int.sub.wrap(vmax,vo)',
                                     'stride_limit:u64 = int.div.checked(remaining,vcoord)',
                                     'outside:bool = compare.gt(vstride,stride_limit)',
                                     'in_range:bool = compare.eq(fi,zero_f)'],
      "typedclone2711_retained_allocate":['"function":"rankn_make_descriptor"',
                                          'v8:u64 = int.mul.wrap(v2,v7)',
                                          'v24:u64 = call(prepare_s,typed_dtype,prepare_rank,prepare_count,prepare_count,v23,prepare_geometry,v14,v23)'],
      "typedclone2711_retained_fill":['"function":"rankn_clone_common_fill"','"function":"rankn_half_arithmetic_fill"'],
      "rankn_half_arithmetic_fill":['more:bool = compare.lt(lo_index,lo_count)','"function":"rankn_half_unary_store"'],
      "typedclone2711_header":['"function":"typedinline2757_previous_header"','"function":"typedinline2757_header"'],
      "typedinline2757_header":['{"value":5}','{"value":6}','av18:bool = bool.or(av15,av17)'],
      "typedclone2711_core_structure":['"function":"typedclone2711_header"',
                                      'v264:u64 = const() {"value":4096}',
                                      'v265:bool = compare.le(v263,v264)'],
      "typedview2765_view_valid":['"function":"typedview2765_view_structure"',
                                 'v11:u64 = const() {"value":4096}',
                                 'v12:bool = compare.le(v7,v11)'],
    }
    for name,fragments in required.items():
        for fragment in fragments:
            need(fragment in bodies[name],"exact audited write-path expression: "+name+" "+fragment)
    need(LIMIT*2==524288 and LIMIT*2+15<(1<<64),"selected two-byte storage multiplication and alignment cannot wrap")
    need(64+64*16==1088,"maximum geometry buffer size")
    need(LIMIT<=16777216 and LIMIT*2<=1073741824,"checked shape and physical byte allocation bounds")
    return dict(status="PASS_EXACT_EXISTING_WRITE_PATH_CAPACITY_ANALYSIS_ONLY",
        selected_storage_dtypes=[5,6],element_bytes=2,old_elements=4096,new_elements=LIMIT,
        max_selected_storage_bytes=LIMIT*2,max_rank_geometry_bytes=1088,
        shape_product_hard_limit=16777216,storage_byte_hard_limit=1073741824,storage_slot_hard_limit=65536,
        max_new_count_times_width_cannot_wrap_u64=True,
        clone_and_retained_gradient_allocate_exact_count_times_dtype_width=True,
        actual_storage_length_equals_requested_bytes=True,
        extent_allocation_and_every_source_destination_offset_keep_existing_bounds=True,
        clone_and_retained_fill_use_u64_index_less_than_count=True,
        all_numeric_kernels_and_storage_allocator_bodies_unchanged=True,
        all_other_4096_constants_unchanged=True,
        audited_functions={name:pin(bodies[name]) for name in required},
        numerical_qualification_added=False)

def compose(parent):
    parent=Path(parent)
    raw=parent.read_bytes()
    need(pin(raw)["sha256"]==PARENT_SHA256,"entire fixed2813 parent")
    source=raw.decode()
    old=functions(source,PARENT_FUNCTIONS)
    audit=capacity_audit(old)
    changed={};added={}
    for name,alias in CHANGES.items():
        need(alias not in old,"fresh capacity source alias")
        body=old[name]
        need(body.count('{"value":4096}')==1,"one exact selected count bound")
        changed[name]=body.replace('{"value":4096}','{"value":262144}',1)
        added[alias]=rename(body,name,alias)
        need(changed[name].replace('{"value":262144}','{"value":4096}',1)==body,
             "only one selected element-domain constant changes")
    combined=FUNCTION.sub(lambda m:changed.get(m[1],m[0]),source)+"".join(added.values())
    new=functions(combined,FUNCTIONS)
    for name,body in old.items():
        need(new[name]==changed.get(name,body),"every complete parent body accounted for")
    restored=FUNCTION.sub(lambda m:"" if m[1] in added else old[m[1]],combined)
    need(restored==source,"entire parent inverse including all nonfunction bytes")
    for name,alias in CHANGES.items():
        need(rename(new[alias],alias,name)==old[name],"complete independent old-body alias inverse")
    need(graph(new)==graph(old),"same external calls and acyclic full native graph")
    checker_path=Path(__file__).with_name("basis-source-checker.py")
    checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)["sha256"]=="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7",
         "whole original SSA checker")
    spec=importlib.util.spec_from_file_location("typed_capacity2813_original_checker",checker_path)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for name,body in new.items():
        checker.check_function(name,body.encode())
    need(parent.read_bytes()==raw and checker_path.read_bytes()==checker_raw,"all exact source inputs unchanged")
    report=dict(schema="heptatorch.typed-clone-capacity2815.source.v1",
        status="PASS_COMPLETE_TYPED_CLONE_CAPACITY2813_SOURCE_INVERSE",parent=pin(raw),source=pin(combined),
        parent_functions=PARENT_FUNCTIONS,functions=FUNCTIONS,changed_functions=list(CHANGES),
        added_functions=list(added),unchanged_parent_functions=PARENT_FUNCTIONS-2,
        complete_parent_source_inverse=True,independent_full_old_body_alias_inverses=True,
        exactly_two_selected_element_limit_constants_changed=True,
        all_other_4096_constants_and_all_non_count_numeric_and_owner_predicates_unchanged=True,
        all_function_SSA_and_block_arities_checked=True,native_call_graph_acyclic=True,
        source_checker=pin(checker_raw),capacity_audit=audit,
        native_executed=False,Torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    return combined.encode(),report

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--parent",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    raw,report=compose(a.parent.resolve(strict=True))
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(raw)
    (a.output/"source-admission.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({key:report[key] for key in ("status","functions","source")}))

if __name__=="__main__":
    main()
