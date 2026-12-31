#!/usr/bin/env python3
"""One new, observed, source-only composition CI stage."""
import argparse
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import pwd
import re
import resource
import stat
import subprocess
import sys
import time
import traceback
import zlib
MEMORY_MAX=4294967296
WALL_SECONDS=600

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def plain_path(path):
    path = Path(os.path.abspath(path))
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symlink path refused: " + str(path))
    return path

def version(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def read(path, expected=None):
    path = plain_path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode), "ordinary file required: " + str(path))
        if expected is not None:
            need(before.st_size == expected[0], "wrong input length: " + str(path))
        blocks = []
        while True:
            block = os.read(fd, 65536)
            if not block:
                break
            blocks.append(block)
        raw = b"".join(blocks)
        after = os.fstat(fd)
        need(version(before) == version(after) == version(path.lstat()), "input changed: " + str(path))
        need(len(raw) == before.st_size, "whole input EOF required: " + str(path))
        if expected is not None:
            need((len(raw), identity(raw)["sha256"]) == expected, "whole input digest differs: " + str(path))
        return raw, {"path": str(path), **identity(raw), "version": list(version(after))}
    finally:
        os.close(fd)

def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("nonfinite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete output readback required")
    return identity(raw)

def duration_seconds(value):
    units = {"us": Decimal("0.000001"), "ms": Decimal("0.001"), "s": Decimal(1),
             "min": Decimal(60), "h": Decimal(3600), "d": Decimal(86400)}
    position, total = 0, Decimal(0)
    for match in re.finditer(r"([0-9]+(?:\.[0-9]+)?)(us|ms|min|s|h|d)", value):
        need(not value[position:match.start()].strip(), "unsupported systemd duration")
        total += Decimal(match[1]) * units[match[2]]
        position = match.end()
    need(position and not value[position:].strip(), "incomplete systemd duration")
    return total

