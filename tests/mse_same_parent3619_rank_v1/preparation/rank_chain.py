#!/usr/bin/env python3
"""Preserve both complete source ancestors when binding the same-parent63 rank successor."""
from pathlib import Path
import ast,hashlib,json,re
SOURCE={'bytes':11677464,'sha256':'5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae'}
OLD_LOCK={'bytes':20145,'sha256':'0606ee0745ab32ea86405617efbe8e73e2524991efdd6fb3b3189d4ffa0076c5'}
RANK_LOCK={'bytes':3166,'sha256':'883ea2a61045ff251a5398ae262100ac4c8092bb4aaa134096390d3815591851'}
PROOF={'bytes':117308,'sha256':'bedb43be59e786c76ba7f8979ab4a5a29167a27b4695e790b2ffc1fc92e4b87b'}
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def namespace(raw,name):
    ns={'__name__':name,'__file__':str(HERE/(name+'.py'))};exec(compile(raw,name,'exec'),ns);return ns
def subset(files,prefix):return {p[len(prefix):]:b for p,b in files.items() if p.startswith(prefix)}
def census(files,lock_name,expected):
    need(pin(files[lock_name])==expected,'entire frozen source lock '+lock_name)
    lock=json.loads(files[lock_name]);need(set(files)==set(lock['files'])|{lock_name},'entire frozen source census')
    for p,want in lock['files'].items():
        need(pin(files[p])==want,'whole frozen source '+p)
        if p.endswith('.py'):ast.parse(files[p],filename=p)
    return lock
def inverse(before,after,changes):
    s=before.decode();r=after.decode()
    for e in changes:
        need(e['before']!=e['after'] and s.count(e['before'])==e['count'],'whole source forward count')
        s=s.replace(e['before'],e['after'])
    for e in reversed(changes):
        need(r.count(e['after'])==e['count'],'whole source inverse count')
        r=r.replace(e['after'],e['before'])
    need(s.encode()==after and r.encode()==before,'complete original source forward and inverse')
def replace(raw,changes,label):
    s=raw.decode();events=[]
    for old,new in changes:
        need(old!=new and s.count(old)==1,'single complete edit '+label)
        s=s.replace(old,new);events.append(dict(before=old,after=new,count=1))
    result=s.encode();inverse(raw,result,events)
    if label.endswith('.py'):ast.parse(result,filename=label)
    return result,dict(target=label,original=pin(raw),derived=pin(result),changes=events,whole_original_inverse=True)
def bases(old,rank):
    need(len(old)==117 and len(rank)==20,'all117 and all20 physical source files')
    census(old,'source-lock.json',OLD_LOCK);census(rank,'source-lock.json',RANK_LOCK)
    original=namespace(old['check_source.py'],'original_same_parent_factory')['check'](old)
    need(original['basis']['cases']==63 and original['basis']['cycles']==126 and
         original['basis']['snapshots']==756 and original['basis']['fields']==9072 and
         not original['numerical_qualification'],'entire original63 source qualification')
    records=json.loads(rank['whole-factory-inverses.json'])['records']
    need(len(records)==3,'three complete original rank factory inverses')
    for rec in records:
        before,after=rank[rec['basis']],rank[rec['target']]
        need(pin(before)==rec['original'] and pin(after)==rec['derived'],'whole rank template identity')
        inverse(before,after,rec['changes'])
    need(pin(rank['actual-source-proof.json'])==PROOF,'entire actual rank source proof')
    proof=json.loads(rank['actual-source-proof.json'])
    previous=namespace(rank['rank-admission.py'],'whole_rank_proof')['admit_rank'](proof,SOURCE)
    need(previous==proof['complete_v4_source_proof'],'entire previous v4 source proof returned')
    need(rank['basis/native-factory.py']==old['basis-current-factory/factory.py'] and
         rank['basis/source-check.py']==old['basis-current-factory/source_check.py'],'same full current factory ancestor')
    return dict(original=original,rank_source=SOURCE,complete_rank_source_proof=PROOF,
                whole_rank_factory_inverses=3,original63_reference_unchanged=True)
