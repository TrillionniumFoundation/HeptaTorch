from pathlib import Path
import ast,base64,hashlib,importlib.util,json,re,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";P=B/"integrated-retaintrue-math1300-draft-v1/source-v1"
Q=T/"tensor_typed_detach_v1";O=B/"typed-detach1300-draft-v1/source-v1"
PARENT="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79";BUILD="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
WATCH={}
PAYLOAD={"project.py":"ZnJvbSBwYXRobGliIGltcG9ydCBQYXRoCmltcG9ydCBoYXNobGliLGpzb24scmUsc3RhdApIRVJFPVBhdGgoX19maWxlX18pLnJlc29sdmUoKS5wYXJlbnQKUEFSRU5UPVBhdGgoIi9ob21lL3FxL2hlcHRhdG9yY2gtd29yay8yMDI2MTIxMC05NmJlNGIyZC9pbnRlZ3JhdGVkLXJldGFpbnRydWUtbWF0aDEzMDAtZHJhZnQtdjEvc291cmNlLXYxL2FnZ3JlZ2F0ZS5oZXB0YSIpClBBUkVOVF9TSEE9IjNiNzQ3YTQ1NzVhMTQ4MDlhNDMwMjVjZWFmYTNiODczMzBhOWI2MGJkOTNlYTMxNmY0OTNhZjA5MDFjYjlkNzkiCkJFRk9SRV9TSEE9Ijg1Y2ZlZDMzYWYzMDZhNjY2ODIyYjE5NTRkY2ZkMTI1YWJiOWM5ZmRkMzhmMjlhZDJmMGZmMDkzY2IzZWZhMTAiCkNIQU5HRUQ9KCJjb21tYW5kX2FyZ3VtZW50IiwpO0FEREVEPSgpCmRlZiBzaGEocmF3KTpyZXR1cm4gaGFzaGxpYi5zaGEyNTYocmF3KS5oZXhkaWdlc3QoKQpkZWYgbmVlZChvayxtc2cpOgogaWYgbm90IG9rOnJhaXNlIFZhbHVlRXJyb3IobXNnKQpkZWYgcmVhZChwYXRoLHBpbj1Ob25lKToKIHBhdGg9UGF0aChwYXRoKTthPXBhdGgubHN0YXQoKTtyYXc9cGF0aC5yZWFkX2J5dGVzKCk7ej1wYXRoLmxzdGF0KCkKIHNpZz1sYW1iZGEgeDooeC5zdF9kZXYseC5zdF9pbm8seC5zdF9tb2RlLHguc3RfbmxpbmsseC5zdF9zaXplLHguc3RfbXRpbWVfbnMseC5zdF9jdGltZV9ucykKIG5lZWQocGF0aC5pc19hYnNvbHV0ZSgpIGFuZCBwYXRoLnJlc29sdmUoc3RyaWN0PVRydWUpPT1wYXRoIGFuZCBzdGF0LlNfSVNSRUcoYS5zdF9tb2RlKWFuZCBhLnN0X25saW5rPT0xIGFuZCBzaWcoYSk9PXNpZyh6KWFuZCBsZW4ocmF3KT09YS5zdF9zaXplLCJjb21wbGV0ZSBzdGFibGUgb3JpZ2luYWwgZmlsZSIpCiBuZWVkKHBpbiBpcyBOb25lIG9yIHNoYShyYXcpPT1waW4sIndob2xlIHBpbm5lZCBvcmlnaW5hbCIpO3JldHVybiByYXcKZGVmIGJvZGllcyhyYXcpOgogcm93cz1saXN0KHJlLmZpbmRpdGVyKHJiIl5mbiAoXHcrKVwoLio/XmVuZFxuIixyYXcscmUuTXxyZS5TKSk7b3V0PXttWzFdLmRlY29kZSgpOm1bMF1mb3IgbSBpbiByb3dzfQogbmVlZChsZW4ocm93cyk9PWxlbihvdXQpLCJ1bmlxdWUgY29tcGxldGUgc291cmNlIGJvZGllcyIpO3JldHVybiBvdXQKZGVmIG9uY2UocmF3LGJlZm9yZSxhZnRlcik6CiBuZWVkKHJhdy5jb3VudChiZWZvcmUpPT0xLCJvbmUgd2hvbGUgaW1tdXRhYmxlIHNvdXJjZSBvY2N1cnJlbmNlIik7cmV0dXJuIHJhdy5yZXBsYWNlKGJlZm9yZSxhZnRlciwxKQpkZWYgY29uc3RydWN0KHBhcmVudCk6CiBuZWVkKHNoYShwYXJlbnQpPT1QQVJFTlRfU0hBLCJmdWxsM2IgcGFyZW50Iik7b2xkPWJvZGllcyhwYXJlbnQpO25lZWQobGVuKG9sZCk9PTEzMDAsImNvbXBsZXRlMTMwMCBwYXJlbnQiKQogbmVlZChzaGEob2xkWyJjb21tYW5kX2FyZ3VtZW50Il0pPT1CRUZPUkVfU0hBLCJlbnRpcmUgb2xkIHB1YmxpYyBhcmd1bWVudCBnYXRlIikKIGJvZHk9cmVhZChIRVJFLyJjb21tYW5kX2FyZ3VtZW50LmhlcHRhIik7bmVlZChzZXQoYm9kaWVzKGJvZHkpKT09c2V0KENIQU5HRUQpLCJvbmUgY29tcGxldGUgbmV3IGJvZHkiKQogcmF3PW9uY2UocGFyZW50LG9sZFsiY29tbWFuZF9hcmd1bWVudCJdLGJvZHkpO25ldz1ib2RpZXMocmF3KQogbmVlZChzZXQobmV3KT09c2V0KG9sZCkgYW5kIHtuIGZvciBuIGluIG9sZCBpZiBvbGRbbl0hPW5ld1tuXX09PXNldChDSEFOR0VEKSwiZXhhY3QgZGVjbGFyZWQgb25lIGNoYW5nZWQ7MTI5OSBjb21wbGV0ZSB1bmNoYW5nZWQiKQogcmV0dXJuIHJhdwpkZWYgcmVjb3Zlcl9wYXJlbnQocmF3KToKIHBhcmVudD1yZWFkKFBBUkVOVCxQQVJFTlRfU0hBKTtuZWVkKHJhdz09Y29uc3RydWN0KHBhcmVudCksImV4YWN0IGNvbXBsZXRlIHR5cGVkIGRldGFjaCBjYW5kaWRhdGUiKQogb2xkLG5ldz1ib2RpZXMocGFyZW50KSxib2RpZXMocmF3KTtyZXN0b3JlZD1vbmNlKHJhdyxuZXdbImNvbW1hbmRfYXJndW1lbnQiXSxvbGRbImNvbW1hbmRfYXJndW1lbnQiXSkKIG5lZWQocmVzdG9yZWQ9PXBhcmVudCwiY29tcGxldGUxMzAwIHBhcmVudCBleGFjdCBieXRlcyIpO3JldHVybiByZXN0b3JlZApkZWYgdmVyaWZ5X2lucHV0cygpOgogcmF3PXJlYWQoSEVSRS8ic291cmNlLWNvbnRyYWN0Lmpzb24iKTtvYmo9anNvbi5sb2FkcyhyYXcpCiBuZWVkKG9ialsic2NoZW1hIl09PSJoZXB0YXRvcmNoLnB1YmxpYy10eXBlZC1kZXRhY2guc291cmNlLnYxIiBhbmQgb2JqWyJmdW5jdGlvbnMiXT09MTMwMCBhbmQgb2JqWyJwYXJlbnRfc291cmNlX3NoYTI1NiJdPT1QQVJFTlRfU0hBLCJzb3VyY2UgY29udHJhY3QiKQogbmVlZChvYmpbImNoYW5nZWQiXT09bGlzdChDSEFOR0VEKWFuZCBvYmpbImFkZGVkIl09PVtdYW5kIG9ialsibmF0aXZlX3F1YWxpZmljYXRpb25fdHJhbnNmZXJyZWQiXWlzIEZhbHNlLCJvbmUgZGVjbGFyZWQgc291cmNlIGV4dGVuc2lvbiBvbmx5IikKIGlucHV0cz17UEFSRU5UOnJlYWQoUEFSRU5ULFBBUkVOVF9TSEEpLEhFUkUvInNvdXJjZS1jb250cmFjdC5qc29uIjpyYXd9CiBmb3IgbmFtZSxoIGluIG9ialsibG9jYWxfaW5wdXRzIl0uaXRlbXMoKToKICBwPVBhdGgobmFtZSk7bmVlZChub3QgcC5pc19hYnNvbHV0ZSgpIGFuZCAiLi4ibm90IGluIHAucGFydHMgYW5kIHN0cihwKT09bmFtZSwiY2Fub25pY2FsIGxvY2FsIG5hbWUiKTtpbnB1dHNbSEVSRS9wXT1yZWFkKEhFUkUvcCxoKQogZm9yIHJvdyBpbiBvYmpbImV2aWRlbmNlX2lucHV0cyJdOmlucHV0c1tQYXRoKHJvd1sicGF0aCJdKV09cmVhZChQYXRoKHJvd1sicGF0aCJdKSxyb3dbInNoYTI1NiJdKQogcmV0dXJuIGlucHV0cwpkZWYgdmVyaWZ5X3NvdXJjZShyYXcsYmluZD1Ob25lKToKIGlucHV0cz12ZXJpZnlfaW5wdXRzKCk7b2JqPWpzb24ubG9hZHMoaW5wdXRzW0hFUkUvInNvdXJjZS1jb250cmFjdC5qc29uIl0pO25lZWQoc2hhKHJhdyk9PW9ialsic291cmNlX3NoYTI1NiJdLCJleGFjdCBmcm96ZW4gc291cmNlIikKIHBhcmVudD1yZWNvdmVyX3BhcmVudChyYXcpCiBpZiBiaW5kOgogIGZvciBwYXRoLGRhdGEgaW4gaW5wdXRzLml0ZW1zKCk6bmVlZChiaW5kKHBhdGgsc2hhKGRhdGEpKT09ZGF0YSwiY29tcGxldGUgYWN0dWFsIHNvdXJjZSBiaW5kaW5nIikKIGZvciBwYXRoLGRhdGEgaW4gaW5wdXRzLml0ZW1zKCk6bmVlZChyZWFkKHBhdGgsc2hhKGRhdGEpKT09ZGF0YSwiYWxsIGlucHV0cyB1bmNoYW5nZWQiKQogcmV0dXJuIGRpY3Qoc291cmNlX3NoYTI1Nj1zaGEocmF3KSxmdW5jdGlvbnM9MTMwMCxwYXJlbnRfc291cmNlX3NoYTI1Nj1zaGEocGFyZW50KSx3aG9sZV9wYXJlbnRfYnl0ZV9pbnZlcnNlPVRydWUsY2hhbmdlZD1saXN0KENIQU5HRUQpLGFkZGVkPVtdLG5hdGl2ZV9xdWFsaWZpY2F0aW9uX3RyYW5zZmVycmVkPUZhbHNlLGZ1bGxfdXBzdHJlYW1fY29udHJhY3RfcXVhbGlmaWVkPUZhbHNlKQo=","command_argument.hepta":"Zm4gY29tbWFuZF9hcmd1bWVudCh2MDptdXRidWYsdjE6dTY0LHYyOnU2NCx2Mzp1NjQpIC0+ICh1NjQpIGVmZmVjdHMocmVhZCx3cml0ZSx0cmFwKSBlbnRyeShiMCkKYmxvY2sgYjAodjA6bXV0YnVmLHYxOnU2NCx2Mjp1NjQsdjM6dTY0KQogIHY0OnU2NCA9IGNhbGwodjAsdjEsdjIsdjMpIHsiZnVuY3Rpb24iOiJzY2FsYXJfcHJldmlvdXNfY29tbWFuZF9hcmd1bWVudCJ9CiAgdjU6dTY0ID0gY29uc3QoKSB7InZhbHVlIjowfQogIHY2OnU2NCA9IGNvbnN0KCkgeyJ2YWx1ZSI6MX0KICB2Nzpib29sID0gY29tcGFyZS5lcSh2Mix2NikKICB2ODp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjE2NTQ1NzQyNjgzODR9CiAgdjk6dTY0ID0gc2VsZWN0KHY3LHY4LHY1KQogIHYxMDp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjJ9CiAgdjExOmJvb2wgPSBjb21wYXJlLmVxKHYyLHYxMCkKICB2MTI6dTY0ID0gY29uc3QoKSB7InZhbHVlIjo1MzE3NDI3MjYwfQogIHYxMzp1NjQgPSBzZWxlY3QodjExLHYxMix2OSkKICB2MTQ6dTY0ID0gY29uc3QoKSB7InZhbHVlIjozfQogIHYxNTpib29sID0gY29tcGFyZS5lcSh2Mix2MTQpCiAgdjE2OnU2NCA9IGNvbnN0KCkgeyJ2YWx1ZSI6MzM1NTc3MDkyfQogIHYxNzp1NjQgPSBzZWxlY3QodjE1LHYxNix2MTMpCiAgdjE4OnU2NCA9IGNvbnN0KCkgeyJ2YWx1ZSI6NjR9CiAgdjE5OmJvb2wgPSBjb21wYXJlLmx0KHYxLHYxOCkKICBicmFuY2ggdjE5IGIxKHYwLHYxLHY0LHYxNykgYjIodjAsdjEsdjQsdjE5KQpibG9jayBiMSh2MjA6bXV0YnVmLHYyMTp1NjQsdjI0OnU2NCx2MjU6dTY0KQogIHYzNDp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjF9CiAgdjM1OnU2NCA9IGludC5zaGwuY2hlY2tlZCh2MzQsdjIxKQogIHYzNjp1NjQgPSBiaXQuYW5kKHYyNSx2MzUpCiAgdjM3OnU2NCA9IGNvbnN0KCkgeyJ2YWx1ZSI6MH0KICB2Mzg6Ym9vbCA9IGNvbXBhcmUubmUodjM2LHYzNykKICBqdW1wIGIyKHYyMCx2MjEsdjI0LHYzOCkKYmxvY2sgYjIodjI3Om11dGJ1Zix2Mjg6dTY0LHYzMTp1NjQsdjMzOmJvb2wpCiAgYnJhbmNoIHYzMyBiMyh2MjcsdjI4LHYzMSkgYjQodjI3LHYyOCx2MzEsdjMzKQpibG9jayBiMyh2Mzk6bXV0YnVmLHY0MDp1NjQsdjQzOnU2NCkKICB2NTM6dTY0ID0gY29uc3QoKSB7InZhbHVlIjowfQogIHY1NDpib29sID0gY29tcGFyZS5uZSh2NDMsdjUzKQogIGp1bXAgYjQodjM5LHY0MCx2NDMsdjU0KQpibG9jayBiNCh2NDY6bXV0YnVmLHY0Nzp1NjQsdjUwOnU2NCx2NTI6Ym9vbCkKICBicmFuY2ggdjUyIGI1KHY0Nix2NDcsdjUwKSBiNih2NDYsdjQ3LHY1MCx2NTIpCmJsb2NrIGI1KHY1NTptdXRidWYsdjU2OnU2NCx2NTk6dTY0KQogIHY2OTp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjB9CiAgdjcwOnU2NCA9IGNhbGwodjU1LHY2OSkgeyJmdW5jdGlvbiI6ImdldHcifQogIHY3MTpib29sID0gY29tcGFyZS5lcSh2NzAsdjY5KQogIGp1bXAgYjYodjU1LHY1Nix2NTksdjcxKQpibG9jayBiNih2NjI6bXV0YnVmLHY2Mzp1NjQsdjY2OnU2NCx2Njg6Ym9vbCkKICBicmFuY2ggdjY4IGI3KHY2Mix2NjMsdjY2KSBiMTModjYyLHY2NikKYmxvY2sgYjcodjcyOm11dGJ1Zix2NzM6dTY0LHY3Njp1NjQpCiAgdjg0OnU2NCA9IGNhbGwodjcyLHY3NikgeyJmdW5jdGlvbiI6InRlbnNvcl9kdHlwZSJ9CiAgdjg1OnU2NCA9IGNvbnN0KCkgeyJ2YWx1ZSI6M30KICB2MTIyOnU2NCA9IGNvbnN0KCkgeyJ2YWx1ZSI6NH0KICB2MTIzOmJvb2wgPSBjb21wYXJlLmVxKHY4NCx2MTIyKQogIHYxMjQ6dTY0ID0gY29uc3QoKSB7InZhbHVlIjoyfQogIHYxMjU6Ym9vbCA9IGNvbXBhcmUubmUodjczLHYxMjQpCiAgdjEyNjp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjEyfQogIHYxMjc6Ym9vbCA9IGNvbXBhcmUubmUodjczLHYxMjYpCiAgdjEyODp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjEzfQogIHYxMjk6Ym9vbCA9IGNvbXBhcmUubmUodjczLHYxMjgpCiAgdjEzMDpib29sID0gYm9vbC5hbmQodjEyNSx2MTI3KQogIHYxMzE6Ym9vbCA9IGJvb2wuYW5kKHYxMzAsdjEyOSkKICB3aWRlX3VuYXJ5X29wY29kZTp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjN9CiAgd2lkZV9ub3RfdW5hcnk6Ym9vbCA9IGNvbXBhcmUubmUodjczLHdpZGVfdW5hcnlfb3Bjb2RlKQogIHdpZGVfbm90X2FkbWl0dGVkOmJvb2wgPSBib29sLmFuZCh2MTMxLHdpZGVfbm90X3VuYXJ5KQogIHYxMzI6Ym9vbCA9IGJvb2wuYW5kKHYxMjMsd2lkZV9ub3RfYWRtaXR0ZWQpCiAgdjEzMzpib29sID0gY29tcGFyZS5lcSh2ODQsdjg1KQogIHY4Njpib29sID0gYm9vbC5vcih2MTMzLHYxMzIpCiAgdjEzNDp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjV9CiAgdjEzNTp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjZ9CiAgdjEzNjpib29sID0gY29tcGFyZS5lcSh2ODQsdjEzNCkKICB2MTM3OmJvb2wgPSBjb21wYXJlLmVxKHY4NCx2MTM1KQogIHYxMzg6Ym9vbCA9IGJvb2wub3IodjEzNix2MTM3KQogIHYxMzk6Ym9vbCA9IGJvb2wuYW5kKHYxMjcsdjEyOSkKICBoYWxmX29wZXJhdGlvbjpib29sID0gYm9vbC5hbmQodjEzOSx2MTI1KQogIGhhbGZfdW5hcnlfb3Bjb2RlOnU2NCA9IGNvbnN0KCkgeyJ2YWx1ZSI6M30KICBoYWxmX25vdF91bmFyeTpib29sID0gY29tcGFyZS5uZSh2NzMsaGFsZl91bmFyeV9vcGNvZGUpCiAgaGFsZl9ub3RfYXJpdGhtZXRpYzpib29sID0gYm9vbC5hbmQoaGFsZl9vcGVyYXRpb24saGFsZl9ub3RfdW5hcnkpCiAgdjE0MDpib29sID0gYm9vbC5hbmQodjEzOCxoYWxmX25vdF9hcml0aG1ldGljKQogIHYxNDE6Ym9vbCA9IGJvb2wub3Iodjg2LHYxNDApCiAgdHlwZWRfZGV0YWNoX29wY29kZTp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjE5fQogIHR5cGVkX2RldGFjaF9zZWxlY3RlZF9vcGNvZGU6Ym9vbCA9IGNvbXBhcmUuZXEodjczLHR5cGVkX2RldGFjaF9vcGNvZGUpCiAgdHlwZWRfZGV0YWNoX3NlbGVjdGVkX2R0eXBlOmJvb2wgPSBib29sLm9yKHYxMjMsdjEzOCkKICB0eXBlZF9kZXRhY2hfcGVybWl0dGVkOmJvb2wgPSBib29sLmFuZCh0eXBlZF9kZXRhY2hfc2VsZWN0ZWRfb3Bjb2RlLHR5cGVkX2RldGFjaF9zZWxlY3RlZF9kdHlwZSkKICB0eXBlZF9kZXRhY2hfbm90X3Blcm1pdHRlZDpib29sID0gYm9vbC5ub3QodHlwZWRfZGV0YWNoX3Blcm1pdHRlZCkKICB0eXBlZF9kZXRhY2hfZW5mb3JjZTpib29sID0gYm9vbC5hbmQodjE0MSx0eXBlZF9kZXRhY2hfbm90X3Blcm1pdHRlZCkKICBicmFuY2ggdHlwZWRfZGV0YWNoX2VuZm9yY2UgYjkodjcyLHY3Myx2NzYpIGIxMCh2NzIsdjc2LHR5cGVkX2RldGFjaF9lbmZvcmNlKQpibG9jayBiOSh2ODc6bXV0YnVmLHY4ODp1NjQsdjkxOnU2NCkKICB2MTAxOnU2NCA9IGNvbnN0KCkgeyJ2YWx1ZSI6MTN9CiAgdjEwMjpib29sID0gY29tcGFyZS5uZSh2ODgsdjEwMSkKICBqdW1wIGIxMCh2ODcsdjkxLHYxMDIpCmJsb2NrIGIxMCh2OTQ6bXV0YnVmLHY5ODp1NjQsdjEwMDpib29sKQogIGJyYW5jaCB2MTAwIGIxMSh2OTQpIGIxMyh2OTQsdjk4KQpibG9jayBiMTEodjEwMzptdXRidWYpCiAgdjExNTp1NjQgPSBjb25zdCgpIHsidmFsdWUiOjd9CiAgdjExNjp1NjQgPSBjYWxsKHYxMDMsdjExNSkgeyJmdW5jdGlvbiI6InRlcnJvciJ9CiAgcmV0KHYxMTYpCmJsb2NrIGIxMyh2MTE3Om11dGJ1Zix2MTIxOnU2NCkKICByZXQodjEyMSkKZW5kCg=="}
EDIT_BEFORE=base64.b64decode("ICBicmFuY2ggdjE0MSBiOSh2NzIsdjczLHY3NikgYjEwKHY3Mix2NzYsdjE0MSkK")
EDIT_AFTER=base64.b64decode("ICB0eXBlZF9kZXRhY2hfb3Bjb2RlOnU2NCA9IGNvbnN0KCkgeyJ2YWx1ZSI6MTl9CiAgdHlwZWRfZGV0YWNoX3NlbGVjdGVkX29wY29kZTpib29sID0gY29tcGFyZS5lcSh2NzMsdHlwZWRfZGV0YWNoX29wY29kZSkKICB0eXBlZF9kZXRhY2hfc2VsZWN0ZWRfZHR5cGU6Ym9vbCA9IGJvb2wub3IodjEyMyx2MTM4KQogIHR5cGVkX2RldGFjaF9wZXJtaXR0ZWQ6Ym9vbCA9IGJvb2wuYW5kKHR5cGVkX2RldGFjaF9zZWxlY3RlZF9vcGNvZGUsdHlwZWRfZGV0YWNoX3NlbGVjdGVkX2R0eXBlKQogIHR5cGVkX2RldGFjaF9ub3RfcGVybWl0dGVkOmJvb2wgPSBib29sLm5vdCh0eXBlZF9kZXRhY2hfcGVybWl0dGVkKQogIHR5cGVkX2RldGFjaF9lbmZvcmNlOmJvb2wgPSBib29sLmFuZCh2MTQxLHR5cGVkX2RldGFjaF9ub3RfcGVybWl0dGVkKQogIGJyYW5jaCB0eXBlZF9kZXRhY2hfZW5mb3JjZSBiOSh2NzIsdjczLHY3NikgYjEwKHY3Mix2NzYsdHlwZWRfZGV0YWNoX2VuZm9yY2UpCg==")

