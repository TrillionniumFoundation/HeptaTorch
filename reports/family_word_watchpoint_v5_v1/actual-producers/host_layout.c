#include <stddef.h>
#include <stdio.h>
#include <sys/user.h>
int main(void) {
    printf("{\"offsets\":{\"debug_offset\":%zu,\"debug_word_bytes\":%zu,\"user_bytes\":%zu}}\n",
           offsetof(struct user, u_debugreg), sizeof(((struct user *)0)->u_debugreg[0]), sizeof(struct user));
    return 0;
}
