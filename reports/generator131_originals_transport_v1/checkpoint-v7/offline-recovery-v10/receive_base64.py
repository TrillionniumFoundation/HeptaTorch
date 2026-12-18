#!/usr/bin/env python3
"""Receive a declared whole Git base64 payload over a non-echoing local PTY."""
import argparse,base64,hashlib,json,os,stat,sys,termios,tty
from pathlib import Path

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--bytes',type=int,required=True)
    p.add_argument('--encoded-bytes',type=int,required=True)
    p.add_argument('--sha256',required=True)
    p.add_argument('--git-sha',required=True)
    a=p.parse_args()
    assert a.output.is_absolute() and a.output.resolve()==a.output and not a.output.exists()
    assert a.encoded_bytes==4*((a.bytes+2)//3)
    assert a.bytes>=0 and len(a.sha256)==64 and len(a.git_sha)==40
    old=termios.tcgetattr(sys.stdin.fileno())
    tty.setraw(sys.stdin.fileno())
    try:
        sha=hashlib.sha256();git=hashlib.sha1(b'blob '+str(a.bytes).encode()+b'\0')
        received=0;written=0;carry=b''
        with a.output.open('xb') as f:
            os.chmod(a.output,0o600)
            os.write(sys.stdout.fileno(),b'READY_BASE64_NO_ECHO\n')
            while received<a.encoded_bytes:
                block=os.read(sys.stdin.fileno(),min(65536,a.encoded_bytes-received))
                if not block:raise EOFError('incomplete declared base64 payload')
                received+=len(block);carry+=block
                count=(len(carry)//4)*4
                if count:
                    decoded=base64.b64decode(carry[:count],validate=True)
                    carry=carry[count:];f.write(decoded);sha.update(decoded);git.update(decoded);written+=len(decoded)
            assert not carry and written==a.bytes and sha.hexdigest()==a.sha256 and git.hexdigest()==a.git_sha
            f.flush();os.fsync(f.fileno())
        s=a.output.stat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_size==a.bytes
        result=dict(status='PASS_COMPLETE_DECLARED_GIT_BINARY_BYTES',path=str(a.output),bytes=written,
                    sha256=sha.hexdigest(),git_sha=git.hexdigest(),encoded_bytes=received,mode=stat.S_IMODE(s.st_mode))
        os.write(sys.stdout.fileno(),(json.dumps(result,sort_keys=True)+'\n').encode())
    finally:
        termios.tcsetattr(sys.stdin.fileno(),termios.TCSANOW,old)

if __name__=='__main__':main()
