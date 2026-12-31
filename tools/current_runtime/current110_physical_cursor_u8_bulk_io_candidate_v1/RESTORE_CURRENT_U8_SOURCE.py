"""Execute the previously frozen pure source restorer in a fresh evidence directory."""
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parent
p=Path('/workspace/heptatorch-physical-cursor-u8-increments-v1/recovery-v2/RECOVER_ORIGINAL_SOURCE_BYTES.py')
raw=p.read_bytes()
assert len(raw)==3426 and hashlib.sha256(raw).hexdigest()=='9f7efefc98b1f88a60db05ee01be4c4675cf3d7941044bb01ae0eb0c299cedb1'
e=ROOT/'source-byte-recovery';e.mkdir(exist_ok=False)
ns=dict(__name__='exact_current_u8_source_byte_restorer',__file__=str(p))
exec(compile(raw,str(p),'exec'),ns)
ns['ROOT']=e;ns['WORK']=Path('/workspace/heptatorch-physical-cursor-u8-increments-v1');ns['main']()
