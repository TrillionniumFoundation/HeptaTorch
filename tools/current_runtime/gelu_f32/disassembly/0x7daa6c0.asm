
/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so:     file format elf64-x86-64


Disassembly of section .text:

0000000007daa6c0 <_ZN2at6native4AVX211scalar_geluIfEET_S3_>:
     7daa6c0:	sub    $0x18,%rsp
     7daa6c4:	vmovaps %xmm0,%xmm1
     7daa6c8:	vmulss 0xace0f70(%rip),%xmm0,%xmm0        # 12a8b640 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1900>
     7daa6d0:	vmovss %xmm1,0xc(%rsp)
     7daa6d6:	call   fee320 <erff@plt>
     7daa6db:	vmovss 0xc(%rsp),%xmm1
     7daa6e1:	vmulss 0xace0b37(%rip),%xmm1,%xmm1        # 12a8b220 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x14e0>
     7daa6e9:	vaddss 0xacdfb6f(%rip),%xmm0,%xmm0        # 12a8a260 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x520>
     7daa6f1:	add    $0x18,%rsp
     7daa6f5:	vmulss %xmm0,%xmm1,%xmm0
     7daa6f9:	ret
     7daa6fa:	data16 data16 data16 data16 data16 cs nopw 0x0(%rax,%rax,1)
     7daa709:	add    %al,(%rax)
     7daa70b:	add    %al,(%rax)
     7daa70d:	add    %al,(%rax)
	...
