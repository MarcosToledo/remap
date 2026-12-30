/* Remap OG V5: the screens that still had Hotone's look (Global, EXP pedal, drum, looper, tuner, save, calibration, reset, lock).
   For each one: how it is drawn and what each touch does. The parts and the reading of the finger are in panel.c. */
#include "panel.h"

/* ---- Global ---- */
#define GL(n) B8(0x20005c70u + (n))                               /* [2] tab, [3] page, [5] asks for the texts again */
enum { G_IO, G_USB, G_FS, G_SCREEN, G_ABOUT, G_RESET, G_TAB = 10, G_CELL = 20, G_EQ = 50 };
static const char *const global_tabs[] = {"I/O", "USB", "EXP/FS", "DISPLAY", "ABOUT", "RESET"};
static const u8 global_pages[] = {4, 2, 4, 2, 0, 0};
static struct cell { char name[24], text[24]; int v, lo, hi; } cells[4][3];     /* Hotone shows three at a time; here all pages are read */
static u8 sub, cells_tab; static u32 read_at;

static void copy(char *to, const char *s, int n) { while (*s == ' ') s++; while (*s && --n) *to++ = *s++; *to = 0; }
static void global_read(int p)                                    /* Makes Hotone's routine fill page p and copies it */
{
    GL(3) = (u8)p; GL(5) = 1; now->tick();
    for (int k = 0; k < 3; k++) {
        struct cell *c = &cells[p][k]; u32 b = item(0x814 + k); const u8 *o = record(b);
        copy(c->name, text_of(item(0x811 + k), 0x44), sizeof c->name); copy(c->text, text_of(b, 0x38), sizeof c->text);
        if (!(o[0x28] & 2)) c->text[0] = 0;                         /* Hidden: pages with fewer than three items keep old texts there */
        c->v = *(const int *)(o + 0x34); c->lo = *(const int *)(o + 0x44); c->hi = *(const int *)(o + 0x48);
    }
}
static void global_pass(void)
{
    u32 t = GL(2); if (t > 5) return;
    if (cells_tab != t) { sub = 0; read_at = NOW - 5000; }
    if ((NOW - read_at < 1000) || (cells_tab == t && down)) return;
    if (cells_tab != t) for (u32 i = 0; i < sizeof cells; i++) ((u8 *)cells)[i] = 0;
    for (int p = 0; p < global_pages[t]; p++) global_read(p);
    cells_tab = (u8)t; read_at = NOW;
}
static u32 ball_of(const char *s)                                 /* LED colours, by name */
{
    static const struct { char a[4]; u32 c; } list[] = {{"RED", 0xF2422B}, {"GRE", 0x3FBF5A}, {"BLU", 0x3D7DFF}, {"YEL", 0xF5D442}, {"WHI", 0xFFFFFF},
        {"PUR", 0x9A55E8}, {"CYA", 0x45D3E0}, {"ORA", 0xF58A2B}, {"PIN", 0xF277B8}, {"MAG", 0xE345C0}, {"VIO", 0x9A55E8}};
    for (u32 i = 0; i < sizeof list / sizeof *list; i++) { u32 k = 0; while (k < 3 && (s[k] & 0xdf) == list[i].a[k]) k++; if (k == 3) return list[i].c; }
    return 0;
}
static void global_choice(int p, int k, int x, int y, int w)
{
    const struct cell *c = &cells[p][k]; if (!c->name[0] || !c->text[0]) return;
    u32 ball = cells_tab == G_FS ? ball_of(c->text) : 0; choice((u8)(G_CELL + p * 3 + k), x, y, w, c->name, c->text, F32, ball ? 24 : 0);
    if (ball) ring(x + 42, y + 54, 11, 11, ball);
}
static void global_value(int p, int k, int x, int y, int w, u32 font, const char *name)
{
    const struct cell *c = &cells[p][k]; if (c->name[0]) value((u8)(G_CELL + p * 3 + k), x, y, w, name ? name : c->name, c->text, c->v - c->lo, c->hi - c->lo, font);
}
static void global_list(int from)                                 /* Two pages as a 3 x 2 board, skipping what is empty */
{
    for (int i = 0, n = 0; i < 6; i++) {
        const struct cell *c = &cells[from + i / 3][i % 3]; if (!c->name[0] || !c->text[0]) continue;
        global_choice(from + i / 3, i % 3, 20 + n % 3 * 260, 168 + n / 3 * 150, 240); n++;
    }
}
static void global_draw(void)
{
    u32 t = cells_tab; const struct cell *eq = &cells[1][0];
    if (t == G_IO && sub) {
        static const char *const n[] = {"LOW", "MID", "HIGH", "EQ VOLUME", "LOW FREQ", "MID FREQ", "HIGH FREQ", "MID Q"};
        static const u8 at[] = {5, 8, 10, 11, 4, 6, 9, 7};
        header("GLOBAL EQ", eq->v ? "EQ ON" : "EQ OFF", eq->v != 0);
        for (int i = 0; i < 8; i++) global_value(at[i] / 3, at[i] % 3, 20 + i % 4 * 195, i < 4 ? 100 : 300, 170, i < 4 ? F60 : F42, n[i]);
        return;
    }
    header("GLOBAL", t == G_FS ? sub ? "< FS" : "LEDS >" : 0, 0);
    tabs(G_TAB, global_tabs, 6, (int)t);
    if (t == G_IO) {
        global_value(0, 0, 20, 168, 240, F60, 0); global_choice(0, 1, 280, 168, 240); global_choice(0, 2, 540, 168, 240);
        if (eq->name[0]) { on_off(G_CELL + 3, 20, 338, 240, eq->name, eq->v != 0); button(G_EQ, 280, 348, 500, 81, "OPEN GLOBAL EQ >", F32, 0); }
    } else if (t == G_USB) {
        global_choice(0, 0, 20, 168, 370); global_choice(0, 1, 410, 168, 370); global_value(0, 2, 20, 310, 370, F60, 0); global_value(1, 0, 410, 310, 370, F60, 0);
    } else if (t == G_FS) global_list(sub ? 2 : 0);
    else if (t == G_SCREEN) global_list(0);
    else if (t == G_ABOUT) {
        char n[24]; const char *s = (const char *)0x8009f800u; u32 k = 0;                 /* "RemapOGV5 (HSM 1.1)" */
        while (s[k] && s[k] != '(' && k < 23) { n[k] = s[k]; k++; }
        while (k && n[k - 1] == ' ') k--;
        n[k] = 0; text(0, 190, 800, 99, n, F80, INK, MID);
        while (*s && *s != '(') s++;
        for (k = 0; *s && s[1] && s[1] != ')' && k < 23; k++) n[k] = *++s;
        n[k] = 0; text(0, 292, 800, 40, n, F32, GREY, MID); text(0, 400, 800, 32, "(C) Hotone Audio Co., Ltd. All rights reserved.", F34, GREY, MID);
    }
}
static void global_act(u8 id, u8 event, int v)
{
    u32 t = GL(2);
    if (id == B_BACK) { if (t == G_IO && sub) sub = 0; else notify(0x801, 2); }
    else if (id == B_RIGHT) { if (t == G_IO) goto eq; sub ^= 1; }
    else if (id == G_EQ) sub = 1;
    else if (id >= G_TAB && id < G_TAB + 6) { if (id - G_TAB != (int)t) notify(0x802 + id - G_TAB, 2); sub = 0; }
    else if (id == G_CELL + 3 && t == G_IO) eq: { GL(3) = 1; knob_tap(0, !cells[1][0].v); global_read(1); }
    else if (id >= G_CELL && id < G_CELL + 12) { int p = (id - G_CELL) / 3; GL(3) = (u8)p; knob((id - G_CELL) % 3, event, v); global_read(p); if (event == E_TAP) read_at = NOW - 5000; }
}

