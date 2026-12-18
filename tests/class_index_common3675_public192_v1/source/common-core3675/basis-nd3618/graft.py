"""Three explicit whole-function edits; preserve every old fallback body."""
import re
PREFIX="classndlog3613_"
WRAPPED=("softmax_group","softmax_forward_group","back_softmax_group")
def need(v,m):
    if not v:raise ValueError(m)
def derive(old):
    replacements={};edits={}
    for name,formals,old_entry,original_args,input_source in (
       ("softmax_group","ndlog_s:mutbuf,ndlog_y:u64,ndlog_g:u64","exact_dispatch","ndlog_s,ndlog_y,ndlog_g",None),
       ("softmax_forward_group","ndlog_fs:mutbuf,ndlog_fy:u64,ndlog_fg:u64,ndlog_fx:u64,ndlog_fo:u64","exact_forward_dispatch","ndlog_fs,ndlog_fy,ndlog_fg,ndlog_fx,ndlog_fo","ndlog_fx")):
        original=old[name];head=original.splitlines()[0]
        need(head.endswith("entry("+old_entry+")"),"complete original entry")
        newhead="fn "+name+"("+formals+") -> (u64) effects(read,write,trap) entry(ndlog_dispatch)"
        s,y,g=original_args.split(",")[:3]
        if input_source is None:
            prefix=f"""block ndlog_dispatch({formals})
  ndlog_yd:u64 = call({s},{y}) {{"function":"dptr"}}
  ndlog_kindoff:u64 = const() {{"value":40}}
  ndlog_kindat:u64 = int.add.wrap(ndlog_yd,ndlog_kindoff)
  ndlog_kind:u64 = call({s},ndlog_kindat) {{"function":"getw"}}
  ndlog_allowed:u64 = call({s},{y},ndlog_kind) {{"function":"{PREFIX}eligible"}}
  ndlog_zero:u64 = const() {{"value":0}}
  ndlog_selected:bool = compare.ne(ndlog_allowed,ndlog_zero)
  branch ndlog_selected ndlog_forward({original_args}) {old_entry}({original_args})
block ndlog_forward(ndlog_rs:mutbuf,ndlog_ry:u64,ndlog_rg:u64)
  ndlog_descriptor:u64 = call(ndlog_rs,ndlog_ry) {{"function":"dptr"}}
  ndlog_offset:u64 = const() {{"value":48}}
  ndlog_parent_at:u64 = int.add.wrap(ndlog_descriptor,ndlog_offset)
  ndlog_parent:u64 = call(ndlog_rs,ndlog_parent_at) {{"function":"getw"}}
  ndlog_result:u64 = call(ndlog_rs,ndlog_ry,ndlog_rg,ndlog_parent) {{"function":"{PREFIX}forward"}}
  ret(ndlog_result)
"""
        else:
            prefix=f"""block ndlog_dispatch({formals})
  ndlog_fallowed:u64 = call({s},{y},ndlog_fo) {{"function":"{PREFIX}eligible"}}
  ndlog_fzero:u64 = const() {{"value":0}}
  ndlog_fselected:bool = compare.ne(ndlog_fallowed,ndlog_fzero)
  branch ndlog_fselected ndlog_forward({original_args}) {old_entry}({original_args})
block ndlog_forward(ndlog_rs:mutbuf,ndlog_ry:u64,ndlog_rg:u64,ndlog_rx:u64,ndlog_ro:u64)
  ndlog_fresult:u64 = call(ndlog_rs,ndlog_ry,ndlog_rg,ndlog_rx) {{"function":"{PREFIX}forward"}}
  ret(ndlog_fresult)
"""
        value=newhead+"\n"+prefix+original[len(head)+1:]
        need(value.replace(newhead+"\n"+prefix,head+"\n",1)==original,"entire unchanged original forward body")
        replacements[name]=value;edits[name]=[dict(before=head+"\n",after=newhead+"\n"+prefix,occurrences=1)]
    original=old["back_softmax_group"];value=original;records=[]
    for before,after in (
        ('v173:u64 = call(v170) {"function":"classnll3410_log_exp_payload"}',
         'v173:u64 = call(v158,v159,v160,v170) {"function":"classndlog3613_backward_exp"}'),
        ('v175:u64 = call(v158,v159,v173,v169,v167) {"function":"classnll3410_log_value"}',
         'v175:u64 = call(v158,v159,v173,v169,v167) {"function":"classndlog3613_backward_value"}')):
        need(value.count(before)==1 and after not in value,"one original backward arithmetic call")
        value=value.replace(before,after,1);records.append(dict(before=before,after=after,occurrences=1))
    restored=value
    for edit in reversed(records):restored=restored.replace(edit["after"],edit["before"],1)
    need(restored==original,"entire original backward body inverse")
    replacements["back_softmax_group"]=value;edits["back_softmax_group"]=records
    return replacements,edits

