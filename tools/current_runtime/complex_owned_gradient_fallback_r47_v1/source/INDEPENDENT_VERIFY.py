"""Independent complete body, block, mode-0 bridge and import proof."""
import hashlib,re
def pin(s):
    b=s.encode("ascii")if isinstance(s,str)else s
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def blocks(s):
    ms=list(re.finditer(r"(?m)^block (\w+)\([^\n]*\)\n",s))
    return {m[1]:s[m.start():ms[i+1].start()if i+1<len(ms)else s.rindex("end\n")]for i,m in enumerate(ms)}
def count(s):return {"instructions":s.count(" = "),"blocks":len(blocks(s)),"calls":s.count(" = call(")}
def verify(S):
    base,before,after=(S[n]for n in("whole_base","whole_before","whole_after"))
    assert pin(base)==S["base"]=={"bytes":20776,"sha256":"67525a6561bf7a2d2510cfb85df3a4fcf4817e9d1938474a3caa2583ef267af2"}
    assert pin(before)==S["before"]=={"bytes":20958,"sha256":"ac7f97c6bb9e90a588cdd9ba89d09cd4dc35edd7b57fdf16582f4685e9f17875"}
    assert pin(after)==S["after"]=={"bytes":24868,"sha256":"bcb88fc88468c99fafe5aa13a06c9eac0dfa0c9fe4073bec4da320adc0dd7e80"}
    a,b=S["frozen_mode7"]["exact_edits"][0]
    c,d=S["exact_edits"][0]
    assert base.count(a)==1 and before.count(b)==1 and base.replace(a,b,1)==before and before.replace(b,a,1)==base
    assert before.count(c)==1 and after.count(d)==1 and before.replace(c,d,1)==after and after.replace(d,c,1)==before
    B,A=blocks(before),blocks(after)
    assert [n for n in B if B[n]!=A[n]]==["complex_leaf_query_validate"]
    assert [n for n in A if n not in B]==["cast_query_opcode","cast_query_bound","cast_query_walk","cast_query_kind","cast_query_leaf","cast_query_parent","cast_query_graph","cast_query_restore"]
    assert all(B[n]==A[n]for n in B if n!="complex_leaf_query_validate")
    assert base.splitlines()[0]==before.splitlines()[0]==after.splitlines()[0]
    assert count(base)=={"instructions":307,"blocks":35,"calls":35}
    assert count(before)=={"instructions":310,"blocks":35,"calls":35}
    assert count(after)=={"instructions":355,"blocks":43,"calls":43}
    assert '  cav_mode:u64 = const() {"value":0}\n' in A["complex_leaf_query_validate"]
    assert '  cav_valid:u64 = call(cavs,cavn,cav_mode) {"function":"complex_ad_query_r46_v1"}\n' in A["complex_leaf_query_validate"]
    assert '  cg_state:u64 = call(cgs,cgn) {"function":"normalization_cast_graph_r46_v1"}\n' in A["cast_query_graph"]
    assert '  cg_two:u64 = const() {"value":2}\n' in A["cast_query_graph"]
    assert '  cg_valid:bool = compare.eq(cg_state,cg_two)\n' in A["cast_query_graph"]
    assert S["scope"]["allowed_opcodes"]==[91,93,94,57]
    expected_imports=[['fn complex_ad_graph_state_r46_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) external()\n','fn normalization_cast_graph_r46_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) external()\n']]
    assert S["owner_import_edits"]==expected_imports
    assert '{"function":"complex_ad_graph_state_r46_v1"}'not in after
    assert before.count('{"function":"complex_ad_graph_state_r46_v1"}')==1
    Q=S["mode0_bridge"]["whole"]
    assert pin(Q)==S["mode0_bridge"]["pin"]=={"bytes":2929,"sha256":"e92942ab338bbc04683d890e03d716e779e37ec7b8df3dc8ba0004fa44d9ba5d"}
    qb=blocks(Q)
    assert qb["start"]==('block start(s:mutbuf,node:u64,mode:u64)\n'
        '  v1:u64 = call(s,node) {"function":"complex_ad_graph_state_r46_v1"}\n'
        '  v2:u64 = const() {"value":0}\n'
        '  v3:bool = compare.eq(mode,v2)\n'
        '  branch v3 validation(v1) query(s,node,mode,v1)\n')
    assert qb["validation"]=='block validation(v4:u64)\n  ret(v4)\n'
    G=S["strict_graph"]["whole"]
    assert pin(G)==S["strict_graph"]["pin"]=={"bytes":1964,"sha256":"2185f763fca144cc89f861be2b2dc14bba05ed22c4605e7a7b332da0bfbee7ab"}
    assert S["strict_graph"]["accepted_value"]==2
    assert S["expected_delta"]=={"functions":0,"blocks":8,"instructions":45,"call_instructions":8,"imports":0,"external_calls":8}
    assert S["cumulative_delta"]=={"functions":0,"blocks":8,"instructions":48,"call_instructions":8,"imports":0,"external_calls":8}
    assert S["scope"]["excluded_diagnostic_boundaries"]==[64,65]
    assert S["scope"]["accepted_error_before"]==S["scope"]["accepted_error_after"]==0
    for name,needle in(
        ("cast_query_bound",'cb_limit:u64 = call(cbs,cb_eight) {"function":"getw"}'),
        ("cast_query_walk",'cw_valid:bool = bool.and(cw_positive,cw_inside)'),
        ("cast_query_kind",'ck_boundary:bool = bool.or(ck_first,ck_second)'),
        ("cast_query_leaf",'cl_leaf:bool = compare.eq(clkind,cl_zero)'),
        ("cast_query_parent",'cp_prior:bool = compare.lt(cp_parent,cpitem)'),
        ("cast_query_graph",'cg_accepted:bool = bool.and(cg_valid,cg_clear)'),
        ("cast_query_restore",'cr_restored:u64 = call(cr_s,cr_zero,cr_error) {"function":"putw"}')):
        assert needle in A[name]
    assert 'cg_error_before:u64 = call(cgs,cg_zero) {"function":"getw"}' in A["cast_query_graph"]
    assert 'cg_error_after:u64 = call(cgs,cg_zero) {"function":"getw"}' in A["cast_query_graph"]
    assert A["cast_query_graph"].index("cg_error_before:")<A["cast_query_graph"].index("cg_state:")<A["cast_query_graph"].index("cg_error_after:")
    assert A["cast_query_restore"].endswith("  jump reject(cr_o,cr_s,cr_at,cr_op)\n")
    assert before.count('{"function":"putw"}')+1==after.count('{"function":"putw"}')
    names=set(re.findall(r"(?m)^  (\w+):",after))
    assert len(names)==len(re.findall(r"(?m)^  (\w+):",after))
    return {"status":"PASS_TWO_STAGE_EXACT_REFUSAL_AND_MODE0_BRIDGE_SOURCE_PROOF_ONLY",
        "base":S["base"],"mode7":S["before"],"after":S["after"],
        "changed_blocks":["complex_leaf_query_validate"],"added_blocks":["cast_query_opcode","cast_query_bound","cast_query_walk","cast_query_kind","cast_query_leaf","cast_query_parent","cast_query_graph","cast_query_restore"],
        "unchanged_mode7_blocks":34,"opcode_whitelist":[91,93,94,57],"accepted_strict_graph_value":2,
        "mode0_bridge":"one original complex_ad_graph_state call; original result returned unchanged; no other effects",
        "owner_import_substitution":expected_imports,"static_calls_before":35,"static_calls_after":43,
        "query_body_unchanged":S["unchanged_query"],"source_gate":None,"cold":None,"native":None}