/* ---- EXP pedal ---- */
#define EX(n) B8(0x20005b44u + (n))                               /* [3] page, [7] tab, [8] row */
#define quick_get   FW(void (*)(u32, u16 *, u16 *, u16 *), 0x13ed4)
#define ctrl_get    FW(void (*)(u32, u16 *), 0x13a58)
#define exp_targets FW(void (*)(u32, u16 *, u16 *, u16 *), 0x13d04)
#define exp_volume  FW(void (*)(u32, u16 *), 0x13d88)
#define exp_range   FW(void (*)(u32, u32, u16 *, u16 *, u16 *), 0x13b9c)
enum { X_TAB = 10, X_TARGET = 20, X_VOLUME = 25, X_CALIBRATE, X_MODULE, X_PAR, X_MIN, X_MAX, X_CURVE, X_QUICK = 40, X_CTRL = 60 };
static const char *const exp_tabs[] = {"CURRENT", "QUICK PARA", "CTRL", "EXP"};
static const char *const curves[] = {"Line", "Exp", "Log"};
static u8 target;

static const char *block_name(u32 b) { return b < 9 ? names[b] : b == 12 ? "VOLUME" : b == 13 ? "TEMPO" : "OFF"; }
static const char *par_of(u32 b, u32 p) { return b < 9 && p < (param_count(b, MODEL(b)) & 0xff) ? param_name(b, MODEL(b), p) : "OFF"; }
static void join(char *to, const char *a, const char *b) { while (*a) *to++ = *a++; if (*b) { *to++ = ' '; for (int n = 0; *b && n < 18; n++) *to++ = *b++; } *to = 0; }
static void full_name(char *to, u32 b, u32 p) { if (b < 9) join(to, names[b], par_of(b, p)); else join(to, b == 12 || b == 13 ? block_name(b) : "-", ""); }

