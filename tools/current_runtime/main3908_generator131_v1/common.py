"""Complete byte custody and explicit input binding for Generator131 on main3908."""
import hashlib
import json
import os
import re
from pathlib import Path, PurePosixPath
import stat
import sys
import types

NS = "tools/current_runtime/main3908_generator131_v1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
HERE = Path(__file__).resolve().parent


def need(ok, why):
    if not ok:
        raise ValueError("main3908 Generator131: " + why)


def identity(raw):
    need(type(raw) is bytes, "complete bytes required")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def unique(rows):
    result = {}
    for name, value in rows:
        need(name not in result, "duplicate JSON member " + name)
        result[name] = value
    return result


def decode(raw):
    need(type(raw) is bytes, "JSON original bytes")
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(
                          ValueError("non-finite JSON constant: " + value)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def path(root, name):
    need(type(name) is str and name and "\\" not in name, "POSIX relative path")
    relative = PurePosixPath(name)
    need(not relative.is_absolute() and str(relative) == name
         and all(part not in ("", ".", "..") for part in relative.parts),
         "normalized relative path " + name)
    current = Path(root)
    for part in relative.parts:
        current = current / part
        need(not current.is_symlink(), "no symlink component " + name)
    return current


def regular(filename, expected=None):
    filename = Path(filename)
    need(filename.is_absolute() and filename.resolve(strict=True) == filename,
         "canonical physical file " + str(filename))
    before = filename.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular input")
    with filename.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    observed = [tuple(str(getattr(row, field)) for field in FIELDS)
                for row in (before, opened, closed, filename.lstat())]
    need(all(row == observed[0] for row in observed) and len(raw) == before.st_size,
         "complete file physically unchanged " + str(filename))
    if expected is not None:
        if type(expected) is str:
            need(identity(raw)["sha256"] == expected, "whole SHA " + str(filename))
        else:
            need(identity(raw) == {key: expected[key] for key in ("bytes", "sha256")},
                 "whole byte identity " + str(filename))
            if "blob_sha" in expected:
                need(git_blob(raw) == expected["blob_sha"], "whole Git identity " + str(filename))
    return raw, {"identity": identity(raw), "mode": stat.S_IMODE(before.st_mode),
                 "physical": dict(zip(FIELDS, observed[0]))}


class Inputs:
    def __init__(self, outer=None):
        self.rows, self.outer = {}, outer

    def bind(self, filename, expected=None):
        filename = Path(filename).absolute()
        raw, row = regular(filename, expected)
        name = str(filename)
        need(self.rows.setdefault(name, row) == row, "previous input physically changed " + name)
        if self.outer is not None:
            digest = identity(raw)["sha256"]
            need(self.outer(filename, digest) == raw, "caller received the same complete bytes")
        return raw

    def recheck(self):
        results = {}
        for filename, row in tuple(self.rows.items()):
            raw, current = regular(Path(filename), row["identity"])
            need(current == row, "entire input physical identity unchanged " + filename)
            if self.outer is not None:
                need(self.outer(Path(filename), row["identity"]["sha256"]) == raw,
                     "caller input unchanged")
            results[filename] = True
        return results


def write_bytes(filename, raw, mode=0o600):
    need(type(raw) is bytes and mode in (0o600, 0o644, 0o700, 0o755), "whole output bytes/mode")
    filename = Path(filename)
    need(filename.is_absolute() and filename.resolve() == filename, "canonical fresh output path")
    filename.parent.mkdir(parents=True, exist_ok=True)
    with filename.open("xb") as stream:
        stream.write(raw)
    filename.chmod(mode)
    received, fact = regular(filename)
    need(received == raw and fact["mode"] == mode, "whole new output readback")
    return fact


def write(filename, value):
    raw = encode(value)
    write_bytes(filename, raw)
    return identity(raw)


def replace_json(filename, value):
    """Replace only this program's existing incremental report with complete bytes."""
    filename = Path(filename)
    raw = encode(value)
    with filename.open("wb") as stream:
        stream.write(raw)
    received, unused = regular(filename)
    need(received == raw, "whole incremental report readback")
    return identity(raw)


def module(filename, raw, name):
    need(type(raw) is bytes and Path(filename).suffix == ".py", "complete pinned Python source")
    result = types.ModuleType(name)
    result.__file__ = str(filename)
    exec(compile(raw, str(filename), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def contract(repository, inputs):
    raw = inputs.bind(HERE / "contract.json")
    value = decode(raw)
    need(value["schema"] == "heptatorch.main3908.generator131.fixed-native-contract.v1"
         and value["namespace"] == NS and value["canonical800_unchanged"] is True,
         "fixed independent candidate contract")
    for relative, pin in value["package_inputs"].items():
        inputs.bind(path(HERE, relative), pin)
    for relative, pin in value["repository_inputs"].items():
        inputs.bind(path(repository, relative), pin)
    return value


def fixed_module(repository, row, inputs, name):
    filename = path(repository, row["path"])
    return module(filename, inputs.bind(filename, row), name)


def local_module(relative, expected, inputs, name):
    filename = path(HERE, relative)
    return module(filename, inputs.bind(filename, expected), name)


def context(repository, filename, inputs, spec):
    provider = fixed_module(repository, spec["provider"], inputs, "generator3908_current_provider")
    candidate = provider.from_context(Path(filename), inputs.bind)
    need(candidate.repository == Path(repository), "explicit candidate repository")
    build = candidate.admit_build(candidate.build)
    need(candidate.proof["runtime_qualified"] is False and candidate.proof["units"] == 64,
         "actual original64 cold build admission only")
    return candidate, build


def actual_source_gate(repository, spec, inputs):
    """Bind complete actual source reports; official success alone cannot enable."""
    qualification = spec["actual_source_qualification"]
    need(spec["native_execution_enabled"] is True and type(qualification) is dict,
         "native preparation is disabled until complete source receipt publication")
    need(qualification["schema"] == "heptatorch.main3908.generator131.actual-probe64-source-input.v1"
         and qualification["native_qualified"] is False
         and re.fullmatch(r"[0-9a-f]{40}", qualification["publication"]) is not None
         and qualification["source_run_id"] == 50569940649
         and qualification["source_job_id"] == 156039285540
         and qualification["source_publication"] == "f47a10a14a56d94739ee0e7d3570b08c2a1d01bf",
         "fixed complete actual source receipt identity")
    official = {}
    need(set(qualification["official_files"]) == {"run", "jobs", "artifacts", "whole_log"},
         "all four complete official source-run originals")
    for role, pin in qualification["official_files"].items():
        raw = inputs.bind(path(repository, pin["path"]), pin)
        official[role] = raw
    run, jobs = decode(official["run"]), decode(official["jobs"])
    need(run["id"] == 50569940649 and run["run_attempt"] == 1
         and run["head_sha"] == qualification["source_publication"]
         and run["workflow_id"] == 460951084
         and run["path"] == ".github/workflows/hia-main3908-generator-probe64-source-preflight.yml"
         and run["status"] == "completed" and run["conclusion"] == "success",
         "actual fixed source workflow terminal metadata")
    selected = [row for row in jobs["jobs"] if row["id"] == 156039285540]
    need(jobs["total_count"] == len(jobs["jobs"]) and len(selected) == 1
         and selected[0]["run_id"] == run["id"]
         and selected[0]["head_sha"] == run["head_sha"]
         and selected[0]["status"] == "completed" and selected[0]["conclusion"] == "success",
         "whole official source job identity; no substituted run or summary")
    artifacts = decode(official["artifacts"])
    need(artifacts["total_count"] == len(artifacts["artifacts"]),
         "complete original artifact metadata list retained")
    files = qualification["complete_original_files"]
    need(type(files) is dict and len(files) == 11, "all eleven successful original JSON reports")
    raw_files = {}
    for name, row in files.items():
        path(Path("/"), "receipt/" + name)
        pieces, cursor = [], 0
        need(type(row["parts"]) is list and row["parts"], "whole original contiguous storage")
        for index, part in enumerate(row["parts"]):
            need(part["index"] == index and part["byte_offset"] == cursor
                 and 0 < part["bytes"] <= 900000, "complete contiguous receipt storage part")
            raw = inputs.bind(path(repository, part["path"]), part)
            need(len(raw) == part["bytes"], "whole receipt part")
            pieces.append(raw)
            cursor += len(raw)
        raw = b"".join(pieces)
        need(identity(raw) == row["identity"] and cursor == len(raw), "whole actual original report")
        raw_files[name] = raw
    needed = {"syntax.json", "input-custody-before.json", "restoration.json",
              "original-source.json", "composition.json", "qualification-plan.json",
              "controls.json", "source-check.json", "input-custody-after.json", "result.json",
              "workflow-context.json"}
    need(needed == set(raw_files)
         and all(len(value) <= 16 << 20 for value in raw_files.values())
         and sum(map(len, raw_files.values())) <= 64 << 20,
         "all complete successful original JSON reports and unchanged original bounds")
    result = decode(raw_files["result.json"])
    before, after = (decode(raw_files[name]) for name in
                     ("input-custody-before.json", "input-custody-after.json"))
    check, plan, composition = (decode(raw_files[name]) for name in
                               ("source-check.json", "qualification-plan.json", "composition.json"))
    need(result["schema"] == "heptatorch.main3908.generator-probe64.result.v1"
         and result["status"] == "PASS_COMPLETE_GENERATOR_PROBE64_SOURCE_PREFLIGHT_ONLY"
         and result["parent_source"] == spec["candidate_source"]
         and result["complete_units"] == 64 and result["all_inputs_unchanged"] is True
         and result["source_publication"] == qualification["source_publication"]
         and result["official_context"]["GITHUB_RUN_ID"] == "50569940649"
         and before["complete_inputs"] == after["complete_inputs"]
         and after["all_inputs_unchanged"] is True
         and before["contract"] == after["contract"] == result["contract"],
         "full actual source result and before/after input census")
    need(result["complete_reports"] == {name: identity(raw_files[name]) for name in (
        "input-custody-before.json", "restoration.json", "original-source.json",
        "composition.json", "qualification-plan.json", "controls.json",
        "source-check.json", "input-custody-after.json")},
        "complete original result binds every declared report")
    need(decode(raw_files["syntax.json"])["status"] == "PASS_COMPLETE_CPYTHON_SYNTAX_ONLY"
         and decode(raw_files["controls.json"])["status"] == "PASS_TARGETED_ORIGINAL_SOURCE_CONTROLS"
         and check["status"] == "PASS_COMPLETE_ORIGINAL_AND_JOINT_SOURCES_ONLY"
         and plan["status"] == "PASS_COMPLETE_QUALIFICATION_SOURCE_ONLY",
         "actual syntax, controls, entire original and joint source gates")
    facts = plan["complete_variant_source_facts"]
    need(facts["source_call_prediction"] == result["actual_source_call_prediction"]
         == check["actual_source_call_prediction"]
         and facts["source_call_prediction"]["external_calls"] < 32768
         and len(facts["complete_unit_roster"]) == 64
         and facts["total_native_defined_functions"] == 3937
         and all(value == 0 for value in result["audit_counters"].values()),
         "original strict caps and source-only actual execution")
    need(composition["schema"] == "heptatorch.main3908.generator-probe64.composition.v1"
         and composition["source_only"] is True and composition["native_qualification"] == "HOLD"
         and set(composition["complete_sources"]) == {"owners", "probe", "joint", "frozen_probe"},
         "complete final producer report embeds original owners, probe, joint and frozen probe")
    sources = {}
    for role, declared in composition["complete_sources"].items():
        need(set(declared) == {"complete_text", "identity"},
             "exact original embedded source row " + role)
        raw = declared["complete_text"].encode("ascii", "strict")
        need(identity(raw) == declared["identity"], "entire original embedded " + role + " source")
        sources[role] = raw
    need(identity(sources["owners"]) == spec["Owner_source"]
         and identity(sources["probe"]) == spec["original_probe"]
         and identity(sources["joint"]) == result["joint_source"]
         == check["joint_source"] == plan["joint_source"], "fixed complete original source identities")
    frozen = sources["frozen_probe"]
    need(identity(frozen) == {key:spec["original_generator"]["frozen_probe"][key]
                             for key in ("bytes", "sha256")},
         "complete frozen probe retains its independent original manifest identity")
    matches = list(re.finditer(rb"(?<![A-Za-z_0-9])putw(?![A-Za-z_0-9])", frozen))
    need(len(matches) == frozen.count(b"putw") == 4 and b"cg_putw" not in frozen,
         "exact four whole original frozen probe names")
    edits = [{"before_start":match.start(), "before_end":match.end(),
              "after_start":match.start() + 3 * index,
              "after_end":match.start() + 3 * index + 7,
              "before":"putw", "after":"cg_putw"}
             for index,match in enumerate(matches)]
    need(composition["original_four_probe_name_edits"] == edits
         and frozen.replace(b"putw", b"cg_putw") == sources["probe"]
         and sources["probe"].replace(b"cg_putw", b"putw") == frozen,
         "all four exact producer coordinates and both complete probe-source inverses")
    context = decode(raw_files["workflow-context.json"])
    need(context["result_exists"] is True and context["native_executed"] is False
         and context["source_publication"] == qualification["source_publication"]
         and context["official_context"] == result["official_context"],
         "whole original source exporter context")
    return {"qualification": qualification, "complete_result": result,
            "complete_plan": plan, "complete_source_check": check,
            "joint_source": sources["joint"],
            "complete_composition": composition}
