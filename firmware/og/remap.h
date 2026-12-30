/* Shared by remap.c (V1 to V4) and screens.c (V5): addresses of the original routines, colours and drawing helpers. */
#ifndef REMAP_H
#define REMAP_H
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef short s16;

#define FW(t, a) ((t)((a) | 1u))
#define B8(a)  (*(volatile u8 *)(a))
#define B16(a) (*(volatile u16 *)(a))
#define B32(a) (*(volatile u32 *)(a))
#define gui_color     FW(void (*)(u32), 0x115e2)
#define gui_font      FW(void (*)(u32), 0x1161c)
#define gui_text_mode FW(void (*)(int), 0x11878)
#define gui_text_in   FW(void (*)(const char *, const s16 *, int), 0xfa0c)
#define text_width    FW(int (*)(const char *), 0x1092c)
#define fill_rect     FW(void (*)(int, int, int, int), 0x10104)
#define dialog_item   FW(u32 (*)(u32, int), 0x322c0)
#define wm_object     FW(u8 *(*)(u32), 0xefcc)
#define wm_unlock     FW(void (*)(u8 **), 0xf084)
#define invalidate    FW(void (*)(u32), 0x3298c)
#define window_show   FW(void (*)(u32), 0x331b6)
#define window_hide   FW(void (*)(u32), 0x32848)
#define get_state     FW(u32 (*)(void), 0x1667c)
#define effect_name   FW(const char *(*)(u32, u32), 0x13470)
#define param_count   FW(u32 (*)(u32, u32), 0x164f0)
#define param_name    FW(const char *(*)(u32, u32, u32), 0x14fa0)
#define param_text    FW(const char *(*)(u32, u32, u32, u32), 0x150f4)
#define old_edit_tick FW(u32 (*)(void), 0x800af3d8)
#define invalidate_rect FW(void (*)(u32, const s16 *), 0x3290c)
#define set_window    FW(void (*)(u32, int, int, int, int), 0x33104)
#define to_top        FW(void (*)(u32), 0x31d9a)
#define is_down       FW(int (*)(u32), 0x4636)
#define volume_str    FW(void (*)(char *), 0x800aef72)
#define set_level     FW(void (*)(u32), 0x28984)
#define set_tempo     FW(void (*)(u32), 0x28ab8)                                         /* ms between beats */
#define tap_tempo     FW(void (*)(void), 0x1f04c)
#define edit_original FW(void (*)(struct msg *), 0x42be8)
#define adjust_original FW(void (*)(struct msg *), 0x4779c)
#define icon          FW(void (*)(const void *, int, int, int, int, u32), 0x800a574a)     /* Data, width, height, x, y, colour */

#define EDIT(n)   B8(0x20005440u + (n))      /* [2] page: 1 = effect screen; [6] block; [13] parameter page */
#define DIALOG    B32(0x20005480)
#define EDIT_DIALOG B32(0x2000547c)
#define FS_CARD   B32(0x800affc4)            /* Window of the FS1 and FS2 cards */
#define LEVEL     B16(0x200089f4)            /* Preset level, 0 to 255 */
#define TEMPO_MS  B16(0x20008bf2)
#define PLACE(b)  B16(0x200089f6u + 2 * (b)) /* Position of the block in the sound order */
#define MODELS(b) B16(0x20005514u + 2 * (b))
#define MODEL(b)  B16(0x20008a0eu + 2 * (b))
#define ON(b)     B8(0x20008b8eu + (b))
#define TARGETS(b) B16(0x20008bdau + 2 * (b)) /* Bit 0 = FS1, bit 1 = FS2 */
#define FS_LAYER(i) B32(0x2000a0bcu + 4 * (i)) /* 0 = the footswitch changes presets */

#define F100 0x801da0b0u
#define F80  0x80191ab8u
#define F60  0x801f5ff4u
#define F42  0x80162934u
#define F34  0x803209a8u
#define F30  0x802f7f64u
#define F20  0x80428c6cu
#define BGR(c) (((c) & 0xff) << 16 | ((c) & 0xff00) | (c) >> 16)
#define GOLD  0xEFBE73
#define WHITE 0xFFFFFF                      /* Under the finger */
#define GREY  0x84867B
#define DIM   0x55564E
#define INK   0xC6C7B7
#define LINE  0x5A5D52

struct msg { int id; u32 win, src; void *data; };
struct touch { int x, y; u8 pressed; };
enum { PAINT = 0x0f, TOUCH = 0x240, INIT = 0x1d, NOTIFY = 0x26 };

extern const char names[9][4];
u32 smooth(u32 c, u32 font);                 /* Jost font used in place of `font` for character c, or 0 */
void rect(u32 c, int x0, int y0, int x1, int y1);
void put(const char *s, int x0, int y0, int x1, int y1, u32 font, u32 c, int align);
u8 *record(u32 w);
void number(char *to, u32 n);
void digits(char *t, int v);
void chevron(int cx, int cy, int half, int dir, u32 c);
void ruler(int x, int y, int w, int v, int span);
const char *text_of(u32 w, u32 at);
void redraw(u32 w, int x0, int y0, int x1, int y1);
#endif
