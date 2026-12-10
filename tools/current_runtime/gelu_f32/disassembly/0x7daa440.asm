
/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so:     file format elf64-x86-64


Disassembly of section .text:

0000000007daa440 <_ZN2at6native4AVX234scalar_gelu_approximated_with_tanhIfEET_S3_>:
     7daa440:	vmovaps %xmm0,%xmm1
     7daa444:	sub    $0x18,%rsp
     7daa448:	vmulss %xmm0,%xmm0,%xmm0
     7daa44c:	vmovss %xmm1,0xc(%rsp)
     7daa452:	vmulss %xmm1,%xmm0,%xmm0
     7daa456:	vfmadd132ss 0xace10e1(%rip),%xmm1,%xmm0        # 12a8b540 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1800>
     7daa45f:	vmulss 0xace10f9(%rip),%xmm0,%xmm0        # 12a8b560 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1820>
     7daa467:	call   fee2e0 <tanhf@plt>
     7daa46c:	vmovss 0xc(%rsp),%xmm1
     7daa472:	vmulss 0xace0da6(%rip),%xmm1,%xmm1        # 12a8b220 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x14e0>
     7daa47a:	vaddss 0xacdfdde(%rip),%xmm0,%xmm0        # 12a8a260 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x520>
     7daa482:	add    $0x18,%rsp
     7daa486:	vmulss %xmm0,%xmm1,%xmm0
     7daa48a:	ret
     7daa48b:	nopl   0x0(%rax,%rax,1)
