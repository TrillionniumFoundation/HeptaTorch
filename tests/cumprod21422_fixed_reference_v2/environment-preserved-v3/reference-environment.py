from pathlib import Path
import os,sys
if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError('isolated pre-import environment bridge')
if sys.argv[1]!='/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12':raise ValueError('exact explicitly bound reference interpreter')
env=dict(PATH=os.defpath,LANG='C.UTF-8',LC_ALL='C.UTF-8',ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
os.execve(sys.argv[1],sys.argv[1:],env)
