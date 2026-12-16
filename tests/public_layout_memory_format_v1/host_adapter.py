#!/usr/bin/env python3
"""Recorded host C-API transport compilation and pure receipt readback, never HIA qualification."""
import hashlib
from pathlib import Path
import platform
import shlex
import shutil
import sys
import sysconfig

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "tools/public_layout_memory_format_v1/object_adapter.c"
MODULE = "_heptatorch_layout_memory_format_adapter"
FLAGS = ("-std=c11","-O2","-fPIC","-shared","-fvisibility=hidden","-Wl,--build-id=none")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def configuration():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.platform == "linux" and platform.machine() == "x86_64",
         "documented CPython3.12 Linux x86-64 host extension infrastructure")
    includes = list(dict.fromkeys(str(Path(sysconfig.get_path(name)).resolve(strict=True))
                                 for name in ("include","platinclude")))
    suffix = sysconfig.get_config_var("EXT_SUFFIX")
    need(type(suffix) is str and suffix.startswith(".") and suffix.endswith(".so")
         and "/" not in suffix and all(not any(c.isspace() for c in path) for path in includes)
         and all(Path(path).is_dir() for path in includes)
         and any((Path(path) / "Python.h").is_file() for path in includes),
         "installed development headers and ordinary public extension suffix")
    return dict(Python_executable=str(Path(sys.executable).resolve(strict=True)),
        Python_version=sys.version,include_directories=includes,extension_suffix=suffix,
        documented_CPython_Full_API="3.12",
        Limited_or_Stable_ABI_claimed=False,main_interpreter_only=True,flags=list(FLAGS))


def paths(directory,compiler,profile):
    folder = Path(directory) / "layout-memory-format-adapter"
    source = folder / "object_adapter.c"
    binary = folder / (MODULE+profile["extension_suffix"])
    depfile = folder / "dependencies.d"
    argv = [str(compiler),*FLAGS]
    for include in profile["include_directories"]:
        argv += ["-I",include]
    argv += ["-MD","-MF",str(depfile),"-MT","host-layout-memory-format-adapter",
             str(source),"-o",str(binary)]
    return folder,source,binary,depfile,argv


def dependencies(raw,source):
    words = shlex.split(raw.decode("utf-8").replace("\\\n"," "))
    need(len(words) > 2 and words[0] == "host-layout-memory-format-adapter:",
         "complete ordinary compiler dependency output for this one adapter")
    all_paths = list(dict.fromkeys(Path(word).resolve(strict=True) for word in words[1:]))
    need(source.resolve(strict=True) in all_paths and all(path.is_file() for path in all_paths),
         "compiler dependency census contains the exact complete C source and every header")
    headers = sorted((path for path in all_paths if path != source.resolve(strict=True)),key=str)
    need(headers and any(path.name == "Python.h" for path in headers),
         "actual compiler consumed the complete installed public Python headers")
    return headers


def build(directory,inputs,builder,owner,environment,completed):
    directory = Path(directory).resolve(strict=True)
    profile = configuration()
    compiler = shutil.which("cc")
    need(compiler is not None,"real host C compiler for the explicit call transport")
    compiler = Path(compiler).resolve(strict=True)
    compiler_raw = inputs.read(compiler)
    inputs.read(profile["Python_executable"])
    folder,source,binary,depfile,argv = paths(directory,compiler,profile)
    folder.mkdir()
    (folder / "headers").mkdir()
    raw_source = inputs.read(SOURCE)
    source.write_bytes(raw_source)
    inputs.read(source)
    running = directory / "layout-memory-format-adapter-compile"
    running.mkdir()
    receipt = owner.run_owned(argv,cwd=str(directory),env=environment,
        stdout_path=running / "stdout.raw",stderr_path=running / "stderr.raw",
        receipt_path=running / "owner.json",qualification_seconds=120)
    need(completed(receipt,running) == b"","actual separately owned host C-API adapter compilation")
    binary_raw = inputs.read(binary)
    dependency_raw = inputs.read(depfile)
    headers = []
    for index,path in enumerate(dependencies(dependency_raw,source)):
        raw = inputs.read(path)
        snapshot = folder / "headers" / (str(index).zfill(4)+"-"+path.name)
        snapshot.write_bytes(raw)
        need(inputs.read(snapshot) == raw,"entire actual compiler header retained in the archive")
        headers.append(dict(path=str(path),snapshot=str(snapshot),**identity(raw)))
    result = dict(schema="heptatorch.public-layout-memory-format.host-layout-memory-format-adapter-build.v1",
        source=dict(path=str(source),**identity(raw_source)),
        original_source=dict(path=str(SOURCE),**identity(raw_source)),
        compiler=dict(path=str(compiler),**identity(compiler_raw)),
        binary=dict(path=str(binary),**identity(binary_raw)),profile=profile,
        dependency_file=dict(path=str(depfile),**identity(dependency_raw)),
        headers=headers,compile_argv=argv,compile_receipt=receipt,
        actual_host_compile_processes=1,host_assisted_C_API_infrastructure=True,
        native_value_decisions_in_adapter=False,pure_HIA_CPython_frontend_qualified=False)
    builder.dump(folder / "build.json",result)
    inputs.read(folder / "build.json")
    return result


def verify(directory,record,inputs,builder,shared_reader,upstream):
    """Re-read full compile custody and archived bytes without importing the adapter."""
    directory = Path(directory).resolve(strict=True)
    need(record["schema"] == "heptatorch.public-layout-memory-format.host-layout-memory-format-adapter-build.v1"
         and record["host_assisted_C_API_infrastructure"] is True
         and record["native_value_decisions_in_adapter"] is False
         and record["pure_HIA_CPython_frontend_qualified"] is False
         and type(record["actual_host_compile_processes"]) is int
         and record["actual_host_compile_processes"] == 1,
         "explicit separate host adapter compilation never qualifies an HIA frontend")
    profile = configuration()
    compiler = Path(record["compiler"]["path"]).resolve(strict=True)
    folder,source,binary,depfile,argv = paths(directory,compiler,profile)
    need(record["profile"] == profile and record["compile_argv"] == argv
         and inputs.json(folder / "build.json") == record,
         "complete actual adapter build profile, argv and stored receipt")
    for path,field in ((source,"source"),(SOURCE,"original_source"),(compiler,"compiler"),
                       (binary,"binary"),(depfile,"dependency_file")):
        need(record[field] == dict(path=str(path),**identity(inputs.read(path))),
             "entire recorded host adapter source/compiler/binary/dependency identity: "+field)
    need(inputs.read(source) == inputs.read(SOURCE),"complete independently copied adapter source")
    inputs.read(profile["Python_executable"])
    need(shared_reader.owned(directory / "layout-memory-format-adapter-compile",record["compile_receipt"],
         inputs,builder,argv,directory,120,upstream) == b"",
         "full actual host compiler output and original process-owner lifetime")
    headers = dependencies(inputs.read(depfile),source)
    need(len(headers) == len(record["headers"]),"complete compiler dependency header count")
    for index,(path,row) in enumerate(zip(headers,record["headers"])):
        snapshot = folder / "headers" / (str(index).zfill(4)+"-"+path.name)
        raw = inputs.read(path)
        need(row == dict(path=str(path),snapshot=str(snapshot),**identity(raw))
             and inputs.read(snapshot) == raw,
             "every actually used compiler header is rechecked in full with its archived copy")
    return dict(binary=record["binary"],source=record["source"],headers=len(headers),
        actual_host_compile_processes=1,host_assisted_C_API_infrastructure=True,
        native_value_decisions_in_adapter=False,pure_HIA_CPython_frontend_qualified=False)
