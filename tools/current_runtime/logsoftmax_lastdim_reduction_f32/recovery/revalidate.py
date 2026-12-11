#!/usr/bin/env python3
"""Independently read complete recorded LogSoftmax artifacts; never run a compiler or oracle."""
import argparse, hashlib, json, os, re, stat, struct, sys
from pathlib import Path

PARENT = "4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf"
CANDIDATE = "5e83785215e51c75a44b20941acd4c4903513cca2bcbeaa2d61e5622df067ea2"
RUNNER_V1 = "103388e6eeeee0063f95de13db64959b70385fbc9e66dcce5c9e8118ed755a49"
RUNNER_V2 = "1e17a95657269433765721e1734d75b11a4a103a9632096fa1669357e47c3b17"
TORCH = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
ORIGINAL_WORKSPACE = "/home/qq/heptatorch-work/20261211-1706-logsoftmax"
COMPILER_HOME = "/home/qq/heptatorch-work/20261210-96be4b2d/integrated-view-saved1177/cold-v1/two-cold/native-1/toolchain"
SENTINEL = 0x3ea00000

def need(ok, why):
    if not ok:
        raise ValueError(why)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def signature(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode, s.st_nlink)

def read(path):
    p = Path(path)
    before = p.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular input: " + str(p))
    raw = p.read_bytes()
    need(signature(before) == signature(p.lstat()) and len(raw) == before.st_size,
         "unchanged complete input: " + str(p))
    return raw

