#!/usr/bin/env python3
"""Apply only three whole ConstantLR bodies to fixed D5 e5b9115d complete113."""
import argparse, hashlib, json, re, sys, time, traceback, types, zlib
from pathlib import Path
sys.dont_write_bytecode = True
COMMON = Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/CONSTRUCT_COMPLETE113.v2.py')
COMMON_PIN = (14309, '26b9f4c49f00a62dff4ed5c97720b824877f49d3204ee0713583af73d4499929')
PARENT_PROFILE = {'bytes': 77803, 'sha256': '11d4ba5de88f55bfb9cb208a2e3c9176a2131bfbd321e116a44765b85312b35e'}
PARENT_ENTRY = {'bytes': 11421, 'sha256': '9854f5444f7fb3a213892d24676b6158e1833f593efef376f834f6c821a9d52e'}
PARENT_RUNTIME = {'bytes': 16212284, 'sha256': 'e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2'}
PATCH_PIN = {'bytes':50773,'sha256':'b142ba3327f56609b90d305649d5eb54b5d1b63b23dfedd62ec35edf017bada3'}
RUNTIME = 'source82/tools/current_runtime/source/runtime.hepta'
UP = 'source82/tools/current_runtime/source/units/'
MANIFEST = 'source82/tools/current_runtime/source/manifest.json'
MATH = 'f64_normalization_math_r46_v1.hepta'
CHANGED = {'linearlr_command_v1','linearlr_header_valid_v1','linearlr_value_v1'}
NAME = 'current4668-native-constantlr-on-d5-v1'

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ('package','entry','patch','output'):
        ap.add_argument('--'+key,required=True)
    args = ap.parse_args()
    cb = COMMON.read_bytes()
    assert (len(cb),hashlib.sha256(cb).hexdigest()) == COMMON_PIN
    C = types.ModuleType('fixed_complete113_helpers'); C.__file__ = str(COMMON)
    exec(compile(cb,str(COMMON),'exec'),C.__dict__)
    C.cap(); start,cpu = time.monotonic(),time.process_time()
    out = Path(args.output).absolute()
    report = dict(schema='heptatorch.constantlr.d5-composition.complete113-source.v1',status='FAIL',
                  native_or_VM_or_Torch_executed=False,whole_Owner_qualification=False,
                  hard_cgroup_qualification=False,application_qualification=False)
    try:
        parent = Path(args.package).resolve(strict=True)
        ep = Path(args.entry).resolve(strict=True)
        pp = Path(args.patch).resolve(strict=True)
        C.need(not out.exists() and parent not in out.parents and out not in parent.parents,'fresh independent source output')
        out.mkdir(parents=True)
        eb = C.safe_read(ep,PARENT_ENTRY); pb = C.safe_read(pp,PATCH_PIN)
        E = C.module(eb,'fixed_linearlr_entry',ep)
        C.need(E.EXPECTED_PROFILE==PARENT_PROFILE,'whole original parent profile binding')
        ctx = E.load(parent); old = ctx['data']; B = ctx['builder']
        C.same(old['PROFILE.json'],PARENT_PROFILE,'whole parent profile')
        C.same(old[RUNTIME],PARENT_RUNTIME,'whole parent runtime')
        C.need(len(old)==113,'complete original113 population')
        C.write(out/'PARENT_SOURCE_REPORT.json',C.dump(E.check(ctx)))
        patch = E.parse(pb); parsed = B.parse_source(old[RUNTIME]); defs = parsed['definitions']
        C.need(len(defs)==4668 and set(patch['changed'])==CHANGED and patch['additions']=={},'three old functions and no new definition')
        changed = {n:r['after'].encode() for n,r in patch['changed'].items()}
        relations = {r['name']:r for r in patch['relations']}
        C.need(set(relations)==CHANGED and len(patch['relations'])==3,'exact relation population')
        for name,row in patch['changed'].items():
            before,after = row['before'].encode(),row['after'].encode()
            C.need(defs[name]==before and after==changed[name],'whole original and candidate body '+name)
            for raw,expected in ((before,row['before_pin']),(after,row['after_pin'])):
                C.need(C.pin(raw)=={k:expected[k] for k in ('bytes','sha256')},'whole body fixed pin')
        row = relations['linearlr_command_v1']; value = defs['linearlr_command_v1']
        C.need(row['kind']=='three_mode_constants_only' and len(row['edits'])==3,'three command constant edits')
        for edit in row['edits']:
            a,b = edit['before'].encode(),edit['after'].encode()
            C.need(edit['occurrences']==1 and value.count(a)==1,'single forward command edit')
            value = value.replace(a,b)
        C.need(value==changed['linearlr_command_v1'],'whole command forward')
        for edit in reversed(row['edits']):
            a,b = edit['before'].encode(),edit['after'].encode()
            C.need(value.count(b)==1,'single reverse command edit'); value = value.replace(b,a)
        C.need(value==defs['linearlr_command_v1'],'whole command inverse')
        row = relations['linearlr_header_valid_v1']
        before,after = defs['linearlr_header_valid_v1'],changed['linearlr_header_valid_v1']
        a,b = row['before'].encode(),row['after'].encode()
        C.need(row['kind']=='old_success_first_new_mode_integer_zero_only' and row['occurrences']==1,'fixed header extension')
        C.need(before.count(a)==after.count(b)==1 and before.replace(a,b)==after and after.replace(b,a)==before,'whole header forward and inverse')
        row = relations['linearlr_value_v1']; before = defs['linearlr_value_v1']; after = changed['linearlr_value_v1']
        old_header,old_blocks = before.split(b'\n',1); prefix = row['complete_added_prefix'].encode()
        C.need(row['kind']=='complete_original_blocks_retained_after_new_dispatch','fixed new arithmetic dispatch')
        C.need(row['complete_original_header'].encode()==old_header and after==prefix+old_blocks,'whole original LinearLR block suffix retained')
        C.need(old_header+b'\n'+after[len(prefix):]==before,'whole value inverse')
        runtime = old[RUNTIME]
        for name,after in changed.items():
            C.need(runtime.count(defs[name])==1,'one complete runtime original'); runtime = runtime.replace(defs[name],after)
        inverse = runtime
        for name in reversed(list(changed)):
            C.need(inverse.count(changed[name])==1,'one complete runtime reverse'); inverse = inverse.replace(changed[name],defs[name])
        C.need(inverse==old[RUNTIME],'whole runtime inverse')
        nr = B.parse_source(runtime); nd = nr['definitions']
        C.need(set(nd)==set(defs),'all4668 function names retained')
        for name,body in defs.items():
            C.need(nd[name]==changed.get(name,body),'whole body preservation '+name)
            C.need(B.signature(B.HEADER.match(body))==B.signature(B.HEADER.match(nd[name])),'all original ABI signatures')
        manifest = E.parse(old[MANIFEST]); data = dict(old); data[RUNTIME] = runtime
        census = []; unitrelations = []
        for row in manifest['units']:
            unit = row['path'].split('/')[-1]; path = UP+unit; raw = old[path]
            original = B.parse_source(raw,unit=True); candidate = raw
            if unit==MATH:
                C.need(CHANGED<=set(original['definitions']),'all changed providers in one original unit')
                for name,after in changed.items():
                    C.need(candidate.count(defs[name])==1 and original['definitions'][name]==defs[name],'one whole provider original')
                    candidate = candidate.replace(defs[name],after)
                reverse = candidate
                for name in reversed(list(changed)):
                    C.need(reverse.count(changed[name])==1,'one whole provider reverse'); reverse = reverse.replace(changed[name],defs[name])
                C.need(reverse==raw,'whole math unit inverse')
                unitrelations.append(dict(unit=unit,before=raw.decode(),after=candidate.decode(),before_pin=C.pin(raw),after_pin=C.pin(candidate)))
            q = B.parse_source(candidate,unit=True)
            C.need(q['imports']==original['imports'] and q['exports']==original['exports'],'all original import/export order unchanged')
            C.need(set(q['signatures'])==set(original['signatures']),'no declaration addition')
            C.need(len(q['signatures'])<=256 and q['blocks']<=2560 and q['instructions']<=8192,'all original per-unit caps')
            if unit=='scan3920v1_26.hepta':C.need(candidate==raw and len(q['signatures'])==256,'complete unit26 unchanged at256')
            data[path] = candidate
            census.append(dict(path=path,content=C.pin(candidate),definitions=len(q['definitions']),declarations=len(q['signatures']),blocks=q['blocks'],instructions=q['instructions'],imports=len(q['imports'])))
        C.need(len(census)==64 and len(unitrelations)==1,'one changed unit within full64')
        manifest['name']=NAME; manifest.pop('expected_native_sha256',None)
        manifest['runtime']={'path':'runtime.hepta','sha256':C.pin(runtime)['sha256'],**{k:nr[k] for k in ('functions','blocks','instructions')}}
        for row in manifest['units']:
            row['sha256']=C.pin(data[UP+row['path'].split('/')[-1]])['sha256']; row.pop('expected_object_sha256',None)
        data[MANIFEST]=C.dump(manifest)
        profile = E.parse(old['PROFILE.json']); prior = profile['source_derivation']
        profile['name']=NAME; profile['expected_native_sha256']=None
        profile['source_counts']={**{k:nr[k] for k in ('functions','blocks','instructions')},'units_planned':64}
        for name in profile['files']:profile['files'][name]=C.pin(data[name])
        profile['source_derivation']=dict(schema='heptatorch.constantlr.d5-three-body-complete113.v1',
            parent_profile=PARENT_PROFILE,parent_runtime=PARENT_RUNTIME,parent_entry=PARENT_ENTRY,parent_source_derivation=prior,
            exact_patch=PATCH_PIN,changed_functions=sorted(CHANGED),new_functions=[],protocol=patch['protocol'],
            no_new_declarations=True,all_original_ABI_and_import_export_lists_equal=True,unit26_whole_bytes_unchanged=True,
            all_original_optimizer_and_Owner_bodies_unchanged=True,original_LinearLR_mode0_mode1_blocks_unchanged=True,
            original14_limits_unchanged=True,native_execution=False,full_SOURCE_admission=False,whole_Owner_qualification=False,numerical_qualified=False)
        data['PROFILE.json']=C.dump(profile); expected=C.pin(data['PROFILE.json'])
        newentry = re.sub(rb'^EXPECTED_PROFILE = .*\n',b'EXPECTED_PROFILE = '+json.dumps(expected,separators=(',',':')).encode()+b'\n',eb,count=1,flags=re.M)
        neutral=lambda b:re.sub(rb'^EXPECTED_PROFILE = .*\n',b'EXPECTED_PROFILE = PIN\n',b,count=1,flags=re.M)
        C.need(neutral(newentry)==neutral(eb),'sole ENTRY profile pin change')
        package=out/'package'
        for name,body in data.items():C.write(package/name,body)
        C.write(out/'ENTRY.py',newentry)
        NE=C.module(newentry,'constantlr_entry',out/'ENTRY.py'); nc=NE.load(package); check=NE.check(nc)
        E.recheck(ctx); NE.recheck(nc)
        C.need(C.safe_read(pp)==pb and C.safe_read(ep)==eb and COMMON.read_bytes()==cb,'all complete controllers unchanged')
        C.need(profile['original14_limits']==ctx['profile']['original14_limits']==B.LIMITS,'all14 caps exact')
        C.need(len(data)==len(old)==113,'whole113 population retained')
        changedmembers=sorted(n for n in data if data[n]!=old[n])
        C.need(changedmembers==sorted(['PROFILE.json',RUNTIME,MANIFEST,UP+MATH]),'exact four changed members')
        proof=dict(schema='heptatorch.constantlr.d5-complete-source-inverses.v1',parent_runtime=PARENT_RUNTIME,runtime=C.pin(runtime),
            whole_runtime_inverse_equal=True,all4668_old_ABI_signatures_unchanged=True,all4665_other_old_bodies_unchanged=True,
            complete_patch=patch,unit_relations=unitrelations,all_other63_units_byte_identical=True,
            PROFILE_before=old['PROFILE.json'].decode(),PROFILE_after=data['PROFILE.json'].decode(),
            MANIFEST_before=old[MANIFEST].decode(),MANIFEST_after=data[MANIFEST].decode(),
            ENTRY_before=eb.decode(),ENTRY_after=newentry.decode(),complete64_census=census,
            all113_before=[dict(path=n,**C.pin(b)) for n,b in sorted(old.items())],
            all113_after=[dict(path=n,**C.pin(b)) for n,b in sorted(data.items())],source_check=check,common_helpers=C.pin(cb))
        rawproof=C.dump(proof); packed=zlib.compress(rawproof,6)
        C.write(out/'COMPLETE_SOURCE_RELATION.json.zlib',packed)
        C.need(zlib.decompress(packed)==rawproof,'whole proof inverse')
        C.write(out/'ALL64_CENSUS.json',C.dump(census)); C.write(out/'SOURCE_REPORT.json',C.dump(check))
        elapsed,used=time.monotonic()-start,time.process_time()-cpu
        C.need(elapsed<=90 and used<=60,'original source envelope')
        report.update(status='PASS_COMPLETE113_CONSTANTLR_ON_D5_SOURCE_ONLY',runtime=C.pin(runtime),profile=expected,entry=C.pin(newentry),
            functions=nr['functions'],blocks=nr['blocks'],instructions=nr['instructions'],units=64,complete113_files=113,
            changed_members=changedmembers,changed_functions=sorted(CHANGED),new_functions=[],
            all_original14_limits=profile['original14_limits'],whole_inverse_equal=True,
            relation=dict(encoded=C.pin(packed),decoded=C.pin(rawproof)),actual_CPU_seconds=used,actual_wall_seconds=elapsed,
            limits=dict(CPU=60,wall=90,AS=2147483648))
        C.write(out/'REPORT.json',C.dump(report)); print(json.dumps(report,sort_keys=True),flush=True); return 0
    except BaseException as error:
        report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
            actual_CPU_seconds=time.process_time()-cpu,actual_wall_seconds=time.monotonic()-start)
        if out.is_dir() and not(out/'REPORT.json').exists():C.write(out/'REPORT.json',C.dump(report))
        print(json.dumps(report,sort_keys=True),file=sys.stderr,flush=True); return 1
if __name__=='__main__':raise SystemExit(main())
