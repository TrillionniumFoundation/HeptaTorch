import json,os,sys
from pathlib import Path
Path(sys.argv[1]).write_text(json.dumps({"capability":os.environ.get("ATEN_CPU_CAPABILITY"),"orig_argv":sys.orig_argv,"isolated":sys.flags.isolated,"no_site":sys.flags.no_site,"dont_write_bytecode":sys.dont_write_bytecode,"torch_imported":"torch" in sys.modules},sort_keys=True)+"\n")
