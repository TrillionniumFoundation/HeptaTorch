#!/usr/bin/env python3
"""Derive a versioned binary64 Adam construction path with whole legacy inverses.

The construction stage deliberately returns unsupported for wide optimizer
steps until the binary64 configuration/power/update stage is implemented.
"""
import argparse,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MAGIC=int.from_bytes(b'HTOPT064','little')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
class Fn:
 def __init__(self,name,types,returns='u64',effects='read,write,trap'):
  self.name=name;self.next=0;self.lines=[];self.args=self.params(types)
  self.lines.append(f'fn {name}({self.decls(self.args)}) -> ({returns}) effects({effects}) entry(start)')
  self.lines.append('block start('+self.decls(self.args)+')')
 def params(self,types):
  out=[]
  for t in types:
   out.append((f'v{self.next}',t));self.next+=1
  return out
 def decls(self,p):return ','.join(n+':'+t for n,t in p)
 def names(self,p):return ','.join(x[0] if isinstance(x,tuple) else x for x in p)
 def block(self,name,types):
  p=self.params(types);self.lines.append('block '+name+'('+self.decls(p)+')');return [x[0] for x in p]
 def op(self,op,args=(),typ='u64',attrs=None):
  n=f'v{self.next}';self.next+=1
  line=f'  {n}:{typ} = {op}({self.names(args)})'
  if attrs is not None:line+=' '+json.dumps(attrs,separators=(',',':'))
  self.lines.append(line);return n
 def c(self,x):return self.op('const',attrs={'value':x})
 def call(self,name,args,typ='u64'):return self.op('call',args,typ,{'function':name})
 def branch(self,c,a,aa,b,bb):self.lines.append(f'  branch {c} {a}({self.names(aa)}) {b}({self.names(bb)})')
 def jump(self,b,args):self.lines.append(f'  jump {b}({self.names(args)})')
 def ret(self,v):self.lines.append('  ret('+self.names(v if isinstance(v,list) else [v])+')')
 def text(self):return '\n'.join(self.lines)+'\nend\n'
