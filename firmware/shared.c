/* Code that Remap OG and Remap Machine share: fixes for v0.9.6 */
typedef unsigned u32;
#define STATE     (*(volatile u32 *)0x20008c38)                /* 1 = play, 2 = EDIT */
#define NOW       (*(volatile u32 *)0x20008ca4)
#define LAST_PASS (*(volatile u32 *)0x800a27d4)                /* Time of the last pass on the play screen or EDIT */

/* ---- Freeze alarm ---- */
/* v0.9.6 shows the crash report when the play screen or EDIT goes 3 s without a pass. Time on any other screen counted
 * too, so the report could show up on leaving one of them. Runs in the timer interrupt, before the original check. */
void alarm_check(void)
{
    u32 s = STATE; if (s != 1 && s != 2) LAST_PASS = NOW;
    ((void (*)(void))(0x800a1908 | 1))();
}
