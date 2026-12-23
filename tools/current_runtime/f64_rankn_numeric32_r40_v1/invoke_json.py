"""Execute a pinned JSON-stdin controller using a pinned input file."""
import argparse,hashlib,io,json,sys
from pathlib import Path
def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--program",type=Path,required=True);p.add_argument("--program-sha256",required=True)
    p.add_argument("--input",type=Path,required=True);p.add_argument("--input-sha256",required=True)
    a=p.parse_args()
    code=a.program.read_bytes();data=a.input.read_bytes()
    assert hashlib.sha256(code).hexdigest()==a.program_sha256
    assert hashlib.sha256(data).hexdigest()==a.input_sha256
    json.loads(data)
    sys.stdin=io.StringIO(data.decode())
    exec(compile(code,str(a.program),"exec"),{"__file__":str(a.program),"__name__":"__main__"})
if __name__=="__main__":main()
