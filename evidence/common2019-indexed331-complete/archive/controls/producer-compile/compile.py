import sys,json,hashlib
s=sys.stdin.buffer.read();compile(s,"indexed331-archive-v2.py","exec",dont_inherit=True,optimize=0)
print(json.dumps({"status":"PASS_PYTHON_SOURCE_COMPILE","bytes":len(s),"sha256":hashlib.sha256(s).hexdigest()}),flush=True)
