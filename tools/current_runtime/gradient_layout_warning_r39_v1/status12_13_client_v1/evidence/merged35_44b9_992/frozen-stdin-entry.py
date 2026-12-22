import hashlib,io,json,sys
from pathlib import Path
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise RuntimeError("isolated unoptimized execution required")
driver=Path(sys.argv[1]);config=Path(sys.argv[2]);raw=driver.read_bytes()
if hashlib.sha256(raw).hexdigest()!=sys.argv[3]:raise ValueError("whole relocated driver differs")
sys.stdin=io.StringIO(config.read_text())
exec(compile(raw,str(driver),"exec"),{"__name__":"__main__","__file__":str(driver)})
