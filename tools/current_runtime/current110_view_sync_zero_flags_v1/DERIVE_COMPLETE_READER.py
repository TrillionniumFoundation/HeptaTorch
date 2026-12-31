from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parent
BASE=Path('/workspace/heptatorch-view-sync-read-cache-v1/VERIFY_COMPLETE_DELIVERY.py')
old=BASE.read_text();new=old;edits=[]
def change(before,after):
    global new
    assert new.count(before)==1,(before,new.count(before))
    new=new.replace(before,after);edits.append(dict(before=before,after=after))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

change('struct,tarfile,time,zipfile,zlib','struct,tarfile,time,types,zipfile,zlib')
change("TRANSPORT=Path('/dev/shm/heptatorch-view-sync-stage-transport-v1')","TRANSPORT=Path('/dev/shm/heptatorch-zero-flags-stage-transport-v1')")
change("PREFIX='tools/current_runtime/current110_view_sync_read_cache_v1'","PREFIX='tools/current_runtime/current110_view_sync_zero_flags_v1'")
change("LABELS=('source','build','model','model-failures','original','candidate')","LABELS=('first','source','build','prior-model','model','original','candidate')")
change("rows=json.loads((ROOT/(label.upper()+'_TRANSPORT_FILES.json')).read_bytes());transport_rows.extend(rows)","""rows=json.loads((ROOT/(label.upper()+'_TRANSPORT_FILES.json')).read_bytes());transport_rows.extend(rows)
        physical={r['name']:Path(r['path'])for r in rows}
        for r in rows:
            if 'source_stage_name'in r:physical[r['source_stage_name']]=Path(r['path'])""")
change("e=json.loads((TRANSPORT/label/'COMPLETE_STAGE.envelope.json').read_bytes());parts=[];offset=0","e=json.loads(physical[label+'/COMPLETE_STAGE.envelope.json'].read_bytes());parts=[];offset=0")
change("p=json.loads(Path(row['path']).read_bytes());b=base64.b64decode", "p=json.loads(physical[row['name']].read_bytes());b=base64.b64decode")
change("names=t.getnames();need(len(names)==len(set(names)),'no duplicate tar members')", "names=t.getnames();need(len(names)==len(set(names))and all(m.isfile()and not m.sparse for m in t.getmembers()),'ordinary unique complete tar members')")
change("    model=stages['model'];mr=", "    del inverse_raw,inverse,old,new\n    model=stages['model'];mr=")
change("    counts=collections.Counter();total_events=0;case_names=set()", """    prior_stage=stages['prior-model'];prior_report=json.loads(prior_stage['REPORT.json'])
    need(pin(prior_stage['COMPLETE_PROOF.json.gz'])==prior_report['proof']['compressed'],'entire published predecessor model compressed proof')
    prior_raw=gzip.decompress(prior_stage['COMPLETE_PROOF.json.gz']);need(pin(prior_raw)==prior_report['proof']['decoded']==proof['original137_proof'],'entire published predecessor model decoded proof')
    prior_proof=json.loads(prior_raw)
    need(len(prior_proof['cases'])==137 and prior_proof['all205_original_bodies']==proof['all205_original_bodies']and prior_proof['candidate']==proof['cache_predecessor'],'entire previous137-case model closure and cache predecessor')
    for previous,current in zip(prior_proof['cases'],proof['cases'][:137]):
        for key in('label','input','output'):need(previous[key]==current[key],'every original137 complete state pin and label')
        for key in('outcome','calls','instructions'):need(previous['old'][key]==current['old'][key],'every original137 canonical execution observation')
        need(previous['old']['events']['raw']==current['old']['events']['raw'],'all original137 canonical complete memory-event bytes')
    del prior_proof,prior_raw
    counts=collections.Counter();total_events=0;case_names=set()""")
change("        for name in('old','new'):", """        targeted=case['label'].startswith('zero-');need(('cache_predecessor'in case)==targeted,'exact targeted predecessor event coverage')
        for name in(('old','new','cache_predecessor')if targeted else('old','new')):""")
