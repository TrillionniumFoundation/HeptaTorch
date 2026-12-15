#!/usr/bin/env python3
"""Read-only immutable artifact replay. No Torch, HIA, network or installed files.
Historical physical metadata is replayed only from the original summary and
cross-bound to the complete TAR manifest. Restored files have new identities.
"""
from pathlib import Path, PurePosixPath
import argparse, contextlib, decimal, hashlib, io, json, os, stat, sys, tarfile, types, zipfile

def need(ok, detail):
    if not ok:
        raise AssertionError(detail)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def js(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False)+'\n').encode()

def fixed_file(path, size, digest):
    p=Path(path)
    a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1, ('ordinary local transport input',str(p)))
    with p.open('rb') as f:
        b=os.fstat(f.fileno());raw=f.read();c=os.fstat(f.fileno())
    d=p.lstat()
    sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
    need(sig(a)==sig(b)==sig(c)==sig(d), ('stable transport input',str(p)))
    need(len(raw)==size and sha(raw)==digest, ('exact transport body',str(p)))
    return raw


EXPECTED_STEPS=json.loads("[{\"name\":\"Set up job\",\"number\":1,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Check out the exact candidate\",\"number\":2,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Check captured runtime discovery and process isolation\",\"number\":3,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Verify whole source lock and all Python syntax\",\"number\":4,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Formal original parser and complete38-unit SOURCE\",\"number\":5,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"First38 fresh objects and a new link from the complete2077 Add-layout source\",\"number\":6,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Second38 fresh objects and an independent new link\",\"number\":7,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Install fixed official Torch and copy a complete independent interpreter\",\"number\":8,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Collect 26 chains and 4 independent domain observations under private custody\",\"number\":9,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Rebind all120 cold artifacts and complete official reference custody\",\"number\":10,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Execute2077 Add-layout with unchanged finite30 and14 native controls\",\"number\":11,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Replay every original successful native record and17 fields\",\"number\":12,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Recheck all original sources custody and both cold builds after the baseline\",\"number\":13,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Preserve complete original baseline successes and failures\",\"number\":14,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Upload complete raw evidence\",\"number\":15,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Retry a failed evidence upload once\",\"number\":16,\"conclusion\":\"skipped\",\"status\":\"completed\"},{\"name\":\"Require a finalized artifact ID and digest\",\"number\":17,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Archive an additional compact complete reference record set\",\"number\":18,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Upload compact reference observations custody and source bindings\",\"number\":19,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Require the separately finalized compact artifact\",\"number\":20,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Post Check out the exact candidate\",\"number\":40,\"conclusion\":\"success\",\"status\":\"completed\"},{\"name\":\"Complete job\",\"number\":41,\"conclusion\":\"success\",\"status\":\"completed\"}]")

RUN_ID=49476072020
JOB_ID=152307851095
HEAD='89917308c0df1b0de215e500de9d4cfbadfd5d58'
WORKFLOW='.github/workflows/typed-chain2077-add-layout-native.yml'
SOURCE=dict(bytes=6533180,sha256='faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8',git_blob_sha1='d3b06766b3dcf30ec4715aa2063ec1ee7dc2fa38')
ELF=dict(bytes=7999488,sha256='93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56',git_blob_sha1='18327181441916408cfb5fd87723ec398ecd8032')
COUNTS=dict(cases=30,lifetimes=30,supported_inputs=26,domain_observations=4,success=30,errors=0,checkpoints=536,snapshots=1874,fields=31858,successful_backward_calls=82)
PURE_COUNTS=dict(children=44,complete_gate_replays=44,frames=736,owner_unique=734,owners=2554,readonly_bytes=0,rollback_bytes=32155104,snapshots=688)
ROOT_NAME='runner-temp/typed-chain2077-add-layout-native-ci'
ORIGINAL_ROOT='/home/runner/work/_temp/typed-chain2077-add-layout-native-ci'
MISSING=[ROOT_NAME+'/native/failure.json',ROOT_NAME+'/ci-before-failure.json',ROOT_NAME+'/ci-bind-failure.json',ROOT_NAME+'/ci-after-failure.json']

