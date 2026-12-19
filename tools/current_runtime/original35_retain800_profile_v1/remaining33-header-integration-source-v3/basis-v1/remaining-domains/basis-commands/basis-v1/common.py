"""Small original source-proof utilities."""
import hashlib
def need(x,message):
    if not x:raise ValueError(message)

def sha(b):return hashlib.sha256(b).hexdigest()
