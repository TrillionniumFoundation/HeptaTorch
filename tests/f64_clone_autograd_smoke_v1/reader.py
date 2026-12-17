"""Read every actual two-case Torch observation and its complete physical custody."""
import gzip
import json
from pathlib import Path
import binding
import cases
import model


def clean(value):
    binding.need(value is not None and set(value)=={"snapshot","identity","raw_version_before_snapshot","raw_version_after_snapshot"},
                 "all original observed Torch value fields")
    binding.need(value["raw_version_before_snapshot"]==value["raw_version_after_snapshot"]
                 ==value["snapshot"]["version"]==value["identity"]["version"],"unmodified actual Version observations")
    result={k:value[k] for k in ("snapshot","identity")};model.reference_value(result);return result


def read_reference(directory):
    directory=Path(directory).resolve();report=json.loads(binding.read(directory/"report.json"))
    process=json.loads(binding.read(directory/"process.json"));rows=cases.cases()
    lock=json.loads(binding.read(binding.HERE/"inputs-lock.json"))
    binding.need(report["schema"]=="heptatorch.f64-clone-smoke.reference.v1"
                 and report["status"]=="PASS_ACTUAL_PINNED_TORCH_REFERENCE"
                 and [report[k] for k in ("cases","calls","success_calls","error_calls")]==[2,8,8,0]
                 and report["cases_sha256"]==cases.digest(rows)==lock["cases_sha256"],"entire actual diagnostic population")
    binding.need(process["exit_code"]==0 and process["timed_out"] is False
                 and process["stdout_EOF"] is True and process["stderr_EOF"] is True
                 and process["stderr_bytes"]==0,"complete successful actual Torch process")
    for channel in ("stdout","stderr"):
        binding.need(binding.identity(directory/("process."+channel))==dict(
            bytes=process[channel+"_bytes"],sha256=process[channel+"_sha256"]),"whole actual oracle stream")
    expected_argv=[str(Path(process["argv"][0]).absolute()),"-I","-B",str(binding.HERE/"reference.py"),"--output",str(directory)]
    binding.need(process["argv"]==expected_argv and Path(process["argv"][0]).resolve()==Path(report["interpreter"])
                 and process["collector_sha256"]==binding.identity(binding.HERE/"collect_reference.py")["sha256"],
                 "exact recorded current oracle invocation")
    terminal=json.loads(binding.read(directory/"process.stdout").splitlines()[-1])
    binding.need(all(report[k]==v for k,v in terminal.items()),"complete actual terminal equals report")
    paths={str((binding.HERE/name).relative_to(binding.ROOT)) for name in ("cases.py","reference.py","collect_reference.py","inputs-lock.json")}
    paths.update(lock["inherited_sources"])
    binding.need(set(report["source_files"])==paths,"whole reference producer census")
    for relative,pin in report["source_files"].items():
        current=binding.read(binding.ROOT/relative,pin)
        binding.need(binding.read(directory/"producer"/relative)==current,"whole original/current oracle producer captured")
    identity=binding.load(binding.ROOT/"tests/rankn_float_unary_v1/reference_identity.py","f64_clone_smoke_original_oracle_pin")
    binding.need(report["torch_version"]==identity.TORCH_VERSION and report["torch_git"]==identity.TORCH_GIT
                 and report["cpu_capability"]=="AVX2" and report["threads"]==report["interop_threads"]==1,
                 "actual fixed CPU oracle and single-thread dispatch")
    before=report["loaded_members_before"]
    binding.need(before==report["loaded_members_after"] and set(before)==set(identity.MEMBERS),"every fixed loaded member before and after")
    for member,pin in before.items():
        binding.need((pin["bytes"],pin["sha256"])==identity.MEMBERS[member]
                     and identity.file_identity(pin["path"])==pin,"complete physically loaded fixed Torch member")
    maps=[binding.read(directory/("maps-"+when+".txt")) for when in ("before","after")]
    binding.need(all(all(pin["path"].encode() in raw for member,pin in before.items() if member.endswith(".so")) for raw in maps),
                 "actual complete maps contain both fixed native libraries")
    compressed=binding.read(directory/"observations.jsonl.gz",report["observations_sha256"])
    data=gzip.decompress(compressed);lines=data.splitlines(keepends=True)
    binding.need(len(lines)==2 and all(line.endswith(b"\n") for line in lines),"all gzip CRC/EOF and ordered complete observation rows")
    observed=[json.loads(line) for line in lines]
    for sample,row in zip(rows,observed):
        binding.need(row["id"]==sample["id"] and row["input_sha256"]==cases.digest(sample)
                     and row["calls"]==4 and row["actual_Torch_executed"] is True
                     and row["expected_gradient_values_or_versions_calculated_by_host"] is False,
                     "literal case identity and actual-only values")
        binding.need([event["action"] for event in row["results"]]==sample["actions"]
                     and all(event["status"]=="success" for event in row["results"]),"all original four events in exact order")
        for value in row["initial"].values():clean(value)
        for name in ("held_seeds_before","held_seeds_after","temporary_seeds"):
            for value in row[name]:clean(value)
        binding.need(row["held_seeds_before"]==row["held_seeds_after"],"every whole externally held seed unchanged")
        for event in row["results"]:
            for side in ("before","after"):
                binding.need(set(event[side])=={"leaf","target","leaf_gradient","target_gradient"},"whole actual tensor state")
                for value in event[side].values():
                    if value is not None:clean(value)
            binding.need(event["before"]["leaf"]==event["after"]["leaf"]==row["initial"]["leaf"]
                         and event["before"]["target"]==event["after"]["target"]==row["initial"]["target"],
                         "complete source and actual clone unchanged through each backward or clear")
        binding.need(row["results"][2]["after"]["leaf_gradient"] is None
                     and row["results"][2]["after"]["target_gradient"] is None,"actual clear removes both bindings")
    census={str(p.relative_to(directory)):binding.identity(p) for p in sorted(directory.rglob("*")) if p.is_file()}
    return rows,observed,dict(report=binding.identity(directory/"report.json"),process=process,
        whole_reference_files=census,actual_cases=2,actual_events=8,actual_backward_calls=6,
        actual_loaded_members=before,full_installation_or_wheel_custody_claimed=False)
