"""Derive the combined formal package from complete frozen so_uget controllers.

Every transformation retains the complete input, output, and immediate inverse.
No case, resource limit, native admission algorithm, or numerical body changes.
"""
import ast,hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
BASE=Path('/workspace/heptatorch-souget-formal-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
    if not v:raise AssertionError(m)
def derive(source,name,edits):
    old=source.read_bytes();value=old;steps=[]
    for before,after,count in edits:
        if before.startswith('  '):
            before='\n'.join(line[1:]if line.startswith(' ')else line for line in before.split('\n'))
            after='\n'.join(line[1:]if line.startswith(' ')else line for line in after.split('\n'))
        a,b=before.encode(),after.encode();n=value.count(a)
        need(n==(n if count is None else count)and n>0,'exact source derivation count '+name+': '+repr(a[:90]))
        for _ in range(n):
            at=value.index(a);prior=value;value=value[:at]+b+value[at+len(a):]
            need(value[:at]+a+value[at+len(b):]==prior,'immediate whole inverse')
            steps.append(dict(offset=at,before=pin(prior),after=pin(value),old_utf8=a.decode(),new_utf8=b.decode()))
    reversed_value=value
    for s in reversed(steps):
        a,b=s['old_utf8'].encode(),s['new_utf8'].encode();o=s['offset']
        need(pin(reversed_value)==s['after']and reversed_value[o:o+len(b)]==b,'reverse input')
        reversed_value=reversed_value[:o]+a+reversed_value[o+len(b):]
        need(pin(reversed_value)==s['before'],'reverse output')
    need(reversed_value==old,'complete original controller restoration')
    if not name.endswith('.template.py'):ast.parse(value);compile(value,name,'exec')
    with (ROOT/name).open('xb')as f:f.write(value)
    doc=dict(schema='heptatorch.souget-view.complete-controller-derivation.v1',before=dict(path=str(source),**pin(old),whole_utf8=old.decode()),after=dict(path=name,**pin(value),whole_utf8=value.decode()),steps=steps,complete_reverse_equal=True)
    with (ROOT/('COMPLETE_'+name.replace('.','_')+'_DERIVATION.json')).open('xb')as f:f.write(enc(doc))
    return pin(value)

def routing():return[
    ('current110_souget_fixed8','current110_souget_view_cache',None),
    ('current110-souget-fixed8','current110-souget-view-cache',None),
]

def main():
    edits=routing()+[
        ("WORK=Path('/tmp/heptatorch-souget-formal-v1')","WORK=Path('/dev/shm/heptatorch-souget-view-formal-v1')",1),
        ("  nm=json.loads(current['manifest']);single=json.loads((so_root/'candidate/manifest.json').read_bytes())\n  nm['name']='heptatorch-current110-v10-owner-souget-fixed8-v1';nm['runtime']=single['runtime']",
         """  so_aggregate=source[rt]
  view_root=Path('/workspace/heptatorch-view-sync-read-cache-v1')
  view_relation=(view_root/'COMPLETE_FUNCTION_INVERSE.json').read_bytes();view=json.loads(view_relation)
  old_view=view['before']['whole_utf8'].encode();new_view=view['after']['whole_utf8'].encode()
  need(pin(old_view)==dict(bytes=2793,sha256='07bd436c18f9a559c0060aeb8637793692e4ce7144ca3223a12cb53c9d754a5c')and pin(new_view)==dict(bytes=3684,sha256='df0c9f4201d32fd4872eca15ed30f2f4399f62275f7b8b37c35c991b4352b80f'),'complete modeled view function bodies')
  vp='source82/tools/current_runtime/source/units/scan3920v1_25.hepta'
  for logical in(rt,vp):
   before=source[logical];need(before.count(old_view)==1,'one exact original view body');after=before.replace(old_view,new_view)
   need(after.replace(new_view,old_view)==before,'whole immediate view inverse');a,b=funcs(before),funcs(after)
   need(set(a)==set(b)and[n for n in a if a[n]!=b[n]]==[b'to_view_sync_requires'],'all other complete bodies unchanged by view step');source[logical]=after
  need(source[vp]==(view_root/'candidate/units/scan3920v1_25.hepta').read_bytes(),'whole previously modeled provider25 endpoint')
  ns={'__name__':'formal_source_builder','__file__':str(baseline/p['builder']['path'])}
  exec(compile(current['activebuilder'],ns['__file__'],'exec'),ns)
  aggregate=ns['parse_source'](source[rt]);nm=json.loads(current['manifest'])
  nm['name']='heptatorch-current110-v10-owner-souget-view-cache-v1';nm['runtime']=dict(path='runtime.hepta',sha256=pin(source[rt])['sha256'],**{k:aggregate[k]for k in('functions','blocks','instructions')})""",1),
        ("   if row['name']=='scan3920v1_00':row['sha256']=pin(source[up])['sha256']","   if row['name']=='scan3920v1_00':row['sha256']=pin(source[up])['sha256']\n   if row['name']=='scan3920v1_25':row['sha256']=pin(source[vp])['sha256']",1),
        ("need(set(changed)=={ownpath,mp,bp,rt,up},'only exact five physical source members')","need(set(changed)=={ownpath,mp,bp,rt,up,vp},'only exact six physical source members')",1),
        ('44438','44440',None),('210456','210465',None),
        ('isolated-v10-owner-souget-fixed8-source110','isolated-v10-owner-souget-view-cache-source110',1),
        ('unchanged_files=105','unchanged_files=104',1),
        ('so_uget_complete_function_relation=pin(function_relation),','so_uget_complete_function_relation=pin(function_relation),view_complete_function_relation=pin(view_relation),',1),
        ("   a=(baseline/n).read_bytes();b=source[n]","   a=(baseline/n).read_bytes();b=so_aggregate if n==rt else source[n]",1),
        ("  plan['target_profile']={'path':PREFIX+'/PROFILE.json',**pin(current['profile'])};plan['final_files']=np['files']",
         """  for n in(rt,vp):
   a=so_aggregate if n==rt else(baseline/n).read_bytes();b=source[n];at=a.index(old_view)
   need(a[:at]+new_view+a[at+len(old_view):]==b and b[:at]+old_view+b[at+len(new_view):]==a,'whole sequential view transplant inverse')
   plan['operations'].append(dict(path=n,offset=at,before=pin(a),after=pin(b),old_utf8=old_view.decode(),new_utf8=new_view.decode()))
  need(len(plan['operations'])==65,'original58 plus exact7 sequential source edits')
  plan['target_profile']={'path':PREFIX+'/PROFILE.json',**pin(current['profile'])};plan['final_files']=np['files']""",1),
        ("need(len(changed_base)==15,'exact15 changed vs original base archive')","need(len(changed_base)==16,'exact16 changed vs original base archive')",1),
        ("plan['changed_files']=15;plan['unchanged_files']=95","plan['changed_files']=16;plan['unchanged_files']=94",1),
        ('only the three changed members','only the five small changed members',1),
        ('for n in (ownpath,mp,bp,up):payload','for n in (ownpath,mp,bp,up,vp):payload',1),
        ("  payload['tools/current_runtime/current110_souget_view_cache/SOUGET_COMPLETE_FUNCTION_INVERSE.json']=function_relation","  payload['tools/current_runtime/current110_souget_view_cache/SOUGET_COMPLETE_FUNCTION_INVERSE.json']=function_relation\n  payload['tools/current_runtime/current110_souget_view_cache/VIEW_COMPLETE_FUNCTION_INVERSE.json']=view_relation",1),
        ("'== plan[\"changed_files\"] == 15'","'== plan[\"changed_files\"] == 16'",1),
        ("'== plan[\"unchanged_files\"] == 95'","'== plan[\"unchanged_files\"] == 94'",1),
        ("'\"unchanged_source_files\": 95'","'\"unchanged_source_files\": 94'",1),
        ("'\"exact15 changed and95 unchanged members required\"'","'\"exact16 changed and94 unchanged members required\"'",1),
        ('unchanged_source_files=105','unchanged_source_files=104',1),
        ('cumulative_base_changed_files=15','cumulative_base_changed_files=16',1),
        ('Isolated v10 Owner and fixed-eight so_uget full65 machine64 original3043','Isolated v10 Owner so_uget and view cache full65 machine64 original3043',1),
        ('heptatorch-souget-fixed8-','heptatorch-souget-view-cache-',None),
        ('Restore isolated110 with v10 Owner and complete so_uget inverses','Restore isolated110 with v10 Owner and both complete HIA inverses',1),
        ('souget-fixed8-complete-original3043','souget-view-cache-complete-original3043',1),
    ]
    result={'factory':derive(BASE/'PREPARE_FORMAL_SOUGET_V3.py','PREPARE_FORMAL_COMBINED.py',edits)}
    oldblock="""  so_relations=[]
  for step,n in zip(plan['operations'][61:],('source82/tools/current_runtime/source/runtime.hepta','source82/tools/current_runtime/source/units/scan3920v1_00.hepta')):
   value=(pp/n).read_bytes();at=step['offset'];need(step['path']==n and pin(value)==step['after']==after['files'][n]and value[at:at+len(nbody)]==nbody,'whole so_uget source endpoint')
   original=value[:at]+obody+value[at+len(nbody):]
   need(pin(original)==step['before']==before['files'][n]and original[:at]+nbody+original[at+len(obody):]==value,'entire original aggregate/provider restored')
   a,b=hia(original),hia(value);need(set(a)==set(b)and[name for name in a if a[name]!=b[name]]==[b'so_uget'],'all other complete HIA bodies unchanged')
   if n.endswith('/runtime.hepta'):need(len(a)==4470,'entire4470 aggregate')
   so_relations.append(dict(path=n,before=pin(original),after=pin(value),whole_reverse_and_forward=True))"""
    newblock="""  view=parse(raw['tools/current_runtime/current110_souget_view_cache/VIEW_COMPLETE_FUNCTION_INVERSE.json'])
  ov,nv=(view[k]['whole_utf8'].encode()for k in('before','after'))
  need(pin(ov)==dict(bytes=2793,sha256='07bd436c18f9a559c0060aeb8637793692e4ce7144ca3223a12cb53c9d754a5c')and pin(nv)==dict(bytes=3684,sha256='df0c9f4201d32fd4872eca15ed30f2f4399f62275f7b8b37c35c991b4352b80f'),'exact modeled view replacement')
  combined_relations=[]
  for n,indices,changed_functions in[
   ('source82/tools/current_runtime/source/runtime.hepta',[61,63],{b'so_uget',b'to_view_sync_requires'}),
   ('source82/tools/current_runtime/source/units/scan3920v1_00.hepta',[62],{b'so_uget'}),
   ('source82/tools/current_runtime/source/units/scan3920v1_25.hepta',[64],{b'to_view_sync_requires'})]:
   final=(pp/n).read_bytes();value=final;need(pin(final)==after['files'][n],'whole combined source endpoint');steps=[]
   for i in reversed(indices):
    step=plan['operations'][i];a,b=(obody,nbody)if i in(61,62)else(ov,nv);at=step['offset']
    need(step['path']==n and pin(value)==step['after']and step['old_utf8'].encode()==a and step['new_utf8'].encode()==b and value[at:at+len(b)]==b,'exact sequential function step')
    original=value[:at]+a+value[at+len(b):]
    need(pin(original)==step['before']and original[:at]+b+original[at+len(a):]==value,'whole immediate function inverse');value=original;steps.append(i)
   need(pin(value)==before['files'][n],'entire canonical aggregate/provider restored')
   a,b=hia(value),hia(final);need(set(a)==set(b)and{name for name in a if a[name]!=b[name]}==changed_functions,'all other complete HIA bodies unchanged')
   need(all(a[name].splitlines()[0]==b[name].splitlines()[0]for name in a),'all original function signatures/effects')
   if n.endswith('/runtime.hepta'):need(len(a)==4470,'entire4470 aggregate')
   combined_relations.append(dict(path=n,before=pin(value),after=pin(final),whole_reverse_and_forward=True,reverse_operation_indices=steps,changed_functions=sorted(x.decode()for x in changed_functions)))"""
    edits=routing()+[
        ("'source82/tools/current_runtime/source/units/scan3920v1_00.hepta'},'exact five source files'","'source82/tools/current_runtime/source/units/scan3920v1_00.hepta','source82/tools/current_runtime/source/units/scan3920v1_25.hepta'},'exact six source files'",1),
        ('44438','44440',None),('210456','210465',None),
        ("len(plan['operations'])==63,'all original58 plus exact5 full source edits'","len(plan['operations'])==65,'all original58 plus exact7 full source edits'",1),
        (oldblock,newblock,1),
        ('changed5=changed,unchanged105=105,so_uget_complete_source_relations=so_relations','changed6=changed,unchanged104=104,combined_complete_source_relations=combined_relations',1),
    ]
    result['preflight_template']=derive(BASE/'CHECK_FORMAL_SOUGET.template.py','CHECK_FORMAL_COMBINED.template.py',edits)
    result['finalizer']=derive(BASE/'FINALIZE_FORMAL_SOUGET.py','FINALIZE_FORMAL_COMBINED.py',[
        ('current110_souget_fixed8','current110_souget_view_cache',None),
        ("len(rows)==21,'complete21 prepared overlay'","len(rows)==23,'complete23 prepared overlay'",1),
    ])
    result['bridge_runner']=derive(BASE/'RUN_LOCAL_BRIDGE_CHECKS.py','RUN_LOCAL_BRIDGE_CHECKS.py',[
        ("ROOT=Path('/workspace/heptatorch-souget-formal-v1')","ROOT=Path('/workspace/heptatorch-souget-view-formal-v1')",1),
        ("PACKAGE=Path('/tmp/heptatorch-souget-formal-v1/formal-combined/package')","PACKAGE=Path('/dev/shm/heptatorch-souget-view-formal-v1/formal-combined/package')",1),
        ('current110_souget_fixed8','current110_souget_view_cache',None),
    ])
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