static void preset_title(char *to, const char *before)
{
    char n[24]; const char *s = bank_name(bank_now()); int k = 0; for (; s && s[k] && k < 18; k++) n[k] = s[k];
    while (k && n[k - 1] == ' ') k--;
    n[k] = 0; while (*before) *to++ = *before++;
    join(to, bank_label(bank_now()), n);
}
static void exp_draw(void)
{
    char t[48]; u16 b[4], e[4], p[4], vol = 0; int tab = EX(7);
    preset_title(t, "EXP PEDAL "); header(t, "SAVE", 0); tabs(X_TAB, exp_tabs, 4, tab);
    exp_targets(1, b, e, p); exp_volume(1, &vol);
    if (tab == 0) {
        for (u32 i = 0; i < 6; i++) {
            int x = 20 + (int)(i / 3) * 390, y = 156 + (int)(i % 3) * 48; u32 k = 0;
            t[0] = 0;
            if (i < 3) { u16 m[12]; ctrl_get(i, m); for (u32 j = 0; j < 9; j++) if (m[j]) { if (k) t[k++] = ' '; for (int q = 0; q < 3 && names[j][q]; q++) t[k++] = names[j][q]; } t[k] = 0; if (!k) { t[0] = '-'; t[1] = 0; } }
            else { u16 a, c, d; quick_get(i - 3, &a, &c, &d); full_name(t, a, d); }
            text(x + 106, y, 262, 36, t, F32, INK, LEFT);
            t[0] = i < 3 ? 'C' : 'P'; t[1] = i < 3 ? 'T' : 'A'; t[2] = 'R'; t[3] = i < 3 ? 'L' : 'A'; t[4] = ' '; t[5] = (char)('1' + i % 3); t[6] = 0;
            text(x, y + 3, 100, 32, t, F30, GREY, LEFT);
        }
        bar(20, 312, 760, 2, LINE); text(20, 330, 100, 32, "EXP", F30, GREY, LEFT); text(20, 426, 100, 32, "VOLUME", F30, GREY, LEFT);
        text(126, 422, 100, 36, vol ? "ON" : "OFF", F32, vol ? INK : GREY, LEFT);
        for (int i = 0; i < 4; i++) {
            int x = 126 + i % 2 * 330, y = 328 + i / 2 * 48; full_name(t, b[i], p[i]); text(x + 28, y, 290, 36, t, F32, INK, LEFT);
            number(t, (u32)i + 1); text(x, y + 2, 20, 32, t, F30, GREY, LEFT);
        }
    } else if (tab == 1) {
        for (int i = 0; i < 3; i++) {
            u16 a, c, d; int x = 20 + 260 * i; quick_get((u32)i, &a, &c, &d);
            char h[] = "PARA 1"; h[5] = (char)('1' + i); text(x, 148, 240, 36, h, F34, INK, MID);
            choice((u8)(X_QUICK + 2 * i), x, 192, 240, "MODULE", block_name(a), F42, 0);
            if (a < 9) { text(x, 300, 240, 30, effect_name(a, MODEL(a)), F30, GREY, MID); choice((u8)(X_QUICK + 2 * i + 1), x, 350, 240, "PARAMETER", par_of(a, d), F42, 0); }
        }
    } else if (tab == 2) {
        for (u32 r = 0; r < 3; r++) {
            u16 m[12]; int y = 150 + (int)r * 108; char h[] = "CTRL 1"; h[5] = (char)('1' + r); ctrl_get(r, m); text(20, y + 26, 92, 32, h, F34, INK, LEFT);
            for (u32 j = 0; j < 9; j++) {
                int x = 118 + (int)j * 74, lit = hit((u8)(X_CTRL + r * 9 + j), K_BUTTON, x - 4, y - 6, x + 69, y + 98, x, 66), on = m[j] != 0;
                small_icon(j, x + 9, y, lit ? WHITE : on ? INK : DIM); text(x, y + 47, 66, 28, names[j], F24, lit ? WHITE : on ? INK : GREY, MID);
                if (on) bar(x, y + 78, 66, 7, lit ? WHITE : INK); else bar(x, y + 82, 66, 3, lit ? WHITE : LINE);
            }
        }
    } else {
        u32 i = target; u16 lo[4], hi[4], cu[4]; exp_range(1, 1, lo, hi, cu);
        text(20, 160, 90, 32, "TARGET", F30, GREY, LEFT);
        for (u32 k = 0; k < 4; k++) { number(t, k + 1); button((u8)(X_TARGET + k), 112 + (int)k * 62, 146, 52, 56, t, F32, k == i); }
        button(X_VOLUME, 384, 146, 196, 56, vol ? "VOLUME ON" : "VOLUME OFF", F34, vol != 0); button(X_CALIBRATE, 594, 146, 186, 56, "CALIBRATE >", F34, 0);
        choice(X_MODULE, 20, 222, 220, "MODULE", block_name(b[i]), F42, 0);
        if (b[i] > 8) return;
        text(20, 322, 220, 28, effect_name(b[i], MODEL(b[i])), F24, GREY, MID); choice(X_PAR, 20, 360, 220, "PARAMETER", par_of(b[i], p[i]), F42, 0);
        digits(t, lo[i]); value(X_MIN, 270, 232, 150, "MIN", t, lo[i], 100, F80); digits(t, hi[i]); value(X_MAX, 446, 232, 150, "MAX", t, hi[i], 100, F80);
        bar(626, 230, 3, 112, LINE); bar(626, 340, 150, 3, LINE);
        if (cu[i] == 1 || cu[i] == 2) {                             /* Two shapes made of short strokes */
            static const u8 bend[] = {0, 2, 7, 15, 27, 42, 60, 80, 102};
            for (int k = 0; k < 8; k++) if (cu[i] == 1) stroke(630 + k * 18, 337 - bend[k], 648 + k * 18, 337 - bend[k + 1], 5, INK); else stroke(774 - k * 18, 235 + bend[k], 756 - k * 18, 235 + bend[k + 1], 5, INK);
        } else stroke(630, 337, 774, 235, 5, INK);
        choice(X_CURVE, 624, 360, 156, "CURVE", curves[cu[i] > 2 ? 0 : cu[i]], F32, 0);
        text(270, 412, 326, 28, "DRAG THE VALUES", F24, DIM, LEFT);
    }
}
/* Places Hotone's routine on the right tab, row and page and turns one of its knobs */
static void exp_knob(int row, int page, int k, u8 event, int v) { EX(8) = (u8)row; EX(3) = (u8)page; knob(k, event, v); }
static void exp_act(u8 id, u8 event, int v)
{
    if (id == B_BACK) notify(0x801, 2);
    else if (id == B_RIGHT) notify(0x802, 2);
    else if (id >= X_TAB && id < X_TAB + 4) { u32 l = item(0x830); if (l) *(s16 *)(record(l) + 0x90) = (s16)(id - X_TAB); notify(0x830, 2); }
    else if (id >= X_TARGET && id < X_TARGET + 4) target = (u8)(id - X_TARGET);
    else if (id == X_VOLUME) exp_knob(0, 4, 0, E_TAP, 1);
    else if (id == X_CALIBRATE) { u32 l = item(0x831); if (l) *(s16 *)(record(l) + 0x90) = 2; notify(0x831, 2); }
    else if (id == X_MODULE || id == X_PAR) exp_knob(0, target, id == X_PAR ? 2 : 0, event, v);
    else if (id >= X_MIN && id <= X_CURVE) exp_knob(1, target, id - X_MIN, event, v);
    else if (id >= X_QUICK && id < X_QUICK + 6) exp_knob((id - X_QUICK) / 2, 0, (id - X_QUICK) % 2 * 2, event, v);
    else if (id >= X_CTRL && id < X_CTRL + 27) { int j = (id - X_CTRL) % 9; exp_knob((id - X_CTRL) / 9, j / 3, j % 3, E_TAP, 1); }
}

/* ---- Drum ---- */
#define get16(a, v) do { v = 0; FW(void (*)(u16 *), a)(&v); } while (0)
#define drum_names ((const char *const *)0x20005940)
#define DRUMS 100
enum { M_PLAY = 10, M_TEMPO, M_VOLUME, M_SYNC, M_STRIP, M_ROW = 20 };
static s16 top_row, top_was; static u8 drum_seen;
static int row_limit(int v) { return v < 0 ? 0 : v > DRUMS - 4 ? DRUMS - 4 : v; }
static u8 drum_is_on(void) { u8 v[4] = {0}; FW(void (*)(u8 *), 0x13b50)(v); return v[0]; }

