#!/usr/bin/env python3
"""Stream complete fixed CI originals and publish bounded non-forced Git batches.

Every artifact is frozen by original run/job/ZIP digest. Original native jobs
are never rerun. All original member bodies survive the complete packet restore.
"""
import argparse
import base64
import hashlib
import importlib.util
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import shutil
import sys
import tarfile
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
REPOSITORY = 'TrillionniumFoundation/HeptaTorch'
API = 'https://api.github.com/repos/' + REPOSITORY
PART_BYTES = 393216

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def git_blob(raw):
    return hashlib.sha1(('blob ' + str(len(raw)) + '\0').encode() + raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()

def save(path, value):
    with path.open('xb') as stream:
        stream.write(encoded(value))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, url):
        return None

class Git:
    def __init__(self):
        need(os.environ.get('GITHUB_REPOSITORY') == REPOSITORY, 'fixed authorized repository')
        self.token = os.environ['HEPTATORCH_GIT_TOKEN']
        self.opener = urllib.request.build_opener(NoRedirect)

    def request(self, route, body=None, redirect=False):
        need(body is None, "this client only reads official repository resources")
        need(route.startswith('/') and '..' not in route and not route.startswith('//'),
             'fixed repository API route')
        headers = {'Accept': 'application/vnd.github+json',
                   'Authorization': 'Bearer ' + self.token,
                   'X-GitHub-Api-Version': '2022-11-28',
                   'User-Agent': 'HeptaTorch-complete-CI-preserver'}
        data = None if body is None else json.dumps(body).encode()
        if data is not None:
            headers['Content-Type'] = 'application/json'
        for attempt in range(5):
            request = urllib.request.Request(API + route, data=data, headers=headers)
            try:
                with self.opener.open(request, timeout=90) as response:
                    raw = response.read()
                need(not redirect, 'expected official signed artifact redirect')
                return json.loads(raw)
            except urllib.error.HTTPError as error:
                if redirect and error.code in (301, 302, 303, 307, 308):
                    location = error.headers['Location']
                    parsed = urllib.parse.urlparse(location)
                    need(parsed.scheme == 'https' and parsed.hostname and not parsed.username
                         and not parsed.password, 'official HTTPS download location')
                    return location
                if error.code in (429, 500, 502, 503, 504) and attempt < 4:
                    time.sleep(min(2 ** attempt, 16))
                    continue
                raise RuntimeError('GitHub API request failed with HTTP ' + str(error.code)) from None
            except urllib.error.URLError:
                if attempt < 4:
                    time.sleep(min(2 ** attempt, 16))
                    continue
                raise RuntimeError('GitHub API network request failed') from None
        raise RuntimeError('exhausted GitHub API attempts')

    def download(self, route, path, expected):
        location = self.request(route, redirect=True)
        digest, count = hashlib.sha256(), 0
        try:
            # The repository credential is never forwarded to the signed host.
            request = urllib.request.Request(location, headers={'User-Agent': 'HeptaTorch-CI'})
            with urllib.request.urlopen(request, timeout=120) as response, path.open('xb') as stream:
                while True:
                    block = response.read(65536)
                    if not block:
                        break
                    count += len(block)
                    need(count <= expected['bytes'], 'bounded whole official download')
                    digest.update(block)
                    stream.write(block)
        except (urllib.error.URLError, urllib.error.HTTPError):
            raise RuntimeError('official redirected download failed') from None
        actual = dict(bytes=count, sha256=digest.hexdigest())
        need(actual == expected, 'whole official download digest')
        return actual

def safe_name(name):
    relative = PurePosixPath(name)
    need(name and str(relative) == name and not relative.is_absolute()
         and '..' not in relative.parts and '\\' not in name, 'safe original artifact member')
    return relative


