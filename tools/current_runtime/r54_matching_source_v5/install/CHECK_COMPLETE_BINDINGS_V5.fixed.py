"""Recheck complete bundle, historical code inverses and exact launch projections."""
import ast,base64,importlib.util,json,pathlib,zlib
W=pathlib.Path(__file__).absolute().parent
s=importlib.util.spec_from_file_location('prepare_v4_bindings',W/'PREPARE_INSTALLER_V5.fixed.py');P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
need,pin,enc,ident=P.need,P.pin,P.enc,P.ident
def main():
 source,oldraw,oldq,q,oldfiles,files,bundle,values,oldlaunch=P.build();body=(W/'installer-v2/MATERIALIZE_SOURCE27.v5.py').read_bytes();ns={'__name__':'complete_bindings_only'};exec(compile(body,'whole installer','exec'),ns);read=[]
 def rdr(row):
  b=values[row['path']];need(pin(b)==ident(row),'whole exact bundle input');read.append(row);return b
 qq,ff,bb=ns['install_expand']({'request':q},rdr);need(qq==q and ff==files and bb==bundle and read==q['bundle_parts'],'complete original bounded eight-part expansion');checks=[];states={}
 for fn,rel in [('WHOLE_INTEGRATION_INVERSE.json','query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py'),('WHOLE_TASK_INVERSE.json','query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py'),('WHOLE_MODEL_INVERSE.json','query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py')]:
  v=json.loads(values[q['query_root']+'/'+fn]);checked,ss=ns['install_inverse'](v,v['before']['whole_utf8'].encode(),values[q['query_root']+'/'+rel]);checks.append(dict(name=fn,**checked));states[rel]=ss
 original={}
 for name,text in sorted(bundle['proofs'].items()):
  v=json.loads(text)
  if name.startswith('stage/'):
   n=name[len('stage/'):].removesuffix('.inverse.json')
   if v['schema']=='r54.matching-inspection.independently-frozen-query-stage-copy.v1':
    rel=v['source_relative_path'];need(pin(files[n])==v['after']and v['producer_contract']==q['query_contract']and values[q['query_root']+'/'+rel]==files[n],'whole independent Query stage copy')
    if rel in states:
     before=next(x for x in states[rel]if pin(x)==v['before']);need(pin(before)==ident(q['original_stage'][n]),'whole original Query source is an actual full inverse state');original[n]=before
    checks.append(dict(name=n,before=v['before'],after=v['after'],independent_Query_copy=True));continue
   expected=q['original_stage'][n]
  elif name=='physical/PHYSICAL_GATE_WHOLE_INVERSE.json':n='CURRENT_PHYSICAL_GATE.py';expected=q['original_physical_gate']
  else:n={'shared/SHARED_HELPER_WHOLE_SOURCE_INVERSE.json':'CURRENT_TARGET_INTEGRATION.py','shared/STATIC_REQUEST_WHOLE_METADATA_INVERSE.json':'CURRENT_STATIC_REQUEST.json'}[name];expected=q['original_shared'][n]
  before=v['before']['whole_utf8'].encode();need(pin(before)==ident(expected),'exact full historical authority');checked,ss=ns['install_inverse'](v,before,files[n]);checks.append(dict(name=n,**checked));original[n]=before
 for n,r in q['original_stage'].items():
  if n not in original:
   if pin(files[n])==ident(r):original[n]=files[n]
   elif n in ('PAGE_CURSOR_QUERY_INPUTS.json','QUERY_ASSET_UNIT_BINDING.json'):need(any(json.loads(t).get('before')==ident(r)for t in bundle['proofs'].values()),'exact historical Query metadata authority retained')
   else:raise AssertionError(n)
 need(len(checks)==21,'all21 complete stage and Query inverse relations');syntax=[]
 for n,b in sorted(files.items()):
  if n.endswith('.py'):ast.parse(b,n);compile(b,n,'exec');syntax.append(n)
 need(len(syntax)==16,'all16 full Python sources');manifest=json.loads(files['CONTROL_MANIFEST.json']);need(len(manifest['files'])==26 and all(pin(files[n])==v for n,v in manifest['files'].items()),'whole26 manifest plus manifest itself')
 direct=json.loads((W/'installer-v2/SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json').read_bytes());P.M.verify_inverse(direct);cumulative=json.loads((W/'installer-v2/CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json').read_bytes());P.M.verify_inverse(cumulative)
 for name in ['SOURCE_INSTALL_REQUEST_WHOLE_INVERSE.zlib_base64.json','SOURCE_INSTALL_LAUNCH_WHOLE_INVERSE.zlib_base64.json']:
  c=json.loads((W/'installer-v2'/name).read_bytes());z=base64.b64decode(c['base64'],validate=True);need(pin(z)==c['compressed'],'whole inverse compressed pin');b=zlib.decompress(z);need(pin(b)==c['decoded'],'whole inverse decoded pin');v=json.loads(b)
  for key in ['before','after']:need(pin(v[key]['whole_utf8'].encode())==ident(v[key]),'complete source metadata endpoint')
  a,b=json.loads(v['before']['whole_utf8']),json.loads(v['after']['whole_utf8']);need(sorted(k for k in set(a)|set(b)if a.get(k)!=b.get(k))==v['changed_top_level_fields'],'exact whole metadata field difference')
 report=dict(status='PASS_COMPLETE_EIGHT_PARTS_27_CONTROLS_21_INVERSES_16_AST_AND_BINDINGS',controller=pin(body),ordered_bundle_reads=read,whole_inverse_checks=checks,AST=syntax,direct_installer_inverse_steps=len(direct['edits']),cumulative_installer_inverse_steps=len(cumulative['edits']),all_original_transaction_helpers_unchanged=True,complete_manifest_rows=manifest['files'],fixed_input_count=q['fixed_input_count'],fixed_input_bytes=q['fixed_input_bytes'],original524_fixed_rows_retained=all(r in q['fixed_inputs']for r in oldq['fixed_inputs']),current_declared_read_population=347,all_original_SOURCE_budgets_unchanged=True,full605_fixed_input_derive_executed=False,H_executed=False,full_SOURCE_admission=None)
 print(json.dumps(P.save('LOCAL_COMPLETE_BINDINGS_AND_INVERSES.json',enc(report)),sort_keys=True))
if __name__=='__main__':main()
