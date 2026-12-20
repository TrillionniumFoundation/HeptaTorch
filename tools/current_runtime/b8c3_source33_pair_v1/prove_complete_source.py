#!/usr/bin/env python3
"""Complete source and 31-unit lineage; no owner or numerical qualification."""
import argparse, hashlib, json, re, runpy, shutil, sys, time, traceback, types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREVIOUS=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-numeric-clone-release-recovery-v1')
RESTORED=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-compatibility776-recovery3-v1/half-restored-originals-v1/restored-original-paths')
OLD_ROOT=RESTORED/'var/tmp/HeptaTorch-root-original35-NG-direct-v1/actual-v1/candidate/tools/current_runtime/source'
OLD_ADMISSION=RESTORED/'var/tmp/HeptaTorch-compatibility776-original35-ng-adapters-v1/ng-source33-candidate-v4/candidate/tools/current_runtime/successor_admission'
CANONICAL_PATH=RESTORED/'tmp/HeptaTorch-original35-ai395-physical-preparation-v2/actual-v1/prepared/callback-originals-repository/tools/current_runtime/source/runtime.hepta'
NEW='36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5'
MIDDLE='d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53'
OLD='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
CANONICAL='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
PROFILE='7d59db27dbd5951b9042528422ea612ff5c02fcb682d697adeec6a2175614157'
PAIR='9d1e55e3f82cabb8afdd644ba9758fc4fd223d98f970a7aada9f3b25cc5872d1'
BINDER='7b25163900c2f08dce89407b655f49751372400ce9bdee95bebcca484642acbf'
OLD_TRANSITION='bea53bfd8001378af7d468973c709e238c6a327199820ca20de15b8df8294c90'
assert hashlib.sha256((HERE/'admit_current_pair.py').read_bytes()).hexdigest()==BINDER
util=runpy.run_path(str(HERE/'admit_current_pair.py'),run_name='source_only_helpers')
sha,enc,need,Inputs,physical=[util[k] for k in ('sha','encoded','need','Inputs','physical')]
def put(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    path.chmod(mode)
    need(path.read_bytes()==raw,'complete output bytes')
def module(path,raw,name):
    obj=types.ModuleType(name);obj.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),obj.__dict__)
    return obj
def one(raw,before,after):
    need(raw.count(before)==1,'one complete forward/inverse anchor')
    return raw.replace(before,after,1)
def definitions(raw):
    matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S))
    rows={m[1].decode():m[0] for m in matches}
    need(len(matches)==len(rows) and raw.split(b'\n',1)[0]+b'\n'+b''.join(rows.values())==raw,'all source bytes and ordered definitions')
    return rows

RELEASE={
 'typedclone2711_previous_tensor_row_release':('2f67ed2e756be6dcd0e4c8d8a6f870f63ac66d9de2f3b8067093980bb442f558','6cf896a14bb2f4915196c53170890aecabf88a52f14744f7bc448c78afe29a8b'),
 'graph_collect_since':('0ce7ac90003ece9dc86a1c3ac92fa14be860c3760740618281952fa66367acde','93d4f5b333a0407dc2a31a0cfc5aa7b20120864e5b96a67200472e8053eb1db3')}