def observe_limits(unit, expected_nice, memory_max=MEMORY_MAX, wall_seconds=WALL_SECONDS):
    need(re.fullmatch(r"heptatorch-current110-owner-capacity-prepare-[0-9]+-[0-9]+", unit),
         "explicit CI stage service name required")
    cgroup_text = Path("/proc/self/cgroup").read_text()
    rows = [line[3:] for line in cgroup_text.splitlines() if line.startswith("0::")]
    need(len(rows) == 1, "one unified cgroup required")
    relative = PurePosixPath(rows[0])
    need(relative.is_absolute() and ".." not in relative.parts and str(relative) == rows[0],
         "canonical cgroup required")
    cgroup = Path("/sys/fs/cgroup").joinpath(*relative.parts[1:])
    memory = (cgroup / "memory.max").read_text().strip()
    need(memory == str(memory_max), "observed aggregate memory.max must equal the exact stage budget")
    nice = os.getpriority(os.PRIO_PROCESS, 0)
    need(nice == expected_nice, "observed process nice differs from the stage policy")
    names = ("MemoryMax", "RuntimeMaxUSec", "Nice", "KillMode", "User", "ControlGroup",
             "ExecMainPID", "CPUQuotaPerSecUSec")
    command = ["/usr/bin/systemctl", "show", unit] + ["--property=" + name for name in names]
    result = subprocess.run(command, capture_output=True, timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
    need(result.returncode == 0 and not result.stderr, "actual service property read failed")
    properties = {}
    for line in result.stdout.decode("utf-8", "strict").splitlines():
        key, value = line.split("=", 1)
        need(key in names and key not in properties, "unique requested service properties required")
        properties[key] = value
    need(set(properties) == set(names), "complete service property response required")
    need(properties["MemoryMax"] == memory and properties["Nice"] == str(expected_nice)
         and duration_seconds(properties["RuntimeMaxUSec"]) == wall_seconds
         and properties["KillMode"] == "control-group"
         and properties["ControlGroup"] == rows[0]
         and properties["ExecMainPID"] == str(os.getpid())
         and properties["User"] in (str(os.geteuid()), pwd.getpwuid(os.geteuid()).pw_name)
         and properties["CPUQuotaPerSecUSec"] == "infinity",
         "actual service limits, owner, or process identity differ")
    need(resource.getrlimit(resource.RLIMIT_CPU) == (resource.RLIM_INFINITY, resource.RLIM_INFINITY),
         "no additional per-process CPU quota")
    cpu_limits = []
    for parent in (cgroup, *cgroup.parents):
        if parent != Path("/sys/fs/cgroup") and Path("/sys/fs/cgroup") not in parent.parents:
            break
        maximum = parent / "cpu.max"
        if maximum.exists():
            raw = maximum.read_text().strip()
            quota, period = raw.split()
            need((quota == "max" or quota.isdecimal()) and period.isdecimal() and int(period) > 0,
                 "valid actual CPU controller record required")
            cpu_limits.append({"cgroup": str(parent), "cpu_max": raw, "quota": quota, "period": int(period)})
    need(cpu_limits and cpu_limits[0]["cgroup"] == str(cgroup) and cpu_limits[0]["quota"] == "max",
         "the stage must not impose a CPU quota")
    return {"aggregate_memory_max_bytes": memory_max, "runtime_max_seconds": wall_seconds,
            "nice": nice, "service_CPU_quota": None, "ancestor_CPU_limits": cpu_limits,
            "service": unit, "properties": properties,
            "systemctl_argv": command, "systemctl_stdout": result.stdout.decode(),
            "systemctl_stderr": result.stderr.decode(), "cgroup": rows[0],
            "cgroup_membership": cgroup_text,
            "memory_events_before": (cgroup / "memory.events").read_text()}

def child(argv, root, output, cgroup_name):
    stdout_path, stderr_path = output / "child.stdout", output / "child.stderr"
    environment = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1"}
    start = time.monotonic()
    with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                   cwd=root, env=environment)
        code = process.wait()
        stdout.flush()
        stderr.flush()
        os.fsync(stdout.fileno())
        os.fsync(stderr.fileno())
    cgroup = Path("/sys/fs/cgroup").joinpath(*PurePosixPath(cgroup_name).parts[1:])
    members = (cgroup / "cgroup.procs").read_text()
    pids = {int(value) for value in members.split()}
    child_cgroups = sorted(str(path) for path in cgroup.iterdir() if path.is_dir())
    descendants_gone = pids == {os.getpid()} and not child_cgroups
    if not descendants_gone:
        save(output / "CHILD.json", {"argv": argv, "pid": process.pid, "exit_code": code,
             "cgroup_members_after_child_exit": members, "child_cgroups": child_cgroups,
             "stdout_EOF": False, "stderr_EOF": False,
             "status": "FAIL_LIVE_CGROUP_DESCENDANTS_AFTER_CHILD_EXIT"})
        raise ValueError("complete stream EOF unavailable: cgroup descendants remain")
    _, out_row = read(stdout_path)
    _, err_row = read(stderr_path)
    record = {"argv": argv, "cwd": str(root), "environment": environment, "pid": process.pid,
              "exit_code": code, "elapsed_seconds": time.monotonic() - start, "child_reaped": True,
              "stdout": out_row, "stderr": err_row, "stdout_EOF": True, "stderr_EOF": True,
              "cgroup_members_after_child_exit": members, "child_cgroups": child_cgroups,
              "all_child_processes_terminated": descendants_gone,
              "outer_timeout_enforcer": "observed systemd RuntimeMaxUSec; whole cgroup KillMode"}
    save(output / "CHILD.json", record)
    return code, read(stdout_path)[0], read(stderr_path)[0], record