change("        cursor=0;old=traces['old']", """        if targeted:
            need(case['cache_predecessor']['outcome']==case['new']['outcome']and traces['cache_predecessor']==traces['new']and stores['cache_predecessor']==stores['new'],'all targeted byte loads/stores/first traps exactly equal to cache predecessor')
            counts['exact_predecessor_event_cases']+=1
        cursor=0;old=traces['old']""")
change("counts['cases']==137 and len(proof['mutants'])==mr['mutants_rejected']==5,'all original cases, first traps, writes and five rejected actual mutants'", "counts['cases']==279 and counts['exact_predecessor_event_cases']==142 and len(proof['mutants'])==mr['mutants_rejected']==9,'all279 cases,142 exact predecessor traces, first traps, writes and nine rejected actual mutants'")
change("    build=stages['build'];br=", "    del inputs,proof,full,before,after,state,traces,old\n    build=stages['build'];br=")
change("    original=stages['original'];candidate=stages['candidate'];reports=", """    need(br['native']['bytes']==16777216 and br['native']['sha256']=='9f20abbea14c4b73b6aa56362783f3d57f997b953c53529107d7a0a41dc8d020','exact original-cap zero-test actual image')
    for name,size,sha in [('compiler',729088,'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),('linker',450560,'9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322')]:
        need(pin(build[name])==dict(bytes=size,sha256=sha),'entire original native tool '+name)
    for process in br['processes']:
        for suffix,key in [('input','input'),('stdout','stdout'),('stderr','stderr')]:need(pin(build[process['name']+'.'+suffix])==process[key],'all complete observed native process streams')
    builder=Path('/workspace/heptatorch-owner-bulk-formal-v3/inputs/candidate/build.py').read_bytes()
    need(pin(builder)==dict(bytes=18797,sha256='96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051'),'whole original source checker')
    B={'__name__':'zero_flags_independent_build_reader','__file__':str(canonical.parent/'build.py')};exec(compile(builder,B['__file__'],'exec'),B)
    need(B['LIMITS']==br['all14_original_limits'],'all14 original native limits retained exactly')
    owner=Path('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1/restored/native-build/compiler.input').read_bytes()
    need(pin(owner)==dict(bytes=47552,sha256='fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'),'whole original v10 Owner implementation')
    def bind(p,expected):
        name=p.relative_to(canonical).as_posix()
        b=owner if name=='units/owners.hepta'else source['candidate/'+name]if name in('runtime.hepta','units/scan3920v1_25.hepta')else p.read_bytes()
        need(pin(b)['sha256']==expected,'all64 complete source bindings for actual compiled objects');return b
    manifest=json.loads(build['manifest.json']);_,units,checked_summary=B['check_sources'](manifest,canonical,bind)
    need(json.loads(enc(checked_summary))==br['source_summary']and len(units)==64,'entire independently reproduced64-source report')
    inspector_raw=Path('/workspace/heptatorch-owner-bulk-formal-v3/inputs/inspect_stack.py').read_bytes();need(pin(inspector_raw)['sha256']==B['INSPECTOR'],'whole unchanged original stack inspector')
    inspector=types.ModuleType('zero_flags_independent_machine64_reader');exec(compile(inspector_raw,'<original-stack-inspector>','exec'),inspector.__dict__)
    link=build['linker.input'];need(link[:8]==b'HIACGS01'and struct.unpack_from('<3Q',link,8)==(64,4,0)and link[32:36]==b'step'and len(link)<=B['LIMITS']['link_bytes'],'whole original-format64-object link input')
    at=36;views=[]
    for (unit,unit_source,parsed),measured in zip(units,br['complete64_objects']):
        need(at+8<=len(link),'complete actual object size prefix');size=struct.unpack_from('<Q',link,at)[0];at+=8;obj=link[at:at+size];at+=size
        need(len(obj)==size and size<=B['LIMITS']['object_bytes']and unit['name']==measured['name']and pin(unit_source)==measured['source']and pin(obj)==measured['object'],'every whole64 source/object identity and original object cap')
        views.append(inspector.inspect(unit_source,obj))
    need(at==len(link)and len(views)==64,'entire original link EOF and64-object population')
    stack=inspector.longest(views);need(json.loads(enc(stack))==br['complete64_stack']and stack['maximum_path_bytes']<=B['LIMITS']['stack_path_bytes'],'complete actual64-machine stack proof independently reproduced')
    need(len(build['heptatorch'])<=B['LIMITS']['image_bytes']and build['heptatorch'][:6]==b'\\x7fELF\\x02\\x01'and struct.unpack_from('<H',build['heptatorch'],16)[0]==2,'unchanged16MiB image cap and actual ELF64 type')
    del units,views,parsed,unit_source,obj,link,B,inspector
    original=stages['original'];candidate=stages['candidate'];reports=""")