RESHAPE_GIT={
 ('before','to_command'):'c38b085f36d434ce7ea3c49072fd4def17a3d881',
 ('before','shape_alias'):'5849a99f896b6e68efe3cdcdafa60028442bddb5',
 ('after','to_command'):'9603c76419d28e17bb54deda57cd64e7fc3364fa',
 ('after','shape_alias'):'c4a992598a6e4e0cdfced7e7d127503216706f9e'}
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'run -I -S -B')
    need(shutil.disk_usage(HERE).free>=180_000_000,'source proof space reserve')
    a.output.mkdir(parents=True,exist_ok=False)
    started=time.monotonic();inputs=Inputs();copies={}
    report=dict(schema='heptatorch.source33.current-complete-source-origin.v1',status='RUNNING',source_sha256=NEW,
      source33_qualified=False,original35_qualified=False,owner_domains_qualified=False,numerical_qualification_transferred=False,
      native_executed=False,compiler_executed=False,Torch_executed=False,default_modified=False,full_pytorch_rewrite_complete=False)
    def take(path,rel,expected=None):
        raw=inputs.bind(path,expected);mode=inputs.records[str(path)]['physical']['mode'];dest=a.output/'inputs'/rel
        put(dest,raw,mode)
        copies[rel]=dict(original_path=str(path),bytes=len(raw),sha256=sha(raw),mode=mode,copy_physical=physical(dest))
        return raw
    try:
        inputs.bind(Path(__file__).resolve());inputs.bind(HERE/'admit_current_pair.py',BINDER)
        pair=json.loads(inputs.bind(HERE/'pair-admission/report.json',PAIR))
        need(pair['status']=='PASS_ORIGINAL_STRICT_READER_AND_66_COMPLETE_PRODUCT_PAIRS_ONLY' and pair['source_sha256']==NEW,'actual current pair')
        profile_raw=inputs.bind(HERE/'pair-admission/actual-profile.json',PROFILE);profile=json.loads(profile_raw)
        current_root=HERE/'candidate/tools/current_runtime/source'
        middle_root=PREVIOUS/'basis/candidate/tools/current_runtime/source'
        current=inputs.bind(current_root/'runtime.hepta',NEW)
        middle=take(middle_root/'runtime.hepta','middle/runtime.hepta',MIDDLE)
        original=take(OLD_ROOT/'runtime.hepta','old/runtime.hepta',OLD)
        canonical=take(CANONICAL_PATH,'canonical800.hepta',CANONICAL)
        need(tuple(map(len,(current,middle,original,canonical)))==(11903854,11888527,11882484,2664217),'complete source byte denominators')
        release=[]
        for name,digests in RELEASE.items():
            bodies=[]
            for phase,digest in zip(('before','after'),digests,strict=True):
                raw=take(PREVIOUS/'patch'/('bodies-'+phase)/(name+'.hepta'),'release/bodies-'+phase+'/'+name+'.hepta',digest)
                need(definitions(b'hia-asm.v1 hepta.hia.program.v8 proof\n'+raw)=={name:raw},'one exact lifetime body')
                bodies.append(raw)
            release.append(tuple(bodies))
        inverse=current
        for before,after in reversed(release):inverse=one(inverse,after,before)
        need(inverse==middle,'whole36e91 inverse equals actual d666')
        forward=middle
        for before,after in release:forward=one(forward,before,after)
        need(forward==current,'whole d666 forward equals actual36e91')
        patch=HERE/'git-source-v2/tools/f64_contiguous_leaf_reshape_v1'
        shape={'before':{},'after':{}}
        for (phase,name),oid in RESHAPE_GIT.items():
            raw=take(patch/('bodies-'+phase)/(name+'.hepta'),'reshape/bodies-'+phase+'/'+name+'.hepta')
            need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==oid,'entire published Git body')
            shape[phase][name]=raw
        helper=take(patch/'f64reshape_alias_v1.hepta','reshape/f64reshape_alias_v1.hepta','ce6f9ad49f8d704c537cc8943ff1290908e106991221254fd0d651929595e62d')
        need(middle.endswith(helper) and middle.count(helper)==1,'one whole appended helper')
        inverse=middle[:-len(helper)]
        for name in reversed(tuple(shape['before'])):inverse=one(inverse,shape['after'][name],shape['before'][name])
        need(inverse==original,'whole d666 inverse equals actual0613')
        forward=original
        for name in shape['before']:forward=one(forward,shape['before'][name],shape['after'][name])
        need(forward+helper==middle,'whole0613 forward equals actual d666')
        old_defs,mid_defs,new_defs=map(definitions,(original,middle,current))
        changed=sorted(n for n in old_defs if old_defs[n]!=new_defs.get(n))
        added=sorted(set(new_defs)-set(old_defs))
        need(tuple(map(len,(old_defs,mid_defs,new_defs)))==(3747,3748,3748)
          and changed==['graph_collect_since','shape_alias','to_command','typedclone2711_previous_tensor_row_release']
          and added==['f64reshape_alias_v1'] and list(new_defs)==list(old_defs)+added,'complete exact source change population/order')
        old_manifest=json.loads(take(OLD_ROOT/'manifest.json','old/manifest.json','4883fdc2533aed20be59469e994df3fa772f1aceaab243fa073f5dc2069e71d1'))
        mid_manifest=json.loads(take(middle_root/'manifest.json','middle/manifest.json','e63ac98b67b684c4459c64e254f65996a6365eeff3ef0868faa3ad921ed09052'))
        new_manifest=json.loads(inputs.bind(current_root/'manifest.json','909931b2fcb111a87ceabab1b7dce4b19f1101d629e1d751e9dc15db5a1bfdc5'))
        need(len(old_manifest['units'])==len(mid_manifest['units'])==len(new_manifest['units'])==31,'all31 exact units')
        headers={m[1].decode():m.group().split(b' entry(')[0]+b' external()\n' for m in re.finditer(
          rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n',middle,re.M)}
        units=[];changed_units=[]
        for ou,mu,nu in zip(old_manifest['units'],mid_manifest['units'],new_manifest['units'],strict=True):
            need(ou['name']==mu['name']==nu['name'] and ou['path']==mu['path']==nu['path'],'complete ordered unit locations')
            rel=Path(ou['path'])
            need(not rel.is_absolute() and '..' not in rel.parts,'contained unit')
            old_raw=take(OLD_ROOT/rel,'old/'+rel.as_posix(),ou['sha256'])
            mid_raw=inputs.bind(middle_root/rel,mu['sha256'])
            new_raw=inputs.bind(current_root/rel,nu['sha256'])
            replayed=old_raw
            for name in shape['before']:
                if shape['before'][name] in replayed:replayed=one(replayed,shape['before'][name],shape['after'][name])
            if shape['before']['shape_alias'] in old_raw:
                export=re.search(rb'^exports\(([^\n]*)\)\n',replayed,re.M)
                need(export is not None,'unit exports')
                replayed=one(replayed,export.group(),b'exports('+export[1]+b',f64reshape_alias_v1)\n')+helper
            if replayed!=old_raw:
                declared=set(re.findall(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\(',replayed,re.M))
                called=set(re.findall(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}',replayed))
                export=re.search(rb'^exports\([^\n]*\)\n',replayed,re.M)
                imports=b''.join(headers[n.decode()] for n in sorted(called-declared))
                replayed=replayed[:export.end()]+imports+replayed[export.end():]
            need(replayed==mid_raw,'whole published reshape unit replay: '+ou['name'])
            for before,after in release:
                if before in replayed:replayed=one(replayed,before,after)
            need(replayed==new_raw,'whole lifetime unit replay: '+ou['name'])
            if old_raw!=new_raw:changed_units.append(ou['name'])
            units.append(dict(name=ou['name'],old_sha256=sha(old_raw),middle_sha256=sha(mid_raw),current_sha256=sha(new_raw),whole_both_stages_exact=True))
        need(changed_units==['scan3920v1_04','scan3920v1_26','scan3920v1_27'],'exact three changed units')
        old_transition=take(OLD_ADMISSION/'transition.py','old-admission/transition.py',OLD_TRANSITION)
        old_contract=take(OLD_ADMISSION/'source-transition.json','old-admission/source-transition.json','ff03ac3bac79aeaba5a0dccb42adea7ae37632c50cacfde7d5c1dbab4fc2841a')
        old_delta=take(OLD_ADMISSION/'delta.hepta','old-admission/delta.hepta','c5a49de3278a291193d76c4d87d86a0c5010852ac3272ef2da4b0226aaa2fc56')
        old_module=module(OLD_ADMISSION/'transition.py',old_transition,'original0613_to800')
        restored,old_proof=old_module.restore(original,canonical,old_delta,json.loads(old_contract))
        need(restored==canonical and old_proof['whole_source_inverse_exact'] and old_proof['whole_round_trip_exact'],'actual full original0613 canonical round trip')
        inputs.recheck()
        increment=dict(schema='heptatorch.source33.current-source-increment-inverse.v1',
          status='PASS_COMPLETE36e91_D666_0613_CANONICAL800_INVERSES_ONLY',source_sha256=NEW,middle_source_sha256=MIDDLE,
          previous_source_sha256=OLD,canonical_source_sha256=CANONICAL,functions=3748,previous_functions=3747,canonical_functions=800,
          changed_from0613=changed,added_from0613=added,changed_units_from0613=changed_units,units=units,
          both_whole_increment_forward_and_inverse_bytes_equal=True,all31_whole_unit_forward_bytes_equal=True,
          original_canonical_round_trip=old_proof,whole_source_inverse_verified=True,all_inputs_unchanged=True,
          source33_qualified=False,owner_domains_qualified=False,numerical_qualification_transferred=False,native_executed=False)
        increment_raw=enc(increment)
        put(a.output/'increment-inverse.json',increment_raw)
        edits=[(("CURRENT_SOURCE = '"+OLD+"'").encode(),("CURRENT_SOURCE = '"+NEW+"'").encode()),
               (b'CURRENT_BYTES = 11882484',b'CURRENT_BYTES = 11903854')]
        transition=old_transition
        for before,after in edits:transition=one(transition,before,after)
        reverse=transition
        for before,after in reversed(edits):reverse=one(reverse,after,before)
        need(reverse==old_transition,'entire transition inverse; only two source-envelope literals')
        put(a.output/'transition.py',transition)
        new_profile=dict(profile,complete_new_source_inverse_still_required=False,actual_complete_source_inverse_sha256=sha(increment_raw))
        reverse_profile=dict(new_profile)
        del reverse_profile['actual_complete_source_inverse_sha256']
        reverse_profile['complete_new_source_inverse_still_required']=True
        need(enc(reverse_profile)==profile_raw,'complete pair-profile inverse after source-only additions')
        put(a.output/'actual-profile.json',enc(new_profile))
        component=json.loads(inputs.bind(HERE/'source-check/build.json'))
        need(component['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and component['source_sha256']==NEW,'actual current source-check receipt')
        component=dict(component,whole_source_inverse_verified=True,source_increment_report_sha256=sha(increment_raw))
        new_module=module(a.output/'transition.py',transition,'current36e91_to800')
        contract,delta,inverse=new_module.create(canonical,current,new_profile,component)
        restored,check=new_module.restore(current,canonical,delta,contract)
        need(restored==canonical and check==inverse and inverse['whole_round_trip_exact'],'new complete canonical round trip replay')
        put(a.output/'source-transition.json',enc(contract))
        put(a.output/'delta.hepta',delta)
        put(a.output/'canonical800-inverse.json',enc(inverse))
        put(a.output/'transition-derivation.json',enc(dict(before_sha256=OLD_TRANSITION,after_sha256=sha(transition),
          replacements=[dict(before=x.decode(),after=y.decode(),count=1) for x,y in edits],
          whole_file_inverse_exact=True,original_create_and_restore_bodies_unchanged=True)))
        inputs.recheck()
        for rel,row in copies.items():
            p=a.output/'inputs'/rel
            need(physical(p)==row['copy_physical'] and sha(p.read_bytes())==row['sha256'],'copied input unchanged')
        report.update(status='PASS_WHOLE_CURRENT_SOURCE_TO_CANONICAL800_ONLY',functions=3748,units=31,canonical_functions=800,
          changed_canonical_functions=len(inverse['changed_functions']),added_canonical_functions=len(inverse['added_functions']),
          unchanged_canonical_functions=inverse['unchanged_functions'],increment_inverse_sha256=sha(increment_raw),
          actual_profile_sha256=sha(enc(new_profile)),transition_implementation_sha256=sha(transition),source_transition_sha256=sha(enc(contract)),
          delta_sha256=sha(delta),canonical_inverse_sha256=sha(enc(inverse)),old_pair_profile_sha256=PROFILE,actual_pair_report_sha256=PAIR,
          new_physical_source_inverse_executed=True,all_inputs_unchanged=True,inputs=inputs.records,copied_inputs=copies,elapsed_seconds=time.monotonic()-started)
        put(a.output/'report.json',enc(report))
        print(json.dumps({k:report[k] for k in ('status','source_sha256','functions','units','canonical_functions','changed_canonical_functions',
          'added_canonical_functions','unchanged_canonical_functions','actual_profile_sha256','elapsed_seconds')},sort_keys=True))
        return 0
    except BaseException:
        report.update(status='FAIL_CURRENT_COMPLETE_SOURCE_INVERSE',error=traceback.format_exc(),
                      inputs=inputs.records,copied_inputs=copies,elapsed_seconds=time.monotonic()-started)
        put(a.output/'report.json',enc(report))
        print(report['error'],file=sys.stderr)
        return 1

if __name__=='__main__': raise SystemExit(main())
