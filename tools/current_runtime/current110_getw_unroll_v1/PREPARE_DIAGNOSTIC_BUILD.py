"""Derive the bounded original two-tool diagnostic; retain full source inverses."""
from pathlib import Path
import ast, hashlib, json

ROOT=Path('/workspace/heptatorch-getw-fixed8-v1')
OLD=Path('/workspace/heptatorch-numeric-query-journal-recovery-v2/BUILD_OWNER_QUERY_DIAGNOSTIC.recovery-v12.py')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
raw=OLD.read_bytes();text=raw.decode();steps=[]
def edit(label,before,after):
    global text
    assert text.count(before)==1,label
    prior=text;text=text.replace(before,after)
    steps.append({'name':label,'before':before,'after':after,'whole_before':pin(prior.encode()),'whole_after':pin(text.encode())})
edit('isolated exact observed inputs',
"BASE=Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/archive')\nCAND=Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/candidate-v9')\nOUT=Path('/tmp/heptatorch-numeric-query-journal-recovery-v2/diagnostic-build-recovery-v12')\nZIP=BASE/'complete.zip'",
"BASE=Path('/tmp/heptatorch-query-journal-52906211096')\nCAND=Path('/tmp/heptatorch-getw-fixed8-v1/source-attempt2/candidate')\nV10=Path('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1/restored/native-build')\nBUILDER=Path('/workspace/heptatorch-owner-bulk-formal-v3/inputs/candidate/build.py')\nOUT=Path('/tmp/heptatorch-getw-fixed8-v1/native-build-v1')\nZIP=BASE/'complete.zip'")
edit('full exact v9 formal archive',"'b07b818361429de8c8040aa864119cb7e310f4093f72efa2d7a7096937096271'","'163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e'")
edit('actual v10 builder identity',
"builder=read(CAND/'build.py');ns={'__name__':'diagnostic_builder','__file__':'/pure/tools/current_runtime/build.py'}",
"builder=read(BUILDER);need(pin(builder)=={'bytes':18797,'sha256':'96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051'},'whole actual v10 builder');ns={'__name__':'diagnostic_builder','__file__':'/pure/tools/current_runtime/build.py'}")
edit('whole getw and v10 baseline source authority',
"m=json.loads(read(CAND/'manifest.json'));owner=read(CAND/'owners.hepta')",
"""manifest_raw=read(CAND/'manifest.json');m=json.loads(manifest_raw)
            owner=read(V10/'compiler.input');owner_obj=read(V10/'compiler.stdout')
            baseline_raw=read(V10/'REPORT.json')
            need(pin(baseline_raw)=={'bytes':248184,'sha256':'05723d2bb0f53a01aa6d8bb72e24b1e2919ef5dc1b66588ff15f59c7146e1c39'},'whole actual baseline report')
            baseline=json.loads(baseline_raw);need(baseline['status']=='PASS_DIAGNOSTIC_BUILD_ONLY','actual baseline outcome')
            need(pin(owner)=={'bytes':47552,'sha256':'fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'},'complete actual v10 owners source')
            need(pin(owner_obj)=={'bytes':57656,'sha256':'231a8d87731b513a6591626cfb2e908dfd104e4a2262eb7035ca42c27a67f277'},'complete actual v10 owners object')
            baseline_image=read(V10/'heptatorch')
            need(pin(baseline_image)=={k:baseline['native'][k] for k in ('bytes','sha256')},'whole actual v10 baseline image')
            after_runtime=read(CAND/'runtime.hepta');after_unit=read(CAND/'units/scan3920v1_00.hepta')
            relation_raw=read(CAND.parent/'COMPLETE_FUNCTION_INVERSE.json');relation=json.loads(relation_raw)
            need(pin(relation_raw)=={'bytes':4658,'sha256':'c60c42a5398c1fdecf5348549c2ca28841ee8373beb268be4ff017a9d534ed0e'},'exact full getw inverse')
            old_body=relation['before']['whole_utf8'].encode();new_body=relation['after']['whole_utf8'].encode()
            old_runtime=z.read('restored/source82/tools/current_runtime/source/runtime.hepta')
            old_unit=z.read('restored/source82/tools/current_runtime/source/units/scan3920v1_00.hepta')
            need(old_runtime.count(old_body)==1 and old_unit.count(old_body)==1,'unique actual original function')
            need(old_runtime.replace(old_body,new_body)==after_runtime and old_unit.replace(old_body,new_body)==after_unit,'complete one-body full-file relationship')
            m['name']='heptatorch-v10-getw-fixed8-diagnostic-v1'
            owner_rows=[row for row in m['units'] if row['name']=='owners'];need(len(owner_rows)==1,'one exact support unit')
            owner_rows[0]['sha256']=pin(owner)['sha256']
            (OUT/'manifest.json').write_bytes(enc(m))
            result['baseline_report']=pin(baseline_raw);result['baseline_native']=pin(baseline_image)
            result['function_inverse']=pin(relation_raw)
            baseline_units={row['name']:row for row in baseline['complete64_objects']}
            need(len(baseline_units)==64,'complete actual v10 object population')""")
