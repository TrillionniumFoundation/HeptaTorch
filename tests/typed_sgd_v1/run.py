#!/usr/bin/env python3
"""Compare the typed functional SGD step with separately executed actual Torch."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import struct
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BRANCH_SHA = "1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58"
CAS_SHA = "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path).absolute()
    raw = path.read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=sha(raw))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def geometry(dtype, shape, strides, offset, storage_elements):
    words = [dtype, len(shape), offset, storage_elements, *shape, *strides]
    return struct.pack("<" + "Q" * len(words), *words)


def read_reference(directory, fixtures):
    report_raw = (directory / "report.json").read_bytes()
    report = json.loads(report_raw)
    need(report["schema"] == "heptatorch.typed-sgd.actual-reference.v2"
         and report["gradient_installation"] == "identity_as_strided_backward",
         "actual reference must use the same backward-bound gradient origin; no Version normalization")
    need(report["status"] == "PASS_ACTUAL_TORCH_PLAIN_SGD_REFERENCE" and report["actual_torch_executed"]
         and not report["arithmetic_model_executed"] and report["cases"] == 120,
         "complete actual Torch reference is mandatory; no numerical model fallback")
    need(report["torch_version"] == "2.15.0+cpu" and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2" and not report["foreach"] and not report["fused"],
         "exact observed CPU Torch dispatch and SGD implementation")
    need(report["exact_official_wheel_and_installed_members_verified"]
         and report["immutable_members_before_after_equal"] and report["immutable_installed_members"] == 12567,
         "full official wheel and immutable installed-member custody")
    need((directory / "installed-before.json").read_bytes() == (directory / "installed-after.json").read_bytes(),
         "complete installed before/after records agree")
    for name in ("cases.py", "reference.py"):
        need(report["source_files"][name] == sha((HERE / name).read_bytes()), "unchanged actual reference producer " + name)
    raw = (directory / "observations.jsonl.gz").read_bytes()
    need(dict(bytes=len(raw), sha256=sha(raw)) == report["observations"], "entire original observation stream")
    rows = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
    samples = fixtures.cases()
    need(len(rows) == len(samples) == 120 and fixtures.digest(samples) == report["population_sha256"] == fixtures.FROZEN_SHA256,
         "whole frozen typed SGD population")
    for sample, row in zip(samples, rows):
        need(row["input"] == sample and row["input_sha256"] == fixtures.digest(sample)
             and row["status"] == "OBSERVED_ACTUAL_TORCH_SGD" and row["actual_torch_executed"],
             "unchanged complete actual input and observation")
        need([event["label"] for event in row["events"]] == ["initial", "initial-none-step",
             *[f"{side}-update-{index}" for index in range(4) for side in ("before", "after")],
             "cleared-gradient", "final-none-step"], "all original observed SGD events")
    return samples, rows, dict(report=identity(directory / "report.json"), observations=identity(directory / "observations.jsonl.gz"),
                              torch_version=report["torch_version"], population_sha256=report["population_sha256"])


class Case:
    def __init__(self, sample, reference, binary, output, wire, observer, borrowed, cas):
        self.sample, self.reference = sample, reference
        self.output, self.wire, self.observer, self.borrowed, self.cas = output, wire, observer, borrowed, cas
        output.mkdir()
        self.session = wire.Session(binary, directory=output / "transport")
        self.tokens, self.gradients, self.active = {}, [], None
        self.calls, self.owners, self.events = [], [], []
        self.refusals = self.updates = self.none_steps = self.exact_mutations = 0
        self.closed = False

    def owner(self, label):
        state = self.session.owner()
        digest = self.cas.put(state["bytes"])
        self.owners.append(dict(label=label, frame=self.session.frames, sha256=digest,
            length=state["length"], pointer=state["pointer"], pid=self.session.pid))
        return state

    def call(self, commands, label, error=0, readonly=False):
        before = self.owner(label + "-before") if error or readonly else None
        request = self.wire.packet(commands)
        response = self.session.exchange(request)
        status, records = self.wire.parse(response)
        call = dict(label=label, frame=self.session.frames, expected_status=error, actual_status=status,
                    request_sha256=sha(request), response_sha256=sha(response), commands=len(commands))
        self.calls.append(call)
        if error or readonly:
            after = self.owner(label + "-after")
            unchanged = before["length"] == after["length"] and before["bytes"] == after["bytes"]
            if error:
                unchanged = unchanged and before == after
            call.update(whole_owner_unchanged=unchanged, pointer_before=before["pointer"], pointer_after=after["pointer"])
        need(status == error, (self.sample["id"], label, "native status", status, error))
        if error or readonly:
            need(unchanged, (label, "complete Owner equality"))
        if error:
            need(not records, (label, "no partially published records"))
            self.refusals += 1
        else:
            need(len(records) == len(commands) and [r["opcode"] for r in records] == [c[0] for c in commands],
                 (label, "complete ordered replies"))
        return records

    def ack(self, commands, label):
        result = self.call(commands, label)
        need(all(row["value"] == 1 and not row["payload"] for row in result), (label, "exact acknowledgment"))

    def create(self, name, shape, strides, offset, raw):
        geo = geometry(self.sample["dtype"], shape, strides, offset, len(raw) // 2)
        row, = self.call([(147, 1, 1, self.wire.Payload(geo), len(geo), self.wire.Payload(raw), len(raw), 0)], "create-" + name)
        need(row["value"] and not row["payload"] and row["value"] not in self.tokens.values(), "distinct real Tensor")
        self.tokens[name] = row["value"]

    def view(self, name):
        sample = self.sample
        geo = geometry(sample["dtype"], sample["shape"], sample["strides"], 0, sample["count"])
        row, = self.call([(211, 1, 1, self.tokens["parameter"], self.wire.Payload(geo), len(geo), 0, 0)], "create-" + name)
        need(row["value"] and not row["payload"] and row["value"] not in self.tokens.values(), "distinct retained view")
        self.tokens[name] = row["value"]

    def setup(self):
        sample = self.sample
        self.call([], "initialize")
        self.create("parameter", sample["shape"], sample["strides"], 0, bytes.fromhex(sample["parameter_raw16"]))
        row, = self.call([(202, 1, 1, self.tokens["parameter"], 0, 0, 0, 0)], "enable-leaf")
        need(row["value"] == self.tokens["parameter"] and not row["payload"], "same real parameter leaf")
        self.view("alias")

    def sgd(self):
        return (229, 1, 1, self.tokens["parameter"], self.sample["lr_f32_bits"], 0, 0, 0)

    def controls(self):
        command = self.sgd()
        bad = [("version", (229, 2, *command[2:])), ("action", (229, 1, 99, *command[3:])),
               ("reserved40", (*command[:5], 1, 0, 0)), ("reserved48", (*command[:6], 1, 0)),
               ("reserved56", (*command[:7], 1)),
               ("lr-upper-word", (*command[:4], self.sample["lr_f32_bits"] | (1 << 32), 0, 0, 0)),
               ("negative-lr", (*command[:4], 0xbf800000, 0, 0, 0)),
               ("nonleaf-parameter", (*command[:3], self.tokens["alias"], *command[4:]))]
        for label, request in bad:
            self.call([request], "invalid-" + label, error=7)

    def clear(self, label):
        self.ack([(220, 1, 3, self.tokens["parameter"], 0, 0, 0, 0)], label)
        self.active = None
        row, = self.call([(220, 1, 2, self.tokens["parameter"], 0, 0, 0, 0)], label + "-get-none", readonly=True)
        need(row["value"] == 0 and not row["payload"], "real binding is absent")

    def install_gradient(self, index):
        if self.active is not None:
            self.clear(f"replace-gradient-{index}")
        sample = self.sample
        data = bytes.fromhex(sample["gradient_raw16"][index])
        # Seed holes/offset exercise input geometry while the actual SGD fixture
        # always begins with the exact dense public gradient observed in Torch.
        physical = bytearray(b"\x55\x35" * (2 * sample["count"] + 1))
        for at in range(sample["count"]):
            physical[2 * (1 + 2 * at):2 * (2 + 2 * at)] = data[2 * at:2 * at + 2]
        strides = [2] + [1] * (sample["rank"] - 1)
        self.create("seed", sample["shape"], strides, 1, bytes(physical))
        self.view("backward-view")
        self.ack([(220, 1, 1, self.tokens["backward-view"], self.tokens["seed"], 1, 0, 0)], f"install-gradient-{index}")
        row, = self.call([(220, 1, 2, self.tokens["parameter"], 0, 0, 0, 0)], f"publish-gradient-{index}")
        need(row["value"] and not row["payload"] and row["value"] not in self.tokens.values(), "distinct retained gradient")
        name = f"gradient-{index}"
        self.tokens[name] = row["value"]
        self.gradients.append(name)
        self.active = name
        self.ack([(211, 1, 4, self.tokens.pop("backward-view"), 0, 0, 0, 0),
                  (147, 1, 5, self.tokens.pop("seed"), 0, 0, 0, 0)], f"release-installation-inputs-{index}")

    def image(self, physical):
        n, value = physical["descriptor"], physical["image"]
        return dict(dtype=value["dtype"], shape=value["shape"], strides=value["strides"],
            offset=value["storage_offset_elements"], numel=value["numel"], storage_bytes=len(physical["data"]),
            physical_hex=physical["data"].hex(), logical_hex=value["logical_hex"], version=value["version"],
            requires_grad=bool(n[4]), is_leaf=n[5] == 0, is_view=bool(n[51]), has_base=bool(n[83]))

    def audit(self, label):
        expected, = [event for event in self.reference["events"] if event["label"] == label]
        names = ["parameter", "alias", *self.gradients]
        commands = []
        for name in names:
            op, query, read = (220, 4, 5) if name.startswith("gradient-") else (211, 2, 3)
            commands.extend([(op, 1, query, self.tokens[name], 0, 0, 0, 0), (op, 1, read, self.tokens[name], 0, 0, 0, 0)])
        replies = self.call(commands, label + "-public-read", readonly=True)
        memory = self.observer.Memory(self.owner(label)["bytes"])
        physical = {name: self.borrowed.decode(memory, self.tokens[name], True, self.observer) for name in names}
        images = {name: self.image(value) for name, value in physical.items()}
        actual = dict(parameter=images["parameter"], alias=images["alias"],
                      gradient=None if self.active is None else images[self.active],
                      retained_gradients=[images[name] for name in self.gradients])
        need(actual == expected["images"], (self.sample["id"], label, "entire actual Torch raw16/metadata image", actual, expected["images"]))
        parameter, alias = physical["parameter"], physical["alias"]
        pn, an = parameter["descriptor"], alias["descriptor"]
        need(pn[5] == 0 and pn[11] == pn[75] == 1 and pn[26] == 2, "exact retained leaf/view references")
        need(an[5] == 44 and an[6] == parameter["node"] and an[80:83] == (parameter["node"], pn[40], 0)
             and an[9] == an[51] == an[83] == 1 and an[34] == 0, "unchanged saved identity view and original Version")
        need(an[27:29] == pn[27:29], "alias shares exact parameter Storage and Version")
        need(pn[45] == int(self.active is not None) and pn[48] == (physical[self.active]["node"] if self.active else 0)
             and pn[49] == (physical[self.active]["descriptor"][40] if self.active else 0), "exact real gradient binding/incarnation")
        for name, value in physical.items():
            n = value["descriptor"]
            strong = sum(other["descriptor"][27] == n[27] for other in physical.values())
            versions = sum(other["descriptor"][28] == n[28] for other in physical.values())
            need(value["storage"][5:8] == (strong, 1, 0) and value["version"][3] == versions, "all exact Storage/Version references")
            if name.startswith("gradient-"):
                need(n[4] == n[5] == n[51] == n[83] == 0 and n[26] == n[50] == int(name == self.active),
                     "gradient public/private binding and lifetime")
                need(n[27] != pn[27] and n[28] != pn[28], "independent gradient data and Version")
        for index, name in enumerate(names):
            value, n = physical[name]["image"], physical[name]["descriptor"]
            query, read = replies[2 * index:2 * index + 2]
            words = struct.unpack("<" + "Q" * (len(query["payload"]) // 8), query["payload"])
            required = (1, value["dtype"], self.sample["rank"], value["numel"], value["storage_offset_elements"],
                value["storage_elements"], n[27], n[28], value["version"], n[4], n[51], n[83], n[13], n[14],
                *value["shape"], *value["strides"])
            need(words == required and read["payload"].hex() == value["logical_hex"], "complete public metadata and logical raw bits")
            result = 1 if query["opcode"] == 220 else self.tokens[name]
            need(query["value"] == read["value"] == result, "exact public result identity")
        need(memory.live_tensor_count() == len(names), "all live Tensor objects accounted")
        need(memory.geometry_holds() == {p["descriptor"][13]: p["node"] for p in physical.values()}, "all private geometry accounted")
        arena = self.observer.arena.inspect(memory)
        holds = {p["descriptor"][13] for p in physical.values()} | {page["hold_token"] for page in arena["descriptor_pages"]}
        storages = {p["descriptor"][27] for p in physical.values()} | {memory.row(6, h)[2] for h in holds}
        tables = self.observer.arena.live_tables(memory)
        wanted = {"1": set(self.tokens.values()), "2": storages, "3": {p["descriptor"][28] for p in physical.values()},
                  "4": set(), "5": set(), "6": holds, "7": set(), "8": set()}
        need(all(set(tables[k]) == values for k, values in wanted.items()), "complete eight-table ownership census")
        self.events.append(dict(label=label, actual_torch_images_equal=True, live_tensors=len(names),
            parameter_version=actual["parameter"]["version"], gradient_binding=self.active))

    def none_step(self, label):
        row, = self.call([self.sgd()], label, readonly=True)
        need(row["value"] == 0 and not row["payload"], "functional None-grad step returns zero")
        self.none_steps += 1

    def update(self, index):
        command = self.sgd()
        bad = (229, 1, 99, self.tokens["parameter"], 0, 0, 0, 0)
        self.call([command, bad], f"update-{index}-late-rollback", error=7)
        before = self.owner(f"update-{index}-before")
        memory = self.observer.Memory(before["bytes"])
        parameter = self.borrowed.decode(memory, self.tokens["parameter"], True, self.observer)
        self.ack([command], f"update-{index}")
        after = self.owner(f"update-{index}-after")
        need(before["length"] == after["length"], "functional SGD does not resize Owner")
        data_at = memory.start + parameter["storage"][2]
        data_bytes = parameter["storage"][3]
        version_token = parameter["descriptor"][28]
        version_at = self.observer.BASE + 128 + (2 * memory.slots + (version_token & 0xffffff) - 1) * 64 + 16
        observed_version = struct.unpack_from("<Q", after["bytes"], version_at)[0]
        need(observed_version == parameter["version"][2] + 1, "one actual shared Version increment")
        restored = bytearray(after["bytes"])
        restored[data_at:data_at + data_bytes] = before["bytes"][data_at:data_at + data_bytes]
        restored[version_at:version_at + 8] = before["bytes"][version_at:version_at + 8]
        need(bytes(restored) == before["bytes"], "only parameter data and shared Version changed in entire Owner")
        self.updates += 1
        self.exact_mutations += 1

    def reclaim(self):
        self.ack([(211, 1, 4, self.tokens.pop("alias"), 0, 0, 0, 0),
                  (211, 1, 4, self.tokens.pop("parameter"), 0, 0, 0, 0)], "release-parameter-and-alias")
        self.ack([(220, 1, 6, self.tokens.pop(name), 0, 0, 0, 0) for name in self.gradients], "release-retained-gradients")
        memory = self.observer.Memory(self.owner("all-reclaimed")["bytes"])
        arena = self.observer.arena.inspect(memory, reclaimed=True)
        holds = {page["hold_token"] for page in arena["descriptor_pages"]}
        tables = self.observer.arena.live_tables(memory)
        wanted = {"1": set(), "2": {memory.row(6, h)[2] for h in holds}, "3": set(), "4": set(),
                  "5": set(), "6": holds, "7": set(), "8": set()}
        need(all(set(tables[k]) == values for k, values in wanted.items()), "only accounted arena pages remain")

    def execute(self):
        self.setup()
        self.audit("initial")
        self.controls()
        self.none_step("initial-none-step")
        self.audit("initial-none-step")
        for index in range(4):
            self.install_gradient(index)
            self.audit(f"before-update-{index}")
            self.update(index)
            self.audit(f"after-update-{index}")
        self.clear("clear-final-binding")
        self.audit("cleared-gradient")
        self.none_step("final-none-step")
        self.audit("final-none-step")
        self.reclaim()
        self.session.finish()
        self.closed = True
        self.save()
        need(self.updates == self.exact_mutations == 4 and self.none_steps == 2 and self.refusals == 12,
             "complete per-case update, skip and refusal denominators")
        return dict(id=self.sample["id"], status="PASS_NATIVE_TYPED_FUNCTIONAL_SGD_CASE", frames=self.session.frames,
            parameter_updates=self.updates, none_gradient_steps=self.none_steps, exact_owner_refusals=self.refusals,
            exact_mutation_footprints=self.exact_mutations, actual_torch_events_compared=len(self.events),
            retained_gradients=4, complete_reclamation=True, functional_step_only=True,
            owned_optimizer_state_qualified=False)

    def save(self):
        dump(self.output / "calls.json", self.calls)
        dump(self.output / "owners.json", self.owners)
        dump(self.output / "events.json", self.events)

    def abort(self):
        self.save()
        if not self.closed:
            try:
                self.session.finish()
            except BaseException:
                if self.session.poll() is None:
                    os.kill(self.session.pid, signal.SIGTERM)
                    os.waitpid(self.session.pid, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--torch-python", type=Path)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--require-torch", action="store_true")
    parser.add_argument("--case", action="append")
    parser.add_argument("--finite-nonempty", action="store_true", help="Explicit candidate subset; can never report complete120.")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "use native gate Python -I -S -B")
    need(bool(args.reference) != bool(args.torch_python), "provide exactly one actual reference or actual Torch interpreter")
    need(not args.require_torch or args.torch_python is not None, "--require-torch requires fresh actual Torch execution")
    need(bool(args.torch_python) == bool(args.wheel), "fresh actual Torch requires its complete official wheel")
    root, binary, output = args.repository.resolve(), args.binary.resolve(strict=True), args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    report = dict(schema="heptatorch.typed-sgd.native.v1", status="RUNNING", binary=identity(binary), cases=[],
        actual_torch_executed_this_run=False, functional_step_only=True, owned_optimizer_state_qualified=False,
        full_pytorch_rewrite_complete=False, complete120=False)
    current = None
    try:
        fixtures = load(HERE / "cases.py", "typed_sgd_native_fixtures")
        borrowed_path = root / "tests/typed_backward_branching_v1/run.py"
        cas_path = root / "tests/rankn_views/owner_cas.py"
        need(sha(borrowed_path.read_bytes()) == BRANCH_SHA and sha(cas_path.read_bytes()) == CAS_SHA, "fixed borrowed transport/Owner helpers")
        borrowed = load(borrowed_path, "typed_sgd_borrowed_reader")
        wire, observer, dependencies = borrowed.dependencies(root)
        cas_module = load(cas_path, "typed_sgd_owner_cas")
        cas = cas_module.Writer(output / "owner-cas")
        source_paths = [HERE / name for name in ("run.py", "cases.py", "reference.py")] + [borrowed_path,
            root / "tests/typed_backward_branching_v1/scenarios.py", cas_path]
        sources = {str(path): identity(path) for path in source_paths}
        report.update(dependencies=dependencies, producer_files=sources)
        (output / "producer").mkdir()
        for index, path in enumerate(source_paths):
            (output / "producer" / f"{index:02d}-{path.name}").write_bytes(path.read_bytes())
        if args.torch_python:
            reference = output / "reference"
            command = [str(args.torch_python.expanduser().absolute()), "-I", "-B", str(HERE / "reference.py"),
                       "--wheel", str(args.wheel.absolute()), "--output", str(reference)]
            result = subprocess.run(command, capture_output=True, timeout=900,
                env=dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1"))
            (output / "reference.stdout").write_bytes(result.stdout)
            (output / "reference.stderr").write_bytes(result.stderr)
            report["reference_process"] = dict(argv=command, exit_code=result.returncode,
                stdout_sha256=sha(result.stdout), stderr_sha256=sha(result.stderr))
            need(result.returncode == 0, "actual Torch subprocess failed; no fallback")
            report["actual_torch_executed_this_run"] = True
        else:
            reference = args.reference.resolve(strict=True)
        samples, rows, binding = read_reference(reference, fixtures)
        report["actual_reference"] = binding
        chosen = list(range(len(samples)))
        if args.finite_nonempty:
            chosen = [i for i in chosen if samples[i]["count"] > 0 and samples[i]["category"] in ("normal", "rounding", "tiny-lr")]
        if args.case:
            need(set(args.case) <= {sample["id"] for sample in samples}, "requested frozen case exists")
            chosen = [i for i in chosen if samples[i]["id"] in args.case]
        need(chosen, "nonempty explicit native selection")
        report.update(selected_case_ids=[samples[i]["id"] for i in chosen],
            unexecuted_case_ids=[samples[i]["id"] for i in range(len(samples)) if i not in chosen],
            finite_nonempty_candidate_subset=args.finite_nonempty)
        for index in chosen:
            current = Case(samples[index], rows[index], binary, output / samples[index]["id"], wire, observer, borrowed, cas)
            observed = current.execute()
            report["cases"].append(observed)
            current = None
            dump(output / "report.json", report)
            print(json.dumps(observed, sort_keys=True), flush=True)
        need(identity(binary) == report["binary"], "executed native image unchanged")
        need(all(identity(path) == expected for path, expected in sources.items()), "all current producers unchanged")
        need(all(identity(expected["path"]) == expected for expected in dependencies.values()), "all pinned borrowed dependencies unchanged")
        need(read_reference(reference, fixtures)[2] == binding, "complete actual reference unchanged")
        report.update(status="PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_FUNCTIONAL_SGD", complete120=len(chosen) == 120,
            cases_executed=len(chosen), parameter_updates=sum(row["parameter_updates"] for row in report["cases"]),
            none_gradient_steps=sum(row["none_gradient_steps"] for row in report["cases"]),
            exact_owner_refusals=sum(row["exact_owner_refusals"] for row in report["cases"]),
            exact_mutation_footprints=sum(row["exact_mutation_footprints"] for row in report["cases"]),
            frames=sum(row["frames"] for row in report["cases"]), owner_storage=cas.report(),
            actual_reference_compared=True, all_inputs_unchanged=True, all_selected_cases_reclaimed=True)
    except BaseException as error:
        if current is not None:
            current.abort()
        report.update(status="FAIL_TYPED_FUNCTIONAL_SGD", error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - start
        dump(output / "report.json", report)
    print(json.dumps({key:report[key] for key in ("status", "cases_executed", "complete120", "parameter_updates", "none_gradient_steps", "exact_owner_refusals", "frames")}, sort_keys=True))


if __name__ == "__main__":
    main()
