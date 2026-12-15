"""Read historical custody records without recreating their original physical identities."""
import json
from pathlib import Path
import stat

ORIGINAL_BASE = Path("/home/runner/work/_temp/select-backward60003-reference-ci")
ORIGINAL_REPOSITORY = ORIGINAL_BASE / "reference-repository"
ORIGINAL_COMPARISON = {
    "bytes": 1679079,
    "sha256": "fd52e56d0618f0f392156112c62b3944dcc2f7af51a2b26066cb6721e65d8538",
}
ORIGINAL_REFERENCE_LOCK = "548425844752a4a2e5d35431041da62b14e313efe4c6bbc39c02959d5ebf4c3c"


class Historical:
    def __init__(self, capture, root, inp, support):
        self.capture, self.root, self.inp, self.s = capture, root, inp, support
        self.previous = json.loads(inp.read(capture.parent / "reference-comparison.json", ORIGINAL_COMPARISON))
        p = self.previous
        support.need(p["status"] == "FAIL_STRICT_REFERENCE_COMPARISON"
                     and p["schema"] == "heptatorch.select60003.strict-reference-comparison.v1"
                     and p["fields"] == p["expected_fields"] == 19584
                     and p["snapshots"] == 1152 and p["lifecycles"] == 144
                     and p["shared_public_error_comparisons"] == 1128
                     and len(p["differences"]) == 504
                     and p["Version_exceptions"] == p["numeric_tolerance"] == 0
                     and p["byte_normalization"] is False,
                     "unchanged complete original failed comparison and denominators")
        support.need(all(d["field"] == "version" and d["tensor"] == "output"
                         and (d["native"], d["reference"]) in ((1, 0), (2, 1))
                         for d in p["differences"]),
                     "original failure remains all 504 exact output-Version differences")
        self.report = json.loads(inp.read(capture / "reference/report.json"))
        support.need(self.report == p["actual_reference_report"],
                     "same complete original producer report, including original physical integers")
        self.before = json.loads(inp.read(capture / "reference/private-installation-before.json"))
        self.after = json.loads(inp.read(capture / "reference/private-installation-after.json"))
        support.need(self.before == self.after, "entire original private inventories remain equal")
        self.bindings = []

    def original_input(self, path, expected):
        path = str(path)
        self.s.need(path in self.previous["inputs"], "source input was read by the original strict checker")
        prior = self.previous["inputs"][path]
        self.s.need(all(prior[k] == expected[k] for k in ("bytes", "sha256")),
                    "exact original input bytes and digest in both original records")
        return prior

    def physical(self, prior, observed):
        physical = prior["physical"]
        self.s.need(len(physical) == 7
                    and physical[0] == observed["device"]
                    and physical[1] == observed["inode"]
                    and stat.S_ISREG(physical[2])
                    and stat.S_IMODE(physical[2]) == observed["mode"]
                    and physical[3] == observed.get("links", 1) == 1
                    and physical[4] == observed["bytes"]
                    and physical[5] == observed["mtime_ns"],
                    "original producer and original checker have the same physical file identity")
        if "ctime_ns" in observed:
            self.s.need(physical[6] == observed["ctime_ns"], "original ctime identity is preserved")

    def read_source(self, path, expected):
        original = Path(path)
        self.s.need(original.is_absolute() and ".." not in original.parts,
                    "normalized original source locator")
        prior = self.original_input(original, expected)
        if original.is_relative_to(ORIGINAL_REPOSITORY):
            mapped = self.root / original.relative_to(ORIGINAL_REPOSITORY)
        elif original == ORIGINAL_BASE / "evidence/copied-environment.json":
            mapped = self.capture / "reference/copied-environment-manifest.json"
            self.physical(prior, self.report["copied_manifest"])
        elif original == ORIGINAL_BASE / "private-reference/bin/python3.12":
            self.s.need(str(original) == self.report["executable"]
                        and self.report["private_interpreter_verified"] is True,
                        "original private interpreter locator and producer qualification")
            retained = self.before["files"]["bin/python3.12"]
            self.s.need(all(retained[k] == expected[k] for k in ("bytes", "sha256")),
                        "original Python byte identity is anchored by the whole before/after inventory")
            self.physical(prior, retained)
            self.bindings.append(dict(original_path=str(original), current_path=None,
                evidence="original strict input record and complete original before/after inventories",
                bytes_reread_in_this_process=False, original_identity_unchanged=True))
            return None
        else:
            raise AssertionError("unlisted original source input: " + str(original))
        raw = self.inp.read(mapped, expected)
        self.s.need(stat.S_IMODE(mapped.stat().st_mode) == stat.S_IMODE(prior["physical"][2]),
                    "restored source mode equals its original mode")
        self.bindings.append(dict(original_path=str(original), current_path=str(mapped),
            evidence="whole restored bytes and unchanged original strict input record",
            bytes_reread_in_this_process=True, original_identity_unchanged=True))
        return raw

    def producer_identity(self, path, observed):
        relative = str(Path(path).relative_to(self.root))
        self.s.need(observed == self.previous["actual_reference_report"]["sources"][relative]
                    and observed["path"] == str(ORIGINAL_REPOSITORY / relative),
                    "entire original producer identity is retained, not replaced by restored inode data")
        prior = self.original_input(observed["path"], observed)
        self.physical(prior, observed)
        raw = self.inp.read(path, observed)
        self.s.need(stat.S_IMODE(Path(path).stat().st_mode) == observed["mode"],
                    "restored producer source mode and complete bytes")
        return True

    def finish(self):
        self.s.need(any(r["bytes_reread_in_this_process"] is False for r in self.bindings)
                    and sum(r["bytes_reread_in_this_process"] is False for r in self.bindings) == 1,
                    "the omitted historical private interpreter is explicit and unique")
        return dict(schema="heptatorch.select60003.historical-reference-input-binding.v1",
                    original_run_id=49601898345, original_run_attempt=1,
                    original_head="c857c971945ffac0905973e532a904eb1431fcd3",
                    original_comparison=ORIGINAL_COMPARISON,
                    original_failure_preserved=True, bindings=self.bindings,
                    current_private_environment_installed=False,
                    original_private_interpreter_bytes_reread=False,
                    current_physical_identities_replace_original=False,
                    Torch_executed=False, original_process_rerun=False)
