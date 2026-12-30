/* Remap OG V5: base of the screens in screens.c.
   Hotone's dialogs stay alive with their controls moved off screen and still do all the work. This file paints on top of them and
   turns each touch into the message the original control would have sent.

   Each screen is one draw function made of a few parts (button, choice, value...). The same function runs in three modes:
   DRAW paints it, HIT finds the part under a point, and SCAN compares every part with the last pass and repaints only what changed.
   So no screen has to say when it must be repainted. */
#include "panel.h"

const struct screen *now;
u32 win;
u8 fresh, scan_soon;
static u32 old_window;
static u8 mode;
static s16 clip[4];

/* The compiler asks for these when it copies small tables */
void __aeabi_memcpy(u8 *to, const u8 *from, u32 n) { while (n--) *to++ = *from++; }
void __aeabi_memcpy4(u8 *to, const u8 *from, u32 n) __attribute__((alias("__aeabi_memcpy")));
void __aeabi_memclr(u8 *to, u32 n) { while (n--) *to++ = 0; }
void __aeabi_memclr4(u8 *to, u32 n) __attribute__((alias("__aeabi_memclr")));

/* ---- Parts ---- */
static struct { s16 r[4]; u32 hash; } seen[150];
static u32 seen_n, scan_n;
static struct { u8 id, kind, right; s16 x, w; } found, held;
s16 start_x;                                                      /* Where the finger went down */
static u8 dragging; static s16 start_y, point[2];

int first(int x0, int y0, int x1, int y1, u32 hash)        /* Must this piece be painted now? */
{
    if (mode == DRAW) return clip[0] <= x1 && clip[2] >= x0 && clip[1] <= y1 && clip[3] >= y0;
    if (mode == SCAN && scan_n < sizeof seen / sizeof *seen) {
        s16 *r = seen[scan_n].r; int same = r[0] == x0 && r[1] == y0 && r[2] == x1 && r[3] == y1;
        if (!same || seen[scan_n].hash != hash || scan_n >= seen_n) {
            if (!same && scan_n < seen_n) invalidate_rect(win, r);
            r[0] = (s16)x0; r[1] = (s16)y0; r[2] = (s16)x1; r[3] = (s16)y1; seen[scan_n].hash = hash; invalidate_rect(win, r);
        }
        scan_n++;
    }
    return 0;
}
static u32 mix(u32 h, u32 v) { return (h ^ v) * 16777619u; }
u32 mix_text(u32 h, const char *s) { while (*s) h = mix(h, (u8)*s++); return h; }