def body_map(raw):
    entries = list(re.finditer(rb"(?ms)^fn ([A-Za-z_][A-Za-z_0-9]*)\(.*?^end\n", raw))
    need(entries and raw[:entries[0].start()] == b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n", "full source envelope")
    result = {}
    for i, m in enumerate(entries):
        name = m[1].decode("ascii")
        gap = raw[m.end():entries[i+1].start() if i+1 < len(entries) else len(raw)]
        need(name not in result and not gap.strip(b"\n"), "unique complete function")
        result[name] = m[0]
    need(len(entries) == len(re.findall(rb"(?m)^fn ", raw)), "complete function partition")
    return result

def calls(raw):
    return {x.decode("ascii") for x in re.findall(rb'"function":"([^"]+)"', raw)}

def fixture(values, mode):
    # An independent byte reconstruction of the fixed 3-by-N descriptor/storage layout.
    n = len(values)
    need(mode in (0, 1, 2) and 1 <= n <= 129, "fixture domain")
    base, slots, page, output_offset = 139264, 8, 8192, 4096
    data = base + 552 * slots + 144
    state = bytearray(data + output_offset + 12 * n + 64)
    def q(at, v):
        struct.pack_into("<Q", state, at, v)
    q(8, 3); q(4096, page); q(base+16, slots); q(base+24, 8192)
    matrix = [0x3fa00000] * n + values + [0x40200000] * n
    for node, offset in ((1, 0), (2, output_offset)):
        descriptor = page + node * 672
        token = (1 << 32) | (2 << 24) | node
        fields = {0:2, 8:3*n, 16:(1<<63)+offset, 32:0 if mode==1 else 1,
                  40:0 if node==1 else 21, 48:1 if node==2 and mode!=1 else 0,
                  96:3, 104:n, 128:n, 136:1, 176:1, 216:token, 304:1, 576:0}
        for field, value in fields.items():
            q(descriptor + field, value)
        slot = base + 128 + (slots + node - 1) * 64
        for field, value in {0:1, 8:1, 16:offset, 24:12*n, 40:1, 48:1, 56:0}.items():
            q(slot+field, value)
    for i, word in enumerate(matrix):
        struct.pack_into("<I", state, data+4*i, word)
    for i in range(3*n):
        struct.pack_into("<I", state, data+output_offset+4*i, SENTINEL)
    payload = struct.pack("<8I", mode, 1, 2, 1, 21, len(state), data+output_offset, 3*n) + state
    return bytes(state), b"HTOWNR01"+struct.pack("<Q",len(payload))+payload, matrix

def parse_responses(raw, cases):
    results = []
    at = 0
    is_nan = lambda word: (word & 0x7fffffff) > 0x7f800000
    for row in cases:
        n = row["length"]; count = 3*n
        need(at+16 <= len(raw) and raw[at:at+8] == b"HTOWNS01", "complete response header")
        size = struct.unpack_from("<Q", raw, at+8)[0]
        need(size == 32+4*count and at+16+size <= len(raw), "complete exact response length")
        payload = raw[at+16:at+16+size]; at += 16+size
        error, returned, actual_count, mode = struct.unpack_from("<4Q", payload)
        need((error,returned,actual_count,mode)==(0,1,count,row["mode"]), "real kernel success fields")
        values = list(struct.unpack_from("<"+"I"*count, payload, 32))
        expected = row["expected_words"]
        need(len(expected)==count and values[:n]==[SENTINEL]*n and values[2*n:]==[SENTINEL]*n, "untouched outer groups")
        differences = [i for i in range(count) if values[i] != expected[i]]
        non_nan = [i for i in differences if not (is_nan(values[i]) and is_nan(expected[i]))]
        results.append(dict(name=row["name"], kind=row["kind"], length=n, mode=mode,
                            actual_words=values, expected_words=expected,
                            differing_elements=differences, non_nan_differing_elements=non_nan,
                            bit_equal=not differences, outer_groups_unchanged=True,
                            fixture_error=error, kernel_return=returned))
    need(at == len(raw), "response EOF without unaccounted tail")
    return results

def review(layer, workspace):
    H, W = Path(layer), Path(workspace)
    checked = {}
    def get(root, role):
        p = root/role; raw = read(p)
        checked[("layer/" if root == H else "workspace/")+role] = dict(bytes=len(raw),sha256=sha(raw))
        return raw
    def jget(root, role):
        return json.loads(get(root, role))
    parent, candidate = get(W,"parent.hepta"), get(W,"candidate.hepta")
    need(sha(parent)==PARENT and sha(candidate)==CANDIDATE and get(W,"explicit-parent-input.hepta")==parent, "all full parent/candidate identities")
    old,new = body_map(parent),body_map(candidate)
    need(len(old)==len(new)==1235 and list(old)==list(new), "fixed complete function order")
    changed = {n for n in old if old[n] != new[n]}
    need(changed=={"softmax_group","softmax_forward_group"}, "only two entire production bodies changed")
    rebuilt = parent; recovered = candidate
    for name in ("softmax_group","softmax_forward_group"):
        before,after = get(H,"origin/"+name+".hepta"),get(H,name+".hepta")
        need(old[name]==before and new[name]==after and rebuilt.count(before)==1 and recovered.count(after)==1, "entire source replacement")
        rebuilt=rebuilt.replace(before,after,1); recovered=recovered.replace(after,before,1)
    need(rebuilt==candidate and recovered==parent, "full forward and inverse identity")
    need(calls(parent)-old.keys()==calls(candidate)-new.keys(), "unchanged external call domain")
    contract=jget(H,"source-contract.json")
    need(contract["parent_source_sha256"]==PARENT and contract["source_sha256"]==CANDIDATE and
         contract["functions"]==contract["parent_functions"]==1235 and contract["original_functions_unchanged"]==1233 and
         set(contract["changed_functions"])==changed and contract["added_functions"]==[] and
         contract["native_executed"] is False and contract["full_pytorch_rewrite_complete"] is False, "unchanged source-only contract scope")
    for name,pin in contract["source_files"].items():
        need(sha(get(H,name))==pin, "source contract file pin "+name)
    history=jget(H,"derivation.json")
    runner1=get(H,"evidence/executed-observe-native-v1.py")
    runner2=get(H,"observe_native.py")
    need(sha(runner1)==RUNNER_V1 and sha(runner2)==RUNNER_V2, "both complete executed runner versions")
    deriv=jget(H,"evidence/native-runner-derivation-v2.json")
    need(deriv["original_sha256"]==RUNNER_V1 and deriv["current_sha256"]==RUNNER_V2 and len(deriv["replacements"])==2, "exact CLI-only derivation")
    derived=runner1
    for before,after in deriv["replacements"]:
        before=before.encode();after=after.encode()
        need(derived.count(before)==1,"one exact launcher replacement")
        derived=derived.replace(before,after,1)
    need(derived==runner2,"complete unchanged predicates after CLI-only change")
    history_mapping=[]
    for role,pin in history["created_files"].items():
        actual=sha(get(H,role))
        preserved="evidence/executed-observe-native-v1.py" if role=="observe_native.py" else role
        need(sha(get(H,preserved))==pin, "historical stage bytes retained "+role)
        history_mapping.append(dict(path=role,historical_sha256=pin,current_sha256=actual,historical_bytes_at=preserved))
    driver=get(H,"native_driver.hepta")
    need(re.findall(rb"(?m)^fn (\w+)\(",driver)==[b"step",b"close"], "test transport only step and close")
    need(b'"function":"softmax_group"' in driver and b'"function":"softmax_forward_group"' in driver, "production callers actually selected")
    ref=jget(W,"reference-v1/report.json")
    reference_raw=get(W,"reference-v1/report.json")
    need(ref["status"]=="PREPARED_ACTUAL_PINNED_TORCH_LOGSOFTMAX_FIXTURES" and ref["torch_git_version"]==TORCH and ref["torch_cpu_capability"]=="AVX2"
         and ref["installed_members_checked_before_and_after"]==12567 and ref["installation_unchanged"] is True,
         "recorded official oracle custody scope")
    need(ref["fixture_source_sha256"]==sha(get(H,"fixture.py")) and ref["script_sha256"]==sha(get(H,"prepare_reference.py")), "actual reference generator identities")
    cases=ref["cases"]; frames=get(W,"reference-v1/requests.frames.bin")
    need(len(cases)==ref["case_count"]==345 and len({r["name"] for r in cases})==345 and ref["finite_regression_cases"]==45
         and len(frames)==ref["requests_bytes"]==51134976 and sha(frames)==ref["requests_sha256"], "whole reference population and frames")
    at=0
    for row in cases:
        n=row["length"]; words=row["input_words"]
        need(n==len(words) and row["group"]==1 and all(type(x) is int and 0<=x<=0xffffffff for x in words), "input word domain")
        state,frame,matrix=fixture(words,row["mode"])
        need(matrix==row["matrix_words"] and sha(state)==row["fixture_sha256"] and sha(frame)==row["request_frame_sha256"]
             and row["frame_offset"]==at and row["frame_bytes"]==len(frame) and frames[at:at+len(frame)]==frame,"whole fixture byte reconstruction")
        expected=[SENTINEL]*n+row["torch_logsoftmax_row_words"]+[SENTINEL]*n
        need(len(row["torch_logsoftmax_row_words"])==n and row["expected_words"]==expected, "entire official expected response")
        at+=len(frame)
    need(at==len(frames) and sum(r["kind"]=="finite_regression" for r in cases)==45, "whole input stream EOF")
    need(all(cases[i]["input_words"]==cases[i+1]["input_words"]==cases[i+2]["input_words"] and
             [cases[i+j]["mode"] for j in range(3)]==[0,1,2] for i in range(0,len(cases),3)), "all three routes per input")
    reports={}; results={}; artifacts={}; closures={}
    for version,runner_pin in (("native-v1",RUNNER_V1),("native-v2",RUNNER_V2)):
        summary=jget(W,version+"/report.json")
        need(summary["status"]=="OBSERVED_NATIVE_LOGSOFTMAX_FORWARD_CANDIDATE" and summary["script_sha256"]==runner_pin and
             summary["reference_report_sha256"]==sha(reference_raw) and summary["source_sha256"]==CANDIDATE and
             summary["parent_source_sha256"]==PARENT and summary["requests_sha256"]==sha(frames), "bound native observation summary")
        for scope in ("autograd_qualified","owner_protocol_qualified","full_pytorch_rewrite_complete","full_runtime_executed","source800_complete_inverse_rerun"):
            need(summary[scope] is False,"unqualified scope remains false")
        for label,source,definitions in (("parent",parent,old),("candidate",candidate,new)):
            prefix=version+"/"+label+"/"
            selected=calls(driver);todo=list(selected)
            while todo:
                name=todo.pop()
                need(name in definitions,"every production callee defined")
                added=calls(definitions[name])-selected;selected|=added;todo.extend(added)
            need(len(selected)==36 and {"softmax_group","softmax_forward_group","tget","dptr","soft_index","so_storage_live"}<=selected,"complete 36-function production closure")
            unit=b"hia-asm.v1 hepta.hia.program.v8 actual_forward_fixture\nexports(step,close)\n"+driver+b"".join(body for name,body in definitions.items() if name in selected)
            need(get(W,prefix+"kernels.hepta")==unit,"exact production closure without substitutions or stubs")
            obj=get(W,prefix+"kernels.o");image=get(W,prefix+"forward-kernels");output=get(W,prefix+"responses.frames.bin")
            need(obj[:4]==image[:4]==b"\x7fELF","complete native objects and executables")
            request=b"HIACGS01"+struct.pack("<3Q",1,4,0)+b"step"+struct.pack("<Q",len(obj))+obj
            need(get(W,prefix+"link.request.bin")==request,"complete linker request and object input")
            entry=jget(W,prefix+"report.json");actual=parse_responses(output,cases)
            need(entry["cases"]==actual and entry["source_sha256"]==sha(source) and entry["unit_source_sha256"]==sha(unit)
                 and entry["object_sha256"]==sha(obj) and entry["native_sha256"]==sha(image) and entry["native_bytes"]==len(image),
                 "all stored per-frame and native-byte claims independently recomputed")
            functions={name:sha(definitions[name]) for name in sorted(selected)}
            need(entry["production_functions"]==functions and entry["production_bodies_unchanged"] is True,"all 36 production body hashes")
            exact=sum(r["bit_equal"] for r in actual);finite=sum(r["bit_equal"] and r["kind"]=="finite_regression" for r in actual);non_nan=sum(bool(r["non_nan_differing_elements"]) for r in actual)
            need(entry["frame_count"]==len(cases) and entry["bit_exact_cases"]==exact and entry["finite_regression_exact_cases"]==finite
                 and entry["non_nan_different_cases"]==non_nan,"recomputed frame-level counts")
            expected_command_outputs=(obj,image,output)
            expected_executables=(COMPILER_HOME+"/stack-module-compiler",COMPILER_HOME+"/stack-linker-session",ORIGINAL_WORKSPACE+"/"+prefix+"forward-kernels")
            need(len(entry["commands"])==3,"three complete subprocess receipts")
            for index,stage in enumerate(("compile","link","execute")):
                command=jget(W,prefix+stage+".json");stdout=get(W,prefix+stage+".stdout");stderr=get(W,prefix+stage+".stderr")
                need(command==entry["commands"][index] and stdout==expected_command_outputs[index] and stderr==b"","all command artifacts identical")
                need(command["argv"]==[expected_executables[index]] and command["environment"]=={"PATH":""} and command["exit_code"]==0
                     and command["stdout_EOF"] is True and command["stderr_EOF"] is True and command["stdout_bytes"]==len(stdout)
                     and command["stderr_bytes"]==0 and command["stdout_sha256"]==sha(stdout) and command["stderr_sha256"]==sha(stderr),
                     "strict command exit/EOF/identity/byte receipts")
            results[(version,label)]=actual;reports[(version,label)]=entry
            artifacts[(version,label)]=(unit,obj,image,request,output)
            closures[label]=functions
        ca=results[(version,"candidate")];pa=results[(version,"parent")]
        need(summary["candidate_finite_regression_exact"]==45 and summary["parent_finite_regression_exact"]==12 and
             summary["candidate_total_exact"]==129 and summary["candidate_boundary_bit_different_cases"]==216 and
             summary["candidate_non_nan_different_cases"]==6 and summary["frames_per_image"]==345, "summary scope and observed counts")
    for label in ("parent","candidate"):
        need(artifacts[("native-v1",label)]==artifacts[("native-v2",label)] and results[("native-v1",label)]==results[("native-v2",label)],
             "both executions use identical full units/objects/ELFs/requests/responses")
    candidate_results=results[("native-v2","candidate")];parent_results=results[("native-v2","parent")]
    fixed=[c["name"] for c,p in zip(candidate_results,parent_results) if c["bit_equal"] and not p["bit_equal"]]
    regressions=[c["name"] for c,p in zip(candidate_results,parent_results) if p["bit_equal"] and not c["bit_equal"]]
    inherited_non_nan=[]
    nan_failures=[]
    for c,p in zip(candidate_results,parent_results):
        if c["non_nan_differing_elements"]:
            need(c["length"]==7 and c["name"].startswith(("positive-zero-7-","negative-zero-7-")) and c["actual_words"]==p["actual_words"],
                 "six inherited length-seven scalar-log observations")
            diffs=[dict(index=i,actual=f'{c["actual_words"][i]:08x}',expected=f'{c["expected_words"][i]:08x}',parent=f'{p["actual_words"][i]:08x}') for i in c["differing_elements"]]
            need(all(d["actual"]==d["parent"]=="bff91396" and d["expected"]=="bff91395" for d in diffs),"exact inherited one-ULP words")
            inherited_non_nan.append(dict(name=c["name"],differences=diffs))
        elif not c["bit_equal"]:
            nan_failures.append(c["name"])
    need(len(fixed)==33 and not regressions and len(inherited_non_nan)==6 and len(nan_failures)==210,"finite improvements with all unresolved cases retained")
    need(all(c["bit_equal"] for c in candidate_results if c["kind"]=="finite_regression"),"all 45 selected finite regressions bit exact")
    stages=jget(H,"evidence/authoritative-stages.json")
    for name,job in (("source_preparation","1a2651fa578-10ced-9151"),("reference","1a265203d26-10ced-9157"),("native_v1","1a26520dac5-10ced-915f"),("native_v2","1a2652b29fd-10ced-9224")):
        stage=stages["stages"][name];terminal=stage["terminal"];output=stage["complete_output"]
        need(terminal["job_id"]==job and terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["timed_out"] is False
             and terminal["cancelled"] is False and terminal["output_complete"] is True and terminal["output_durable"] is True
             and terminal["terminal_publication_confirmed"] is True and terminal["log_errors"]=={"stderr":None,"stdout":None}
             and terminal["log_truncated"]=={"stderr":False,"stdout":False},"complete authoritative terminal "+name)
        need(output["job_id"]==job and output["stdout"]["eof"] is True and output["stderr"]["eof"] is True
             and output["stderr"]["size"]==0 and output["stderr"]["text"]=="" and output["stderr"]["bytes_hex"]=="",
             "entire authoritative output "+name)
        for stream in ("stdout","stderr"):
            channel=output[stream];raw=bytes.fromhex(channel["bytes_hex"])
            need(channel["offset"]==0 and channel["next_offset"]==channel["size"]==len(raw) and raw.decode()==channel["text"]
                 and terminal["log_bytes"][stream]=={"seen":len(raw),"stored":len(raw)},"complete decoded stage stream")
    start_v2=stages["stages"]["native_v2"]["start"]["job"]
    need("--parent-source" in start_v2["args"] and ORIGINAL_WORKSPACE+"/explicit-parent-input.hepta" in start_v2["args"],"actual explicit-parent runner launch")
    images={label:dict(source_sha256=reports[("native-v2",label)]["source_sha256"],
                       elf_sha256=reports[("native-v2",label)]["native_sha256"],
                       elf_bytes=reports[("native-v2",label)]["native_bytes"],
                       object_sha256=reports[("native-v2",label)]["object_sha256"],
                       unit_sha256=reports[("native-v2",label)]["unit_source_sha256"]) for label in ("parent","candidate")}
    return dict(schema="heptatorch.logsoftmax-finite-recorded-artifact-review.v1",
                status="REVIEWED_EXISTING_LOGSOFTMAX_OBSERVATIONS_WITH_216_OPEN_CASES",
                parent_source_sha256=PARENT,source_sha256=CANDIDATE,functions=1235,unchanged_functions=1233,changed_functions=sorted(changed),
                complete_source_inverse=True,all_original_case_rows_verified=True,whole_request_frames_verified=True,requests_bytes=len(frames),
                requests_sha256=sha(frames),cases_per_image=345,native_images_read=4,
                all36_production_bodies_exact=True,full_native_v1_v2_units_objects_images_streams_identical=True,
                parent_total_exact=96,candidate_total_exact=129,parent_selected_finite_exact=12,candidate_selected_finite_exact=45,
                selected_finite_count=45,new_exact_cases=fixed,regressions=regressions,
                unresolved_inherited_scalar_log_cases=inherited_non_nan,unresolved_nan_bit_difference_cases=nan_failures,
                native_v1_runner_sha256=RUNNER_V1,native_v2_runner_sha256=RUNNER_V2,runner_cli_only_derivation_verified=True,
                historical_created_file_mapping=history_mapping,images=images,production_closures=closures,
                checks_against_recorded_oracle_only=True,torch_or_native_rerun=False,
                reference_custody_rerun=False,source800_inverse_rerun=False,owner_protocol_qualified=False,
                autograd_qualified=False,all_dtypes_layouts_qualified=False,full_runtime_executed=False,
                full_pytorch_rewrite_complete=False,checked_inputs=checked)

def main():
    if sys.flags.optimize:
        raise SystemExit("Refusing optimized Python: recorded runner contracts were evaluated with assertions enabled.")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--layer",required=True,type=Path);p.add_argument("--workspace",required=True,type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args();report=review(a.layer,a.workspace)
    raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
    if a.output:
        with a.output.open("xb") as f:
            f.write(raw)
    print(json.dumps({k:report[k] for k in ("status","source_sha256","cases_per_image","candidate_selected_finite_exact","parent_selected_finite_exact","candidate_total_exact","parent_total_exact","torch_or_native_rerun")},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