def original_api_and_log(api,artifact_sdk,log):
    import re
    need(api['schema']=='heptatorch.actual209-original2077-native44-original-api.v1'
         and api['head']==HEAD and api['run_id']==RUN_ID
         and api['attempt']==1 and api['job_id']==JOB_ID,'whole original API capsule identity')
    need(len(api['observations'])==6,'all original queued/running/terminal observations retained')
    runs=[];jobs=[]
    for observation in api['observations']:
        sdk=observation['sdk'];request=observation['request']
        need(sdk['isError'] is False,'positive retained original SDK')
        content=sdk['structuredContent']
        if 'url' in request:
            need(request['url'].startswith('https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/'+str(RUN_ID)+'?readback='),'exact original read-only run URL')
            run=json.loads(content['content'])
            need(run['id']==RUN_ID and run['run_attempt']==1 and run['head_sha']==HEAD
                 and run['path']==WORKFLOW and run['event']=='push'
                 and run['head_branch']=='codex/hia-native-20261210-closure','every retained original run identity')
            runs.append(run)
        else:
            need(request==dict(repo_full_name='TrillionniumFoundation/HeptaTorch',run_id=RUN_ID),'dedicated exact jobs request')
            need(len(content['jobs'])==1,'one complete original job in dedicated API')
            job=content['jobs'][0]
            need(job['id']==JOB_ID and job['run_id']==RUN_ID and job['name']=='final2077-add-layout','original job identity')
            jobs.append(job)
    need(len(runs)==4 and len(jobs)==2,'all original API observations examined')
    run=runs[-1];job=jobs[-1]
    need(run['status']=='completed' and run['conclusion']=='success'
         and job['status']=='completed' and job['conclusion']=='success','original terminal success')
    need(job['steps']==EXPECTED_STEPS,'every original final step, including skipped upload retry and post steps')
    need(artifact_sdk['request']==dict(repo_full_name='TrillionniumFoundation/HeptaTorch',run_id=RUN_ID)
         and artifact_sdk['sdk']['isError'] is False,'exact original dedicated artifacts request')
    artifacts=artifact_sdk['sdk']['structuredContent']['artifacts']
    need(len(artifacts)==2 and {x['id']for x in artifacts}=={16851874538,16851193995},'both complete original artifact metadata rows')
    for item in artifacts:
        need(item['workflow_run']['id']==RUN_ID and item['workflow_run']['head_sha']==HEAD
             and item['workflow_run']['head_branch']==run['head_branch']
             and item['expired'] is False,'artifact exact actual run and head')
    rows=[]
    for line in log.decode('utf-8-sig').splitlines():
        match=re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z (.*)',line)
        if match and match.group(1).startswith('{'):
            rows.append(json.loads(match.group(1)))
    need(len(rows)==68,'every complete original timestamped JSON line, excluding echoed script text')
    need(rows[0]==dict(cases=3,status='PASS_RUNTIME_DISCOVERY_ISOLATION_AND_EXIT_PROPAGATION'),'actual discovery/exit controls')
    need(rows[1]==dict(Python_modules=37,input_files=69,planned_children=44,status='PASS_WHOLE_SOURCE_PINS_AND_AST_ONLY'),'actual whole source/AST result')
    source=rows[3]
    need(source['status']=='PASS_FORMAL_SOURCE_ONLY' and source['source']==SOURCE
         and source['functions']==2077 and source['blocks']==22721 and source['instructions']==89254
         and source['units']==38 and source['core_units']==36
         and source['compiler_executed'] is False and source['runtime_qualified'] is False
         and source['formal_original_python_parser_executed'] is True
         and source['formal_original_python_partition_executed'] is True
         and source['predicted_units_fully_matched'] is True,'actual strict formal SOURCE')
    for index in (6,9):
        result=rows[index]
        need(result==dict(status='PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY',native_bytes=ELF['bytes'],
             native_sha256=ELF['sha256'],source_bytes=SOURCE['bytes'],source_sha256=SOURCE['sha256'],
             result_executable_executed=False,tool_processes=39,toolchain_bootstrapped=False,units=38),'both actual independent cold receipts')
    need(rows[12]==dict(status='PASS_REFERENCE_CAPTURE_COMPLETE30',counts=COUNTS)
         and rows[14]==dict(status='PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION',counts=COUNTS,wheel_members=12567),'actual complete30 reference population')
    need(rows[61]==dict(child_count=44,frames=736,independent_domain_observations=4,native_control_children=14,
         owners=2554,snapshots=688,status='PASS_FINITE_STRICT_ORACLE_AND_OWNER',supported_lifetimes=26),'entire actual native44 final stdout')
    need(rows[62]==dict(status='PASS_FULL_RECORD_REPLAY',counts=PURE_COUNTS),'entire actual pure44 final stdout')
    need(rows[64]==dict(status='PASS_FINITE30_AND44_CHILDREN_WITH_FULL_PURE_REPLAY',
         original_native_failed=False,source=SOURCE,elf=ELF,general_autograd_qualified=False),'entire actual postexecution result')
    return run,job,artifacts,rows