void bar(int x, int y, int w, int h, u32 c) { if (first(x, y, x + w - 1, y + h - 1, c)) rect(c, x, y, x + w - 1, y + h - 1); }
/* One line of text in a box `h` high. Goes down to a smaller letter until it fits. */
static const u32 sizes[] = {F100, F80, F60, F42, F32, F34, F30, F24, F20};
void text(int x, int y, int w, int h, const char *s, u32 font, u32 c, int align)
{
    if (!s) s = "";
    if (!first(x, y, x + w - 1, y + h - 1, mix_text(mix(font, c), s))) return;
    for (const char *t = s; *t; t++) if ((u8)*t >= 0x80) { font = font == F30 || font == F24 || font == F20 ? F30 : F34; break; }      /* Chinese exists only in these */
    u32 i = 0; while (i < 8 && sizes[i] != font) i++;
    for (gui_font(font); i < 8 && text_width(s) > w; gui_font(sizes[i])) i++;
    put(s, x, y, x + w - 1, y + h - 1, sizes[i], c, align);
}
void arrow(int cx, int cy, int half, int dir, u32 c)
{
    if (first(cx - half, cy - half, cx + half, cy + half, c + (u32)dir)) chevron(cx, cy, half, dir, c);
}
int hit(u8 id, u8 kind, int x0, int y0, int x1, int y1, int x, int w)       /* Returns 1 while the finger is on this part */
{
    if (mode == HIT && point[0] >= x0 && point[0] <= x1 && point[1] >= y0 && point[1] <= y1) {
        found.id = id; found.kind = kind; found.x = (s16)x; found.w = (s16)w; found.right = point[0] > x + w / 2;
    }
    return held.id == id && held.kind;
}
/* Light text over a dark grey line; what is selected or on has a thick light line */
void button(u8 id, int x, int y, int w, int h, const char *s, u32 font, int on)
{
    int lit = hit(id, K_BUTTON, x - 6, y - 8, x + w + 5, y + h + 5, x, w);
    text(x, y, w, h - 7, s, font, lit ? WHITE : INK, MID);
    if (on) bar(x, y + h - 7, w, 7, lit ? WHITE : INK); else bar(x, y + h - 3, w, 3, lit ? WHITE : LINE);
}
/* Name, value between two arrows: tapping a side goes to the previous or next */
void choice(u8 id, int x, int y, int w, const char *name, const char *s, u32 font, int ball)
{
    int lit = hit(id, K_CHOICE, x - 8, y, x + w + 7, y + 98, x, w);
    text(x, y, w, 30, name, F30, GREY, MID);
    arrow(x + 10, y + 54, 13, -1, lit && !held.right ? WHITE : GREY); arrow(x + w - 11, y + 54, 13, 1, lit && held.right ? WHITE : GREY);
    text(x + 24 + ball, y + 34, w - 48 - ball, 39, s, font, INK, MID); bar(x, y + 88, w, 3, lit ? WHITE : LINE);
}
/* Splits "12.5 dB" into the number and the unit */
void split(const char *s, char *n, char *unit)
{
    u32 i = 0, j = 0;
    while (s[i] == '-' || s[i] == '+' || s[i] == '.' || s[i] == '/' || (s[i] >= '0' && s[i] <= '9')) { if (i < 11) n[i] = s[i]; i++; }
    if (!i) { for (; s[i] && i < 11; i++) n[i] = s[i]; n[i] = unit[0] = 0; return; }
    n[i > 11 ? 11 : i] = 0; while (s[i] == ' ') i++;
    while (s[i] && j < 7) unit[j++] = s[i++];
    unit[j] = 0;
}
/* Name, large value and ruler: drag it, or tap a side for one step */
void value(u8 id, int x, int y, int w, const char *name, const char *s, int v, int span, u32 font)
{
    int high = font == F80 ? 80 : font == F60 ? 62 : 46, low = font == F80 ? 33 : font == F60 ? 18 : 8, yr = y + 22 + high + 28;
    int lit = hit(id, K_VALUE, x - 8, y, x + w + 7, yr + 26, x, w); char n[12], unit[8];
    text(x, y, w + 10, 30, name, F30, lit ? WHITE : GREY, LEFT);
    if (first(x, y + 24, x + w + 9, y + 24 + high, mix_text(font, s))) {
        split(s, n, unit); gui_font(F30); int u = unit[0] ? text_width(unit) + 6 : 0; gui_font(font);
        if (text_width(n) + u > w + 10) { font = font == F80 ? F60 : F42; low = font == F60 ? 28 : low + 6; gui_font(font); }
        int a = text_width(n);
        put(n, x, y + 24, x + w + 9, y + 24 + high, font, INK, LEFT); if (u) put(unit, x + a + 6, y + 24 + low, x + w + 20, y + 54 + low, F30, GREY, LEFT);
    }
    if (first(x, yr - 22, x + w, yr + 5, mix((u32)v, (u32)span))) ruler(x, yr, w, v, span > 0 ? span : 1);
}
void on_off(u8 id, int x, int y, int w, const char *name, int on)
{
    int lit = hit(id, K_BUTTON, x - 8, y, x + w + 7, y + 98, x, w);
    text(x, y, w, 30, name, F30, GREY, MID); text(x, y + 34, w, 39, on ? "ON" : "OFF", F32, lit ? WHITE : on ? INK : GREY, MID);
    if (on) bar(x, y + 84, w, 7, lit ? WHITE : INK); else bar(x, y + 88, w, 3, lit ? WHITE : LINE);
}
void tabs(u8 id, const char *const *s, int n, int sel)
{
    int w = (760 - 12 * (n - 1)) / n;
    for (int i = 0; i < n; i++) {
        int x = 20 + i * (w + 12), lit = hit((u8)(id + i), K_BUTTON, x - 6, 84, x + w + 5, 142, x, w);
        text(x, 90, w, 34, s[i], n > 5 ? F30 : F34, lit ? WHITE : i == sel ? INK : GREY, MID);
        if (i == sel) bar(x, 126, w, 7, lit ? WHITE : INK); else bar(x, 130, w, 3, lit ? WHITE : LINE);
    }
}
void header(const char *title, const char *right, int on)
{
    button(B_BACK, 20, 14, 146, 59, "< BACK", F34, 0); if (title) text(176, 24, 448, 42, title, F32, INK, MID);
    if (right) button(B_RIGHT, 633, 14, 146, 59, right, F34, on);
}