static void drum_draw(void)
{
    u16 type, sync; char t[8]; int on = drum_is_on(); get16(0x13b60, type); get16(0x139ac, sync);
    header("DRUM", 0, 0);
    for (int i = 0; i < 4; i++) {
        int y = 92 + i * 54, n = top_row + i, sel = n == type, lit = hit((u8)(M_ROW + i), K_LIST, 12, y - 4, 436, y + 49, 20, 410);
        t[0] = (char)('0' + (n + 1) / 100); number(t + (n >= 99), (u32)(n + 1) % 100); if (n < 99 && n > 8) number(t, (u32)n + 1); else if (n < 9) { t[0] = '0'; number(t + 1, (u32)n + 1); } else { t[0] = '1'; t[1] = '0'; t[2] = '0'; t[3] = 0; }
        text(18, y + 6, 42, 30, t, F30, GREY, RIGHT); text(74, y, 356, 40, drum_names[n], sel ? F42 : F34, lit ? WHITE : sel ? INK : GREY, LEFT);
        if (sel) bar(20, y + 42, 410, 7, lit ? WHITE : INK); else bar(20, y + 46, 410, 3, lit ? WHITE : LINE);
    }
    int strip = hit(M_STRIP, K_LIST, 437, 86, 474, 312, 446, 3), at = 96 + top_row * 162 / (DRUMS - 4);
    bar(446, 96, 3, 208, LINE); bar(443, at, 9, 46, strip ? WHITE : INK);
    int lit = hit(M_PLAY, K_BUTTON, 484, 86, 786, 310, 490, 290); u32 c = lit ? WHITE : INK;
    if (on) bar(597, 122, 76, 76, c); else if (first(608, 116, 676, 204, c)) for (int i = 0; i < 88; i++) rect(c, 608, 116 + i, 609 + (i < 44 ? i : 87 - i) * 3 / 2, 116 + i);
    text(490, 218, 290, 62, on ? "STOP" : "PLAY", F60, c, MID); if (on) bar(490, 295, 290, 7, c); else bar(490, 299, 290, 3, lit ? WHITE : LINE);
    int bpm = *(const int *)(record(item(0x820)) + 0x34), vol = *(const int *)(record(item(0x821)) + 0x34); char b[12];
    digits(b, bpm); u32 k = 0; while (b[k]) k++;
    b[k] = 'B'; b[k + 1] = 'P'; b[k + 2] = 'M'; b[k + 3] = 0; value(M_TEMPO, 20, 330, 260, "TEMPO", b, bpm - 40, 210, F60);
    digits(b, vol); value(M_VOLUME, 310, 330, 200, "VOLUME", b, vol, 99, F60);
    on_off(M_SYNC, 560, 352, 220, "BPM SYNC", sync != 0);
}
static void drum_pass(void) { if (!drum_seen) { u16 type; get16(0x13b60, type); top_row = (s16)row_limit(type - 1); drum_seen = 1; } }
static void drum_act(u8 id, u8 event, int v)
{
    if (id == B_BACK) notify(0x801, 2);
    else if (id == M_PLAY) notify(0x802, 2);
    else if (id >= M_TEMPO && id <= M_SYNC) knob(id - M_TEMPO, event, v);
    else if (event == E_DOWN) top_was = top_row;
    else if (event == E_SLIDE) top_row = (s16)row_limit(id == M_STRIP ? top_was + v * (DRUMS - 4) / 162 : top_was - (v + (v < 0 ? -27 : 27)) / 54);
    else if (event == E_TAP && id >= M_ROW && id < M_ROW + 4) FW(void (*)(u32), 0x276c4)((u32)(top_row + id - M_ROW));
}

/* ---- Looper ---- */
#define LP(n) B8(0x20005ad0u + (n))                               /* [1] page */
#define load_string FW(const char *(*)(u32), 0x1bcdc)
enum { L_PREV = 10, L_NEXT, L_REC_VOL, L_LOOP_VOL, L_REC, L_PLAY, L_HALF, L_REV, L_DRUM, L_SYNC, L_PRE, L_POST, L_FS1, L_FS2 };
static u32 loop_state(void) { u16 v[4] = {0}; FW(void (*)(u16 *, u32), 0x14050)(v, 1); return v[0]; }
static u32 loop_fs(u32 i) { u16 v[4] = {0}; FW(void (*)(u32, u16 *), 0x140a4)(i, v); return v[0]; }
static int level99(u32 a) { u16 v; get16(a, v); return (v * 99 + 127) / 255; }
static void upper(char *to, const char *s, int n) { while (*s && --n) { *to++ = *s >= 'a' && *s <= 'z' ? (char)(*s - 32) : *s; s++; } *to = 0; }

static void looper_draw(void)
{
    static const char *const state[] = {"READY", "REC", "PLAY", "DUB", "STOP", "CLEAR"};
    u32 s = loop_state(), running = s >= 1 && s <= 3; u16 pre, half, rev, sync; char t[48]; int lit;
    get16(0x13f68, pre); get16(0x13fdc, half); get16(0x13f78, rev); get16(0x13b30, sync);
    button(B_BACK, 20, 14, 146, 59, "< BACK", F34, 0); preset_title(t, ""); text(240, 24, 320, 42, t, F32, INK, MID); button(B_RIGHT, 633, 14, 146, 59, "CLEAR", F34, 0);
    lit = hit(L_PREV, K_BUTTON, 172, 6, 238, 82, 172, 66); arrow(206, 45, 16, -1, lit ? WHITE : GREY);
    lit = hit(L_NEXT, K_BUTTON, 562, 6, 627, 82, 562, 66); arrow(594, 45, 16, 1, lit ? WHITE : GREY);
    text(20, 86, 200, 62, state[s > 5 ? 0 : s], F60, running ? INK : GREY, LEFT);
    char n[12], unit[8]; split(text_of(item(0x813), 0x44), n, unit); u32 k = 0; while (n[k]) k++;
    n[k] = 0; text(260, 80, 174, 68, n, F60, INK, RIGHT); text(438, 106, 24, 32, "s", F30, GREY, LEFT);
    const u8 *o = record(item(0x821)); int v = *(const int *)(o + 0x34), hi = *(const int *)(o + 0x48);
    if (hi < 1 || !s || s == 5) { v = 0; hi = 1; }
    v = v < 0 ? 0 : v > hi ? hi : v; bar(20, 166, 440, 3, LINE); if (v) bar(20, 161, 440 * v / hi, 13, running ? GOLD : INK);
    v = level99(0x14040); digits(t, v); value(L_REC_VOL, 490, 84, 125, "REC LEVEL", t, v, 99, F42);
    v = level99(0x13fec); digits(t, v); value(L_LOOP_VOL, 645, 84, 125, "LOOP LEVEL", t, v, 99, F42);
    lit = hit(L_REC, K_BUTTON, 14, 200, 95, 276, 20, 70); ring(55, 232, 11, 11, lit ? WHITE : INK); bar(20, s == 1 || s == 3 ? 261 : 265, 70, s == 1 || s == 3 ? 7 : 3, lit ? WHITE : s == 1 || s == 3 ? INK : LINE);
    lit = hit(L_PLAY, K_BUTTON, 97, 200, 178, 276, 102, 70); u32 c = lit ? WHITE : INK;
    if (s == 2) bar(127, 222, 21, 21, c); else if (first(127, 220, 148, 244, c)) for (int i = 0; i < 25; i++) rect(c, 128, 220 + i, 129 + (i < 13 ? i : 24 - i) * 3 / 2, 220 + i);
    bar(102, s == 2 ? 261 : 265, 70, s == 2 ? 7 : 3, lit ? WHITE : s == 2 ? INK : LINE);
    button(L_HALF, 184, 206, 112, 62, "1/2 SPD", F34, half != 0); button(L_REV, 308, 206, 76, 62, "REV", F34, rev != 0);
    button(L_DRUM, 396, 206, 92, 62, "DRUM", F34, drum_is_on()); button(L_SYNC, 500, 206, 92, 62, "SYNC", F34, sync != 0);
    button(L_PRE, 604, 206, 76, 62, "PRE", F34, pre != 0); button(L_POST, 692, 206, 88, 62, "POST", F34, pre == 0);
    for (u32 i = 0; i < 2; i++) {
        u32 f = loop_fs(i), on = running && f < 2; int x = i ? 418 : 132, r = i ? 728 : 72;
        lit = hit((u8)(L_FS1 + i), K_BUTTON, i ? 402 : 14, 300, i ? 786 : 398, 456, x, 250);
        ring(r, 374, 42, on ? 9 : 4, on ? GOLD : GREY); ring(r, 374, 29, 2, on ? GOLD : GREY);
        upper(t, f < 9 ? load_string(191 + f) : "", 20); text(x, 336, 250, 52, t, F42, lit ? WHITE : on ? GOLD : INK, i ? RIGHT : LEFT);
        text(x, 390, 250, 28, "TAP TO CHANGE", F24, GREY, i ? RIGHT : LEFT); bar(i ? 478 : 132, 426, 190, 3, lit ? WHITE : LINE);
    }
}
static void looper_act(u8 id, u8 event, int v)
{
    static const u16 to[] = {0x80a, 0x80b, 0, 0, 0x804, 0x803, 0x805, 0x806, 0x807, 0x808};
    if (id == B_BACK) notify(0x802, 2);
    else if (id == B_RIGHT) notify(0x809, 2);
    else if (id == L_REC_VOL || id == L_LOOP_VOL) { LP(1) = 0; knob(id == L_REC_VOL ? 0 : 2, event, v); }
    else if (id >= L_PREV && id <= L_SYNC) notify(to[id - L_PREV], 2);
    else if (id == L_PRE || id == L_POST) { u16 pre; get16(0x13f68, pre); if ((pre != 0) != (id == L_PRE)) { LP(1) = 0; knob_slide(1, id == L_PRE ? 100 : 0); } }
    else if (id == L_FS1 || id == L_FS2) { int i = id - L_FS1; LP(1) = 1; if (loop_fs((u32)i) >= 8) knob_slide(i, 0); else knob_tap(i, 1); }
}