edit('exact complete source overlays',
"raw=owner if logical=='units/owners.hepta' else z.read('restored/source82/tools/current_runtime/source/'+logical)",
"raw={'units/owners.hepta':owner,'runtime.hepta':after_runtime,'units/scan3920v1_00.hepta':after_unit}.get(logical)\n                if raw is None:raw=z.read('restored/source82/tools/current_runtime/source/'+logical)")
edit('one compiler for exact changed provider; actual other63 objects',
"""if name=='owners':obj=run('compiler',source)
                else:
                    obj=z.read('native/result/cold/'+name+'.o')
                    need(pin(obj)=={'bytes':prior['object_bytes'],'sha256':prior['object_sha256']},'fixed original object '+name)""",
"""if name=='scan3920v1_00':
                    need(baseline_units[name]['source']==pin(old_unit),'old provider bound to actual v10 object')
                    obj=run('compiler',source)
                elif name=='owners':
                    obj=owner_obj
                    need(pin(source)==baseline_units[name]['source'] and pin(obj)==baseline_units[name]['object'],'whole actual v10 support source/object')
                else:
                    obj=z.read('native/result/cold/'+name+'.o')
                    need(pin(obj)=={'bytes':prior['object_bytes'],'sha256':prior['object_sha256']},'fixed original object '+name)
                    need(pin(source)==baseline_units[name]['source'] and pin(obj)==baseline_units[name]['object'],'whole unchanged v10 source/object '+name)""")
edit('fresh compilation role',"'fresh_compilation':name=='owners'","'fresh_compilation':name=='scan3920v1_00'")
edit('original archive complete terminal reread',
"for p,b in watched:need(p.read_bytes()==b,'all source inputs unchanged')",
"for p,b in watched:need(p.read_bytes()==b,'all source inputs unchanged')\n            with ZIP.open('rb') as f:need(hashlib.file_digest(f,'sha256').hexdigest()=='163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e','whole actual archive final read')\n            result['watched_inputs']=[{'path':str(p),**pin(b)} for p,b in watched]")
out=text.encode();ast.parse(out)
reverse=text
for step in reversed(steps):
    assert reverse.count(step['after'])==1,step['name']
    reverse=reverse.replace(step['after'],step['before'])
    assert pin(reverse.encode())==step['whole_before'],step['name']
assert reverse.encode()==raw
(ROOT/'BUILD_GETW_DIAGNOSTIC.py').write_bytes(out)
relation={'schema':'heptatorch.getw-fixed8.two-tool-controller-inverse.v1','before':{**pin(raw),'whole_utf8':raw.decode()},'after':{**pin(out),'whole_utf8':text},'steps':steps,'full_forward_reverse_replayed':True,'native_executed':False,'original_resource_block_unchanged':True}
(ROOT/'BUILD_CONTROLLER_WHOLE_INVERSE.json').write_bytes(enc(relation))
print(json.dumps({'controller':pin(out),'steps':len(steps),'full_reverse':pin(reverse.encode()),'native_executed':False},sort_keys=True))
