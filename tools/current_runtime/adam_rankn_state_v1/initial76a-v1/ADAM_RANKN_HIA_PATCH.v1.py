#!/usr/bin/env python3
"""Exact three-function HIA extension for F32 rank5..64 Adam public state."""
import hashlib
TARGETS={
 "adam_public_state_command_r46_v1":(8935,"fffbd56c2b98dcfe5bca1a8a26671ea73cbd2900c3bbbc60d05d0f13308bc0c8"),
 "adam_public_state_bind_r46_v1":(13536,"14eb4e94d7f01e2f7aaff170c777bc2811a50efa141465bd2a25e6575330ea15"),
 "adam_public_state_tensor_r46_v1":(5200,"e56e8462943294e9e38e5f8fcbbe6b38bef30f8daf4c3cd59fa3cf526d9f3096")}
CALLEE="ranknmmad3128_shape_equal"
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
        after=text.encode();reverse=text
        for h in reversed(hunks):
            at=h["offset"];need(reverse[at:at+len(h["after"])]==h["after"],"exact reverse hunk")
            reverse=reverse[:at]+h["before"]+reverse[at+len(h["after"]):]
        need(reverse.encode()==before,"whole function inverse")
        need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"public function ABI and effects unchanged")
        new[name]=after
        records.append(dict(name=name,before=pin(before),after=pin(after),before_text=before.decode(),after_text=text,hunks=hunks,whole_inverse_exact=True))
    return new,records