def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and sig(a)==sig(z) and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"stable bound entire input "+str(path))
 need(path not in WATCH or WATCH[path]==raw,"one complete identity");WATCH[path]=raw;return raw
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 return dict(path=str(path),bytes=len(raw),sha256=sha(raw))
def emit(name,raw):return write(O/name,raw)
def js(name,x):return emit(name,enc(x))
def load(path,pin,name):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def once(raw,a,b):
 need(raw.count(a)==1,"one exact full-body edit");return raw.replace(a,b,1)
def main():
 start=time.monotonic();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated source interpreter")
 O.mkdir(parents=True,exist_ok=False);read(Path(__file__).resolve())
 for name,value in PAYLOAD.items():
  data=base64.b64decode(value,validate=True);write(Q/name,data)
  if name.endswith(".py"):compile(data,str(Q/name),"exec",dont_inherit=True,optimize=0)
 project=load(Q/"project.py",sha(base64.b64decode(PAYLOAD["project.py"])),"typed_detach_project")
 parent=read(P/"aggregate.hepta",PARENT);candidate=project.construct(parent);old,new=project.bodies(parent),project.bodies(candidate)
 need(project.recover_parent(candidate)==parent and len(new)==1300,"complete parent inverse")
 need(once(old["command_argument"],EDIT_BEFORE,EDIT_AFTER)==new["command_argument"],"only complete exact guarded branch changed")
 need(once(new["command_argument"],EDIT_AFTER,EDIT_BEFORE)==old["command_argument"],"entire old body restored")
 need(sha(old["command_argument"])=="85cfed33af306a666822b1954dcfd125abb9c9fdd38f29ad2f0ff093cb3efa10","complete old current typed argument gate")
 ancestry=load(B/"continuation-inputs/derive-retaintrue-math1300-source-v1.py","5def558403a43a50f7dccbf58fc8d961a1788381212089068565a01dcd88b951","typed_detach_complete_parent")
 chain=ancestry.verify_complete_ancestry(parent,read)
 for path,data in list(ancestry.g.WATCH.items()):need(read(path,sha(data))==data,"all actual full ancestry inputs")
 ancestry_rows=[]
 def preserve(x):
  if isinstance(x,bytes):
   row=emit("ancestry-bytes/%04d.hepta"%len(ancestry_rows),x);ancestry_rows.append(row);return row
  if isinstance(x,dict):return{k:preserve(v)for k,v in x.items()}
  if isinstance(x,list):return[preserve(v)for v in x]
  return x
 js("complete-parent-ancestry.json",preserve(chain))
 build=load(P/"build.py",BUILD,"typed_detach_original_builder")
 alpha=load(T/"integrated_activation1119_ssa/alpha.py","0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80","typed_detach_original_ssa")
 provider=load(T/"integrated_activation1119_ssa/project.py","94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53","typed_detach_original_abi")
 parsed=build.parse_source(candidate);need(parsed["definitions"]==new and parsed["functions"]==1300 and build.LIMITS["parameters"]==16,"complete original parser")
 support={};sigs=provider.signatures(new,support)
 for path,data in support.items():need(read(path,sha(data))==data,"all actual support inputs")
 owners=read(P/"owners.hepta",build.SUPPORT["owners"]);rng=read(T/"source/units/rng03.hepta",build.SUPPORT["rng03"])
 for data in(owners,rng):
  for name,(params,results,effects)in build.parse_source(data,unit=True)["signatures"].items():
   sig=tuple(v.decode()for v in params),tuple(v.decode()for v in results);need(name not in sigs or sigs[name]==sig,"complete external signatures");sigs[name]=sig
 audits=[]
 for name,body in new.items():
  alpha.audit(body,sigs,True);x=alpha.parse(body,sigs);maximum=max(len(b["parameters"])for b in x["blocks"]);need(maximum<=16,"unchanged block parameter bound")
  audits.append(dict(name=name,bytes=len(body),sha256=sha(body),blocks=len(x["blocks"]),maximum_block_parameters=maximum))
 partition=load(T/"partition.py","72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4","typed_detach_original_partition")
 need(partition.build.LIMITS==build.LIMITS,"original partition limits");partition.build=build
 units=partition.partition(candidate,rng,owners,"typed_detach1300")
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="typed-detach1300-v1",runtime=dict(path="runtime.hepta",sha256=sha(candidate),**{k:parsed[k]for k in("functions","blocks","instructions")}),units=[])
 emit("partition/runtime.hepta",candidate)
 for name,data in units:
  path="units/"+name+".hepta";emit("partition/"+path,data);manifest["units"].append(dict(name=name,path=path,sha256=sha(data)))
 js("partition/manifest.json",manifest);_,_,summary=build.check_sources(manifest,O/"partition",read)
 need(len(units)==26,"same original26 physical partition count")
 emit("aggregate.hepta",candidate);emit("complete-parent.hepta",parent);emit("build.py",read(P/"build.py",BUILD));emit("owners.hepta",owners)
 emit("step_impl.hepta",read(P/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"))
 emit("before/command_argument.hepta",old["command_argument"]);emit("after/command_argument.hepta",new["command_argument"])
 unchanged_chain=("scalar_previous_command_argument","public_node","public_f32","descriptor","typed_descriptor","scalar_previous_typed_descriptor","detach","bind_alias","publish_tensor","finish_command","typed_fill","view_previous_typed_command")
 chain_rows=[]
 for name in unchanged_chain:
  need(new[name]==old[name],"actual untouched detach/Owner lifetime chain")
  chain_rows.append(emit("unchanged-chain/"+name+".hepta",new[name]))
 derivation=dict(parent_path=str(P/"aggregate.hepta"),parent_sha256=PARENT,source_sha256=sha(candidate),functions=1300,
  changed_functions=[dict(name="command_argument",before=old["command_argument"].decode(),after=new["command_argument"].decode(),before_sha256=sha(old["command_argument"]),after_sha256=sha(new["command_argument"]),edits=[dict(before=EDIT_BEFORE.decode(),after=EDIT_AFTER.decode(),count=1)])],
  added_functions=[],whole_parent_byte_inverse=True,unchanged_complete_functions=1299,unchanged=[dict(name=n,bytes=len(old[n]),sha256=sha(old[n]))for n in old if n!="command_argument"],
  original_math_autograd_saved_version_owner_and_detach_bodies_unchanged=True,complete_unchanged_detach_chain=chain_rows)
 js("whole-source-derivation.json",derivation);js("all-function-ssa.json",dict(source_sha256=sha(candidate),functions=1300,audits=audits))
 evidence=[]
 for path,pin in [
 (B/"is-contiguous-native-draft-v1/detach-fixture-native-probe-v1/report.json","c41f15f75e0cdbb832d47852942013c91967ee88b38a894033f2076eabf3bffe"),
 (B/"is-contiguous-native-draft-v1/detach-fixture-native-probe-v1/actual-authority-raw-v1.json","ff28d81090e60ff3d10c63404fa2d8c070382edc58ecc90c480b044ac376cfed"),
 (B/"is-contiguous-native-draft-v1/qualification-v1/actual-authority-raw-v1.json","a2a14acda3cc9107872779178b4eac0447461f9b9f738675794f9c2e3d75fde2")]:
  data=read(path,pin);evidence.append(dict(path=str(path),bytes=len(data),sha256=sha(data)))
 contract=dict(schema="heptatorch.public-typed-detach.source.v1",source_sha256=sha(candidate),parent_source_sha256=PARENT,functions=1300,changed=["command_argument"],added=[],
  local_inputs={name:sha(read(Q/name))for name in PAYLOAD},evidence_inputs=evidence,
  existing_wire_opcode=19,extended_public_dtypes=[4,5,6],previous_public_dtypes=[0,1,2],private_dtype3_still_rejected=True,
  original_public_handle_resolution_and_error_priority_unchanged=True,original_complete_detach_descriptor_bind_alias_unchanged=True,
  tensor_storage_version_grad_arithmetic_implementation_unchanged=True,native_qualification_transferred=False,full_upstream_contract_qualified=False)
 write(Q/"source-contract.json",enc(contract));proof=project.verify_source(candidate,read)
 variants=[("restore-parent",parent)]
 badbody=new["command_argument"]
 edits=[
 ("wrong-opcode18",b'typed_detach_opcode:u64 = const() {"value":19}',b'typed_detach_opcode:u64 = const() {"value":18}'),
 ("admit-private3",b"typed_detach_selected_dtype:bool = bool.or(v123,v138)",b"typed_detach_selected_dtype:bool = bool.or(v133,v138)"),
 ("omit-half",b"typed_detach_selected_dtype:bool = bool.or(v123,v138)",b"typed_detach_selected_dtype:bool = bool.or(v123,v123)"),
 ("omit-f64",b"typed_detach_selected_dtype:bool = bool.or(v123,v138)",b"typed_detach_selected_dtype:bool = bool.or(v138,v138)"),
 ("admit-all-typed-ops",b"typed_detach_permitted:bool = bool.and(typed_detach_selected_opcode,typed_detach_selected_dtype)",b"typed_detach_permitted:bool = bool.or(typed_detach_selected_opcode,typed_detach_selected_dtype)"),
 ("drop-original-guard",b"typed_detach_enforce:bool = bool.and(v141,typed_detach_not_permitted)",b"typed_detach_enforce:bool = bool.and(typed_detach_permitted,typed_detach_not_permitted)"),
 ("change-handle-resolution",b'{"function":"scalar_previous_command_argument"}',b'{"function":"scalar_previous_data_alias"}')]
 for label,a,b in edits:variants.append((label,once(candidate,badbody,once(badbody,a,b))))
 variants.append(("change-unchanged-detach-version-alias",once(candidate,new["detach"],once(new["detach"],b'{"function":"bind_alias"}',b'{"function":"data_alias"}'))))
 refusals=[]
 for label,bad in variants:
  failures=[]
  for role,fn in(("verify_source",project.verify_source),("recover_parent",project.recover_parent)):
   try:fn(bad)
   except ValueError as e:failures.append(dict(role=role,error=str(e)))
   else:raise AssertionError("accepted modified source "+label)
  need(len(failures)==2,"complete identity controls");refusals.append(dict(label=label,bytes=len(bad),sha256=sha(bad),refusals=failures))
 js("source-controls.json",dict(status="PASS_COMPLETE_TYPED_DETACH_SOURCE_CONTROLS_ONLY",variants=len(variants),refusals=2*len(variants),controls=refusals,semantic_native_execution=False))
 for path,data in list(WATCH.items()):need(read(path,sha(data))==data,"complete before/after unchanged inputs")
 js("input-inventory.json",{str(p):dict(bytes=len(v),sha256=sha(v),mode=stat.S_IMODE(p.stat().st_mode))for p,v in WATCH.items()})
 report=dict(status="PASS_TYPED_DETACH_SOURCE_INVERSE_PARSER_SSA_PARTITION_ONLY",source_sha256=sha(candidate),parent_source_sha256=PARENT,functions=1300,
  changed_functions=["command_argument"],added_functions=[],unchanged_complete_functions=1299,whole_parent_byte_inverse=True,full_parent_ancestry_verified=True,
  blocks=parsed["blocks"],instructions=parsed["instructions"],physical_units=len(units),original_parameter_limit=16,source_variants=len(variants),source_refusals=2*len(variants),
  project_sha256=sha(read(Q/"project.py")),source_contract_sha256=sha(read(Q/"source-contract.json")),all_inputs_unchanged=True,source_proof=proof,partition_summary=summary,
  native_executed=False,compiler_executed=False,native_qualification_transferred=False,seconds=time.monotonic()-start)
 js("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():js("failure.json",dict(status="FAIL_TYPED_DETACH_SOURCE_ONLY",traceback=traceback.format_exc()))
  raise