def functions(s):
 matches=list(re.finditer(r'^fn ([^(]+)\([^\n]*\n.*?^end\n',s,re.M|re.S))
 result={m.group(1):m.group(0) for m in matches};assert len(result)==len(matches);return result
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--parent',type=Path,required=True);ap.add_argument('--payload',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 raw=args.parent.read_bytes();assert pin(raw)==dict(bytes=11900931,sha256='3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc')
 parent=raw.decode();old=functions(parent);assert len(old)==3700
 out=args.output;out.mkdir(parents=True,exist_ok=False);(out/'originals').mkdir();(out/'functions').mkdir()
 new={};changes=[];replacements={}
 def add(name,body):
  assert name not in new and body.startswith('fn '+name+'(');new[name]=body
 def clone(original,name,edits=()):
  body=old[original];pairs=[('fn '+original+'(','fn '+name+'(')]+list(edits)
  derived=body
  for before,after in pairs:
   assert derived.count(before)==1,(original,before,derived.count(before));derived=derived.replace(before,after,1)
  back=derived
  for before,after in reversed(pairs):
   assert back.count(after)==1,(name,after);back=back.replace(after,before,1)
  assert back==body;add(name,derived)
  (out/'originals'/(original+'.hepta')).write_text(body)
  changes.append(dict(original=original,derived=name,edits=[dict(before=a,after=b) for a,b in pairs],whole_forward=True,whole_inverse=True,original_pin=pin(body.encode()),derived_pin=pin(derived.encode())))
 def replace(name,fn):
  assert name==fn.name;private='adam_scalar64_previous_'+name
  clone(name,private);replacements[name]=fn.text()
 def finish(fn):add(fn.name,fn.text())
 payload_raw=(args.payload/'payload.hepta').read_bytes();assert pin(payload_raw)==dict(bytes=13561,sha256='727f28ae70d435d373d6ab2b1e6491ba92240307554ad7d8eaed8498ff5ac3b5')
 payload=functions(payload_raw.decode())
 for name in ['adam_scalar64_option_valid','adam_scalar64_word','adam_scalar64_defaults','adam_scalar64_group_payload','adam_scalar64_resolved_word']:
  add(name,payload[name])
 clone('frame_valid','adam_scalar64_frame_valid',[
  ('v18:u64 = const() {"value":3688527548797375560}',f'v18:u64 = const() {{"value":{MAGIC}}}'),
  ('v35:u64 = const() {"value":0}\n  v36:bool = compare.ne(v34,v35)','v35:u64 = const() {"value":1}\n  v36:bool = compare.ne(v34,v35)')])
 clone('entry','adam_scalar64_versioned_entry',[
  ('{"function":"frame_valid"}','{"function":"adam_scalar64_frame_valid"}'),
  ('v40:u32 = call(v32,v33,v34,v35) {"function":"ua2019_entry"}','v40:u32 = call(v32,v33,v34,v35) {"function":"adam_scalar64_ua_entry"}'),
  ('v64:u32 = call(v60,v61,v62,v63) {"function":"ua2019_entry"}','v64:u32 = call(v60,v61,v62,v63) {"function":"adam_scalar64_ua_entry"}')])
 clone('ua2019_entry','adam_scalar64_ua_entry',[('{"function":"frame_valid"}','{"function":"adam_scalar64_frame_valid"}')])
 clone('owned_adam_create','adam_scalar64_create_tagged',[
  ('v6:u64 = const() {"value":1}\n  v7:bool = compare.lt(v2,v6)','v6:u64 = const() {"value":257}\n  v7:bool = compare.lt(v2,v6)'),
  ('v8:u64 = const() {"value":2}\n  v9:bool = compare.gt(v2,v8)','v8:u64 = const() {"value":258}\n  v9:bool = compare.gt(v2,v8)'),
  ('{"function":"owned_adam_defaults"}','{"function":"adam_scalar64_defaults"}'),
  ('{"function":"owned_adam_group_payload"}','{"function":"adam_scalar64_group_payload"}')])
 clone('owned_adam_blob','adam_scalar64_blob',[
  ('v40:u64 = const() {"value":1}\n  v41:bool = compare.lt(v31,v40)','v40:u64 = const() {"value":257}\n  v41:bool = compare.lt(v31,v40)'),
  ('v43:u64 = const() {"value":2}\n  v44:bool = compare.gt(v31,v43)','v43:u64 = const() {"value":258}\n  v44:bool = compare.gt(v31,v43)')])
 clone('owned_adam_add_group','adam_scalar64_add_group_tagged',[('{"function":"owned_adam_group_payload"}','{"function":"adam_scalar64_group_payload"}')])
 clone('owned_adam_audit_group','adam_scalar64_audit_group',[('{"function":"owned_adam_audit_config"}','{"function":"adam_scalar64_audit_config"}')])
 clone('owned_amsgrad_audit_group','adam_scalar64_amsgrad_audit_group',[
  ('{"function":"owned_adam_audit_config"}','{"function":"adam_scalar64_audit_config"}'),
  ('{"function":"owned_adam_audit_group"}','{"function":"adam_scalar64_audit_group"}')])
 clone('owned_adam_audit_record','adam_scalar64_audit_record',[
  ('v19:u64 = const() {"value":1}\n  v20:bool = compare.lt(v10,v19)','v19:u64 = const() {"value":257}\n  v20:bool = compare.lt(v10,v19)'),
  ('v22:u64 = const() {"value":2}\n  v23:bool = compare.gt(v10,v22)','v22:u64 = const() {"value":258}\n  v23:bool = compare.gt(v10,v22)'),
  ('{"function":"owned_adam_audit_config"}','{"function":"adam_scalar64_audit_config"}'),
  ('{"function":"owned_amsgrad_audit_group"}','{"function":"adam_scalar64_amsgrad_audit_group"}')])
 clone('owned_adam_command','adam_scalar64_command',[
  ('{"function":"owned_adam_create"}','{"function":"adam_scalar64_create"}'),
  ('{"function":"owned_adam_add_group"}','{"function":"adam_scalar64_add_group"}')])
 f=Fn('adam_scalar64_is_tag',['u64'],effects='');tag=f.args[0][0];a=f.c(257);b=f.c(258)
 yes=f.op('bool.or',[f.op('compare.eq',[tag,a],'bool'),f.op('compare.eq',[tag,b],'bool')],'bool');f.ret(f.op('select',[yes,f.c(1),f.c(0)]));finish(f)
 f=Fn('adam_scalar64_handle_format',['mutbuf','u64']);w,h=[x[0] for x in f.args];z=f.c(0);err=f.call('getw',[w,z]);good=f.op('compare.eq',[err,z],'bool');f.branch(good,'lookup',[w,h],'none',[])
 w,h=f.block('lookup',['mutbuf','u64']);resolved=f.call('resolve_handle',[w,h]);slot=f.call('so_slot_lookup',[w,f.c(8),resolved]);yes=f.op('compare.ne',[slot,f.c(0)],'bool');f.branch(yes,'tag',[w,slot],'none',[])
 w,slot=f.block('tag',['mutbuf','u64']);tag=f.call('so_uget',[w,f.op('int.add.wrap',[slot,f.c(56)])]);f.ret(f.call('adam_scalar64_is_tag',[tag]))
 f.block('none',[]);f.ret(f.c(0));finish(f)
 f=Fn('owned_adam_blob',['mutbuf','u64']);w,h=[x[0] for x in f.args];wide=f.call('adam_scalar64_handle_format',[w,h]);yes=f.op('compare.ne',[wide,f.c(0)],'bool');f.branch(yes,'wide',[w,h],'old',[w,h])
 w,h=f.block('wide',['mutbuf','u64']);f.ret(f.call('adam_scalar64_blob',[w,h]));w,h=f.block('old',['mutbuf','u64']);f.ret(f.call('adam_scalar64_previous_owned_adam_blob',[w,h]));replace('owned_adam_blob',f)
 f=Fn('adam_scalar64_create',['readbuf','mutbuf','u64','u64','u64','u64']);r,w,scheme,d,g,floor=[x[0] for x in f.args]
 bad=f.op('bool.or',[f.op('compare.lt',[scheme,f.c(1)],'bool'),f.op('compare.gt',[scheme,f.c(2)],'bool')],'bool');f.branch(bad,'reject',[w],'valid',[r,w,scheme,d,g,floor])
 w=f.block('reject',['mutbuf'])[0];f.ret(f.call('terror',[w,f.c(7)]))
 r,w,scheme,d,g,floor=f.block('valid',['readbuf','mutbuf','u64','u64','u64','u64']);tag=f.op('int.add.wrap',[scheme,f.c(256)]);f.ret(f.call('adam_scalar64_create_tagged',[r,w,tag,d,g,floor]));finish(f)
 f=Fn('adam_scalar64_add_group',['readbuf','mutbuf','u64','u64','u64']);r,w,h,at,floor=[x[0] for x in f.args];wide=f.call('adam_scalar64_handle_format',[w,h]);yes=f.op('compare.ne',[wide,f.c(0)],'bool');f.branch(yes,'valid',[r,w,h,at,floor],'reject',[w])
 r,w,h,at,floor=f.block('valid',['readbuf','mutbuf','u64','u64','u64']);f.ret(f.call('adam_scalar64_add_group_tagged',[r,w,h,at,floor]));w=f.block('reject',['mutbuf'])[0];f.ret(f.call('terror',[w,f.c(7)]));finish(f)
 # Prevent a wide object's configuration from reaching the legacy F32 arithmetic
 # or the legacy F32 add-group decoder while the successor math is incomplete.
 for name,types,w_at,h_at,error in [('owned_adam_step',['mutbuf','u64'],0,1,4),('owned_adam_add_group',['readbuf','mutbuf','u64','u64','u64'],1,2,7)]:
  f=Fn(name,types);args=[x[0] for x in f.args];wide=f.call('adam_scalar64_handle_format',[args[w_at],args[h_at]]);yes=f.op('compare.ne',[wide,f.c(0)],'bool');f.branch(yes,'wide',[args[w_at],args[h_at]],'old',args)
  w,h=f.block('wide',['mutbuf','u64']);blob=f.call('adam_scalar64_blob',[w,h]);yes=f.op('compare.ne',[blob,f.c(0)],'bool');f.branch(yes,'reject',[w],'invalid',[])
  w=f.block('reject',['mutbuf'])[0];f.ret(f.call('terror',[w,f.c(error)]));f.block('invalid',[]);f.ret(f.c(0))
  args=f.block('old',types);f.ret(f.call('adam_scalar64_previous_'+name,args));replace(name,f)
 f=Fn('adam_scalar64_field_valid',['u64','u64'],effects='');field,word=[x[0] for x in f.args];number=f.op('compare.lt',[field,f.c(5)],'bool');f.branch(number,'number',[field,word],'other',[field,word])
 field,word=f.block('number',['u64','u64']);f.ret(f.call('adam_scalar64_option_valid',[field,word]))
 field,word=f.block('other',['u64','u64']);flag=f.op('compare.le',[field,f.c(6)],'bool');f.branch(flag,'flag',[word],'reserved',[field,word])
 word=f.block('flag',['u64'])[0];one=f.c(1);valid=f.op('compare.le',[word,one],'bool');f.ret(f.op('select',[valid,one,f.c(0)]))
 field,word=f.block('reserved',['u64','u64']);zero=f.c(0);valid=f.op('bool.and',[f.op('compare.eq',[field,f.c(7)],'bool'),f.op('compare.eq',[word,zero],'bool')],'bool');f.ret(f.op('select',[valid,f.c(1),zero]));finish(f)
 f=Fn('adam_scalar64_audit_config',['mutbuf','u64']);w,base=[x[0] for x in f.args];f.jump('loop',[w,base,f.c(0)])
 w,base,i=f.block('loop',['mutbuf','u64','u64']);more=f.op('compare.lt',[i,f.c(8)],'bool');f.branch(more,'body',[w,base,i],'done',[])
 w,base,i=f.block('body',['mutbuf','u64','u64']);at=f.op('int.add.wrap',[base,f.op('int.mul.wrap',[i,f.c(8)])]);word=f.call('getw',[w,at]);okay=f.call('adam_scalar64_field_valid',[i,word]);yes=f.op('compare.ne',[okay,f.c(0)],'bool');n=f.op('int.add.wrap',[i,f.c(1)]);f.branch(yes,'loop',[w,base,n],'invalid',[])
 f.block('invalid',[]);f.ret(f.c(9));f.block('done',[]);f.ret(f.c(0));finish(f)
 f=Fn('owned_adam_audit_record',['mutbuf','u64']);w,slot=[x[0] for x in f.args];tag=f.call('so_uget',[w,f.op('int.add.wrap',[slot,f.c(56)])]);wide=f.call('adam_scalar64_is_tag',[tag]);yes=f.op('compare.ne',[wide,f.c(0)],'bool');f.branch(yes,'wide',[w,slot],'old',[w,slot])
 w,slot=f.block('wide',['mutbuf','u64']);f.ret(f.call('adam_scalar64_audit_record',[w,slot]));w,slot=f.block('old',['mutbuf','u64']);f.ret(f.call('adam_scalar64_previous_owned_adam_audit_record',[w,slot]));replace('owned_adam_audit_record',f)
 # Route the new persistent scheme before older optimizer-family discriminators.
 f=Fn('optimizer_audit_record',['mutbuf','u64']);w,slot=[x[0] for x in f.args];tag=f.call('so_uget',[w,f.op('int.add.wrap',[slot,f.c(56)])]);wide=f.call('adam_scalar64_is_tag',[tag]);yes=f.op('compare.ne',[wide,f.c(0)],'bool');f.branch(yes,'wide',[w,slot],'old',[w,slot])
 w,slot=f.block('wide',['mutbuf','u64']);f.ret(f.call('adam_scalar64_audit_record',[w,slot]));w,slot=f.block('old',['mutbuf','u64']);f.ret(f.call('adam_scalar64_previous_optimizer_audit_record',[w,slot]));replace('optimizer_audit_record',f)
 types=['readbuf','mutbuf','mutbuf','u64','u64','u64'];f=Fn('owned_optimizer_command',types);a=[x[0] for x in f.args];op=f.call('getr',[a[0],a[3]]);in_range=f.op('bool.and',[f.op('compare.ge',[op,f.c(71)],'bool'),f.op('compare.le',[op,f.c(79)],'bool')],'bool');f.branch(in_range,'format',a,'old',a)
 a=f.block('format',types);magic=f.call('getr',[a[0],f.c(0)]);wide=f.op('compare.eq',[magic,f.c(MAGIC)],'bool');f.branch(wide,'adam',a,'legacy',a)
 a=f.block('legacy',types);op=f.call('getr',[a[0],a[3]]);create=f.op('compare.eq',[op,f.c(71)],'bool');f.branch(create,'old',a,'handle',a)
 a=f.block('handle',types);h=f.call('getr',[a[0],f.op('int.add.wrap',[a[3],f.c(8)])]);tagged=f.call('adam_scalar64_handle_format',[a[2],h]);wide=f.op('compare.ne',[tagged,f.c(0)],'bool');f.branch(wide,'adam',a,'old',a)
 a=f.block('adam',types);f.ret(f.call('owned_adam_command',a));a=f.block('old',types);f.ret(f.call('adam_scalar64_previous_owned_optimizer_command',a));replace('owned_optimizer_command',f)
 for name,types,returns,newtarget in [('frame_valid',['readbuf'],'u64','adam_scalar64_frame_valid'),('entry',['readbuf','mutbuf','mutbuf','mutbuf'],'u32','adam_scalar64_versioned_entry'),('owned_adam_command',['readbuf','mutbuf','mutbuf','u64','u64','u64'],'u64','adam_scalar64_command')]:
  f=Fn(name,types,returns);args=[x[0] for x in f.args];n=f.op('buffer.len',[args[0]],'usize');n=f.op('int.cast',[n],attrs={'mode':'wrap'});enough=f.op('compare.ge',[n,f.c(8)],'bool');f.branch(enough,'magic',args,'old',args)
  args=f.block('magic',types);word=f.call('getr',[args[0],f.c(0)]);matches=f.op('compare.eq',[word,f.c(MAGIC)],'bool');f.branch(matches,'wide',args,'old',args)
  args=f.block('wide',types);f.ret(f.call(newtarget,args,returns));args=f.block('old',types);f.ret(f.call('adam_scalar64_previous_'+name,args,returns));replace(name,f)
 assert set(new).isdisjoint(old)
 result=parent
 for name,body in replacements.items():assert result.count(old[name])==1;result=result.replace(old[name],body,1)
 result+=''.join(new.values());all_functions=functions(result)
 assert len(all_functions)==len(old)+len(new)
 for name,body in old.items():
  if name not in replacements:assert all_functions[name]==body
 for name,body in {**new,**replacements}.items():(out/'functions'/(name+'.hepta')).write_text(body)
 (out/'aggregate.hepta').write_text(result)
 report=dict(schema='heptatorch.adam-scalar64-persistence-source.v1',parent=pin(raw),source=pin(result.encode()),functions=len(all_functions),unchanged_parent_functions=len(old)-len(replacements),replaced=list(replacements),added=list(new),whole_clones=changes,
  protocol=dict(request_magic='HTOPT064',version_word=1,legacy_request_unchanged=True,optimizer_scheme_tags=[257,258],legacy_step_refuses_wide_object=True,legacy_add_group_refuses_wide_object=True),
  source_only=True,native_executed=False,wide_optimizer_step_implemented=False,full_pytorch_rewrite_complete=False)
 (out/'derivations.json').write_bytes(js(report));print(json.dumps({k:report[k] for k in ('source','functions','unchanged_parent_functions','replaced','added')}))
if __name__=='__main__':main()
