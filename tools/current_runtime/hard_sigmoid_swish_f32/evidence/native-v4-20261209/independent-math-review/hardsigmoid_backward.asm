
/home/qq/heptatorch-cbbf7222-20261208/hard-activations-libcpu-research-v2/disassembly/hardsigmoid_backward.code.bin:     file format binary


Disassembly of section .data:

0000000007d7f440 <.data>:
 7d7f440:	55                   	push   rbp
 7d7f441:	49 89 d1             	mov    r9,rdx
 7d7f444:	48 89 f8             	mov    rax,rdi
 7d7f447:	48 89 cf             	mov    rdi,rcx
 7d7f44a:	48 89 e5             	mov    rbp,rsp
 7d7f44d:	41 57                	push   r15
 7d7f44f:	41 56                	push   r14
 7d7f451:	41 55                	push   r13
 7d7f453:	41 54                	push   r12
 7d7f455:	53                   	push   rbx
 7d7f456:	48 83 e4 e0          	and    rsp,0xffffffffffffffe0
 7d7f45a:	48 81 ec 88 00 00 00 	sub    rsp,0x88
 7d7f461:	4c 89 44 24 58       	mov    QWORD PTR [rsp+0x58],r8
 7d7f466:	c5 fa 6f 3e          	vmovdqu xmm7,XMMWORD PTR [rsi]
 7d7f46a:	48 8b 52 10          	mov    rdx,QWORD PTR [rdx+0x10]
 7d7f46e:	48 8b 76 10          	mov    rsi,QWORD PTR [rsi+0x10]
 7d7f472:	c5 f9 7f 7c 24 68    	vmovdqa XMMWORD PTR [rsp+0x68],xmm7
 7d7f478:	48 89 74 24 78       	mov    QWORD PTR [rsp+0x78],rsi
 7d7f47d:	48 83 fa 04          	cmp    rdx,0x4
 7d7f481:	74 2d                	je     0x7d7f4b0
 7d7f483:	48 85 d2             	test   rdx,rdx
 7d7f486:	75 0b                	jne    0x7d7f493
 7d7f488:	49 83 79 08 04       	cmp    QWORD PTR [r9+0x8],0x4
 7d7f48d:	0f 84 a5 09 00 00    	je     0x7d7fe38
 7d7f493:	48 83 7c 24 58 00    	cmp    QWORD PTR [rsp+0x58],0x0
 7d7f499:	0f 8f f9 04 00 00    	jg     0x7d7f998
 7d7f49f:	48 8d 65 d8          	lea    rsp,[rbp-0x28]
 7d7f4a3:	5b                   	pop    rbx
 7d7f4a4:	41 5c                	pop    r12
 7d7f4a6:	41 5d                	pop    r13
 7d7f4a8:	41 5e                	pop    r14
 7d7f4aa:	41 5f                	pop    r15
 7d7f4ac:	5d                   	pop    rbp
 7d7f4ad:	c3                   	ret
 7d7f4ae:	66 90                	xchg   ax,ax
 7d7f4b0:	49 8b 49 08          	mov    rcx,QWORD PTR [r9+0x8]
 7d7f4b4:	48 83 f9 04          	cmp    rcx,0x4
 7d7f4b8:	0f 84 62 0e 00 00    	je     0x7d80320
 7d7f4be:	48 85 c9             	test   rcx,rcx
 7d7f4c1:	75 d0                	jne    0x7d7f493
 7d7f4c3:	49 83 39 04          	cmp    QWORD PTR [r9],0x4
 7d7f4c7:	75 ca                	jne    0x7d7f493
 7d7f4c9:	48 83 7c 24 58 00    	cmp    QWORD PTR [rsp+0x58],0x0
 7d7f4cf:	7e ce                	jle    0x7d7f49f
 7d7f4d1:	48 8d 4f f0          	lea    rcx,[rdi-0x10]
 7d7f4d5:	4d 89 c5             	mov    r13,r8
 7d7f4d8:	4c 8b 5c 24 70       	mov    r11,QWORD PTR [rsp+0x70]
 7d7f4dd:	48 89 f2             	mov    rdx,rsi
 7d7f4e0:	48 83 e1 f0          	and    rcx,0xfffffffffffffff0
 7d7f4e4:	4c 8b 44 24 68       	mov    r8,QWORD PTR [rsp+0x68]
 7d7f4e9:	4c 8d 57 f1          	lea    r10,[rdi-0xf]
 7d7f4ed:	31 db                	xor    ebx,ebx
 7d7f4ef:	4c 8d 61 10          	lea    r12,[rcx+0x10]
 7d7f4f3:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f4f8:	c4 e2 7d 18 e8       	vbroadcastss ymm5,xmm0
 7d7f4fd:	48 83 ff 0f          	cmp    rdi,0xf
 7d7f501:	0f 8e 64 12 00 00    	jle    0x7d8076b
 7d7f507:	31 c9                	xor    ecx,ecx
 7d7f509:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
 7d7f510:	c5 fc 10 3c 8a       	vmovups ymm7,YMMWORD PTR [rdx+rcx*4]
 7d7f515:	c4 e2 7d 18 48 24    	vbroadcastss ymm1,DWORD PTR [rax+0x24]
 7d7f51b:	c4 e2 7d 18 60 20    	vbroadcastss ymm4,DWORD PTR [rax+0x20]
 7d7f521:	c5 d4 59 58 60       	vmulps ymm3,ymm5,YMMWORD PTR [rax+0x60]
 7d7f526:	c5 c4 c2 d1 11       	vcmplt_oqps ymm2,ymm7,ymm1
 7d7f52b:	c5 fc 28 70 40       	vmovaps ymm6,YMMWORD PTR [rax+0x40]
 7d7f530:	c5 c4 c2 c4 1e       	vcmpgt_oqps ymm0,ymm7,ymm4
 7d7f535:	c5 fc 10 7c 8a 20    	vmovups ymm7,YMMWORD PTR [rdx+rcx*4+0x20]
 7d7f53b:	c5 fc 54 c2          	vandps ymm0,ymm0,ymm2
 7d7f53f:	c5 c4 c2 d1 11       	vcmplt_oqps ymm2,ymm7,ymm1
 7d7f544:	c5 c4 c2 cc 1e       	vcmpgt_oqps ymm1,ymm7,ymm4
 7d7f549:	c5 fc 28 78 40       	vmovaps ymm7,YMMWORD PTR [rax+0x40]
 7d7f54e:	c4 e3 4d 4a c3 00    	vblendvps ymm0,ymm6,ymm3,ymm0
 7d7f554:	c4 c1 7c 11 04 88    	vmovups YMMWORD PTR [r8+rcx*4],ymm0
 7d7f55a:	c5 f4 54 ca          	vandps ymm1,ymm1,ymm2
 7d7f55e:	c4 e3 45 4a cb 10    	vblendvps ymm1,ymm7,ymm3,ymm1
 7d7f564:	c4 c1 7c 11 4c 88 20 	vmovups YMMWORD PTR [r8+rcx*4+0x20],ymm1
 7d7f56b:	48 83 c1 10          	add    rcx,0x10
 7d7f56f:	49 39 ca             	cmp    r10,rcx
 7d7f572:	7f 9c                	jg     0x7d7f510
 7d7f574:	4c 39 e7             	cmp    rdi,r12
 7d7f577:	0f 8e f3 03 00 00    	jle    0x7d7f970
 7d7f57d:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f582:	4c 89 e6             	mov    rsi,r12
 7d7f585:	c5 fa 10 0c b2       	vmovss xmm1,DWORD PTR [rdx+rsi*4]
 7d7f58a:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f58e:	48 8d 0c b5 00 00 00 	lea    rcx,[rsi*4+0x0]
 7d7f595:	00 
 7d7f596:	4d 8d 34 08          	lea    r14,[r8+rcx*1]
 7d7f59a:	0f 86 3f 11 00 00    	jbe    0x7d806df
 7d7f5a0:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f5a5:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f5a9:	0f 86 30 11 00 00    	jbe    0x7d806df
 7d7f5af:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f5b4:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f5b9:	4c 8d 76 01          	lea    r14,[rsi+0x1]
 7d7f5bd:	4c 39 f7             	cmp    rdi,r14
 7d7f5c0:	0f 8e aa 03 00 00    	jle    0x7d7f970
 7d7f5c6:	c5 fa 10 4c 0a 04    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x4]
 7d7f5cc:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f5d0:	4d 8d 74 08 04       	lea    r14,[r8+rcx*1+0x4]
 7d7f5d5:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f5da:	0f 86 13 11 00 00    	jbe    0x7d806f3
 7d7f5e0:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f5e5:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f5e9:	0f 86 04 11 00 00    	jbe    0x7d806f3
 7d7f5ef:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f5f4:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f5f9:	4c 8d 76 02          	lea    r14,[rsi+0x2]
 7d7f5fd:	4c 39 f7             	cmp    rdi,r14
 7d7f600:	0f 8e 6a 03 00 00    	jle    0x7d7f970
 7d7f606:	c5 fa 10 4c 0a 08    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x8]
 7d7f60c:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f610:	4d 8d 74 08 08       	lea    r14,[r8+rcx*1+0x8]
 7d7f615:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f61a:	0f 86 e7 10 00 00    	jbe    0x7d80707
 7d7f620:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f625:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f629:	0f 86 d8 10 00 00    	jbe    0x7d80707
 7d7f62f:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f634:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f639:	4c 8d 76 03          	lea    r14,[rsi+0x3]
 7d7f63d:	4c 39 f7             	cmp    rdi,r14
 7d7f640:	0f 8e 2a 03 00 00    	jle    0x7d7f970
 7d7f646:	c5 fa 10 4c 0a 0c    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0xc]
 7d7f64c:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f650:	4d 8d 74 08 0c       	lea    r14,[r8+rcx*1+0xc]
 7d7f655:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f65a:	0f 86 c5 10 00 00    	jbe    0x7d80725
 7d7f660:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f665:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f669:	0f 86 b6 10 00 00    	jbe    0x7d80725
 7d7f66f:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f674:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f679:	4c 8d 76 04          	lea    r14,[rsi+0x4]
 7d7f67d:	4c 39 f7             	cmp    rdi,r14
 7d7f680:	0f 8e ea 02 00 00    	jle    0x7d7f970
 7d7f686:	c5 fa 10 4c 0a 10    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x10]
 7d7f68c:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f690:	4d 8d 74 08 10       	lea    r14,[r8+rcx*1+0x10]
 7d7f695:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f69a:	0f 86 8f 10 00 00    	jbe    0x7d8072f
 7d7f6a0:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f6a5:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f6a9:	0f 86 80 10 00 00    	jbe    0x7d8072f
 7d7f6af:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f6b4:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f6b9:	4c 8d 76 05          	lea    r14,[rsi+0x5]
 7d7f6bd:	4c 39 f7             	cmp    rdi,r14
 7d7f6c0:	0f 8e aa 02 00 00    	jle    0x7d7f970
 7d7f6c6:	c5 fa 10 4c 0a 14    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x14]
 7d7f6cc:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f6d0:	4d 8d 74 08 14       	lea    r14,[r8+rcx*1+0x14]
 7d7f6d5:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f6da:	0f 86 63 10 00 00    	jbe    0x7d80743
 7d7f6e0:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f6e5:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f6e9:	0f 86 54 10 00 00    	jbe    0x7d80743
 7d7f6ef:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f6f4:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f6f9:	4c 8d 76 06          	lea    r14,[rsi+0x6]
 7d7f6fd:	4c 39 f7             	cmp    rdi,r14
 7d7f700:	0f 8e 6a 02 00 00    	jle    0x7d7f970
 7d7f706:	c5 fa 10 4c 0a 18    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x18]
 7d7f70c:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f710:	4d 8d 74 08 18       	lea    r14,[r8+rcx*1+0x18]
 7d7f715:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f71a:	0f 86 41 10 00 00    	jbe    0x7d80761
 7d7f720:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f725:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f729:	0f 86 32 10 00 00    	jbe    0x7d80761
 7d7f72f:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f734:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f739:	4c 8d 76 07          	lea    r14,[rsi+0x7]
 7d7f73d:	4c 39 f7             	cmp    rdi,r14
 7d7f740:	0f 8e 2a 02 00 00    	jle    0x7d7f970
 7d7f746:	c5 fa 10 4c 0a 1c    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x1c]
 7d7f74c:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f750:	4d 8d 74 08 1c       	lea    r14,[r8+rcx*1+0x1c]
 7d7f755:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f75a:	0f 86 1b 10 00 00    	jbe    0x7d8077b
 7d7f760:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f765:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f769:	0f 86 0c 10 00 00    	jbe    0x7d8077b
 7d7f76f:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f774:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f779:	4c 8d 76 08          	lea    r14,[rsi+0x8]
 7d7f77d:	4c 39 f7             	cmp    rdi,r14
 7d7f780:	0f 8e ea 01 00 00    	jle    0x7d7f970
 7d7f786:	c5 fa 10 4c 0a 20    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x20]
 7d7f78c:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f790:	4d 8d 74 08 20       	lea    r14,[r8+rcx*1+0x20]
 7d7f795:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f79a:	0f 86 41 10 00 00    	jbe    0x7d807e1
 7d7f7a0:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f7a5:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f7a9:	0f 86 32 10 00 00    	jbe    0x7d807e1
 7d7f7af:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f7b4:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f7b9:	4c 8d 76 09          	lea    r14,[rsi+0x9]
 7d7f7bd:	4c 39 f7             	cmp    rdi,r14
 7d7f7c0:	0f 8e aa 01 00 00    	jle    0x7d7f970
 7d7f7c6:	c5 fa 10 4c 0a 24    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x24]
 7d7f7cc:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f7d0:	4d 8d 74 08 24       	lea    r14,[r8+rcx*1+0x24]
 7d7f7d5:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f7da:	0f 86 f7 0f 00 00    	jbe    0x7d807d7
 7d7f7e0:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f7e5:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f7e9:	0f 86 e8 0f 00 00    	jbe    0x7d807d7
 7d7f7ef:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f7f4:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f7f9:	4c 8d 76 0a          	lea    r14,[rsi+0xa]
 7d7f7fd:	4c 39 f7             	cmp    rdi,r14
 7d7f800:	0f 8e 6a 01 00 00    	jle    0x7d7f970
 7d7f806:	c5 fa 10 4c 0a 28    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x28]
 7d7f80c:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f810:	4d 8d 74 08 28       	lea    r14,[r8+rcx*1+0x28]
 7d7f815:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f81a:	0f 86 cb 0f 00 00    	jbe    0x7d807eb
 7d7f820:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f825:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f829:	0f 86 bc 0f 00 00    	jbe    0x7d807eb
 7d7f82f:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f834:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f839:	4c 8d 76 0b          	lea    r14,[rsi+0xb]
 7d7f83d:	4c 39 f7             	cmp    rdi,r14
 7d7f840:	0f 8e 2a 01 00 00    	jle    0x7d7f970
 7d7f846:	c5 fa 10 4c 0a 2c    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x2c]
 7d7f84c:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f850:	4d 8d 74 08 2c       	lea    r14,[r8+rcx*1+0x2c]
 7d7f855:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f85a:	0f 86 b3 0f 00 00    	jbe    0x7d80813
 7d7f860:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f865:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f869:	0f 86 a4 0f 00 00    	jbe    0x7d80813
 7d7f86f:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f874:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f879:	4c 8d 76 0c          	lea    r14,[rsi+0xc]
 7d7f87d:	4c 39 f7             	cmp    rdi,r14
 7d7f880:	0f 8e ea 00 00 00    	jle    0x7d7f970
 7d7f886:	c5 fa 10 4c 0a 30    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x30]
 7d7f88c:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f890:	4d 8d 74 08 30       	lea    r14,[r8+rcx*1+0x30]
 7d7f895:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f89a:	0f 86 87 0f 00 00    	jbe    0x7d80827
 7d7f8a0:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f8a5:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f8a9:	0f 86 78 0f 00 00    	jbe    0x7d80827
 7d7f8af:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f8b4:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f8b9:	4c 8d 76 0d          	lea    r14,[rsi+0xd]
 7d7f8bd:	4c 39 f7             	cmp    rdi,r14
 7d7f8c0:	0f 8e aa 00 00 00    	jle    0x7d7f970
 7d7f8c6:	c5 fa 10 4c 0a 34    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x34]
 7d7f8cc:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f8d0:	4d 8d 74 08 34       	lea    r14,[r8+rcx*1+0x34]
 7d7f8d5:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f8da:	0f 86 3d 0f 00 00    	jbe    0x7d8081d
 7d7f8e0:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f8e5:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f8e9:	0f 86 2e 0f 00 00    	jbe    0x7d8081d
 7d7f8ef:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f8f4:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f8f9:	4c 8d 76 0e          	lea    r14,[rsi+0xe]
 7d7f8fd:	4c 39 f7             	cmp    rdi,r14
 7d7f900:	7e 6e                	jle    0x7d7f970
 7d7f902:	c5 fa 10 4c 0a 38    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x38]
 7d7f908:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f90c:	4d 8d 74 08 38       	lea    r14,[r8+rcx*1+0x38]
 7d7f911:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f916:	0f 86 29 0f 00 00    	jbe    0x7d80845
 7d7f91c:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f921:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f925:	0f 86 1a 0f 00 00    	jbe    0x7d80845
 7d7f92b:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f930:	48 83 c6 0f          	add    rsi,0xf
 7d7f934:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7f939:	48 39 f7             	cmp    rdi,rsi
 7d7f93c:	7e 32                	jle    0x7d7f970
 7d7f93e:	c5 fa 10 4c 0a 3c    	vmovss xmm1,DWORD PTR [rdx+rcx*1+0x3c]
 7d7f944:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7f948:	49 8d 74 08 3c       	lea    rsi,[r8+rcx*1+0x3c]
 7d7f94d:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7f952:	0f 86 e3 0e 00 00    	jbe    0x7d8083b
 7d7f958:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7f95d:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7f961:	0f 86 d4 0e 00 00    	jbe    0x7d8083b
 7d7f967:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7f96c:	c5 fa 11 06          	vmovss DWORD PTR [rsi],xmm0
 7d7f970:	48 83 c3 01          	add    rbx,0x1
 7d7f974:	4d 03 41 18          	add    r8,QWORD PTR [r9+0x18]
 7d7f978:	4d 03 59 20          	add    r11,QWORD PTR [r9+0x20]
 7d7f97c:	49 03 51 28          	add    rdx,QWORD PTR [r9+0x28]
 7d7f980:	49 39 dd             	cmp    r13,rbx
 7d7f983:	0f 85 6a fb ff ff    	jne    0x7d7f4f3
 7d7f989:	c5 f8 77             	vzeroupper
 7d7f98c:	e9 0e fb ff ff       	jmp    0x7d7f49f
 7d7f991:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
 7d7f998:	49 8b 59 18          	mov    rbx,QWORD PTR [r9+0x18]
 7d7f99c:	49 8b 09             	mov    rcx,QWORD PTR [r9]
 7d7f99f:	49 8b 71 08          	mov    rsi,QWORD PTR [r9+0x8]
 7d7f9a3:	4c 8b 6c 24 68       	mov    r13,QWORD PTR [rsp+0x68]
 7d7f9a8:	4c 8b 44 24 70       	mov    r8,QWORD PTR [rsp+0x70]
 7d7f9ad:	4c 8b 7c 24 78       	mov    r15,QWORD PTR [rsp+0x78]
 7d7f9b2:	48 89 5c 24 40       	mov    QWORD PTR [rsp+0x40],rbx
 7d7f9b7:	49 8b 59 20          	mov    rbx,QWORD PTR [r9+0x20]
 7d7f9bb:	48 89 5c 24 38       	mov    QWORD PTR [rsp+0x38],rbx
 7d7f9c0:	49 8b 59 28          	mov    rbx,QWORD PTR [r9+0x28]
 7d7f9c4:	48 89 5c 24 30       	mov    QWORD PTR [rsp+0x30],rbx
 7d7f9c9:	48 85 ff             	test   rdi,rdi
 7d7f9cc:	0f 8e cd fa ff ff    	jle    0x7d7f49f
 7d7f9d2:	48 8d 5f ff          	lea    rbx,[rdi-0x1]
 7d7f9d6:	4d 89 c6             	mov    r14,r8
 7d7f9d9:	45 31 c0             	xor    r8d,r8d
 7d7f9dc:	41 b9 03 00 00 00    	mov    r9d,0x3
 7d7f9e2:	49 89 da             	mov    r10,rbx
 7d7f9e5:	4d 89 c3             	mov    r11,r8
 7d7f9e8:	48 89 1c 24          	mov    QWORD PTR [rsp],rbx
 7d7f9ec:	4c 0f af d1          	imul   r10,rcx
 7d7f9f0:	48 85 c9             	test   rcx,rcx
 7d7f9f3:	48 89 7c 24 60       	mov    QWORD PTR [rsp+0x60],rdi
 7d7f9f8:	48 c7 44 24 48 00 00 	mov    QWORD PTR [rsp+0x48],0x0
 7d7f9ff:	00 00 
 7d7fa01:	4d 0f 48 da          	cmovs  r11,r10
 7d7fa05:	49 83 c2 03          	add    r10,0x3
 7d7fa09:	48 85 c9             	test   rcx,rcx
 7d7fa0c:	4d 0f 48 d1          	cmovs  r10,r9
 7d7fa10:	4c 89 5c 24 10       	mov    QWORD PTR [rsp+0x10],r11
 7d7fa15:	4c 89 54 24 f8       	mov    QWORD PTR [rsp-0x8],r10
 7d7fa1a:	49 89 da             	mov    r10,rbx
 7d7fa1d:	4c 0f af d2          	imul   r10,rdx
 7d7fa21:	48 85 d2             	test   rdx,rdx
 7d7fa24:	4d 8d 5a 03          	lea    r11,[r10+0x3]
 7d7fa28:	4d 0f 49 d0          	cmovns r10,r8
 7d7fa2c:	4d 0f 48 d9          	cmovs  r11,r9
 7d7fa30:	48 0f af de          	imul   rbx,rsi
 7d7fa34:	4c 89 54 24 f0       	mov    QWORD PTR [rsp-0x10],r10
 7d7fa39:	48 85 f6             	test   rsi,rsi
 7d7fa3c:	4c 89 5c 24 08       	mov    QWORD PTR [rsp+0x8],r11
 7d7fa41:	49 89 da             	mov    r10,rbx
 7d7fa44:	4c 8d 5b 03          	lea    r11,[rbx+0x3]
 7d7fa48:	4c 89 c3             	mov    rbx,r8
 7d7fa4b:	49 0f 48 da          	cmovs  rbx,r10
 7d7fa4f:	4d 0f 49 cb          	cmovns r9,r11
 7d7fa53:	48 89 5c 24 a8       	mov    QWORD PTR [rsp-0x58],rbx
 7d7fa58:	48 89 fb             	mov    rbx,rdi
 7d7fa5b:	48 c1 eb 02          	shr    rbx,0x2
 7d7fa5f:	4c 89 4c 24 a0       	mov    QWORD PTR [rsp-0x60],r9
 7d7fa64:	48 89 5c 24 50       	mov    QWORD PTR [rsp+0x50],rbx
 7d7fa69:	48 8d 1c 95 00 00 00 	lea    rbx,[rdx*4+0x0]
 7d7fa70:	00 
 7d7fa71:	48 89 5c 24 d8       	mov    QWORD PTR [rsp-0x28],rbx
 7d7fa76:	48 8d 1c b5 00 00 00 	lea    rbx,[rsi*4+0x0]
 7d7fa7d:	00 
 7d7fa7e:	48 89 5c 24 c8       	mov    QWORD PTR [rsp-0x38],rbx
 7d7fa83:	48 8d 1c 8d 00 00 00 	lea    rbx,[rcx*4+0x0]
 7d7fa8a:	00 
 7d7fa8b:	48 89 5c 24 d0       	mov    QWORD PTR [rsp-0x30],rbx
 7d7fa90:	48 8d 1c 12          	lea    rbx,[rdx+rdx*1]
 7d7fa94:	48 89 5c 24 b8       	mov    QWORD PTR [rsp-0x48],rbx
 7d7fa99:	48 8d 1c 36          	lea    rbx,[rsi+rsi*1]
 7d7fa9d:	48 89 5c 24 b0       	mov    QWORD PTR [rsp-0x50],rbx
 7d7faa2:	48 8d 1c 09          	lea    rbx,[rcx+rcx*1]
 7d7faa6:	48 89 5c 24 c0       	mov    QWORD PTR [rsp-0x40],rbx
 7d7faab:	48 89 fb             	mov    rbx,rdi
 7d7faae:	48 83 e3 fc          	and    rbx,0xfffffffffffffffc
 7d7fab2:	48 89 5c 24 e0       	mov    QWORD PTR [rsp-0x20],rbx
 7d7fab7:	48 8d 58 0f          	lea    rbx,[rax+0xf]
 7d7fabb:	48 89 5c 24 e8       	mov    QWORD PTR [rsp-0x18],rbx
 7d7fac0:	48 89 fb             	mov    rbx,rdi
 7d7fac3:	83 e3 03             	and    ebx,0x3
 7d7fac6:	48 89 5c 24 98       	mov    QWORD PTR [rsp-0x68],rbx
 7d7facb:	48 83 eb 01          	sub    rbx,0x1
 7d7facf:	48 89 5c 24 90       	mov    QWORD PTR [rsp-0x70],rbx
 7d7fad4:	48 8b 1c 24          	mov    rbx,QWORD PTR [rsp]
 7d7fad8:	48 83 fb 01          	cmp    rbx,0x1
 7d7fadc:	0f 86 fe 02 00 00    	jbe    0x7d7fde0
 7d7fae2:	48 8b 7c 24 10       	mov    rdi,QWORD PTR [rsp+0x10]
 7d7fae7:	4d 8d 4c 3d 00       	lea    r9,[r13+rdi*1+0x0]
 7d7faec:	48 8b 7c 24 f8       	mov    rdi,QWORD PTR [rsp-0x8]
 7d7faf1:	4d 8d 54 3d 00       	lea    r10,[r13+rdi*1+0x0]
 7d7faf6:	48 8b 7c 24 08       	mov    rdi,QWORD PTR [rsp+0x8]
 7d7fafb:	4c 01 ff             	add    rdi,r15
 7d7fafe:	4c 39 cf             	cmp    rdi,r9
 7d7fb01:	48 8b 7c 24 f0       	mov    rdi,QWORD PTR [rsp-0x10]
 7d7fb06:	41 0f 92 c0          	setb   r8b
 7d7fb0a:	4c 01 ff             	add    rdi,r15
 7d7fb0d:	49 39 fa             	cmp    r10,rdi
 7d7fb10:	40 0f 92 c7          	setb   dil
 7d7fb14:	41 09 f8             	or     r8d,edi
 7d7fb17:	4c 39 4c 24 e8       	cmp    QWORD PTR [rsp-0x18],r9
 7d7fb1c:	40 0f 92 c7          	setb   dil
 7d7fb20:	49 39 c2             	cmp    r10,rax
 7d7fb23:	41 0f 92 c3          	setb   r11b
 7d7fb27:	44 09 df             	or     edi,r11d
 7d7fb2a:	41 84 f8             	test   r8b,dil
 7d7fb2d:	0f 84 ad 02 00 00    	je     0x7d7fde0
 7d7fb33:	48 8b 7c 24 a8       	mov    rdi,QWORD PTR [rsp-0x58]
 7d7fb38:	4c 8b 5c 24 a0       	mov    r11,QWORD PTR [rsp-0x60]
 7d7fb3d:	4c 01 f7             	add    rdi,r14
 7d7fb40:	4f 8d 04 1e          	lea    r8,[r14+r11*1]
 7d7fb44:	49 39 fa             	cmp    r10,rdi
 7d7fb47:	40 0f 92 c7          	setb   dil
 7d7fb4b:	4d 39 c8             	cmp    r8,r9
 7d7fb4e:	41 0f 92 c0          	setb   r8b
 7d7fb52:	41 08 f8             	or     r8b,dil
 7d7fb55:	0f 84 85 02 00 00    	je     0x7d7fde0
 7d7fb5b:	48 83 fb 02          	cmp    rbx,0x2
 7d7fb5f:	0f 84 05 0b 00 00    	je     0x7d8066a
 7d7fb65:	48 8b 7c 24 b0       	mov    rdi,QWORD PTR [rsp-0x50]
 7d7fb6a:	48 8b 5c 24 b8       	mov    rbx,QWORD PTR [rsp-0x48]
 7d7fb6f:	4d 89 f1             	mov    r9,r14
 7d7fb72:	4d 89 e8             	mov    r8,r13
 7d7fb75:	4c 89 7c 24 28       	mov    QWORD PTR [rsp+0x28],r15
 7d7fb7a:	c4 e2 79 18 30       	vbroadcastss xmm6,DWORD PTR [rax]
 7d7fb7f:	45 31 e4             	xor    r12d,r12d
 7d7fb82:	4d 8d 1c 3e          	lea    r11,[r14+rdi*1]
 7d7fb86:	48 8b 7c 24 c0       	mov    rdi,QWORD PTR [rsp-0x40]
 7d7fb8b:	4c 89 74 24 20       	mov    QWORD PTR [rsp+0x20],r14
 7d7fb90:	4c 01 fb             	add    rbx,r15
 7d7fb93:	c4 e2 79 18 68 04    	vbroadcastss xmm5,DWORD PTR [rax+0x4]
 7d7fb99:	4c 8b 74 24 d0       	mov    r14,QWORD PTR [rsp-0x30]
 7d7fb9e:	4c 89 6c 24 18       	mov    QWORD PTR [rsp+0x18],r13
 7d7fba3:	4d 8d 54 3d 00       	lea    r10,[r13+rdi*1+0x0]
 7d7fba8:	c4 e2 79 18 60 08    	vbroadcastss xmm4,DWORD PTR [rax+0x8]
 7d7fbae:	4c 89 ff             	mov    rdi,r15
 7d7fbb1:	c4 e2 79 18 58 0c    	vbroadcastss xmm3,DWORD PTR [rax+0xc]
 7d7fbb7:	4c 8b 7c 24 c8       	mov    r15,QWORD PTR [rsp-0x38]
 7d7fbbc:	4c 8b 6c 24 d8       	mov    r13,QWORD PTR [rsp-0x28]
 7d7fbc1:	c5 fa 10 03          	vmovss xmm0,DWORD PTR [rbx]
 7d7fbc5:	c4 e3 79 21 0c 13 10 	vinsertps xmm1,xmm0,DWORD PTR [rbx+rdx*1],0x10
 7d7fbcc:	49 83 c4 01          	add    r12,0x1
 7d7fbd0:	4c 01 eb             	add    rbx,r13
 7d7fbd3:	c5 fa 10 07          	vmovss xmm0,DWORD PTR [rdi]
 7d7fbd7:	c4 e3 79 21 04 17 10 	vinsertps xmm0,xmm0,DWORD PTR [rdi+rdx*1],0x10
 7d7fbde:	4c 01 ef             	add    rdi,r13
 7d7fbe1:	c5 f8 16 c1          	vmovlhps xmm0,xmm0,xmm1
 7d7fbe5:	c5 f8 c2 cd 01       	vcmpltps xmm1,xmm0,xmm5
 7d7fbea:	c5 c8 c2 c0 01       	vcmpltps xmm0,xmm6,xmm0
 7d7fbef:	c5 f9 db c9          	vpand  xmm1,xmm0,xmm1
 7d7fbf3:	c4 c1 7a 10 03       	vmovss xmm0,DWORD PTR [r11]
 7d7fbf8:	c4 c3 79 21 14 33 10 	vinsertps xmm2,xmm0,DWORD PTR [r11+rsi*1],0x10
 7d7fbff:	4d 01 fb             	add    r11,r15
 7d7fc02:	c4 c1 7a 10 01       	vmovss xmm0,DWORD PTR [r9]
 7d7fc07:	c4 c3 79 21 04 31 10 	vinsertps xmm0,xmm0,DWORD PTR [r9+rsi*1],0x10
 7d7fc0e:	4d 01 f9             	add    r9,r15
 7d7fc11:	c5 f8 16 c2          	vmovlhps xmm0,xmm0,xmm2
 7d7fc15:	c5 f8 59 c4          	vmulps xmm0,xmm0,xmm4
 7d7fc19:	c4 e3 61 4a c0 10    	vblendvps xmm0,xmm3,xmm0,xmm1
 7d7fc1f:	c4 c1 7a 11 00       	vmovss DWORD PTR [r8],xmm0
 7d7fc24:	c4 c3 79 17 04 08 01 	vextractps DWORD PTR [r8+rcx*1],xmm0,0x1
 7d7fc2b:	4d 01 f0             	add    r8,r14
 7d7fc2e:	c4 c3 79 17 02 02    	vextractps DWORD PTR [r10],xmm0,0x2
 7d7fc34:	c4 c3 79 17 04 0a 03 	vextractps DWORD PTR [r10+rcx*1],xmm0,0x3
 7d7fc3b:	4d 01 f2             	add    r10,r14
 7d7fc3e:	4c 39 64 24 50       	cmp    QWORD PTR [rsp+0x50],r12
 7d7fc43:	0f 85 78 ff ff ff    	jne    0x7d7fbc1
 7d7fc49:	4c 8b 44 24 e0       	mov    r8,QWORD PTR [rsp-0x20]
 7d7fc4e:	4c 8b 7c 24 28       	mov    r15,QWORD PTR [rsp+0x28]
 7d7fc53:	4c 8b 74 24 20       	mov    r14,QWORD PTR [rsp+0x20]
 7d7fc58:	4c 8b 6c 24 18       	mov    r13,QWORD PTR [rsp+0x18]
 7d7fc5d:	4c 89 c3             	mov    rbx,r8
 7d7fc60:	4c 39 44 24 60       	cmp    QWORD PTR [rsp+0x60],r8
 7d7fc65:	0f 84 33 01 00 00    	je     0x7d7fd9e
 7d7fc6b:	48 83 7c 24 90 01    	cmp    QWORD PTR [rsp-0x70],0x1
 7d7fc71:	48 8b 7c 24 98       	mov    rdi,QWORD PTR [rsp-0x68]
 7d7fc76:	0f 86 fd 09 00 00    	jbe    0x7d80679
 7d7fc7c:	4d 89 c2             	mov    r10,r8
 7d7fc7f:	c5 fa 10 10          	vmovss xmm2,DWORD PTR [rax]
 7d7fc83:	c5 fa 10 60 04       	vmovss xmm4,DWORD PTR [rax+0x4]
 7d7fc88:	49 89 f1             	mov    r9,rsi
 7d7fc8b:	4c 0f af d2          	imul   r10,rdx
 7d7fc8f:	c5 fa 10 58 08       	vmovss xmm3,DWORD PTR [rax+0x8]
 7d7fc94:	c5 fa 10 48 0c       	vmovss xmm1,DWORD PTR [rax+0xc]
 7d7fc99:	c5 fa 12 d2          	vmovsldup xmm2,xmm2
 7d7fc9d:	c5 fa 12 e4          	vmovsldup xmm4,xmm4
 7d7fca1:	4d 0f af c8          	imul   r9,r8
 7d7fca5:	c5 fa 12 db          	vmovsldup xmm3,xmm3
 7d7fca9:	c5 fa 12 c9          	vmovsldup xmm1,xmm1
 7d7fcad:	4c 0f af c1          	imul   r8,rcx
 7d7fcb1:	4d 01 fa             	add    r10,r15
 7d7fcb4:	c4 c1 7a 10 02       	vmovss xmm0,DWORD PTR [r10]
 7d7fcb9:	c4 c3 79 21 04 12 10 	vinsertps xmm0,xmm0,DWORD PTR [r10+rdx*1],0x10
 7d7fcc0:	4d 01 f1             	add    r9,r14
 7d7fcc3:	c5 e8 c2 d0 01       	vcmpltps xmm2,xmm2,xmm0
 7d7fcc8:	c5 f8 c2 c4 01       	vcmpltps xmm0,xmm0,xmm4
 7d7fccd:	4f 8d 5c 05 00       	lea    r11,[r13+r8*1+0x0]
 7d7fcd2:	c5 f9 db c2          	vpand  xmm0,xmm0,xmm2
 7d7fcd6:	c4 c1 7a 10 11       	vmovss xmm2,DWORD PTR [r9]
 7d7fcdb:	c4 c3 69 21 14 31 10 	vinsertps xmm2,xmm2,DWORD PTR [r9+rsi*1],0x10
 7d7fce2:	c5 e8 59 d3          	vmulps xmm2,xmm2,xmm3
 7d7fce6:	c4 e3 71 4a ca 00    	vblendvps xmm1,xmm1,xmm2,xmm0
 7d7fcec:	c5 fa 16 f1          	vmovshdup xmm6,xmm1
 7d7fcf0:	c4 81 7a 11 4c 05 00 	vmovss DWORD PTR [r13+r8*1+0x0],xmm1
 7d7fcf7:	c4 c1 7a 11 34 0b    	vmovss DWORD PTR [r11+rcx*1],xmm6
 7d7fcfd:	40 f6 c7 01          	test   dil,0x1
 7d7fd01:	0f 84 97 00 00 00    	je     0x7d7fd9e
 7d7fd07:	48 83 e7 fe          	and    rdi,0xfffffffffffffffe
 7d7fd0b:	48 01 df             	add    rdi,rbx
 7d7fd0e:	49 89 d2             	mov    r10,rdx
 7d7fd11:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7fd16:	49 89 c8             	mov    r8,rcx
 7d7fd19:	49 89 f1             	mov    r9,rsi
 7d7fd1c:	4c 0f af d7          	imul   r10,rdi
 7d7fd20:	4c 0f af c7          	imul   r8,rdi
 7d7fd24:	4c 0f af cf          	imul   r9,rdi
 7d7fd28:	c4 81 7a 10 0c 17    	vmovss xmm1,DWORD PTR [r15+r10*1]
 7d7fd2e:	4f 8d 5c 05 00       	lea    r11,[r13+r8*1+0x0]
 7d7fd33:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7fd37:	c4 81 7a 10 04 0e    	vmovss xmm0,DWORD PTR [r14+r9*1]
 7d7fd3d:	0f 86 cd 05 00 00    	jbe    0x7d80310
 7d7fd43:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7fd47:	0f 86 c3 05 00 00    	jbe    0x7d80310
 7d7fd4d:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7fd52:	c4 c1 7a 11 03       	vmovss DWORD PTR [r11],xmm0
 7d7fd57:	48 83 c7 01          	add    rdi,0x1
 7d7fd5b:	48 39 7c 24 60       	cmp    QWORD PTR [rsp+0x60],rdi
 7d7fd60:	7e 3c                	jle    0x7d7fd9e
 7d7fd62:	49 01 c8             	add    r8,rcx
 7d7fd65:	49 8d 3c 17          	lea    rdi,[r15+rdx*1]
 7d7fd69:	4d 01 f1             	add    r9,r14
 7d7fd6c:	c4 a1 7a 10 0c 17    	vmovss xmm1,DWORD PTR [rdi+r10*1]
 7d7fd72:	4d 01 e8             	add    r8,r13
 7d7fd75:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7fd79:	c4 c1 7a 10 04 31    	vmovss xmm0,DWORD PTR [r9+rsi*1]
 7d7fd7f:	0f 86 db 08 00 00    	jbe    0x7d80660
 7d7fd85:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7fd8a:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7fd8e:	0f 86 cc 08 00 00    	jbe    0x7d80660
 7d7fd94:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7fd99:	c4 c1 7a 11 00       	vmovss DWORD PTR [r8],xmm0
 7d7fd9e:	48 8b 7c 24 30       	mov    rdi,QWORD PTR [rsp+0x30]
 7d7fda3:	48 83 44 24 48 01    	add    QWORD PTR [rsp+0x48],0x1
 7d7fda9:	48 8b 5c 24 48       	mov    rbx,QWORD PTR [rsp+0x48]
 7d7fdae:	49 01 ff             	add    r15,rdi
 7d7fdb1:	48 8b 7c 24 38       	mov    rdi,QWORD PTR [rsp+0x38]
 7d7fdb6:	49 01 fe             	add    r14,rdi
 7d7fdb9:	48 8b 7c 24 40       	mov    rdi,QWORD PTR [rsp+0x40]
 7d7fdbe:	49 01 fd             	add    r13,rdi
 7d7fdc1:	48 39 5c 24 58       	cmp    QWORD PTR [rsp+0x58],rbx
 7d7fdc6:	0f 85 08 fd ff ff    	jne    0x7d7fad4
 7d7fdcc:	48 8d 65 d8          	lea    rsp,[rbp-0x28]
 7d7fdd0:	5b                   	pop    rbx
 7d7fdd1:	41 5c                	pop    r12
 7d7fdd3:	41 5d                	pop    r13
 7d7fdd5:	41 5e                	pop    r14
 7d7fdd7:	41 5f                	pop    r15
 7d7fdd9:	5d                   	pop    rbp
 7d7fdda:	c3                   	ret
 7d7fddb:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
 7d7fde0:	4d 89 ea             	mov    r10,r13
 7d7fde3:	4d 89 f1             	mov    r9,r14
 7d7fde6:	4d 89 f8             	mov    r8,r15
 7d7fde9:	31 ff                	xor    edi,edi
 7d7fdeb:	eb 21                	jmp    0x7d7fe0e
 7d7fded:	0f 1f 00             	nop    DWORD PTR [rax]
 7d7fdf0:	c5 f2 59 48 08       	vmulss xmm1,xmm1,DWORD PTR [rax+0x8]
 7d7fdf5:	c4 c1 7a 11 0a       	vmovss DWORD PTR [r10],xmm1
 7d7fdfa:	48 83 c7 01          	add    rdi,0x1
 7d7fdfe:	49 01 d0             	add    r8,rdx
 7d7fe01:	49 01 f1             	add    r9,rsi
 7d7fe04:	49 01 ca             	add    r10,rcx
 7d7fe07:	48 39 7c 24 60       	cmp    QWORD PTR [rsp+0x60],rdi
 7d7fe0c:	74 90                	je     0x7d7fd9e
 7d7fe0e:	c4 c1 7a 10 00       	vmovss xmm0,DWORD PTR [r8]
 7d7fe13:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7fe18:	c4 c1 7a 10 09       	vmovss xmm1,DWORD PTR [r9]
 7d7fe1d:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d7fe21:	76 06                	jbe    0x7d7fe29
 7d7fe23:	c5 f8 2f 00          	vcomiss xmm0,DWORD PTR [rax]
 7d7fe27:	77 c7                	ja     0x7d7fdf0
 7d7fe29:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d7fe2e:	c4 c1 7a 11 02       	vmovss DWORD PTR [r10],xmm0
 7d7fe33:	eb c5                	jmp    0x7d7fdfa
 7d7fe35:	0f 1f 00             	nop    DWORD PTR [rax]
 7d7fe38:	49 83 39 04          	cmp    QWORD PTR [r9],0x4
 7d7fe3c:	0f 85 51 f6 ff ff    	jne    0x7d7f493
 7d7fe42:	48 83 7c 24 58 00    	cmp    QWORD PTR [rsp+0x58],0x0
 7d7fe48:	0f 8e 51 f6 ff ff    	jle    0x7d7f49f
 7d7fe4e:	4c 8d 59 f1          	lea    r11,[rcx-0xf]
 7d7fe52:	48 8d 49 f0          	lea    rcx,[rcx-0x10]
 7d7fe56:	4d 89 c5             	mov    r13,r8
 7d7fe59:	4c 8b 54 24 70       	mov    r10,QWORD PTR [rsp+0x70]
 7d7fe5e:	48 83 e1 f0          	and    rcx,0xfffffffffffffff0
 7d7fe62:	4c 8b 44 24 68       	mov    r8,QWORD PTR [rsp+0x68]
 7d7fe67:	48 89 f2             	mov    rdx,rsi
 7d7fe6a:	31 db                	xor    ebx,ebx
 7d7fe6c:	4c 8d 61 10          	lea    r12,[rcx+0x10]
 7d7fe70:	c5 d9 ef e4          	vpxor  xmm4,xmm4,xmm4
 7d7fe74:	c5 fa 10 02          	vmovss xmm0,DWORD PTR [rdx]
 7d7fe78:	c4 e2 7d 18 d8       	vbroadcastss ymm3,xmm0
 7d7fe7d:	48 83 ff 0f          	cmp    rdi,0xf
 7d7fe81:	0f 8e fe 08 00 00    	jle    0x7d80785
 7d7fe87:	31 c9                	xor    ecx,ecx
 7d7fe89:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
 7d7fe90:	c4 e2 7d 18 48 24    	vbroadcastss ymm1,DWORD PTR [rax+0x24]
 7d7fe96:	c4 e2 7d 18 40 20    	vbroadcastss ymm0,DWORD PTR [rax+0x20]
 7d7fe9c:	c4 c1 7c 10 2c 8a    	vmovups ymm5,YMMWORD PTR [r10+rcx*4]
 7d7fea2:	c5 d4 59 50 60       	vmulps ymm2,ymm5,YMMWORD PTR [rax+0x60]
 7d7fea7:	c5 e4 c2 c9 11       	vcmplt_oqps ymm1,ymm3,ymm1
 7d7feac:	c5 e4 c2 c0 1e       	vcmpgt_oqps ymm0,ymm3,ymm0
 7d7feb1:	c5 fc 28 68 40       	vmovaps ymm5,YMMWORD PTR [rax+0x40]
 7d7feb6:	c5 fc 54 c1          	vandps ymm0,ymm0,ymm1
 7d7feba:	c5 dd 66 c0          	vpcmpgtd ymm0,ymm4,ymm0
 7d7febe:	c4 e3 55 4a d2 00    	vblendvps ymm2,ymm5,ymm2,ymm0
 7d7fec4:	c4 c1 7c 10 6c 8a 20 	vmovups ymm5,YMMWORD PTR [r10+rcx*4+0x20]
 7d7fecb:	c5 d4 59 48 60       	vmulps ymm1,ymm5,YMMWORD PTR [rax+0x60]
 7d7fed0:	c5 fc 28 68 40       	vmovaps ymm5,YMMWORD PTR [rax+0x40]
 7d7fed5:	c4 c1 7c 11 14 88    	vmovups YMMWORD PTR [r8+rcx*4],ymm2
 7d7fedb:	c4 e3 55 4a c1 00    	vblendvps ymm0,ymm5,ymm1,ymm0
 7d7fee1:	c4 c1 7c 11 44 88 20 	vmovups YMMWORD PTR [r8+rcx*4+0x20],ymm0
 7d7fee8:	48 83 c1 10          	add    rcx,0x10
 7d7feec:	4c 39 d9             	cmp    rcx,r11
 7d7feef:	7c 9f                	jl     0x7d7fe90
 7d7fef1:	4c 39 e7             	cmp    rdi,r12
 7d7fef4:	0f 8e f3 03 00 00    	jle    0x7d802ed
 7d7fefa:	c5 fa 10 02          	vmovss xmm0,DWORD PTR [rdx]
 7d7fefe:	4c 89 e6             	mov    rsi,r12
 7d7ff01:	c5 f8 2f 00          	vcomiss xmm0,DWORD PTR [rax]
 7d7ff05:	48 8d 0c b5 00 00 00 	lea    rcx,[rsi*4+0x0]
 7d7ff0c:	00 
 7d7ff0d:	c4 c1 7a 10 0c b2    	vmovss xmm1,DWORD PTR [r10+rsi*4]
 7d7ff13:	4d 8d 34 08          	lea    r14,[r8+rcx*1]
 7d7ff17:	0f 86 cc 07 00 00    	jbe    0x7d806e9
 7d7ff1d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7ff22:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d7ff26:	0f 86 bd 07 00 00    	jbe    0x7d806e9
 7d7ff2c:	c5 f2 59 48 08       	vmulss xmm1,xmm1,DWORD PTR [rax+0x8]
 7d7ff31:	c4 c1 7a 11 0e       	vmovss DWORD PTR [r14],xmm1
 7d7ff36:	4c 8d 76 01          	lea    r14,[rsi+0x1]
 7d7ff3a:	4c 39 f7             	cmp    rdi,r14
 7d7ff3d:	0f 8e aa 03 00 00    	jle    0x7d802ed
 7d7ff43:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d7ff47:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7ff4b:	4d 8d 74 08 04       	lea    r14,[r8+rcx*1+0x4]
 7d7ff50:	c4 c1 7a 10 44 0a 04 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x4]
 7d7ff57:	0f 86 a0 07 00 00    	jbe    0x7d806fd
 7d7ff5d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7ff62:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7ff66:	0f 86 91 07 00 00    	jbe    0x7d806fd
 7d7ff6c:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7ff71:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7ff76:	4c 8d 76 02          	lea    r14,[rsi+0x2]
 7d7ff7a:	4c 39 f7             	cmp    rdi,r14
 7d7ff7d:	0f 8e 6a 03 00 00    	jle    0x7d802ed
 7d7ff83:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d7ff87:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7ff8b:	4d 8d 74 08 08       	lea    r14,[r8+rcx*1+0x8]
 7d7ff90:	c4 c1 7a 10 44 0a 08 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x8]
 7d7ff97:	0f 86 74 07 00 00    	jbe    0x7d80711
 7d7ff9d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7ffa2:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7ffa6:	0f 86 65 07 00 00    	jbe    0x7d80711
 7d7ffac:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7ffb1:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7ffb6:	4c 8d 76 03          	lea    r14,[rsi+0x3]
 7d7ffba:	4c 39 f7             	cmp    rdi,r14
 7d7ffbd:	0f 8e 2a 03 00 00    	jle    0x7d802ed
 7d7ffc3:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d7ffc7:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d7ffcb:	4d 8d 74 08 0c       	lea    r14,[r8+rcx*1+0xc]
 7d7ffd0:	c4 c1 7a 10 44 0a 0c 	vmovss xmm0,DWORD PTR [r10+rcx*1+0xc]
 7d7ffd7:	0f 86 3e 07 00 00    	jbe    0x7d8071b
 7d7ffdd:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d7ffe2:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d7ffe6:	0f 86 2f 07 00 00    	jbe    0x7d8071b
 7d7ffec:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d7fff1:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d7fff6:	4c 8d 76 04          	lea    r14,[rsi+0x4]
 7d7fffa:	4c 39 f7             	cmp    rdi,r14
 7d7fffd:	0f 8e ea 02 00 00    	jle    0x7d802ed
 7d80003:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d80007:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d8000b:	4d 8d 74 08 10       	lea    r14,[r8+rcx*1+0x10]
 7d80010:	c4 c1 7a 10 44 0a 10 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x10]
 7d80017:	0f 86 1c 07 00 00    	jbe    0x7d80739
 7d8001d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d80022:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d80026:	0f 86 0d 07 00 00    	jbe    0x7d80739
 7d8002c:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d80031:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d80036:	4c 8d 76 05          	lea    r14,[rsi+0x5]
 7d8003a:	4c 39 f7             	cmp    rdi,r14
 7d8003d:	0f 8e aa 02 00 00    	jle    0x7d802ed
 7d80043:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d80047:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d8004b:	4d 8d 74 08 14       	lea    r14,[r8+rcx*1+0x14]
 7d80050:	c4 c1 7a 10 44 0a 14 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x14]
 7d80057:	0f 86 fa 06 00 00    	jbe    0x7d80757
 7d8005d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d80062:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d80066:	0f 86 eb 06 00 00    	jbe    0x7d80757
 7d8006c:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d80071:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d80076:	4c 8d 76 06          	lea    r14,[rsi+0x6]
 7d8007a:	4c 39 f7             	cmp    rdi,r14
 7d8007d:	0f 8e 6a 02 00 00    	jle    0x7d802ed
 7d80083:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d80087:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d8008b:	4d 8d 74 08 18       	lea    r14,[r8+rcx*1+0x18]
 7d80090:	c4 c1 7a 10 44 0a 18 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x18]
 7d80097:	0f 86 0c 07 00 00    	jbe    0x7d807a9
 7d8009d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d800a2:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d800a6:	0f 86 fd 06 00 00    	jbe    0x7d807a9
 7d800ac:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d800b1:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d800b6:	4c 8d 76 07          	lea    r14,[rsi+0x7]
 7d800ba:	4c 39 f7             	cmp    rdi,r14
 7d800bd:	0f 8e 2a 02 00 00    	jle    0x7d802ed
 7d800c3:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d800c7:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d800cb:	4d 8d 74 08 1c       	lea    r14,[r8+rcx*1+0x1c]
 7d800d0:	c4 c1 7a 10 44 0a 1c 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x1c]
 7d800d7:	0f 86 c2 06 00 00    	jbe    0x7d8079f
 7d800dd:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d800e2:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d800e6:	0f 86 b3 06 00 00    	jbe    0x7d8079f
 7d800ec:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d800f1:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d800f6:	4c 8d 76 08          	lea    r14,[rsi+0x8]
 7d800fa:	4c 39 f7             	cmp    rdi,r14
 7d800fd:	0f 8e ea 01 00 00    	jle    0x7d802ed
 7d80103:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d80107:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d8010b:	4d 8d 74 08 20       	lea    r14,[r8+rcx*1+0x20]
 7d80110:	c4 c1 7a 10 44 0a 20 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x20]
 7d80117:	0f 86 b0 06 00 00    	jbe    0x7d807cd
 7d8011d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d80122:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d80126:	0f 86 a1 06 00 00    	jbe    0x7d807cd
 7d8012c:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d80131:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d80136:	4c 8d 76 09          	lea    r14,[rsi+0x9]
 7d8013a:	4c 39 f7             	cmp    rdi,r14
 7d8013d:	0f 8e aa 01 00 00    	jle    0x7d802ed
 7d80143:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d80147:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d8014b:	4d 8d 74 08 24       	lea    r14,[r8+rcx*1+0x24]
 7d80150:	c4 c1 7a 10 44 0a 24 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x24]
 7d80157:	0f 86 98 06 00 00    	jbe    0x7d807f5
 7d8015d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d80162:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d80166:	0f 86 89 06 00 00    	jbe    0x7d807f5
 7d8016c:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d80171:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d80176:	4c 8d 76 0a          	lea    r14,[rsi+0xa]
 7d8017a:	4c 39 f7             	cmp    rdi,r14
 7d8017d:	0f 8e 6a 01 00 00    	jle    0x7d802ed
 7d80183:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d80187:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d8018b:	4d 8d 74 08 28       	lea    r14,[r8+rcx*1+0x28]
 7d80190:	c4 c1 7a 10 44 0a 28 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x28]
 7d80197:	0f 86 62 06 00 00    	jbe    0x7d807ff
 7d8019d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d801a2:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d801a6:	0f 86 53 06 00 00    	jbe    0x7d807ff
 7d801ac:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d801b1:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d801b6:	4c 8d 76 0b          	lea    r14,[rsi+0xb]
 7d801ba:	4c 39 f7             	cmp    rdi,r14
 7d801bd:	0f 8e 2a 01 00 00    	jle    0x7d802ed
 7d801c3:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d801c7:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d801cb:	4d 8d 74 08 2c       	lea    r14,[r8+rcx*1+0x2c]
 7d801d0:	c4 c1 7a 10 44 0a 2c 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x2c]
 7d801d7:	0f 86 2c 06 00 00    	jbe    0x7d80809
 7d801dd:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d801e2:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d801e6:	0f 86 1d 06 00 00    	jbe    0x7d80809
 7d801ec:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d801f1:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d801f6:	4c 8d 76 0c          	lea    r14,[rsi+0xc]
 7d801fa:	4c 39 f7             	cmp    rdi,r14
 7d801fd:	0f 8e ea 00 00 00    	jle    0x7d802ed
 7d80203:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d80207:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d8020b:	4d 8d 74 08 30       	lea    r14,[r8+rcx*1+0x30]
 7d80210:	c4 c1 7a 10 44 0a 30 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x30]
 7d80217:	0f 86 14 06 00 00    	jbe    0x7d80831
 7d8021d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d80222:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d80226:	0f 86 05 06 00 00    	jbe    0x7d80831
 7d8022c:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d80231:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d80236:	4c 8d 76 0d          	lea    r14,[rsi+0xd]
 7d8023a:	4c 39 f7             	cmp    rdi,r14
 7d8023d:	0f 8e aa 00 00 00    	jle    0x7d802ed
 7d80243:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d80247:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d8024b:	4d 8d 74 08 34       	lea    r14,[r8+rcx*1+0x34]
 7d80250:	c4 c1 7a 10 44 0a 34 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x34]
 7d80257:	0f 86 f2 05 00 00    	jbe    0x7d8084f
 7d8025d:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d80262:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d80266:	0f 86 e3 05 00 00    	jbe    0x7d8084f
 7d8026c:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d80271:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d80276:	4c 8d 76 0e          	lea    r14,[rsi+0xe]
 7d8027a:	4c 39 f7             	cmp    rdi,r14
 7d8027d:	7e 6e                	jle    0x7d802ed
 7d8027f:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d80283:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d80287:	4d 8d 74 08 38       	lea    r14,[r8+rcx*1+0x38]
 7d8028c:	c4 c1 7a 10 44 0a 38 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x38]
 7d80293:	0f 86 ca 05 00 00    	jbe    0x7d80863
 7d80299:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d8029e:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d802a2:	0f 86 bb 05 00 00    	jbe    0x7d80863
 7d802a8:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d802ad:	48 83 c6 0f          	add    rsi,0xf
 7d802b1:	c4 c1 7a 11 06       	vmovss DWORD PTR [r14],xmm0
 7d802b6:	48 39 f7             	cmp    rdi,rsi
 7d802b9:	7e 32                	jle    0x7d802ed
 7d802bb:	c5 fa 10 0a          	vmovss xmm1,DWORD PTR [rdx]
 7d802bf:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d802c3:	49 8d 74 08 3c       	lea    rsi,[r8+rcx*1+0x3c]
 7d802c8:	c4 c1 7a 10 44 0a 3c 	vmovss xmm0,DWORD PTR [r10+rcx*1+0x3c]
 7d802cf:	0f 86 84 05 00 00    	jbe    0x7d80859
 7d802d5:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d802da:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d802de:	0f 86 75 05 00 00    	jbe    0x7d80859
 7d802e4:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d802e9:	c5 fa 11 06          	vmovss DWORD PTR [rsi],xmm0
 7d802ed:	48 83 c3 01          	add    rbx,0x1
 7d802f1:	4d 03 41 18          	add    r8,QWORD PTR [r9+0x18]
 7d802f5:	4d 03 51 20          	add    r10,QWORD PTR [r9+0x20]
 7d802f9:	49 03 51 28          	add    rdx,QWORD PTR [r9+0x28]
 7d802fd:	4c 39 eb             	cmp    rbx,r13
 7d80300:	0f 84 83 f6 ff ff    	je     0x7d7f989
 7d80306:	e9 69 fb ff ff       	jmp    0x7d7fe74
 7d8030b:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
 7d80310:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80315:	e9 38 fa ff ff       	jmp    0x7d7fd52
 7d8031a:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
 7d80320:	49 83 39 04          	cmp    QWORD PTR [r9],0x4
 7d80324:	0f 85 69 f1 ff ff    	jne    0x7d7f493
 7d8032a:	48 83 7c 24 58 00    	cmp    QWORD PTR [rsp+0x58],0x0
 7d80330:	0f 8e 69 f1 ff ff    	jle    0x7d7f49f
 7d80336:	4c 8d 77 f1          	lea    r14,[rdi-0xf]
 7d8033a:	48 89 f2             	mov    rdx,rsi
 7d8033d:	48 8d 77 f0          	lea    rsi,[rdi-0x10]
 7d80341:	4c 8b 64 24 68       	mov    r12,QWORD PTR [rsp+0x68]
 7d80346:	4c 89 74 24 60       	mov    QWORD PTR [rsp+0x60],r14
 7d8034b:	48 83 e6 f0          	and    rsi,0xfffffffffffffff0
 7d8034f:	48 8b 4c 24 70       	mov    rcx,QWORD PTR [rsp+0x70]
 7d80354:	45 31 ed             	xor    r13d,r13d
 7d80357:	4c 8d 7e 10          	lea    r15,[rsi+0x10]
 7d8035b:	48 83 ff 0f          	cmp    rdi,0xf
 7d8035f:	0f 8e 58 04 00 00    	jle    0x7d807bd
 7d80365:	4c 8b 74 24 60       	mov    r14,QWORD PTR [rsp+0x60]
 7d8036a:	31 f6                	xor    esi,esi
 7d8036c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
 7d80370:	c5 fc 10 34 b2       	vmovups ymm6,YMMWORD PTR [rdx+rsi*4]
 7d80375:	c4 e2 7d 18 48 24    	vbroadcastss ymm1,DWORD PTR [rax+0x24]
 7d8037b:	c4 e2 7d 18 58 20    	vbroadcastss ymm3,DWORD PTR [rax+0x20]
 7d80381:	c5 fc 10 3c b1       	vmovups ymm7,YMMWORD PTR [rcx+rsi*4]
 7d80386:	c5 cc c2 d1 11       	vcmplt_oqps ymm2,ymm6,ymm1
 7d8038b:	c5 fc 10 6c b2 20    	vmovups ymm5,YMMWORD PTR [rdx+rsi*4+0x20]
 7d80391:	c5 cc c2 c3 1e       	vcmpgt_oqps ymm0,ymm6,ymm3
 7d80396:	c5 fc 28 70 40       	vmovaps ymm6,YMMWORD PTR [rax+0x40]
 7d8039b:	c5 d4 c2 c9 11       	vcmplt_oqps ymm1,ymm5,ymm1
 7d803a0:	c5 fc 54 c2          	vandps ymm0,ymm0,ymm2
 7d803a4:	c5 c4 59 50 60       	vmulps ymm2,ymm7,YMMWORD PTR [rax+0x60]
 7d803a9:	c4 e3 4d 4a d2 00    	vblendvps ymm2,ymm6,ymm2,ymm0
 7d803af:	c5 d4 c2 c3 1e       	vcmpgt_oqps ymm0,ymm5,ymm3
 7d803b4:	c5 fc 10 74 b1 20    	vmovups ymm6,YMMWORD PTR [rcx+rsi*4+0x20]
 7d803ba:	c5 fc 28 68 40       	vmovaps ymm5,YMMWORD PTR [rax+0x40]
 7d803bf:	c5 fc 54 c1          	vandps ymm0,ymm0,ymm1
 7d803c3:	c5 cc 59 48 60       	vmulps ymm1,ymm6,YMMWORD PTR [rax+0x60]
 7d803c8:	c4 c1 7c 11 14 b4    	vmovups YMMWORD PTR [r12+rsi*4],ymm2
 7d803ce:	c4 e3 55 4a c1 00    	vblendvps ymm0,ymm5,ymm1,ymm0
 7d803d4:	c4 c1 7c 11 44 b4 20 	vmovups YMMWORD PTR [r12+rsi*4+0x20],ymm0
 7d803db:	48 83 c6 10          	add    rsi,0x10
 7d803df:	4c 39 f6             	cmp    rsi,r14
 7d803e2:	7c 8c                	jl     0x7d80370
 7d803e4:	4c 89 74 24 60       	mov    QWORD PTR [rsp+0x60],r14
 7d803e9:	4c 89 fe             	mov    rsi,r15
 7d803ec:	4c 39 ff             	cmp    rdi,r15
 7d803ef:	0f 8e 44 02 00 00    	jle    0x7d80639
 7d803f5:	49 89 f8             	mov    r8,rdi
 7d803f8:	48 89 74 24 48       	mov    QWORD PTR [rsp+0x48],rsi
 7d803fd:	49 29 f0             	sub    r8,rsi
 7d80400:	49 8d 58 ff          	lea    rbx,[r8-0x1]
 7d80404:	48 89 5c 24 40       	mov    QWORD PTR [rsp+0x40],rbx
 7d80409:	48 83 fb 02          	cmp    rbx,0x2
 7d8040d:	0f 86 6e 02 00 00    	jbe    0x7d80681
 7d80413:	48 39 f7             	cmp    rdi,rsi
 7d80416:	0f 8e 65 02 00 00    	jle    0x7d80681
 7d8041c:	48 8d 1c b5 00 00 00 	lea    rbx,[rsi*4+0x0]
 7d80423:	00 
 7d80424:	4d 8d 1c 1c          	lea    r11,[r12+rbx*1]
 7d80428:	4c 8d 53 04          	lea    r10,[rbx+0x4]
 7d8042c:	4d 89 de             	mov    r14,r11
 7d8042f:	4e 8d 1c 12          	lea    r11,[rdx+r10*1]
 7d80433:	4c 89 74 24 50       	mov    QWORD PTR [rsp+0x50],r14
 7d80438:	4d 29 de             	sub    r14,r11
 7d8043b:	4c 8b 5c 24 50       	mov    r11,QWORD PTR [rsp+0x50]
 7d80440:	49 83 fe 18          	cmp    r14,0x18
 7d80444:	0f 97 44 24 38       	seta   BYTE PTR [rsp+0x38]
 7d80449:	49 01 ca             	add    r10,rcx
 7d8044c:	44 0f b6 74 24 38    	movzx  r14d,BYTE PTR [rsp+0x38]
 7d80452:	4d 29 d3             	sub    r11,r10
 7d80455:	49 83 fb 18          	cmp    r11,0x18
 7d80459:	41 0f 97 c2          	seta   r10b
 7d8045d:	45 84 d6             	test   r14b,r10b
 7d80460:	0f 84 1b 02 00 00    	je     0x7d80681
 7d80466:	4d 8d 14 bc          	lea    r10,[r12+rdi*4]
 7d8046a:	4c 8b 74 24 50       	mov    r14,QWORD PTR [rsp+0x50]
 7d8046f:	4c 39 d0             	cmp    rax,r10
 7d80472:	4c 8d 50 10          	lea    r10,[rax+0x10]
 7d80476:	41 0f 93 c3          	setae  r11b
 7d8047a:	4d 39 d6             	cmp    r14,r10
 7d8047d:	41 0f 93 c2          	setae  r10b
 7d80481:	45 08 da             	or     r10b,r11b
 7d80484:	0f 84 f7 01 00 00    	je     0x7d80681
 7d8048a:	48 83 7c 24 40 06    	cmp    QWORD PTR [rsp+0x40],0x6
 7d80490:	0f 86 d7 03 00 00    	jbe    0x7d8086d
 7d80496:	4c 8d 14 1a          	lea    r10,[rdx+rbx*1]
 7d8049a:	c4 e2 7d 18 08       	vbroadcastss ymm1,DWORD PTR [rax]
 7d8049f:	48 01 cb             	add    rbx,rcx
 7d804a2:	c4 e2 7d 18 68 04    	vbroadcastss ymm5,DWORD PTR [rax+0x4]
 7d804a8:	c4 c1 7c 10 3a       	vmovups ymm7,YMMWORD PTR [r10]
 7d804ad:	c4 e2 7d 18 60 08    	vbroadcastss ymm4,DWORD PTR [rax+0x8]
 7d804b3:	4d 89 c3             	mov    r11,r8
 7d804b6:	c4 c1 74 c2 12 01    	vcmpltps ymm2,ymm1,YMMWORD PTR [r10]
 7d804bc:	c4 e2 7d 18 58 0c    	vbroadcastss ymm3,DWORD PTR [rax+0xc]
 7d804c2:	49 c1 eb 03          	shr    r11,0x3
 7d804c6:	c5 c4 c2 c5 01       	vcmpltps ymm0,ymm7,ymm5
 7d804cb:	c5 fd db c2          	vpand  ymm0,ymm0,ymm2
 7d804cf:	c5 dc 59 13          	vmulps ymm2,ymm4,YMMWORD PTR [rbx]
 7d804d3:	c4 e3 65 4a c2 00    	vblendvps ymm0,ymm3,ymm2,ymm0
 7d804d9:	c4 c1 7c 11 06       	vmovups YMMWORD PTR [r14],ymm0
 7d804de:	49 83 fb 01          	cmp    r11,0x1
 7d804e2:	74 25                	je     0x7d80509
 7d804e4:	c4 c1 7c 10 42 20    	vmovups ymm0,YMMWORD PTR [r10+0x20]
 7d804ea:	c5 dc 59 63 20       	vmulps ymm4,ymm4,YMMWORD PTR [rbx+0x20]
 7d804ef:	c5 fc c2 ed 01       	vcmpltps ymm5,ymm0,ymm5
 7d804f4:	c5 f4 c2 c0 01       	vcmpltps ymm0,ymm1,ymm0
 7d804f9:	c5 fd db c5          	vpand  ymm0,ymm0,ymm5
 7d804fd:	c4 e3 65 4a dc 00    	vblendvps ymm3,ymm3,ymm4,ymm0
 7d80503:	c4 c1 7c 11 5e 20    	vmovups YMMWORD PTR [r14+0x20],ymm3
 7d80509:	4d 89 c2             	mov    r10,r8
 7d8050c:	49 83 e2 f8          	and    r10,0xfffffffffffffff8
 7d80510:	4c 01 d6             	add    rsi,r10
 7d80513:	41 f6 c0 07          	test   r8b,0x7
 7d80517:	0f 84 1c 01 00 00    	je     0x7d80639
 7d8051d:	4d 29 d0             	sub    r8,r10
 7d80520:	4d 8d 58 ff          	lea    r11,[r8-0x1]
 7d80524:	49 83 fb 02          	cmp    r11,0x2
 7d80528:	76 59                	jbe    0x7d80583
 7d8052a:	48 8b 5c 24 48       	mov    rbx,QWORD PTR [rsp+0x48]
 7d8052f:	c4 e2 79 18 48 04    	vbroadcastss xmm1,DWORD PTR [rax+0x4]
 7d80535:	c4 e2 79 18 00       	vbroadcastss xmm0,DWORD PTR [rax]
 7d8053a:	c4 e2 79 18 50 08    	vbroadcastss xmm2,DWORD PTR [rax+0x8]
 7d80540:	49 01 da             	add    r10,rbx
 7d80543:	c4 a1 78 10 3c 92    	vmovups xmm7,XMMWORD PTR [rdx+r10*4]
 7d80549:	c4 a1 68 59 14 91    	vmulps xmm2,xmm2,XMMWORD PTR [rcx+r10*4]
 7d8054f:	c5 c0 c2 c9 01       	vcmpltps xmm1,xmm7,xmm1
 7d80554:	c5 f8 c2 c7 01       	vcmpltps xmm0,xmm0,xmm7
 7d80559:	c5 f9 db c1          	vpand  xmm0,xmm0,xmm1
 7d8055d:	c4 e2 79 18 48 0c    	vbroadcastss xmm1,DWORD PTR [rax+0xc]
 7d80563:	c4 e3 71 4a c2 00    	vblendvps xmm0,xmm1,xmm2,xmm0
 7d80569:	c4 81 78 11 04 94    	vmovups XMMWORD PTR [r12+r10*4],xmm0
 7d8056f:	4d 89 c2             	mov    r10,r8
 7d80572:	49 83 e2 fc          	and    r10,0xfffffffffffffffc
 7d80576:	4c 01 d6             	add    rsi,r10
 7d80579:	41 83 e0 03          	and    r8d,0x3
 7d8057d:	0f 84 b6 00 00 00    	je     0x7d80639
 7d80583:	c5 fa 10 0c b2       	vmovss xmm1,DWORD PTR [rdx+rsi*4]
 7d80588:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d8058c:	4c 8d 04 b5 00 00 00 	lea    r8,[rsi*4+0x0]
 7d80593:	00 
 7d80594:	c5 fa 10 04 b1       	vmovss xmm0,DWORD PTR [rcx+rsi*4]
 7d80599:	4f 8d 14 04          	lea    r10,[r12+r8*1]
 7d8059d:	0f 86 aa 01 00 00    	jbe    0x7d8074d
 7d805a3:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d805a8:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d805ac:	0f 86 9b 01 00 00    	jbe    0x7d8074d
 7d805b2:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d805b7:	c4 c1 7a 11 02       	vmovss DWORD PTR [r10],xmm0
 7d805bc:	4c 8d 56 01          	lea    r10,[rsi+0x1]
 7d805c0:	4c 39 d7             	cmp    rdi,r10
 7d805c3:	7e 74                	jle    0x7d80639
 7d805c5:	c4 a1 7a 10 4c 02 04 	vmovss xmm1,DWORD PTR [rdx+r8*1+0x4]
 7d805cc:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d805d0:	4f 8d 54 04 04       	lea    r10,[r12+r8*1+0x4]
 7d805d5:	c4 a1 7a 10 44 01 04 	vmovss xmm0,DWORD PTR [rcx+r8*1+0x4]
 7d805dc:	0f 86 b3 01 00 00    	jbe    0x7d80795
 7d805e2:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d805e7:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d805eb:	0f 86 a4 01 00 00    	jbe    0x7d80795
 7d805f1:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d805f6:	48 83 c6 02          	add    rsi,0x2
 7d805fa:	c4 c1 7a 11 02       	vmovss DWORD PTR [r10],xmm0
 7d805ff:	48 39 f7             	cmp    rdi,rsi
 7d80602:	7e 35                	jle    0x7d80639
 7d80604:	c4 a1 7a 10 4c 02 08 	vmovss xmm1,DWORD PTR [rdx+r8*1+0x8]
 7d8060b:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d80610:	4b 8d 74 04 08       	lea    rsi,[r12+r8*1+0x8]
 7d80615:	c4 a1 7a 10 44 01 08 	vmovss xmm0,DWORD PTR [rcx+r8*1+0x8]
 7d8061c:	c5 f8 2f d1          	vcomiss xmm2,xmm1
 7d80620:	0f 86 8d 01 00 00    	jbe    0x7d807b3
 7d80626:	c5 f8 2f 08          	vcomiss xmm1,DWORD PTR [rax]
 7d8062a:	0f 86 83 01 00 00    	jbe    0x7d807b3
 7d80630:	c5 fa 59 40 08       	vmulss xmm0,xmm0,DWORD PTR [rax+0x8]
 7d80635:	c5 fa 11 06          	vmovss DWORD PTR [rsi],xmm0
 7d80639:	48 8b 74 24 58       	mov    rsi,QWORD PTR [rsp+0x58]
 7d8063e:	49 83 c5 01          	add    r13,0x1
 7d80642:	4d 03 61 18          	add    r12,QWORD PTR [r9+0x18]
 7d80646:	49 03 49 20          	add    rcx,QWORD PTR [r9+0x20]
 7d8064a:	49 03 51 28          	add    rdx,QWORD PTR [r9+0x28]
 7d8064e:	49 39 f5             	cmp    r13,rsi
 7d80651:	0f 84 32 f3 ff ff    	je     0x7d7f989
 7d80657:	e9 ff fc ff ff       	jmp    0x7d8035b
 7d8065c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
 7d80660:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80665:	e9 2f f7 ff ff       	jmp    0x7d7fd99
 7d8066a:	31 db                	xor    ebx,ebx
 7d8066c:	45 31 c0             	xor    r8d,r8d
 7d8066f:	bf 03 00 00 00       	mov    edi,0x3
 7d80674:	e9 03 f6 ff ff       	jmp    0x7d7fc7c
 7d80679:	4c 89 c7             	mov    rdi,r8
 7d8067c:	e9 8d f6 ff ff       	jmp    0x7d7fd0e
 7d80681:	4c 8b 74 24 60       	mov    r14,QWORD PTR [rsp+0x60]
 7d80686:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
 7d8068d:	00 00 00 
 7d80690:	c5 fa 10 04 b2       	vmovss xmm0,DWORD PTR [rdx+rsi*4]
 7d80695:	c5 fa 10 50 04       	vmovss xmm2,DWORD PTR [rax+0x4]
 7d8069a:	c5 fa 10 0c b1       	vmovss xmm1,DWORD PTR [rcx+rsi*4]
 7d8069f:	c5 f8 2f d0          	vcomiss xmm2,xmm0
 7d806a3:	76 24                	jbe    0x7d806c9
 7d806a5:	c5 f8 2f 00          	vcomiss xmm0,DWORD PTR [rax]
 7d806a9:	76 1e                	jbe    0x7d806c9
 7d806ab:	c5 f2 59 48 08       	vmulss xmm1,xmm1,DWORD PTR [rax+0x8]
 7d806b0:	c4 c1 7a 11 0c b4    	vmovss DWORD PTR [r12+rsi*4],xmm1
 7d806b6:	48 83 c6 01          	add    rsi,0x1
 7d806ba:	48 39 f7             	cmp    rdi,rsi
 7d806bd:	7f d1                	jg     0x7d80690
 7d806bf:	4c 89 74 24 60       	mov    QWORD PTR [rsp+0x60],r14
 7d806c4:	e9 70 ff ff ff       	jmp    0x7d80639
 7d806c9:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d806ce:	c4 c1 7a 11 04 b4    	vmovss DWORD PTR [r12+rsi*4],xmm0
 7d806d4:	48 83 c6 01          	add    rsi,0x1
 7d806d8:	48 39 f7             	cmp    rdi,rsi
 7d806db:	7f b3                	jg     0x7d80690
 7d806dd:	eb e0                	jmp    0x7d806bf
 7d806df:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d806e4:	e9 cb ee ff ff       	jmp    0x7d7f5b4
 7d806e9:	c5 fa 10 48 0c       	vmovss xmm1,DWORD PTR [rax+0xc]
 7d806ee:	e9 3e f8 ff ff       	jmp    0x7d7ff31
 7d806f3:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d806f8:	e9 f7 ee ff ff       	jmp    0x7d7f5f4
 7d806fd:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80702:	e9 6a f8 ff ff       	jmp    0x7d7ff71
 7d80707:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d8070c:	e9 23 ef ff ff       	jmp    0x7d7f634
 7d80711:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80716:	e9 96 f8 ff ff       	jmp    0x7d7ffb1
 7d8071b:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80720:	e9 cc f8 ff ff       	jmp    0x7d7fff1
 7d80725:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d8072a:	e9 45 ef ff ff       	jmp    0x7d7f674
 7d8072f:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80734:	e9 7b ef ff ff       	jmp    0x7d7f6b4
 7d80739:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d8073e:	e9 ee f8 ff ff       	jmp    0x7d80031
 7d80743:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80748:	e9 a7 ef ff ff       	jmp    0x7d7f6f4
 7d8074d:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80752:	e9 60 fe ff ff       	jmp    0x7d805b7
 7d80757:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d8075c:	e9 10 f9 ff ff       	jmp    0x7d80071
 7d80761:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80766:	e9 c9 ef ff ff       	jmp    0x7d7f734
 7d8076b:	48 85 ff             	test   rdi,rdi
 7d8076e:	0f 8e fc f1 ff ff    	jle    0x7d7f970
 7d80774:	31 f6                	xor    esi,esi
 7d80776:	e9 0a ee ff ff       	jmp    0x7d7f585
 7d8077b:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80780:	e9 ef ef ff ff       	jmp    0x7d7f774
 7d80785:	48 85 ff             	test   rdi,rdi
 7d80788:	0f 8e 5f fb ff ff    	jle    0x7d802ed
 7d8078e:	31 f6                	xor    esi,esi
 7d80790:	e9 6c f7 ff ff       	jmp    0x7d7ff01
 7d80795:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d8079a:	e9 57 fe ff ff       	jmp    0x7d805f6
 7d8079f:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d807a4:	e9 48 f9 ff ff       	jmp    0x7d800f1
 7d807a9:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d807ae:	e9 fe f8 ff ff       	jmp    0x7d800b1
 7d807b3:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d807b8:	e9 78 fe ff ff       	jmp    0x7d80635
 7d807bd:	48 85 ff             	test   rdi,rdi
 7d807c0:	0f 8e 73 fe ff ff    	jle    0x7d80639
 7d807c6:	31 f6                	xor    esi,esi
 7d807c8:	e9 28 fc ff ff       	jmp    0x7d803f5
 7d807cd:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d807d2:	e9 5a f9 ff ff       	jmp    0x7d80131
 7d807d7:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d807dc:	e9 13 f0 ff ff       	jmp    0x7d7f7f4
 7d807e1:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d807e6:	e9 c9 ef ff ff       	jmp    0x7d7f7b4
 7d807eb:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d807f0:	e9 3f f0 ff ff       	jmp    0x7d7f834
 7d807f5:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d807fa:	e9 72 f9 ff ff       	jmp    0x7d80171
 7d807ff:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80804:	e9 a8 f9 ff ff       	jmp    0x7d801b1
 7d80809:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d8080e:	e9 de f9 ff ff       	jmp    0x7d801f1
 7d80813:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80818:	e9 57 f0 ff ff       	jmp    0x7d7f874
 7d8081d:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80822:	e9 cd f0 ff ff       	jmp    0x7d7f8f4
 7d80827:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d8082c:	e9 83 f0 ff ff       	jmp    0x7d7f8b4
 7d80831:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80836:	e9 f6 f9 ff ff       	jmp    0x7d80231
 7d8083b:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80840:	e9 27 f1 ff ff       	jmp    0x7d7f96c
 7d80845:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d8084a:	e9 e1 f0 ff ff       	jmp    0x7d7f930
 7d8084f:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80854:	e9 18 fa ff ff       	jmp    0x7d80271
 7d80859:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d8085e:	e9 86 fa ff ff       	jmp    0x7d802e9
 7d80863:	c5 fa 10 40 0c       	vmovss xmm0,DWORD PTR [rax+0xc]
 7d80868:	e9 40 fa ff ff       	jmp    0x7d802ad
 7d8086d:	45 31 d2             	xor    r10d,r10d
 7d80870:	e9 b5 fc ff ff       	jmp    0x7d8052a
