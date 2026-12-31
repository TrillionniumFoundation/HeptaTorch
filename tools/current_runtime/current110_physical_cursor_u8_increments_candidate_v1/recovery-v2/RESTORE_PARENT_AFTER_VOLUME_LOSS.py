"""Restore the frozen parent bytes again after a new temporary-volume loss."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
p=ROOT.parent/'RESTORE_PARENT.py';raw=p.read_bytes()
assert len(raw)==6790 and hashlib.sha256(raw).hexdigest()=='c92a064aee6c1bcc3eb3bba9a09afabac50870c2c9ee2d7959abc085ebb56647'
ns=dict(__name__='fixed_parent_restoration_after_second_volume_loss',__file__=str(p))
exec(compile(raw,str(p),'exec'),ns);ns['ROOT']=ROOT;ns['main']()