def verify_embedded_reports(bodies,absolute,proof,actual,logrows):
    def raw(relative):return bodies[ROOT_NAME+'/'+relative]
    def obj(relative):return json.loads(raw(relative))
    before=obj('ci-before.json');binding=obj('binding/report.json')
    executed=obj('binding/execution-binding.json');after=obj('after/report.json')
    native=obj('native/report.json');replay=obj('replay/report.json');pair=obj('binding/pair.json')
    need(before['source']==SOURCE and before['expected_elf']==ELF
         and before['planned_children']==44 and before['reference_count']==30
         and before['supported_lifetimes']==26 and before['independent_domain_rows']==4
         and before['native_control_children']==14,'original CI-before population and source')
    need(before['complete_sources']==after['complete_sources'] and len(after['complete_sources'])==71,'all71 original source facts unchanged in original after report')
    need(binding['status']=='PASS_ALL12_ACTUAL_SLOTS_AND_ORIGINAL_ADMISSION'
         and binding['source']==SOURCE and binding['elf']==ELF and binding['reference_counts']==COUNTS
         and binding['full_original_reference_reader'] is True and binding['full_source_and_two_cold_bound'] is True
         and binding['historical_qualification_transferred'] is False and binding['product_numeric_gate_executed'] is False,'complete original pre-native binding receipt')
    need(binding['binding']==dict(path=ORIGINAL_ROOT+'/binding/execution-binding.json',
         identity=pin(raw('binding/execution-binding.json'))),'exact actual external binding bytes')
    slots=['source_actual','source_root','cold_actual','cold_root','qualification_manifest','artifact_inventory','elf',
           'reference_actual','reference_root','build_report','build_manifest','cold_report']
    need(binding['slot_names']==slots and all(executed[k] is not None for k in slots)
         and executed['state']=='BOUND_FOR_EXECUTION' and executed['source']==SOURCE and executed['elf']==ELF
         and executed['functions']==2077 and executed['objects']==38 and executed['tool_processes']==39
         and executed['artifacts']==120 and len(executed['artifact_inventory'])==120,'all12 actual slots and complete120 source-specific inventory')
    need(raw('binding/pair.json')==raw('after/pair.json'),'entire original before/after pair byte identity')
    need(pair['source']==SOURCE and pair['native']=={k:ELF[k]for k in('bytes','sha256')}
         and pair['functions']==2077 and pair['units_per_build']==38 and pair['equal_complete_artifacts']==120
         and pair['compile_link_processes']==78 and pair['candidate_executed'] is False
         and pair['Torch_executed'] is False and pair['runtime_qualified'] is False
         and pair['complete_external_build_input_custody_rechecked'] is True,'actual pair report exact finite source/cold scope')
    projected={k:v for k,v in pair.items()if k not in('actual_native_artifact_records','complete_rechecked_records')}
    need(projected==logrows[15]==logrows[63],'complete pair stdout is exactly frozen report projection')
    inventories=pair['actual_native_artifact_records']
    compared=pair['original_complete_pair_result']['compared_artifacts']
    need(len(inventories)==2 and len(compared)==120
         and len(pair['complete_rechecked_records'])==431,'all reported431 input and240 artifact facts preserved')
    inode_sets=[]
    for index,inventory in enumerate(inventories):
        need(set(inventory)==set(compared) and len(inventory)==120,'exact full artifact names per independent build')
        need(sum(name.endswith('.o')for name in inventory)==38,'38 actual fresh object identities per build')
        inodes=set()
        for name,fact in inventory.items():
            meta=fact['physical'];need(len(meta)==7 and all(type(v)is int for v in meta),'lossless original artifact physical metadata')
            need(fact['bytes']==meta[2] and stat.S_ISREG(meta[3]) and stat.S_IMODE(meta[3])==fact['mode']
                 and meta[6]==1 and {k:fact[k]for k in('bytes','sha256')}==compared[name],'complete artifact identity and original byte comparison result')
            need(fact['path']==ORIGINAL_ROOT+'/'+('first'if index==0 else'second')+'/native/'+name,'exact original artifact path')
            need((meta[0],meta[1])not in inodes,'all original artifact inodes distinct within build');inodes.add((meta[0],meta[1]))
        inode_sets.append(inodes)
    need(not inode_sets[0]&inode_sets[1],'all two-build artifact inodes independent')
    need(native['status']=='PASS_FINITE_STRICT_ORACLE_AND_OWNER' and native['source']==SOURCE and native['elf']==ELF
         and native['functions']==2077 and native['objects']==38 and native['artifacts']==120
         and native['reference_proof']==proof and native['child_count']==len(native['cases'])==44
         and native['frames']==736 and native['owners']==2554 and native['snapshots']==688
         and native['supported_lifetimes']==26 and native['independent_domain_observations']==4
         and native['native_control_children']==14 and native['native_domain_refusal_children']==4
         and native['H_executed'] is False and native['Torch_executed'] is False
         and native['general_autograd_qualified'] is False,'whole original native report, no transferred qualification')
    official={row['case_id']:row for row in actual}
    supported=[r['case_id']for r in actual if r['domain']=='candidate-supported-finite']
    domains=[r['case_id']for r in actual if r['domain']!='candidate-supported-finite']
    controls=['typed-chain218-control-'+str(dtype)+'-'+kind for dtype in(5,6)
              for kind in('prior-overflow','merge-overflow','depth9','empty-parent','nonfinite-inf','nonfinite-nan','shape')]
    need([v['case_id']for v in native['cases']]==supported+domains+controls,'all26+4+14 original children in original order')
    child_rows=[];totals=dict(frames=0,owners=0,snapshots=0,physical_snapshots=0)
    for index,(case,line)in enumerate(zip(native['cases'],logrows[17:61])):
        result=case['result'];kind='supported'if index<26 else'domain'if index<30 else'control'
        need(case['kind']==kind and result['case_id']==case['case_id'] and result['child_exit']==0,'original child kind/identity/terminal')
        if index<30:need(case['recipe']==official[case['case_id']]['recipe'],'whole unmodified original reference recipe')
        need(line==dict(case_id=case['case_id'],kind=kind,status=result['status'],child_exit=result['child_exit'],
             frames=result['frames'],owners=result['owners']),'every complete original child stdout matches original report')
        need(result['status']==('PASS_STRICT_ORACLE_AND_OWNER'if index<26 else'PASS_COMPLETE_OWNER_ROLLBACK'),'original supported versus refusal outcome retained')
        need(type(result['snapshots'])is list and type(result['physical_snapshots'])is list,'both original snapshot populations are complete lists')
        for k in('frames','owners'):totals[k]+=result[k]
        totals['snapshots']+=len(result['snapshots'])
        totals['physical_snapshots']+=len(result['physical_snapshots'])
        child_rows.append(line)
    need(totals==dict(frames=736,owners=2554,snapshots=688,physical_snapshots=688),'all original child report populations recomputed')
    need(replay['status']=='PASS_FULL_RECORD_REPLAY' and replay['counts']==PURE_COUNTS
         and replay['source']==SOURCE and replay['elf']==ELF and replay['native_executed'] is False
         and replay['Torch_executed'] is False and replay['original_native_and_reference_preserved'] is True,'complete stored original pure outcome')
    need(after['status']=='PASS_FINITE30_AND44_CHILDREN_WITH_FULL_PURE_REPLAY'
         and after['source']==SOURCE and after['elf']==ELF and after['full_reference_proof']==proof
         and after['original_native_failed'] is False and after['general_autograd_qualified'] is False
         and after['all_original_sources_and_cold_artifacts_unchanged'] is True
         and after['numerical_failure_not_normalized'] is True and after['product_rerun'] is False,'entire successful finite original after receipt')
    need({k:replay[k]for k in after['original44_replay']}==after['original44_replay'],'whole original repeated pure report equal')
    for relative,table in(('native/report.json','native_records'),('replay/report.json','replay_records')):
        item=after[table]['report.json']
        need(item['identity']==pin(raw(relative)) and item['path']==ORIGINAL_ROOT+'/'+relative,'complete original report byte binding from after census')
    need(after['complete_pair']==dict(path=ORIGINAL_ROOT+'/after/pair.json',identity=pin(raw('after/pair.json'))),'complete after pair binding')
    return dict(full_source_fact_count=71,original_reference_counts=COUNTS,native_children=child_rows,
        native_totals=totals,original_pure_counts=PURE_COUNTS,reported_pair_artifacts_per_build=120,
        reported_pair_input_facts=431,reported_pair_compile_link_processes=78,
        original_after_input_facts=len(after['complete_inputs']),raw_native_child_records_downloaded=False,
        cold_artifact_bodies_in_compact=False,stored_original_reports_fully_read=True,
        local_native_or_cold_decoder_reexecution=False)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--zip',required=True,type=Path)
    ap.add_argument('--api',required=True,type=Path)
    ap.add_argument('--log',required=True,type=Path)
    ap.add_argument('--artifacts-sdk',required=True,type=Path)
    ap.add_argument('--output',required=True,type=Path)
    a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated stdlib-only receiver')
    need(not a.output.exists(),'new independent receiver output')
    zraw=fixed_file(a.zip,2940236,'9836b3c0307bb83d6671f5b9836d399a1aeca40ea8f0cbae72dba1fb1441d5c1')
    araw=fixed_file(a.api,132247,'1ef36f630c240e076584dd0621a40642d79cfe47cf28c2e26180b6a1a65bb90c')
    log=fixed_file(a.log,169823,'6756ff520c6ceb61e3e430381210f7d9c513237dc26c21ba06f8cb929da29e63')
    art_raw=fixed_file(a.artifacts_sdk,2236,'bfc1cb0fce404e6269eb5b07390ba8fc0c16a4a9ddf3982aab5048e97845c1d4')
    api=json.loads(araw);run,job,artifacts,logrows=original_api_and_log(api,json.loads(art_raw),log)
    compact=next(v for v in artifacts if v['id']==16851874538)
    full=next(v for v in artifacts if v['id']==16851193995)
    need(compact['size_in_bytes']==len(zraw) and compact['digest']=='sha256:'+sha(zraw),'entire ZIP bound to original compact artifact')
    need(full['size_in_bytes']==948346005 and full['digest']=='sha256:b3bad7fd4d1640d79763a5d00b2bf4275c0515d3461fbf889a56516d2d994148','large artifact metadata only')
    z=zipfile.ZipFile(io.BytesIO(zraw))
    wanted=['native-evidence.tar','SHA256SUMS','manifest.json','compact-selection.json']
    need(z.namelist()==wanted and not z.comment,'complete four-member compact ZIP')
    zip_rows={}
    for info in z.infolist():
        need(info.compress_type==zipfile.ZIP_DEFLATED and not (info.flag_bits&1)
            and stat.S_ISREG(info.external_attr>>16) and info.file_size<=64000000,'ordinary bounded ZIP member')
        raw=z.read(info)
        need(len(raw)==info.file_size,'ZIP full body through CRC validation')
        zip_rows[info.filename]=pin(raw)
    traw=z.read('native-evidence.tar');mraw=z.read('manifest.json');m=json.loads(mraw)
    need(len(traw)==35256320 and sha(traw)=='ab6cb6fc4b30f0db023b05efc3e6c04bda167e8a55391156f3526e7f6fdc6ec9','whole TAR')
    need(len(mraw)==67986 and sha(mraw)=='1718bcc827975445cf463df65b4d3d1c57eec149c9a50a62f0285c27a0d835bd','whole archive manifest')
    need(z.read('SHA256SUMS')==(sha(traw)+'  native-evidence.tar\n'+sha(mraw)+'  manifest.json\n').encode(),'exact SHA256SUMS')
    need(m['schema']=='heptatorch-evidence-archive-v1' and m['qualification']=='transport-only'
        and m['missing_inputs']==MISSING and m['archive']==dict(path='native-evidence.tar',sha256=sha(traw),size=len(traw)),'exact original transport schema')
    roots={'runner-temp':'/home/runner/work/_temp','workspace':'/home/runner/work/HeptaTorch/HeptaTorch'}
    need(m['source_roots']==roots,'two original capture roots')
    tf=tarfile.open(fileobj=io.BytesIO(traw),mode='r:')
    members=tf.getmembers()
    need(len(members)==len(m['members'])==192,'complete TAR member count')
    bodies={};historical={};absolute={};kind_counts={};total=0;end=0
    for member,row in zip(members,m['members']):
        name=member.name.rstrip('/') if member.isdir() else member.name
        path=PurePosixPath(name)
        need(name==row['path'] and str(path)==name and not path.is_absolute()
            and '..' not in path.parts and path.parts[0] in roots and len(path.parts)>1
            and name not in historical,'unique canonical archived path')
        need(member.mode==int(row['mode'],8) and member.uid==row['uid'] and member.gid==row['gid'],'complete member mode/uid/gid')
        need('mtime' in member.pax_headers and
            decimal.Decimal(member.pax_headers['mtime'])*1000000000==row['mtime_ns'],'lossless original nanosecond mtime')
        kind=row['kind'];kind_counts[kind]=kind_counts.get(kind,0)+1
        if kind=='file':
            need(member.isreg() and 'hardlink_to' not in row,'all archived bodies are ordinary, not hardlinks')
            stream=tf.extractfile(member);raw=stream.read()
            need(stream.read(1)==b'' and len(raw)==member.size==row['size'] and sha(raw)==row['sha256'],'full original member body/SHA')
            bodies[name]=raw;total+=len(raw)
        elif kind=='directory':
            need(member.isdir() and member.size==0,'original directory header')
        elif kind=='symlink':
            need(member.issym() and member.size==0 and member.linkname==row['target']
                and sha(os.fsencode(member.linkname))==row['target_sha256'],'original link text only, never followed')
        else:raise AssertionError(('unsupported original type',kind))
        historical[name]=row
        fullpath=str(PurePosixPath(roots[path.parts[0]]).joinpath(*path.parts[1:]))
        need(fullpath not in absolute,'unique original absolute path')
        absolute[fullpath]=name
        end=max(end,member.offset_data+((member.size+511)//512)*512)
    need(kind_counts==dict(file=158,directory=23,symlink=11) and total==34929277,'full member census')
    need(len(traw)-end>=1024 and not any(traw[end:]),'complete zero tail through TAR EOF')
    for name,row in historical.items():
        for parent in PurePosixPath(name).parents:
            if str(parent) in historical:
                need(historical[str(parent)]['kind']=='directory','no traversal of archived link or file')
    for name in m['requested_inputs']:
        path=PurePosixPath(name)
        need((name in MISSING and name not in historical) or (name not in MISSING and name in historical),'every original selection or exact absent failure path represented')
    need(set(historical)=={n for n in historical if any(n==s or n.startswith(s+'/') for s in m['requested_inputs'])},'no member outside requested selection')

    selection=json.loads(z.read('compact-selection.json'))
    need(selection['status']=='COMPLETE_REFERENCE23_TRANSPORT'
         and selection['archive_bytes']==len(traw) and selection['archive_sha256']==sha(traw)
         and selection['manifest_bytes']==len(mraw) and selection['manifest_sha256']==sha(mraw)
         and selection['missing_inputs']==MISSING and selection['whole_payload_bytes']==total
         and selection['whole_payload_file_count']==158 and selection['original_reference_rows']==30
         and selection['original_fields_per_snapshot']==17 and selection['reference23_complete'] is True
         and selection['original_reference_outcome']=='success' and selection['original_snapshots_not_rewritten'] is True
         and selection['original_full_archive_and_upload_unchanged'] is True
         and selection['original_full_artifact_retains_installed_bodies'] is True
         and selection['installed_bodies_reverified_by_this_transport'] is False
         and selection['no_reference_or_native_execution'] is True and selection['numerical_qualification'] is False,
         'whole compact selection and explicit absent bulky bodies boundary')
    for name,row in historical.items():
        if row['kind']=='symlink':
            need(name.startswith('runner-temp/combined-ci/stage-processes/')
                 and name.endswith('/runtime-bin/node') and row['target']=='/usr/local/bin/node'
                 and row['mode']=='0777','all11 exact original Node links are metadata only')
    root=ORIGINAL_ROOT+'/chain-reference'
    repo='/home/runner/work/HeptaTorch/HeptaTorch'
    srcroot=repo+'/tools/ci/typed_view_chain218_2077_add_v1'
    reference_receipt_raw=bodies[ROOT_NAME+'/binding/reference-recheck.json']
    need(len(reference_receipt_raw)==24267
         and sha(reference_receipt_raw)=='7c552250277baf3f238119805cf08afc7d01f0a60d290109a419ff6ed8a28c84','whole original reference authority receipt')
    reference_receipt=json.loads(reference_receipt_raw)
    need(reference_receipt['status']=='PASS_ORIGINAL_REFERENCE30_WHOLE_CUSTODY_READER'
         and reference_receipt['actual_fields_per_snapshot']==17 and reference_receipt['all30_rows_read'] is True
         and reference_receipt['normalization'] is False and reference_receipt['official_private_members']==12567,
         'original reference reader receipt scope')
    facts=reference_receipt['complete_inputs']
    need(len(facts)==32,'all original complete-reader physical facts')
    for original_path,fact in facts.items():
        need(original_path in absolute,'original physical fact has an archived body')
        name=absolute[original_path];row=historical[name];raw=bodies[name]
        meta=fact['physical_metadata']
        need(set(fact)=={'bytes','sha256','physical_metadata'} and len(meta)==7
            and all(type(v)is int for v in meta),'exact original physical integer schema')
        need(fact['bytes']==len(raw)==row['size']==meta[2] and fact['sha256']==sha(raw)==row['sha256']
            and stat.S_ISREG(meta[3]) and stat.S_IMODE(meta[3])==int(row['mode'],8)
            and meta[4]==row['mtime_ns'] and meta[6]==1,'historical fact cross-bound to full body and exact archive mode/mtime')
    allpaths=set(absolute)
    for v in list(allpaths):allpaths.update(str(x) for x in PurePosixPath(v).parents)
    class ArchivePath(PurePosixPath):
        def resolve(self,strict=False):
            need(self.is_absolute() and '..' not in self.parts and str(self) in allpaths,'archive path resolves only within verified original population')
            return self
        def iterdir(self):
            names=sorted(v for v in allpaths if str(PurePosixPath(v).parent)==str(self))
            return iter(ArchivePath(v) for v in names)
        def rglob(self,pattern):
            need(pattern=='*','only original full census glob')
            return iter(ArchivePath(v) for v in sorted(absolute) if v.startswith(str(self)+'/'))
        def lstat(self):
            name=absolute[str(self)];row=historical[name]
            if row['kind']=='file':
                need(str(self) in facts,'original file census requires original physical fact')
                v=facts[str(self)]['physical_metadata']
                return types.SimpleNamespace(st_dev=v[0],st_ino=v[1],st_size=v[2],st_mode=v[3],st_mtime_ns=v[4],st_ctime_ns=v[5],st_nlink=v[6])
            need(row['kind']=='directory','no symlink enters original reference census')
            return types.SimpleNamespace(st_mode=stat.S_IFDIR|int(row['mode'],8))
    instances=[]
    class ArchiveInputs:
        def __init__(self):
            self.rows={};instances.append(self)
        def read(self,path,expected=None):
            path=str(ArchivePath(path).resolve(strict=True))
            need(path in facts,'all original input reads require recorded physical provenance')
            name=absolute[path];raw=bodies[name];fact=facts[path]
            need(len(raw)==fact['bytes'] and sha(raw)==fact['sha256'],'whole immutable archived input on every read')
            if expected is not None:
                need(expected==dict(bytes=len(raw),sha256=sha(raw)),'whole expected body')
            if path in self.rows:need(self.rows[path]==fact,'original historical fact stable across replay')
            self.rows[path]=fact
            return raw
        def json(self,path,expected=None):return json.loads(self.read(path,expected))
        def recheck(self):
            old=dict(self.rows)
            for path in old:self.read(path)
            need(old==self.rows,'all original archive-backed inputs rechecked')
            return old

    original_source_pins={}
    def original_module(name,relative,digest):
        fullpath=srcroot+'/native/'+relative
        raw=bodies[absolute[fullpath]]
        need(sha(raw)==digest,('exact unchanged original reader',relative))
        module=types.ModuleType(name);module.__file__=fullpath
        sys.modules[name]=module
        exec(compile(raw,fullpath,'exec',dont_inherit=True,optimize=0),module.__dict__)
        original_source_pins[relative]=pin(raw)
        return module
    support=original_module('reader_support','reader_support.py','e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191')
    records=original_module('reference_records','reference_records.py','6dc8fe6e938bdf8d5917de7d5ccdee06588ff4b1f86889d40ee782c6578d0f8d')
    records.Path=ArchivePath
    inputs=ArchiveInputs()
    actual,proof=records.read_all(ArchivePath(root),ArchivePath(repo),inputs)
    need(proof==reference_receipt['proof'] and inputs.recheck()==facts
         and len(instances)==1,'unchanged complete original30 reader exactly reproduces entire original proof and32 historical inputs')
    need(proof['counts']==COUNTS,'actual30 full17 reference counts')
    reference23={name:pin(raw)for name,raw in bodies.items()if name.startswith(ROOT_NAME+'/chain-reference/')}
    required=selection['required_on_reference_success']
    need(len(required)==len(set(required))==72 and all(name in bodies for name in required),'all72 required original reference, custody and source selections are present')
    need(len(reference23)==23 and set(reference23)=={name for name in required if name.startswith(ROOT_NAME+'/chain-reference/')},'all23 original reference records equal their exact subset of the72 required selections')
    original_lines=bodies[absolute[root+'/reference/observations.jsonl']].splitlines(keepends=True)
    need(len(original_lines)==30,'whole30 original observation lines')
    observations=[]
    for raw,row in zip(original_lines,actual):
        need(json.loads(raw)==row,'unchanged reader returned each entire original row')
        observations.append(dict(case_id=row['case_id'],dtype=row['dtype'],domain=row['domain'],status=row['status'],
            raw_line=pin(raw),checkpoints=len(row['timeline']),snapshots=row['snapshots'],
            successful_backward_calls=row['successful_backward_calls']))
    reports=verify_embedded_reports(bodies,absolute,proof,actual,logrows)
    stage_receipts=[]
    for name,raw in sorted(bodies.items()):
        if name.startswith('runner-temp/combined-ci/stage-processes/') and name.endswith('/runner.json'):
            receipt=json.loads(raw);base=name[:-len('runner.json')]
            need(receipt['started'] is True and receipt['exit_code']==0 and receipt['stdout_EOF'] is True
                 and receipt['stderr_EOF'] is True and receipt['forced_cleanup'] is False
                 and receipt['cleanup_errors']==[] and receipt['running_descendants_after_cleanup']==[]
                 and receipt['terminated_process_groups']==[] and not receipt.get('timed_out')
                 and not receipt.get('execution_error'),'every original outer supervised stage completed cleanly')
            streams={}
            for stream in('stdout','stderr'):
                value=bodies[base+'runner.'+stream]
                need(len(value)==receipt[stream+'_bytes'] and sha(value)==receipt[stream+'_sha256'],'whole original outer stage stream through EOF')
                streams[stream]=pin(value)
            stage_receipts.append(dict(path=name,receipt=pin(raw),argv=receipt['argv'],streams=streams))
    need(len(stage_receipts)==11,'all11 original outer supervised stages')
    a.output.mkdir(parents=True,mode=0o700)
    leaf_pins={}
    for name,raw in bodies.items():
        target=a.output/'original-regular'/name
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb')as f:f.write(raw)
        os.chmod(target,0o600)
        need(target.read_bytes()==raw,'whole restored body reread under its separate new local identity')
        leaf_pins[name]=pin(raw)
    (a.output/'original-reference-proof-reproduced.json').write_bytes(js(proof))
    (a.output/'original-log-json-rows.json').write_bytes(js(logrows))
    result=dict(schema='heptatorch.actual209.complete-compact-and-original-reference30-replay.v1',
        status='PASS_COMPLETE_COMPACT_AND_UNCHANGED_REFERENCE30_READER',
        run=dict(id=RUN_ID,attempt=1,job_id=JOB_ID,head_sha=HEAD,workflow=WORKFLOW,conclusion='success'),
        original_API=pin(araw),original_log=pin(log),original_artifact_SDK=pin(art_raw),
        original_log_complete_JSON_rows=68,original_final_steps=job['steps'],
        compact_artifact=dict(id=16851874538,zip=pin(zraw)),
        full_artifact=dict(id=16851193995,bytes=full['size_in_bytes'],digest=full['digest'],body_downloaded=False),
        ZIP_members=zip_rows,TAR=dict(headers=192,kind_counts=kind_counts,regular_bytes=total,
            all_regular_bodies_complete=True,original_symlinks_preserved_as_metadata_not_followed=True,
            nanoseconds_lossless=True,complete_zero_tail=True,original_missing_failure_paths=MISSING),
        original_reader=dict(complete_original_modules=original_source_pins,original_reader_function_bodies_changed=False,
            explicit_archive_Path_and_Inputs_adapter=True,whole_original_proof_reproduced=pin(js(proof)),
            original_physical_facts=32,complete_original_historical_facts=facts,
            original_physical_facts_are_historical_not_restored_inodes=True,
            complete_original_reference_files=23,whole_original_proof=proof),
        actual_counts=COUNTS,whole30_original_rows=observations,original_reference23=reference23,
        original_outer_stages=stage_receipts,stored_original_reports=reports,all_regular_members=leaf_pins,
        actual_boundaries=dict(Torch_rerun=False,HIA_executed=False,new_native_qualification=False,
            full17_raw_reference_records_verified=True,installed_12567_bodies_in_compact=False,
            original_installation_before_after_receipts_verified=True,local_installed_custody_replayed=False,
            raw_native_children_and_Owner_bodies_downloaded=False,local_full44_native_decoder_replayed=False,
            entire_original_native_pure_after_reports_read=True,
            reference_outcomes_not_normalized=True,original_errors_preserved=True))
    (a.output/'verification.json').write_bytes(js(result))
    print(json.dumps(dict(status=result['status'],verification=pin(js(result)),counts=COUNTS,
        archive_headers=192,regular_bytes=total,original_outer_stages=11),sort_keys=True))
if __name__=='__main__':main()