def expected_bound(rank,native,cold_manifest,cold_job):
    need(type(native)==dict and set(native)=={'bytes','sha256'} and
         type(native['bytes']) is int and 0<native['bytes']<=16777216 and
         re.fullmatch('[0-9a-f]{64}',native['sha256']),'actual bounded image identity')
    need(type(cold_manifest)==dict and set(cold_manifest)=={'bytes','sha256'} and
         type(cold_manifest['bytes']) is int and cold_manifest['bytes']>0 and
         re.fullmatch('[0-9a-f]{64}',cold_manifest['sha256']),'complete actual cold source manifest identity')
    need(re.fullmatch('[a-zA-Z0-9-]+',cold_job),'exact original cold job identity')
    files={};records=[]
    image=('"__ACTUAL_RANK_IMAGE_SHA256__"',repr(native['sha256']))
    cold=('COLD_MANIFEST={"bytes":0,"sha256":"__ACTUAL_RANK_COLD_MANIFEST_SHA256__"}','COLD_MANIFEST='+repr(cold_manifest))
    for template,target,changes in [
        ('templates/native-factory.py','factory-v1/factory.py',[image,cold]),
        ('templates/source-check.py','factory-v1/source_check.py',[image]),
        ('templates/pure-factory.py','pure-factory-v1/factory.py',[image])]:
        raw,rec=replace(rank[template],changes,target);files[target]=raw
        records.append(dict(template=template,target=target,original=rec['original'],derived=rec['derived'],changes=rec['changes']))
    for before,after in [
        ('native-controller.py','factory-v1/basis-controller-template.py'),
        ('pure-controller.py','pure-factory-v1/basis-controller-template.py'),
        ('basis-compare.py','pure-factory-v1/basis-compare.py'),
        ('previous-compare.py','pure-factory-v1/previous-compare.py'),
        ('previous-inverse.json','pure-factory-v1/previous-inverse.json')]:
        files[after]=rank['basis/'+before]
    for directory in ('factory-v1','pure-factory-v1'):
        children={p[len(directory)+1:]:pin(b) for p,b in sorted(files.items()) if p.startswith(directory+'/')}
        files[directory+'/source-lock.json']=encoded(dict(schema='heptatorch.mse3619.rank-bound-factory.source.v1',
            files=children,source=SOURCE,native=native,cold_manifest=cold_manifest,cold_job_id=cold_job,
            original_observation_and_numerical_rules_unchanged=True,full_cold_admission_still_required=True,
            native_executed=False,numerical_qualification=False))
    files['binding-inverses.json']=encoded(dict(records=records,complete_previous_factory_inverse=True,
        whole_actual_images_read=True,source=SOURCE,native=native,cold_manifest=cold_manifest))
    need(len(files)==11,'complete root binding output census')
    return files
