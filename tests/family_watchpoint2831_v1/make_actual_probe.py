"""Retain the entire six-request driver and add only independent birth metadata."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
SOURCE = Path('/tmp/heptatorch-full35-recovery-c10d-v4/new-sources/original_transport_probe.py')
raw = SOURCE.read_bytes()
assert len(raw) == 5533 and hashlib.sha256(raw).hexdigest() == '45ec1278004bb8fc7f894ca0273731f162db1b2ef55264125968b9b91d4b1f1c'
changes = [
    ('    session = wire.Session(binary, directory=output / "original-transport")\n',
     '    session = wire.Session(binary, directory=output / "original-transport")\n'
     '    birth_stat = Path(f"/proc/{session.pid}/stat").read_bytes()\n'
     '    birth_fields = birth_stat.decode().rsplit(")", 1)[1].split()\n'
     '    native_birth = dict(pid=session.pid, start_ticks=int(birth_fields[19]), image_sha256=NATIVE)\n'
     '    (output / "native-birth-stat.txt").write_bytes(birth_stat)\n'),
    ('        (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\\n")\n',
     '        report["native_process_identity"] = dict(native_birth, exit_code=session.exit_code)\n'
     '        report["native_process_identity_source"] = "independent live original Session PID /proc stat"\n'
     '        (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\\n")\n')]
derived = raw.decode()
for old, new in changes:
    assert derived.count(old) == 1
    derived = derived.replace(old, new)
restored = derived
for old, new in reversed(changes):
    assert restored.count(new) == 1
    restored = restored.replace(new, old)
assert restored.encode() == raw
destination = ROOT / 'original_transport_probe_with_identity.py'
destination.write_text(derived)
report = dict(schema='heptatorch.original2831.six-request-independent-birth-metadata.v1',
    original=dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()),
    derived=dict(bytes=len(derived.encode()), sha256=hashlib.sha256(derived.encode()).hexdigest()),
    exact_whole_inverse=True, modifications=[dict(old=a, new=b) for a, b in changes],
    original_client_and_protocol_unchanged=True, original_requests_and_assertions_unchanged=True,
    original35_qualification=False)
(ROOT / 'actual-probe-identity-derivation.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
print(json.dumps(report['derived'], sort_keys=True))
