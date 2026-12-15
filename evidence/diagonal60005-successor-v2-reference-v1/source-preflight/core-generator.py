#!/usr/bin/env python3
"""Derive direct diagonal reference sources from the complete frozen slice template."""
import argparse, ast, difflib, hashlib, importlib.util, json, os
from pathlib import Path

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def encoded(value): return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
def replace(text, before, after, count=1):
    assert text.count(before)==count,(before,text.count(before),count)
    return text.replace(before,after)
def function(text,name):
    node=next(n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name)
    return "".join(text.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--parent",type=Path,required=True);p.add_argument("--evidence",type=Path,required=True)
    p.add_argument("--inputs",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();parent=a.parent.resolve(strict=True);evidence=a.evidence.resolve(strict=True);inputs=a.inputs.resolve(strict=True)
    old="tests/rankn_slice_backward60004_corrected2364_reference_v1"
    new="tests/rankn_diagonal_backward60005_successor_v2_reference_v1"
    parent_manifest=json.loads((inputs/"parent-manifest.json").read_bytes())
    manifest={**parent_manifest["parent_files"],**parent_manifest["dependency_files"]}
    assert len(manifest)==40
    originals={k:(parent/k).read_bytes() for k in manifest}
    assert all(identity(raw)==manifest[k] for k,raw in originals.items())
    out=a.output.absolute();assert out.parent.resolve(strict=True)==out.parent and not out.exists()
    out.mkdir(mode=0o700);repo=out/"repository";repo.mkdir()
    changes={};files={}
    def put(rel,raw,before=None,parent_path=None):
        if isinstance(raw,str):raw=raw.encode()
        assert rel not in files;path=repo/rel;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as f: os.fchmod(f.fileno(),0o644);f.write(raw);f.flush();os.fsync(f.fileno())
        assert path.read_bytes()==raw
        files[rel]=identity(raw)
        if before is not None:
            if isinstance(before,bytes):before=before.decode()
            after=raw.decode();delta=list(difflib.ndiff(before.splitlines(keepends=True),after.splitlines(keepends=True)))
            assert "".join(difflib.restore(delta,1))==before and "".join(difflib.restore(delta,2))==after
            changes[rel]=dict(parent_path=parent_path,before=identity(before.encode()),after=identity(raw),
                              before_text=before,after_text=after,whole_ndiff=delta)
    def namespace(text):
        for x,y in [
            ("rankn_slice_backward60004_corrected2364_reference_v1","rankn_diagonal_backward60005_successor_v2_reference_v1"),
            ("slice_backward60004_corrected2364_reference_v1","diagonal_backward60005_successor_v2_reference_v1"),
            ("slice264-execution-v1","finite-native-v2"),("slice264-pure-v1","finite-pure-v2"),
            ("corrected2364","successor2379"),("CORRECTED2364","DIAGONAL2379"),
            ("slice-backward60004","diagonal-backward60005"),("slice60004","diagonal60005"),
            ("slice_backward","diagonal_backward"),("slice-backward","diagonal-backward"),
            ("SLICE_BACKWARD","DIAGONAL_BACKWARD"),("whole2364","whole2379"),("combined2364","successor2379")]:
            text=text.replace(x,y)
        return text
    # The complete source population of the parent is verified; these fourteen are unchanged.
    shared={k:raw for k,raw in originals.items() if not k.startswith(old+"/")
            and not k.startswith("tools/ci/slice_backward60004_corrected2364_reference_v1/")
            and not k.startswith(".github/") and "runtime_corrected2364_recovery_v955" not in k
            and "corrected2364-recovery" not in k and not k.startswith("tools/ci/corrected2364_archive_recovery_v1/")}
    parent_lock=json.loads(originals[old+"/reference-source-lock.json"])
    for rel in parent_lock["repository"]:
        put(rel,originals[rel])
    for rel,raw in shared.items():
        if rel not in files and not rel.startswith("evidence/"):
            put(rel,raw)
    for name in ("support.py","numeric.py"):
        put(new+"/"+name,originals[old+"/"+name],originals[old+"/"+name],old+"/"+name)
    cases=(evidence/"native-entry-original/qualification/cases.py").read_bytes()
    assert identity(cases)["git_blob_sha1"]=="c3cde5976809efbf6f838b4e5d7bfb536af6e5db"
    put(new+"/cases.py",cases,originals[old+"/cases.py"],old+"/cases.py")
    arguments=(inputs/"public_arguments.py").read_bytes()
    assert identity(arguments)["git_blob_sha1"]=="d7d4222c8a0b1fec2c154689dd20eadfa68f06bf"
    put(new+"/public_arguments.py",arguments,originals[old+"/public_arguments.py"],old+"/public_arguments.py")
    for name in ("reference.py","reference_case.py","prepare_reference.py","collect_reference.py","admit_native.py"):
        before=originals[old+"/"+name].decode();text=namespace(before)
        if name=="reference_case.py":
            text=replace(text,'sample["dim"], sample["start"], sample["end"], sample["step"]','sample["offset"], sample["dim1"], sample["dim2"]')
            text=replace(text,'args["dim"], args["start"], args["end"], args["step"]','args["offset"], args["dim1"], args["dim2"]')
        if name=="reference.py":assert function(before,"snapshot")==function(text,"snapshot")
        put(new+"/"+name,text,before,old+"/"+name)
    before=originals[old+"/compare_reference.py"].decode();text=namespace(before)
    text=replace(text,"differences, domain_observations, step_domain_observations = [], [], []","differences, domain_observations = [], []")
    oldblock="""            original = None
            if wanted['relation'] == public.STEP_DOMAIN:
                s.need(wanted['native_status'] is None and 'refuse-' + wanted['name'] not in native_frames[index],
                       'the step-stride boundary has no retained native frame or invented native status')
            else:
                original = native_frames[index]['refuse-' + wanted['name']]
                s.need(original['observed_status'] == original['expected_status'] == wanted['native_status']
                       and original['complete_owner_unchanged'] is True,
                       'same original public refusal frame and unchanged whole native Owner')
"""
    newblock="""            original = native_frames[index]['refuse-' + wanted['name']]
            s.need(original['observed_status'] == original['expected_status'] == wanted['native_status']
                   and original['complete_owner_unchanged'] is True,
                   'same original public refusal frame and unchanged whole native Owner')
"""
    text=replace(text,oldblock,newblock)
    text=replace(text,"""            if wanted['relation'] == public.STEP_DOMAIN:
                step_domain_observations.append(dict(index=index, native_status=None,
                    native_frame_present=False, public_observation=observed, equivalence_claimed=False))
                continue
""","")
    text=replace(text,"""                and len(domain_observations) == coverage['rank65_domain_observations']
                and len(step_domain_observations) == coverage['step_stride_domain_observations'])""",
                 """                and len(domain_observations) == coverage['rank65_domain_observations'])""")
    text=replace(text,"""                                shared_errors=shared_errors, rank65=len(domain_observations),
                                step_stride=len(step_domain_observations)))""",
                 """                                shared_errors=shared_errors, rank65=len(domain_observations)))""")
    text=replace(text,"        step_stride_outside_native_domain=step_domain_observations,\n","")
    assert "STEP_DOMAIN" not in text and "step_domain" not in text
    put(new+"/compare_reference.py",text,before,old+"/compare_reference.py")
    manifests={}
    for stage,name in (("cold","cold-complete-manifest.original.json"),("finite-native-v2","native-complete-manifest.original.json"),
                       ("finite-pure-v2","pure-complete-manifest.original.json")):
        raw=(evidence/name).read_bytes();manifests[stage]=json.loads(raw)
        put(new+"/evidence/"+stage+".complete-manifest.json",raw)
    authority=(inputs/"cold-authority.original.json").read_bytes()
    assert identity(authority)["git_blob_sha1"]=="5d3cef1577fa937102e064e13677e0d28105035c"
    put(new+"/evidence/cold-authority.original.json",authority)
    before=originals[old+"/native_admission.py"].decode();text=namespace(before)
    source=dict(bytes=7403374,sha256="1200a71398286aad743ab10b0c73f5d845669a1ccb7f92c9c317c5d06ac3d62f",git_blob_sha1="23b79aa21208882ad4c31f6707b385f0969a31a4")
    native=dict(bytes=9023488,sha256="5358740accc60463131bb624da41ea75785551cf2e3547aa47bb452585586e81",git_blob_sha1="fecc80b92a4bb0de7692f5a4d581def3084397b9")
    text=replace(text,"frames=4824, owners=7536","frames=4788, owners=7464")
    start=text.index("SOURCE = ");end=text.index("\n\ndef admit",start)
    stages={stage:(m["files"],m["bytes"],files[new+"/evidence/"+stage+".complete-manifest.json"]) for stage,m in manifests.items()}
    header="SOURCE = "+repr(source)+"\nNATIVE = "+repr(native)+"\nSTAGES = "+repr(stages)+"\n"
    cold_h_request=json.loads(authority)["request"]
    h_source="""
def verify_original_cold_h(raw, support, cold):
    document = json.loads(raw)
    def sdk(value):
        support.need(value.get("isError") is not True, "successful original MCP response")
        return json.loads(value["content"][0]["text"])
    request = document["request"]
    support.need(request == ORIGINAL_COLD_REQUEST, "entire original exact cold request")
    first = sdk(document["first"])
    job = first["job"]
    support.need(first["reused"] is False and job["id"] == "1a27b3b3fd5-10ced-1e60c"
                 and job["args"] == request["args"] and job["executable"] == request["executable"]
                 and job["cwd"] == request["cwd"] and job["idempotency_key"] == request["idempotency_key"]
                 and job["launch_state"] == "launched" and job["launch_error"] is None,
                 "one original launched cold identity")
    terminal = sdk(document["statuses"][-1])
    support.need(terminal["job_id"] == job["id"] and terminal["state"] == "succeeded"
                 and terminal["exit_code"] == 0 and terminal["output_complete"] is True
                 and terminal["output_durable"] is True and terminal["terminal_publication_confirmed"] is True
                 and not terminal["timed_out"] and not terminal["cancelled"],
                 "original cold terminal and durable output")
    streams = {"stdout":bytearray(),"stderr":bytearray()}
    eof = {}
    for response in document["reads"]:
        page = sdk(response)
        support.need(page["job_id"] == job["id"], "original stream identity")
        for name in streams:
            item = page[name];body=bytes.fromhex(item["bytes_hex"])
            support.need(item["offset"] == len(streams[name])
                         and item["next_offset"] == item["offset"]+len(body)
                         and item["text"].encode()==body, "complete raw original stream bytes and offsets")
            streams[name].extend(body);eof[name]=item["eof"]
    support.need(len(streams["stdout"])==966 and not streams["stderr"] and all(eof.values()),
                 "entire original cold stdout966/stderr0 and final dual EOF")
    for name,body in streams.items():
        support.need(terminal["log_bytes"][name]["stored"] == terminal["log_bytes"][name]["seen"] == len(body)
                     and terminal["log_synced"][name] is True and terminal["log_truncated"][name] is False
                     and terminal["log_errors"][name] is None, "original complete untruncated logs")
    projection={key:cold[key] for key in ("status","source","source_units","native","tool_processes","complete_artifacts","runtime_qualified")}
    support.need(json.loads(bytes(streams["stdout"]).splitlines()[-1])==projection,
                 "literal complete cold final stdout projection")
    return {"job_id":job["id"],"request":request,"terminal":terminal,
            "stdout_bytes":966,"stderr_bytes":0,"both_EOF":True}
"""
    text=text[:start]+header+"ORIGINAL_COLD_REQUEST = "+repr(cold_h_request)+"\n"+h_source+text[end:]
    replacements=[
        ('process("cold", "cold-process-v1")','process("cold", "own-cold-v2/processes/partition")\n    process("cold", "own-cold-v2/processes/native")'),
        ("cold/own-cold-v1/","cold/own-cold-v2/"),
        ('"PASS_OWN_DIAGONAL2379_COLD_ONLY"','"PASS_OWN_DIAGONAL60005_COLD_ONLY"'),
        ('cold["source_functions"] == 2364 and cold["source_units"] == 42','cold["source_functions"] == 2379 and cold["source_units"] == 43'),
        ('cold["tool_processes"] == 43 and cold["complete_artifacts"] == 132','cold["tool_processes"] == 44 and cold["complete_artifacts"] == 135'),
        ('build["functions"] == 2364 and build["blocks"] == 25149 and build["instructions"] == 102339','build["functions"] == 2379 and build["blocks"] == 25247 and build["instructions"] == 102837'),
        ('build["units_planned"] == len(build["units"]) == 42','build["units_planned"] == len(build["units"]) == 43'),
        ('len(build["processes"]) == 43','len(build["processes"]) == 44'),
        ('"retained successful original 42 fresh objects and one link"','"retained successful original 43 fresh objects and one link"'),
        ('"same completed own42 cold, complete HIA source and actual ELF"','"same completed own43 cold, complete HIA source and actual ELF"'),
        ("f0e11065fb907384685582a05c20934a55ddf7e4eeb71002a6ccd220ac8a3896","164013bc9ca543bfe4514733ab693c42968ab415537fb23966ae9266df652c19"),
        ('pure["output_files"] == 3678','pure["output_files"] == 3385'),
        ("c75b17ab970326b7fabb8ad52abc1c0ca8ca3ab1e0c73908327e2b1f08f5191c","730982400d5e95a1b8dfd2f66d7ab9d27c263b67502428d73a93b0527191d029"),
        ('nr["build"]["objects"] == 42 and nr["build"]["functions"] == 2364','nr["build"]["objects"] == 43 and nr["build"]["functions"] == 2379'),
        ('"finite native results retain their same own42 original build binding"','"finite native results retain their same own43 original build binding"'),
        ('(4824, 2112, 35904)','(4788, 2112, 35904)'),
    ]
    for x,y in replacements:
        text=replace(text,x,y,count=text.count(x) if x=="cold/own-cold-v1/" else 1)
    marker='    for name, expected in cold["actual_artifact_binding"]["artifacts"].items():\n'
    extra="""    support.need(len(cold["actual_artifact_binding"]["artifacts"]) == 135,
                 "exact complete135 original cold population")
    original_cold_h = verify_original_cold_h(
        inp.read(HERE/"evidence/cold-authority.original.json"), support, cold)
    source_report_name = "cold/own-cold-v2/complete-inputs/source-execution-v2/report.json"
    source_report = document(source_report_name)
    support.need(pin(source_report_name) == cold["actual_SOURCE"]
                 and cold["actual_SOURCE"]["sha256"] == "e3da162eb13c6d4617480444e11b1ab9a9d758384b32cc5373112fc3a8f792a0",
                 "entire actual original SOURCE report identity")
"""
    text=replace(text,marker,extra+marker)
    text=replace(text,'        original_cold_report=pin("cold/own-cold-v2/report.json"),',
                 '        original_cold_report=pin("cold/own-cold-v2/report.json"), original_cold_H=original_cold_h,')
    put(new+"/native_admission.py",text,before,old+"/native_admission.py")
    cases_m=module(repo/new/"cases.py","diagonal_cases_frozen")
    public_m=module(repo/new/"public_arguments.py","diagonal_public_arguments")
    samples=cases_m.cases();coverage=public_m.coverage(samples)
    assert len(samples)==132 and cases_m.digest(samples)=="730982400d5e95a1b8dfd2f66d7ab9d27c263b67502428d73a93b0527191d029"
    assert coverage["public_argument_observations"]==2148 and coverage["shared_error_observations"]==1884 and coverage["rank65_domain_observations"]==264
    for sample in samples:
        actual=public_m.recipes(sample);expected=cases_m.refusals(sample)
        assert len(actual)==len(expected)
        for observed,wanted in zip(actual,expected):
            assert observed["name"]==wanted["name"] and observed["native_status"]==wanted["status"]
            assert observed["arguments"]=={key:wanted[key] for key in ("input_sizes","offset","dim1","dim2")}
    local={rel[len(new)+1:]:pin for rel,pin in files.items() if rel.startswith(new+"/")}
    lock=dict(schema="heptatorch.diagonal-backward60005.reference-sources.v1",package_path=new,
              local=local,repository=parent_lock["repository"],operator=public_m.OPERATOR_SCHEMA,
              exact_population_sha256=cases_m.digest(samples),actual_own_source=source,
              actual_native_cases=dict(bytes=1514242,sha256="d2f31116b08cb3a285a1f7ae13120784f17e7dde43a49baec57495fc1bf3e905",git_blob_sha1="65ffd00da7464f9bdcb9c6a0caa2df8b9deda712"),
              native_execution=dict(source=source,native=native,recipes=132,lifecycles=264,frames=4788,owners=7464,snapshots=2112,fields=35904),
              scope="Finite legitimate CPU/noAD direct diagonal backward; no full automatic AD qualification.",
              parent_template_master="184d902bb37093a1597a38a0b0864203ced4e287",
              actual_Torch_reference=None,actual_strict_comparison=None)
    put(new+"/reference-source-lock.json",encoded(lock),originals[old+"/reference-source-lock.json"],old+"/reference-source-lock.json")
    compiled=[]
    for rel in files:
        if rel.endswith(".py"):
            ast.parse((repo/rel).read_bytes(),filename=rel);compiled.append(rel)
    inverse=dict(schema="heptatorch.diagonal60005.reference-core-whole-inverses.v1",modules=changes,
                 parent_files=manifest,retained_native_source_lock="164013bc9ca543bfe4514733ab693c42968ab415537fb23966ae9266df652c19")
    (out/"core-whole-inverses.json").write_bytes(encoded(inverse))
    result=dict(schema="heptatorch.diagonal60005.reference-core-source-check.v1",status="PASS_SOURCE_ONLY",
                files=files,files_count=len(files),AST=compiled,parent_verified_files=len(originals),
                reference_staged_files=len(local)+len(parent_lock["repository"])+1,
                exact_plan=cases_m.digest(samples),coverage=coverage,
                original_snapshot_function_unchanged=True,native_executed=False,Torch_executed=False,
                actual_reference=None,actual_comparison=None)
    (out/"core-source-result.json").write_bytes(encoded(result))
    print(json.dumps({k:result[k] for k in ("status","files_count","parent_verified_files","reference_staged_files","coverage")},sort_keys=True))
if __name__=="__main__":main()