/* ---- Shapes with soft edges ---- */
u32 fade(u32 c, int f) { return ((c >> 16) * (u32)f / 16) << 16 | ((c >> 8 & 255) * (u32)f / 16) << 8 | (c & 255) * (u32)f / 16; }
/* Span from a to b (1/16 of a pixel) on one row or column */
static void span(int row, int a, int b, int column, u32 c)
{
    int i = a >> 4, j = b >> 4, fa = 16 - (a & 15), fb = b & 15;
    if (i == j) { fa = b - a; fb = 0; }
    if (column) { rect(fade(c, fa), row, i, row, i); if (j > i + 1) rect(c, row, i + 1, row, j - 1); if (fb) rect(fade(c, fb), row, j, row, j); }
    else { rect(fade(c, fa), i, row, i, row); if (j > i + 1) rect(c, i + 1, row, j - 1, row); if (fb) rect(fade(c, fb), j, row, j, row); }
}
static int root(int n) { int r = 0; for (int b = 1 << 14; b; b >>= 1) if ((r + b) * (r + b) <= n) r += b; return r; }
/* Ring (or disc, when thick >= radius) */
void ring(int cx, int cy, int radius, int thick, u32 c)
{
    if (!first(cx - radius - 1, cy - radius - 1, cx + radius + 1, cy + radius + 1, mix(c, (u32)thick))) return;
    int r = radius * 16, q = (radius - thick) * 16;
    for (int y = -radius; y <= radius; y++) {
        int d = y * 16, x = root(r * r - d * d), k = q > 0 && d > -q && d < q ? root(q * q - d * d) : 0, m = cx * 16 + 8;
        if (!x) continue;
        if (k) { span(cy + y, m - x, m - k, 0, c); span(cy + y, m + k, m + x, 0, c); } else span(cy + y, m - x, m + x, 0, c);
    }
}
void stroke(int x0, int y0, int x1, int y1, int wide, u32 c)
{
    int dx = x1 - x0, dy = y1 - y0, ax = dx < 0 ? -dx : dx, ay = dy < 0 ? -dy : dy, col = ax >= ay, n = col ? ax : ay, t;
    int lx = x0 < x1 ? x0 : x1, ly = y0 < y1 ? y0 : y1;
    if (!first(lx - wide, ly - wide, lx + ax + wide, ly + ay + wide, mix(mix(c, (u32)(x0 * 31 + y0)), (u32)(x1 * 31 + y1))) || !n) return;
    t = wide * 16 * root(ax * ax + ay * ay) / n / 2;
    for (int i = 0; i <= n; i++) {
        int a = (col ? y0 : x0) * 16 + (col ? dy : dx) * 16 * i / n + 8;
        span(col ? x0 + (dx < 0 ? -i : i) : y0 + (dy < 0 ? -i : i), a - t, a + t, col, c);
    }
}
/* Larger than any font: enlarges the 100 px letters, `scale` in 1/16, and sharpens the edges again */
int big_width(const char *s, int scale) { gui_font(F100); return text_width(s) * scale / 16; }
void big(const char *s, int x, int y, int scale, u32 c)
{
    if (!first(x, y, x + big_width(s, scale), y + 100 * scale / 16, mix_text(c, s))) return;
    for (; *s; s++) {
        u32 f = smooth((u8)*s, F100); if (!f) continue;
        const u8 *g = (const u8 *)(B32(B32(f + 28) + 4) + 8u * ((u8)*s - 32u)); int w = g[0], line = g[2], high = 100, last = w * scale / 16; const u8 *px = *(const u8 *const *)(g + 4);
        for (int j = 0; j < high * scale / 16; j++) {
            int v = j * 256 / scale, sy = v >> 4, fy = v & 15, run = 0, old_a = 0;
            if (y + j < clip[1] || y + j > clip[3]) continue;
            for (int i = 0; i <= last; i++) {
                int a = 0;
                if (i < last) {
                    int u = i * 256 / scale, sx = u >> 4, fx = u & 15;
                    for (int k = 0; k < 4; k++) {
                        int qx = sx + (k & 1), qy = sy + (k >> 1); if (qx >= w || qy >= high) continue;
                        a += (px[qy * line + qx / 4] >> (6 - qx % 4 * 2) & 3) * (k & 1 ? fx : 16 - fx) * (k & 2 ? fy : 16 - fy);
                    }
                    a = (a - 256) / 16; a = a < 0 ? 0 : a > 16 ? 16 : a; a = (a + 1) / 4 * 4;            /* 0 to 768 becomes 0, 4, 8, 12 or 16 */
                }
                if (a != old_a || i == last) { if (old_a) rect(fade(c, old_a), x + run, y + j, x + i - 1, y + j); run = i; old_a = a; }
            }
        }
        x += g[1] * scale / 16;
    }
}
/* Block icon at 2/3 of its size (48 x 41) */
void small_icon(u32 b, int x, int y, u32 c)
{
    static u8 px[24 * 41]; const u8 *p = (const u8 *)(0x800a5c00u + 0x8b8u * b);
    if (!first(x, y, x + 47, y + 40, mix(b, c))) return;
    for (int j = 0; j < 41; j++) for (int i = 0; i < 48; i++) {
        int sx = i * 3 / 2, sy = j * 3 / 2, v = 0;
        for (int k = 0; k < 4; k++) { int u = sx + (k & 1), w = sy + (k >> 1); u = u > 71 ? 71 : u; w = w > 61 ? 61 : w; v += u & 1 ? p[w * 36 + u / 2] & 15 : p[w * 36 + u / 2] >> 4; }
        v = (v + 2) / 4; if (i & 1) px[j * 24 + i / 2] |= (u8)v; else px[j * 24 + i / 2] = (u8)(v << 4);
    }
    icon(px, 48, 41, x, y, c);
}
void check(int x, int y) { stroke(x, y + 32, x + 24, y + 56, 9, INK); stroke(x + 20, y + 61, x + 72, y, 9, INK); }