change("    result=dict(schema='heptatorch.view-sync-read-cache.complete-frozen-delivery-readback.v1'", """    first=stages['first'];first_model=json.loads(first['MODEL_REPORT.json']);first_build=json.loads(first['NATIVE_BUILD_REPORT.json']);first_candidate=json.loads(first['FIXED_CANDIDATE_REPORT.json'])
    need(first_model['proof']==mr['proof']and first_model['counts']==mr['counts'],'second actual model exactly reproduces first observed complete proof byte identities')
    need(first_build['complete64_objects']==br['complete64_objects']and {k:first_build['native'][k]for k in('bytes','sha256')}==pin(build['heptatorch']),'second actual native build reproduces first observed64-object and image identities')
    for name in('requests.frames.bin','responses.frames.bin','frames.jsonl'):need(first_candidate['terminal'][name]==pin(candidate['trace/'+name]),'second actual complete streams reproduce all first observed whole stream identities')
    need(first_candidate['original_owner_observations']==reports['candidate']['original_owner_observations']and first_candidate['native_boundary_controls']==reports['candidate']['native_boundary_controls'],'all first140 observed Owner identities and24 whole boundary observations reproduced')
    result=dict(schema='heptatorch.zero-flags.complete-frozen-delivery-readback.v1'""")
change("mutants=5,closure_functions=205", "mutants=9,closure_functions=205,original137_preserved_exactly=True,all142_targeted_predecessor_event_sequences_exact=True")
change("native=br['native'],native_image_headroom_bytes=", "independently_reinspected_machine_objects=64,complete64_stack=stack,first_attempt_full_reports_retained=True,first_lost_large_files_observed_pins_reproduced_by_separate_second_attempt=True,original_baseline_reexecuted=False,native=br['native'],native_image_headroom_bytes=")
change("performance_interpretation='The complete measured pair did not show an end-to-end speedup. All mixed per-action samples are retained. No original3043 projection is made.'", "performance_interpretation='The complete prior baseline is reused without new execution. The separate new candidate has whole byte equality across all12220 frames,140 Owners,and24 boundaries. Wall/CPU observations are retained, but runs occurred at different times; no controlled causal speedup or original3043 projection is claimed.'")

inverse=new
for row in reversed(edits):
    assert inverse.count(row['after'])==1,row
    inverse=inverse.replace(row['after'],row['before'])
assert inverse==old
target=ROOT/'VERIFY_COMPLETE_ZERO_DELIVERY.py';assert not target.exists();target.write_text(new)
(ROOT/'COMPLETE_READER_DERIVATION.json').write_bytes(enc(dict(schema='heptatorch.zero-flags.complete-reader-derivation.v1',before=dict(file=str(BASE),**pin(old.encode()),whole_utf8=old),after=dict(file=str(target),**pin(new.encode()),whole_utf8=new),ordered_exact_replacements=edits,complete_reverse_equal=True,original60CPU90wall1GiB_bounds_unchanged=True,native_or_model_execution_added_by_reader=False)))
print(json.dumps(dict(status='COMPLETE_READER_DERIVED',after=pin(new.encode()),exact_replacements=len(edits))))
