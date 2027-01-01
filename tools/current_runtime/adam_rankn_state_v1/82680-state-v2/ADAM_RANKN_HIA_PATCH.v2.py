#!/usr/bin/env python3
"""Three-body F32 rank5..64 state extension with guarded ordinary public moment resolution."""
import hashlib
TARGETS={
 "adam_public_state_command_r46_v1":(8935,"fffbd56c2b98dcfe5bca1a8a26671ea73cbd2900c3bbbc60d05d0f13308bc0c8"),
 "adam_public_state_bind_r46_v1":(13536,"14eb4e94d7f01e2f7aaff170c777bc2811a50efa141465bd2a25e6575330ea15"),
 "adam_public_state_tensor_r46_v1":(5200,"e56e8462943294e9e38e5f8fcbbe6b38bef30f8daf4c3cd59fa3cf526d9f3096")}
CALLEE="ranknmmad3128_shape_equal"
RESOLVER="rankn_previous_public_node"
CALLEES=(CALLEE,RESOLVER)
PUBLIC_PREFIX="block start(start_s:mutbuf,start_h:u64,start_p:u64,start_k:u64)\n  adam_pub_zero:u64 = const() {\"value\":0}\n  adam_pub_scalar:bool = compare.eq(start_k,adam_pub_zero)\n  branch adam_pub_scalar legacy(start_s,start_h,start_p,start_k) rankn_resolve(start_s,start_h,start_p,start_k)\nblock rankn_resolve(resolve_s:mutbuf,resolve_h:u64,resolve_p:u64,resolve_k:u64)\n  adam_pub_node:u64 = call(resolve_s,resolve_h) {\"function\":\"rankn_previous_public_node\"}\n  adam_pub_none:u64 = const() {\"value\":0}\n  adam_pub_live:bool = compare.ne(adam_pub_node,adam_pub_none)\n  branch adam_pub_live rankn_rank(resolve_s,resolve_h,resolve_p,resolve_k,adam_pub_node) invalid(resolve_s)\nblock rankn_rank(rank_s:mutbuf,rank_h:u64,rank_p:u64,rank_k:u64,rank_n:u64)\n  adam_pub_ptr:u64 = call(rank_s,rank_n) {\"function\":\"dptr\"}\n  adam_pub_rank:u64 = call(rank_s,adam_pub_ptr) {\"function\":\"r43_local_getw_scan3920v1_26\"}\n  adam_pub_four:u64 = const() {\"value\":4}\n  adam_pub_limit:u64 = const() {\"value\":64}\n  adam_pub_high:bool = compare.gt(adam_pub_rank,adam_pub_four)\n  adam_pub_bounded:bool = compare.le(adam_pub_rank,adam_pub_limit)\n  adam_pub_rankok:bool = bool.and(adam_pub_high,adam_pub_bounded)\n  branch adam_pub_rankok rankn_kind(rank_s,rank_h,rank_p,rank_k,rank_n,adam_pub_ptr) legacy(rank_s,rank_h,rank_p,rank_k)\nblock rankn_kind(kind_s:mutbuf,kind_h:u64,kind_p:u64,kind_k:u64,kind_n:u64,kind_ptr:u64)\n  adam_pub_kindoff:u64 = const() {\"value\":40}\n  adam_pub_kindat:u64 = int.add.wrap(kind_ptr,adam_pub_kindoff)\n  adam_pub_kind:u64 = call(kind_s,adam_pub_kindat) {\"function\":\"r43_local_getw_scan3920v1_26\"}\n  adam_pub_plain:u64 = const() {\"value\":0}\n  adam_pub_ordinary:bool = compare.eq(adam_pub_kind,adam_pub_plain)\n  branch adam_pub_ordinary rankn_type(kind_s,kind_h,kind_p,kind_k,kind_n) legacy(kind_s,kind_h,kind_p,kind_k)\nblock rankn_type(type_s:mutbuf,type_h:u64,type_p:u64,type_k:u64,type_n:u64)\n  adam_pub_dtype:u64 = call(type_s,type_n) {\"function\":\"tensor_dtype\"}\n  adam_pub_F32:u64 = const() {\"value\":0}\n  adam_pub_typeok:bool = compare.eq(adam_pub_dtype,adam_pub_F32)\n  adam_pub_distinct:bool = compare.ne(type_n,type_p)\n  adam_pub_accept:bool = bool.and(adam_pub_typeok,adam_pub_distinct)\n  branch adam_pub_accept meta(type_s,type_n,type_p,type_k) legacy(type_s,type_h,type_p,type_k)\n"
HIGH_BLOCKS='''block moment_rank(moment_rank_s:mutbuf,moment_rank_n:u64,moment_rank_p:u64,moment_rank_ptr:u64,moment_rank_r:u64)
  adam_rankn_four:u64 = const() {"value":4}
  adam_rankn_low:bool = compare.le(moment_rank_r,adam_rankn_four)
  branch adam_rankn_low moment(moment_rank_s,moment_rank_n,moment_rank_p,moment_rank_ptr,moment_rank_r) rankn_moment(moment_rank_s,moment_rank_n,moment_rank_p)
block rankn_moment(rankn_moment_s:mutbuf,rankn_moment_n:u64,rankn_moment_p:u64)
  adam_rankn_equal:u64 = call(rankn_moment_s,rankn_moment_n,rankn_moment_p) {"function":"ranknmmad3128_shape_equal"}
  adam_rankn_one:u64 = const() {"value":1}
  adam_rankn_ok:bool = compare.eq(adam_rankn_equal,adam_rankn_one)
  branch adam_rankn_ok done(rankn_moment_n) invalid(rankn_moment_s)
'''
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def derive(old):
    need(set(old)==set(TARGETS),"exact three-function input population")
    new={};records=[]
    for name,before in old.items():
        need((len(before),hashlib.sha256(before).hexdigest())==TARGETS[name],"complete fixed old function "+name)
        text=before.decode();hunks=[]
        variable={"adam_public_state_command_r46_v1":"adam_new_v52","adam_public_state_bind_r46_v1":"adam_new_v28","adam_public_state_tensor_r46_v1":"adam_new_v20"}[name]
        old_line='  '+variable+':u64 = const() {"value":4}\n'
        new_line='  '+variable+':u64 = const() {"value":64}\n'
        def replace(a,b):
            nonlocal text
            need(text.count(a)==1,"exact unique change")
            at=text.index(a);hunks.append(dict(offset=at,before=a,after=b));text=text[:at]+b+text[at+len(a):]
        replace(old_line,new_line)
        if name=="adam_public_state_tensor_r46_v1":
            replace("  branch adam_new_v26 scalar(shape_s,shape_n,shape_ptr,shape_r) moment(shape_s,shape_n,shape_p,shape_ptr,shape_r)\n",
                    "  branch adam_new_v26 scalar(shape_s,shape_n,shape_ptr,shape_r) moment_rank(shape_s,shape_n,shape_p,shape_ptr,shape_r)\n")
            marker="block moment(moment_s:mutbuf,moment_n:u64,moment_p:u64,moment_ptr:u64,moment_r:u64)\n"
            replace(marker,HIGH_BLOCKS+marker)
        if name=="adam_public_state_tensor_r46_v1":
            start=text.index("block start(");end=text.index("block meta(")
            legacy=text[start:end].replace("block start(","block legacy(",1).replace("start_","legacy_")
            replace(text[start:end],PUBLIC_PREFIX+legacy)
        after=text.encode();reverse=text
        for h in reversed(hunks):
            at=h["offset"];need(reverse[at:at+len(h["after"])]==h["after"],"exact reverse hunk")
            reverse=reverse[:at]+h["before"]+reverse[at+len(h["after"]):]
        need(reverse.encode()==before,"whole function inverse")
        need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"public function ABI and effects unchanged")
        new[name]=after
        records.append(dict(name=name,before=pin(before),after=pin(after),before_text=before.decode(),after_text=text,hunks=hunks,whole_inverse_exact=True))
    return new,records