/* ---- What the finger did, kept until the next pass ---- */
static struct { u8 id, event; s16 v; } queue[8]; static u8 q_in, q_out;
static void push(u8 id, u8 event, int v)
{
    if (event == E_SLIDE && q_in != q_out) { u8 last = (u8)(q_in - 1) & 7; if (queue[last].id == id && queue[last].event == E_SLIDE) { queue[last].v = (s16)v; return; } }
    if (((q_in + 1) & 7) == q_out) return;
    queue[q_in].id = id; queue[q_in].event = event; queue[q_in].v = (s16)v; q_in = (q_in + 1) & 7;
}
static void find(int x, int y)
{
    u8 m = mode; point[0] = (s16)x; point[1] = (s16)y; found.id = found.kind = 0; mode = HIT; now->draw(); mode = m;
}
u8 down;
static u8 down_id, down_kind; static s16 down_x, down_w;
static void touched(const struct touch *t)
{
    if (t && t->pressed) {
        if (fresh) return;
        if (!down) {
            find(t->x, t->y); down = 1; dragging = 0; start_x = (s16)t->x; start_y = (s16)t->y; down_id = found.id; down_kind = found.kind; down_x = found.x; down_w = found.w;
            held = found; if (down_kind >= K_HOLD) push(down_id, E_DOWN, 0);
        } else if (down_kind == K_VALUE) {
            int d = t->x - start_x; if (d > 8 || d < -8) dragging = 1;
        } else if (down_kind == K_LIST) {
            int d = t->y - start_y; if (d > 12 || d < -12) { dragging = 1; held.id = held.kind = 0; }
        } else if (down_kind) { find(t->x, t->y); if (found.id == down_id) held = found; else held.id = held.kind = 0; }
        if (dragging && down_kind == K_LIST) push(down_id, E_SLIDE, t->y - start_y);
        else if (dragging) { int v = (t->x - down_x) * 100 / (down_w > 1 ? down_w - 1 : 1); push(down_id, E_SLIDE, v < 0 ? 0 : v > 100 ? 100 : v); }
    } else if (down) {
        if (down_kind == K_HOLD) push(down_id, E_UP, 0);
        if (t && down_kind && !dragging) { find(t->x, t->y); if (found.id == down_id) push(down_id, E_TAP, found.right); }
        down = dragging = 0; held.id = held.kind = 0;
    } else fresh = 0;
    scan_soon = 1;
}