/* ---- Tuner ---- */
enum { N_LESS = 10, N_MORE, N_MODE = 20 };
#define TUNER_ON B32(0x20008c50)
static void sharp(int x, int y, int s, u32 c)
{
    stroke(x + s, y, x + s, y + 5 * s, s / 3, c); stroke(x + s * 5 / 2, y - s / 3, x + s * 5 / 2, y + 5 * s - s / 3, s / 3, c);
    stroke(x, y + s * 5 / 3, x + s * 7 / 2, y + s * 4 / 3, s / 2, c); stroke(x, y + s * 11 / 3, x + s * 7 / 2, y + s * 10 / 3, s / 2, c);
}
static int tuner_cents(void)                                      /* -100 to 100, 0 = in tune */
{
    u32 f = 0; FW(void (*)(u32 *), 0x166cc)(&f); int e = (int)(f >> 23 & 255) - 127, v = (int)((f & 0x7fffff) | 0x800000);
    if (e < 0) return 0;
    v = e > 7 ? 200 : v >> (23 - e); return f >> 31 ? -v : v;
}
static void tuner_draw(void)
{
    static const char *const names3[] = {"THRU", "BYPASS", "MUTE"}; static const u8 modes[] = {1, 2, 0};
    const char *s = TUNER_ON ? text_of(item(0x803), 0x44) : ""; int off = tuner_cents(), heard = s[0] >= 'A' && s[0] <= 'G', tuned = heard && off >= -10 && off <= 10; char t[12]; u16 ref, mode;
    header("TUNER", 0, 0); get16(0x166ec, ref); get16(0x166a4, mode);
    u32 c = tuned ? INK : GREY;
    if (heard) {
        char l[2] = {s[0], 0}; int w = big_width(l, 37); big(l, 280 - w / 2, 62, 37, c);
        if (text_of(item(0x804), 0x44)[0] == '#') sharp(280 + w / 2 + 14, 118, 12, c);
    } else text(20, 180, 520, 42, "PLAY A STRING", F32, DIM, MID);
    bar(40, 390, 480, 3, LINE);
    for (int i = 0; i <= 20; i++) { int h = i == 10 ? 44 : i % 5 ? 12 : 24; bar(39 + i * 24, 390 - h, i == 10 ? 4 : 2, h, i == 10 ? INK : LINE); }
    if (heard) { int p = off < -100 ? -100 : off > 100 ? 100 : off; bar(276 + p * 240 / 100 - (tuned ? 4 : 0), 340, tuned ? 18 : 10, 68, INK); }
    text(30, 414, 60, 42, "b", F42, GREY, LEFT); sharp(488, 420, 7, GREY);
    text(590, 92, 190, 30, "REF PITCH", F30, GREY, MID); digits(t, ref);
    u32 k = 0; while (t[k]) k++;
    t[k] = ' '; t[k + 1] = 'H'; t[k + 2] = 'z'; t[k + 3] = 0; text(590, 118, 190, 48, t, F42, INK, MID);
    int lit = hit(N_LESS, K_BUTTON, 584, 172, 684, 240, 590, 90); bar(624, 200, 22, 3, lit ? WHITE : INK); bar(590, 233, 90, 3, lit ? WHITE : LINE);
    lit = hit(N_MORE, K_BUTTON, 686, 172, 786, 240, 690, 90); bar(724, 200, 22, 3, lit ? WHITE : INK); bar(734, 190, 3, 23, lit ? WHITE : INK); bar(690, 233, 90, 3, lit ? WHITE : LINE);
    for (int i = 0; i < 3; i++) button((u8)(N_MODE + i), 590, 254 + i * 70, 190, 58, names3[i], F34, mode == modes[i]);
}
static void tuner_act(u8 id, u8 event, int v)
{
    static const u8 at[] = {50, 100, 0}; (void)event; (void)v;
    if (id == B_BACK) notify(0x801, 2);
    else if (id == N_LESS || id == N_MORE) knob_tap(0, id == N_MORE);
    else if (id >= N_MODE && id < N_MODE + 3) knob_slide(1, at[id - N_MODE]);
}

