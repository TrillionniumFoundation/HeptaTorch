#!/usr/bin/env python3
"""Publish only missing complete fixed packet files after fresh main and full existing-byte checks."""
import argparse
import hashlib
import importlib.util
import inspect
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback

REPOSITORY = 'TrillionniumFoundation/HeptaTorch'
REMOTE = 'https://github.com/' + REPOSITORY + '.git'
SUPERVISOR = '526436c84839698210ea0742a3614a533f89cd4e38b9d3fa7d39eb1faf6d9789'
HERE = Path(__file__).resolve().parent

def need(value, message):
    if not value:
        raise AssertionError(message)

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def file_pin(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), 'ordinary complete publication input')
    sha256, sha1 = hashlib.sha256(), hashlib.sha1()
    sha1.update(('blob ' + str(before.st_size) + '\0').encode())
    count = 0
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(65536), b''):
            count += len(block)
            sha256.update(block)
            sha1.update(block)
    after = path.lstat()
    stable = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(before, key) == getattr(after, key) for key in stable)
         and count == before.st_size, 'entire publication input unchanged during read')
    return dict(bytes=count, sha256=sha256.hexdigest(), blob=sha1.hexdigest())

def safe_path(name):
    path = PurePosixPath(name)
    need(name and str(path) == name and not path.is_absolute()
         and '..' not in path.parts and '\\' not in name and '\n' not in name
         and '\0' not in name, 'safe exact Git publication path')
    return path

def parse_tree(raw):
    result = {}
    for record in raw.split(b'\0'):
        if not record:
            continue
        metadata, path = record.split(b'\t', 1)
        mode, kind, identity = metadata.decode().split()
        name = path.decode('utf-8')
        safe_path(name)
        need(name not in result and re.fullmatch('[0-9a-f]{40}', identity),
             'complete unique original Git tree metadata')
        result[name] = (mode, kind, identity)
    return result

def check_scope(parent, candidate, desired):
    outside_parent = {key:value for key,value in parent.items() if key not in desired}
    outside_candidate = {key:value for key,value in candidate.items() if key not in desired}
    need(outside_parent == outside_candidate, 'every untouched path/mode/type/object is preserved')
    need(all(candidate.get(key) == value for key,value in desired.items()),
         'every complete intended blob has its exact tree identity')
    return dict(untouched_entries=len(outside_parent),new_entries=len(desired),
                all_untouched_tree_entries_identical=True)

def partition_missing(rows, existing):
    missing, present = [], []
    for row in rows:
        expected = (row['mode'], 'blob', row['blob'])
        current = existing.get(row['path'])
        need(current is None or current == expected,
             'no overwrite of any conflicting fixed publication file')
        (missing if current is None else present).append(row)
    return missing, present