CONSTANTS = {'profile': {'bytes': 23296, 'sha256': 'd4db293a66c63a92904fab1e4755287cb91eca7757db823a7952d818ed0c012b'}, 'source_index': {'bytes': 23305, 'sha256': '75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb'}, 'source_relation': {'bytes': 299692, 'sha256': '90d6392194ec200045fbb4b62b3719e0e954f0a5f061e824cbe718248c3889d8'}, 'profile_relation': {'bytes': 49691, 'sha256': '1dfc89d97dfd0d2fe06608a86a82ae6822d3c0fcea83c0d6741b06533885c0dc'}, 'constructor': {'bytes': 21287, 'sha256': '7776eeea4f19e56a4aca8834094cd67a714ce3efae423f17c94029e806ccf79d'}, 'fixed': {'bytes': 2190, 'sha256': '85c902b8b22e464b2af17c4467c1df40ed4b8ec3d1cfa6020037bea9c2971877'}}
INPUTS = {'BASELINE_EXECUTED_BUILDER.py': {'bytes': 18797, 'sha256': '1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717'}, 'BASELINE_PROFILE.json': {'bytes': 21724, 'sha256': 'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'}, 'BASELINE_SOURCE_BUILDER.py': {'bytes': 18797, 'sha256': '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'}, 'CAPACITY_MANIFEST.json': {'bytes': 12266, 'sha256': '86eb6824eff898dfbbff1503a11e2743030b8bc1e3a77a8fec9e80f69ab3de81'}, 'CAPACITY_PROFILE.json': {'bytes': 21730, 'sha256': '40d0d5457f756fedeae1348da60aaf5a3ad358efbe83f51657c5e11eef5a743e'}, 'CAPACITY_SOURCE_INDEX.json': {'bytes': 24070, 'sha256': '964bb10c77d6c30b1b391fd673ed21b06e613b25c8ba284ac9af0764fe2abe94'}, 'CAPACITY_SOURCE_PATCH.json': {'bytes': 144885, 'sha256': '17ec20d35a7fd4fa8f34c1683a019fac1e2de20a1ce779bc66ee75045eb839e5'}, 'FUNCTION.after.hepta': {'bytes': 6586, 'sha256': '0d8f60eab66d580a8d8173295ef08f333ee6123252171353238398b9ecd2fbf4'}, 'FUNCTION.before.hepta': {'bytes': 12384, 'sha256': '22e2b2a6b5ad88bfd55003669817103c005b2a20e75f3568331020846480d929'}, 'INSPECT_STACK.py': {'bytes': 4962, 'sha256': '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'}, 'OWNER9_EXECUTED_BUILDER.py': {'bytes': 18797, 'sha256': 'da91133daf840d08d1933bf43192d76c2c54e0b9a566149c3649f37027a9436e'}, 'OWNER9_MANIFEST.json': {'bytes': 12266, 'sha256': 'a972021f4b70c3782e20bd2e760669b197f31397f9abcf4caef1dfc75c74846f'}, 'OWNER9_PROFILE.json': {'bytes': 22741, 'sha256': '762d9758361970361a001b97f592fb81d3bcf09b7361bf617f516f2351e9129f'}, 'OWNER9_SOURCE_BUILDER.py': {'bytes': 18797, 'sha256': '7b5ba908afcc796faa00182e380dccfcef6b13076946f9f16e22df077491a1af'}, 'OWNERS_V9_COMPLETE_RELATION.json': {'bytes': 137685, 'sha256': 'a05aa63f233cd62f8847117eee9a6d58964bf1171b510ec6a8b397c81f424134'}, 'owners.v9.hepta': {'bytes': 52179, 'sha256': '91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'}}
DIRECTORY = 'tools/current_runtime/current110_owner_capacity'

def layout(repo,output,unit,head,run_id,attempt,job):
    need(re.fullmatch(r'[0-9a-f]{40}',head)and re.fullmatch(r'[1-9][0-9]*',run_id)and re.fullmatch(r'[1-9][0-9]*',attempt)and job=='owner_capacity','actual isolated CI identifiers')
    need(output.name=='prepare'and output.parent.name=='heptatorch-current110-owner-capacity-'+run_id+'-'+attempt,'exact fresh source preparation output')
    need(unit=='heptatorch-current110-owner-capacity-prepare-'+run_id+'-'+attempt,'same actual source service')
    need(not output.exists()and repo!=output and repo not in output.parents and output not in repo.parents,'fresh private preparation outside checkout')
    return output/'result'

