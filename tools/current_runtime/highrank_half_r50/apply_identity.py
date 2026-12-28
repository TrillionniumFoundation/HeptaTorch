#!/usr/bin/env python3
"""Experimental strict public rank-N half identity-gradient integration."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("_h50_stable_native", HERE / "apply_native.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)

PINS = {
 "rankn_descriptor_valid": "d2d7c53bb2a476c06b3a736b81df67f445e8b1212de94d59bfad9c8c8b357777",
 "gradient_get_public": "a01e6e69e7459f5fea3e4297849f6a9d039b8a6c5b7cc194048368e92a6c9693",
 "typedclone2711_backward": "6be30c73446f7bdf2ff64d257c491d113a1df0f207551682dd4daab2f131d9ab",
 "normalization_cast_maybe_direct_r46_v1": "320ddcdea1eef07af3d79251989a91c65d73930b9b7b9985828b22afa6e294b3",
 "state_header": "e80bf0ae4d012e74d228a65487e9f07e764687b890535b880e5dae567f7f2030",
 "halfclone2806_global_dtype_audit": "4bd6a72d30877748152af7ce1f422ace517e798f8ddadd107476e5d2dd30c226",
 "gradient_shape_matches": "de2b8b126b4541084ca10d3fcd84d93c48a10191963aa913eb4b299d3dbecafd",
}

def once(raw, before, after):
    core.need(raw.count(before) == 1, "exact patch location")
    result = raw.replace(before, after, 1)
    core.need(result.replace(after, before, 1) == raw, "patch inverse")
    return result

def transform(name, raw):
    core.need(core.pin(raw)["sha256"] == PINS[name], "identity function preimage: " + name)
    if name == "rankn_descriptor_valid":
        before = b"  branch h50_ok h50_leaf_select(h50_vs,h50_vn,h50_old) cast_ad_done(h50_old)\n"
        after = b'''  branch h50_ok h50_leaf_select(h50_vs,h50_vn,h50_old) h51_bound_validate(h50_vs,h50_vn,h50_old)
block h51_bound_validate(h51_bs:mutbuf,h51_bn:u64,h51_old:u64)
  h51_valid:u64 = call(h51_bs,h51_bn) {"function":"ua2077_u1542_rankn_adview_base_valid"}
  h51_one:u64 = const() {"value":1}
  h51_ok:bool = compare.eq(h51_valid,h51_one)
  branch h51_ok h50_leaf_select(h51_bs,h51_bn,h51_old) cast_ad_done(h51_old)
'''
        return once(raw, before, after)
    if name == "gradient_get_public":
        before = b"  branch h50_eokay zero() complex_type(h50_es,h50_eh,h50_en,h50_edt)\n"
        after = b'''  branch h50_eokay zero() h51_bound_gradient(h50_es,h50_eh,h50_en,h50_edt,h50_ehistory,h50_eroot,h50_eflag,h50_ebound)
block h51_bound_gradient(h51_gs:mutbuf,h51_gh:u64,h51_gn:u64,h51_gdt:u64,h51_history:u64,h51_root:u64,h51_flag:u64,h51_bound:u64)
  h51_gzero:u64 = const() {"value":0}
  h51_gone:u64 = const() {"value":1}
  h51_history_empty:bool = compare.eq(h51_history,h51_gzero)
  h51_self:bool = compare.eq(h51_root,h51_gn)
  h51_bound_flag:bool = compare.eq(h51_flag,h51_gone)
  h51_present:bool = compare.ne(h51_bound,h51_gzero)
  h51_leaf:bool = bool.and(h51_history_empty,h51_self)
  h51_bound_leaf:bool = bool.and(h51_leaf,h51_bound_flag)
  h51_selected:bool = bool.and(h51_bound_leaf,h51_present)
  branch h51_selected h51_get_bound(h51_gs,h51_gn) complex_type(h51_gs,h51_gh,h51_gn,h51_gdt)
block h51_get_bound(h51_qs:mutbuf,h51_qn:u64)
  h51_gradient:u64 = call(h51_qs,h51_qn) {"function":"typed_autograd217_grad_get"}
  ret(h51_gradient)
'''
        return once(raw, before, after)
    if name == "typedclone2711_backward":
        before = b'''  v3:bool = compare.eq(v1,v2)
  v5:bool = compare.le(start_retain,v2)
'''
        after = b'''  h51_copy:bool = compare.eq(v1,v2)
  h51_leaf:u64 = call(start_s,start_node) {"function":"typedclone2711_leaf_valid"}
  h51_leaf_ok:bool = compare.eq(h51_leaf,v2)
  v3:bool = bool.or(h51_copy,h51_leaf_ok)
  v5:bool = compare.le(start_retain,v2)
'''
        return once(raw, before, after)
    if name == "normalization_cast_maybe_direct_r46_v1":
        before = b"  branch hok selected(hs,hn,hseed,hretain) previous()\n"
        after = b'''  branch hok selected(hs,hn,hseed,hretain) h51_leaf_check(hs,hn,hseed,hretain)
block h51_leaf_check(h51_ls:mutbuf,h51_ln:u64,h51_seedhandle:u64,h51_retain:u64)
  h51_leaf_valid:u64 = call(h51_ls,h51_ln) {"function":"typedclone2711_leaf_valid"}
  h51_lone:u64 = const() {"value":1}
  h51_lvalid:bool = compare.eq(h51_leaf_valid,h51_lone)
  branch h51_lvalid h51_leaf_select(h51_ls,h51_ln,h51_seedhandle,h51_retain) previous()
block h51_leaf_select(h51_ss:mutbuf,h51_sn:u64,h51_sh:u64,h51_sr:u64)
  h51_sp:u64 = call(h51_ss,h51_sn) {"function":"dptr"}
  h51_rank:u64 = call(h51_ss,h51_sp) {"function":"getw"}
  h51_type_offset:u64 = const() {"value":576}
  h51_type_at:u64 = int.add.wrap(h51_sp,h51_type_offset)
  h51_dtype:u64 = call(h51_ss,h51_type_at) {"function":"getw"}
  h51_four:u64 = const() {"value":4}
  h51_five:u64 = const() {"value":5}
  h51_six:u64 = const() {"value":6}
  h51_szero:u64 = const() {"value":0}
  h51_highrank:bool = compare.gt(h51_rank,h51_four)
  h51_f16:bool = compare.eq(h51_dtype,h51_five)
  h51_bf16:bool = compare.eq(h51_dtype,h51_six)
  h51_half:bool = bool.or(h51_f16,h51_bf16)
  h51_explicit:bool = compare.ne(h51_sh,h51_szero)
  h51_typed_rank:bool = bool.and(h51_half,h51_highrank)
  h51_selected:bool = bool.and(h51_typed_rank,h51_explicit)
  branch h51_selected h51_seed_lookup(h51_ss,h51_sn,h51_sh,h51_sr) previous()
block h51_seed_lookup(h51_gs:mutbuf,h51_gn:u64,h51_gh:u64,h51_gr:u64)
  h51_seed:u64 = call(h51_gs,h51_gh) {"function":"rankn_previous_public_node"}
  h51_gzero:u64 = const() {"value":0}
  h51_found:bool = compare.ne(h51_seed,h51_gzero)
  branch h51_found h51_backward(h51_gs,h51_gn,h51_seed,h51_gr) h51_failed()
block h51_backward(h51_as:mutbuf,h51_an:u64,h51_ag:u64,h51_ar:u64)
  h51_result:u64 = call(h51_as,h51_an,h51_ag,h51_ar) {"function":"typedclone2711_backward"}
  ret(h51_result)
block h51_failed()
  h51_failure:u64 = const() {"value":0}
  ret(h51_failure)
'''
        return once(raw, before, after)
    if name == "state_header":
        return once(raw,
          b'  dtype:u64 = call(ds) {"function":"runtime_default_scalar_dtype_get"}\n',
          b'  h51_default_dtype_offset:u64 = const() {"value":4072}\n  dtype:u64 = call(ds,h51_default_dtype_offset) {"function":"getw"}\n')
    if name == "gradient_shape_matches":
        before = b'  branch v15 chain(v10,v11,v12) ieee(v10,v11,v12)\n'
        after = b'''  branch v15 chain(v10,v11,v12) h51_shape_select(v10,v11,v12)
block h51_shape_select(h51_ss:mutbuf,h51_left:u64,h51_right:u64)
  h51_sp:u64 = call(h51_ss,h51_left) {"function":"dptr"}
  h51_rank:u64 = call(h51_ss,h51_sp) {"function":"getw"}
  h51_dtype_offset:u64 = const() {"value":576}
  h51_dtype_at:u64 = int.add.wrap(h51_sp,h51_dtype_offset)
  h51_dtype:u64 = call(h51_ss,h51_dtype_at) {"function":"getw"}
  h51_four:u64 = const() {"value":4}
  h51_five:u64 = const() {"value":5}
  h51_six:u64 = const() {"value":6}
  h51_extended:bool = compare.gt(h51_rank,h51_four)
  h51_float16:bool = compare.eq(h51_dtype,h51_five)
  h51_bfloat16:bool = compare.eq(h51_dtype,h51_six)
  h51_half:bool = bool.or(h51_float16,h51_bfloat16)
  h51_selected:bool = bool.and(h51_extended,h51_half)
  branch h51_selected chain(h51_ss,h51_left,h51_right) ieee(h51_ss,h51_left,h51_right)
'''
        return once(raw,before,after)
    if name == "halfclone2806_global_dtype_audit":
        before = b'  branch hca_good half_cast_admitted(v78,v79,v80,v81) half_cast_prior(v78,v79,v80,v81)\n'
        after = b'''  branch hca_good half_cast_admitted(v78,v79,v80,v81) h51_audit_bound_select(v78,v79,v80,v81)
block h51_audit_bound_select(h51_as:mutbuf,h51_status:u64,h51_index:u64,h51_pointer:u64)
  h51_arank:u64 = call(h51_as,h51_pointer) {"function":"r43_local_getw_scan3920v1_11"}
  h51_adt_offset:u64 = const() {"value":576}
  h51_adt_at:u64 = int.add.wrap(h51_pointer,h51_adt_offset)
  h51_adt:u64 = call(h51_as,h51_adt_at) {"function":"r43_local_getw_scan3920v1_11"}
  h51_abound_offset:u64 = const() {"value":384}
  h51_abound_at:u64 = int.add.wrap(h51_pointer,h51_abound_offset)
  h51_abound:u64 = call(h51_as,h51_abound_at) {"function":"r43_local_getw_scan3920v1_11"}
  h51_azero:u64 = const() {"value":0}
  h51_afour:u64 = const() {"value":4}
  h51_afive:u64 = const() {"value":5}
  h51_asix:u64 = const() {"value":6}
  h51_ahigh:bool = compare.gt(h51_arank,h51_afour)
  h51_ahalf:bool = compare.eq(h51_adt,h51_afive)
  h51_abfloat:bool = compare.eq(h51_adt,h51_asix)
  h51_atype:bool = bool.or(h51_ahalf,h51_abfloat)
  h51_arank_type:bool = bool.and(h51_ahigh,h51_atype)
  h51_apresent:bool = compare.ne(h51_abound,h51_azero)
  h51_aselected:bool = bool.and(h51_arank_type,h51_apresent)
  branch h51_aselected h51_audit_bound_validate(h51_as,h51_status,h51_index,h51_pointer) half_cast_prior(h51_as,h51_status,h51_index,h51_pointer)
block h51_audit_bound_validate(h51_avs:mutbuf,h51_avstatus:u64,h51_avindex:u64,h51_avpointer:u64)
  h51_avvalid:u64 = call(h51_avs,h51_avindex) {"function":"ua2077_u1542_rankn_adview_base_valid"}
  h51_avone:u64 = const() {"value":1}
  h51_avaccept:bool = compare.eq(h51_avvalid,h51_avone)
  branch h51_avaccept half_cast_admitted(h51_avs,h51_avstatus,h51_avindex,h51_avpointer) half_cast_prior(h51_avs,h51_avstatus,h51_avindex,h51_avpointer)
'''
        return once(raw,before,after)
    raise ValueError(name)

def assembly(base, output):
    base, output = base.resolve(strict=True), output.absolute()
    core.need(not output.exists(), "fresh output required")
    files = {}
    for group, count in (("source82",82),("client14",14),("canonical-client14",14)):
        files[group] = {p.relative_to(base/group).as_posix(): core.read(p)
                        for p in sorted((base/group).rglob("*")) if p.is_file()}
        core.need(len(files[group]) == count, "complete input: "+group)
    before = {g:dict(v) for g,v in files.items()}
    source = files["source82"]
    builder = core.module("_h51_builder", base/"source82"/core.BUILDER,
                          core.read(base/"source82"/core.BUILDER,core.BUILDER_SHA256))
    manifest = json.loads(source[core.MANIFEST])
    runtime, units, _ = builder.check_sources(manifest,base/"source82"/core.SOURCE,core.read)
    parsed = builder.parse_source(runtime)
    # The inlined getter is exactly a constant state read through a byte-identical reader.
    d = parsed["definitions"]
    getw_tail = d["getw"].split(b"\n",1)[1]
    reader_tail = d["r43_local_getw_integration3941_partition_r40_v1"].split(b"\n",1)[1]
    core.need(getw_tail == reader_tail, "identical state-word implementation")
    core.need(d["runtime_default_scalar_dtype_get"].count(b'{"value":4072}') == 1,
              "default dtype field pin")
    changes = {}
    for name in PINS:
        body = d[name]
        result = transform(name,body)
        owner = [entry for entry, _, unit in units if name in unit["definitions"]]
        core.need(len(owner)==1, "unique function owner")
        path = core.SOURCE+"/"+owner[0]["path"]
        source[core.RUNTIME] = once(source[core.RUNTIME],body,result)
        source[path] = once(source[path],body,result)
        changes[name] = {"owner":path,"before":core.pin(body),"after":core.pin(result)}
    candidate = builder.parse_source(source[core.RUNTIME])
    # Only rebuild declarations in changed units; retain definitions and unit order.
    # Removing the one inlined getter declaration creates space under the original 256 limit.
    for path in sorted({row["owner"] for row in changes.values()}):
        old_unit = builder.parse_source(before["source82"][path],unit=True)
        names = list(old_unit["definitions"])
        imports = set(old_unit["imports"])
        calls = set()
        for name in names:
            calls.update(candidate["calls"][name])
        imports = (imports | calls) - set(names)
        if path.endswith("/scan3920v1_28.hepta"):
            core.need("runtime_default_scalar_dtype_get" not in calls, "getter import no longer used")
            imports.discard("runtime_default_scalar_dtype_get")
        first, exports = before["source82"][path].split(b"\n",2)[:2]
        declarations = []
        for name in sorted(imports):
            if name not in d:
                prior = re.findall(rb"^fn " + re.escape(name.encode()) + rb"\([^\n]+ external\(\)\n",
                                   before["source82"][path], re.M)
                core.need(len(prior) == 1, "preserved support declaration: " + name)
                declarations.append(prior[0])
                continue
            header = d[name].split(b"\n",1)[0]
            declarations.append(header[:header.index(b" entry(")] + b" external()\n")
        source[path] = first+b"\n"+exports+b"\n"+b"".join(declarations)+b"".join(
                         candidate["definitions"][n] for n in names)
        builder.parse_source(source[path],unit=True)
    core.need(candidate["signatures"] == parsed["signatures"],"unchanged ABI")
    core.need(all(candidate["definitions"][n] == body for n,body in d.items() if n not in changes),
              "unrelated definitions unchanged")
    manifest = copy.deepcopy(manifest)
    manifest["name"] = "current100_highrank_half_identity_experiment_r50"
    manifest["runtime"].update(sha256=core.pin(source[core.RUNTIME])["sha256"],
         **{k:candidate[k] for k in ("functions","blocks","instructions")})
    for unit in manifest["units"]:
        unit["sha256"] = core.pin(source[core.SOURCE+"/"+unit["path"]])["sha256"]
    source[core.MANIFEST] = core.encode(manifest)
    def bind(path, expected=None):
        raw = source[Path(path).relative_to(base/"source82").as_posix()]
        if expected:core.need(core.pin(raw)["sha256"]==expected,"candidate hash")
        return raw
    runtime, units, summary = builder.check_sources(manifest,base/"source82"/core.SOURCE,bind)
    declpath = HERE.parent/"alpha_block_capacity_source_r47_v1/original/SSA_DECLARATION_UNIQUENESS.py"
    decl = core.module("_h51_declarations",declpath,core.read(declpath,core.DECLARATIONS_SHA256))
    checked = decl.scan(builder,runtime,units)
    core.need(checked["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","SSA uniqueness")
    rows=checked["aggregate"]+[r for u in checked["units"] for r in u["functions"]]
    core.need(max(r["unique_names"] for r in rows)<=2048,"SSA limit")
    index, changed = {}, []
    output.mkdir(parents=True)
    for group, entries in files.items():
        index[group]={}
        for name, raw in entries.items():
            target=output/group/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
            index[group][name]={"before":core.pin(before[group][name]),"after":core.pin(raw)}
            if raw!=before[group][name]:changed.append(group+"/"+name)
    report={"schema":"heptatorch.highrank-half-identity.r50.v1","status":"PASS_STATIC_SOURCE_ONLY",
      "experimental":True,"base":str(base),"output":str(output),"changed_functions":changes,
      "changed_files":changed,"counts":{k:candidate[k] for k in ("functions","blocks","instructions")},
      "limits":builder.LIMITS,"source_summary":summary,"files":index,
      "maximum_ssa_names":max(r["unique_names"] for r in rows),
      "compiler_executed":False,"native_executed":False,"full_highrank196_qualification":False}
    (output/"ASSEMBLY.json").write_bytes(core.encode(report))
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--base-assembly",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    r=assembly(args.base_assembly,args.output)
    print(json.dumps({k:r[k] for k in ("status","counts","changed_files")}))
if __name__=="__main__":main()

