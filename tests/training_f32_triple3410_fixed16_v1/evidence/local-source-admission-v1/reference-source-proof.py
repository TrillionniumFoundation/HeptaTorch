"""Admit this complete reference30 capsule before any Torch import."""
import hashlib,importlib.util
from pathlib import Path
CHECK={'bytes': 6475, 'sha256': 'c30a2d1c71fc9816e4f42534e3daa4b1b31ea10f3b709144ca09c86c6c6c00b1'}
DEFINITION={'bytes': 6293, 'sha256': 'f170a295d68130c319a0fdb5f87b189bcbbcae59b22faecd2a51a1348e0e0111'}
def verify(root):
 root=Path(root);code=root.parent/"code"
 for name,wanted in (("check.py",CHECK),("definition.json",DEFINITION)):
  p=code/name
  if not p.is_file() or p.is_symlink() or p.stat().st_nlink!=1:raise ValueError("ordinary pinned reference gate")
  raw=p.read_bytes()
  if dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())!=wanted:raise ValueError("whole pinned reference gate")
 spec=importlib.util.spec_from_file_location("whole_triple_reference_gate",code/"check.py")
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 return m.verify(root)