/* ---- Save ---- */
enum { S_NAME = 10, S_STEP, S_KEY = 20 };                         /* The keys follow Hotone's order: 26 characters, abc, 123, space, delete */
static int name_x(const char *s, int n) { char t[24]; int i = 0; for (; i < n && s[i] && i < 23; i++) t[i] = s[i]; t[i] = 0; gui_font(F60); return text_width(t); }
static void delete_sign(int x, int y, u32 c)
{
    stroke(x + 12, y, x + 43, y, 3, c); stroke(x + 12, y + 26, x + 43, y + 26, 3, c); stroke(x + 43, y, x + 43, y + 26, 3, c);
    stroke(x, y + 13, x + 12, y, 3, c); stroke(x, y + 13, x + 12, y + 26, 3, c); stroke(x + 20, y + 7, x + 32, y + 19, 3, c); stroke(x + 32, y + 7, x + 20, y + 19, 3, c);
}
static void save_draw(void)
{
    static const struct { u16 id, x; char s[4]; } step[] = {{0x803, 180, "<<"}, {0x805, 254, "<"}, {0x824, 482, ">"}, {0x804, 556, ">>"}};
    u32 edit = item(0x833); const u8 *o = record(edit); const char *s = text_of(edit, 0x44); int cursor = *(const u16 *)(o + 0x58), n = 0; while (s[n]) n++;
    header(0, "SAVE", 0);
    for (int i = 0; i < 4; i++) button((u8)(S_STEP + i), step[i].x, 14, 64, 59, step[i].s, F32, 0);
    text(320, 12, 160, 60, text_of(item(0x832), 0x44), F60, INK, MID);
    hit(S_NAME, K_BUTTON, 14, 86, 786, 170, 24, 740); text(24, 94, 750, 62, s, F60, INK, LEFT);
    bar(24 + name_x(s, cursor) + 2, 102, 3, 50, WHITE); bar(20, 164, 760, 3, LINE);
    char t[8]; number(t, (u32)(n > 16 ? 16 : n)); u32 k = 0; while (t[k]) k++;
    t[k] = '/'; t[k + 1] = '1'; t[k + 2] = '6'; t[k + 3] = 0; text(700, 138, 80, 24, t, F20, n >= 16 ? INK : DIM, RIGHT);
    for (int i = 0; i < 30; i++) {
        static const s16 other[4][2] = {{200, 2800}, {200, 3780}, {968, 3780}, {7112, 3780}};
        int row = i < 10 ? 0 : i < 19 ? 1 : 2, x = i < 26 ? (row == 0 ? 200 + i * 768 : row == 1 ? 968 + (i - 10) * 768 : 1736 + (i - 19) * 768) / 10 : other[i - 26][0] / 10, y = i < 26 ? 182 + row * 98 : other[i - 26][1] / 10;
        int lit = hit((u8)(S_KEY + i), i == 29 ? K_HOLD : K_BUTTON, x - 4, y - 4, x + 72, y + 93, x, 68); u32 c = lit ? WHITE : i < 26 ? INK : GREY;
        if (i < 28) text(x, y + 10, 68, 46, text_of(item(0x806 + i), 0x68), i < 26 ? F42 : F34, c, MID);
        else if (i == 28) { bar(x + 16, y + 42, 36, 3, c); bar(x + 16, y + 32, 3, 10, c); bar(x + 49, y + 32, 3, 10, c); }
        else { delete_sign(x + 12, y + 22, c); }
        bar(x, y + 72, 68, 3, lit ? WHITE : LINE);
    }
}
static void save_act(u8 id, u8 event, int v)
{
    (void)v;
    if (id == B_BACK) notify(0x801, 2);
    else if (id == B_RIGHT) notify(0x802, 2);
    else if (id == S_NAME) {                                      /* Puts the cursor where the finger touched */
        u32 edit = item(0x833); const char *s = text_of(edit, 0x44); int cursor = *(const u16 *)(record(edit) + 0x58), n = 0;
        while (n < 16 && s[n] && 24 + (name_x(s, n) + name_x(s, n + 1)) / 2 < start_x) n++;
        for (; cursor > n; cursor--) FW(void (*)(u32, int), 0x1e6a8)(edit, 16);
        for (; cursor < n; cursor++) FW(void (*)(u32, int), 0x1e6a8)(edit, 18);
    } else if (id >= S_STEP && id < S_STEP + 4) { static const u16 to[] = {0x803, 0x805, 0x824, 0x804}; notify(to[id - S_STEP], 2); }
    else if (id == S_KEY + 29) { if (event != E_TAP) notify(0x823, event == E_DOWN ? 1 : 2); }
    else if (id >= S_KEY && id < S_KEY + 29) notify(0x806 + id - S_KEY, 2);
}

/* ---- Pedal calibration ---- */
static void cross(int x, int y, int s, u32 c) { stroke(x, y, x + s, y + s, s / 7, c); stroke(x + s, y, x, y + s, s / 7, c); }
static void calibrate_draw(void)
{
    static const s16 pedal[2][4][2] = {{{241, 252}, {510, 143}, {519, 165}, {250, 274}}, {{246, 222}, {536, 222}, {536, 246}, {246, 246}}};
    u32 step = B8(0x20005da8), done = step == 2 && !(*(record(item(0x803)) + 0x28) & 2); step = step > 2 ? 0 : step;
    header("EXP CALIBRATE", done ? 0 : step == 2 ? "REPEAT" : "NEXT", 0);
    if (step == 2) {
        if (done) check(364, 160); else cross(368, 156, 64, INK);
        text(0, 290, 800, 58, done ? "Calibration complete" : "Calibration failed", F60, INK, MID); return;
    }
    for (int i = 0; i < 4; i++) stroke(pedal[step][i][0], pedal[step][i][1], pedal[step][(i + 1) & 3][0], pedal[step][(i + 1) & 3][1], 4, INK);
    bar(250, 260, 290, 3, LINE); bar(250, 310, 290, 3, LINE); bar(250, 263, 3, 47, LINE); bar(537, 263, 3, 47, LINE); ring(320, 252, 12, 12, INK); ring(320, 252, 8, 8, 0);
    int x = step ? 518 : 284, y = step ? 152 : 164; stroke(x, y - 46, x, y + 14, 5, INK); stroke(x - 14, y, x, y + 16, 5, INK); stroke(x + 14, y, x, y + 16, 5, INK);
    text(0, 368, 800, 46, step ? "Press the pedal fully down towards toe" : "Lift the pedal fully up towards heel", F32, INK, MID); text(0, 424, 800, 32, step ? "2 / 2" : "1 / 2", F30, GREY, MID);
}
static void calibrate_act(u8 id, u8 event, int v) { (void)event; (void)v; notify(id == B_BACK ? 0x802 : 0x803, 2); }

