import os,sys,runpy
os.umask(0o077)
os.umask(0o022)
sys.argv=['source-v2/check_source.py','--output','/workspace/scratch/d5c0a953b5f8/optimizer_successor_recovery_v2/local-source-gate-mode-v3/report.json']
runpy.run_path('/workspace/scratch/d5c0a953b5f8/optimizer_successor_recovery_v2/source-v2/check_source.py',run_name='__main__')
