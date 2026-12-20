#!/usr/bin/env python3
"""Derive only current source and exact original projection pins; keep every gate."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path

def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(v,m):
    if not v:raise ValueError(m)
def module(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'checked isolated source process')
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--package',type=Path,required=True);ap.add_argument('--parent',type=Path,required=True);ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--basis',type=Path,required=True);ap.add_argument('--source-package',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    need(not a.output.exists(),'new output only')
    files={p.name:p.read_bytes() for p in a.package.iterdir() if p.is_file()};lock=json.loads(files['source-lock.json'])
    need(len(files)==14 and set(files)=={x['path'] for x in lock['files']}|{'source-lock.json'},'complete original14 package')
    need(pin(files['source-lock.json'])=={'bytes':2889,'sha256':'8d13ac2cbea9993c80e0f601d2afb78adc29f7d22e1e6851fddf7c1c3f8c2600'},'actual3838 complete projection lock')
    for row in lock['files']:need(pin(files[row['path']])=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE((a.package/row['path']).stat().st_mode)==0o644,'complete original source/mode')
    D=module('saved3840_source_derive',a.source_package/'derive.py');parent=a.parent.read_bytes();candidate=a.candidate.read_bytes();need(pin(parent)==D.PARENT,'actual3838 complete parent')
    old=D.functions(parent);new=D.functions(candidate);need(len(old)==3838 and len(new)==3840,'full function counts')
    replacements={n:fn(old[n].decode())[0].encode() for n,fn in [('f32savedfill3838_incoming_valid',D.incoming),('f32savedfill3836_metadata',D.metadata)]}
    added={'f32savedfill3840_saved_refs':D.saved_reader(old['binary_saved_audit'].decode()).encode(),'f32savedfill3840_retained_valid':(a.source_package/'retained_valid.hepta').read_bytes()}
    check=parent
    for n,b in replacements.items():need(check.count(old[n])==1,'one changed body');check=check.replace(old[n],b,1)
    suffix=b''.join(added.values());need(check+suffix==candidate,'entire parent source forward')
    restored=candidate[:-len(suffix)]
    for n,b in reversed(list(replacements.items())):need(restored.count(b)==1,'one reverse body');restored=restored.replace(b,old[n],1)
    need(restored==parent,'entire parent source inverse')
    base=a.basis/'package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1'
    B=module('saved3840_exact_builder',base/'build_portable.py');P=module('saved3840_exact_projector',a.package/'basis-project.py')
    rng=(base/'rng03.hepta').read_bytes();owners=(base/'owners.hepta').read_bytes()
    def original(raw):
        modules,definitions,edges,roots,reached=P.graph(B,raw,owners,rng)
        header=raw[:raw.index(b'fn ')]
        return header+b''.join(body for n,body in modules['core']['definitions'].items() if ('core',n) in reached)
    before=original(parent);after=original(candidate);policy=json.loads(files['policy.json'])
    need(pin(parent)=={k:policy['source'][k] for k in ('bytes','sha256')} and pin(before)=={k:policy['original_projection'][k] for k in ('bytes','sha256')},'actual old source and original projection exact')
    recovered=after
    for n,b in added.items():need(recovered.count(b)==1,'new helper stays in projected call closure');recovered=recovered.replace(b,b'',1)
    for n,b in reversed(list(replacements.items())):need(recovered.count(b)==1,'new changed body stays in projected call closure');recovered=recovered.replace(b,old[n],1)
    need(recovered==before,'entire original projection inverse')
    newpolicy=json.loads(files['policy.json']);newpolicy['source']={**pin(candidate),'functions':3840};newpolicy['original_projection']={**pin(after),'functions':B.parse_source(after)['functions']}
    text=files['policy.json'].decode();edits=[]
    for k in ('source','original_projection'):
        oldblock=json.dumps(policy[k],indent=2).replace('\n','\n  ');newblock=json.dumps(newpolicy[k],indent=2).replace('\n','\n  ')
        need(text.count(oldblock)==1,'unique whole policy value '+k);text=text.replace(oldblock,newblock,1);edits.append({'key':k,'before':oldblock,'after':newblock})
    policynew=text.encode();need(json.loads(policynew)==newpolicy and len(policynew)==len(files['policy.json']),'only two complete policy values')
    back=text
    for e in reversed(edits):need(back.count(e['after'])==1,'one complete policy inverse');back=back.replace(e['after'],e['before'],1)
    need(back.encode()==files['policy.json'],'whole policy inverse')
    oldsha=pin(files['policy.json'])['sha256'];newsha=pin(policynew)['sha256'];locktext=files['source-lock.json'].decode();need(locktext.count(oldsha)==1,'one policy lock SHA')
    locknew=locktext.replace(oldsha,newsha,1).encode();need(locknew.decode().replace(newsha,oldsha,1).encode()==files['source-lock.json'],'whole source lock inverse')
    outputs={**files,'policy.json':policynew,'source-lock.json':locknew};a.output.mkdir(parents=True)
    for n,b in outputs.items():
        with (a.output/n).open('xb') as f:f.write(b)
        (a.output/n).chmod(0o644);need((a.output/n).read_bytes()==b,'whole output readback')
    report={'schema':'heptatorch.saved3840.projection-source-derivation.v1','status':'PASS_EXACT_SOURCE_AND_PROJECTION_INVERSES_ONLY','parent':pin(parent),'source':pin(candidate),'original_parent_projection':pin(before),'original_projection':pin(after),'source_lock':pin(locknew),'policy_inverse':{'before':pin(files['policy.json']),'after':pin(policynew),'edits':edits},'lock_inverse':{'before':pin(files['source-lock.json']),'after':pin(locknew),'only_changed_row':'policy.json'},'unchanged12_files':{n:pin(b) for n,b in files.items() if n not in ('policy.json','source-lock.json')},'original_budgets_unchanged':policy['budgets']==newpolicy['budgets'],'whole_parent_inverse':True,'whole_projection_delta_inverse':True,'compiler_executed':False,'native_executed':False,'numeric_qualification_granted':False}
    out=a.output.parent/(a.output.name+'-derivation.json');out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');out.chmod(0o644)
    need(a.parent.read_bytes()==parent and a.candidate.read_bytes()==candidate and all((a.package/n).read_bytes()==b for n,b in files.items()),'all complete input rereads unchanged')
    print(json.dumps({k:report[k] for k in ('status','source','original_projection','source_lock')},sort_keys=True))
if __name__=='__main__':main()
