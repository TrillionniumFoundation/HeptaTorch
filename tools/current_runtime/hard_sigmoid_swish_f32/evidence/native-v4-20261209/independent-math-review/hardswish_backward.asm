
/home/qq/heptatorch-cbbf7222-20261208/hard-activations-libcpu-research-v2/disassembly/hardswish_backward.code.bin:     file format binary


Disassembly of section .data:

0000000007d8d3a0 <.data>:
 7d8d3a0:	55                   	push   rbp
 7d8d3a1:	48 89 d0             	mov    rax,rdx
 7d8d3a4:	49 89 c9             	mov    r9,rcx
 7d8d3a7:	48 89 e5             	mov    rbp,rsp
 7d8d3aa:	41 57                	push   r15
 7d8d3ac:	41 56                	push   r14
 7d8d3ae:	41 55                	push   r13
 7d8d3b0:	41 54                	push   r12
 7d8d3b2:	53                   	push   rbx
 7d8d3b3:	48 83 e4 e0          	and    rsp,0xffffffffffffffe0
 7d8d3b7:	c5 fa 6f 3e          	vmovdqu xmm7,XMMWORD PTR [rsi]
 7d8d3bb:	48 8b 56 10          	mov    rdx,QWORD PTR [rsi+0x10]
 7d8d3bf:	4c 8b 50 10          	mov    r10,QWORD PTR [rax+0x10]
 7d8d3c3:	48 89 54 24 f0       	mov    QWORD PTR [rsp-0x10],rdx
 7d8d3c8:	c5 f9 7f 7c 24 e0    	vmovdqa XMMWORD PTR [rsp-0x20],xmm7
 7d8d3ce:	49 83 fa 04          	cmp    r10,0x4
 7d8d3d2:	74 2c                	je     0x7d8d400
 7d8d3d4:	4d 85 d2             	test   r10,r10
 7d8d3d7:	75 0b                	jne    0x7d8d3e4
 7d8d3d9:	48 83 78 08 04       	cmp    QWORD PTR [rax+0x8],0x4
 7d8d3de:	0f 84 5c 02 00 00    	je     0x7d8d640
 7d8d3e4:	4d 85 c0             	test   r8,r8
 7d8d3e7:	0f 8f 5b 01 00 00    	jg     0x7d8d548
 7d8d3ed:	48 8d 65 d8          	lea    rsp,[rbp-0x28]
 7d8d3f1:	5b                   	pop    rbx
 7d8d3f2:	41 5c                	pop    r12
 7d8d3f4:	41 5d                	pop    r13
 7d8d3f6:	41 5e                	pop    r14
 7d8d3f8:	41 5f                	pop    r15
 7d8d3fa:	5d                   	pop    rbp
 7d8d3fb:	c3                   	ret
 7d8d3fc:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
 7d8d400:	48 8b 48 08          	mov    rcx,QWORD PTR [rax+0x8]
 7d8d404:	48 83 f9 04          	cmp    rcx,0x4
 7d8d408:	0f 84 6a 03 00 00    	je     0x7d8d778
 7d8d40e:	48 85 c9             	test   rcx,rcx
 7d8d411:	75 d1                	jne    0x7d8d3e4
 7d8d413:	48 83 38 04          	cmp    QWORD PTR [rax],0x4
 7d8d417:	75 cb                	jne    0x7d8d3e4
 7d8d419:	4d 85 c0             	test   r8,r8
 7d8d41c:	7e cf                	jle    0x7d8d3ed
 7d8d41e:	49 8d 49 f0          	lea    rcx,[r9-0x10]
 7d8d422:	48 8b 74 24 e0       	mov    rsi,QWORD PTR [rsp-0x20]
 7d8d427:	4d 8d 59 f1          	lea    r11,[r9-0xf]
 7d8d42b:	45 31 e4             	xor    r12d,r12d
 7d8d42e:	48 83 e1 f0          	and    rcx,0xfffffffffffffff0
 7d8d432:	48 8b 5c 24 e8       	mov    rbx,QWORD PTR [rsp-0x18]
 7d8d437:	4c 8d 69 10          	lea    r13,[rcx+0x10]
 7d8d43b:	c5 fa 10 0b          	vmovss xmm1,DWORD PTR [rbx]
 7d8d43f:	c4 e2 7d 18 e1       	vbroadcastss ymm4,xmm1
 7d8d444:	49 83 f9 0f          	cmp    r9,0xf
 7d8d448:	0f 8e b6 04 00 00    	jle    0x7d8d904
 7d8d44e:	31 c9                	xor    ecx,ecx
 7d8d450:	4c 8b 57 38          	mov    r10,QWORD PTR [rdi+0x38]
 7d8d454:	4c 8b 77 20          	mov    r14,QWORD PTR [rdi+0x20]
 7d8d458:	c5 fc 10 0c 8a       	vmovups ymm1,YMMWORD PTR [rdx+rcx*4]
 7d8d45d:	c5 fc 10 44 8a 20    	vmovups ymm0,YMMWORD PTR [rdx+rcx*4+0x20]
 7d8d463:	c4 c1 7c 28 1e       	vmovaps ymm3,YMMWORD PTR [r14]
 7d8d468:	c4 c1 7c 28 12       	vmovaps ymm2,YMMWORD PTR [r10]
 7d8d46d:	4c 8b 77 28          	mov    r14,QWORD PTR [rdi+0x28]
 7d8d471:	4c 8b 57 30          	mov    r10,QWORD PTR [rdi+0x30]
 7d8d475:	c5 f4 c2 fa 12       	vcmple_oqps ymm7,ymm1,ymm2
 7d8d47a:	c5 f4 c2 eb 1d       	vcmpge_oqps ymm5,ymm1,ymm3
 7d8d47f:	c5 f4 5e cb          	vdivps ymm1,ymm1,ymm3
 7d8d483:	c4 c1 7c 28 36       	vmovaps ymm6,YMMWORD PTR [r14]
 7d8d488:	c5 fc c2 d2 12       	vcmple_oqps ymm2,ymm0,ymm2
 7d8d48d:	c5 f4 58 ce          	vaddps ymm1,ymm1,ymm6
 7d8d491:	c5 f4 59 cc          	vmulps ymm1,ymm1,ymm4
 7d8d495:	c4 e3 75 4a cc 50    	vblendvps ymm1,ymm1,ymm4,ymm5
 7d8d49b:	c4 c1 7c 28 2a       	vmovaps ymm5,YMMWORD PTR [r10]
 7d8d4a0:	c4 e3 75 4a cd 70    	vblendvps ymm1,ymm1,ymm5,ymm7
 7d8d4a6:	c5 fc c2 fb 1d       	vcmpge_oqps ymm7,ymm0,ymm3
 7d8d4ab:	c5 fc 5e c3          	vdivps ymm0,ymm0,ymm3
 7d8d4af:	c5 fc 11 0c 8e       	vmovups YMMWORD PTR [rsi+rcx*4],ymm1
 7d8d4b4:	c5 fc 58 c6          	vaddps ymm0,ymm0,ymm6
 7d8d4b8:	c5 fc 59 c4          	vmulps ymm0,ymm0,ymm4
 7d8d4bc:	c4 e3 7d 4a c4 70    	vblendvps ymm0,ymm0,ymm4,ymm7
 7d8d4c2:	c4 e3 7d 4a c5 20    	vblendvps ymm0,ymm0,ymm5,ymm2
 7d8d4c8:	c5 fc 11 44 8e 20    	vmovups YMMWORD PTR [rsi+rcx*4+0x20],ymm0
 7d8d4ce:	48 83 c1 10          	add    rcx,0x10
 7d8d4d2:	49 39 cb             	cmp    r11,rcx
 7d8d4d5:	0f 8f 75 ff ff ff    	jg     0x7d8d450
 7d8d4db:	4d 39 e9             	cmp    r9,r13
 7d8d4de:	0f 8e cb 03 00 00    	jle    0x7d8d8af
 7d8d4e4:	c5 fa 10 0b          	vmovss xmm1,DWORD PTR [rbx]
 7d8d4e8:	4c 89 e9             	mov    rcx,r13
 7d8d4eb:	4c 8b 37             	mov    r14,QWORD PTR [rdi]
 7d8d4ee:	eb 36                	jmp    0x7d8d526
 7d8d4f0:	4c 8b 57 10          	mov    r10,QWORD PTR [rdi+0x10]
 7d8d4f4:	c4 c1 7a 10 12       	vmovss xmm2,DWORD PTR [r10]
 7d8d4f9:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d8d4fd:	76 11                	jbe    0x7d8d510
 7d8d4ff:	c5 fa 5e c2          	vdivss xmm0,xmm0,xmm2
 7d8d503:	4c 8b 57 18          	mov    r10,QWORD PTR [rdi+0x18]
 7d8d507:	c4 c1 7a 58 02       	vaddss xmm0,xmm0,DWORD PTR [r10]
 7d8d50c:	c5 f2 59 c8          	vmulss xmm1,xmm1,xmm0
 7d8d510:	c5 fa 11 0c 8e       	vmovss DWORD PTR [rsi+rcx*4],xmm1
 7d8d515:	48 83 c1 01          	add    rcx,0x1
 7d8d519:	49 39 c9             	cmp    r9,rcx
 7d8d51c:	0f 8e 8d 03 00 00    	jle    0x7d8d8af
 7d8d522:	c5 fa 10 0b          	vmovss xmm1,DWORD PTR [rbx]
 7d8d526:	c5 fa 10 04 8a       	vmovss xmm0,DWORD PTR [rdx+rcx*4]
 7d8d52b:	c4 c1 7a 10 16       	vmovss xmm2,DWORD PTR [r14]
 7d8d530:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d8d534:	72 ba                	jb     0x7d8d4f0
 7d8d536:	4c 8b 57 08          	mov    r10,QWORD PTR [rdi+0x8]
 7d8d53a:	c4 c1 7a 10 0a       	vmovss xmm1,DWORD PTR [r10]
 7d8d53f:	eb cf                	jmp    0x7d8d510
 7d8d541:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
 7d8d548:	48 8b 70 18          	mov    rsi,QWORD PTR [rax+0x18]
 7d8d54c:	48 8b 18             	mov    rbx,QWORD PTR [rax]
 7d8d54f:	4c 8b 60 08          	mov    r12,QWORD PTR [rax+0x8]
 7d8d553:	48 8b 54 24 e0       	mov    rdx,QWORD PTR [rsp-0x20]
 7d8d558:	48 8b 4c 24 e8       	mov    rcx,QWORD PTR [rsp-0x18]
 7d8d55d:	4c 8b 74 24 f0       	mov    r14,QWORD PTR [rsp-0x10]
 7d8d562:	48 89 74 24 d0       	mov    QWORD PTR [rsp-0x30],rsi
 7d8d567:	48 8b 70 20          	mov    rsi,QWORD PTR [rax+0x20]
 7d8d56b:	48 8b 40 28          	mov    rax,QWORD PTR [rax+0x28]
 7d8d56f:	48 89 74 24 c8       	mov    QWORD PTR [rsp-0x38],rsi
 7d8d574:	48 89 44 24 c0       	mov    QWORD PTR [rsp-0x40],rax
 7d8d579:	4d 85 c9             	test   r9,r9
 7d8d57c:	0f 8e 6b fe ff ff    	jle    0x7d8d3ed
 7d8d582:	4c 8b 2f             	mov    r13,QWORD PTR [rdi]
 7d8d585:	4c 89 44 24 b8       	mov    QWORD PTR [rsp-0x48],r8
 7d8d58a:	49 89 cb             	mov    r11,rcx
 7d8d58d:	45 31 ff             	xor    r15d,r15d
 7d8d590:	49 89 d0             	mov    r8,rdx
 7d8d593:	4c 89 44 24 d8       	mov    QWORD PTR [rsp-0x28],r8
 7d8d598:	4c 89 c6             	mov    rsi,r8
 7d8d59b:	4c 89 d9             	mov    rcx,r11
 7d8d59e:	4c 89 f2             	mov    rdx,r14
 7d8d5a1:	31 c0                	xor    eax,eax
 7d8d5a3:	eb 39                	jmp    0x7d8d5de
 7d8d5a5:	0f 1f 00             	nop    DWORD PTR [rax]
 7d8d5a8:	4c 8b 47 10          	mov    r8,QWORD PTR [rdi+0x10]
 7d8d5ac:	c4 c1 7a 10 10       	vmovss xmm2,DWORD PTR [r8]
 7d8d5b1:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d8d5b5:	76 11                	jbe    0x7d8d5c8
 7d8d5b7:	c5 fa 5e c2          	vdivss xmm0,xmm0,xmm2
 7d8d5bb:	4c 8b 47 18          	mov    r8,QWORD PTR [rdi+0x18]
 7d8d5bf:	c4 c1 7a 58 00       	vaddss xmm0,xmm0,DWORD PTR [r8]
 7d8d5c4:	c5 f2 59 c8          	vmulss xmm1,xmm1,xmm0
 7d8d5c8:	48 83 c0 01          	add    rax,0x1
 7d8d5cc:	c5 fa 11 0e          	vmovss DWORD PTR [rsi],xmm1
 7d8d5d0:	4c 01 d2             	add    rdx,r10
 7d8d5d3:	4c 01 e1             	add    rcx,r12
 7d8d5d6:	48 01 de             	add    rsi,rbx
 7d8d5d9:	49 39 c1             	cmp    r9,rax
 7d8d5dc:	74 22                	je     0x7d8d600
 7d8d5de:	c5 fa 10 02          	vmovss xmm0,DWORD PTR [rdx]
 7d8d5e2:	c4 c1 7a 10 55 00    	vmovss xmm2,DWORD PTR [r13+0x0]
 7d8d5e8:	c5 fa 10 09          	vmovss xmm1,DWORD PTR [rcx]
 7d8d5ec:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d8d5f0:	72 b6                	jb     0x7d8d5a8
 7d8d5f2:	4c 8b 47 08          	mov    r8,QWORD PTR [rdi+0x8]
 7d8d5f6:	c4 c1 7a 10 08       	vmovss xmm1,DWORD PTR [r8]
 7d8d5fb:	eb cb                	jmp    0x7d8d5c8
 7d8d5fd:	0f 1f 00             	nop    DWORD PTR [rax]
 7d8d600:	48 8b 44 24 c0       	mov    rax,QWORD PTR [rsp-0x40]
 7d8d605:	4c 8b 44 24 d8       	mov    r8,QWORD PTR [rsp-0x28]
 7d8d60a:	49 83 c7 01          	add    r15,0x1
 7d8d60e:	49 01 c6             	add    r14,rax
 7d8d611:	48 8b 44 24 c8       	mov    rax,QWORD PTR [rsp-0x38]
 7d8d616:	49 01 c3             	add    r11,rax
 7d8d619:	48 8b 44 24 d0       	mov    rax,QWORD PTR [rsp-0x30]
 7d8d61e:	49 01 c0             	add    r8,rax
 7d8d621:	48 8b 44 24 b8       	mov    rax,QWORD PTR [rsp-0x48]
 7d8d626:	49 39 c7             	cmp    r15,rax
 7d8d629:	0f 85 64 ff ff ff    	jne    0x7d8d593
 7d8d62f:	48 8d 65 d8          	lea    rsp,[rbp-0x28]
 7d8d633:	5b                   	pop    rbx
 7d8d634:	41 5c                	pop    r12
 7d8d636:	41 5d                	pop    r13
 7d8d638:	41 5e                	pop    r14
 7d8d63a:	41 5f                	pop    r15
 7d8d63c:	5d                   	pop    rbp
 7d8d63d:	c3                   	ret
 7d8d63e:	66 90                	xchg   ax,ax
 7d8d640:	48 83 38 04          	cmp    QWORD PTR [rax],0x4
 7d8d644:	0f 85 9a fd ff ff    	jne    0x7d8d3e4
 7d8d64a:	4d 85 c0             	test   r8,r8
 7d8d64d:	0f 8e 9a fd ff ff    	jle    0x7d8d3ed
 7d8d653:	48 8d 59 f1          	lea    rbx,[rcx-0xf]
 7d8d657:	48 8d 49 f0          	lea    rcx,[rcx-0x10]
 7d8d65b:	48 8b 74 24 e0       	mov    rsi,QWORD PTR [rsp-0x20]
 7d8d660:	45 31 e4             	xor    r12d,r12d
 7d8d663:	48 83 e1 f0          	and    rcx,0xfffffffffffffff0
 7d8d667:	4c 8b 54 24 e8       	mov    r10,QWORD PTR [rsp-0x18]
 7d8d66c:	c5 c9 ef f6          	vpxor  xmm6,xmm6,xmm6
 7d8d670:	4c 8d 69 10          	lea    r13,[rcx+0x10]
 7d8d674:	c5 fa 10 02          	vmovss xmm0,DWORD PTR [rdx]
 7d8d678:	c4 e2 7d 18 e0       	vbroadcastss ymm4,xmm0
 7d8d67d:	49 83 f9 0f          	cmp    r9,0xf
 7d8d681:	0f 8e 89 02 00 00    	jle    0x7d8d910
 7d8d687:	31 c9                	xor    ecx,ecx
 7d8d689:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
 7d8d690:	4c 8b 77 20          	mov    r14,QWORD PTR [rdi+0x20]
 7d8d694:	4c 8b 5f 38          	mov    r11,QWORD PTR [rdi+0x38]
 7d8d698:	c4 c1 7c 28 06       	vmovaps ymm0,YMMWORD PTR [r14]
 7d8d69d:	4c 8b 77 28          	mov    r14,QWORD PTR [rdi+0x28]
 7d8d6a1:	c4 c1 5c c2 13 12    	vcmple_oqps ymm2,ymm4,YMMWORD PTR [r11]
 7d8d6a7:	4c 8b 5f 30          	mov    r11,QWORD PTR [rdi+0x30]
 7d8d6ab:	c5 dc c2 d8 1d       	vcmpge_oqps ymm3,ymm4,ymm0
 7d8d6b0:	c5 dc 5e c0          	vdivps ymm0,ymm4,ymm0
 7d8d6b4:	c5 cd 66 d2          	vpcmpgtd ymm2,ymm6,ymm2
 7d8d6b8:	c4 c1 7c 28 2b       	vmovaps ymm5,YMMWORD PTR [r11]
 7d8d6bd:	c5 cd 66 db          	vpcmpgtd ymm3,ymm6,ymm3
 7d8d6c1:	c4 c1 7c 58 06       	vaddps ymm0,ymm0,YMMWORD PTR [r14]
 7d8d6c6:	c4 c1 7c 59 0c 8a    	vmulps ymm1,ymm0,YMMWORD PTR [r10+rcx*4]
 7d8d6cc:	c4 c1 7c 59 44 8a 20 	vmulps ymm0,ymm0,YMMWORD PTR [r10+rcx*4+0x20]
 7d8d6d3:	c4 c3 75 4a 0c 8a 30 	vblendvps ymm1,ymm1,YMMWORD PTR [r10+rcx*4],ymm3
 7d8d6da:	c4 c3 7d 4a 44 8a 20 	vblendvps ymm0,ymm0,YMMWORD PTR [r10+rcx*4+0x20],ymm3
 7d8d6e1:	30 
 7d8d6e2:	c4 e3 75 4a cd 20    	vblendvps ymm1,ymm1,ymm5,ymm2
 7d8d6e8:	c4 e3 7d 4a c5 20    	vblendvps ymm0,ymm0,ymm5,ymm2
 7d8d6ee:	c5 fc 11 0c 8e       	vmovups YMMWORD PTR [rsi+rcx*4],ymm1
 7d8d6f3:	c5 fc 11 44 8e 20    	vmovups YMMWORD PTR [rsi+rcx*4+0x20],ymm0
 7d8d6f9:	48 83 c1 10          	add    rcx,0x10
 7d8d6fd:	48 39 d9             	cmp    rcx,rbx
 7d8d700:	7c 8e                	jl     0x7d8d690
 7d8d702:	4d 39 e9             	cmp    r9,r13
 7d8d705:	0f 8e c5 01 00 00    	jle    0x7d8d8d0
 7d8d70b:	c5 fa 10 02          	vmovss xmm0,DWORD PTR [rdx]
 7d8d70f:	4c 89 e9             	mov    rcx,r13
 7d8d712:	4c 8b 37             	mov    r14,QWORD PTR [rdi]
 7d8d715:	eb 3f                	jmp    0x7d8d756
 7d8d717:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
 7d8d71e:	00 00 
 7d8d720:	4c 8b 5f 10          	mov    r11,QWORD PTR [rdi+0x10]
 7d8d724:	c4 c1 7a 10 13       	vmovss xmm2,DWORD PTR [r11]
 7d8d729:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d8d72d:	76 11                	jbe    0x7d8d740
 7d8d72f:	c5 fa 5e c2          	vdivss xmm0,xmm0,xmm2
 7d8d733:	4c 8b 5f 18          	mov    r11,QWORD PTR [rdi+0x18]
 7d8d737:	c4 c1 7a 58 03       	vaddss xmm0,xmm0,DWORD PTR [r11]
 7d8d73c:	c5 f2 59 c8          	vmulss xmm1,xmm1,xmm0
 7d8d740:	c5 fa 11 0c 8e       	vmovss DWORD PTR [rsi+rcx*4],xmm1
 7d8d745:	48 83 c1 01          	add    rcx,0x1
 7d8d749:	49 39 c9             	cmp    r9,rcx
 7d8d74c:	0f 8e 7e 01 00 00    	jle    0x7d8d8d0
 7d8d752:	c5 fa 10 02          	vmovss xmm0,DWORD PTR [rdx]
 7d8d756:	c4 c1 7a 10 16       	vmovss xmm2,DWORD PTR [r14]
 7d8d75b:	c4 c1 7a 10 0c 8a    	vmovss xmm1,DWORD PTR [r10+rcx*4]
 7d8d761:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d8d765:	72 b9                	jb     0x7d8d720
 7d8d767:	4c 8b 5f 08          	mov    r11,QWORD PTR [rdi+0x8]
 7d8d76b:	c4 c1 7a 10 0b       	vmovss xmm1,DWORD PTR [r11]
 7d8d770:	eb ce                	jmp    0x7d8d740
 7d8d772:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
 7d8d778:	48 83 38 04          	cmp    QWORD PTR [rax],0x4
 7d8d77c:	0f 85 62 fc ff ff    	jne    0x7d8d3e4
 7d8d782:	4d 85 c0             	test   r8,r8
 7d8d785:	0f 8e 62 fc ff ff    	jle    0x7d8d3ed
 7d8d78b:	49 8d 49 f0          	lea    rcx,[r9-0x10]
 7d8d78f:	48 8b 74 24 e0       	mov    rsi,QWORD PTR [rsp-0x20]
 7d8d794:	49 8d 59 f1          	lea    rbx,[r9-0xf]
 7d8d798:	45 31 e4             	xor    r12d,r12d
 7d8d79b:	48 83 e1 f0          	and    rcx,0xfffffffffffffff0
 7d8d79f:	4c 8b 54 24 e8       	mov    r10,QWORD PTR [rsp-0x18]
 7d8d7a4:	4c 8d 69 10          	lea    r13,[rcx+0x10]
 7d8d7a8:	49 83 f9 0f          	cmp    r9,0xf
 7d8d7ac:	0f 8e 6a 01 00 00    	jle    0x7d8d91c
 7d8d7b2:	31 c9                	xor    ecx,ecx
 7d8d7b4:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
 7d8d7b8:	4c 8b 5f 38          	mov    r11,QWORD PTR [rdi+0x38]
 7d8d7bc:	4c 8b 77 20          	mov    r14,QWORD PTR [rdi+0x20]
 7d8d7c0:	c5 fc 10 0c 8a       	vmovups ymm1,YMMWORD PTR [rdx+rcx*4]
 7d8d7c5:	c5 fc 10 44 8a 20    	vmovups ymm0,YMMWORD PTR [rdx+rcx*4+0x20]
 7d8d7cb:	c4 c1 7c 28 1e       	vmovaps ymm3,YMMWORD PTR [r14]
 7d8d7d0:	c4 c1 7c 28 13       	vmovaps ymm2,YMMWORD PTR [r11]
 7d8d7d5:	4c 8b 77 28          	mov    r14,QWORD PTR [rdi+0x28]
 7d8d7d9:	4c 8b 5f 30          	mov    r11,QWORD PTR [rdi+0x30]
 7d8d7dd:	c5 f4 c2 f2 12       	vcmple_oqps ymm6,ymm1,ymm2
 7d8d7e2:	c5 f4 c2 e3 1d       	vcmpge_oqps ymm4,ymm1,ymm3
 7d8d7e7:	c5 f4 5e cb          	vdivps ymm1,ymm1,ymm3
 7d8d7eb:	c4 c1 7c 28 2e       	vmovaps ymm5,YMMWORD PTR [r14]
 7d8d7f0:	c5 fc c2 d2 12       	vcmple_oqps ymm2,ymm0,ymm2
 7d8d7f5:	c5 f4 58 cd          	vaddps ymm1,ymm1,ymm5
 7d8d7f9:	c4 c1 74 59 0c 8a    	vmulps ymm1,ymm1,YMMWORD PTR [r10+rcx*4]
 7d8d7ff:	c4 c3 75 4a 0c 8a 40 	vblendvps ymm1,ymm1,YMMWORD PTR [r10+rcx*4],ymm4
 7d8d806:	c4 c1 7c 28 23       	vmovaps ymm4,YMMWORD PTR [r11]
 7d8d80b:	c4 e3 75 4a cc 60    	vblendvps ymm1,ymm1,ymm4,ymm6
 7d8d811:	c5 fc c2 f3 1d       	vcmpge_oqps ymm6,ymm0,ymm3
 7d8d816:	c5 fc 5e c3          	vdivps ymm0,ymm0,ymm3
 7d8d81a:	c5 fc 58 c5          	vaddps ymm0,ymm0,ymm5
 7d8d81e:	c4 c1 7c 59 44 8a 20 	vmulps ymm0,ymm0,YMMWORD PTR [r10+rcx*4+0x20]
 7d8d825:	c4 c3 7d 4a 44 8a 20 	vblendvps ymm0,ymm0,YMMWORD PTR [r10+rcx*4+0x20],ymm6
 7d8d82c:	60 
 7d8d82d:	c5 fc 11 0c 8e       	vmovups YMMWORD PTR [rsi+rcx*4],ymm1
 7d8d832:	c4 e3 7d 4a c4 20    	vblendvps ymm0,ymm0,ymm4,ymm2
 7d8d838:	c5 fc 11 44 8e 20    	vmovups YMMWORD PTR [rsi+rcx*4+0x20],ymm0
 7d8d83e:	48 83 c1 10          	add    rcx,0x10
 7d8d842:	48 39 cb             	cmp    rbx,rcx
 7d8d845:	0f 8f 6d ff ff ff    	jg     0x7d8d7b8
 7d8d84b:	4c 89 e9             	mov    rcx,r13
 7d8d84e:	4d 39 e9             	cmp    r9,r13
 7d8d851:	0f 8e 93 00 00 00    	jle    0x7d8d8ea
 7d8d857:	4c 8b 37             	mov    r14,QWORD PTR [rdi]
 7d8d85a:	eb 32                	jmp    0x7d8d88e
 7d8d85c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
 7d8d860:	4c 8b 5f 10          	mov    r11,QWORD PTR [rdi+0x10]
 7d8d864:	c4 c1 7a 10 13       	vmovss xmm2,DWORD PTR [r11]
 7d8d869:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d8d86d:	76 11                	jbe    0x7d8d880
 7d8d86f:	c5 fa 5e c2          	vdivss xmm0,xmm0,xmm2
 7d8d873:	4c 8b 5f 18          	mov    r11,QWORD PTR [rdi+0x18]
 7d8d877:	c4 c1 7a 58 03       	vaddss xmm0,xmm0,DWORD PTR [r11]
 7d8d87c:	c5 f2 59 c8          	vmulss xmm1,xmm1,xmm0
 7d8d880:	c5 fa 11 0c 8e       	vmovss DWORD PTR [rsi+rcx*4],xmm1
 7d8d885:	48 83 c1 01          	add    rcx,0x1
 7d8d889:	49 39 c9             	cmp    r9,rcx
 7d8d88c:	7e 5c                	jle    0x7d8d8ea
 7d8d88e:	c5 fa 10 04 8a       	vmovss xmm0,DWORD PTR [rdx+rcx*4]
 7d8d893:	c4 c1 7a 10 16       	vmovss xmm2,DWORD PTR [r14]
 7d8d898:	c4 c1 7a 10 0c 8a    	vmovss xmm1,DWORD PTR [r10+rcx*4]
 7d8d89e:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d8d8a2:	72 bc                	jb     0x7d8d860
 7d8d8a4:	4c 8b 5f 08          	mov    r11,QWORD PTR [rdi+0x8]
 7d8d8a8:	c4 c1 7a 10 0b       	vmovss xmm1,DWORD PTR [r11]
 7d8d8ad:	eb d1                	jmp    0x7d8d880
 7d8d8af:	49 83 c4 01          	add    r12,0x1
 7d8d8b3:	48 03 70 18          	add    rsi,QWORD PTR [rax+0x18]
 7d8d8b7:	48 03 58 20          	add    rbx,QWORD PTR [rax+0x20]
 7d8d8bb:	48 03 50 28          	add    rdx,QWORD PTR [rax+0x28]
 7d8d8bf:	4d 39 c4             	cmp    r12,r8
 7d8d8c2:	0f 85 73 fb ff ff    	jne    0x7d8d43b
 7d8d8c8:	c5 f8 77             	vzeroupper
 7d8d8cb:	e9 1d fb ff ff       	jmp    0x7d8d3ed
 7d8d8d0:	49 83 c4 01          	add    r12,0x1
 7d8d8d4:	48 03 70 18          	add    rsi,QWORD PTR [rax+0x18]
 7d8d8d8:	4c 03 50 20          	add    r10,QWORD PTR [rax+0x20]
 7d8d8dc:	48 03 50 28          	add    rdx,QWORD PTR [rax+0x28]
 7d8d8e0:	4d 39 e0             	cmp    r8,r12
 7d8d8e3:	74 e3                	je     0x7d8d8c8
 7d8d8e5:	e9 8a fd ff ff       	jmp    0x7d8d674
 7d8d8ea:	49 83 c4 01          	add    r12,0x1
 7d8d8ee:	48 03 70 18          	add    rsi,QWORD PTR [rax+0x18]
 7d8d8f2:	4c 03 50 20          	add    r10,QWORD PTR [rax+0x20]
 7d8d8f6:	48 03 50 28          	add    rdx,QWORD PTR [rax+0x28]
 7d8d8fa:	4d 39 e0             	cmp    r8,r12
 7d8d8fd:	74 c9                	je     0x7d8d8c8
 7d8d8ff:	e9 a4 fe ff ff       	jmp    0x7d8d7a8
 7d8d904:	4d 85 c9             	test   r9,r9
 7d8d907:	7e a6                	jle    0x7d8d8af
 7d8d909:	31 c9                	xor    ecx,ecx
 7d8d90b:	e9 db fb ff ff       	jmp    0x7d8d4eb
 7d8d910:	4d 85 c9             	test   r9,r9
 7d8d913:	7e bb                	jle    0x7d8d8d0
 7d8d915:	31 c9                	xor    ecx,ecx
 7d8d917:	e9 f6 fd ff ff       	jmp    0x7d8d712
 7d8d91c:	4d 85 c9             	test   r9,r9
 7d8d91f:	7e c9                	jle    0x7d8d8ea
 7d8d921:	31 c9                	xor    ecx,ecx
 7d8d923:	e9 2f ff ff ff       	jmp    0x7d8d857