def validate_paired2743(plan, archive, lookup):
    report_raw = archive.read('new2743/report.json')
    report = json.loads(report_raw)
    need(report['status'] == 'PASS_TYPED_CLONE_OF_VIEW2743_SOURCE_AND_PAIRED_COLD_ONLY'
         and report['functions'] == 2743 and report['parent_functions'] == 2732
         and report['native_units'] == 53 and report['native_processes'] == 108
         and report['products_each'] == 166 and report['whole_parent_inverse']
         and report['unchanged_parent_functions'] == 2724,
         'entire actual paired2743 CI result')
    need(report['source'] == plan['source'] and report['native'] == plan['native'],
         'exact new whole HIA and native image')
    need(not report['native_application_executed'] and not report['Torch_executed']
         and not report['tensor_runtime_qualified'] and not report['default_image_promoted'],
         'retain original build-only execution scope')
    manifest_raw = archive.read('parent2732/capsule-manifest.json')
    need(pin(manifest_raw) == plan['capsule_manifest'], 'whole fixed parent capsule manifest')
    manifest = json.loads(manifest_raw)
    need(len(manifest['members']) == 244, 'entire parent input population')
    for name, wanted in manifest['members'].items():
        actual = lookup['parent2732/' + name]
        need({k: actual[k] for k in ('bytes', 'sha256')} ==
             {k: wanted[k] for k in ('bytes', 'sha256')}, 'every whole original2732 input')
    paired_raw = archive.read('new2743/paired/report.json')
    source_raw = archive.read('new2743/paired/composed/source-admission.json')
    need(pin(paired_raw) == report['complete_paired_report']
         and pin(source_raw) == report['complete_source_admission'],
         'entire original paired and source report joins')
    paired, source = json.loads(paired_raw), json.loads(source_raw)
    need(paired['status'] == 'PASS_TYPED_CLONE_OF_VIEW2743_PAIRED_COLD_BUILD_ONLY'
         and paired['complete_products_identical'] and paired['all_inputs_unchanged'],
         'entire actual paired result')
    need(source['status'] == 'PASS_COMPLETE_SOURCE_INVERSE'
         and source['complete_parent_inverse'] and source['whole_native_callgraph_acyclic']
         and source['all_new_blocks_reachable'] and source['functions'] == 2743,
         'all original source inverse, call graph and block gates passed')
    need(pin(archive.read('new2743/paired/composed/aggregate.hepta')) == plan['source'],
         'entire newly compiled HIA source retained')
    products = report['complete_product_inventories']
    need(set(products) == {'native-first', 'native-second'}
         and len(products['native-first']) == 166
         and products['native-first'] == products['native-second'],
         'both complete cold product inventories')
    processes = 0
    for label in ('native-first', 'native-second'):
        need(products[label] == paired['builds'][label]['artifacts'],
             'complete paired build inventory join')
        for name, wanted in products[label].items():
            actual = lookup['new2743/paired/' + label + '/' + name]
            need({k: actual[k] for k in ('bytes', 'sha256')} == wanted,
                 'each complete freshly built native product')
        build = json.loads(archive.read('new2743/paired/' + label + '/build.json'))
        need(build['status'] == 'PASS_NATIVE_BUILD_ONLY' and len(build['processes']) == 54
             and not build['objects_reused'] and build['all_inputs_unchanged'],
             'each actual cold build and all54 native process records')
        for row in build['processes']:
            need(row['started'] and row['exit_code'] == 0 and row['stdout_EOF']
                 and row['stderr_EOF'] and row['stderr_bytes'] == 0 and not row.get('timed_out'),
                 'all original native process terminal states')
        processes += len(build['processes'])
    need(processes == 108, 'complete two-build native process population')
    return dict(status='PASS_ALL244_PARENT_INPUTS_AND_TWO166_PRODUCT_COLDS',
        original_parent_files=244, actual_original_native_processes=108,
        complete_original_cold_builds=2, complete_products_each=166,
        actual_original_units_each=53, complete_CI_report=pin(report_raw),
        complete_original_source_report=pin(source_raw),
        complete_original_pair_report=pin(paired_raw),
        source=plan['source'], native=plan['native'], new_native_execution=False,
        tensor_numerical_qualification_transferred=False)

