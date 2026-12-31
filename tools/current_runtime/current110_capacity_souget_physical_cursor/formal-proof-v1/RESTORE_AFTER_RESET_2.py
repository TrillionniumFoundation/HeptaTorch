"""Restore the exact already-reviewed capsule bytes after a temporary-volume reset."""
from pathlib import Path
import hashlib,importlib.util,json
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=ROOT/'RESTORE_FIXED_SOURCE_AND_NATIVE.py';b=p.read_bytes()
 assert pin(b)==dict(bytes=3665,sha256=hashlib.sha256(b).hexdigest())
 spec=importlib.util.spec_from_file_location('fixed_source_native_restore',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 new=ROOT/'restoration-after-reset-2';new.mkdir()
 (new/'ROOT_SOURCE_DELIVERY_LEDGER.json').write_bytes((ROOT/'ROOT_SOURCE_DELIVERY_LEDGER.json').read_bytes())
 m.ROOT=new;m.main()
if __name__=='__main__':main()
