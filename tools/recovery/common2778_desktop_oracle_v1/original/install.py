"""Fresh primary Oracle install; no native/HIA execution or qualification."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source"
ORIGINAL = SOURCE / "tests/current_runtime_process.py"
ORIGINAL_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
BASE_PYTHON = "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3.12"
WHEEL = Path("/tmp/HeptaTorch-common2764-hosted-rolling-v3/selected/cas/0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3-0644")
GIB = 1 << 30
MIB = 1 << 20
PROFILE = dict(schema="heptatorch.reference2778.fresh-install.resources.v1",
    startup_disk_bytes=3*GIB, running_disk_reserve_bytes=2*GIB,
    startup_memory_bytes=3*GIB, running_memory_reserve_bytes=2*GIB,
    output_cap_bytes=1280*MIB, stop_before_output_bytes=1216*MIB,
    sampling_seconds=2, allowed_symlink="environment/lib64 -> lib",
    scope="Fresh reference installation only; no native or original numerical guard changes",
    planning_basis=dict(official_wheel_uncompressed_bytes=752615864,
       official_wheel_download_bytes=209530490,
       numpy_and_transitive_dependencies_allowance_bytes=140*MIB,
       no_pip_cache=True, bytecode_compilation=False))
PROXY_KEYS = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY",
              "http_proxy", "https_proxy", "all_proxy", "no_proxy",
              "SSL_CERT_FILE", "SSL_CERT_DIR", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")

def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def observation():
    memory = int(next(line.split()[1] for line in Path("/proc/meminfo").read_text().splitlines()
        if line.startswith("MemAvailable:"))) * 1024
    logical = allocated = files = 0
    for directory, dirs, names in os.walk(HERE, followlinks=False):
        for name in dirs + names:
            path = Path(directory) / name
            try:
                row = path.lstat()
            except FileNotFoundError:
                continue
            if path.is_symlink():
                need(path == HERE / "environment/lib64" and os.readlink(path) == "lib",
                     "unplanned installation symlink: " + str(path))
                continue
            if path.is_file():
                logical += row.st_size
                allocated += row.st_blocks * 512
                files += 1
    return dict(disk_free_bytes=shutil.disk_usage(HERE).free, memory_available_bytes=memory,
                output_logical_bytes=logical, output_allocated_bytes=allocated, files=files)

def violation(row, startup=False):
    checks = [
        (row["disk_free_bytes"] >= PROFILE["startup_disk_bytes" if startup else "running_disk_reserve_bytes"], "INSTALL_DISK_RESERVE"),
        (row["memory_available_bytes"] >= PROFILE["startup_memory_bytes" if startup else "running_memory_reserve_bytes"], "INSTALL_MEMORY_RESERVE"),
        (max(row["output_logical_bytes"], row["output_allocated_bytes"]) < PROFILE["stop_before_output_bytes"], "INSTALL_OUTPUT_BOUND")]
    return next((name for ok, name in checks if not ok), None)

def derived_process():
    raw = ORIGINAL.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA, "complete original supervisor pin")
    changes = [
        (b"env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})",
         b"env=REFERENCE_INSTALL_ENV)"),
        (b"                tree.track()\n                if time.monotonic() >= deadline:",
         b"                tree.track()\n"
         b"                if not receipt.get('resource_violation'):\n"
         b"                    resource_reason = RESOURCE_OBSERVER(tree)\n"
         b"                    if resource_reason is not None:\n"
         b"                        receipt['resource_violation'] = resource_reason\n"
         b"                        stop()\n"
         b"                        deadline = time.monotonic() + 10\n"
         b"                if time.monotonic() >= deadline:")
    ]
    body = raw
    for before, after in changes:
        need(body.count(before) == 1 and after not in body, "one explicit supervisor adaptation")
        body = body.replace(before, after)
    restored = body
    for before, after in reversed(changes):
        need(restored.count(after) == 1, "one exact inverse location")
        restored = restored.replace(after, before)
    need(restored == raw, "whole original supervisor recovered byte for byte")
    old = {n.name: ast.get_source_segment(raw.decode(), n) for n in ast.parse(raw).body
           if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    new = {n.name: ast.get_source_segment(body.decode(), n) for n in ast.parse(body).body
           if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    need(old.keys() == new.keys() and [name for name in old if old[name] != new[name]] == ["execute"],
         "only execute resource observation and explicit reference environment adapted")
    return body, dict(original_sha256=ORIGINAL_SHA, original_bytes=len(raw),
        derived_bytes=len(body), derived_sha256=hashlib.sha256(body).hexdigest(),
        complete_original_inverse=True, original_exact_PID_starttime_pidfd_cleanup_and_EOF_unchanged=True,
        changes=[dict(before=a.decode(), after=b.decode(), occurrences=1) for a,b in changes])

def run_stage(name, argv, timeout, *, oracle=False):
    directory = HERE / "processes" / name
    directory.mkdir(parents=True, exist_ok=False)
    initial = observation()
    write_json(directory / "initial.json", initial)
    need(violation(initial) is None, "pre-stage resource refusal: " + str(violation(initial)))
    body, inverse = derived_process()
    (directory / "complete-process-derived.py").write_bytes(body)
    write_json(directory / "complete-process-inverse.json", inverse)
    module = types.ModuleType("reference2778_complete_original_supervisor_" + name)
    module.__file__ = str(ORIGINAL)
    env = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
           "TMPDIR": str(HERE / "temporary"), "PIP_CONFIG_FILE": os.devnull,
           "PIP_DISABLE_PIP_VERSION_CHECK": "1", "PIP_NO_INPUT": "1", "PIP_NO_CACHE_DIR": "1",
           "PYTHONDONTWRITEBYTECODE": "1"}
    if not oracle:
        env.update({key: os.environ[key] for key in PROXY_KEYS if key in os.environ})
    else:
        env.update(ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                   MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    module.REFERENCE_INSTALL_ENV = env
    last = 0.0
    samples = 0
    minima = {k: initial[k] for k in ("disk_free_bytes", "memory_available_bytes")}
    peaks = {k: initial[k] for k in ("output_logical_bytes", "output_allocated_bytes", "files")}
    peaks["sampled_owned_RSS_bytes"] = 0
    def observe(tree):
        nonlocal last, samples
        now = time.monotonic()
        if now-last < PROFILE["sampling_seconds"]:
            return None
        last = now
        samples += 1
        row = observation()
        rss = 0
        for pid, known in tree.running().items():
            try:
                status = (Path("/proc")/str(pid)/"status").read_text().splitlines()
                value = int(next((line.split()[1] for line in status if line.startswith("VmRSS:")), "0")) * 1024
                current = module.process_row(pid)
                if current["start_ticks"] == known["start_ticks"]:
                    rss += value
            except (FileNotFoundError, ProcessLookupError):
                pass
        peaks["sampled_owned_RSS_bytes"] = max(peaks["sampled_owned_RSS_bytes"], rss)
        for key in minima:
            minima[key] = min(minima[key], row[key])
        for key in ("output_logical_bytes", "output_allocated_bytes", "files"):
            peaks[key] = max(peaks[key], row[key])
        return violation(row)
    module.RESOURCE_OBSERVER = observe
    exec(compile(body, str(directory/"complete-process-derived.py"), "exec", dont_inherit=True), module.__dict__)
    receipt = None
    write_json(directory/"request.json", dict(argv=argv, timeout_seconds=timeout,
        cwd=str(SOURCE), actual_environment_keys=sorted(env), network_environment_values_not_published=True))
    try:
        receipt = module.execute(argv, directory, timeout, cwd=SOURCE)
    finally:
        final = observation()
        write_json(directory/"resources.json", dict(profile=PROFILE, initial=initial, final=final,
             minima=minima, peaks=peaks, samples=samples, final_violation=violation(final),
             actual_process_resource_violation=receipt.get("resource_violation") if receipt else None))
    need(receipt["started"] and receipt["exit_code"] == 0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
         and not receipt.get("timed_out") and not receipt.get("resource_violation")
         and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
         and not receipt["running_descendants_after_cleanup"],
         name + " original complete process qualification: " + repr(receipt))
    # pip can print legitimate package-install warnings; its complete stderr is retained, never hidden.
    if oracle:
        need(receipt["stderr_bytes"] == 0, "verification stderr must be empty")
    print(json.dumps(dict(stage=name, status="PASS_COMPLETE_PROCESS", seconds=receipt["elapsed_seconds"],
         stdout_bytes=receipt["stdout_bytes"], stderr_bytes=receipt["stderr_bytes"])), flush=True)
    return receipt

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    lock = json.loads((SOURCE/"compatibility/pytorch-oracle-lock.json").read_text())
    python = str(HERE/"environment/bin/python")
    common = [python,"-I","-B","-m","pip","install","--disable-pip-version-check","--no-input","--no-cache-dir","--no-compile"]
    stages = [
        ("fresh-venv", [BASE_PYTHON,"-I","-B","-m","venv","--copies",str(HERE/"environment")],120,False),
        ("official-torch-install", common+["--report",str(SOURCE/"build/pytorch-install.json"),lock["oracle"]["wheel"]["url"]],600,False),
        ("official-numpy-install", common+["--report",str(SOURCE/"build/pytorch-reference-support-install.json"),"-r",str(SOURCE/"compatibility/pytorch-reference-requirements.txt")],180,False),
        ("complete-reference-verification",[python,"-I","-B",str(HERE/"verify.py")],240,True)]
    plan = dict(schema="heptatorch.reference2778.fresh-install.plan.v1",profile=PROFILE,
        interpreter=BASE_PYTHON,wheel_input=str(WHEEL),stages=[dict(name=n,argv=a,timeout=t,oracle=o) for n,a,t,o in stages],
        native_executed=False, new_numeric_qualification_granted=False)
    if not args.execute:
        print(json.dumps(plan,sort_keys=True,indent=2))
        return
    need(not (HERE/"environment").exists() and not (HERE/"processes").exists(), "fresh installation only; do not resume a failed environment")
    need(WHEEL.is_file(), "previously fully verified official wheel must physically exist")
    before = observation()
    write_json(HERE/"start-resources.json",before)
    write_json(HERE/"plan.json",plan)
    need(violation(before,startup=True) is None, "initial installation resource refusal: "+str(violation(before,startup=True)))
    (HERE/"temporary").mkdir()
    (SOURCE/"build").mkdir(exist_ok=True)
    sources={str(p.relative_to(HERE)):dict(bytes=p.stat().st_size,sha256=digest(p))
             for p in sorted((SOURCE).rglob("*")) if p.is_file()}
    sources.update({name:dict(bytes=(HERE/name).stat().st_size,sha256=digest(HERE/name))
                    for name in ("install.py","verify.py","fixed-inputs.json","source-restoration.json")})
    write_json(HERE/"frozen-installation-inputs.json",sources)
    results={}
    try:
        for name,argv,timeout,oracle in stages:
            results[name]=run_stage(name,argv,timeout,oracle=oracle)
        need(all(p.is_file() and p.stat().st_size==row["bytes"] and digest(p)==row["sha256"]
                 for name,row in sources.items() for p in [HERE/name]),"all frozen installation sources unchanged")
        verification=json.loads((HERE/"verification/report.json").read_text())
        need(verification["status"]=="PASS_COMPLETE_FIXED_ORACLE_INSTALLATION","complete actual verification")
        write_json(HERE/"report.json",dict(schema="heptatorch.reference2778.fresh-install.v1",
           status="PASS_FRESH_OFFICIAL_ORACLE_INSTALLATION",interpreter=python,
           processes=results,verification=dict(path=str(HERE/"verification/report.json"),
            bytes=(HERE/"verification/report.json").stat().st_size,sha256=digest(HERE/"verification/report.json")),
           sources_unchanged=True,native_executed=False,new_numeric_qualification_granted=False))
        print("PASS_FRESH_OFFICIAL_ORACLE_INSTALLATION",flush=True)
    except BaseException as error:
        write_json(HERE/"failure.json",dict(schema="heptatorch.reference2778.fresh-install.failure.v1",
            status="FAIL_RETAINED",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
            completed_stages=list(results),native_executed=False,new_numeric_qualification_granted=False))
        raise

if __name__=="__main__":
    main()