def validate_originals(plan, archive, members):
    lookup = {row['path']: row for row in members}
    if plan['kind'] == 'paired2743':
        return validate_paired2743(plan, archive, lookup)
    if plan['kind'] == 'normal4':
        report = json.loads(archive.read('ci-report.json'))
        need(report == plan['expected_ci_report'], 'whole actual CI report joins independent root log')
        raw = archive.read('restored/report.json')
        need(pin(raw) == plan['complete_restore_report'], 'complete original restoration report')
        originals = json.loads(raw)['originals']
        need(len(originals) == 2293 and sum(r['bytes'] for r in originals.values()) == 505889723,
             'complete original normal4 census')
        prefix = '/home/runner/work/_temp/heptatorch-clone2732-normal4-ci/'
        bound = []
        for name, row in originals.items():
            need(row['path'].startswith(prefix), 'exact original CI path namespace')
            relative = row['path'][len(prefix):]
            need(relative in lookup, 'every original body is present')
            actual = lookup[relative]
            need({k: actual[k] for k in ('bytes', 'sha256')} ==
                 {k: row[k] for k in ('bytes', 'sha256')}, 'every full original body matches original report')
            bound.append(relative)
        need(len(set(bound)) == 2293 and len(members) - len(bound) == 25,
             'all original files plus every new CI record')
        return dict(status='PASS_ALL2293_ORIGINALS_AND25_FRESH_CI_RECORDS',
                    complete_original_files=2293, complete_original_bytes=505889723,
                    complete_fresh_CI_files=25, actual_CI_report=report,
                    original_modes_preserved_in_original_report=True)
    if plan['kind'] == 'portable2732':
        report = json.loads(archive.read('rebuilt/report.json'))
        need(report['status'] == 'PASS_COMPLETE_PORTABLE_COLD_BUILD_AND_ALL_166_PRODUCTS'
             and report['native_processes'] == 54 and report['units'] == 53
             and report['functions'] == 2732 and report['project_input_files'] == 66,
             'complete original cold result')
        manifest_raw = archive.read('restored/capsule-manifest.json')
        need(pin(manifest_raw) == plan['capsule_manifest'], 'whole fixed capsule manifest')
        manifest = json.loads(manifest_raw)
        need(len(manifest['members']) == 244, 'all source and native input originals')
        for name, row in manifest['members'].items():
            actual = lookup['restored/' + name]
            need({k: actual[k] for k in ('bytes', 'sha256')} ==
                 {k: row[k] for k in ('bytes', 'sha256')}, 'every complete original capsule body')
        need(manifest['source'] == plan['source'] and manifest['native'] == plan['native'],
             'whole HIA and native image identity')
        products = report['complete_products']
        need(len(products) == 166 and products == manifest['native_products'], 'all products equal complete original inventory')
        for name, wanted in products.items():
            actual = lookup['rebuilt/native/' + name]
            need({k: actual[k] for k in ('bytes', 'sha256')} == wanted, 'every actual freshly built product')
        need(pin(archive.read('rebuilt/native/build.json')) == report['new_build']
             and pin(archive.read('rebuilt/source/partition.json')) == report['new_partition'],
             'whole build and partition report joins')
        build = json.loads(archive.read('rebuilt/native/build.json'))
        need(build['status'] == 'PASS_NATIVE_BUILD_ONLY' and len(build['processes']) == 54,
             'every actual native terminal retained')
        for row in build['processes']:
            need(row['started'] and row['exit_code'] == 0 and row['stdout_EOF']
                 and row['stderr_EOF'] and row['stderr_bytes'] == 0 and not row.get('timed_out'),
                 'every original native terminal succeeded')
        return dict(status='PASS_ALL244_ORIGINALS_AND166_FRESH_PRODUCTS',
            original_capsule_files=244, actual_native_processes=54, actual_units=53,
            complete_products=166, complete_cold_report=pin(archive.read('rebuilt/report.json')),
            source=plan['source'], native=plan['native'], new_native_execution=False)
    raise ValueError('unknown fixed artifact validation')

class HashWriter:
    def __init__(self, stream):
        self.stream,self.digest,self.count=stream,hashlib.sha256(),0
    def write(self,raw):
        result=self.stream.write(raw)
        need(result==len(raw),'complete compressed TAR write')
        self.digest.update(raw);self.count+=len(raw)
        return result
    def flush(self):
        return self.stream.flush()
    def identity(self):
        return dict(bytes=self.count,sha256=self.digest.hexdigest())

def file_pin(path):
    digest,count=hashlib.sha256(),0
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(65536),b''):
            digest.update(block);count+=len(block)
    return dict(bytes=count,sha256=digest.hexdigest())

def equal_files(a,b):
    with a.open('rb') as left,b.open('rb') as right:
        while True:
            x,y=left.read(65536),right.read(65536)
            need(x==y,'whole duplicate content object byte equality')
            if not x:return