/* ---- Factory reset ---- */
enum { R_NO = 10, R_YES, R_OK };
static void reset_draw(void)
{
    int step = B8(0x20005d95); text(176, 24, 448, 42, "FACTORY RESET", F32, INK, MID);         /* 1 = erasing, 2 = finished */
    if (step == 1) {
        const u8 *o = record(item(0x807)); int v = *(const int *)(o + 0x34), hi = *(const int *)(o + 0x48); char t[8]; hi = hi < 1 ? 1 : hi; v = v < 0 ? 0 : v > hi ? hi : v;
        text(0, 150, 800, 58, "PLEASE DO NOT SHUT DOWN", F60, INK, MID); if (first(60, 246, 741, 276, (u32)(v * 1000 + hi))) ruler(60, 270, 680, v, hi);
        digits(t, v * 100 / hi); u32 k = 0; while (t[k]) k++;
        t[k] = '%'; t[k + 1] = 0; text(0, 312, 800, 74, t, F80, INK, MID); return;
    }
    if (step == 2) { check(364, 120); text(0, 236, 800, 58, "FACTORY RESET FINISHED", F60, INK, MID); button(R_OK, 20, 340, 760, 110, "OK", F60, 0); return; }
    stroke(400, 101, 435, 162, 4, INK); stroke(435, 162, 365, 162, 4, INK); stroke(365, 162, 400, 101, 4, INK); bar(398, 122, 5, 20, INK); bar(398, 148, 5, 6, INK);
    text(0, 188, 800, 62, "ALL USER DATA WILL BE LOST", F60, INK, MID); text(0, 254, 800, 40, "ARE YOU SURE TO CONTINUE?", F32, GREY, MID);
    button(R_NO, 20, 340, 370, 110, "NO", F60, 0); button(R_YES, 410, 340, 370, 110, "YES", F60, 0);
}
static void reset_act(u8 id, u8 event, int v) { (void)event; (void)v; if (id >= R_NO && id <= R_OK) notify(0x802 + id - R_NO, 2); }

/* ---- Locked ---- */
static void lock_draw(void)
{
    const char *large = text_of(item(0x81a), 0x44), *small = text_of(item(0x819), 0x44); u16 names_first = 0; FW(void (*)(u16 *), 0x140d8)(&names_first);
    ring(328, 47, 11, 4, GREY); bar(314, 48, 28, 26, 0); bar(316, 50, 25, 22, GREY); text(358, 34, 220, 40, "LOCKED", F32, GREY, LEFT);
    if (names_first) text(20, 120, 760, 110, large, F100, INK, MID);
    else { int w = big_width(large, 33); big(large, 400 - w / 2, 84, 33, INK); }
    char t[24]; copy(t, small, 20); text(0, 292, 800, 62, t, F60, GREY, MID);
    int lit = hit(1, K_HOLD, 100, 366, 700, 470, 200, 400); text(100, 382, 600, 50, "HOLD HERE TO UNLOCK", F42, lit ? WHITE : INK, MID); bar(200, 450, 400, lit ? 7 : 3, lit ? WHITE : LINE);
}
static void lock_act(u8 id, u8 event, int v) { (void)v; if (id && event != E_TAP) notify(0x808, event == E_DOWN ? 1 : 2); }

/* ---- Windows over EDIT and the play screen: new place for a block, overload notice and knob volume ---- */
#define PLACE_DIALOG B32(0x20005484)
#define load_string FW(const char *(*)(u32), 0x1bcdc)
extern u32 edit_light_of(u32 b) __asm__("edit_light");
enum { M_PLACE = 10 };
static void place_draw(void)
{
    char t[12]; u32 moving = EDIT(6); copy(t, "MOVE ", 6); copy(t + 5, moving < 9 ? names[moving] : "", 4);
    header(t, 0, 0);
    bar(0, 184, 793, 2, LINE); bar(791, 184, 2, 42, LINE); bar(8, 224, 785, 2, LINE); bar(8, 224, 2, 98, LINE); bar(8, 322, 632, 2, LINE);
    for (u32 b = 0; b < 9; b++) {
        u32 at = PLACE(b); if (at > 8) continue;
        int x = 22 + (int)(at % 5) * 153, y = 92 + (int)(at / 5) * 138, lit = hit((u8)(M_PLACE + at), K_BUTTON, x - 4, y - 4, x + 146, y + 131, x, 143);
        u32 c = edit_light_of(b), feet = TARGETS(b) & 3, ink = ON(b) ? INK : GREY; const char *name = effect_name(b, MODEL(b)), *fs = feet == 1 ? "FS1" : feet == 2 ? "FS2" : "FS1+2";
        bar(x, y, 143, 126, 0);
        if (b == moving || lit) { bar(x - 3, y - 3, 149, 3, WHITE); bar(x - 3, y + 126, 149, 3, WHITE); bar(x - 3, y, 3, 126, WHITE); bar(x + 143, y, 3, 126, WHITE); }
        if (feet) { int w = feet == 3 ? 52 : 34; text(x + 6, y + 2, 131 - w, 30, names[b], F30, lit ? WHITE : ink, MID); text(x + 137 - w, y + 5, w, 24, fs, F20, GREY, RIGHT); }
        else text(x, y + 2, 143, 30, names[b], F30, lit ? WHITE : ink, MID);
        small_icon(b, x + 47, y + 38, lit ? WHITE : c);
        if (ON(b)) bar(x + 38, y + 90, 68, 7, c); else bar(x, y + 92, 143, 2, LINE);
        text(x + 2, y + 99, 139, 26, name, F30, ink, MID);
    }
    text(0, 392, 800, 50, "TOUCH THE NEW PLACE", F42, INK, MID);
}
/* Hotone's button numbers follow the places: 0x803 is the first one */
static void place_act(u8 id, u8 event, int v) { (void)event; (void)v; if (id == B_BACK) notify(0x801, 2); else if (id >= M_PLACE && id < M_PLACE + 9) notify(0x803 + id - M_PLACE, 2); }