def publish(plan_path, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated Python with assertions')
    raw_plan = Path(plan_path).read_bytes()
    plan = json.loads(raw_plan)
    need(plan['schema'] == 'heptatorch.complete-prepared-Git-tree.v4'
         and plan['repository'] == REPOSITORY and plan['original_jobs_rerun'] is False,
         'fixed complete-artifact publication contract')
    authority = plan['execution_authority']
    if authority == 'configured-operator-desktop':
        runner = Path(plan['authorized_work_root']).resolve(strict=True)
        need(runner == Path('/data'), 'explicit authorized configured operator work root')
    else:
        need(authority == 'github-actions'
             and os.environ.get('GITHUB_REPOSITORY') == REPOSITORY,
             'fixed actual GitHub Actions repository authority')
        runner = Path(os.environ['RUNNER_TEMP']).resolve(strict=True)
    output = Path(output).absolute()
    need(runner in output.parents and not output.exists(), 'fresh output under actual admitted work root')
    root = Path(plan['local_root']).resolve(strict=True)
    need(runner == root or runner in root.parents, 'complete prepared files inside actual runner')
    rows = plan['files']
    prefixes = plan['allowed_prefixes']
    need(rows and len({row['path'] for row in rows}) == len(rows), 'whole unique prepared path set')
    need(prefixes and all(prefix.startswith(('evidence/github-ci-complete/', 'reports/'))
                         and prefix.endswith('/') for prefix in prefixes), 'only fixed evidence prefixes')
    desired = {}
    for row in rows:
        safe_path(row['path'])
        need(any(row['path'].startswith(prefix) for prefix in prefixes) and row['mode'] == '100644',
             'only explicit fixed evidence files')
        path = Path(row['local_path']).resolve(strict=True)
        need(root in path.parents and file_pin(path) == {key:row[key] for key in ('bytes','sha256','blob')},
             'whole actual local object equals prepared identity')
        desired[row['path']] = ('100644', 'blob', row['blob'])
    source = (HERE / 'git-process.py').read_bytes()
    need(pin(source)['sha256'] == SUPERVISOR, 'complete original process supervisor')
    spec = importlib.util.spec_from_file_location('completed_CI_batch_git_process', HERE / 'git-process.py')
    process = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(process)
    output.mkdir(parents=True, exist_ok=False)
    (output / 'commands').mkdir()
    (output / 'prepared-inputs.json').write_bytes(raw_plan)
    journal = dict(schema='heptatorch.complete-standard-Git-missing-only-publication.v5',
                   status='RUNNING',repository=REPOSITORY,force=False,only_ref='refs/heads/main',
                   prepared_inputs=pin(raw_plan),files=len(rows),commands=[],attempts=[],
                   original_jobs_rerun=False,new_native_execution=False,credentials_logged=False,
                   commits=[],verified_batches=[],remote_push_attempted=False)
    bare = output / 'repository.git'
    base = ['/usr/bin/git','-c','credential.helper=',
            '-c','credential.helper=!/usr/bin/gh auth git-credential',
            '-c','protocol.version=2','-c','user.name=HeptaTorch automation',
            '-c','user.email=automation@heptatorch.invalid','--git-dir='+str(bare)]
    def checkpoint():
        path = output / ('checkpoint-%05d.json' % len(journal['commands']))
        need(not path.exists(), 'new unique actual-command checkpoint')
        record=dict(schema='heptatorch.actual-Git-command-checkpoint.v3',
                    command_count=len(journal['commands']),last_command=journal['commands'][-1],
                    previous_checkpoint=journal.get('latest_checkpoint'),
                    verified_batches=len(journal['verified_batches']),
                    remote_push_attempted=journal['remote_push_attempted'])
        raw=encoded(record)
        path.write_bytes(raw)
        journal['latest_checkpoint']=dict(path=path.name,**pin(raw))
    def git(args, allowed_failure=False, timeout=1800):
        directory = output / 'commands' / ('%05d' % len(journal['commands']))
        directory.mkdir()
        argv = base + args
        kwargs=dict(cwd=output,inherit_environment=True,mirror_stdout=False,mirror_stderr=False)
        inspect.signature(process.execute).bind(argv,directory,timeout,**kwargs)
        receipt = process.execute(argv,directory,timeout,**kwargs)
        need(json.loads((directory/'runner.json').read_bytes())==receipt,'whole actual process receipt')
        stdout,stderr=(directory/'runner.stdout').read_bytes(),(directory/'runner.stderr').read_bytes()
        need(pin(stdout)==dict(bytes=receipt['stdout_bytes'],sha256=receipt['stdout_sha256'])
             and pin(stderr)==dict(bytes=receipt['stderr_bytes'],sha256=receipt['stderr_sha256']),
             'complete actual Git process streams')
        journal['commands'].append(dict(argv=argv,receipt=receipt,stdout=pin(stdout),stderr=pin(stderr)))
        checkpoint()
        need(receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup']
             and not receipt.get('error') and not receipt.get('execution_error'),
             'actual Git process reached a complete ordinary terminal')
        if not allowed_failure:
            need(receipt['exit_code']==0,'actual Git operation succeeded: '+args[0])
        return receipt['exit_code'],stdout,stderr
    def current_head():
        git(['fetch','--depth=64','--filter=blob:none','--no-tags','origin','main'])
        _,raw,_=git(['rev-parse','FETCH_HEAD'])
        result=raw.decode().strip()
        need(re.fullmatch('[0-9a-f]{40}',result),'actual complete fetched main')
        return result
    def tree(ref):
        _,raw,_=git(['ls-tree','-r','-z',ref])
        return parse_tree(raw),pin(raw)
    def verify_present(parent, group):
        for row in group:
            _,raw,_=git(['cat-file','blob',parent+':'+row['path']])
            need(pin(raw)=={key:row[key] for key in ('bytes','sha256')}
                 and hashlib.sha1(('blob %d\0' % len(raw)).encode()+raw).hexdigest()==row['blob'],
                 'all existing remote file bytes equal the complete prepared object before skipping')
            journal.setdefault('already_present_complete_byte_reads',[]).append(
                dict(parent=parent,path=row['path'],blob=row['blob'],**pin(raw)))
    try:
        git(['init','--bare','--quiet',str(bare)])
        git(['remote','add','origin',REMOTE])
        initial_parent=current_head()
        initial_tree,initial_listing=tree(initial_parent)
        missing,initial_present=partition_missing(rows,initial_tree)
        verify_present(initial_parent,initial_present)
        journal.update(initial_current_main=initial_parent,initial_current_tree=initial_listing,
            initially_missing_files=len(missing),initially_present_files=len(initial_present),
            current_main_read_before_new_blob_writes=True,only_missing_files_may_be_committed=True)
        for offset in range(0,len(missing),64):
            group=missing[offset:offset+64]
            _,hashes,_=git(['hash-object','-w','--no-filters','--']+[row['local_path'] for row in group])
            need(hashes.decode().splitlines()==[row['blob'] for row in group],
                 'every complete locally written Git object matches the strong prepared identity')
        message=output/'commit-message.txt'
        message.write_text(plan.get('commit_message',
            'Preserve complete verified native originals in bounded Git batches\n'))
        batch_bytes=plan.get('max_batch_input_bytes',4194304)
        need(isinstance(batch_bytes,int) and 524288<=batch_bytes<=16777216,
             'explicit bounded complete-file publication batches')
        batches=[]; group=[]; total=0
        for row in missing:
            if group and (total+row['bytes']>batch_bytes or len(group)>=64):
                batches.append(group);group=[];total=0
            group.append(row);total+=row['bytes']
        if group:batches.append(group)
        verified={row['path']:desired[row['path']] for row in initial_present}
        for batch_number,group in enumerate(batches):
            group_desired={row['path']:desired[row['path']] for row in group}
            parent=current_head()
            for attempt in range(4):
                before,parent_tree=tree(parent)
                for name,expected in desired.items():
                    need(name not in before or before[name]==expected,
                         'no overwrite of any conflicting fixed publication file')
                need(all(before.get(name)==value for name,value in verified.items()),
                     'previously verified batches remain complete on main')
                pending,present=partition_missing(group,before)
                verify_present(parent,present)
                selected={row['path']:desired[row['path']] for row in pending}
                if not pending:
                    journal['verified_batches'].append(dict(batch=batch_number,
                        files=len(group),status='ALREADY_PRESENT',readback=parent))
                    verified.update(group_desired)
                    break
                git(['read-tree',parent])
                args=['update-index','--add']
                for row in pending:
                    args.extend(['--cacheinfo','100644,'+row['blob']+','+row['path']])
                git(args)
                _,raw,_=git(['write-tree','--missing-ok'])
                candidate_tree=raw.decode().strip()
                after,candidate_listing=tree(candidate_tree)
                scope=check_scope(before,after,selected)
                for row in group:
                    need(file_pin(Path(row['local_path']))=={key:row[key] for key in ('bytes','sha256','blob')},
                         'every complete batch input unchanged before commit')
                _,raw,_=git(['commit-tree',candidate_tree,'-p',parent,'-F',str(message)])
                commit=raw.decode().strip()
                attempt_record=dict(batch=batch_number,parent=parent,tree=candidate_tree,
                    commit=commit,scope=scope,original_tree_listing=parent_tree,
                    candidate_tree_listing=candidate_listing,
                    full_input_bytes=sum(row['bytes'] for row in pending),
                    newly_missing_files=len(pending),already_present_files=len(present))
                journal['attempts'].append(attempt_record)
                journal['remote_push_attempted']=True
                code,stdout,stderr=git(['push','--porcelain','origin',commit+':refs/heads/main'],allowed_failure=True)
                attempt_record['actual_push_exit_code']=code
                if code==0:
                    journal['pushed_commit']=commit
                latest=current_head()
                ancestor,_,_=git(['merge-base','--is-ancestor',commit,latest],allowed_failure=True)
                attempt_record.update(readback=latest,actual_ancestor_exit_code=ancestor)
                if ancestor==0:
                    actual,listing=tree(latest)
                    observed=dict(verified);observed.update(group_desired)
                    need(all(actual.get(name)==value for name,value in observed.items()),
                         'every complete current and previous batch belongs to main')
                    journal['commits'].append(commit)
                    journal['verified_batches'].append(dict(batch=batch_number,
                        files=len(group),status='PUSHED_AND_READ_BACK',commit=commit,
                        readback=latest,complete_remote_tree=listing))
                    verified=observed
                    print(json.dumps(dict(batch=batch_number,files=len(group),commit=commit,
                        verified_files=len(verified),total_files=len(rows)),sort_keys=True),flush=True)
                    break
                need(code!=0,'successful push requires actual ancestry readback')
                failure=(stdout+stderr).decode(errors='replace')
                need(latest!=parent and any(value in failure for value in
                     ('non-fast-forward','fetch first','stale info','failed to update ref')),
                     'transport or policy failure preserved; only observed concurrent main changes may retry')
                parent=latest
            else:
                raise RuntimeError('four completed concurrent-main conflicts in one bounded batch')
        latest=current_head()
        actual,listing=tree(latest)
        need(all(actual.get(name)==value for name,value in desired.items()),
             'all complete final packet entries belong to current main')
        journal.update(status='PUSHED_COMPLETE_PACKET',commit=journal['commits'][-1] if journal['commits'] else None,
                       readback=latest,all_files_verified=True,complete_remote_tree=listing,
                       batch_limit_bytes=batch_bytes,batches=len(batches))
        need(Path(plan_path).read_bytes()==raw_plan,'whole fixed prepared plan unchanged')
        for row in rows:
            need(file_pin(Path(row['local_path']))=={key:row[key] for key in ('bytes','sha256','blob')},
                 'all326 complete prepared originals unchanged after publication')
    except BaseException as error:
        journal['status']='PARTIAL_OR_PENDING_PUBLICATION' if journal['remote_push_attempted'] else 'FAILED_BEFORE_ANY_PUSH'
        journal['complete_packet_published']=False
        journal['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    (output/'publication-journal.json').write_bytes(encoded(journal))
    print(json.dumps({key:journal.get(key) for key in
          ('status','files','commit','parent','readback','pushed_commit','error')},sort_keys=True),flush=True)
    need(journal['status'] in ('ALL_COMPLETE_FILES_ALREADY_PRESENT','PUSHED_COMPLETE_PACKET'),
         'complete publication outcome')
    return journal

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--prepared',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    publish(args.prepared,args.output)

if __name__=='__main__':
    main()