/* ---- Window ---- */
static void panel(struct msg *m)
{
    if (m->id == PAINT) {
        const s16 *d = (const s16 *)(record(m->win) + 8); for (int i = 0; i < 4; i++) clip[i] = d[i];
        rect(0, 0, 0, 799, 479); mode = DRAW; now->draw(); return;
    }
    if (m->id == TOUCH) { touched(m->data); return; }
    if (m->id == 11 && m->win == win) win = 0;                    /* WM_DELETE: some buttons change screen at once */
    ((void (*)(struct msg *))old_window)(m);
}
/* Replaces the routine that creates each of Hotone's dialogs: keeps it, moves its controls away and takes over the window */
void take_over(const struct screen *s, struct msg *m)
{
    s->dialog(m);
    if (m->id != INIT) return;
    now = s; win = m->win; u8 *o = record(win); old_window = *(u32 *)(o + 0x10); *(u32 *)(o + 0x10) = (u32)panel;
    seen_n = 0; q_in = q_out = down = dragging = held.id = held.kind = 0; fresh = 4; scan_soon = 1;
    for (int i = 0x801; i < 0x845; i++) { u32 w = dialog_item(win, i); if (w) set_window(w, OFF_SCREEN, 0, 10, 10); }
    set_window(win, 0, 0, 800, 480);
}
u32 item(int id) { return dialog_item(win, id); }
void notify(int id, int what)                              /* 1 = pressed, 2 = released */
{
    struct msg m = {NOTIFY, win, item(id), (void *)what}; now->dialog(&m);
}
/* Hotone's three knobs: tapping the left or right half, or sliding from 0 to 100% */
void knob_tap(int k, int right)
{
    if (!now->pid) return;
    B32(now->pid) = (u32)(103 + 202 * k + (right ? 150 : 10)); struct msg m = {0x400 + 4 * k, win, 0, 0}; now->dialog(&m); B32(now->pid) = 0;
}
void knob_slide(int k, int v) { struct msg m = {0x402 + 4 * k, win, 0, (void *)v}; now->dialog(&m); }
void knob(int k, u8 event, int v) { if (event == E_TAP) knob_tap(k, v); else if (event == E_SLIDE) knob_slide(k, v); }

void scan(void)
{
    mode = SCAN; scan_n = 0; now->draw();
    for (u32 i = scan_n; i < seen_n; i++) invalidate_rect(win, seen[i].r);
    seen_n = scan_n; mode = DRAW;
}
/* Hands over what the finger did since the last pass */
void panel_events(void)
{
    while (win && q_in != q_out) { u8 i = q_out; q_out = (q_out + 1) & 7; now->act(queue[i].id, queue[i].event, queue[i].v); scan_soon = 1; }
}
