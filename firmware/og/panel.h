/* Parts shared by the screens of V5. See panel.c. */
#ifndef PANEL_H
#define PANEL_H
#include "remap.h"

#define F24 0x80424a2cu
#define F32 0x804270f4u
#define bank_now    FW(u32 (*)(void), 0x13990)
#define bank_name   FW(const char *(*)(u32), 0x138f0)
#define bank_label  FW(const char *(*)(u32), 0x1bcd0)
#define go_state    FW(void (*)(u32), 0x29110)
#define NOW         B32(0x20008ca4)          /* ms */
#define FINGER_DOWN B32(0x200131c4)
#define OFF_SCREEN  820

enum { LEFT = 12, RIGHT = 13, MID = 14 };
enum { DRAW, SCAN, HIT };
enum { K_BUTTON = 1, K_CHOICE, K_VALUE, K_HOLD, K_LIST };         /* K_HOLD: also tells when the finger goes down and up; K_LIST: drags up and down */
enum { E_TAP, E_SLIDE, E_DOWN, E_UP };

struct screen {
    u32 state, handle, pid;                                       /* handle and pid: where Hotone keeps the dialog and the last touch */
    u32 (*tick)(void); u32 (*touch)(const u8 *, u32); void (*dialog)(struct msg *);
    void (*draw)(void); void (*act)(u8 id, u8 event, int v); void (*pass)(void);       /* pass: runs before each scan, may be 0 */
};

/* Fixed header buttons */
enum { B_BACK = 1, B_RIGHT, B_FREE = 10 };
extern const struct screen *now;             /* Screen on show */
extern u32 win;                              /* and its window */
extern u8 fresh, scan_soon, down; extern s16 start_x;
int first(int x0, int y0, int x1, int y1, u32 hash);
u32 mix_text(u32 h, const char *s);
void bar(int x, int y, int w, int h, u32 c);
void text(int x, int y, int w, int h, const char *s, u32 font, u32 c, int align);
void arrow(int cx, int cy, int half, int dir, u32 c);
int hit(u8 id, u8 kind, int x0, int y0, int x1, int y1, int x, int w);
void button(u8 id, int x, int y, int w, int h, const char *s, u32 font, int on);
void choice(u8 id, int x, int y, int w, const char *name, const char *s, u32 font, int ball);
void split(const char *s, char *n, char *unit);
void value(u8 id, int x, int y, int w, const char *name, const char *s, int v, int span, u32 font);
void on_off(u8 id, int x, int y, int w, const char *name, int on);
void tabs(u8 id, const char *const *s, int n, int sel);
void header(const char *title, const char *right, int on);
u32 fade(u32 c, int f);
void ring(int cx, int cy, int radius, int thick, u32 c);
void stroke(int x0, int y0, int x1, int y1, int wide, u32 c);
int big_width(const char *s, int scale);
void big(const char *s, int x, int y, int scale, u32 c);
void small_icon(u32 b, int x, int y, u32 c);
void check(int x, int y);
void take_over(const struct screen *s, struct msg *m);
u32 item(int id);
void notify(int id, int what);
void knob_tap(int k, int right);
void knob_slide(int k, int v);
void knob(int k, u8 event, int v);
void scan(void);
void panel_events(void);
#endif
