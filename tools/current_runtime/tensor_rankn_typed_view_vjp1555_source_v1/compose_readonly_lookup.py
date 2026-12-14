#!/usr/bin/env python3
"""Create the isolated1555 successor; preserve every1554/1542 input byte."""
from pathlib import Path
import hashlib,json,re,sys

P='rankn_typed_view_vjp_'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(x):
 b=x.encode()if isinstance(x,str)else x
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def funcs(t):
 m=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',t,re.M|re.S));d={x[1]:x[0]for x in m}
 need(len(m)==len(d),'unique complete function envelopes');return d
def write(root,name,b):
 if isinstance(b,str):b=b.encode()
 path=root/name;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b)
 need(path.read_bytes()==b,'complete written file '+name)
def closure(d,roots):
 seen=set();todo=list(roots)
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n)
  if n in d:todo.extend(re.findall(r'"function":"([A-Za-z0-9_]+)"',d[n]))
 return seen
def main():
 need(len(sys.argv)==3,'old complete local source-root / new fresh source-directory')
 oldroot=Path(sys.argv[1]);out=Path(sys.argv[2]);need(not out.exists(),'new source directory only')
 old=(oldroot/'source-v2/aggregate.hepta').read_bytes();parent=(oldroot/'parent1542.hepta').read_bytes();oldderiv=(oldroot/'source-v2/whole-derivation.json').read_bytes()
 need(pin(old)==dict(bytes=5094534,sha256='996d8cc4625e629044a387f7417a15213e5954e91260e739f8629b1f6c7aaa8d',git_blob_sha1='8e6b33a5657c0aa67ff1119ee9655587c0308969'),'exact immutable1554')
 need(pin(parent)==dict(bytes=5062247,sha256='329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1',git_blob_sha1='1db891a39d3af72982a1ee9b195e45561b480ee1'),'exact immutable1542')
 need(pin(oldderiv)['sha256']=='bd88cacdea34d7a33701b85ff49952623dadf7b8a41cbf15e2006f1ed59efdd9','exact prior whole inverse')
 prior=json.loads(oldderiv);ot=old.decode();pt=parent.decode();of=funcs(ot);pf=funcs(pt)
 need(len(of)==1554 and len(pf)==1542,'exact parents function census')
 helper=pf['rankn_adview_lookup'];newhelper=helper.replace('fn rankn_adview_lookup(','fn '+P+'lookup(',1)
 call='{"function":"rankn_adview_refresh"}';replacement='{"function":"rankn_adview_public_state_valid"}'
 need(newhelper.count(call)==1,'one exact refresh call');newhelper=newhelper.replace(call,replacement,1)
 need(newhelper.replace(replacement,call,1).replace('fn '+P+'lookup(','fn rankn_adview_lookup(',1)==helper,'whole new-helper inverse')
 oldcmd=of[P+'command'];oldcall='{"function":"rankn_adview_lookup"}';newcall='{"function":"'+P+'lookup"}'
 need(oldcmd.count(oldcall)==2 and newcall not in oldcmd,'two original view/base calls only');newcmd=oldcmd.replace(oldcall,newcall)
 need(newcmd.replace(newcall,oldcall)==oldcmd,'whole command inverse')
 need(ot.count(oldcmd)==1 and ot.endswith(of[prior['added_functions'][-1]]),'complete old command and final boundary')
 candidate=ot.replace(oldcmd,newcmd,1)+newhelper;cf=funcs(candidate)
 need(len(cf)==1555 and list(cf)==list(of)+[P+'lookup'],'complete1555 order')
 need([n for n in of if cf[n]!=of[n]]==[P+'command'],'only old VJP command changes')
 need(all(cf[n]==pf[n]for n in pf if n!='command'),'all1541 original non-command bodies remain exact')
 recovered=candidate[:-len(newhelper)].replace(newcmd,oldcmd,1);need(recovered.encode()==old,'whole1554 inverse')
 for name in reversed(prior['added_functions']):
  body=of[name];need(recovered.endswith(body),'exact original appended body '+name);recovered=recovered[:-len(body)]
 recovered=recovered.replace(of['command'],pf['command'],1);need(recovered.encode()==parent,'whole1542 inverse')
 refresh=pf['rankn_adview_refresh'];valid=pf['rankn_adview_public_state_valid'];terror=pf['terror']
 need(refresh.count('{"function":"rankn_adview_public_state_valid"}')==1 and refresh.count('{"function":"putw"}')==1 and refresh.count('{"value":656}')==1,'original single cache write')
 need('ret(av13)'in refresh and 'ret(av21)'in refresh and 'av13:u64 = const() {"value":1}'in refresh and 'av21:u64 = const() {"value":1}'in refresh,'original success returns1')
 need('av23:u64 = const() {"value":9}'in refresh and 'av24:u64 = call(av22,av23) {"function":"terror"}'in refresh and 'ret(av24)'in refresh,'original invalid returns terror9')
 need('av51:u64 = select(av48,av49,av50)'in valid and 'av49:u64 = const() {"value":1}'in valid and 'av50:u64 = const() {"value":0}'in valid and 'av52:u64 = const() {"value":0}'in valid,'public-state validator returns only0/1')
 need('{"function":"putw"}'not in valid,'no direct validator write')
 need('v4:bool = compare.eq(v3,v2)'in terror and 'branch v4 b1(v0,v1) b3(v0)'in terror and 'v10:u64 = call(v5,v9,v6) {"function":"putw"}'in terror and 'v13:u64 = const() {"value":0}'in terror,'terror preserves first error and always returns0')
 mapping=dict(schema='heptatorch.vjp166.readonly-lookup-return-map.v1',complete_originals={n:dict(pin(pf[n]),text=pf[n])for n in ('rankn_previous_public_node','rankn_adview_lookup','rankn_adview_refresh','rankn_adview_public_state_valid','rankn_adview_descriptor_valid','rankn_adview_view_valid','terror')},new_helper=dict(pin(newhelper),text=newhelper),rows=[
  dict(path='previous_public_node returns0',before='returns0 without refresh',after='returns0 without state validator',error='unchanged original previous lookup; it may report status1'),
  dict(path='live valid non-view base',before='public_state_valid1; refresh1; returns node',after='public_state_valid1; returns node',error='unchanged'),
  dict(path='live valid view',before='public_state_valid1; write descriptor+656=tversion; returns node',after='public_state_valid1; returns node',error='unchanged; only cache write omitted'),
  dict(path='live invalid public state',before='validator0; terror9 returns0; lookup repeats terror9 and returns0',after='validator0; lookup terror9 returns0',error='same first error because terror writes only when current error is0; second old call is idempotent')],valid_precondition='Both paths run the same complete validator; cached_version<=live_version remains intact.',omitted_side_effect='Only the intentional parent refresh write at descriptor+656; parent1542 itself is unchanged.',no_domain_broadening=True)
 local=closure(cf,[P+'tensor']);delegated=closure(cf,prior['added_functions']+[P+'lookup'])
 added=prior['added_functions']+[P+'lookup'];bodyrows=lambda names:{n:dict(pin(cf[n]),text=cf[n])for n in sorted(names)if n in cf}
 deriv=dict(schema='heptatorch.inactive.typed-view-vjp166.readonly-lookup-whole-inverse.v2',parent=pin(parent),previous_candidate=pin(old),previous_derivation=pin(oldderiv),candidate=pin(candidate),functions=1555,added_functions=added,changed_originals=['command'],unchanged_original_functions=1541,changed_previous_functions=[P+'command'],unchanged_previous_functions=1553,helper_before=dict(pin(helper),text=helper),helper_after=dict(pin(newhelper),text=newhelper),previous_command_before=dict(pin(oldcmd),text=oldcmd),previous_command_after=dict(pin(newcmd),text=newcmd),command_before=dict(pin(pf['command']),text=pf['command']),command_after=dict(pin(cf['command']),text=cf['command']),added_bodies=bodyrows(added),complete_inverse_to1554=True,complete_inverse_to1542=True,operation_data_path_closure=dict(functions=len(local&cf.keys()),external=sorted(local-cf.keys()),bodies=bodyrows(local)),complete_delegation_closure=dict(functions=len(delegated&cf.keys()),external=sorted(delegated-cf.keys()),body_pins={n:pin(cf[n])for n in sorted(delegated&cf.keys())}),no_H_no_Torch_no_compiler_no_native=True)
 out.mkdir(mode=0o700)
 write(out,'aggregate.hepta',candidate);write(out,'whole-derivation.json',js(deriv));write(out,'lookup-return-map.json',js(mapping))
 for n in added:write(out,n+'.hepta',cf[n])
 for name,body in [('command.before.hepta',pf['command']),('command.after.hepta',cf['command']),('vjp-command.before.hepta',oldcmd),('vjp-command.after.hepta',newcmd),('lookup.before.hepta',helper)]:write(out,name,body)
 files=[dict(path=str(x.relative_to(out)),**pin(x.read_bytes()))for x in sorted(out.rglob('*'))if x.is_file()]
 write(out,'generated-manifest.json',js(dict(files=files,candidate=pin(candidate),source_only=True)))
 print(json.dumps(dict(status='PASS_EXACT1554_AND1542_WHOLE_INVERSES',candidate=pin(candidate),functions=1555,unchanged1554=1553,unchanged1542=1541,data_path_functions=len(local&cf.keys()),full_delegation_functions=len(delegated&cf.keys()),files=len(files)+1),sort_keys=True),flush=True)
if __name__=='__main__':main()
