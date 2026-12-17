#!/usr/bin/env python3
"""Preserve fixed completed CI artifacts into verified immutable Git blobs.

This program never updates branches, tags, trees, or commits. The root publisher
attaches a fully read-back packet to main separately. No original job is rerun.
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

    def upload(self, path, raw):
        expected = git_blob(raw)
        created = self.request('/git/blobs', dict(
            encoding='base64', content=base64.b64encode(raw).decode('ascii')))
        need(created['sha'] == expected, 'entire POST Git identity')
        fetched = self.request('/git/blobs/' + expected)
        need(fetched['encoding'] == 'base64' and fetched['sha'] == expected
             and fetched['size'] == len(raw), 'entire GET Git object metadata')
        restored = base64.b64decode(''.join(fetched['content'].split()), validate=True)
        need(restored == raw, 'complete immutable Git readback')
        return dict(path=path, blob=expected, mode='100644', **pin(raw),
                    entire_POST_GET_equal=True)

    def download(self, route, path, expected):
        location = self.request(route, redirect=True)
        digest, count = hashlib.sha256(), 0
        try:
            # The repository credential is never forwarded to the signed host.
            request = urllib.request.Request(location, headers={'User-Agent': 'HeptaTorch-CI'})
            with urllib.request.urlopen(request, timeout=120) as response, path.open('xb') as stream:
                while True:
                    block = response.read(1024 * 1024)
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

def preserve(git, plan, output):
    root = output / plan['label']
    root.mkdir()
    package = root / 'package'
    package.mkdir()
    cas = root / 'cas'
    cas.mkdir()
    artifact = git.request('/actions/artifacts/' + str(plan['artifact_id']))
    run = git.request('/actions/runs/' + str(plan['run_id']))
    job = git.request('/actions/jobs/' + str(plan['job_id']))
    need(artifact['id'] == plan['artifact_id'] and artifact['size_in_bytes'] == plan['zip']['bytes']
         and artifact['digest'] == 'sha256:' + plan['zip']['sha256'] and not artifact['expired'],
         'fixed whole official artifact identity')
    need(artifact['workflow_run']['id'] == plan['run_id']
         and artifact['workflow_run']['head_sha'] == plan['head_sha'],
         'artifact from exactly the fixed completed run')
    need(run['id'] == plan['run_id'] and run['head_sha'] == plan['head_sha']
         and run['status'] == 'completed' and run['conclusion'] == 'success',
         'known successful original job run')
    need(job['id'] == plan['job_id'] and job['run_id'] == plan['run_id']
         and job['status'] == 'completed' and job['conclusion'] == 'success',
         'fixed successful actual original job')
    save(root / 'official-artifact.json', artifact)
    save(root / 'official-run.json', run)
    save(root / 'official-job.json', job)
    zip_path = root / 'original-artifact.zip'
    git.download('/actions/artifacts/' + str(plan['artifact_id']) + '/zip', zip_path, plan['zip'])
    git.download('/actions/jobs/' + str(plan['job_id']) + '/logs', root / 'complete-job.log', plan['job_log'])
    members, objects = [], {}
    with zipfile.ZipFile(zip_path) as archive:
        infos = archive.infolist()
        need(len({info.filename for info in infos}) == len(infos), 'unique entire ZIP member population')
        for info in infos:
            if info.is_dir():
                safe_name(info.filename.rstrip('/'))
                continue
            safe_name(info.filename)
            mode = info.external_attr >> 16
            need(not stat.S_ISLNK(mode), 'no symbolic link in fixed artifact')
            raw = archive.read(info)
            identity = pin(raw)
            need(len(raw) == info.file_size, 'every complete member read including original ZIP CRC')
            key = identity['sha256']
            if key not in objects:
                (cas / key).write_bytes(raw)
                objects[key] = len(raw)
            else:
                need((cas / key).read_bytes() == raw, 'entire repeated content object byte equality')
            members.append(dict(path=info.filename, **identity, zip_crc32=info.CRC,
                zip_external_attr=info.external_attr, zip_create_system=info.create_system,
                zip_compressed_bytes=info.compress_size, zip_local_header_offset=info.header_offset))
        need(len(members) == plan['files'], 'fixed entire ordinary member census')
        semantic = validate_originals(plan, archive, members)
    manifest = dict(schema='heptatorch.complete-original-CI-artifact-members.v1',
        artifact_id=plan['artifact_id'], run_id=plan['run_id'], head_sha=plan['head_sha'],
        original_official_zip=plan['zip'], all_original_ZIP_CRCs_checked=True,
        files=len(members), logical_bytes=sum(row['bytes'] for row in members),
        cas=objects, members=members, complete_original_validation=semantic,
        ZIP_permissions_treated_as_original_source_modes=False,
        new_native_execution=False, original_jobs_rerun=False, full_PyTorch_rewrite_complete=False)
    manifest_raw = encoded(manifest)
    (package / 'manifest.json').write_bytes(manifest_raw)
    tar_path = root / 'complete-cas.tar'
    with tarfile.open(tar_path, 'w', format=tarfile.USTAR_FORMAT) as tar:
        for key in sorted(objects):
            entry = tarfile.TarInfo('cas/' + key)
            entry.size, entry.mode, entry.mtime = objects[key], 0o644, 0
            with (cas / key).open('rb') as stream:
                tar.addfile(entry, stream)
    tar_raw = tar_path.read_bytes()
    compressed = lzma.compress(tar_raw, format=lzma.FORMAT_XZ, preset=6)
    parts = []
    for offset in range(0, len(compressed), PART_BYTES):
        raw = compressed[offset:offset + PART_BYTES]
        text = base64.b64encode(raw)
        name = 'payload.tar.xz.base64-part' + format(len(parts), '04d')
        (package / name).write_bytes(text)
        parts.append(dict(name=name, raw=pin(raw), encoded=pin(text)))
    index = dict(schema='heptatorch.complete-CI-artifact-content-packet.v1',
        manifest=pin(manifest_raw), compressed=pin(compressed), tar=pin(tar_raw),
        parts=parts, all_original_member_bodies_present=True)
    save(package / 'payload-index.json', index)
    restore_raw = (HERE / 'restore.py').read_bytes()
    (package / 'restore.py').write_bytes(restore_raw)
    spec = importlib.util.spec_from_file_location('exact_packet_restore', package / 'restore.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    restored = module.restore(package, root / 'complete-local-readback')
    need(restored['files'] == len(members) and restored['logical_bytes'] == manifest['logical_bytes'],
         'complete newly materialized packet independently read back')
    for row in members:
        actual = (root / 'complete-local-readback' / row['path']).read_bytes()
        need(pin(actual) == {k: row[k] for k in ('bytes', 'sha256')},
             'all new physical member bytes equal original official ZIP member')
    rows = []
    prefix = 'evidence/github-ci-complete/' + plan['label'] + '/'
    for path in sorted(package.iterdir()):
        rows.append(git.upload(prefix + path.name, path.read_bytes()))
        checkpoint = dict(schema='heptatorch.CI-immutable-Git-publication-checkpoint.v1',
            artifact_id=plan['artifact_id'], rows=rows, main_ref_updated=False,
            original_job_rerun=False, completed=False)
        if len(rows) % 8 == 0:
            cp = git.upload('immutable-checkpoint.json', encoded(checkpoint))
            print(json.dumps(dict(artifact_id=plan['artifact_id'], complete_uploaded_files=len(rows),
                                  checkpoint_blob=cp['blob'])), flush=True)
    for name in ('official-artifact.json', 'official-run.json', 'official-job.json', 'complete-job.log',
                 'complete-local-readback-restore-report.json'):
        rows.append(git.upload(prefix + name, (root / name).read_bytes()))
    summary = dict(schema='heptatorch.fixed-CI.complete-immutable-publication.v1',
        status='PASS_COMPLETE_ORIGINAL_ARTIFACT_AND_GIT_PACKET_READBACK',
        artifact_id=plan['artifact_id'], run_id=plan['run_id'], original_zip=plan['zip'],
        files=len(members), logical_bytes=manifest['logical_bytes'],
        unique_complete_bodies=len(objects), unique_bytes=sum(objects.values()),
        compressed=pin(compressed), parts=len(parts),
        original_validation=semantic, complete_packet_local_replay=True,
        all_original_body_bytes_equal_materialized_packet=True,
        complete_Git_POST_and_GET=True, files_published=rows,
        source_preserver=pin(Path(__file__).read_bytes()),
        source_restore=pin(restore_raw), main_ref_updated=False,
        original_jobs_rerun=False, new_native_execution=False,
        full_PyTorch_rewrite_complete=False)
    save(root / 'preservation-report.json', summary)
    rows.append(git.upload(prefix + 'preservation-report.json', encoded(summary)))
    publication = dict(schema='heptatorch.immutable-Git-complete-CI-publication-map.v1',
        artifact_id=plan['artifact_id'], original_run_id=plan['run_id'],
        files=rows, status='COMPLETE_READY_FOR_ROOT_CAS',
        main_ref_updated=False, original_jobs_rerun=False)
    map_row = git.upload(prefix + 'publication-map.json', encoded(publication))
    save(root / 'publication-map.json', publication)
    receipt = dict(status='PASS_COMPLETE_GIT_PACKET', artifact_id=plan['artifact_id'],
        original_run_id=plan['run_id'], original_files=len(members),
        original_bytes=manifest['logical_bytes'], publication_map=map_row)
    save(root / 'publication-receipt.json', receipt)
    print(json.dumps(receipt, sort_keys=True), flush=True)
    return receipt

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    result = dict(status='FAIL_INCOMPLETE', completed=[], main_ref_updated=False,
                  original_jobs_rerun=False, full_PyTorch_rewrite_complete=False)
    try:
        need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
             'isolated actual preserver')
        plan_raw = (HERE / 'plan.json').read_bytes()
        plan = json.loads(plan_raw)
        need(plan['repository'] == REPOSITORY and 1 <= len(plan['archives']) <= 16
             and len({row['artifact_id'] for row in plan['archives']}) == len(plan['archives']),
             'explicit unique fixed completed artifacts')
        save(output / 'source-inputs.json', {name: pin((HERE / name).read_bytes())
            for name in ('plan.json', 'preserve.py', 'restore.py')})
        git = Git()
        for row in plan['archives']:
            result['completed'].append(preserve(git, row, output))
        need((HERE / 'plan.json').read_bytes() == plan_raw, 'preservation plan unchanged')
        result['status'] = 'PASS_ALL_FIXED_COMPLETED_ARTIFACTS_PRESERVED_TO_IMMUTABLE_GIT'
    except BaseException as error:
        result['error'] = dict(type=type(error).__name__, message=str(error))
    save(output / 'final-report.json', result)
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0 if result['status'] == 'PASS_ALL_FIXED_COMPLETED_ARTIFACTS_PRESERVED_TO_IMMUTABLE_GIT' else 1

if __name__ == '__main__':
    raise SystemExit(main())
