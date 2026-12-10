
/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so:     file format elf64-x86-64


Disassembly of section .text:

0000000007d50c90 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0>:
     7d50c90:	lea    0x8(%rsp),%r10
     7d50c95:	and    $0xffffffffffffffe0,%rsp
     7d50c99:	mov    %rsi,%rax
     7d50c9c:	push   -0x8(%r10)
     7d50ca0:	push   %rbp
     7d50ca1:	mov    %rsp,%rbp
     7d50ca4:	push   %r15
     7d50ca6:	push   %r14
     7d50ca8:	push   %r13
     7d50caa:	push   %r12
     7d50cac:	mov    %rcx,%r12
     7d50caf:	push   %r10
     7d50cb1:	push   %rbx
     7d50cb2:	sub    $0x320,%rsp
     7d50cb9:	vmovdqu (%rdi),%xmm4
     7d50cbd:	mov    0x10(%rdi),%r15
     7d50cc1:	mov    0x8(%rdi),%r8
     7d50cc5:	mov    (%rdi),%rsi
     7d50cc8:	mov    %r15,-0x60(%rbp)
     7d50ccc:	vmovdqa %xmm4,-0x70(%rbp)
     7d50cd1:	test   %rdx,%rdx
     7d50cd4:	jle    7d51058 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x3c8>
     7d50cda:	mov    -0x70(%rbp,%rdx,8),%rcx
     7d50cdf:	lea    -0xf(%rax),%rdi
     7d50ce3:	vmovss (%rcx),%xmm0
     7d50ce7:	vbroadcastss %xmm0,%ymm3
     7d50cec:	cmp    $0xf,%rax
     7d50cf0:	jle    7d51566 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x8d6>
     7d50cf6:	cmp    $0x2,%rdx
     7d50cfa:	jne    7d5106a <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x3da>
     7d50d00:	vmulss %xmm0,%xmm0,%xmm0
     7d50d04:	mov    %rsi,-0x330(%rbp)
     7d50d0b:	mov    %rsi,%r14
     7d50d0e:	xor    %ebx,%ebx
     7d50d10:	vbroadcastss 0xad394c7(%rip),%ymm4        # 12a8a1e0 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x4a0>
     7d50d19:	mov    %r8,-0x338(%rbp)
     7d50d20:	mov    %r8,%r13
     7d50d23:	vbroadcastss 0xad39534(%rip),%ymm7        # 12a8a260 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x520>
     7d50d2c:	mov    %rax,-0x348(%rbp)
     7d50d33:	vbroadcastss 0xad3a8c4(%rip),%ymm5        # 12a8b600 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x18c0>
     7d50d3c:	vmovaps %ymm4,-0xb0(%rbp)
     7d50d44:	vbroadcastss 0xad3a853(%rip),%ymm4        # 12a8b5a0 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1860>
     7d50d4d:	vmovaps %ymm7,-0x90(%rbp)
     7d50d55:	vbroadcastss 0xad3a882(%rip),%ymm7        # 12a8b5e0 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x18a0>
     7d50d5e:	vbroadcastss %xmm0,%ymm1
     7d50d63:	vmovaps %ymm4,-0x110(%rbp)
     7d50d6b:	vbroadcastss 0xad3a8ac(%rip),%ymm4        # 12a8b620 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x18e0>
     7d50d74:	vmovaps %ymm1,-0x310(%rbp)
     7d50d7c:	vbroadcastss 0xad3a7fb(%rip),%ymm1        # 12a8b580 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1840>
     7d50d85:	mov    %rdx,-0x350(%rbp)
     7d50d8c:	vmovaps %ymm1,-0xf0(%rbp)
     7d50d94:	vbroadcastss 0xad3a823(%rip),%ymm1        # 12a8b5c0 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1880>
     7d50d9d:	mov    %r15,-0x340(%rbp)
     7d50da4:	mov    %rdi,%r15
     7d50da7:	vmovaps %ymm1,-0x130(%rbp)
     7d50daf:	vmovaps %ymm7,-0x150(%rbp)
     7d50db7:	vmovaps %ymm5,-0x190(%rbp)
     7d50dbf:	vmovaps %ymm4,-0x170(%rbp)
     7d50dc7:	vmovaps %ymm3,-0xd0(%rbp)
     7d50dcf:	nop
     7d50dd0:	mov    0x10(%r12),%rcx
     7d50dd5:	vmovups 0x0(%r13),%ymm3
     7d50ddb:	add    $0x10,%rbx
     7d50ddf:	add    $0x40,%r13
     7d50de3:	vmovaps -0xd0(%rbp),%ymm4
     7d50deb:	vmovaps -0xb0(%rbp),%ymm7
     7d50df3:	add    $0x40,%r14
     7d50df7:	vmulps (%rcx),%ymm4,%ymm0
     7d50dfb:	vmovups -0x20(%r13),%ymm5
     7d50e01:	vmovaps %ymm3,-0x210(%rbp)
     7d50e09:	vmovaps -0x110(%rbp),%ymm2
     7d50e11:	vmovaps %ymm5,-0x230(%rbp)
     7d50e19:	vmovaps -0x90(%rbp),%ymm5
     7d50e21:	vandps %ymm7,%ymm0,%ymm3
     7d50e25:	vxorps %ymm3,%ymm0,%ymm1
     7d50e29:	vmovaps %ymm3,-0x1b0(%rbp)
     7d50e31:	vfmadd132ps -0xf0(%rbp),%ymm5,%ymm1
     7d50e3a:	vmulps %ymm0,%ymm0,%ymm0
     7d50e3e:	vdivps %ymm1,%ymm5,%ymm1
     7d50e42:	vxorps %ymm7,%ymm0,%ymm3
     7d50e46:	vmovaps %ymm3,%ymm0
     7d50e4a:	vmovaps %ymm3,-0x2f0(%rbp)
     7d50e52:	vfmadd213ps -0x130(%rbp),%ymm1,%ymm2
     7d50e5b:	vfmadd213ps -0x150(%rbp),%ymm1,%ymm2
     7d50e64:	vfmadd213ps -0x190(%rbp),%ymm1,%ymm2
     7d50e6d:	vfmadd213ps -0x170(%rbp),%ymm1,%ymm2
     7d50e76:	vmovaps %ymm1,-0x1f0(%rbp)
     7d50e7e:	vmovaps %ymm2,-0x1d0(%rbp)
     7d50e86:	call   1018bf0 <Sleef_expf8_u10@plt>
     7d50e8b:	vmovaps -0x1f0(%rbp),%ymm1
     7d50e93:	vxorps -0xb0(%rbp),%ymm0,%ymm0
     7d50e9b:	mov    0x8(%r12),%rcx
     7d50ea0:	vmovaps -0x1d0(%rbp),%ymm2
     7d50ea8:	vmulps %ymm0,%ymm1,%ymm0
     7d50eac:	vmovaps %ymm1,-0x2d0(%rbp)
     7d50eb4:	vfmadd213ps -0x90(%rbp),%ymm2,%ymm0
     7d50ebd:	vmovaps (%rcx),%ymm5
     7d50ec1:	vxorps -0x1b0(%rbp),%ymm0,%ymm0
     7d50ec9:	mov    (%r12),%rcx
     7d50ecd:	vmovaps %ymm5,-0x2b0(%rbp)
     7d50ed5:	vaddps %ymm0,%ymm5,%ymm0
     7d50ed9:	vmovaps (%rcx),%ymm4
     7d50edd:	mov    0x20(%r12),%rcx
     7d50ee2:	vmovaps %ymm4,-0x290(%rbp)
     7d50eea:	vmulps %ymm4,%ymm0,%ymm6
     7d50eee:	vmovaps -0x310(%rbp),%ymm0
     7d50ef6:	vmulps (%rcx),%ymm0,%ymm7
     7d50efa:	vmovaps %ymm6,-0x1f0(%rbp)
     7d50f02:	vmovaps %ymm7,%ymm0
     7d50f06:	vmovaps %ymm7,-0x270(%rbp)
     7d50f0e:	call   1018bf0 <Sleef_expf8_u10@plt>
     7d50f13:	mov    0x18(%r12),%rcx
     7d50f18:	vmovaps -0x1f0(%rbp),%ymm6
     7d50f20:	vmovaps (%rcx),%ymm2
     7d50f24:	vmulps %ymm2,%ymm0,%ymm0
     7d50f28:	vmovaps %ymm2,-0x250(%rbp)
     7d50f30:	vfmadd132ps -0xd0(%rbp),%ymm6,%ymm0
     7d50f39:	vmulps -0x210(%rbp),%ymm0,%ymm6
     7d50f41:	vmovaps -0x2f0(%rbp),%ymm3
     7d50f49:	vmovaps %ymm3,%ymm0
     7d50f4d:	vmovaps %ymm6,-0x1f0(%rbp)
     7d50f55:	call   1018bf0 <Sleef_expf8_u10@plt>
     7d50f5a:	vmovaps -0x2d0(%rbp),%ymm1
     7d50f62:	vxorps -0xb0(%rbp),%ymm0,%ymm0
     7d50f6a:	vmovaps -0x90(%rbp),%ymm5
     7d50f72:	vmovaps -0x290(%rbp),%ymm4
     7d50f7a:	vmulps %ymm0,%ymm1,%ymm1
     7d50f7e:	vmovaps -0x270(%rbp),%ymm7
     7d50f86:	vfmadd132ps -0x1d0(%rbp),%ymm5,%ymm1
     7d50f8f:	vmovaps -0x2b0(%rbp),%ymm5
     7d50f97:	vxorps -0x1b0(%rbp),%ymm1,%ymm0
     7d50f9f:	vaddps %ymm0,%ymm5,%ymm5
     7d50fa3:	vmovaps %ymm7,%ymm0
     7d50fa7:	vmulps %ymm4,%ymm5,%ymm3
     7d50fab:	vmovaps %ymm3,-0x1b0(%rbp)
     7d50fb3:	call   1018bf0 <Sleef_expf8_u10@plt>
     7d50fb8:	vmovaps -0x250(%rbp),%ymm2
     7d50fc0:	vmovaps -0x1b0(%rbp),%ymm3
     7d50fc8:	vmovaps -0x1f0(%rbp),%ymm6
     7d50fd0:	vmulps %ymm0,%ymm2,%ymm2
     7d50fd4:	vfmadd132ps -0xd0(%rbp),%ymm3,%ymm2
     7d50fdd:	vmovups %ymm6,-0x40(%r14)
     7d50fe3:	vmulps -0x230(%rbp),%ymm2,%ymm0
     7d50feb:	vmovups %ymm0,-0x20(%r14)
     7d50ff1:	cmp    %r15,%rbx
     7d50ff4:	jl     7d50dd0 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x140>
     7d50ffa:	mov    -0x348(%rbp),%rax
     7d51001:	mov    -0x330(%rbp),%rsi
     7d51008:	mov    -0x338(%rbp),%r8
     7d5100f:	mov    -0x340(%rbp),%r15
     7d51016:	mov    -0x350(%rbp),%rdx
     7d5101d:	cmp    %rax,%rbx
     7d51020:	jge    7d51570 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x8e0>
     7d51026:	xor    %ecx,%ecx
     7d51028:	cmp    $0x1,%rdx
     7d5102c:	movq   $0x4,-0x50(%rbp)
     7d51034:	setne  %cl
     7d51037:	shl    $0x2,%rcx
     7d5103b:	cmp    $0x2,%rdx
     7d5103f:	setne  %dl
     7d51042:	mov    %rcx,-0x48(%rbp)
     7d51046:	movzbl %dl,%edx
     7d51049:	shl    $0x2,%rdx
     7d5104d:	vzeroupper
     7d51050:	jmp    7d51470 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x7e0>
     7d51055:	nopl   (%rax)
     7d51058:	lea    -0xf(%rax),%rdi
     7d5105c:	vxorps %xmm3,%xmm3,%xmm3
     7d51060:	cmp    $0xf,%rax
     7d51064:	jle    7d5158b <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x8fb>
     7d5106a:	mov    %rsi,-0x340(%rbp)
     7d51071:	mov    %r8,%r14
     7d51074:	mov    %rsi,%r13
     7d51077:	xor    %ebx,%ebx
     7d51079:	vbroadcastss 0xad3915e(%rip),%ymm4        # 12a8a1e0 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x4a0>
     7d51082:	mov    %rdi,-0x338(%rbp)
     7d51089:	vbroadcastss 0xad3a52e(%rip),%ymm7        # 12a8b5c0 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1880>
     7d51092:	mov    %r8,-0x348(%rbp)
     7d51099:	vbroadcastss 0xad3a53e(%rip),%ymm1        # 12a8b5e0 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x18a0>
     7d510a2:	vmovaps %ymm4,-0xb0(%rbp)
     7d510aa:	vbroadcastss 0xad3a4cd(%rip),%ymm4        # 12a8b580 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1840>
     7d510b3:	vmovaps %ymm7,-0x130(%rbp)
     7d510bb:	vbroadcastss 0xad3a55c(%rip),%ymm7        # 12a8b620 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x18e0>
     7d510c4:	vmovaps %ymm4,-0xf0(%rbp)
     7d510cc:	vbroadcastss 0xad3918b(%rip),%ymm4        # 12a8a260 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x520>
     7d510d5:	mov    %rax,-0x350(%rbp)
     7d510dc:	vmovaps %ymm4,-0x90(%rbp)
     7d510e4:	vbroadcastss 0xad3a4b3(%rip),%ymm4        # 12a8b5a0 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1860>
     7d510ed:	mov    %rdx,-0x310(%rbp)
     7d510f4:	vmovaps %ymm4,-0x110(%rbp)
     7d510fc:	vbroadcastss 0xad3a4fb(%rip),%ymm4        # 12a8b600 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x18c0>
     7d51105:	vmovaps %ymm1,-0x150(%rbp)
     7d5110d:	vmovaps %ymm4,-0x190(%rbp)
     7d51115:	vmovaps %ymm7,-0x170(%rbp)
     7d5111d:	vmovaps %ymm3,-0x330(%rbp)
     7d51125:	nopl   (%rax)
     7d51128:	vmovups 0x20(%r15,%rbx,4),%ymm4
     7d5112f:	vmovaps -0x330(%rbp),%ymm3
     7d51137:	cmpq   $0x1,-0x310(%rbp)
     7d5113f:	vmovups (%r15,%rbx,4),%ymm5
     7d51145:	vmovaps %ymm4,-0xd0(%rbp)
     7d5114d:	vmovaps %ymm3,%ymm6
     7d51151:	je     7d5115e <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x4ce>
     7d51153:	vmovups (%r14),%ymm6
     7d51158:	vmovups 0x20(%r14),%ymm3
     7d5115e:	vmovaps %ymm3,-0x2f0(%rbp)
     7d51166:	add    $0x10,%rbx
     7d5116a:	add    $0x40,%r13
     7d5116e:	mov    0x10(%r12),%rcx
     7d51173:	vmovaps -0xb0(%rbp),%ymm3
     7d5117b:	vmovaps %ymm6,-0x2d0(%rbp)
     7d51183:	add    $0x40,%r14
     7d51187:	vmovaps -0x90(%rbp),%ymm6
     7d5118f:	vmovaps (%rcx),%ymm1
     7d51193:	vmovaps -0x110(%rbp),%ymm7
     7d5119b:	vmovaps %ymm5,-0x210(%rbp)
     7d511a3:	vmulps %ymm5,%ymm1,%ymm0
     7d511a7:	vmovaps %ymm1,-0x2b0(%rbp)
     7d511af:	vandps %ymm3,%ymm0,%ymm4
     7d511b3:	vxorps %ymm0,%ymm4,%ymm2
     7d511b7:	vmovaps %ymm4,-0x1f0(%rbp)
     7d511bf:	vfmadd132ps -0xf0(%rbp),%ymm6,%ymm2
     7d511c8:	vmulps %ymm0,%ymm0,%ymm0
     7d511cc:	vdivps %ymm2,%ymm6,%ymm2
     7d511d0:	vxorps %ymm3,%ymm0,%ymm0
     7d511d4:	vfmadd213ps -0x130(%rbp),%ymm2,%ymm7
     7d511dd:	vfmadd213ps -0x150(%rbp),%ymm2,%ymm7
     7d511e6:	vfmadd213ps -0x190(%rbp),%ymm2,%ymm7
     7d511ef:	vmovaps %ymm2,-0x1d0(%rbp)
     7d511f7:	vmovaps %ymm7,%ymm11
     7d511fb:	vfmadd213ps -0x170(%rbp),%ymm2,%ymm11
     7d51204:	vmovaps %ymm11,-0x1b0(%rbp)
     7d5120c:	call   1018bf0 <Sleef_expf8_u10@plt>
     7d51211:	vmovaps -0x1d0(%rbp),%ymm2
     7d51219:	mov    0x8(%r12),%rcx
     7d5121e:	vxorps -0xb0(%rbp),%ymm0,%ymm0
     7d51226:	vmovaps -0x1b0(%rbp),%ymm11
     7d5122e:	vmovaps -0x210(%rbp),%ymm5
     7d51236:	vmovaps -0x1f0(%rbp),%ymm4
     7d5123e:	vmulps %ymm2,%ymm0,%ymm0
     7d51242:	vmovaps (%rcx),%ymm9
     7d51246:	mov    (%r12),%rcx
     7d5124a:	vfmadd213ps -0x90(%rbp),%ymm11,%ymm0
     7d51253:	vmovaps %ymm5,-0x1d0(%rbp)
     7d5125b:	vmovaps (%rcx),%ymm7
     7d5125f:	mov    0x20(%r12),%rcx
     7d51264:	vmovaps %ymm9,-0x290(%rbp)
     7d5126c:	vmovaps (%rcx),%ymm8
     7d51270:	vmovaps %ymm7,-0x270(%rbp)
     7d51278:	vxorps %ymm0,%ymm4,%ymm4
     7d5127c:	vmovaps %ymm8,-0x250(%rbp)
     7d51284:	vmulps %ymm5,%ymm5,%ymm0
     7d51288:	vaddps %ymm4,%ymm9,%ymm4
     7d5128c:	vmulps %ymm7,%ymm4,%ymm2
     7d51290:	vmulps %ymm8,%ymm0,%ymm0
     7d51295:	vmovaps %ymm2,-0x1b0(%rbp)
     7d5129d:	call   1018bf0 <Sleef_expf8_u10@plt>
     7d512a2:	mov    0x18(%r12),%rcx
     7d512a7:	vmovaps -0x1d0(%rbp),%ymm5
     7d512af:	vmovaps -0x2d0(%rbp),%ymm6
     7d512b7:	vmovaps -0x2b0(%rbp),%ymm1
     7d512bf:	vmovaps (%rcx),%ymm2
     7d512c3:	vmulps %ymm0,%ymm2,%ymm4
     7d512c7:	vmovaps %ymm2,-0x230(%rbp)
     7d512cf:	vfmadd213ps -0x1b0(%rbp),%ymm5,%ymm4
     7d512d8:	vmulps %ymm6,%ymm4,%ymm4
     7d512dc:	vmovaps %ymm4,-0x210(%rbp)
     7d512e4:	vmulps -0xd0(%rbp),%ymm1,%ymm0
     7d512ec:	vmovaps -0xb0(%rbp),%ymm3
     7d512f4:	vmovaps -0x90(%rbp),%ymm6
     7d512fc:	vmovaps -0x110(%rbp),%ymm7
     7d51304:	vandps %ymm3,%ymm0,%ymm5
     7d51308:	vxorps %ymm0,%ymm5,%ymm1
     7d5130c:	vmovaps %ymm5,-0x1f0(%rbp)
     7d51314:	vfmadd132ps -0xf0(%rbp),%ymm6,%ymm1
     7d5131d:	vmulps %ymm0,%ymm0,%ymm0
     7d51321:	vdivps %ymm1,%ymm6,%ymm1
     7d51325:	vxorps %ymm3,%ymm0,%ymm0
     7d51329:	vfmadd213ps -0x130(%rbp),%ymm1,%ymm7
     7d51332:	vmovaps %ymm1,-0x1d0(%rbp)
     7d5133a:	vmovaps %ymm7,%ymm6
     7d5133e:	vfmadd213ps -0x150(%rbp),%ymm1,%ymm6
     7d51347:	vfmadd213ps -0x190(%rbp),%ymm1,%ymm6
     7d51350:	vmovaps %ymm6,%ymm7
     7d51354:	vfmadd213ps -0x170(%rbp),%ymm1,%ymm7
     7d5135d:	vmovaps %ymm7,-0x1b0(%rbp)
     7d51365:	call   1018bf0 <Sleef_expf8_u10@plt>
     7d5136a:	vmovaps -0x1d0(%rbp),%ymm1
     7d51372:	vxorps -0xb0(%rbp),%ymm0,%ymm0
     7d5137a:	vmovaps -0x1b0(%rbp),%ymm7
     7d51382:	vmovaps -0xd0(%rbp),%ymm4
     7d5138a:	vmulps %ymm0,%ymm1,%ymm1
     7d5138e:	vmovaps -0x1f0(%rbp),%ymm5
     7d51396:	vmovaps -0x290(%rbp),%ymm9
     7d5139e:	vmulps %ymm4,%ymm4,%ymm0
     7d513a2:	vmovaps -0x250(%rbp),%ymm8
     7d513aa:	vfmadd213ps -0x90(%rbp),%ymm7,%ymm1
     7d513b3:	vmovaps -0x270(%rbp),%ymm7
     7d513bb:	vmulps %ymm8,%ymm0,%ymm0
     7d513c0:	vxorps %ymm1,%ymm5,%ymm5
     7d513c4:	vaddps %ymm9,%ymm5,%ymm5
     7d513c9:	vmulps %ymm7,%ymm5,%ymm6
     7d513cd:	vmovaps %ymm6,-0x1b0(%rbp)
     7d513d5:	call   1018bf0 <Sleef_expf8_u10@plt>
     7d513da:	vmovaps -0x230(%rbp),%ymm2
     7d513e2:	vmovaps -0xd0(%rbp),%ymm4
     7d513ea:	vmovaps -0x2f0(%rbp),%ymm3
     7d513f2:	mov    -0x338(%rbp),%rax
     7d513f9:	vmulps %ymm0,%ymm2,%ymm2
     7d513fd:	vfmadd213ps -0x1b0(%rbp),%ymm4,%ymm2
     7d51406:	vmovaps -0x210(%rbp),%ymm4
     7d5140e:	vmovups %ymm4,-0x40(%r13)
     7d51414:	vmulps %ymm3,%ymm2,%ymm2
     7d51418:	vmovups %ymm2,-0x20(%r13)
     7d5141e:	cmp    %rax,%rbx
     7d51421:	jl     7d51128 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x498>
     7d51427:	mov    -0x350(%rbp),%rax
     7d5142e:	mov    -0x340(%rbp),%rsi
     7d51435:	mov    -0x348(%rbp),%r8
     7d5143c:	mov    -0x310(%rbp),%rdx
     7d51443:	cmp    %rax,%rbx
     7d51446:	jge    7d51570 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x8e0>
     7d5144c:	test   %rdx,%rdx
     7d5144f:	jg     7d51026 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x396>
     7d51455:	vzeroupper
     7d51458:	mov    $0x4,%edi
     7d5145d:	mov    $0x4,%edx
     7d51462:	vmovq  %rdi,%xmm0
     7d51467:	vpunpcklqdq %xmm0,%xmm0,%xmm0
     7d5146b:	vmovdqa %xmm0,-0x50(%rbp)
     7d51470:	mov    -0x50(%rbp),%rcx
     7d51474:	mov    -0x48(%rbp),%rdi
     7d51478:	mov    %rdx,%r14
     7d5147b:	mov    %rdx,-0x40(%rbp)
     7d5147f:	imul   %rbx,%r14
     7d51483:	mov    %rdx,-0x110(%rbp)
     7d5148a:	mov    %rdi,%r13
     7d5148d:	mov    %rcx,%r12
     7d51490:	mov    %rdi,-0xf0(%rbp)
     7d51497:	imul   %rbx,%r13
     7d5149b:	mov    %rax,-0x130(%rbp)
     7d514a2:	imul   %rbx,%r12
     7d514a6:	add    %r15,%r14
     7d514a9:	mov    %rcx,%r15
     7d514ac:	add    %r8,%r13
     7d514af:	add    %rsi,%r12
     7d514b2:	nopw   0x0(%rax,%rax,1)
     7d514b8:	vmovss (%r14),%xmm2
     7d514bd:	vmovss 0x0(%r13),%xmm7
     7d514c3:	add    $0x1,%rbx
     7d514c7:	vmulss 0xad3a171(%rip),%xmm2,%xmm0        # 12a8b640 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x1900>
     7d514cf:	vmovss %xmm7,-0x90(%rbp)
     7d514d7:	vmovss %xmm2,-0xd0(%rbp)
     7d514df:	call   fee320 <erff@plt>
     7d514e4:	vmovss -0xd0(%rbp),%xmm2
     7d514ec:	vmovss %xmm0,-0xb0(%rbp)
     7d514f4:	vmulss %xmm2,%xmm2,%xmm0
     7d514f8:	vmulss 0xa5bac28(%rip),%xmm0,%xmm0        # 1230c128 <_ZTSN2at6native12ConjFallbackE+0x88>
     7d51500:	call   fd77f0 <expf@plt>
     7d51505:	vmulss 0xa5bb427(%rip),%xmm0,%xmm0        # 1230c934 <_ZTSN2at6native12ConjFallbackE+0x894>
     7d5150d:	vmovss -0xd0(%rbp),%xmm2
     7d51515:	vmovss 0xad38d43(%rip),%xmm5        # 12a8a260 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x520>
     7d5151d:	vaddss -0xb0(%rbp),%xmm5,%xmm1
     7d51525:	mov    -0x110(%rbp),%rax
     7d5152c:	add    %rax,%r14
     7d5152f:	mov    -0xf0(%rbp),%rax
     7d51536:	vmulss %xmm2,%xmm0,%xmm0
     7d5153a:	vfmadd231ss 0xad39cdd(%rip),%xmm1,%xmm0        # 12a8b220 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x14e0>
     7d51543:	add    %rax,%r13
     7d51546:	vmulss -0x90(%rbp),%xmm0,%xmm0
     7d5154e:	vmovss %xmm0,(%r12)
     7d51554:	add    %r15,%r12
     7d51557:	cmp    %rbx,-0x130(%rbp)
     7d5155e:	jne    7d514b8 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x828>
     7d51564:	jmp    7d51573 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x8e3>
     7d51566:	test   %rax,%rax
     7d51569:	jg     7d51597 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x907>
     7d5156b:	nopl   0x0(%rax,%rax,1)
     7d51570:	vzeroupper
     7d51573:	add    $0x320,%rsp
     7d5157a:	pop    %rbx
     7d5157b:	pop    %r10
     7d5157d:	pop    %r12
     7d5157f:	pop    %r13
     7d51581:	pop    %r14
     7d51583:	pop    %r15
     7d51585:	pop    %rbp
     7d51586:	lea    -0x8(%r10),%rsp
     7d5158a:	ret
     7d5158b:	test   %rax,%rax
     7d5158e:	jle    7d51573 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x8e3>
     7d51590:	xor    %ebx,%ebx
     7d51592:	jmp    7d51458 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x7c8>
     7d51597:	xor    %ebx,%ebx
     7d51599:	jmp    7d51026 <_ZN2at6native4AVX215vectorized_loopIRZZZNS0_12_GLOBAL__N_122GeluBackwardKernelImplERNS_18TensorIteratorBaseENS0_8GeluTypeEENKUlvE2_clEvENKUlvE0_clEvEUlffE_RZZZNS3_22GeluBackwardKernelImplES5_S6_ENKS7_clEvENKS8_clEvEUlNS_3vec4AVX210VectorizedIfEESE_E_EEvPPcllOT_OT0_.isra.0+0x396>
     7d5159e:	xchg   %ax,%ax
