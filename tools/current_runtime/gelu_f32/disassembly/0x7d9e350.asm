
/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so:     file format elf64-x86-64


Disassembly of section .text:

0000000007d9e350 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll>:
     7d9e350:	lea    0x8(%rsp),%r10
     7d9e355:	and    $0xffffffffffffffe0,%rsp
     7d9e359:	push   -0x8(%r10)
     7d9e35d:	push   %rbp
     7d9e35e:	mov    %rsp,%rbp
     7d9e361:	push   %r15
     7d9e363:	push   %r14
     7d9e365:	mov    %rdi,%r14
     7d9e368:	push   %r13
     7d9e36a:	push   %r12
     7d9e36c:	push   %r10
     7d9e36e:	mov    %rdx,%r10
     7d9e371:	push   %rbx
     7d9e372:	sub    $0x1a0,%rsp
     7d9e379:	vmovdqu (%rsi),%xmm5
     7d9e37d:	mov    0x10(%rsi),%rbx
     7d9e381:	mov    0x10(%rdx),%r15
     7d9e385:	mov    %rbx,-0x40(%rbp)
     7d9e389:	vmovdqa %xmm5,-0x50(%rbp)
     7d9e38e:	cmp    $0x4,%r15
     7d9e392:	je     7d9e3c8 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x78>
     7d9e394:	test   %r15,%r15
     7d9e397:	jne    7d9e3a4 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x54>
     7d9e399:	cmpq   $0x4,0x8(%rdx)
     7d9e39e:	je     7d9e930 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x5e0>
     7d9e3a4:	test   %r8,%r8
     7d9e3a7:	jg     7d9e740 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x3f0>
     7d9e3ad:	add    $0x1a0,%rsp
     7d9e3b4:	pop    %rbx
     7d9e3b5:	pop    %r10
     7d9e3b7:	pop    %r12
     7d9e3b9:	pop    %r13
     7d9e3bb:	pop    %r14
     7d9e3bd:	pop    %r15
     7d9e3bf:	pop    %rbp
     7d9e3c0:	lea    -0x8(%r10),%rsp
     7d9e3c4:	ret
     7d9e3c5:	nopl   (%rax)
     7d9e3c8:	mov    0x8(%rdx),%rdx
     7d9e3cc:	cmp    $0x4,%rdx
     7d9e3d0:	je     7d9ebe8 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x898>
     7d9e3d6:	test   %rdx,%rdx
     7d9e3d9:	jne    7d9e3a4 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x54>
     7d9e3db:	cmpq   $0x4,(%r10)
     7d9e3df:	jne    7d9e3a4 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x54>
     7d9e3e1:	test   %r8,%r8
     7d9e3e4:	jle    7d9e3ad <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x5d>
     7d9e3e6:	mov    -0x48(%rbp),%rax
     7d9e3ea:	mov    -0x50(%rbp),%r12
     7d9e3ee:	lea    -0xf(%rcx),%r13
     7d9e3f2:	movq   $0x0,-0x188(%rbp)
     7d9e3fd:	mov    %r10,-0x190(%rbp)
     7d9e404:	mov    %rax,-0x178(%rbp)
     7d9e40b:	mov    %rcx,-0x180(%rbp)
     7d9e412:	mov    %r8,-0x198(%rbp)
     7d9e419:	vmovss (%rax),%xmm4
     7d9e41d:	cmpq   $0xf,-0x180(%rbp)
     7d9e425:	vbroadcastss %xmm4,%ymm5
     7d9e42a:	vmovaps %ymm5,-0x70(%rbp)
     7d9e42f:	jle    7d9ef47 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0xbf7>
     7d9e435:	xor    %r15d,%r15d
     7d9e438:	nopl   0x0(%rax,%rax,1)
     7d9e440:	vmovups (%rbx,%r15,4),%ymm2
     7d9e446:	mov    0x10(%r14),%rcx
     7d9e44a:	vmovups 0x20(%rbx,%r15,4),%ymm1
     7d9e451:	vmulps %ymm2,%ymm2,%ymm5
     7d9e455:	vmovaps (%rcx),%ymm8
     7d9e459:	mov    0x8(%r14),%rcx
     7d9e45d:	vmovaps %ymm2,-0xd0(%rbp)
     7d9e465:	vmovaps %ymm1,-0x170(%rbp)
     7d9e46d:	vmovaps (%rcx),%ymm4
     7d9e471:	vmovaps %ymm8,-0xb0(%rbp)
     7d9e479:	vmovaps %ymm4,-0x90(%rbp)
     7d9e481:	vmulps %ymm5,%ymm2,%ymm0
     7d9e485:	vmovaps %ymm5,-0xf0(%rbp)
     7d9e48d:	vfmadd132ps %ymm8,%ymm2,%ymm0
     7d9e492:	vmulps %ymm4,%ymm0,%ymm0
     7d9e496:	call   1018c00 <Sleef_tanhf8_u10@plt>
     7d9e49b:	mov    0x18(%r14),%rcx
     7d9e49f:	vmovaps -0xb0(%rbp),%ymm8
     7d9e4a7:	vmovaps -0xd0(%rbp),%ymm2
     7d9e4af:	vmovaps -0xf0(%rbp),%ymm5
     7d9e4b7:	vmovaps (%rcx),%ymm3
     7d9e4bb:	mov    0x20(%r14),%rcx
     7d9e4bf:	vmovaps -0x90(%rbp),%ymm4
     7d9e4c7:	vmovaps -0x170(%rbp),%ymm1
     7d9e4cf:	vmovaps (%rcx),%ymm6
     7d9e4d3:	mov    0x28(%r14),%rcx
     7d9e4d7:	vmulps %ymm3,%ymm2,%ymm2
     7d9e4db:	vmovaps %ymm3,-0x110(%rbp)
     7d9e4e3:	vmovaps %ymm1,-0xb0(%rbp)
     7d9e4eb:	vmulps (%rcx),%ymm8,%ymm7
     7d9e4ef:	vaddps %ymm6,%ymm0,%ymm9
     7d9e4f3:	vmovaps %ymm6,-0x150(%rbp)
     7d9e4fb:	vfnmadd132ps %ymm0,%ymm6,%ymm0
     7d9e500:	vfmadd132ps %ymm7,%ymm6,%ymm5
     7d9e505:	vmovaps %ymm7,-0x130(%rbp)
     7d9e50d:	vmulps %ymm0,%ymm2,%ymm2
     7d9e511:	vmulps %ymm5,%ymm4,%ymm5
     7d9e515:	vmulps %ymm2,%ymm5,%ymm5
     7d9e519:	vmovaps %ymm9,%ymm2
     7d9e51d:	vfmadd132ps %ymm3,%ymm5,%ymm2
     7d9e522:	vmulps %ymm1,%ymm1,%ymm5
     7d9e526:	vmulps -0x70(%rbp),%ymm2,%ymm2
     7d9e52b:	vmulps %ymm5,%ymm1,%ymm0
     7d9e52f:	vmovaps %ymm5,-0xd0(%rbp)
     7d9e537:	vmovaps %ymm2,-0xf0(%rbp)
     7d9e53f:	vfmadd132ps %ymm0,%ymm1,%ymm8
     7d9e544:	vmulps %ymm8,%ymm4,%ymm0
     7d9e549:	call   1018c00 <Sleef_tanhf8_u10@plt>
     7d9e54e:	vmovaps -0x150(%rbp),%ymm6
     7d9e556:	vmovaps -0x110(%rbp),%ymm3
     7d9e55e:	vmovaps -0xb0(%rbp),%ymm1
     7d9e566:	vmovaps -0xd0(%rbp),%ymm5
     7d9e56e:	vmovaps -0x130(%rbp),%ymm7
     7d9e576:	vaddps %ymm0,%ymm6,%ymm8
     7d9e57a:	vfnmadd132ps %ymm0,%ymm6,%ymm0
     7d9e57f:	vmovaps -0x90(%rbp),%ymm4
     7d9e587:	vmulps %ymm3,%ymm1,%ymm1
     7d9e58b:	vmovaps -0xf0(%rbp),%ymm2
     7d9e593:	vfmadd132ps %ymm5,%ymm6,%ymm7
     7d9e598:	vmovups %ymm2,(%r12,%r15,4)
     7d9e59e:	vmulps %ymm0,%ymm1,%ymm1
     7d9e5a2:	vmulps %ymm7,%ymm4,%ymm4
     7d9e5a6:	vmulps %ymm1,%ymm4,%ymm4
     7d9e5aa:	vfmadd132ps %ymm8,%ymm4,%ymm3
     7d9e5af:	vmulps -0x70(%rbp),%ymm3,%ymm3
     7d9e5b4:	vmovups %ymm3,0x20(%r12,%r15,4)
     7d9e5bb:	add    $0x10,%r15
     7d9e5bf:	cmp    %r13,%r15
     7d9e5c2:	jl     7d9e440 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0xf0>
     7d9e5c8:	cmp    %r15,-0x180(%rbp)
     7d9e5cf:	jle    7d9e6eb <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x39b>
     7d9e5d5:	mov    -0x178(%rbp),%rax
     7d9e5dc:	vmovss (%rax),%xmm4
     7d9e5e0:	vmovss 0xacecf58(%rip),%xmm5        # 12a8b540 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1800>
     7d9e5e8:	vmovss 0xacecf70(%rip),%xmm3        # 12a8b560 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1820>
     7d9e5f0:	vmovss %xmm5,-0x150(%rbp)
     7d9e5f8:	vmovss 0xa56e330(%rip),%xmm5        # 1230c930 <_ZTSN2at6native12ConjFallbackE+0x890>
     7d9e600:	vmovss %xmm3,-0x70(%rbp)
     7d9e605:	vmovss 0xacebc53(%rip),%xmm3        # 12a8a260 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x520>
     7d9e60d:	vmovss %xmm5,-0x130(%rbp)
     7d9e615:	vmovss 0xacecc03(%rip),%xmm5        # 12a8b220 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x14e0>
     7d9e61d:	vmovss %xmm5,-0x110(%rbp)
     7d9e625:	vzeroupper
     7d9e628:	jmp    7d9e63b <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x2eb>
     7d9e62a:	nopw   0x0(%rax,%rax,1)
     7d9e630:	mov    -0x178(%rbp),%rax
     7d9e637:	vmovss (%rax),%xmm4
     7d9e63b:	vmovss (%rbx,%r15,4),%xmm1
     7d9e641:	vmovss %xmm3,-0xf0(%rbp)
     7d9e649:	vmovss %xmm4,-0xd0(%rbp)
     7d9e651:	vmulss %xmm1,%xmm1,%xmm2
     7d9e655:	vmovss %xmm1,-0x90(%rbp)
     7d9e65d:	vmulss %xmm2,%xmm1,%xmm0
     7d9e661:	vmovss %xmm2,-0xb0(%rbp)
     7d9e669:	vfmadd132ss -0x150(%rbp),%xmm1,%xmm0
     7d9e672:	vmulss -0x70(%rbp),%xmm0,%xmm0
     7d9e677:	call   fee2e0 <tanhf@plt>
     7d9e67c:	vmovss -0xf0(%rbp),%xmm3
     7d9e684:	vmovss -0x110(%rbp),%xmm7
     7d9e68c:	vmovss -0x90(%rbp),%xmm1
     7d9e694:	vmovaps %xmm0,%xmm5
     7d9e698:	vmovss -0xb0(%rbp),%xmm2
     7d9e6a0:	vfnmadd132ss %xmm0,%xmm3,%xmm5
     7d9e6a5:	vaddss %xmm3,%xmm0,%xmm0
     7d9e6a9:	vmovss -0xd0(%rbp),%xmm4
     7d9e6b1:	vmulss %xmm7,%xmm1,%xmm1
     7d9e6b5:	vfmadd132ss -0x130(%rbp),%xmm3,%xmm2
     7d9e6be:	vmulss -0x70(%rbp),%xmm2,%xmm2
     7d9e6c3:	vmulss %xmm5,%xmm1,%xmm1
     7d9e6c7:	vmulss %xmm2,%xmm1,%xmm1
     7d9e6cb:	vfmadd132ss %xmm7,%xmm1,%xmm0
     7d9e6d0:	vmulss %xmm0,%xmm4,%xmm0
     7d9e6d4:	vmovss %xmm0,(%r12,%r15,4)
     7d9e6da:	add    $0x1,%r15
     7d9e6de:	cmp    %r15,-0x180(%rbp)
     7d9e6e5:	jg     7d9e630 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x2e0>
     7d9e6eb:	mov    -0x190(%rbp),%rax
     7d9e6f2:	addq   $0x1,-0x188(%rbp)
     7d9e6fa:	mov    0x20(%rax),%rsi
     7d9e6fe:	add    %rsi,-0x178(%rbp)
     7d9e705:	mov    -0x178(%rbp),%rdi
     7d9e70c:	add    0x18(%rax),%r12
     7d9e710:	add    0x28(%rax),%rbx
     7d9e714:	mov    -0x188(%rbp),%rax
     7d9e71b:	mov    %r12,-0x50(%rbp)
     7d9e71f:	mov    %rdi,-0x48(%rbp)
     7d9e723:	mov    %rbx,-0x40(%rbp)
     7d9e727:	cmp    %rax,-0x198(%rbp)
     7d9e72e:	jne    7d9ef3f <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0xbef>
     7d9e734:	vzeroupper
     7d9e737:	jmp    7d9e3ad <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x5d>
     7d9e73c:	nopl   0x0(%rax)
     7d9e740:	mov    0x8(%r10),%rax
     7d9e744:	mov    0x20(%r10),%rdi
     7d9e748:	mov    (%r10),%rdx
     7d9e74b:	mov    -0x50(%rbp),%r9
     7d9e74f:	mov    -0x48(%rbp),%rsi
     7d9e753:	mov    0x28(%r10),%r11
     7d9e757:	mov    %rax,-0x110(%rbp)
     7d9e75e:	mov    %rdi,-0x1a8(%rbp)
     7d9e765:	mov    0x18(%r10),%rax
     7d9e769:	mov    -0x40(%rbp),%rdi
     7d9e76d:	test   %rcx,%rcx
     7d9e770:	jle    7d9e3ad <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x5d>
     7d9e776:	vmovss 0xacecdc2(%rip),%xmm7        # 12a8b540 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1800>
     7d9e77e:	vmovss 0xacecdda(%rip),%xmm4        # 12a8b560 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1820>
     7d9e786:	mov    %r11,-0x1b8(%rbp)
     7d9e78d:	xor    %r10d,%r10d
     7d9e790:	vmovss 0xaceca88(%rip),%xmm5        # 12a8b220 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x14e0>
     7d9e798:	mov    %rdx,-0x178(%rbp)
     7d9e79f:	vmovss %xmm7,-0x150(%rbp)
     7d9e7a7:	vmovss 0xa56e181(%rip),%xmm7        # 1230c930 <_ZTSN2at6native12ConjFallbackE+0x890>
     7d9e7af:	vmovss 0xacebaa9(%rip),%xmm3        # 12a8a260 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x520>
     7d9e7b7:	mov    %rcx,-0x180(%rbp)
     7d9e7be:	mov    %r8,-0x1c0(%rbp)
     7d9e7c5:	mov    %rax,-0x1b0(%rbp)
     7d9e7cc:	mov    %rsi,%rax
     7d9e7cf:	vmovss %xmm4,-0x70(%rbp)
     7d9e7d4:	vmovss %xmm7,-0x130(%rbp)
     7d9e7dc:	vmovss %xmm5,-0x170(%rbp)
     7d9e7e4:	mov    %rax,-0x188(%rbp)
     7d9e7eb:	xor    %r14d,%r14d
     7d9e7ee:	mov    %r9,%r13
     7d9e7f1:	mov    %rax,%rbx
     7d9e7f4:	mov    %rdi,-0x190(%rbp)
     7d9e7fb:	mov    %rdi,%r12
     7d9e7fe:	mov    %r9,-0x198(%rbp)
     7d9e805:	mov    %r10,-0x1a0(%rbp)
     7d9e80c:	nopl   0x0(%rax)
     7d9e810:	vmovss (%r12),%xmm1
     7d9e816:	vmovss (%rbx),%xmm5
     7d9e81a:	add    $0x1,%r14
     7d9e81e:	add    %r15,%r12
     7d9e821:	vmovss %xmm3,-0xf0(%rbp)
     7d9e829:	vmulss %xmm1,%xmm1,%xmm2
     7d9e82d:	vmovss %xmm1,-0xb0(%rbp)
     7d9e835:	vmovss %xmm5,-0x90(%rbp)
     7d9e83d:	vmulss %xmm2,%xmm1,%xmm0
     7d9e841:	vmovss %xmm2,-0xd0(%rbp)
     7d9e849:	vfmadd132ss -0x150(%rbp),%xmm1,%xmm0
     7d9e852:	vmulss -0x70(%rbp),%xmm0,%xmm0
     7d9e857:	call   fee2e0 <tanhf@plt>
     7d9e85c:	vmovss -0xf0(%rbp),%xmm3
     7d9e864:	vmovss -0x170(%rbp),%xmm6
     7d9e86c:	vmovss -0xb0(%rbp),%xmm1
     7d9e874:	vmovaps %xmm0,%xmm4
     7d9e878:	vmovss -0xd0(%rbp),%xmm2
     7d9e880:	vfnmadd132ss %xmm0,%xmm3,%xmm4
     7d9e885:	vaddss %xmm3,%xmm0,%xmm0
     7d9e889:	mov    -0x110(%rbp),%rax
     7d9e890:	vmulss %xmm6,%xmm1,%xmm1
     7d9e894:	vfmadd132ss -0x130(%rbp),%xmm3,%xmm2
     7d9e89d:	vmulss -0x70(%rbp),%xmm2,%xmm2
     7d9e8a2:	add    %rax,%rbx
     7d9e8a5:	mov    -0x178(%rbp),%rax
     7d9e8ac:	vmulss %xmm4,%xmm1,%xmm1
     7d9e8b0:	vmulss %xmm2,%xmm1,%xmm1
     7d9e8b4:	vfmadd132ss %xmm6,%xmm1,%xmm0
     7d9e8b9:	vmulss -0x90(%rbp),%xmm0,%xmm0
     7d9e8c1:	vmovss %xmm0,0x0(%r13)
     7d9e8c7:	add    %rax,%r13
     7d9e8ca:	cmp    %r14,-0x180(%rbp)
     7d9e8d1:	jne    7d9e810 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x4c0>
     7d9e8d7:	mov    -0x1b0(%rbp),%rdx
     7d9e8de:	mov    -0x198(%rbp),%r9
     7d9e8e5:	mov    -0x190(%rbp),%rdi
     7d9e8ec:	mov    -0x188(%rbp),%rax
     7d9e8f3:	add    %rdx,%r9
     7d9e8f6:	mov    -0x1b8(%rbp),%rdx
     7d9e8fd:	mov    -0x1a0(%rbp),%r10
     7d9e904:	add    %rdx,%rdi
     7d9e907:	mov    -0x1a8(%rbp),%rdx
     7d9e90e:	add    $0x1,%r10
     7d9e912:	add    %rdx,%rax
     7d9e915:	cmp    %r10,-0x1c0(%rbp)
     7d9e91c:	je     7d9e3ad <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x5d>
     7d9e922:	jmp    7d9e7e4 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x494>
     7d9e927:	nopw   0x0(%rax,%rax,1)
     7d9e930:	cmpq   $0x4,(%rdx)
     7d9e934:	jne    7d9e3a4 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x54>
     7d9e93a:	test   %r8,%r8
     7d9e93d:	jle    7d9e3ad <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x5d>
     7d9e943:	lea    -0xf(%rcx),%rax
     7d9e947:	mov    -0x50(%rbp),%r13
     7d9e94b:	mov    -0x48(%rbp),%r12
     7d9e94f:	movq   $0x0,-0x180(%rbp)
     7d9e95a:	mov    %rax,-0x150(%rbp)
     7d9e961:	mov    %rdx,-0x188(%rbp)
     7d9e968:	mov    %rcx,-0x170(%rbp)
     7d9e96f:	mov    %r8,-0x190(%rbp)
     7d9e976:	vmovss (%rbx),%xmm1
     7d9e97a:	cmpq   $0xf,-0x170(%rbp)
     7d9e982:	vbroadcastss %xmm1,%ymm4
     7d9e987:	vmovaps %ymm4,-0x70(%rbp)
     7d9e98c:	jle    7d9ef5d <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0xc0d>
     7d9e992:	vmulss %xmm1,%xmm1,%xmm0
     7d9e996:	xor    %r15d,%r15d
     7d9e999:	vbroadcastss %xmm0,%ymm4
     7d9e99e:	vmulss %xmm0,%xmm1,%xmm0
     7d9e9a2:	vmovaps %ymm4,-0x110(%rbp)
     7d9e9aa:	vbroadcastss %xmm0,%ymm4
     7d9e9af:	vmovaps %ymm4,-0x130(%rbp)
     7d9e9b7:	nopw   0x0(%rax,%rax,1)
     7d9e9c0:	mov    0x10(%r14),%rcx
     7d9e9c4:	vmovaps -0x130(%rbp),%ymm0
     7d9e9cc:	vmovups 0x20(%r12,%r15,4),%ymm5
     7d9e9d3:	vmovups (%r12,%r15,4),%ymm7
     7d9e9d9:	vmovaps (%rcx),%ymm2
     7d9e9dd:	vfmadd213ps -0x70(%rbp),%ymm2,%ymm0
     7d9e9e3:	mov    0x8(%r14),%rcx
     7d9e9e7:	vmovaps %ymm5,-0xb0(%rbp)
     7d9e9ef:	vmovaps %ymm2,-0xf0(%rbp)
     7d9e9f7:	vmovaps (%rcx),%ymm1
     7d9e9fb:	vmovaps %ymm7,-0x90(%rbp)
     7d9ea03:	vmulps %ymm1,%ymm0,%ymm0
     7d9ea07:	vmovaps %ymm1,-0xd0(%rbp)
     7d9ea0f:	call   1018c00 <Sleef_tanhf8_u10@plt>
     7d9ea14:	mov    0x18(%r14),%rcx
     7d9ea18:	vmovaps -0xf0(%rbp),%ymm2
     7d9ea20:	vmovaps -0xd0(%rbp),%ymm1
     7d9ea28:	vmovaps (%rcx),%ymm3
     7d9ea2c:	mov    0x20(%r14),%rcx
     7d9ea30:	vmulps -0x70(%rbp),%ymm3,%ymm4
     7d9ea35:	vmovaps (%rcx),%ymm5
     7d9ea39:	mov    0x28(%r14),%rcx
     7d9ea3d:	vmulps (%rcx),%ymm2,%ymm2
     7d9ea41:	vaddps %ymm5,%ymm0,%ymm6
     7d9ea45:	vfmadd132ps -0x110(%rbp),%ymm5,%ymm2
     7d9ea4e:	vfnmadd132ps %ymm0,%ymm5,%ymm0
     7d9ea53:	vmulps %ymm2,%ymm1,%ymm1
     7d9ea57:	vmulps %ymm0,%ymm4,%ymm0
     7d9ea5b:	vmulps %ymm0,%ymm1,%ymm1
     7d9ea5f:	vfmadd132ps %ymm6,%ymm1,%ymm3
     7d9ea64:	vmulps -0x90(%rbp),%ymm3,%ymm1
     7d9ea6c:	vmulps -0xb0(%rbp),%ymm3,%ymm0
     7d9ea74:	vmovups %ymm1,0x0(%r13,%r15,4)
     7d9ea7b:	vmovups %ymm0,0x20(%r13,%r15,4)
     7d9ea82:	add    $0x10,%r15
     7d9ea86:	cmp    %r15,-0x150(%rbp)
     7d9ea8d:	jg     7d9e9c0 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x670>
     7d9ea93:	cmp    %r15,-0x170(%rbp)
     7d9ea9a:	jle    7d9eba5 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x855>
     7d9eaa0:	vmovss (%rbx),%xmm1
     7d9eaa4:	vmovss 0xaceca94(%rip),%xmm4        # 12a8b540 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1800>
     7d9eaac:	vmovss 0xa56de7c(%rip),%xmm5        # 1230c930 <_ZTSN2at6native12ConjFallbackE+0x890>
     7d9eab4:	vmovss %xmm4,-0x178(%rbp)
     7d9eabc:	vmovss 0xaceca9c(%rip),%xmm4        # 12a8b560 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1820>
     7d9eac4:	vmovss %xmm5,-0x130(%rbp)
     7d9eacc:	vmovss 0xacec74c(%rip),%xmm5        # 12a8b220 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x14e0>
     7d9ead4:	vmovss %xmm4,-0x70(%rbp)
     7d9ead9:	vmovss 0xaceb77f(%rip),%xmm4        # 12a8a260 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x520>
     7d9eae1:	vmovss %xmm5,-0x110(%rbp)
     7d9eae9:	vzeroupper
     7d9eaec:	jmp    7d9eaf4 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x7a4>
     7d9eaee:	xchg   %ax,%ax
     7d9eaf0:	vmovss (%rbx),%xmm1
     7d9eaf4:	vmulss %xmm1,%xmm1,%xmm3
     7d9eaf8:	vmovss %xmm4,-0xf0(%rbp)
     7d9eb00:	vmovss (%r12,%r15,4),%xmm4
     7d9eb06:	vmovss %xmm1,-0xb0(%rbp)
     7d9eb0e:	vmovss %xmm4,-0x90(%rbp)
     7d9eb16:	vmulss %xmm1,%xmm3,%xmm0
     7d9eb1a:	vmovss %xmm3,-0xd0(%rbp)
     7d9eb22:	vfmadd132ss -0x178(%rbp),%xmm1,%xmm0
     7d9eb2b:	vmulss -0x70(%rbp),%xmm0,%xmm0
     7d9eb30:	call   fee2e0 <tanhf@plt>
     7d9eb35:	vmovss -0xf0(%rbp),%xmm4
     7d9eb3d:	vmovss -0x110(%rbp),%xmm7
     7d9eb45:	vmovss -0xb0(%rbp),%xmm1
     7d9eb4d:	vmovaps %xmm0,%xmm3
     7d9eb51:	vfnmadd132ss %xmm0,%xmm4,%xmm3
     7d9eb56:	vaddss %xmm4,%xmm0,%xmm2
     7d9eb5a:	vmulss %xmm7,%xmm1,%xmm0
     7d9eb5e:	vmovaps %xmm3,%xmm5
     7d9eb62:	vmovss -0xd0(%rbp),%xmm3
     7d9eb6a:	vfmadd132ss -0x130(%rbp),%xmm4,%xmm3
     7d9eb73:	vmulss %xmm5,%xmm0,%xmm0
     7d9eb77:	vmulss -0x70(%rbp),%xmm3,%xmm1
     7d9eb7c:	vmulss %xmm1,%xmm0,%xmm0
     7d9eb80:	vfmadd231ss %xmm7,%xmm2,%xmm0
     7d9eb85:	vmulss -0x90(%rbp),%xmm0,%xmm0
     7d9eb8d:	vmovss %xmm0,0x0(%r13,%r15,4)
     7d9eb94:	add    $0x1,%r15
     7d9eb98:	cmp    %r15,-0x170(%rbp)
     7d9eb9f:	jg     7d9eaf0 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x7a0>
     7d9eba5:	mov    -0x188(%rbp),%rax
     7d9ebac:	addq   $0x1,-0x180(%rbp)
     7d9ebb4:	add    0x18(%rax),%r13
     7d9ebb8:	add    0x20(%rax),%r12
     7d9ebbc:	add    0x28(%rax),%rbx
     7d9ebc0:	mov    -0x180(%rbp),%rax
     7d9ebc7:	mov    %r13,-0x50(%rbp)
     7d9ebcb:	mov    %r12,-0x48(%rbp)
     7d9ebcf:	mov    %rbx,-0x40(%rbp)
     7d9ebd3:	cmp    %rax,-0x190(%rbp)
     7d9ebda:	je     7d9e734 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x3e4>
     7d9ebe0:	jmp    7d9e976 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x626>
     7d9ebe5:	nopl   (%rax)
     7d9ebe8:	cmpq   $0x4,(%r10)
     7d9ebec:	jne    7d9e3a4 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x54>
     7d9ebf2:	test   %r8,%r8
     7d9ebf5:	jle    7d9e3ad <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x5d>
     7d9ebfb:	lea    -0xf(%rcx),%rax
     7d9ebff:	mov    -0x50(%rbp),%r13
     7d9ec03:	mov    -0x48(%rbp),%r12
     7d9ec07:	movq   $0x0,-0x188(%rbp)
     7d9ec12:	mov    %rax,-0x178(%rbp)
     7d9ec19:	mov    %r10,-0x190(%rbp)
     7d9ec20:	mov    %rcx,-0x180(%rbp)
     7d9ec27:	mov    %r8,-0x198(%rbp)
     7d9ec2e:	cmpq   $0xf,-0x180(%rbp)
     7d9ec36:	jle    7d9ef73 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0xc23>
     7d9ec3c:	xor    %r15d,%r15d
     7d9ec3f:	nop
     7d9ec40:	vmovups (%rbx,%r15,4),%ymm2
     7d9ec46:	vmovups (%r12,%r15,4),%ymm4
     7d9ec4c:	mov    0x10(%r14),%rcx
     7d9ec50:	vmovups 0x20(%r12,%r15,4),%ymm3
     7d9ec57:	vmovaps %ymm4,-0x70(%rbp)
     7d9ec5c:	vmulps %ymm2,%ymm2,%ymm4
     7d9ec60:	vmovups 0x20(%rbx,%r15,4),%ymm1
     7d9ec67:	vmovaps (%rcx),%ymm8
     7d9ec6b:	mov    0x8(%r14),%rcx
     7d9ec6f:	vmovaps %ymm3,-0x90(%rbp)
     7d9ec77:	vmovaps %ymm1,-0x170(%rbp)
     7d9ec7f:	vmovaps (%rcx),%ymm3
     7d9ec83:	vmovaps %ymm2,-0xf0(%rbp)
     7d9ec8b:	vmovaps %ymm8,-0xd0(%rbp)
     7d9ec93:	vmulps %ymm4,%ymm2,%ymm0
     7d9ec97:	vmovaps %ymm4,-0x110(%rbp)
     7d9ec9f:	vmovaps %ymm3,-0xb0(%rbp)
     7d9eca7:	vfmadd132ps %ymm8,%ymm2,%ymm0
     7d9ecac:	vmulps %ymm3,%ymm0,%ymm0
     7d9ecb0:	call   1018c00 <Sleef_tanhf8_u10@plt>
     7d9ecb5:	mov    0x18(%r14),%rcx
     7d9ecb9:	vmovaps -0xd0(%rbp),%ymm8
     7d9ecc1:	vmovaps -0xf0(%rbp),%ymm2
     7d9ecc9:	vmovaps -0x110(%rbp),%ymm4
     7d9ecd1:	vmovaps (%rcx),%ymm5
     7d9ecd5:	mov    0x20(%r14),%rcx
     7d9ecd9:	vmovaps -0xb0(%rbp),%ymm3
     7d9ece1:	vmovaps -0x170(%rbp),%ymm1
     7d9ece9:	vmovaps (%rcx),%ymm6
     7d9eced:	mov    0x28(%r14),%rcx
     7d9ecf1:	vmulps %ymm5,%ymm2,%ymm2
     7d9ecf5:	vmovaps %ymm5,-0x110(%rbp)
     7d9ecfd:	vmovaps %ymm1,-0xb0(%rbp)
     7d9ed05:	vmulps (%rcx),%ymm8,%ymm7
     7d9ed09:	vaddps %ymm6,%ymm0,%ymm10
     7d9ed0d:	vmovaps %ymm6,-0x150(%rbp)
     7d9ed15:	vfnmadd132ps %ymm0,%ymm6,%ymm0
     7d9ed1a:	vfmadd132ps %ymm7,%ymm6,%ymm4
     7d9ed1f:	vmovaps %ymm7,-0x130(%rbp)
     7d9ed27:	vmovaps %ymm0,%ymm9
     7d9ed2b:	vmulps %ymm9,%ymm2,%ymm2
     7d9ed30:	vmulps %ymm4,%ymm3,%ymm0
     7d9ed34:	vmulps %ymm1,%ymm1,%ymm4
     7d9ed38:	vmulps %ymm2,%ymm0,%ymm0
     7d9ed3c:	vmovaps %ymm4,-0xd0(%rbp)
     7d9ed44:	vfmadd231ps %ymm10,%ymm5,%ymm0
     7d9ed49:	vmulps -0x70(%rbp),%ymm0,%ymm2
     7d9ed4e:	vmovaps %ymm3,-0x70(%rbp)
     7d9ed53:	vmulps %ymm4,%ymm1,%ymm0
     7d9ed57:	vmovaps %ymm2,-0xf0(%rbp)
     7d9ed5f:	vfmadd132ps %ymm0,%ymm1,%ymm8
     7d9ed64:	vmulps %ymm8,%ymm3,%ymm0
     7d9ed69:	call   1018c00 <Sleef_tanhf8_u10@plt>
     7d9ed6e:	vmovaps -0x150(%rbp),%ymm6
     7d9ed76:	vmovaps -0x110(%rbp),%ymm5
     7d9ed7e:	vmovaps -0xb0(%rbp),%ymm1
     7d9ed86:	vmovaps -0xd0(%rbp),%ymm4
     7d9ed8e:	vmovaps -0x130(%rbp),%ymm7
     7d9ed96:	vaddps %ymm0,%ymm6,%ymm8
     7d9ed9a:	vfnmadd132ps %ymm0,%ymm6,%ymm0
     7d9ed9f:	vmovaps -0x70(%rbp),%ymm3
     7d9eda4:	vmulps %ymm5,%ymm1,%ymm1
     7d9eda8:	vmovaps -0xf0(%rbp),%ymm2
     7d9edb0:	vfmadd132ps %ymm4,%ymm6,%ymm7
     7d9edb5:	vmovups %ymm2,0x0(%r13,%r15,4)
     7d9edbc:	vmulps %ymm0,%ymm1,%ymm1
     7d9edc0:	vmulps %ymm7,%ymm3,%ymm3
     7d9edc4:	vmulps %ymm1,%ymm3,%ymm3
     7d9edc8:	vfmadd132ps %ymm8,%ymm3,%ymm5
     7d9edcd:	vmulps -0x90(%rbp),%ymm5,%ymm0
     7d9edd5:	vmovups %ymm0,0x20(%r13,%r15,4)
     7d9eddc:	mov    -0x178(%rbp),%rax
     7d9ede3:	add    $0x10,%r15
     7d9ede7:	cmp    %rax,%r15
     7d9edea:	jl     7d9ec40 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x8f0>
     7d9edf0:	cmp    %r15,-0x180(%rbp)
     7d9edf7:	jle    7d9eeff <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0xbaf>
     7d9edfd:	vmovss 0xacec73b(%rip),%xmm4        # 12a8b540 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1800>
     7d9ee05:	vmovss 0xa56db23(%rip),%xmm3        # 1230c930 <_ZTSN2at6native12ConjFallbackE+0x890>
     7d9ee0d:	vmovss %xmm4,-0x150(%rbp)
     7d9ee15:	vmovss 0xacec743(%rip),%xmm4        # 12a8b560 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1820>
     7d9ee1d:	vmovss %xmm3,-0x130(%rbp)
     7d9ee25:	vmovss 0xacec3f3(%rip),%xmm3        # 12a8b220 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x14e0>
     7d9ee2d:	vmovss %xmm4,-0x70(%rbp)
     7d9ee32:	vmovss 0xaceb426(%rip),%xmm4        # 12a8a260 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x520>
     7d9ee3a:	vmovss %xmm3,-0x110(%rbp)
     7d9ee42:	vzeroupper
     7d9ee45:	nopl   (%rax)
     7d9ee48:	vmovss (%rbx,%r15,4),%xmm1
     7d9ee4e:	vmovss %xmm4,-0xf0(%rbp)
     7d9ee56:	vmovss (%r12,%r15,4),%xmm4
     7d9ee5c:	vmulss %xmm1,%xmm1,%xmm3
     7d9ee60:	vmovss %xmm4,-0x90(%rbp)
     7d9ee68:	vmovss %xmm1,-0xb0(%rbp)
     7d9ee70:	vmulss %xmm3,%xmm1,%xmm0
     7d9ee74:	vmovss %xmm3,-0xd0(%rbp)
     7d9ee7c:	vfmadd132ss -0x150(%rbp),%xmm1,%xmm0
     7d9ee85:	vmulss -0x70(%rbp),%xmm0,%xmm0
     7d9ee8a:	call   fee2e0 <tanhf@plt>
     7d9ee8f:	vmovss -0xf0(%rbp),%xmm4
     7d9ee97:	vmovss -0x110(%rbp),%xmm7
     7d9ee9f:	vmovss -0xb0(%rbp),%xmm1
     7d9eea7:	vmovaps %xmm0,%xmm3
     7d9eeab:	vfnmadd132ss %xmm0,%xmm4,%xmm3
     7d9eeb0:	vaddss %xmm4,%xmm0,%xmm2
     7d9eeb4:	vmulss %xmm7,%xmm1,%xmm0
     7d9eeb8:	vmovaps %xmm3,%xmm5
     7d9eebc:	vmovss -0xd0(%rbp),%xmm3
     7d9eec4:	vfmadd132ss -0x130(%rbp),%xmm4,%xmm3
     7d9eecd:	vmulss %xmm5,%xmm0,%xmm0
     7d9eed1:	vmulss -0x70(%rbp),%xmm3,%xmm1
     7d9eed6:	vmulss %xmm1,%xmm0,%xmm0
     7d9eeda:	vfmadd231ss %xmm7,%xmm2,%xmm0
     7d9eedf:	vmulss -0x90(%rbp),%xmm0,%xmm0
     7d9eee7:	vmovss %xmm0,0x0(%r13,%r15,4)
     7d9eeee:	add    $0x1,%r15
     7d9eef2:	cmp    %r15,-0x180(%rbp)
     7d9eef9:	jg     7d9ee48 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0xaf8>
     7d9eeff:	mov    -0x190(%rbp),%rax
     7d9ef06:	addq   $0x1,-0x188(%rbp)
     7d9ef0e:	add    0x18(%rax),%r13
     7d9ef12:	add    0x20(%rax),%r12
     7d9ef16:	add    0x28(%rax),%rbx
     7d9ef1a:	mov    -0x188(%rbp),%rax
     7d9ef21:	mov    %r13,-0x50(%rbp)
     7d9ef25:	mov    %r12,-0x48(%rbp)
     7d9ef29:	mov    %rbx,-0x40(%rbp)
     7d9ef2d:	cmp    %rax,-0x198(%rbp)
     7d9ef34:	je     7d9e734 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x3e4>
     7d9ef3a:	jmp    7d9ec2e <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x8de>
     7d9ef3f:	mov    %rdi,%rax
     7d9ef42:	jmp    7d9e419 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0xc9>
     7d9ef47:	cmpq   $0x0,-0x180(%rbp)
     7d9ef4f:	jle    7d9e6eb <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x39b>
     7d9ef55:	xor    %r15d,%r15d
     7d9ef58:	jmp    7d9e5e0 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x290>
     7d9ef5d:	cmpq   $0x0,-0x170(%rbp)
     7d9ef65:	jle    7d9eba5 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x855>
     7d9ef6b:	xor    %r15d,%r15d
     7d9ef6e:	jmp    7d9eaa4 <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0x754>
     7d9ef73:	cmpq   $0x0,-0x180(%rbp)
     7d9ef7b:	jle    7d9eeff <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0xbaf>
     7d9ef7d:	xor    %r15d,%r15d
     7d9ef80:	jmp    7d9edfd <_ZN3c1012function_refIFvPPcPKlllEE11callback_fnIN2at6native4AVX216VectorizedLoop2dIZZZNS9_12_GLOBAL__N_122GeluBackwardKernelImplERNS8_18TensorIteratorBaseENS9_8GeluTypeEENKUlvE0_clEvENKUlvE0_clEvEUlffE_ZZZNSC_22GeluBackwardKernelImplESE_SF_ENKSG_clEvENKSH_clEvEUlNS8_3vec4AVX210VectorizedIfEESM_E_EEEEvlS2_S4_ll+0xaad>
     7d9ef85:	data16 cs nopw 0x0(%rax,%rax,1)