def render(old,rank,bound,bridge_raw):
    bases(old,rank)
    cm=json.loads(bound['factory-v1/source-lock.json'])
    native,cold_manifest,cold_job=cm['native'],cm['cold_manifest'],cm['cold_job_id']
    need(bound==expected_bound(rank,native,cold_manifest,cold_job),'entire real root binding output reproduced')
    original=namespace(old['factory.py'],'original_same_parent_factory_body')
    new_factory=bound['factory-v1/factory.py'];new_checker=bound['factory-v1/source_check.py']
    need(original['literal'](new_factory,'SOURCE')==SOURCE and
         original['literal'](new_factory,'IMAGE_SHA')==native['sha256'] and
         original['literal'](new_factory,'COLD_MANIFEST')==cold_manifest,'actual bound current factory literals')
    records=[];files=dict(old)
    fchanges=[(original['assignment'](old['factory.py'],'SOURCE'),'SOURCE='+repr(SOURCE)),
              (original['assignment'](old['factory.py'],'IMAGE_SHA'),'IMAGE_SHA='+repr(native['sha256'])),
              (original['assignment'](old['factory.py'],'FACTORY_PIN'),'FACTORY_PIN='+repr(pin(new_factory))),
              (original['assignment'](old['factory.py'],'CHECKER_PIN'),'CHECKER_PIN='+repr(pin(new_checker)))]
    files['factory.py'],rec=replace(old['factory.py'],fchanges,'factory.py');records.append(rec)
    old_condition="need(F['SOURCE']==dict(bytes=11677336,sha256='6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34') and F['IMAGE_SHA']=='0170a74788ff9857267fe8a0c5aff5b63ed07cb540218089f9936c0621d2ca65','actual3619 candidate identity')"
    new_condition="need(F['SOURCE']=="+repr(SOURCE)+" and F['IMAGE_SHA']=="+repr(native['sha256'])+",'actual3619 candidate identity')"
    anchor="    old={p.removeprefix('basis-supplement/'):raw for p,raw in files.items() if p.startswith('basis-supplement/')}"
    chain=("    need(pin(files['rank_chain.py'])=="+repr(pin(bridge_raw))+",'whole frozen rank bridge')\n"
           "    chain=namespace(files['rank_chain.py'],HERE/'rank_chain.py','same_parent_complete_rank_chain')\n"
           "    chain['check'](files)\n"+anchor)
    old_controls="      ('whole_original_checker_removed','factory.py',b\"current_process=child('whole-current3619-source'\",b\"current_process=child('not-the-whole-current-source'\"),"
    new_controls=old_controls+"\n"+(
      "      ('missing_complete_rank_proof','basis-rank-factory/actual-source-proof.json',b'PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY',b'PASS_INCOMPLETE_RANK_SOURCE'),\n"
      "      ('wrong_root_rank_image','basis-rank-bound/factory-v1/source-lock.json',b'"+native['sha256']+"',b'"+('f' if native['sha256'][0]!='f' else 'e')+native['sha256'][1:]+"'),\n"
      "      ('rank_proof_bridge_removed','check_source.py',b\"    chain['check'](files)\",b\"    pass # removed complete rank chain\"),")
    cchanges=[(original['assignment'](old['check_source.py'],'FACTORY_PIN'),'FACTORY_PIN='+repr(pin(new_factory))),
              (original['assignment'](old['check_source.py'],'CHECKER_PIN'),'CHECKER_PIN='+repr(pin(new_checker))),
              (old_condition,new_condition),(anchor,chain),(old_controls,new_controls)]
    files['check_source.py'],rec=replace(old['check_source.py'],cchanges,'check_source.py');records.append(rec)
    for name,new in [('basis-current-factory/factory.py',new_factory),('basis-current-factory/source_check.py',new_checker)]:
        files[name],rec=replace(old[name],[(old[name].decode(),new.decode())],name);records.append(rec)
    for name,raw in old.items():files['basis-previous-factory/'+name]=raw
    for name,raw in rank.items():files['basis-rank-factory/'+name]=raw
    for name,raw in bound.items():files['basis-rank-bound/'+name]=raw
    files['rank_chain.py']=bridge_raw
    files['rank-bridge-inverses.json']=encoded(dict(schema='heptatorch.mse-same-parent3619.rank-bridge.v1',
        records=records,previous_factory_source_lock=OLD_LOCK,root_rank_source_lock=RANK_LOCK,
        complete_root_bound_output_files=11,source=SOURCE,native=native,cold_manifest=cold_manifest,
        all_original117_source_files_retained=True,all_root20_source_files_retained=True,
        all_original63_cases_and_numerical_bodies_unchanged=True,first_gradient_version=1,second_gradient_version=2,
        full_current_physical_factory_still_required=True,native_executed=False,numerical_qualification=False))
    files.pop('source-lock.json')
    files['source-lock.json']=encoded(dict(schema='heptatorch.mse-same-parent3619.rank-bound-factory-source.v1',
        files={p:pin(b) for p,b in sorted(files.items())},source=SOURCE,native=native,
        old_source_lock=OLD_LOCK,root_rank_source_lock=RANK_LOCK,reference_unchanged=True,numerical_qualification=False))
    return files
def check(files):
    old=subset(files,'basis-previous-factory/');rank=subset(files,'basis-rank-factory/');bound=subset(files,'basis-rank-bound/')
    expected=render(old,rank,bound,files['rank_chain.py'])
    need(files==expected,'every complete rank-bound same-parent factory byte')
    need(files['check_generated.py']==old['check_generated.py'],'complete original generated-source checker unchanged')
    need(subset(files,'basis-supplement/')==subset(old,'basis-supplement/'),'all110 original supplement files unchanged')
    return dict(files=len(files),source=SOURCE,native=json.loads(files['source-lock.json'])['native'],
                original_factory_files=117,root_rank_factory_files=20,root_bound_files=11,
                all_previous_source_predicates_retained=True,original63_reference_unchanged=True,
                native_executed=False,numerical_qualification=False)
