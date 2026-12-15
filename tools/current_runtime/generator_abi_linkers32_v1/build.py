#!/usr/bin/env python3
"""Cold-build input32 runtime and legacy-session ABI tools without changing their ABI."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys
import time
import traceback

UPSTREAM = "f33d8da316de8fdf27b504371f1a5310997ff548"
CONTRACT = "8cbf1595eeaef6280621120dd407066ae4f992ff9f9129f3404f8c36965a304c"
PROFILE = "c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"
STARTUP = "89e57b1da4b00e239a456595d88d7bd9a83cfad22ff4d2584a5ea584f3cb460a"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
TOOL_LINKER = "fa3065b5dc42bfe09fd29cf773c5adc5a9296c125a6a161daecf2fa885ea160b"
OLD = {
    "runtime": ("b5a409c4beea4fbae09c1b9acec9b0d1b2440ac578bcd9c950d015af2b714cd9",
                "0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7"),
    "session": ("c55e06671af4a8160629691bce14852ee3664e62094c070271bf7eec156634a9",
                "aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16"),
}
BOOT_SOURCE = "80748b73685af56ee9640760b866612b65ac0c3cca8a383eb45c90e86fb99747"
BOOT_AUTHORING = "f11ad1ff2e5373c1fa976dbc5590693c196cb923c1734b0950f7fba76790cf90"
INPUT_BYTES, IMAGE_BYTES, WORK_BYTES, STACK_BYTES = 32 << 20, 8 << 20, 16 << 20, 8 << 20


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def exported(raw):
    first, rest = raw.split(b"\n", 1)
    need(not rest.startswith(b"exports("), "one exact f0-only export envelope")
    result = first + b"\nexports(f0)\n" + rest
    need(result.replace(b"\nexports(f0)\n", b"\n", 1) == raw, "whole export-envelope inverse")
    return result


def link_request(obj):
    return b"HIASTKL1" + struct.pack("<3Q", 1, 2, 0) + b"f0" + struct.pack("<Q", len(obj)) + obj


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("upstream", "stack-build", "support-root", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated assertion-enabled tool build")
    up, stack, support = (x.resolve(strict=True) for x in (a.upstream, a.stack_build, a.support_root))
    out = a.output.absolute()
    need(not out.exists() and all(not out.is_relative_to(r) and not r.is_relative_to(out)
                                for r in (up, stack, support)), "fresh separate tool output")
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.generator131.abi-linkers-input32.build.v1",
        status="FAIL_NATIVE_TOOL_BUILD", inputs={}, processes=[], products={}, source_proofs={},
        input_bytes=INPUT_BYTES, application_image_limit=IMAGE_BYTES,
        tool_workspace_bytes=WORK_BYTES, tool_stack_bytes=STACK_BYTES,
        application_executed=False, ABI59_qualified=False, Generator131_qualified=False,
        full_pytorch_rewrite_complete=False)
    inputs = report["inputs"]
    def bind(path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "ordinary canonical input " + str(path))
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "regular input " + str(path))
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
        need(all(getattr(before,k) == getattr(after,k) for k in fields), "stable full input")
        pin = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
        need(expected is None or pin["sha256"] == expected, "exact full input pin " + str(path))
        need(inputs.setdefault(str(path),pin) == pin, "unchanged repeated input")
        return raw
    def save():
        write_json(out / "build.json", report)
    def native(name, tool, payload, executable):
        directory = out / "processes" / name
        directory.mkdir(parents=True, exist_ok=False)
        (directory / "input.bin").write_bytes(payload)
        before_tool = tool.read_bytes()
        row = dict(name=name, argv=[str(tool)], tool_sha256=sha(before_tool),
            input_bytes=len(payload), input_sha256=sha(payload), directory=str(directory),
            timeout_seconds=120, environment={"PATH":""}, started=False, stdout_EOF=False,
            stderr_EOF=False, timed_out=False, descendant_processes_expected=0)
        report["processes"].append(row);save()
        started=time.monotonic();stdout=stderr=b"";child=None
        try:
            child=subprocess.Popen([str(tool)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE,cwd=out,env={"PATH":""})
            row.update(started=True,pid=child.pid)
            need(sha((Path("/proc")/str(child.pid)/"exe").read_bytes())==row["tool_sha256"],
                 "actual native compiler/linker executable")
            try:
                stdout,stderr=child.communicate(payload,timeout=120)
            except subprocess.TimeoutExpired:
                row["timed_out"]=True
                child.kill();stdout,stderr=child.communicate()
                raise
            row.update(exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True)
            need(child.returncode==0 and stderr==b"", "actual native tool success " + name)
            need(stdout[:6]==b"\x7fELF\x02\x01" and len(stdout)>64
                 and struct.unpack_from("<HH",stdout,16)==(2 if executable else 1,62),
                 "exact native x86-64 ELF type " + name)
            need(tool.read_bytes()==before_tool, "native tool bytes unchanged")
            product=directory/("executable" if executable else "object.o")
            product.write_bytes(stdout)
            if executable:product.chmod(0o500)
            return product,stdout
        finally:
            if child is not None and child.poll() is None:
                child.kill();stdout,stderr=child.communicate()
                row.update(exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True)
            for suffix,data in (("stdout",stdout),("stderr",stderr)):
                (directory/(suffix+".bin")).write_bytes(data)
                row[suffix+"_bytes"]=len(data);row[suffix+"_sha256"]=sha(data)
            row["elapsed_seconds"]=time.monotonic()-started;save()
    try:
        bind(Path(__file__).resolve())
        head=subprocess.run(["git","-C",str(up),"rev-parse","HEAD"],capture_output=True,timeout=30)
        (out/"upstream-head.stdout").write_bytes(head.stdout)
        (out/"upstream-head.stderr").write_bytes(head.stderr)
        need(head.returncode==0 and head.stderr==b"" and head.stdout.strip()==UPSTREAM.encode(),
             "fixed actual upstream checkout")
        official=json.loads(bind(up/"docs/HIA_SELFHOST_CORE_SUPPORT.json",CONTRACT))["source_identity"]["files"]
        for rel,pin in official.items():
            if rel.startswith(("hepta/","tools/")) and rel.endswith(".py"):
                bind(up/rel,pin)
        profile=json.loads(bind(support/"tools/stack_budget/profile.json",PROFILE))
        need(profile["upstream_commit"]==UPSTREAM, "same original stack tool profile")
        compiler=stack/"native/stack-module-compiler";tool_linker=stack/"native/stack-linker-linker"
        bind(compiler,COMPILER);bind(tool_linker,TOOL_LINKER)
        startup_path=support/"tools/stack_budget/startup.py"
        startup_raw=bind(startup_path,STARTUP)
        spec=importlib.util.spec_from_file_location("generator131_fixed_startup",startup_path)
        startup=importlib.util.module_from_spec(spec)
        exec(compile(startup_raw,str(startup_path),"exec",dont_inherit=True,optimize=0),startup.__dict__)
        sys.path.insert(0,str(up))
        from tools import generate_hia_native_filter as filter_generator
        from tools.generate_hia_selfhost import compact_authoring_cfg,total_scalar_functions
        from tools.generate_hia_elf_linker import LinkerBuilder
        from hepta.hia_agent_assembly import render_assembly,assemble_program
        def render(authoring):
            nodes=ast.parse(authoring).body
            need(all(isinstance(n,ast.FunctionDef) for n in nodes),"only complete authoring functions")
            names={n.name:"f"+str(i) for i,n in enumerate(nodes)}
            sigs={n.name:([x.annotation.id for x in n.args.args],n.returns.id) for n in nodes}
            total=total_scalar_functions(nodes);functions=[]
            for n in nodes:
                builder=LinkerBuilder(n,names,sigs,total);builder.statements(n.body)
                functions.append(dict(name=names[n.name],params=[builder.param(v) for v in builder.params],
                    returns=[builder.returns],effects=["read","write","trap"],entry="b0",blocks=builder.blocks))
            doc=compact_authoring_cfg(dict(schema="hepta.hia.program.v8",module="stack_budget_linker",functions=functions))
            raw=render_assembly(doc).encode()
            need(assemble_program(raw).as_dict()==doc,"whole original HIA authoring round trip")
            return raw
        base=stack/"sources/linker-linker"
        authoring=bind(base/"authoring.txt",BOOT_AUTHORING).decode()
        old_boot=bind(base/"source.hepta",BOOT_SOURCE)
        need(render(authoring)==old_boot,"entire original tool-linker source reconstructed")
        old_prefix,_,_,_=startup.filter_prefix(filter_generator,STACK_BYTES,WORK_BYTES,8<<20)
        need(old_prefix==bind(base/"startup-prefix.bin",profile["linkers"]["linker"]["startup_prefix_sha256"]),
             "entire old filter startup")
        prefix,hole,layout,prefix_authoring=startup.filter_prefix(filter_generator,STACK_BYTES,WORK_BYTES,INPUT_BYTES)
        header=["def headers(o:mutbuf, w:mutbuf) -> u64:"]
        for at in range(0,len(prefix),8):
            block=prefix[at:at+8];header.append(f"    write(o, {at}, {int.from_bytes(block,'little')}, {len(block)})")
        header += ["    put(o, 96, get(w, 64))","    put(o, 104, get(w, 64))",
                   f"    write(o, {hole}, get(w, 88) - {hole+4}, 4)","    return 0"]
        node=next(n for n in ast.parse(authoring).body if n.name=="headers")
        old_header=ast.get_source_segment(authoring,node);new_header="\n".join(header)
        need(authoring.count(old_header)==1,"one original whole bootstrap headers")
        changed=authoring.replace(old_header,new_header,1)
        need(changed.replace(new_header,old_header,1)==authoring,"whole bootstrap authoring inverse")
        before={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(authoring).body}
        after={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(changed).body}
        need(before.keys()==after.keys() and [n for n in before if before[n]!=after[n]]==["headers"],
             "only bootstrap emitted filter headers change")
        boot=exported(render(changed))
        src=out/"sources";src.mkdir()
        (src/"bootstrap-authoring.txt").write_text(changed)
        (src/"bootstrap.hepta").write_bytes(boot)
        (src/"bootstrap-prefix.bin").write_bytes(prefix)
        (src/"bootstrap-startup-authoring.txt").write_text(prefix_authoring)
        report["bootstrap_source_proof"]=dict(original_source_sha256=BOOT_SOURCE,
            original_authoring_sha256=BOOT_AUTHORING,changed_functions=["headers"],
            whole_authoring_inverse_exact=True,source_sha256=sha(boot),
            emitted_input_bytes=INPUT_BYTES,emitted_workspace_bytes=WORK_BYTES,
            emitted_stack_bytes=STACK_BYTES,filter_layout=layout)
        _,obj=native("compile-bootstrap",compiler,boot,False)
        bridge,_=native("link-bootstrap",tool_linker,link_request(obj),True)
        nd=out/"native";nd.mkdir();(nd/"stack-module-compiler").write_bytes(bind(compiler,COMPILER))
        (nd/"stack-module-compiler").chmod(0o500)
        for label,(source_pin,image_pin) in OLD.items():
            original_dir=stack/("sources/linker-"+label)
            old_source=bind(original_dir/"source.hepta",source_pin)
            old_authoring=bind(original_dir/"authoring.txt",profile["linkers"][label]["authoring_sha256"]).decode()
            need(render(old_authoring)==old_source,"complete original ABI linker authoring "+label)
            for filename,key in (("startup-prefix.bin","startup_prefix_sha256"),("startup-authoring.txt","startup_authoring_sha256")):
                bind(original_dir/filename,profile["linkers"][label][key])
            old_exe=bind(stack/("native/stack-linker-"+label),image_pin)
            need(profile["linkers"][label]["source_sha256"]==source_pin
                 and profile["linkers"][label]["executable_sha256"]==image_pin,
                 "fixed original source and executable profile")
            old_instruction=b'  v29:u64 = const() {"value":8388608}\n'
            new_instruction=b'  v29:u64 = const() {"value":33554432}\n'
            need(old_source.count(old_instruction)==1 and new_instruction not in old_source,
                 "one precise original input bound")
            wide=old_source.replace(old_instruction,new_instruction,1)
            need(wide.replace(new_instruction,old_instruction,1)==old_source,
                 "entire original ABI linker source inverse")
            need(len(re.findall(rb"^fn ",old_source,re.M))==44,"all44 original ABI linker functions")
            old_exported,new_exported=exported(old_source),exported(wide)
            (src/(label+"-original.hepta")).write_bytes(old_exported)
            (src/(label+"-input32.hepta")).write_bytes(new_exported)
            report["source_proofs"][label]=dict(original_source_sha256=source_pin,
                original_native_sha256=image_pin,derived_source_sha256=sha(wide),
                exported_original_source_sha256=sha(old_exported),exported_derived_source_sha256=sha(new_exported),
                complete_source_inverse_exact=True,whole_original_authoring_roundtrip_exact=True,
                changed_instruction="f0.v29 input length only",all_other_44_function_bytes_unchanged=True,
                output_application_startup_unchanged=True,ABI_signatures_and_refusal_rules_unchanged=True,
                old_input_bytes=8<<20,new_input_bytes=INPUT_BYTES,application_image_limit=IMAGE_BYTES)
            _,old_obj=native("compile-original-"+label,compiler,old_exported,False)
            _,reproduced=native("link-original-"+label,tool_linker,link_request(old_obj),True)
            need(reproduced==old_exe and sha(reproduced)==image_pin,
                 "new original-tool cold build reproduces whole fixed executable "+label)
            _,obj=native("compile-input32-"+label,compiler,new_exported,False)
            _,product=native("link-input32-"+label,bridge,link_request(obj),True)
            final=nd/("stack-linker-"+label);final.write_bytes(product);final.chmod(0o500)
            report["products"][label]=dict(path=str(final),bytes=len(product),sha256=sha(product),
                original_cold_reproduction_exact=True,source_sha256=sha(wide))
        loaded={}
        for module in tuple(sys.modules.values()):
            filename=getattr(module,"__file__",None)
            if filename:
                path=Path(filename).resolve()
                if path.is_relative_to(up):
                    rel=str(path.relative_to(up))
                    need(rel in official,"every actual imported authoring module in original contract")
                    bind(path,official[rel]);loaded[rel]=official[rel]
        for path,pin in list(inputs.items()):bind(Path(path),pin["sha256"])
        need(len(report["processes"])==10 and all(r["exit_code"]==0 and r["stdout_EOF"]
             and r["stderr_EOF"] and not r["timed_out"] and r["stderr_bytes"]==0 for r in report["processes"]),
             "ten completed native compiler/linker processes with complete streams")
        report.update(status="PASS_TWO_NATIVE_ABI_INPUT32_TOOL_BUILDS",all_inputs_unchanged=True,
            upstream_commit=UPSTREAM,loaded_authoring_modules=loaded,native_tool_processes=10)
    except BaseException:
        report["error"]=traceback.format_exc();save();raise
    save()
    print(json.dumps({k:report[k] for k in ("status","products","native_tool_processes","all_inputs_unchanged",
                                          "application_executed","ABI59_qualified")},sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