def main(argv=None):
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('repo','output'):p.add_argument('--'+n,type=Path,required=True)
    for n in ('unit','head','run-id','run-attempt','job'):p.add_argument('--'+n,required=True)
    a=p.parse_args(argv);repo=plain_path(a.repo);output=plain_path(a.output)
    result_root=layout(repo,output,a.unit,a.head,a.run_id,a.run_attempt,a.job)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated source producer')
    output.mkdir(parents=True,exist_ok=False);start=time.monotonic();watched=[];error=None
    report=dict(schema='heptatorch.owner-v9.capacity-v2.ci-source-preparation.v1',status='FAIL',stage='prepare',head=a.head,run_id=a.run_id,run_attempt=a.run_attempt,job=a.job,
                input_files=[],native_execution=False,active_PROFILE_modified=False,application_qualification=None,full_SOURCE_admission=None)
    save(output/'START.json',report.copy())
    def bind(path,expected=None):
        raw,row=read(path,expected)
        try:relative=plain_path(path).relative_to(repo).as_posix()
        except ValueError:relative=None
        if relative is not None:
            committed=subprocess.check_output(['/usr/bin/git','--no-replace-objects','-C',str(repo),'cat-file','blob',a.head+':'+relative],timeout=10,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'})
            need(committed==raw,'whole committed preparation input '+relative)
            row.update(commit_path=relative,whole_commit_blob_equal=True,git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
        watched.append((path,raw,row));report['input_files'].append(row);return raw
    try:
        need(subprocess.check_output(['/usr/bin/git','-C',str(repo),'rev-parse','HEAD'],timeout=10,env={'PATH':'/usr/bin:/bin','LC_ALL':'C'}).decode().strip()==a.head,'same actual checkout head')
        bind(Path(__file__));report['limits']=observe_limits(a.unit,19,2147483648,90);save(output/'OBSERVED_LIMITS.json',report['limits'])
        report['python']=dict(executable=sys.executable,version=sys.version,platform=platform.platform(),machine=platform.machine(),image=read(Path(sys.executable).resolve())[1])
        controls=repo/DIRECTORY
        bind(controls/'PREPARE_OWNER_CAPACITY.v2.py',(CONSTANTS['constructor']['bytes'],CONSTANTS['constructor']['sha256']))
        bind(controls/'FIXED_INPUTS.json',(CONSTANTS['fixed']['bytes'],CONSTANTS['fixed']['sha256']))
        need({x.name for x in (controls/'source_inputs').iterdir()}==set(INPUTS),'exact closed16 preparation inputs')
        for name,row in sorted(INPUTS.items()):bind(controls/'source_inputs'/name,(row['bytes'],row['sha256']))
        original=INPUTS['BASELINE_PROFILE.json']
        bind(repo/'runtime/current110/PROFILE.json',(original['bytes'],original['sha256']))
        command=[sys.executable,'-I','-S','-B',str(controls/'PREPARE_OWNER_CAPACITY.v2.py'),'--inputs',str(controls/'source_inputs'),'--fixed',str(controls/'FIXED_INPUTS.json'),'--baseline',str(repo/'runtime/current110'),'--output',str(result_root)]
        save(output/'REQUEST.json',dict(schema='heptatorch.owner-v9.capacity-v2.ci-source-request.v1',argv=command,head=a.head,unit=a.unit,run_id=a.run_id,run_attempt=a.run_attempt,job=a.job,
            resource_policy=dict(memory_max_bytes=2147483648,timeout_seconds=90,nice=19,cpu_quota=None,rlimit_cpu_seconds=60),source_constructor=CONSTANTS['constructor'],fixed_inputs=CONSTANTS['fixed'],
            active_PROFILE_modified=False,native_build=None,application_qualification=None))
        resource.setrlimit(resource.RLIMIT_CPU,(60,60))
        code,stdout,stderr,process=child(command,repo,output,report['limits']['cgroup']);report['process']=process
        need(code==0 and not stderr,'complete private source constructor exit0')
        inner=parse(bind(result_root/'REPORT.json'))
        need(inner['status']=='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY'and inner['package']==str(result_root/'package')and inner['files']==110 and inner['changed_files']==5 and inner['unchanged_files']==105,'complete genuine private source report')
        for field,name in [('profile','package/PROFILE.json'),('source_index','SOURCE_INDEX.json'),('source_relation','SOURCE_RELATION.json'),('profile_relation','PROFILE_WHOLE_RELATION.json')]:
            need(inner[field]==CONSTANTS[field],'exact entire deterministic composition '+field)
            bind(result_root/name,(CONSTANTS[field]['bytes'],CONSTANTS[field]['sha256']))
        need(all(inner[k]is None for k in('native_build','machine_readback','numerical_qualification','full_SOURCE_admission')),'pure source result grants no later qualification')
        expected_stdout=dict(status=inner['status'],profile=inner['profile'],counts={k:inner['proofs']['combined_summary'][k]for k in('functions','blocks','instructions','units_planned')},physical=inner['proofs']['physical_counts'])
        need(parse(stdout)==expected_stdout,'complete actual source summary')
        report['source_result']=inner;report['status']='PASS_PRIVATE_OWNER_V9_CAPACITY_V2_SOURCE_ONLY'
        for path,raw,row in watched:
            after,reread=read(path,(row['bytes'],row['sha256']));need(after==raw and reread['version']==row['version'],'all preparation inputs unchanged')
        report['all_watched_inputs_unchanged']=True
    except BaseException:
        error=traceback.format_exc();report['error']=error;report['status']='FAIL'
    report['elapsed_seconds']=time.monotonic()-start;row=save(output/'REPORT.json',report)
    print(json.dumps(dict(status=report['status'],report=row,native_execution=False,application_qualification=None),sort_keys=True))
    if error:print(error,file=sys.stderr)
    return 1 if error else 0
if __name__=='__main__':raise SystemExit(main())
