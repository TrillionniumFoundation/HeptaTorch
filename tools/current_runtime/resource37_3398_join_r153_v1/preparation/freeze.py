"""Freeze complete original37 source-proof inputs as immutable local Git objects."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path("/dev/shm/heptatorch-audit-resource37-3398-r153-v1")
REQUEST = "173ecf241380a36390ac239a5b636a17b742f7b0ffacef680179a5d336ad3fc1"


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def git(*args):
    p = subprocess.run(["git", *args], cwd=ROOT, env=dict(os.environ, GIT_NO_LAZY_FETCH="1"),
                       capture_output=True, check=True)
    return p.stdout


raw = (ROOT / "request.json").read_bytes()
assert pin(raw)["sha256"] == REQUEST
request = json.loads(raw)
assert request["schema"] == "heptatorch.original37-3398-source-join-request.r153.v1"
assert len(request["inputs"]) == 229 and not (ROOT / ".git").exists()
pins = dict(request["inputs"], **{"request.json": pin(raw)})
for name, expected in pins.items():
    path = ROOT / name
    assert path.resolve(strict=True) == path and path.is_file() and not path.is_symlink()
    assert pin(path.read_bytes()) == expected, name
git("init", "--quiet")
git("config", "core.autocrlf", "false")
git("add", "--", *sorted(pins))
git("-c", "user.name=HeptaTorch Source Audit", "-c", "user.email=source-audit@localhost",
    "-c", "commit.gpgsign=false", "commit", "--quiet", "-m",
    "Freeze exact 8773 original37 source join and complete independent canonical inverse")
commit = git("rev-parse", "HEAD").decode().strip()
for name, expected in pins.items():
    original = (ROOT / name).read_bytes()
    restored = git("show", commit + ":" + name)
    assert restored == original and pin(restored) == expected, name
bundle = ROOT / "inputs.bundle"
git("bundle", "create", str(bundle), "HEAD")
report = dict(schema="heptatorch.original37-3398-complete-local-freeze.r153.v1",
              status="PASS_COMPLETE_IMMUTABLE_GIT_INPUT_READBACK", commit=commit, files=pins,
              total_files=len(pins), every_complete_byte_read_back=True,
              request=pin(raw), bundle=pin(bundle.read_bytes()), source_proof_executed=False,
              native_executed=False, Torch_executed=False)
encoded = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
(ROOT / "freeze.json").write_bytes(encoded)
print(json.dumps(dict(status=report["status"], commit=commit, files=len(pins),
                      freeze=pin(encoded), bundle=report["bundle"]), sort_keys=True), flush=True)