/* Overload notice. Not a panel: it can appear over any screen, so it keeps its own finger state */
static u8 notice_down, notice_lit;
static void notice(struct msg *m)
{
    const struct touch *t = m->data;
    if (m->id == PAINT) {
        const char *s = load_string(0xd0); int chinese = s && (u8)s[0] >= 0x80; u32 c = notice_lit ? WHITE : INK; char line[80];
        rect(INK, 0, 0, 619, 279); rect(0, 3, 3, 616, 276);
        copy(line, "Please try to reorganize the effect chain", 60);
        if (chinese) { copy(line, load_string(0xd2), 39); u32 k = 0; while (line[k]) k++; copy(line + k, load_string(0xd3), 39); }
        put(chinese ? s : "CAUTION", 10, 20, 609, 54, chinese ? F34 : F30, GREY, MID); put(chinese ? load_string(0xd1) : "System overload!", 10, 66, 609, 126, chinese ? F34 : F60, INK, MID);
        put(line, 10, 134, 609, 168, chinese ? F34 : F30, GREY, MID); put("OK", 180, 204, 439, 250, F34, c, MID); rect(notice_lit ? WHITE : LINE, 180, 257, 439, 259);
        return;
    }
    if (m->id == TOUCH) {
        int in = t && t->x >= 160 && t->x < 460 && t->y >= 185, lit = 0;
        if (t && t->pressed) { if (!notice_down) notice_down = in ? 2 : 1; lit = notice_down == 2 && in; }
        else {
            int go = t && in && notice_down == 2; notice_down = notice_lit = 0;
            if (go) { struct msg n = {NOTIFY, m->win, dialog_item(m->win, 0x804), (void *)2}; FW(void (*)(struct msg *), 0x429e4)(&n); return; }      /* The window no longer exists */
        }
        if (lit != notice_lit) { notice_lit = (u8)lit; redraw(m->win, 170, 196, 449, 262); }
        return;
    }
    FW(void (*)(struct msg *), 0x32018)(m);
}
void notice_dialog(struct msg *m)
{
    FW(void (*)(struct msg *), 0x429e4)(m); if (m->id != INIT) return;
    notice_down = notice_lit = 0; *(u32 *)(record(m->win) + 0x10) = (u32)notice;
    for (int i = 0x801; i < 0x805; i++) { u32 w = dialog_item(m->win, i); if (w) window_hide(w); }
}
/* Strip shown for a moment when the knob on the pedal turns; the original routine still decides when */
void knob_window(struct msg *m)
{
    if (m->id != PAINT) { FW(void (*)(struct msg *), 0x800af2d8)(m); return; }
    char t[24]; for (u32 i = 0; i < sizeof t; i++) t[i] = 0;
    volume_str(t); rect(0, 0, 0, 799, 143); rect(LINE, 0, 0, 799, 1); rect(LINE, 0, 138, 799, 139);
    put("VOLUME", 20, 34, 170, 64, F30, GREY, LEFT); put("KNOB", 20, 66, 170, 90, F24, DIM, LEFT); put(t, 170, 16, 370, 116, F100, INK, MID);
    ruler(380, 80, 400, (B16(0x800af4bc) * 100 + 127) / 255, 100);
}

/* ---- Where each screen plugs in ---- */
#define T(a) FW(u32 (*)(void), a)
#define P(a) FW(u32 (*)(const u8 *, u32), a)
#define D(a) FW(void (*)(struct msg *), a)
extern u32 exp_tick(void);
static const struct screen list[] = {
    {8, 0x20005ca0, 0x20013334, T(0x16e08), P(0x17cb8), D(0x45a90), global_draw, global_act, global_pass},
    {7, 0x20005b68, 0x20013328, exp_tick, P(0x6da4), D(0x45024), exp_draw, exp_act, 0},
    {5, 0x20005920, 0x20013268, T(0x9978), P(0x9c38), D(0x43f60), drum_draw, drum_act, drum_pass},
    {6, 0x20005b00, 0x200132ac, T(0x1c388), P(0x1cd8c), D(0x4456c), looper_draw, looper_act, 0},
    {4, 0x200057ec, 0x2001320c, T(0x2c244), P(0x2c4dc), D(0x43ad0), tuner_draw, tuner_act, 0},
    {3, 0x2000557c, 0, T(0x2635c), P(0x264fc), D(0x434ac), save_draw, save_act, 0},
    {10, 0x20005dac, 0, T(0xa988), P(0xac3c), D(0x48254), calibrate_draw, calibrate_act, 0},
    {9, 0x20005da4, 0, T(0xd4e4), P(0xd60c), D(0x4618c), reset_draw, reset_act, 0},
    {13, 0x20006138, 0, T(0x1bd30), P(0x1c01c), D(0x48520), lock_draw, lock_act, 0},
    {2, 0x20005484, 0, 0, 0, D(0x48828), place_draw, place_act, 0},                      /* Part of EDIT: must stay last */
};
void global_dialog(struct msg *m) { if (m->id == INIT) { cells_tab = 99; sub = 0; } take_over(&list[0], m); }
void exp_dialog(struct msg *m) { if (m->id == INIT) target = 0; take_over(&list[1], m); }

void drum_dialog(struct msg *m) { if (m->id == INIT) drum_seen = 0; take_over(&list[2], m); }
void looper_dialog(struct msg *m) { take_over(&list[3], m); }
void tuner_dialog(struct msg *m) { take_over(&list[4], m); }
void save_dialog(struct msg *m) { take_over(&list[5], m); }
void calibrate_dialog(struct msg *m) { take_over(&list[6], m); }
void reset_dialog(struct msg *m) { take_over(&list[7], m); }
void lock_dialog(struct msg *m) { take_over(&list[8], m); }
void place_dialog(struct msg *m) { take_over(&list[9], m); }

static const struct screen *current(void)
{
    u32 s = get_state(); for (u32 i = 0; i < sizeof list / sizeof *list - 1; i++) if (list[i].state == s) return &list[i];
    return 0;
}
static int panel_pass(const struct screen *s)              /* 0 = the screen is gone */
{
    static u32 scanned;
    if (now != s || !win || win != B32(s->handle)) return 1;
    if (fresh && !FINGER_DOWN) fresh--;
    panel_events(); if (!win || get_state() != s->state) return 0;
    if (s->pass) s->pass();
    if (scan_soon || NOW - scanned >= 40) { scan_soon = 0; scanned = NOW; scan(); }
    return 1;
}
/* Replaces the periodic routine of all these screens */
u32 panel_tick(void) { const struct screen *s = current(); return s && panel_pass(s) ? s->tick() : 0; }
/* And of EDIT, whose routine from V4 goes on as it was */
extern u32 edit_tick(void);
u32 edit_tick5(void) { return EDIT(2) == 2 && !panel_pass(&list[9]) ? 0 : edit_tick(); }
/* And the one that receives the touch: emWin gets it, Hotone's own finger reading does not (its knobs are no longer where it thinks) */
u32 panel_touch(const u8 *m, u32 flag)
{
    const struct screen *s = current(); if (!s) return 0;
    u32 r = s->touch(m, flag); if (s->pid && m[7] >> 4 == 2) { B32(s->pid) = 0; B32(s->pid + 4) = 0; B8(s->pid + 8) = 0; }
    return r;
}
