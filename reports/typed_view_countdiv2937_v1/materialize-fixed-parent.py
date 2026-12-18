import hashlib,importlib.util,json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parent
FN=re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def funcs(s,n):
    ms=list(FN.finditer(s));f={m[1]:m[0]for m in ms};assert len(ms)==len(f)==n;return f
def rename(body,a,b):
    old='fn '+a+'(';assert body.startswith(old)and body.count(old)==1;return body.replace(old,'fn '+b+'(',1)
def stage(text,n,kernel,changed,helpers,prefix,expected):
    original=funcs(text,n);raw=kernel.read_bytes();k=funcs(raw.decode(),len(changed)+len(helpers));assert set(k)==set(changed+helpers)
    result=text
    for name in changed:assert result.count(original[name])==1;result=result.replace(original[name],k[name],1)
    added=[k[h]for h in helpers]
    for name in changed:added.append(rename(original[name],name,prefix+'previous_'+name.removeprefix('leaflayout2849_')))
    result+=''.join(added);assert pin(result.encode())==expected,(n,pin(result.encode()))
    return result,{'parent_functions':n,'kernel':pin(raw),'kernel_path':str(kernel),'source':expected,'changed':changed,'added_functions':helpers+[prefix+'previous_'+name.removeprefix('leaflayout2849_')for name in changed]}
parent=pathlib.Path('/workspace/scratch/c10d27f434b9/four-axis2904-local816-v2/build/cold/aggregate.hepta');raw=parent.read_bytes();assert pin(raw)==dict(bytes=9536677,sha256='07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6')
text=raw.decode();records=[];public=['leaflayout2849_geometry','leaflayout2849_plan','leaflayout2849_decode']
text,record=stage(text,2904,ROOT/'five-axis-kernel.hepta',public,['pentaleaf2904_'+n for n in ['unique','geometry','axis','plan','decode']],'pentaleaf2904_',dict(bytes=9621655,sha256='d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033'));records.append(record)
text,record=stage(text,2912,ROOT/'general-kernel.hepta',public,['leafmap2912_'+n for n in ['domain','swap','sift','sort','fill','unique','discard','build','geometry','decode']],'leafmap2912_',dict(bytes=9657236,sha256='9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06'));records.append(record)
kernel=pathlib.Path('/workspace/scratch/c10d27f434b9/heptatorch-root-v13/readonly-hia-controls-actual-v1/original-four-body-kernel.hepta');kraw=kernel.read_bytes();assert pin(kraw)==dict(bytes=22060,sha256='10a50ececeb14e85dd3cae1af91b2277a963cb80a1c704c1f8f87b41b031c990')
original=funcs(text,2925);k=funcs(kraw.decode(),4);name='leafmap2912_geometry';assert text.count(original[name])==1
text=text.replace(original[name],k[name],1)+''.join(k['leafpure2925_'+n]for n in ['radices','difference','unique'])+rename(original[name],name,'leafpure2925_previous_geometry')
assert pin(text.encode())==dict(bytes=9679306,sha256='b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5')
out=ROOT/'fixed-parents';out.mkdir(exist_ok=False);(out/'parent2929.hepta').write_text(text)
composer=pathlib.Path('/dev/shm/heptatorch-bf16-layout2934-recovered-c10d-v1/sources/compose.py');sp=importlib.util.spec_from_file_location('full_original2934_compose',composer);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
combined,report=m.compose(out/'parent2929.hepta');assert pin(combined)==dict(bytes=9706126,sha256='3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b')
(out/'parent2934.hepta').write_bytes(combined);(out/'original2934-source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
proof={'status':'PASS_EXACT_2934_SOURCE_MATERIALIZATION_ONLY','original2904':dict(path=str(parent),**pin(raw)),'extension_stages':records,'readonly2929_kernel':dict(path=str(kernel),**pin(kraw)),'original2934_composer':dict(path=str(composer),**pin(composer.read_bytes())),'source':pin(combined),'native_executed':False,'old_native_qualification_transferred':False}
(out/'materialization.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':proof['status'],'source':proof['source']}))
