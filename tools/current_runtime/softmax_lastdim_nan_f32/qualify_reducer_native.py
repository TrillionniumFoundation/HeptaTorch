#!/usr/bin/env python3
"""Compile and execute the exact production reducer closure in a minimal HIA driver."""
import argparse, hashlib, importlib.util, json, os, re, struct, subprocess, sys, time, traceback
from pathlib import Path
if not __debug__:
    raise RuntimeError("qualification requires Python assertions; -O and -OO are refused")

def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def load(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),"exec"),module.__dict__)
    return module,raw
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workspace",required=True,type=Path)
    p.add_argument("--model-report",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
    B=a.workspace.resolve();R=B/"HeptaTorch";O=a.output.resolve();O.mkdir(parents=True,exist_ok=False)
    here=Path(__file__).resolve().parent
    report=dict(status="PREPARING",native_executed=False,whole_runtime_executed=False,
                full_pytorch_rewrite_complete=False,qualification_scope="exact production reducer dependency closure with a test-only transport driver")
    try:
        project,project_raw=load(here/"project.py","native_reduction_project")
        parent=project.read(B/"native-source-review-softmax-reduction-source-v1/aggregate.hepta",project.PARENT)
        candidate=project.construct(parent);assert project.recover_parent(candidate)==parent
        definitions=project.bodies(candidate)
        driver=(here/"reducer_driver.hepta").read_bytes()
        assert re.findall(rb"(?m)^fn (\w+)\(",driver)==[b"step",b"close"]
        calls=lambda raw:set(n.decode() for n in re.findall(rb'"function":"([^"]+)"',raw))
        selected=calls(driver);pending=set(selected)
        while pending:
            name=pending.pop()
            assert name in definitions,name
            added=calls(definitions[name])-selected
            pending|=added;selected|=added
        assert "step" not in selected
        unit=b"hia-asm.v1 hepta.hia.program.v8 softmax_reduction_qualification\nexports(step,close)\n"+driver
        unit+=b"".join(body for name,body in definitions.items() if name in selected)
        assert calls(unit)<=selected|{"step"}
        (O/"reduction.hepta").write_bytes(unit)
        build,build_raw=load(R/"tools/current_runtime/build.py","native_reduction_source_parser")
        build.parse_source(unit,unit=True)
        model_raw=a.model_report.read_bytes();model=json.loads(model_raw)
        assert model["source_sha256"]==sha(candidate) and model["actual_HIA_reducer_model_executed"]
        cases=[dict(name=r["name"],input_words=r["input_words"],expected_HIA_word=r["hia_word"],official_reference_word=r["reference_word"]) for r in model["cases"]]
        assert len(cases)==757 and model["bit_exact_cases"]==len(cases)
        toolhome=B/"integrated-view-saved1177/cold-v1/two-cold/native-1/toolchain"
        tools={"compiler":(toolhome/"stack-module-compiler","b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
               "linker":(toolhome/"stack-linker-session","761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")}
        snapshots={name:project.read(path,pin) for name,(path,pin) in tools.items()}
        commands=[]
        def execute(executable,payload,label,timeout):
            started=time.monotonic()
            completed=subprocess.run([str(executable)],input=payload,capture_output=True,env={"PATH":""},cwd=O,timeout=timeout)
            (O/(label+".stdout")).write_bytes(completed.stdout);(O/(label+".stderr")).write_bytes(completed.stderr)
            receipt=dict(label=label,argv=[str(executable)],environment={"PATH":""},returncode=completed.returncode,
                         stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(completed.stdout),stderr_bytes=len(completed.stderr),
                         stdout_sha256=sha(completed.stdout),stderr_sha256=sha(completed.stderr),elapsed_seconds=time.monotonic()-started)
            commands.append(receipt);dump(O/(label+".json"),receipt)
            assert completed.returncode==0 and not completed.stderr,receipt
            return completed.stdout
        integration_calls=set().union(*(calls(definitions[n]) for n in project.CHANGED))-set(project.CHANGED)
        imports=[]
        for name in sorted(integration_calls):
            header=definitions[name].splitlines()[0]
            declaration=re.sub(rb" entry\(\w+\)$",b" external()",header)
            assert declaration!=header
            imports.append(declaration+b"\n")
        integration=b"hia-asm.v1 hepta.hia.program.v8 softmax_forward_reduction_qualification\nexports("+",".join(project.CHANGED).encode()+b")\n"
        integration+=b"".join(imports)+b"".join(definitions[n] for n in project.CHANGED)
        build.parse_source(integration,unit=True)
        (O/"forward-integration.hepta").write_bytes(integration)
        integration_obj=execute(tools["compiler"][0],integration,"compile-integration",120)
        assert integration_obj[:4]==b"\x7fELF"
        (O/"forward-integration.o").write_bytes(integration_obj)
        obj=execute(tools["compiler"][0],unit,"compile",120)
        assert obj[:4]==b"\x7fELF";(O/"reduction.o").write_bytes(obj)
        request=b"HIACGS01"+struct.pack("<3Q",1,4,0)+b"step"+struct.pack("<Q",len(obj))+obj
        (O/"link.request.bin").write_bytes(request)
        image=execute(tools["linker"][0],request,"link",120)
        assert image[:4]==b"\x7fELF" and struct.unpack_from("<H",image,16)[0]==2
        executable=O/"reduction";executable.write_bytes(image);executable.chmod(0o500)
        payloads=[struct.pack("<I",len(row["input_words"]))+b"".join(struct.pack("<I",w) for w in row["input_words"]) for row in cases]
        frames=b"".join(b"HTOWNR01"+struct.pack("<Q",len(payload))+payload for payload in payloads)
        (O/"requests.frames.bin").write_bytes(frames)
        output=execute(executable,frames,"execute",120);(O/"responses.frames.bin").write_bytes(output)
        at=0;results=[]
        for row in cases:
            assert output[at:at+8]==b"HTOWNS01",(row["name"],at,output[at:at+24].hex())
            assert at+16<=len(output)
            length=struct.unpack_from("<Q",output,at+8)[0]
            assert length==32 and at+16+length<=len(output),(row["name"],length)
            word=struct.unpack_from("<I",output,at+16)[0]
            assert output[at+20:at+48]==bytes(28),"deterministic complete reply padding"
            at+=48
            assert word==row["expected_HIA_word"]==row["official_reference_word"],(row["name"],word,row["expected_HIA_word"],row["official_reference_word"])
            results.append(dict(name=row["name"],native_word=word,model_word=row["expected_HIA_word"],
                                official_reference_word=row["official_reference_word"],native_model_bit_equal=True,
                                official_bit_equal=word==row["official_reference_word"]))
        assert at==len(output)
        for name,(path,pin) in tools.items():assert project.read(path,pin)==snapshots[name]
        assert project.construct(parent)==candidate and a.model_report.read_bytes()==model_raw
        report.update(status="PASS_SPECIALIZED_NATIVE_REDUCER_INSTRUCTION_REFERENCE",native_executed=True,source_sha256=sha(candidate),
            parent_source_sha256=sha(parent),functions=1241,
            unit_source_sha256=sha(unit),driver_sha256=sha(driver),
            exact_production_functions={name:sha(definitions[name]) for name in sorted(selected)},
            production_functions_changed_in_harness=False,
            changed_production_functions_compiled={name:sha(definitions[name]) for name in project.CHANGED},
            integration_source_sha256=sha(integration),integration_object_sha256=sha(integration_obj),
            compiler_sha256=tools["compiler"][1],linker_sha256=tools["linker"][1],
            object_sha256=sha(obj),native_sha256=sha(image),native_bytes=len(image),
            model_report_sha256=sha(model_raw),cases=results,native_model_bit_exact_cases=len(results),
            official_bit_exact_cases=sum(row["official_bit_equal"] for row in results),
            instruction_reference_bit_differences=len(results)-sum(row["official_bit_equal"] for row in results),
            complete_transport_and_both_streams=True,all_bound_inputs_unchanged=True,commands=commands,
            source_only_full_aggregate_inverse=True,full_aggregate_cold_build=False,full_aggregate_native_execution=False)
        dump(O/"report.json",report)
        print(json.dumps({k:report[k] for k in ("status","native_sha256","native_bytes","native_model_bit_exact_cases","official_bit_exact_cases","instruction_reference_bit_differences")},sort_keys=True),flush=True)
    except BaseException as error:
        report.update(status="FAILED",failure_type=type(error).__name__,failure=str(error),traceback=traceback.format_exc())
        dump(O/"failure.json",report);raise
if __name__=="__main__":main()