def validate_normal2743(plan,archive,members):
    lookup={row['path']:row for row in members}
    cold=validate_paired2743(plan,archive,lookup)
    report=json.loads(archive.read('functional/report.json'))
    need(report['status']=='PASS_EXACT2743_ORIGINAL_NORMAL4_NATIVE_AND_COMPLETE_PURE'
         and report['source']==plan['source']['sha256'] and report['native']==plan['native']['sha256']
         and report['native_cases']==4 and report['native_frames']==56 and report['native_owners']==64
         and report['logical_owner_bytes']==44737536 and report['whole_original_files_unchanged']==2293
         and report['actual_native_children']==4 and report['pure_children']==0
         and report['all_original_numerical_Owner_publication_lifetime_predicates_unchanged']
         and not report['prior_numerical_PASS_transferred'] and not report['full_pytorch_rewrite_complete'],
         'whole exact2743 original actual functional result')
    need(str(report['run_id'])==str(plan['run_id']) and report['commit']==plan['head_sha'],
         'actual functional report belongs to fixed original CI run')
    nr='functional/normal4-current2743-v3/'
    pr='functional/normal4-current2743-pure-v1/'
    paths=dict(native_report=nr+'native4-v1/report.json',pure_report=pr+'pure4-v1/report.json',
               complete_readback=pr+'pure4-v1/complete-readback.json')
    parsed={}
    for key,path in paths.items():
        raw=archive.read(path);need(pin(raw)==report[key],'whole original normal4 report join '+key)
        parsed[key]=json.loads(raw)
    native,pure,complete=(parsed[key] for key in ('native_report','pure_report','complete_readback'))
    need(native['status']=='PASS_TYPED_CLONE2743_NORMAL4_NATIVE'
         and pure['status']=='PASS_TYPED_CLONE2743_NORMAL4_RAW_REPLAY'
         and complete['status']=='PASS_COMPLETE2743_NEW_CLOUD_NORMAL4_RAW_REPLAY'
         and complete['cases']==4 and complete['frames']==56 and complete['owners']==64
         and complete['children_started']==0 and complete['complete_logical_owner_bytes']==44737536,
         'all original independent numerical and full Owner reports')
    for key in ('rows','sessions','failures','source','native','sources','actual_reference','original_transport_proof'):
        need(native[key]==pure[key],'every independently reconstructed original field '+key)
    need(len(native['rows'])==4 and len(native['sessions'])==4 and not native['failures'],
         'all four original normal lifecycles')
    for row in native['sessions']:
        need(row['exit_code']==0 and row['stdout_EOF'] and row['stderr_EOF'],'actual native terminal')
    for prefix,status,children in ((nr,'PASS_NEW2743_ORIGINAL_NORMAL4_NATIVE',4),
                                  (pr,'PASS_NEW2743_ORIGINAL_NORMAL4_PURE',0)):
        row=json.loads(archive.read(prefix+'bootstrap-outcome.json'))
        need(row['status']==status and len(row['permitted_native_processes'])==children
             and row['frozen_input_census_unchanged'] and not row['audit_violations'],
             'original child census and complete frozen inputs')
    for label in ('prepare','normal4-native','normal4-pure'):
        prefix='functional/processes/'+label+'/'
        row=json.loads(archive.read(prefix+'runner.json'))
        for channel in ('stdout','stderr'):
            need(pin(archive.read(prefix+'runner.'+channel))==dict(
                bytes=row[channel+'_bytes'],sha256=row[channel+'_sha256']),'complete original process stream')
        need(row['started'] and row['exit_code']==0 and row['stdout_EOF'] and row['stderr_EOF']
             and row['stderr_bytes']==0 and not row['forced_cleanup'] and not row.get('timed_out')
             and not row['cleanup_errors'] and not row['running_descendants_after_cleanup']
             and not row['terminated_process_groups'],'complete actual original supervisor terminal')
    restored=json.loads(archive.read('normal4-basis-restored/report.json'))
    need(restored['status']=='PASS_COMPLETE_ARCHIVE_AND_INDEPENDENT_RESTORED_NORMAL4_PURE'
         and restored['complete_original_files']==2293 and restored['complete_original_bytes']==505889723,
         'all original fixed normal4 basis files')
    observed=[]
    prefix='/home/runner/work/_temp/heptatorch-typed-clone-view2743-normal4-v1/'
    for row in restored['originals'].values():
        need(row['path'].startswith(prefix),'fixed original CI path')
        name=row['path'][len(prefix):];actual=lookup[name]
        need({k:actual[k] for k in ('bytes','sha256')}=={k:row[k] for k in ('bytes','sha256')},
             'every whole restored original basis member')
        observed.append(name)
    need(len(set(observed))==2293,'entire unique original normal4 basis')
    for name,wanted in plan['fixed_source_files'].items():
        need(pin(archive.read(name))==wanted,'whole exact original CI source '+name)
    return dict(status='PASS_COMPLETE_FIXED2743_NORMAL4_ACTUAL_RECORDS',cold=cold,
        cases=4,frames=56,owners=64,logical_owner_bytes=44737536,unchanged_original_basis=2293,
        actual_original_native_children=4,actual_original_pure_children=0,
        new_native_or_Torch_execution=False,new_numerical_replay=False,
        complete_actual_functional_report=pin(archive.read('functional/report.json')))

def stage_files(prefix,paths):
    rows=[]
    for relative,path in paths:
        wanted=file_pin(path)
        sha1=hashlib.sha1(('blob '+str(wanted['bytes'])+'\0').encode())
        with path.open('rb') as stream:
            for block in iter(lambda:stream.read(65536),b''):sha1.update(block)
        need(file_pin(path)==wanted,'complete prepared input stable across independent reads')
        rows.append(dict(path=prefix+relative,local_path=str(path),mode='100644',blob=sha1.hexdigest(),**wanted))
    return rows

def preserve(git,plan,output):
    root=output/plan['label'];root.mkdir()
    package=root/'package';package.mkdir()
    cas=root/'cas';cas.mkdir()
    artifact=git.request('/actions/artifacts/'+str(plan['artifact_id']))
    run=git.request('/actions/runs/'+str(plan['run_id']))
    job=git.request('/actions/jobs/'+str(plan['job_id']))
    need(artifact['id']==plan['artifact_id'] and artifact['size_in_bytes']==plan['zip']['bytes']
         and artifact['digest']=='sha256:'+plan['zip']['sha256'] and not artifact['expired'],
         'fixed whole official artifact identity')
    need(artifact['workflow_run']['id']==plan['run_id']
         and artifact['workflow_run']['head_sha']==plan['head_sha'],'exact completed original artifact run')
    need(run['id']==plan['run_id'] and run['head_sha']==plan['head_sha'] and run['status']=='completed'
         and run['conclusion']=='success' and job['id']==plan['job_id'] and job['run_id']==plan['run_id']
         and job['status']=='completed' and job['conclusion']=='success','fixed successful original CI terminal')
    for name,body in [('official-artifact.json',artifact),('official-run.json',run),('official-job.json',job)]:save(root/name,body)
    zip_path=root/'original-artifact.zip'
    git.download('/actions/artifacts/'+str(plan['artifact_id'])+'/zip',zip_path,plan['zip'])
    git.download('/actions/jobs/'+str(plan['job_id'])+'/logs',root/'complete-job.log',plan['job_log'])
    members,objects=[],{}
    with zipfile.ZipFile(zip_path) as archive:
        infos=archive.infolist();need(len({x.filename for x in infos})==len(infos),'complete unique ZIP population')
        for info in infos:
            if info.is_dir():safe_name(info.filename.rstrip('/'));continue
            safe_name(info.filename)
            need(not stat.S_ISLNK(info.external_attr>>16),'ordinary original artifact member')
            temporary=cas/'current-member';digest,count=hashlib.sha256(),0
            with archive.open(info) as source,temporary.open('xb') as target:
                for block in iter(lambda:source.read(65536),b''):
                    count+=len(block);need(count<=info.file_size,'bounded complete ZIP member')
                    digest.update(block);target.write(block)
            need(count==info.file_size,'every complete original member including CRC')
            key=digest.hexdigest();identity=dict(bytes=count,sha256=key)
            if key in objects:
                need(objects[key]==count,'whole duplicate size');equal_files(cas/key,temporary);temporary.unlink()
            else:temporary.rename(cas/key);objects[key]=count
            members.append(dict(path=info.filename,**identity,zip_crc32=info.CRC,
                zip_external_attr=info.external_attr,zip_create_system=info.create_system,
                zip_compressed_bytes=info.compress_size,zip_local_header_offset=info.header_offset))
        need(len(members)==plan['files'],'entire frozen ordinary-file denominator')
        if plan['kind']=='workspace59':
            validator=load_module('workspace59_complete',(HERE/'workspace59-validator.py'))
            semantic=validator.validate_workspace59(plan['workspace59'],archive,
                {entry.filename:entry for entry in infos if not entry.is_dir()})
        elif plan['kind']=='normal2743':semantic=validate_normal2743(plan,archive,members)
        else:semantic=validate_originals(plan,archive,members)
    manifest=dict(schema='heptatorch.complete-original-CI-artifact-members.v1',artifact_id=plan['artifact_id'],
        run_id=plan['run_id'],head_sha=plan['head_sha'],original_official_zip=plan['zip'],
        all_original_ZIP_CRCs_checked=True,files=len(members),logical_bytes=sum(r['bytes'] for r in members),
        cas=objects,members=members,complete_original_validation=semantic,
        ZIP_permissions_treated_as_original_source_modes=False,new_native_execution=False,
        original_jobs_rerun=False,full_PyTorch_rewrite_complete=False)
    manifest_raw=encoded(manifest);(package/'manifest.json').write_bytes(manifest_raw)
    compressed_path=root/'complete-cas.tar.xz'
    with lzma.LZMAFile(compressed_path,'wb',format=lzma.FORMAT_XZ,preset=6) as compressed:
        counted=HashWriter(compressed)
        with tarfile.open(fileobj=counted,mode='w|',format=tarfile.USTAR_FORMAT) as tar:
            for key in sorted(objects):
                entry=tarfile.TarInfo('cas/'+key);entry.size=objects[key];entry.mode=0o644;entry.mtime=0
                with (cas/key).open('rb') as source:tar.addfile(entry,source)
        tar_identity=counted.identity()
    compressed_identity=file_pin(compressed_path)
    parts=[]
    with compressed_path.open('rb') as source:
        for raw in iter(lambda:source.read(PART_BYTES),b''):
            text=base64.b64encode(raw);name='payload.tar.xz.base64-part'+format(len(parts),'04d')
            (package/name).write_bytes(text);parts.append(dict(name=name,raw=pin(raw),encoded=pin(text)))
    index=dict(schema='heptatorch.complete-CI-artifact-content-packet.v1',manifest=pin(manifest_raw),
        compressed=compressed_identity,tar=tar_identity,parts=parts,all_original_member_bodies_present=True)
    save(package/'payload-index.json',index)
    restore_raw=(HERE/'restore.py').read_bytes();(package/'restore.py').write_bytes(restore_raw)
    # Derived CAS and XZ are redundant with all complete encoded packet members.
    # The original ZIP is retained until the full independent packet restore passes.
    shutil.rmtree(cas);compressed_path.unlink()
    restored=load_module('bounded_complete_restore',package/'restore.py').restore(package,root/'complete-local-readback')
    need(restored['files']==len(members) and restored['logical_bytes']==manifest['logical_bytes'],
         'independent complete packet reconstruction')
    for row in members:
        need(file_pin(root/'complete-local-readback'/row['path'])=={k:row[k] for k in ('bytes','sha256')},
             'every physical restored original equals the complete official ZIP body')
    prefix='evidence/github-ci-complete/'+plan['label']+'/'
    files=[(path.name,path) for path in sorted(package.iterdir())]
    files.extend((name,root/name) for name in ('official-artifact.json','official-run.json','official-job.json',
        'complete-job.log','complete-local-readback-restore-report.json'))
    rows=stage_files(prefix,files)
    summary=dict(schema='heptatorch.fixed-CI.complete-streamed-preparation.v2',
        status='PREPARED_COMPLETE_PACKET_LOCAL_RESTORATION_PASSED',artifact_id=plan['artifact_id'],
        run_id=plan['run_id'],original_zip=plan['zip'],files=len(members),logical_bytes=manifest['logical_bytes'],
        unique_complete_bodies=len(objects),unique_bytes=sum(objects.values()),compressed=compressed_identity,
        parts=len(parts),original_validation=semantic,complete_packet_local_replay=True,
        all_original_body_bytes_equal_materialized_packet=True,complete_Git_POST_and_GET=False,
        source_preserver=pin(Path(__file__).read_bytes()),source_restore=pin(restore_raw),
        original_jobs_rerun=False,new_native_execution=False,main_ref_updated=False,full_PyTorch_rewrite_complete=False)
    save(root/'preservation-report.json',summary)
    rows+=stage_files(prefix,[('preservation-report.json',root/'preservation-report.json')])
    publication=dict(schema='heptatorch.complete-prepared-CI-publication-map.v2',artifact_id=plan['artifact_id'],
        original_run_id=plan['run_id'],files=rows,status='PREPARED_ONLY',main_ref_updated=False,original_jobs_rerun=False)
    save(root/'publication-map.json',publication)
    rows+=stage_files(prefix,[('publication-map.json',root/'publication-map.json')])
    save(root/'derived-copy-retirement.json',dict(schema='heptatorch.CI-derived-copy-retirement.v1',
        all_original_member_bodies_retained_in_complete_verified_packet=True,
        originals=plan['files'],logical_bytes=manifest['logical_bytes'],
        removed_own_derived_paths=['cas','complete-cas.tar.xz','complete-local-readback','original-artifact.zip'],
        original_official_ZIP_digest=plan['zip'],original_zip_container_bytes_published=False))
    shutil.rmtree(root/'complete-local-readback');zip_path.unlink()
    rows+=stage_files(prefix,[('derived-copy-retirement.json',root/'derived-copy-retirement.json')])
    print(json.dumps(dict(status=summary['status'],artifact_id=plan['artifact_id'],files=len(members),
        logical_bytes=manifest['logical_bytes'],prepared_files=len(rows)),sort_keys=True),flush=True)
    return dict(label=plan['label'],prefix=prefix,files=rows,summary=summary)

def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module);return module

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args();output=a.output.absolute();output.mkdir(parents=True,exist_ok=False)
    result=dict(status='FAIL_INCOMPLETE',completed=[],original_jobs_rerun=False,full_PyTorch_rewrite_complete=False)
    try:
        need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
             'actual isolated preserver and assertions')
        plan_raw=(HERE/'plan.json').read_bytes();plan=json.loads(plan_raw)
        need(plan['repository']==REPOSITORY and 1<=len(plan['archives'])<=2
             and len({r['artifact_id'] for r in plan['archives']})==len(plan['archives']),
             'explicit bounded fixed artifact plan')
        inputs={path.name:pin(path.read_bytes()) for path in HERE.iterdir() if path.is_file()}
        save(output/'source-inputs.json',inputs)
        git=Git();rows=[];prefixes=[]
        for row in plan['archives']:
            prepared=preserve(git,row,output);rows.extend(prepared['files']);prefixes.append(prepared['prefix'])
            result['completed'].append(prepared['summary'])
        prepared_plan=dict(schema='heptatorch.complete-prepared-Git-tree.v3',repository=REPOSITORY,
            local_root=str(output),files=rows,allowed_prefixes=prefixes,original_jobs_rerun=False,
            max_batch_input_bytes=4194304,
            commit_message='CI evidence: preserve complete fixed successful originals in bounded batches\n')
        save(output/'prepared-Git-plan.json',prepared_plan)
        need((HERE/'plan.json').read_bytes()==plan_raw,'complete frozen plan unchanged')
        publisher=load_module('standard_bounded_git',HERE/'git-publisher.py')
        result['publication']=publisher.publish(output/'prepared-Git-plan.json',output/'actual-git-publication')
        for name,wanted in inputs.items():need(pin((HERE/name).read_bytes())==wanted,'all complete input source bytes unchanged')
        result['status']='PASS_COMPLETE_FIXED_ARTIFACTS_AND_VERIFIED_MAIN_TREE'
    except BaseException as error:
        result['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    save(output/'final-report.json',result)
    print(json.dumps({key:result.get(key) for key in ('status','error')},sort_keys=True),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_FIXED_ARTIFACTS_AND_VERIFIED_MAIN_TREE' else 1

if __name__=='__main__':raise SystemExit(main())
