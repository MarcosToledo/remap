/* Remap Machine: telas com cara de console. Entra no lugar dos desenhos da v0.9.6.
   Os enderecos com nome de peca (P_...) e de letra (F_...) vem de pecas.h, gerado por montar.py. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef short s16;
#include "pecas.h"

#define FW(t, a) ((t)((a) | 1u))
#define gui_color     FW(void (*)(u32), 0x115e2)
#define gui_font      FW(void (*)(u32), 0x1161c)
#define gui_text_mode FW(void (*)(int), 0x11878)
#define gui_text_in   FW(void (*)(const char *, const s16 *, int), 0xfa0c)
#define text_width    FW(int (*)(const char *), 0x1092c)
#define fill_rect     FW(void (*)(int, int, int, int), 0x10104)
#define draw_bitmap   FW(void (*)(u32, int, int), 0xfb84)
#define preset_number FW(u32 (*)(void), 0x13990)

/* rotinas da v0.9.6 */
#define snapshot      FW(void (*)(u32), 0x800add6a)
#define preset_pos    FW(int (*)(int *), 0x800b03a0)
#define int_to_str    FW(int (*)(u32, char *), 0x800a4f76)
#define preset_label  FW(void (*)(u32, char *), 0x800a5b3c)
#define volume_str    FW(void (*)(char *), 0x800aef72)
#define fs2_mode      FW(int (*)(void), 0x800a264c)            /* 2 = liga efeitos, 0 = TAP TEMPO, resto = CTRL */
#define fs_lamp       FW(int (*)(int), 0x800aecae)
#define fs_preset     FW(const char *(*)(int, int *), 0x800b08b4)
#define effect_name   FW(const char *(*)(u32, u32), 0x800ad768)

#define B8(a)  (*(volatile u8 *)(a))
#define B16(a) (*(volatile u16 *)(a))
#define B32(a) (*(volatile u32 *)(a))
#define LOCKED    B8(0x800aed81)
#define BPM_FLASH B8(0x800aed82)
#define UNSAVED   B8(0x800aed83)
#define FINGER    B8(0x800aed84)
#define ZONE      B8(0x800aed85)
#define TAP_MS    B16(0x20008bf2)
#define FS_LAYER(s) B32(0x2000a0bcu + 4 * (s))
#define NAME      0x200089e0u
#define POS(n)    B16(0x200089f6u + 2 * (n))
#define MODEL(n)  B16(0x20008a0eu + 2 * (n))
#define TARGETS(n) B16(0x20008bdau + 2 * (n))
#define ON(n)     B8(0x20008b8eu + (n))
#define HELD(s)   B8(0x800aed58u + (s))                        /* footswitch fisico usado ha pouco */
#define HELD_AT(s) B32(0x800aed50u + 4 * (s))
#define NOW       B32(0x20008ca4)

enum { Z_MENU = 1, Z_PREV, Z_NEXT, Z_FS1, Z_FS2, Z_NAME = 7, Z_BPM = 10, Z_CLOSE = 12, Z_PRESETS = 14, Z_CHOOSE, Z_BLOCK, Z_RULER = 25 };

#define BGR(c) (((c) & 0xff) << 16 | ((c) & 0xff00) | (c) >> 16)
#define INK   0x4A4438
#define PANEL 0xDED7C5
#define CREAM 0xF6EDD6
#define DIM   0xA8A08B
#define ONLUZ 0x1E1A12
#define GLASS 0x12110E

/* letras: endereco, linha de base, altura das maiusculas. T86 so tem maiusculas, numeros e sinais. */
struct face { u32 font; u8 base, cap; };
enum { T86, T62, T50, T38, T32, T25, T21, T18, T22 };          /* T22 e o peso medio, para rotulos */
static const struct face faces[] = {{F_86, F_86_BASE, 60}, {F_62, F_62_BASE, 43}, {F_50, F_50_BASE, 35}, {F_38, F_38_BASE, 27}, {F_32, F_32_BASE, 22}, {F_25, F_25_BASE, 18}, {F_21, F_21_BASE, 15}, {F_18, F_18_BASE, 13}, {F_22, F_22_BASE, 15}};
/* estados de uma peca: neutra, desligada, ligada, ligada por um footswitch (a unica com luz) */
enum { K, OFFK, ONK, LUZ };
static const u32 cap_art[4][2] = {{P_K0, P_K1}, {P_OFF0, P_OFF1}, {P_ON0, P_ON1}, {P_LUZ0, P_LUZ1}};
static const u32 chosen_art[3][2] = {{P_ESC_OFF0, P_ESC_OFF1}, {P_ESC_ON0, P_ESC_ON1}, {P_ESC_LUZ0, P_ESC_LUZ1}};
static const u32 text_ink[4] = {INK, INK, CREAM, ONLUZ};
static const u32 fs_art[2][2][2] = {{{P_FS00, P_FS00}, {P_FS01, P_FS01}}, {{P_FS100, P_FS101}, {P_FS110, P_FS111}}};
static const u32 grip[2] = {P_PUNHO0, P_PUNHO1}, grip_wide[2] = {P_PUNHOV0, P_PUNHOV1}, edit_art[2] = {P_EDIT0, P_EDIT1}, hold_art[2] = {P_BARRA0, P_BARRA1};
#define SINK 5                                                  /* quanto uma tecla afunda */

/* Desenha uma peca de uma vez. A rotina original grava cada trecho e o copia para a tela um por um; esta
   decodifica a peca inteira na copia de trabalho da tela (girada: x anda de linha em linha, 480 pontos cada)
   e pede uma copia so. O emWin chama uma vez por area visivel, ja com o recorte pronto. Se algo no caminho
   ate a tela nao for o esperado, usa a rotina original. */
#define GC B32(0x200083e8)
static void blit(int x0, int y0, int w, int h, const u8 *d, const void *pal, int mx, int my, int extra, int tall) {
    typedef void (*stock_t)(int, int, int, int, const u8 *, const void *, int, int);
    u32 lcd = B32(GC + 0x58), work = lcd ? B32(lcd + 4) : 0, ctx = work ? B32(work + 8) : 0;
    int natural = w - extra, mid = natural / 2, direct = ctx && B32(work) == lcd && B32(work + 12) == 0x804271e8 && B32(lcd + 12) == 0x8042367c && B32(ctx + 12) == 960 && B32(ctx + 28) == 480 && mx == 1 && my == 1;
    if (!direct && !extra && tall == h) { FW(stock_t, 0x389d8)(x0, y0, w, h, d, pal, mx, my); return; }
    const volatile s16 *clip = (const volatile s16 *)(GC + 8);
    int l = clip[0] > 0 ? clip[0] : 0, t = clip[1] > 0 ? clip[1] : 0, r = clip[2] < 799 ? clip[2] : 799, b = clip[3] < 479 ? clip[3] : 479;
    u16 *base = direct ? (u16 *)B32(ctx + 4) : 0;
    if (x0 > clip[2] || y0 > clip[3] || x0 + w <= clip[0] || y0 + h <= clip[1]) return;
    const u8 *line0 = d; int at = 0;                                          /* linha da figura em que d esta */
    for (int y = y0; y < y0 + h; y++) {
        u8 row[330]; int n = 0, i = y - y0, want = i;
        if (tall != h && i >= 30) want = i >= h - 36 ? i - h + tall : 30 + (i - 30) * (tall - 66) / (h - 66);     /* so o miolo muda de altura */
        if (want < at) { d = line0; at--; }                                   /* repete a linha anterior */
        for (; at < want; at++) for (int c0 = 0; c0 < natural; d += 3) c0 += d[0];
        line0 = d; at++;
        for (int c0 = 0, x = x0; c0 < natural; d += 3) {
            int len = d[0]; if (c0 <= mid && c0 + d[0] > mid) len += extra;       /* o trecho do meio estica */
            int a = x, z = x + len - 1; c0 += d[0]; x += len;
            if (!direct) { for (; len > 0 && n < 327; len -= 255) { row[n++] = (u8)(len > 255 ? 255 : len); row[n++] = d[1]; row[n++] = d[2]; } continue; }
            if (y < t || y > b) continue;
            if (a < l) a = l;
            if (z > r) z = r;
            u32 c = d[1] | (u32)d[2] << 8; c = (c & 31) << 11 | (c & 0x7e0) | c >> 11;
            for (u16 *p = base + 480 * a + 479 - y; a <= z; a++, p += 480) *p = (u16)c;
        }
        if (!direct) FW(stock_t, 0x389d8)(x0, y, w, 1, row, pal, 1, 1);
    }
    if (!direct) return;
    if (x0 > l) l = x0;
    if (y0 > t) t = y0;
    if (x0 + w - 1 < r) r = x0 + w - 1;
    if (y0 + h - 1 < b) b = y0 + h - 1;
    if (l > r || t > b) return;
    FW(void (*)(u32, int, int, int, int, int, int, const void *, int, const void *), B32(B32(lcd + 12) + 4))(lcd, 479 - b, l, b - t + 1, r - l + 1, 16, 960, base + 480 * l + 479 - b, 0, 0);
}
void machine_draw(int x0, int y0, int w, int h, const u8 *d, const void *pal, int mx, int my) { blit(x0, y0, w, h, d, pal, mx, my, 0, h); }
/* os 4 primeiros bytes dizem a largura e a altura desenhadas; a diferenca vai para o meio */
void machine_draw_wide(int x0, int y0, int w, int h, const u8 *d, const void *pal, int mx, int my) { blit(x0, y0, w, h, d + 4, pal, mx, my, w - (d[0] | d[1] << 8), d[2] | d[3] << 8); }

/* desenha uma peca larga com a largura w e a altura h (contando a sombra); h = 0 e a altura dela */
static void sized(u32 bitmap, int x, int y, int w, int h) {
    u32 b[5]; for (int i = 0; i < 5; i++) b[i] = B32(bitmap + 4 * (u32)i);
    b[0] = (b[0] & 0xffff0000u) | (u32)w; b[1] = (b[1] & 0xffff0000u) | (u32)(2 * w);
    if (h) b[0] = (b[0] & 0xffffu) | (u32)h << 16;
    FW(void (*)(const u32 *, int, int), 0xfb84)(b, x, y);
}
/* tecla: x, y, w, h sao os da face; a peca traz a altura e a sombra */
static void cap(int kind, int x, int y, int w, int h, int dn) { sized(cap_art[kind][dn], x - 5, y - 1, w + 10, h + 15); }
static void chosen_cap(int kind, int x, int y, int w, int h, int dn) { sized(chosen_art[kind - 1][dn], x - 7, y - 7, w + 14, h + 18); }
static void glass(int x, int y, int w, int h) { sized(P_VIDRO, x - 5, y - 5, w + 10, h + 15); }

static int width(const char *s, int f) { gui_font(faces[f].font); return text_width(s); }

/* numa janela menor que a tela, o desenho usa coordenadas da tela (origem zerada); so o texto precisa da origem de volta */
static s16 origin[2] = {-1, -1};
#define ORIGIN_X B32(GC + 0x4c)
#define ORIGIN_Y B32(GC + 0x50)
static void whole_screen(int on) {
    if (on) { origin[0] = (s16)ORIGIN_X; origin[1] = (s16)ORIGIN_Y; ORIGIN_X = ORIGIN_Y = 0; }
    else { ORIGIN_X = (u32)origin[0]; ORIGIN_Y = (u32)origin[1]; origin[0] = -1; }
}

/* escreve com a linha de base em y; devolve onde o texto termina */
static int put_font(const char *s, int x, int y, u32 font, int base, u32 color) {
    gui_font(font); int w = text_width(s); s16 r[4] = {(s16)x, (s16)(y - base), (s16)(x + w + 8), (s16)(y - base + 120)};
    int inside = origin[0] >= 0, ox = origin[0], oy = origin[1];
    if (inside) { whole_screen(0); r[0] = (s16)(r[0] - ox); r[2] = (s16)(r[2] - ox); r[1] = (s16)(r[1] - oy); r[3] = (s16)(r[3] - oy); }
    gui_color(BGR(color)); gui_text_mode(2); gui_text_in(s, r, 0); if (inside) whole_screen(1);
    return x + w;
}
/* nas proximas, cy e a altura do meio das maiusculas */
static int put(const char *s, int x, int cy, int f, u32 color) { return put_font(s, x, cy + faces[f].cap / 2, faces[f].font, faces[f].base, color); }
static void mid(const char *s, int cx, int cy, int f, u32 color) { put(s, cx - width(s, f) / 2, cy, f, color); }
/* desenhos, no meio de (cx, cy): blocos 'A' a 'I'; o resto esta em pecas.py */
static void icon(int c, int cx, int cy, u32 color) { char g[2] = {(char)c, 0}; gui_font(F_ICONE); put_font(g, cx - text_width(g) / 2, cy, F_ICONE, F_ICONE_BASE, color); }
static void small_icon(int c, int cx, int cy, u32 color) { char g[2] = {(char)c, 0}; put_font(g, cx - 21, cy, F_ICONE42, F_ICONE42_BASE, color); }
enum { LEFT24 = 'K', RIGHT24, LEFT36, RIGHT36, UP36, DOWN36, LEFT50, RIGHT50, TRI_UP, TRI_DOWN, POWER = 'J' };

static void ink(u32 c) { gui_color(BGR(c)); }
#define fill_round FW(void (*)(int, int, int, int, int), 0x1015c)
/* ranhuras: "pegue aqui e mova" */
static void ribs(int x, int y, int n, int h, int kind) {
    static const u32 dark[4] = {0x7C745F, 0x857C66, 0xA79F8B, 0x7A5513}, light[4] = {0xFBF7EC, 0xFFFDF6, 0x201D16, 0xFFE3A8};
    ink(dark[kind]); for (int i = 0; i < n; i++) fill_rect(x + 6 * i, y, x + 1 + 6 * i, y + h - 1);
    ink(light[kind]); for (int i = 0; i < n; i++) fill_rect(x + 2 + 6 * i, y, x + 2 + 6 * i, y + h - 1);
}

/* copia sem os espacos do fim */
static int copy(char *to, const volatile char *from, int max) {
    int n = 0; for (int i = 0; i < max && from[i]; i++) { to[i] = from[i]; if (from[i] != ' ') n = i + 1; }
    to[n] = 0; return n;
}
/* maior letra, de first a last, em que o texto cabe; se nem a menor servir, corta com reticencias */
static int fit(char *s, int first, int last, int room) {
    int n = 0; while (s[n]) n++;
    if (!first) for (int i = 0; i < n; i++) if (s[i] > '_') first = 1;
    for (int i = first; i < last; i++) if (width(s, i) <= room) return i;
    while (n > 4 && width(s, last) > room) { s[--n] = 0; s[n - 1] = s[n - 2] = '.'; }
    return last;
}

/* tecla de 54 px com o texto no meio; seta de um dos lados */
static void key(const char *s, int x, int y, int w, int dn, int arrow) {
    int t = width(s, T25), all = t + (arrow ? 25 : 0), at = x + (w - all) / 2, cy = y + 27 + SINK * dn;
    cap(K, x, y, w, 54, dn);
    if (arrow == LEFT24) { icon(arrow, at + 7, cy, INK); at += 25; } else if (arrow) icon(arrow, at + t + 17, cy, INK);
    put(s, at, cy, T25, INK);
}
static void plain_key(int c, int x, int y, int w, int h, int dn) { cap(K, x, y, w, h, dn); icon(c, x + w / 2, y + h / 2 + SINK * dn, INK); }

static void header(int down) {
    char t[24], *p; int count = 0, pos = preset_pos(&count);
    if (pos) { int_to_str((u32)pos, t); int x = put(t, 26, 43, T38, INK); t[0] = '/'; t[1] = ' '; int_to_str((u32)count, t + 2); put(t, x + 8, 44, T25, INK); }
    else { preset_label(preset_number(), t); put(t, 26, 43, T38, INK); }
    put("VOL", 150, 43, T22, INK);
    p = t; volume_str(p); int v = 0; for (; *p >= '0' && *p <= '9'; p++) v = v * 10 + *p - '0'; *p = 0;
    put(t, 199, 42, T32, INK); ink(INK);
    for (int i = 0; i < 26; i++) { int x = 266 + 7 * i; if (4 * i <= v) fill_rect(x, 27, x + 2, 55); else fill_rect(x + 1, 39, x + 1, 55); }
    if (LOCKED) key("LOCKED", 650, 14, 126, down == Z_MENU, 0);
    else { key("PRESETS", 468, 14, 172, down == Z_PRESETS, RIGHT24); key("MENU", 650, 14, 126, down == Z_MENU, RIGHT24); }
}

static const char block_names[9][4] = {"FX1", "FX2", "AMP", "NR", "CAB", "EQ", "FX3", "DLY", "RVB"};
static void sign(int cx, int cy, int plus) { ink(INK); fill_rect(cx - 6, cy - 1, cx + 6, cy + 1); if (plus) fill_rect(cx - 1, cy - 6, cx + 1, cy + 6); }
/* regua com a face em (x, y), w de largura e 218 de altura: nome e valor no vidro, escala, trilho e punho a p do comeco (de 0 a w - 64; -1 = sem punho) */
static void scale_box(int x, int y, int w, char *name, char *t, const char *unit, int p, int touched) {
    int cx = x + w / 2; sized(P_REGUA, x - 5, y - 1, w + 10, 0); ink(INK);
    for (int k = 0; k <= 10; k++) { int at = x + 31 + (w - 64) * k / 10; fill_rect(at, y + (k % 5 ? 123 : 115), at + 1, y + 132); }
    mid(name, cx, y + 30, width(name, T22) > w - 32 ? fit(name, T18, T18, w - 32) : T22, DIM);
    if (p >= 0) { ink(CREAM); fill_round(x + 20, y + 160, x + 32 + p, y + 167, 3); draw_bitmap(grip[touched], x + 5 + p, y + 138); }
    sign(x + 26, y + 202, 0); sign(x + w - 27, y + 202, 1);
    int extra = *unit ? width(unit, T22) + 7 : 0, f = fit(t, T50, T21, w - 30 - extra), wide = width(t, f);
    put(t, cx - (wide + extra) / 2, y + 69, f, CREAM); if (extra) put(unit, cx - (wide + extra) / 2 + wide + 7, y + 69 + (faces[f].cap - 15) / 2, T22, DIM);
}

/* ---- tela de tocar: tres controles rapidos ---- */
#define PLAY_WIN  B32(0x800a4a84)
#define PLAY_MODE B8(0x800aed80)                               /* 0 = tocar, 1 = menu, 2 = presets */
#define PRESSED_AT B32(0x800aed88)
#define GO_TO     B8(0x800aed8c)                               /* tela a abrir na proxima volta */
#define STATE     B8(0x20008c38)
#define invalidate FW(void (*)(u32), 0x3298c)
#define invalidate_rect FW(void (*)(u32, const s16 *), 0x3290c)
#define object_of FW(u32 (*)(u32), 0xefcc)
#define item_of   FW(u32 (*)(u32, u32), 0x322c0)
#define param_count FW(u32 (*)(u32, u32), 0x164f0)
#define param_text FW(void (*)(u32, u32, char *), 0x800ad9a6)  /* nome em +0, valor em +16, unidade em +28 */
#define param_min FW(u32 (*)(u32, u32, u32), 0x141d0)
#define param_max FW(u32 (*)(u32, u32, u32), 0x14300)
#define param_get FW(void (*)(u32, u32, u32, u16 *), 0x14110)
#define param_set FW(void (*)(u32, u32, u32, u32), 0x2871c)
#define quick_get FW(void (*)(u32, u16 *, u16 *, u16 *), 0x13ed4)       /* Quick Access Para do preset: bloco, modelo, parametro */
#define LEVEL     B16(0x200089f4)                              /* 0 a 255, guardado no preset */
#define set_level FW(void (*)(u32), 0x28984)
#define set_tempo FW(void (*)(u32), 0x28ab8)                   /* ms entre batidas */
struct msg { u32 id, win, from, data; };
static int level_now(void) { return (LEVEL * 100 + 127) / 255; }
static int bpm_now(void) { int ms = TAP_MS, b = ms ? (60000 + ms / 2) / ms : 120; return b < 40 ? 40 : b > 250 ? 250 : b; }

/* col = regua sob o dedo, a partir de 1; want = valor pedido, aplicado na proxima volta */
struct { u8 open, shown, on_edit, choosing, col, moved, step, zone; s16 x0; int want; u32 preset, seen[3]; } quick;
struct control { u32 mod, model, par; int lo, hi, now; };       /* mod: 0 a 8 bloco, 12 volume do preset, 13 tempo, 255 nenhum */

static void read_control(u32 i, struct control *c) {
    u16 mod, model, par, v = 0; quick_get(i, &mod, &model, &par); c->mod = 255; c->model = c->par = 0; c->lo = c->hi = c->now = 0;
    if (mod < 9) {
        u32 m = MODEL(mod), count = param_count(mod, m); if (!count) return;
        if (model != m || par >= count) par = 0;               /* o modelo mudou: a v0.9.6 volta ao primeiro parametro */
        c->mod = mod; c->model = m; c->par = par; c->lo = (int)param_min(mod, m, par); c->hi = (int)param_max(mod, m, par); param_get(mod, m, par, &v); c->now = v;
    } else if (mod == 12) { c->mod = mod; c->hi = 100; c->now = level_now(); }
    else if (mod == 13) { c->mod = mod; c->lo = 40; c->hi = 250; c->now = bpm_now(); }
}
static void write_control(const struct control *c, int v) {
    if (v < c->lo) v = c->lo;
    if (v > c->hi) v = c->hi;
    if (v == c->now || c->mod == 255) return;
    if (c->mod < 9) param_set(c->mod, c->model, c->par, (u32)v);
    else if (c->mod == 12) set_level(((u32)v * 255 + 50) / 100);
    else set_tempo((60000 + (u32)v / 2) / (u32)v);
}
static void quick_box(u32 i) {
    struct control c; char p[64], name[24], *t = p + 16, *unit = p + 28; for (int k = 0; k < 64; k++) p[k] = 0; read_control(i, &c); int at = -1;
    if (c.hi > c.lo) { at = (c.now < c.lo ? 0 : c.now > c.hi ? c.hi - c.lo : c.now - c.lo) * 180 / (c.hi - c.lo); }
    if (c.mod < 9) { param_text(c.mod, c.par, p); p[15] = p[27] = p[63] = 0; int n = copy(name, block_names[c.mod], 4); name[n++] = ' '; copy(name + n, p, 16); }
    else if (c.mod == 12) { copy(name, "PRESET LEVEL", 12); int_to_str((u32)c.now, t); }
    else if (c.mod == 13) { copy(name, "TEMPO", 5); int_to_str((u32)c.now, t); copy(unit, "BPM", 3); }
    else { copy(name, "NOT SET", 7); copy(t, "--", 2); }
    scale_box(24 + 254 * (int)i, 241, 244, name, t, unit, at, quick.col == i + 1);
}

/* onde esta o dedo na tela de tocar */
static u32 play_zone(int x, int y) {
    if (y < 86) return x > 644 ? Z_MENU : x >= 462 ? Z_PRESETS : 0;
    if (y < 226) {
        if (x >= 672) return Z_NEXT;
        if (x < 122) return Z_PREV;
        if (x < 280 && y < 136) return Z_BPM;
        if (!quick.open) return Z_NAME;
        return y < 146 && x >= 392 ? x < 539 ? Z_CHOOSE : Z_CLOSE : 0;
    }
    if (quick.open) { int i = (x - 19) / 254; return y < 236 || x < 19 || i > 2 ? 0 : Z_RULER + (u32)i; }
    if (y < 330) return x < 15 || x >= 784 ? 0 : Z_BLOCK + (u32)(x - 15) * 2 / 171;
    return y < 340 ? 0 : x < 400 ? Z_FS1 : Z_FS2;
}
static void aim(int x) {                                       /* valor sob o dedo */
    struct control c; u32 i = quick.col - 1u; read_control(i, &c); int p = x - (24 + 254 * (int)i + 32);
    p = p < 0 ? 0 : p > 180 ? 180 : p; quick.want = c.lo + (p * (c.hi - c.lo) + 90) / 180;
}
void machine_touch(const volatile int *t) {
    if (!t || PLAY_MODE || LOCKED) { quick.col = 0; FW(void (*)(const volatile int *), 0x800ae928)(t); return; }
    int x = t[0], y = t[1]; u32 z = play_zone(x, y);
    if (!(t[2] & 0xff)) {
        if (!FINGER) return;
        if (quick.col) {                                       /* toque sem arrastar: um passo para menos ou para mais */
            struct control c; u32 i = quick.col - 1u; read_control(i, &c); if (!quick.moved) quick.want = c.now + (x < 24 + 254 * (int)i + 122 ? -1 : 1);
            if (quick.want >= 0) write_control(&c, quick.want);
            quick.col = 0;
        } else if (z && z == ZONE && z != Z_BPM) {
            if (z == Z_CLOSE) quick.open = 0;
            else if (z == Z_CHOOSE) { quick.choosing = 1; GO_TO = 7; }
            else FW(void (*)(u32), 0x800aeab0)(z);
        }
        FINGER = 0; return;
    }
    if (!FINGER) {
        FINGER = 1; ZONE = (u8)z; PRESSED_AT = NOW; FW(void (*)(void), 0x800af0f0)();
        quick.on_edit = x >= 540 && y < 146; quick.want = -1; quick.moved = 0; quick.x0 = (s16)x;
        if (z == Z_BPM) FW(void (*)(void), 0x1f04c)();         /* a mesma rotina do TAP TEMPO do menu */
        if (z >= Z_RULER) { quick.col = (u8)(z - Z_RULER + 1); quick.preset = preset_number(); }
        return;
    }
    if (quick.col) { int d = x - quick.x0; if (d > 6 || d < -6) quick.moved = 1; if (quick.moved) aim(x); return; }
    if (z != ZONE) ZONE = 0;
}

static int hold_fill(void) { int ms = FINGER && ZONE == Z_NAME && !quick.on_edit ? (int)(NOW - PRESSED_AT) - 120 : 0; return ms <= 0 ? 0 : ms >= 380 ? 56 : ms * 14 / 380 * 4; }
static void renew_zone(u32 win, u32 z) {
    static const s16 lower[3][4] = {{0, 230, 799, 341}, {0, 325, 399, 479}, {400, 325, 799, 479}}, keys[4] = {130, 84, 670, 146};
    if (z >= Z_BLOCK && z < Z_RULER) invalidate_rect(win, lower[0]); else if (z == Z_FS1 || z == Z_FS2) invalidate_rect(win, lower[z - Z_FS1 + 1]); else if (z == Z_CLOSE || z == Z_CHOOSE || z == Z_BPM) invalidate_rect(win, keys);
}
/* a cada volta do programa na tela de tocar */
void machine_play_tick(void) {
    u32 win = PLAY_WIN; static const s16 bar[4] = {368, 200, 432, 214};
    if (PLAY_MODE || LOCKED) { quick.open = quick.col = 0; }
    if (STATE == 1 && win && !PLAY_MODE) {
        if (FINGER && ZONE == Z_NAME && !quick.on_edit && !LOCKED && NOW - PRESSED_AT >= 500) { quick.open = 1; ZONE = 0; }
        if (quick.col && (!FINGER || preset_number() != quick.preset)) { quick.col = 0; if (FINGER) ZONE = 0; }
        if (quick.open != quick.shown) invalidate(win);
        int step = hold_fill(); if (step != quick.step) { quick.step = (u8)step; invalidate_rect(win, bar); }
        u32 z = FINGER ? ZONE : 0; if (z != quick.zone) { renew_zone(win, quick.zone); renew_zone(win, z); quick.zone = (u8)z; }
        if (quick.open) for (u32 i = 0; i < 3; i++) {
            struct control c; read_control(i, &c);
            if (quick.col == i + 1 && quick.want >= 0) { write_control(&c, quick.want); quick.want = -1; read_control(i, &c); }
            u32 h = (((c.mod * 131 + c.model) * 131 + c.par) * 131 + (u32)c.now) * 2 + (quick.col == i + 1);
            if (h != quick.seen[i]) { s16 r[4] = {(s16)(16 + 254 * (int)i), 236, (s16)(272 + 254 * (int)i), 479}; quick.seen[i] = h; invalidate_rect(win, r); }
        }
    }
    quick.shown = quick.open;
    FW(void (*)(void), 0x800aec1e)();
    if (quick.choosing && STATE == 7) {                        /* CTRL/EXP abre ja em Quick Access Para */
        u32 dlg = B32(0x20005b68), list = item_of(dlg, 0x830); struct msg m = {0x26, dlg, list, 2};
        if (list) { B16(object_of(list) + 0x90) = 1; invalidate(list); FW(void (*)(const struct msg *), 0x45024)(&m); }
    }
    if (STATE != 1 || !GO_TO) quick.choosing = 0;
}

/* o nome grande e a barra do "segure"; sozinhos, para encher a barra sem redesenhar a janela */
static void name_and_bar(void) {
    char t[24]; copy(t, (const volatile char *)NAME, 18); mid(t, 400, LOCKED ? 171 : 163, fit(t, T86, T25, 512), CREAM); if (LOCKED) return;
    int k = hold_fill(); ink(DIM); fill_round(370, 202, 429, 210, 4); ink(GLASS); fill_round(372, 204, 427, 208, 2); if (k) { ink(CREAM); fill_round(372, 204, 371 + k, 208, 2); }
}
static void name_window(int down) {
    char t[24]; u32 ms = TAP_MS; int x = 156;
    if (!LOCKED) { plain_key(LEFT50, 24, 84, 92, 130, down == Z_PREV); plain_key(RIGHT50, 684, 84, 92, 130, down == Z_NEXT); }
    glass(132, 84, 536, 134);
    if (ms) { int_to_str((60000 + ms / 2) / ms, t); x = put(t, x, 112, T25, CREAM); x = put("BPM", x + 7, 112, T22, BPM_FLASH || down == Z_BPM ? CREAM : DIM) + 22; }
    if (UNSAVED) put("UNSAVED", x, 112, T22, DIM);
    if (quick.open) {
        int a = down == Z_CHOOSE, b = down == Z_CLOSE; sized(edit_art[a], 395, 93, 144, 0); sized(edit_art[b], 540, 93, 120, 0);
        x = 467 - (width("CHOOSE", T22) + 20) / 2; x = put("CHOOSE", x, 114 + 3 * a, T22, CREAM); icon(RIGHT24, x + 13, 114 + 3 * a, CREAM); mid("CLOSE", 600, 114 + 3 * b, T22, CREAM);
        copy(t, (const volatile char *)NAME, 18); mid(t, 400, 178, fit(t, T62, T25, 512), CREAM); return;
    }
    if (!LOCKED) {                                             /* segure o nome: tres controles rapidos */
        int dn = down == Z_NAME, c = 3 * dn; sized(edit_art[dn], 547, 93, 112, 0); put("EDIT", 566, 114 + c, T25, CREAM); icon(RIGHT24, 566 + width("EDIT", T25) + 16, 114 + c, CREAM);
    }
    name_and_bar();
}

/* fileira unica de blocos: tela de tocar e ajuste */
#define CHAIN_X(at) (24 + (at) * 171 / 2)
static void rail(int y) { ink(INK); fill_rect(6, y, 22, y + 3); for (int at = 0; at < 8; at++) fill_rect(CHAIN_X(at) + 69, y, CHAIN_X(at + 1) - 2, y + 3); fill_rect(777, y, 793, y + 3); }

static void chain(int down) {
    int who[2] = {FS_LAYER(0) != 0, FS_LAYER(1) != 0 && fs2_mode() == 2};
    for (u32 n = 0; n < 9; n++) {
        u32 at = POS(n), b = TARGETS(n); if (at > 8) continue;
        int x = CHAIN_X((int)at), on = ON(n) != 0, dn = down == (int)(Z_BLOCK + at), kind = !on ? OFFK : (who[0] && (b & 1)) || (who[1] && (b & 2)) ? LUZ : ONK;
        cap(kind, x, 238, 68, 74, dn); small_icon('A' + (int)n, x + 34, 263 + SINK * dn, text_ink[kind]); mid(block_names[n], x + 34, 297 + SINK * dn, T21, text_ink[kind]);
    }
    rail(273);
}
/* fios dos blocos ate o footswitch que os liga; so onde o footswitch liga efeitos */
static void links(void) {
    for (int s = 0; s < 2; s++) {
        int foot = s ? 716 : 88, y = s ? 330 : 325, a = foot, z = foot, any = 0; if (!FS_LAYER(s) || (s && fs2_mode() != 2)) continue;
        ink(INK);
        for (u32 n = 0; n < 9; n++) if (TARGETS(n) >> s & 1 && POS(n) < 9) { int x = CHAIN_X((int)POS(n)) + 34 + (TARGETS(n) == 3 ? 8 * s - 4 : 0); any = 1; if (x < a) a = x; if (x > z) z = x; fill_rect(x - 1, 319, x + 1, y); }
        if (any) { fill_rect(a - 1, y, z + 1, y + 2); fill_rect(foot - 1, y, foot + 1, 339); }
    }
}

/* texto do footswitch que liga efeitos: o primeiro bloco e quantos mais */
static int group_text(int s, char *t) {
    u32 first = 9, many = 0;
    for (u32 n = 0; n < 9; n++) if (TARGETS(n) >> s & 1) { many++; if (first > 8 || POS(n) < POS(first)) first = n; }
    if (!many) return copy(t, "EMPTY", 6);
    int n = copy(t, effect_name(first, MODEL(first)), 15);
    if (many > 1) { t[n++] = ' '; t[n++] = '+'; t[n++] = (char)('0' + many - 1); t[n] = 0; }
    return n;
}

static void footswitch(int s, int down) {
    char t[28]; int dn = down == Z_FS1 + s, effects = FS_LAYER(s) && (!s || fs2_mode() == 2), side = s ? 756 : 48, c = SINK * dn, p = 0;
    /* no modo preset, a v0.9.6 acende a lampada tambem com o dedo na tela; aqui o dedo tem sinal proprio */
    int on = fs_lamp(s) && (effects || !(dn && !(HELD(s) && NOW - HELD_AT(s) < 1500))); u32 color = on ? ONLUZ : CREAM;
    draw_bitmap(fs_art[on][dn][s], s ? 400 : 16, 332);
    if (effects) group_text(s, t); else if (!FS_LAYER(s)) copy(t, fs_preset(s, &p), 18); else copy(t, fs2_mode() ? "CTRL" : "TAP TEMPO", 18);
    int f = fit(t, T50, T21, 324); put(t, s ? side - width(t, f) : side, 398 + c, f, color);
    const char *l = effects ? on ? "ON" : "OFF" : FS_LAYER(s) ? "" : "PRESET"; int w = width(l, T25);
    put(l, s ? side - w : side, 447 + c, T25, color); if (!FS_LAYER(s)) icon(s ? TRI_UP : TRI_DOWN, s ? side - w - 20 : side + w + 20, 447 + c, color);
}

void machine_home(void) {
    int down = FINGER ? ZONE : 0;
    if (!B32(0x800aed64)) snapshot(0x800aed64);
    const volatile s16 *dirty = (const volatile s16 *)(object_of(PLAY_WIN) + 8); int y0 = dirty[1], y1 = dirty[3], x0 = dirty[0], x1 = dirty[2];
    if (y0 >= 200 && y1 <= 214 && x0 >= 160 && x1 < 640 && !quick.open) { ink(GLASS); fill_rect(0, 0, 799, 479); name_and_bar(); return; }
    ink(PANEL); fill_rect(0, 0, 799, 479);
    if (y0 < 84) header(down);
    if (y0 < 230 && y1 >= 78) name_window(down);
    if (y1 < 230) return;
    if (quick.open) { for (int i = 0; i < 3; i++) if (x0 < 274 + 254 * i && x1 >= 18 + 254 * i) quick_box((u32)i); return; }
    chain(down); footswitch(0, down); footswitch(1, down); links();
}

/* ---- menu e presets ---- */
#define COUNT    B32(0x800b0c40)
#define SLOT(i)  B8(0x800b0c44u + (i))
#define PAGE     B8(0x800b0ca7)
#define MOVING   B8(0x800b0ca8)                                /* preset levantado, a partir de 1 */
#define LISTED   0x800b0ed5u                                   /* nomes, 19 bytes cada */
enum { Z_BACK = 6, Z_MENU_KEYS = 8, Z_SIDE = 0x21, Z_TILES = 0x22 };

static void back_key(int dn) { key("BACK", 24, 14, 128, dn, LEFT24); }

static void menu(int down) {
    static const char names[6][12] = {"EDIT SOUND", "EXP PEDAL", "TAP TEMPO", "DRUM", "GLOBAL", "LOCK SCREEN"};
    back_key(down == Z_BACK); mid("MENU", 400, 41, T32, INK);
    for (int i = 0; i < 6; i++) {
        int x = 24 + (i & 1) * 382, y = 88 + (i >> 1) * 128, dn = down == Z_MENU_KEYS + i, cy = y + 57 + SINK * dn, w = width(names[i], T32); u32 ms = TAP_MS;
        cap(K, x, y, 370, 114, dn);
        if (i != 2) { x += (370 - w - 34) / 2; put(names[i], x, cy, T32, INK); icon(RIGHT36, x + w + 24, cy, INK); continue; }
        char t[8]; t[0] = 0; if (ms) int_to_str((60000 + ms / 2) / ms, t);
        x += (370 - w - (ms ? 24 + width(t, T38) : 0)) / 2; put(names[i], x, cy, T32, INK); put(t, x + w + 24, cy, T38, INK);
    }
}

static void presets(int down) {
    u32 count = COUNT, page = PAGE, moving = MOVING, now = preset_number(), pages = count ? (count + 14) / 15 : 1; char t[24]; int more = !moving && pages > 1;
    if (moving) { key("CANCEL", 24, 14, 128, down == Z_BACK, 0); mid("TOUCH THE NEW PLACE", 392, 41, T25, INK); key("REMOVE", 632, 14, 144, down == Z_SIDE, 0); }
    else { back_key(down == Z_BACK); mid("PRESETS", more ? 270 : 400, 41, T32, INK); }
    if (more) { t[0] = (char)('1' + page); t[1] = ' '; t[2] = '/'; t[3] = ' '; t[4] = (char)('0' + pages); t[5] = 0; key(t, 648, 14, 128, down == Z_SIDE, RIGHT24); }
    if (!moving && count > 1) { const char *h = "HOLD TO MOVE"; int x = (more ? 630 : 776) - width(h, T22); put(h, x, 41, T22, INK); ink(INK); fill_round(x - 50, 35, x - 11, 47, 6); ink(PANEL); fill_round(x - 48, 37, x - 13, 45, 4); }
    if (!count) { mid((const char *)0x800b1663, 400, 280, T25, INK); return; }
    for (u32 i = 0; i < 15; i++) {
        int x = 24 + (int)(i % 3) * 254, y = 91 + (int)(i / 3) * 77; u32 k = 15 * page + i;
        if (k >= count) { draw_bitmap(P_VAGA, x, y); continue; }
        u32 id = SLOT(k); int on = id == now, lift = k + 1 == moving, dn = !lift && down == (int)(Z_TILES + i), c = SINK * dn, kind = on ? ONK : K;
        const volatile char *nm = (const volatile char *)(LISTED + 19 * id); while (*nm == ' ') nm++;
        if (lift) { ink(INK); fill_round(x - 6, y - 6, x + 249, y + 71, 18); }                /* o que esta sendo levado ganha a moldura */
        cap(kind, x, y, 244, 62, dn); int_to_str(k + 1, t); mid(t, x + 26, y + 24 + c, T22, text_ink[kind]);
        copy(t, *nm ? (const char *)nm : "NO NAME", 18); int f = fit(t, on ? T32 : T25, T21, 190); put(t, x + 52, y + 24 + c, f, text_ink[kind]);
        if (!moving) sized(hold_art[on], x + 52, y + 44 + c, 54, 0);
    }
}

/* modo 1 = menu, 2 = presets */
void machine_menu(void) {
    int down = FINGER ? ZONE : 0;
    ink(PANEL); fill_rect(0, 0, 799, 479);
    if (B8(0x800aed80) == 2) presets(down); else menu(down);
}

/* ---- edicao ---- */
#define EDIT_DLG  B32(0x2000547c)
#define ADJUST_DLG B32(0x20005480)
#define MODE      B8(0x20005442)                               /* 0 = cadeia, 1 = ajuste do efeito, 2 = outra janela da Ampero, que fica como e */
#define ADJUSTING (MODE == 1)
#define SELECTED  B8(0x20005443)                               /* posicao na cadeia + 2 */
#define CRUMB     B8(0x800a27d0)                               /* onde o desenho estava, para o relatorio de erro */
#define is_down   FW(int (*)(u32), 0x4636)
#define button_text FW(void (*)(u32, char *, int), 0x45e0)
#define model_name FW(const char *(*)(u32, u32), 0x13470)
#define values_mark FW(u32 (*)(void), 0x800af9e2)
#define fs_mark   FW(u32 (*)(void), 0x800afd7c)
enum { MSG_PAINT = 15, MSG_PRESS = 17, MSG_TOUCH = 0x240, ID_BACK = 0x801, ID_SAVE, ID_BLOCKS, ID_POWER = 0x80d, ID_VALUES, ID_GHOST, ID_TITLE = 0x811 };

/* id de quem esta na tela de edicao; 0 para janelas de outras telas */
static u32 edit_child(u32 win) {
    u32 dlg = ADJUSTING ? ADJUST_DLG : EDIT_DLG; if (STATE != 2 || MODE > 1 || !dlg) return 0;
    u32 o = object_of(win); return B32(o + 0x18) == dlg ? B16(o + 0x30) : 0;
}
static int shown(u32 win) { return win && (B8(object_of(win) + 0x28) & 2); }

/* bloco da edicao, 140 x 114: icone, nome, footswitch, modelo e ranhuras. O estado e a cor da propria peca. */
static void edit_block(u32 n, int on, int x, int y, int dn, int chosen) {
    char t[24]; u32 fs = TARGETS(n) & 3; int kind = !on ? OFFK : fs ? LUZ : ONK, c = SINK * dn; u32 color = text_ink[kind];
    (chosen ? chosen_cap : cap)(kind, x, y, 140, 114, dn);
    icon('A' + (int)n, x + 38, y + 32 + c, color); put(block_names[n], x + 68, y + 20 + c, T25, color);
    if (fs) { const char *s = fs == 3 ? "FS1+2" : fs == 2 ? "FS2" : "FS1"; int w = width(s, T18); sized(kind == LUZ ? P_ETQ1 : P_ETQ0, x + 68, y + 33 + c, w + 14, 0); put(s, x + 75, y + 45 + c, T18, color); }
    copy(t, model_name(n, MODEL(n)), 20); int f = fit(t, T21, T18, 130); mid(t, x + 70, y + 76 + c, f, color);
    ribs(x + 35, y + 96 + c, 12, 12, kind);
}

#define GRID_X(at) (24 + 153 * ((at) % 5))
#define GRID_Y(at) ((at) < 5 ? 84 : 214)
/* o caminho do som, por tras dos blocos: entra na esquerda, desce e sai na direita */
static void signal_path(void) {
    ink(INK); fill_rect(6, 139, 22, 142); fill_rect(6, 269, 22, 272); fill_rect(777, 139, 789, 142); fill_rect(777, 269, 793, 272);
    for (int i = 0; i < 4; i++) for (int y = 139; y < 270; y += 130) fill_rect(GRID_X(i) + 141, y, GRID_X(i + 1) - 2, y + 3);
    fill_rect(6, 205, 789, 207); fill_rect(787, 139, 789, 207); fill_rect(6, 205, 8, 272);
}

static void edit_values(u32 n, int dn) {
    int x = 296, w = 304, c = SINK * dn; CRUMB = 6; cap(K, 284, 348, 352, 118, dn); icon(RIGHT36, 614, 407 + c, INK);
    u32 count = param_count(n, MODEL(n)); if (n > 6 && count) count--;
    if (count > 3) count = 3;
    if (!count) { mid((const char *)0x800affb8, x + w / 2, 407 + c, T38, INK); return; }
    int room = w / (int)count;
    for (u32 i = 0; i < count; i++) {
        char p[64]; for (int k = 0; k < 64; k++) p[k] = 0;
        param_text(n, i, p); p[15] = p[27] = p[63] = 0;
        int cx = x + room * (int)i + room / 2, f = width(p, T22) <= room - 8 ? T22 : fit(p, T18, T18, room + 6); mid(p, cx, 382 + c, f, INK);
        int unit = p[28] ? width(p + 28, T18) + 4 : 0; f = fit(p + 16, T38, T21, room - 8 - unit);
        int v = width(p + 16, f), left = cx - (v + unit) / 2; put(p + 16, left, 420 + c, f, INK); if (unit) put(p + 28, left + v + 4, 420 + c + (faces[f].cap - 13) / 2, T18, INK);
    }
}

/* volume do botao fisico, de 0 a 100; t recebe o texto */
static int knob_volume(char *t) {
    char *p = t; volume_str(t); int v = 0; for (; *p >= '0' && *p <= '9'; p++) v = v * 10 + *p - '0';
    *p = 0; return v > 100 ? 100 : v;
}
enum { PAD_VOLUME = 0x80c };
static struct { u8 want, open; s16 level, bpm; } volume;       /* tela do volume e do tempo; level e bpm = valor pedido, -1 = nenhum */
static void volume_screen(u32 dlg, int y0, int y1);
static int volume_tick(u32 dlg);

/* BACK, titulo e SAVE. Sem titulo proprio, mostra o da v0.9.6 (EDIT, lugar e nome do preset), numa linha so. */
static void edit_header(u32 dlg, int back, int save, const char *own) {
    char t[40]; back_key(back); key("SAVE", 648, 14, 128, save, 0);
    u32 text = B32(object_of(item_of(dlg, ID_TITLE)) + 0x44); int n = 0; t[0] = 0;
    for (const char *q = own ? own : text ? (const char *)object_of(text) : ""; *q && n < 37; q++) { if (*q == '\n') { t[n++] = ' '; t[n++] = ' '; } else t[n++] = *q; }
    while (n && t[n - 1] == ' ') n--;
    t[n] = 0; mid(t, 400, 41, fit(t, T32, T21, 468), INK);
}

/* chamada no fim da pintura do fundo da tela de edicao */
void machine_edit(void) {
    u32 dlg = EDIT_DLG, sel = 9; char t[24]; int chosen = SELECTED - 2;
    const volatile s16 *dirty = (const volatile s16 *)(object_of(dlg) + 8); int y0 = dirty[1], y1 = dirty[3], x0 = dirty[0], x1 = dirty[2];
    CRUMB = 7;
    ink(PANEL); fill_rect(0, 0, 799, 479);
    if (volume.open) { volume_screen(dlg, y0, y1); CRUMB = 9; return; }
    for (u32 n = 0; n < 9; n++) if (POS(n) == chosen) sel = n;
    if (y0 < 92) edit_header(dlg, is_down(item_of(dlg, ID_BACK)), is_down(item_of(dlg, ID_SAVE)), 0);
    if (y1 >= 76 && y0 < 346) {
        for (int pass = 0; pass < 2; pass++) {                 /* o escolhido por ultimo: a moldura dele cobre o caminho do som */
            for (u32 n = 0; n < 9; n++) {
                int at = POS(n), x = GRID_X(at), y = GRID_Y(at); if (at > 8 || (n == sel) != pass) continue;
                if (x1 < x - 7 || x0 > x + 146 || y1 < y - 7 || y0 > y + 128) continue;
                edit_block(n, ON(n) != 0, x, y, is_down(item_of(dlg, ID_BLOCKS + (u32)at)), pass);
            }
            if (pass) break;
            if (x1 >= 630 && y1 >= 212) {
                int dn = is_down(item_of(dlg, PAD_VOLUME)), c = SINK * dn; cap(K, 636, 214, 140, 114, dn); knob_volume(t);
                put("VOL", 648, 245 + c, T21, INK); put(t, 648 + width("VOL", T21) + 7, 244 + c, T32, INK); icon(RIGHT24, 760, 244 + c, INK);
                int_to_str((u32)bpm_now(), t); int x = put(t, 648, 292 + c, T32, INK); put("BPM", x + 8, 295 + c, T21, INK);
            }
            signal_path();
        }
    }
    if (y1 < 346) { CRUMB = 9; return; }
    u32 h = item_of(dlg, ID_POWER);
    if (shown(h) && x0 < 282 && x1 > 156) {
        button_text(h, t, 20); int on = t[0] == '1', dn = is_down(h), c = SINK * dn, kind = on ? ONK : OFFK; u32 color = text_ink[kind];
        cap(kind, 164, 348, 108, 118, dn); icon(POWER, 218, 379 + c, color); if (sel < 9) mid(block_names[sel], 218, 411 + c, T21, color); mid(on ? "ON" : "OFF", 218, 437 + c, T25, color);
    }
    h = item_of(dlg, ID_VALUES);
    if (shown(h)) { B32(0x800affc0) = values_mark(); if (sel < 9 && x1 >= 276 && x0 < 644) edit_values(sel, is_down(h)); }
    CRUMB = 9;
}

/* 1 = ja resolvido aqui. So a peca que o dedo arrasta se pinta; o resto ja veio no fundo. */
static int machine_child_paint(const struct msg *m) {
    if (m->id != MSG_PAINT) return 0;
    u32 id = edit_child(m->win); if (!id) return 0;
    u32 o = object_of(m->win); const volatile s16 *r = (const volatile s16 *)o; whole_screen(1);
    if (id == ID_GHOST && !ADJUSTING) {
        char t[20]; button_text(m->win, t, 20); u32 n = (u32)(t[1] - 'A');
        if (n < 9) edit_block(n, t[0] == '1', r[0] + 7, r[1] + 7, 0, 1);
    } else if (!(B8(o + 0x28) & 1)) { ink(PANEL); fill_rect(r[0], r[1], r[2], r[3]); if (volume.open && !ADJUSTING) volume_screen(EDIT_DLG, r[1], r[3]); }
    whole_screen(0); return 1;
}

/* tres botoes da tela de ajuste cobrem mais de uma tecla; o lugar do dedo diz qual delas */
enum { PAD_CHAIN = 0x804, PAD_MODEL = 0x805, PAD_PAGE = 0x807, ID_LIST = 0x831 };
static struct { int id, from, at, down; } pad;                 /* tecla onde o toque comecou e onde esta agora; 0 = nenhuma */
static struct { u8 want, open, page; } models;                 /* lista de modelos: pedida, aberta, pagina */
static void act(u32 dlg, int at);
static void volume_drag(int x);
enum { SPOT_PREV = 1, SPOT_WINDOW, SPOT_NEXT, SPOT_BACK, SPOT_UP, SPOT_DOWN, SPOT_TILE };
enum { SPOT_SAVE = 1, SPOT_LEVEL_LESS, SPOT_LEVEL_MORE, SPOT_BPM_LESS = 5, SPOT_BPM_MORE, SPOT_TAP, SPOT_LEVEL_RULER, SPOT_BPM_RULER };     /* e SPOT_BACK */
static int spot_of(u32 id, int x, int y);
static int pad_touch(u32 id, u32 win, const struct msg *m) {
    int before = pad.at;
    if (m->id == MSG_TOUCH && (id == PAD_CHAIN || id == PAD_MODEL || id == PAD_PAGE)) {
        const volatile int *t = (const volatile int *)m->data; int down = t && B8(m->data + 8);
        if (!t) { pad.at = 0; return before; }
        const volatile s16 *o = (const volatile s16 *)object_of(win); int at = spot_of(id, t[0] + o[0], t[1] + o[1]);
        if (down && (pad.id != (int)id || !is_down(win))) { pad.id = (int)id; pad.from = at; }
        pad.at = at == pad.from ? at : 0;
    }
    return before;
}
/* com a tela inteira num botao so, quem cuida do dedo e esta rotina: assim so a tecla tocada se repinta */
static int covering(u32 id) { return ADJUSTING ? id == PAD_MODEL && models.open : id == PAD_VOLUME && volume.open; }
static void spot_box(int at, s16 *r);
static void cover_touch(u32 id, const struct msg *m) {
    const volatile int *t = (const volatile int *)m->data; u32 dlg = ADJUSTING ? ADJUST_DLG : EDIT_DLG; int before = pad.down ? pad.at : 0, was = pad.down;
    int down = t && B8(m->data + 8), at = t ? spot_of(id, t[0], t[1]) : 0;
    if (down && !was) { pad.id = (int)id; pad.from = pad.at = at; pad.down = 1; if (volume.open && at == SPOT_TAP) FW(void (*)(void), 0x1f04c)(); }
    else if (t && was) pad.at = at == pad.from || (volume.open && pad.from >= SPOT_LEVEL_RULER) ? pad.from : 0;
    if (!t) pad.at = pad.down = 0;
    if (volume.open && down && pad.at >= SPOT_LEVEL_RULER) volume_drag(t[0]);
    if (t && !down) { int hit = was ? pad.at : 0; pad.down = 0; if (hit) act(dlg, hit); pad.at = 0; }
    int now = pad.down ? pad.at : 0; if (now == before) return;
    for (int i = 0; i < 2; i++) if (i ? now : before) { s16 r[4]; spot_box(i ? now : before, r); invalidate_rect(dlg, r); }
}
static int pressed(u32 dlg, u32 id, int spot) { return pad.id == (int)id && pad.at == spot && (covering(id) ? pad.down : is_down(item_of(dlg, id))); }

/* os 8 primeiros bytes das rotinas de BUTTON e TEXT viram um desvio para ca; estas refazem esses bytes e seguem na original */
__attribute__((naked)) static void button_original(__attribute__((unused)) const struct msg *m) {
    __asm__("push {r3, r4, r5, lr}\n ldr r5, [r0, #4]\n mov r4, r0\n mov r1, r0\n movw r12, #0x41a5\n bx r12");
}
__attribute__((naked)) static void text_original(__attribute__((unused)) const struct msg *m) {
    __asm__("push {r3, r4, r5, lr}\n ldr r4, [r0, #4]\n mov r5, r0\n mov r1, r0\n movw r12, #0xb1b5\n movt r12, #2\n bx r12");
}
void machine_text(const struct msg *m) { if (!machine_child_paint(m)) text_original(m); }

/* A sombra das teclas passa um pouco da area do botao: quando o dedo aperta ou solta, manda repintar tambem essa borda.
   So nas mensagens de toque: pedir pintura no meio de uma pintura prende o emWin num laco sem fim. */
void machine_button(const struct msg *m) {
    if (machine_child_paint(m)) return;
    u32 win = m->win, id = m->id == MSG_TOUCH || m->id == MSG_PRESS ? edit_child(win) : 0; if (!id) { button_original(m); return; }
    if (covering(id)) { if (m->id == MSG_TOUCH) cover_touch(id, m); return; }
    int adjusting = ADJUSTING; u32 dlg = adjusting ? ADJUST_DLG : EDIT_DLG; int before = is_down(win), spot = adjusting ? pad_touch(id, win, m) : 0;
    button_original(m);
    if (STATE != 2 || MODE != adjusting || (adjusting ? ADJUST_DLG : EDIT_DLG) != dlg || item_of(dlg, id) != win) return;      /* o toque pode ter fechado a tela */
    if (is_down(win) != before || (adjusting && spot != pad.at)) {
        const volatile s16 *o = (const volatile s16 *)object_of(win); s16 r[4] = {(s16)(o[0] - 8), (s16)(o[1] - 8), (s16)(o[2] + 8), (s16)(o[3] + 8)};
        invalidate_rect(dlg, r);
    }
}

#define FS_CARD   B32(0x800affc4)
#define FS_PRESSED B16(0x800affcc)                             /* 1 no byte baixo = dedo; lado no alto, 2 = ja valeu */
u32 card1; static u32 card_mark;                                   /* janela do cartao FS1 (a da v0.9.6 ficou com o FS2) */
void machine_fs_card(struct msg *m);
static u32 mix(u32 h, u32 v);
/* a barra do cartao enche enquanto o dedo segura: meio segundo, em 16 passos */
static int hold_step(void) { u32 k = (FS_PRESSED & 0xff) == 1 ? (NOW - B32(0x800affd0)) * 16 / 500 : 0; return k > 16 ? 16 : (int)k; }
/* a cada volta do programa, fora da pintura: os cartoes de baixo somem e voltam quando se arrasta um bloco */
void machine_edit_tick(u32 dlg) {
    if (volume_tick(dlg)) return;
    static u8 cards = 1; u8 now = (u8)shown(item_of(dlg, ID_VALUES));
    if (now != cards) { s16 r[4] = {156, 340, 643, 479}; cards = now; invalidate_rect(dlg, r); }
    /* a ordem e o estado dos blocos mudam no meio do arraste: repinta a grade inteira, para nao sobrar pedaco da ordem antiga */
    static u32 grid; u32 h = SELECTED; for (u32 k = 0; k < 9; k++) h = mix(h, POS(k) | (u32)ON(k) << 8 | (TARGETS(k) & 3u) << 9 | (u32)MODEL(k) << 16);
    if (h != grid) { s16 r[4] = {0, 76, 799, 345}; grid = h; invalidate_rect(dlg, r); }
    FW(void (*)(u32), 0x800afa3c)(dlg);
    if (!FS_CARD) return;
    if (!card1) card1 = FW(u32 (*)(int, int, int, int, u32, u32, u32, int), 0x31eb4)(20, 346, 136, 134, dlg, 10, (u32)machine_fs_card | 1, 0);
    u32 mark = mix(fs_mark(), (u32)hold_step()); if (mark != card_mark) { card_mark = mark; invalidate(FS_CARD); invalidate(card1); }
}

/* cartoes FS1 / FS2, um em cada ponta, sobre o footswitch de verdade. Escuro = o bloco escolhido obedece a ele.
   A v0.9.6 tem uma janela so para os dois (260 x 116); aqui sao duas, e cada toque chega nela no lugar que ela espera. */
void machine_fs_card(struct msg *m) {
    int s = m->win != card1;
    if (m->id == MSG_PAINT) {
        u32 sel = 9; char t[24]; CRUMB = 5; B32(0x800affd4) = fs_mark();
        whole_screen(1); ink(PANEL); fill_rect(0, 340, 799, 479);
        for (u32 n = 0; n < 9; n++) if (POS(n) == SELECTED - 2) sel = n;
        int x = s ? 648 : 24, on = sel < 9 && (TARGETS(sel) >> s & 1), dn = FS_PRESSED == (1 | s << 8), kind = on ? ONK : K, c = SINK * dn; u32 color = text_ink[kind];
        cap(kind, x, 348, 128, 118, dn); group_text(s, t); mid(t, x + 64, 371 + c, fit(t, T25, T18, 114), color);
        copy(t, "ONLY ", 6); t[5] = ' '; if (sel < 9) { t[4] = ' '; copy(t + 5, block_names[sel], 4); mid(t, x + 64, 398 + c, T22, color); }
        sized(hold_art[on], x + 21, 417 + c, 86, 0); int k = dn ? hold_step() : 0; if (k) { ink(color); fill_round(x + 23, 419 + c, x + 23 + 81 * k / 16, 425 + c, 3); }
        mid("HOLD ADD", x + 64, 444 + c, T22, color);
        whole_screen(0); return;
    }
    if (m->id == 0xb && m->win == card1) { card1 = 0; FW(void (*)(struct msg *), 0x32018)(m); return; }
    u32 before = FS_PRESSED; struct msg q = *m; int place[3];
    if (m->id == MSG_TOUCH && m->data) {
        const volatile int *p = (const volatile int *)m->data; int in = p[0] >= 0 && p[0] < 136 && p[1] >= 0 && p[1] < 134;
        place[0] = in ? 60 + 130 * s : 300; place[1] = in ? 60 : 200; place[2] = p[2]; q.data = (u32)place;
    }
    FW(void (*)(struct msg *), 0x800afbe0)(&q);
    if (m->id == MSG_TOUCH && FS_PRESSED != before) card_mark = 0;                             /* o tick repinta */
}

/* ---- volume do preset e tempo ---- */
#define edit_original FW(void (*)(const struct msg *), 0x42be8)

static int volume_spot(int x, int y) {
    if (!volume.open) return 1;
    if (y < 82) return x < 166 ? SPOT_BACK : x > 634 ? SPOT_SAVE : 0;
    int tempo = y >= 278; y -= tempo ? 278 : 84;
    if (y < 92) return tempo && x > 592 ? SPOT_TAP : 0;
    return x < 115 ? tempo ? SPOT_BPM_LESS : SPOT_LEVEL_LESS : x > 685 ? tempo ? SPOT_BPM_MORE : SPOT_LEVEL_MORE : tempo ? SPOT_BPM_RULER : SPOT_LEVEL_RULER;
}
static void volume_drag(int x) {
    int v = x < 160 ? 0 : x > 640 ? 480 : x - 160;
    if (pad.from == SPOT_LEVEL_RULER) volume.level = (s16)((v * 100 + 240) / 480); else volume.bpm = (s16)(40 + (v * 210 + 240) / 480);
}
static void volume_act(u32 dlg, int at) {
    if (at == SPOT_BACK) volume.want = 0;
    else if (at == SPOT_SAVE) { struct msg m = {0x26, dlg, item_of(dlg, ID_SAVE), 2}; edit_original(&m); }
    else if (at == SPOT_LEVEL_LESS || at == SPOT_LEVEL_MORE) { int v = level_now() + (at == SPOT_LEVEL_MORE ? 1 : -1); if (v >= 0 && v <= 100) volume.level = (s16)v; }
    else if (at == SPOT_BPM_LESS || at == SPOT_BPM_MORE) { int v = bpm_now() + (at == SPOT_BPM_MORE ? 1 : -1); if (v >= 40 && v <= 250) volume.bpm = (s16)v; }
}

static void sign_key(u32 dlg, int x, int y, int spot, int plus) {
    int dn = pressed(dlg, PAD_VOLUME, spot), cx = x + 42, cy = y + 36 + SINK * dn; cap(K, x, y, 84, 72, dn); ink(INK);
    fill_rect(cx - 10, cy - 2, cx + 9, cy + 1); if (plus) fill_rect(cx - 2, cy - 10, cx + 1, cy + 9);
}
static void volume_screen(u32 dlg, int y0, int y1) {
    char t[8]; if (y0 < 92) edit_header(dlg, pressed(dlg, PAD_VOLUME, SPOT_BACK), pressed(dlg, PAD_VOLUME, SPOT_SAVE), "VOLUME AND TEMPO");
    for (int i = 0; i < 2; i++) {
        int y = 90 + 194 * i, v = i ? bpm_now() : level_now(), p = i ? (v - 40) * 480 / 210 : v * 480 / 100, w = i ? 560 : 752, right = 24 + w - 24;
        if (y1 < y - 6 || y0 > y + 186) continue;
        glass(24, y, w, 76); put(i ? "TEMPO" : "PRESET LEVEL", 46, y + 38, T25, DIM); int_to_str((u32)v, t);
        if (i) { right -= width("BPM", T25); put("BPM", right, y + 46, T25, DIM); right -= 9; } put(t, right - width(t, T50), y + 38, T50, CREAM);
        sign_key(dlg, 24, y + 98, i ? SPOT_BPM_LESS : SPOT_LEVEL_LESS, 0); sign_key(dlg, 692, y + 98, i ? SPOT_BPM_MORE : SPOT_LEVEL_MORE, 1);
        ink(INK); for (int k = 0; k <= 20; k++) fill_rect(159 + 24 * k, y + (k % 5 ? 102 : 94), 160 + 24 * k, y + 113);
        sized(P_TRILHO, 132, y + 136, 536, 0); ink(CREAM); fill_round(136, y + 140, 156 + p, y + 147, 3);
        draw_bitmap(grip_wide[pressed(dlg, PAD_VOLUME, SPOT_LEVEL_RULER + i)], 126 + p, y + 118);
        if (i) { int dn = pressed(dlg, PAD_VOLUME, SPOT_TAP); cap(K, 600, y - 2, 176, 72, dn); mid("TAP", 688, y + 34 + SINK * dn, T32, INK); }
    }
}

static void renew(u32 dlg, u32 *old, u32 now, int x0, int y0, int x1, int y1);
/* 1 = a tela do volume esta aberta, e a rotina da cadeia nao precisa rodar */
static int volume_tick(u32 dlg) {
    static u32 seen[2];
    if (volume.want != volume.open) {
        u32 p = item_of(dlg, PAD_VOLUME); volume.open = volume.want; volume.level = volume.bpm = -1; pad.at = pad.down = 0;
        for (int i = 0; i < 2; i++) if (i ? card1 : FS_CARD) (volume.open ? FW(void (*)(u32), 0x32848) : FW(void (*)(u32), 0x331b6))(i ? card1 : FS_CARD);
        if (volume.open) { FW(void (*)(u32, int, int, int, int), 0x33104)(p, 0, 0, 800, 480); FW(void (*)(u32), 0x31d9a)(p); } else FW(void (*)(u32, int, int, int, int), 0x33104)(p, 636, 214, 140, 120);
        invalidate(dlg);
    }
    if (!volume.open) return 0;
    if (volume.level >= 0) { u32 v = ((u32)volume.level * 255 + 50) / 100; if (v != LEVEL) set_level(v); volume.level = -1; }
    if (volume.bpm >= 0) { u32 b = (u32)volume.bpm; if ((int)b != bpm_now()) set_tempo((60000 + b / 2) / b); volume.bpm = -1; }
    renew(dlg, &seen[0], (u32)level_now() + 1, 18, 84, 782, 276); renew(dlg, &seen[1], (u32)bpm_now(), 18, 278, 782, 479);
    return 1;
}
void machine_edit_dialog(const struct msg *m) {
    if (m->id == 0x26 && FW(u32 (*)(u32), 0x32356)(m->from) == PAD_VOLUME) { if (m->data == 2 && !volume.open) volume.want = 1; return; }
    if (m->id >= 0x400 && m->id <= 0x40b && volume.open) return;                               /* gesto dos cartoes, que estao cobertos */
    if (m->id == 0x1d) { volume.want = volume.open = 0; card1 = 0; card_mark = 0; }
    edit_original(m);
}

/* ---- ajuste do efeito ---- */
#define BLOCK     B8(0x20005446)                               /* bloco em ajuste; a v0.9.6 troca o resto da tela sozinha */
#define KNOB_PAGE B8(0x2000544d)
#define MODELS(n) B16(0x20005514u + 2 * (n))
#define FINGER_ON B8(0x200131c4)
#define COLUMN    B8(0x20005451)                               /* coluna onde esta o dedo */
#define text_of(win, at) (B32(object_of(win) + (at)) ? (const char *)object_of(B32(object_of(win) + (at))) : "")
#define adjust_original FW(void (*)(const struct msg *), 0x4779c)
#define slider_original FW(void (*)(const struct msg *), 0x1fe60)
#define show_window FW(void (*)(u32), 0x331b6)
#define hide_window FW(void (*)(u32), 0x32848)
#define place_window FW(void (*)(u32, int, int, int, int), 0x33104)
#define to_top    FW(void (*)(u32), 0x31d9a)
#define id_of     FW(u32 (*)(u32), 0x32356)

#define GESTURE   B8(0x20005453)                               /* 0 = nenhum gesto em andamento */
static u8 armed;                                               /* o toque que abriu a tela nao pode mexer no valor que apareceu embaixo do dedo */

static int knob_pages(void) { return ((int)param_count(BLOCK, MODEL(BLOCK)) + 2) / 3; }

static int spot_of(u32 id, int x, int y) {
    if (id == PAD_CHAIN) { int at = (x - 15) * 2 / 171; return 1 + (at < 0 ? 0 : at > 8 ? 8 : at); }
    if (id == PAD_VOLUME) return volume_spot(x, y);
    if (id == PAD_PAGE) return knob_pages() > 2 && y >= 362 ? 2 : 1;
    if (!models.open) return x < 246 ? SPOT_PREV : x > 691 ? SPOT_NEXT : SPOT_WINDOW;
    if (y < 84) return x < 166 ? SPOT_BACK : 0;
    if (x >= 706) return y < 244 ? SPOT_UP : y > 294 ? SPOT_DOWN : 0;
    if (y < 86 || y > 470 || x < 20 || x > 704) return 0;
    return SPOT_TILE + (x > 362) + 2 * ((y - 86) / 77 > 4 ? 4 : (y - 86) / 77);
}

/* uma regua do ajuste. Pinta a propria janela, entao mexer num valor nao redesenha o resto. */
static void ruler(u32 win) {
    u32 o = object_of(win); int i = B16(o + 0x30) - 0x821, n = 0; const volatile s16 *r = (const volatile s16 *)o; char name[28], t[28], unit[12];
    if (KNOB_PAGE * 3 + i >= (int)param_count(BLOCK, MODEL(BLOCK))) { ink(PANEL); fill_rect(r[0], r[1], r[2], r[3]); return; }         /* sem parametro aqui */
    n = copy(name, text_of(item_of(ADJUST_DLG, 0x813 + (u32)i), 0x44), 27);
    for (int k = 0; k < n && name[0] > '9'; k++) if (name[k] >= 'a' && name[k] <= 'z') name[k] = (char)(name[k] - 32);
    int v = (int)B32(o + 0x34), lo = (int)B32(o + 0x44), span = (int)B32(o + 0x48) - lo;
    n = copy(t, text_of(win, 0x38), 27); int k = 0, u = 0;
    if (t[0] == '-' || t[0] == '+') k++;
    while ((t[k] >= '0' && t[k] <= '9') || t[k] == '.') k++;
    int digits = k > 0 && t[k - 1] >= '0' && t[k - 1] <= '9'; for (int j = k; digits && t[j] && u < 11; j++) if (t[j] != ' ') unit[u++] = t[j];
    unit[u] = 0; if (u) t[k] = 0;
    scale_box(24 + 224 * i, 248, 214, name, t, unit, span > 0 ? (v - lo) * 150 / span : 0, FINGER_ON == 1 && COLUMN == i);
}
void machine_slider(const struct msg *m) {
    if (m->id != MSG_PAINT) { slider_original(m); return; }
    if (STATE != 2 || !ADJUSTING) return;
    CRUMB = 10; whole_screen(1); ruler(m->win); whole_screen(0); CRUMB = 9;
}

static void mini_chain(u32 dlg) {
    for (int pass = 0; pass < 2; pass++) {
        for (u32 n = 0; n < 9; n++) {
            int at = POS(n), x = CHAIN_X(at), kind = !ON(n) ? OFFK : TARGETS(n) & 3 ? LUZ : ONK; if (at > 8 || (n == BLOCK) != pass) continue;
            int dn = pressed(dlg, PAD_CHAIN, 1 + at);
            (pass ? chosen_cap : cap)(kind, x, 84, 68, 54, dn); small_icon('A' + (int)n, x + 34, 111 + SINK * dn, text_ink[kind]);
        }
        if (!pass) rail(109);
    }
}

static void model_row(u32 dlg, u32 n) {
    char t[24]; int on = ON(n) != 0, dn = is_down(item_of(dlg, 0x803)), kind = on ? ONK : OFFK, c = SINK * dn, many = MODELS(n) > 1; u32 color = text_ink[kind];
    cap(kind, 24, 160, 126, 70, dn); icon(POWER, 56, 195 + c, color); put(block_names[n], 82, 183 + c, T21, color); put(on ? "ON" : "OFF", 82, 208 + c, T25, color);
    plain_key(LEFT36, 162, 160, 78, 70, pressed(dlg, PAD_MODEL, SPOT_PREV)); plain_key(RIGHT36, 698, 160, 78, 70, pressed(dlg, PAD_MODEL, SPOT_NEXT));
    dn = pressed(dlg, PAD_MODEL, SPOT_WINDOW) && many; c = SINK * dn; cap(K, 252, 160, 434, 70, dn);
    copy(t, model_name(n, MODEL(n)), 20); put(t, 270, 195 + c, fit(t, T38, T21, many ? 318 : 396), INK);
    if (many) { int w = width("ALL", T22); icon(RIGHT24, 662, 195 + c, INK); put("ALL", 648 - w, 195 + c, T22, INK); }
}

static void page_keys(u32 dlg) {
    int pages = knob_pages(), last = KNOB_PAGE + 1 >= pages, dn = pressed(dlg, PAD_PAGE, 1), y = 380 + SINK * dn; char t[6]; if (pages < 2) return;
    if (pages == 2) { cap(K, 698, 248, 78, 218, dn); icon(last ? LEFT36 : RIGHT36, 737, 336 + SINK * dn, INK); }
    else { plain_key(RIGHT36, 698, 248, 78, 86, dn); plain_key(LEFT36, 698, 380, 78, 86, pressed(dlg, PAD_PAGE, 2)); y = 363; }
    t[0] = (char)('1' + KNOB_PAGE); t[1] = ' '; t[2] = '/'; t[3] = ' '; t[4] = (char)('0' + pages); t[5] = 0; mid(t, 737, y, T25, INK);
}

/* todos os modelos do bloco, 10 por vez */
static void model_list(u32 dlg, u32 n) {
    char t[24]; u32 count = MODELS(n), now = MODEL(n), pages = (count + 9) / 10; int k = copy(t, block_names[n], 5);
    copy(t + k, ": MODELS", 9); back_key(pressed(dlg, PAD_MODEL, SPOT_BACK)); mid(t, 400, 41, T32, INK);
    for (u32 i = 0; i < 10; i++) {
        int x = 24 + (int)(i % 2) * 344, y = 86 + (int)(i / 2) * 77; u32 m = 10 * models.page + i; if (m >= count) continue;
        int on = m == now, dn = pressed(dlg, PAD_MODEL, SPOT_TILE + (int)i), c = SINK * dn + y + 32, kind = on ? ONK : K;
        cap(kind, x, y, 334, 64, dn); t[0] = (char)('0' + (m + 1) / 10); t[1] = (char)('0' + (m + 1) % 10); t[2] = 0; if (m > 98) int_to_str(m + 1, t);
        mid(t, x + 36, c, T22, text_ink[kind]); copy(t, model_name(n, m), 20); put(t, x + 64, c, fit(t, on ? T32 : T25, T21, 256), text_ink[kind]);
    }
    if (pages < 2) return;
    plain_key(UP36, 712, 86, 64, 150, pressed(dlg, PAD_MODEL, SPOT_UP)); plain_key(DOWN36, 712, 302, 64, 154, pressed(dlg, PAD_MODEL, SPOT_DOWN));
    int_to_str((u32)models.page + 1, t); k = 0; while (t[k]) k++; t[k++] = ' '; t[k++] = '/'; t[k++] = ' '; int_to_str(pages, t + k); mid(t, 744, 270, width(t, T25) > 70 ? T21 : T25, INK);
}

/* aviso da propria Ampero (por exemplo, IR do usuario ja em uso noutro bloco) */
static void notice(u32 dlg) {
    u32 a = item_of(dlg, 0x833), b = item_of(dlg, 0x834); if (!shown(b)) return;
    char t[96], line[48]; ink(INK); fill_round(176, 118, 623, 242, 12); ink(PANEL); fill_round(180, 122, 619, 238, 9);
    button_text(a, t, 40); mid(t, 400, 157, T25, INK); copy(t, text_of(b, 0x44), 95);
    int y = 204; const char *p = t;
    while (*p && y < 236) {
        int n = 0, cut = 0; for (; p[n] && p[n] != '\n' && n < 46; n++) { line[n] = p[n]; line[n + 1] = 0; if (p[n] == ' ') cut = n; if (width(line, T22) > 416) { if (cut) n = cut; break; } }
        line[n] = 0; mid(line, 400, y - 8, T22, INK); y += 30; p += n; while (*p == ' ' || *p == '\n') p++;
    }
}

static void adjust(u32 dlg) {
    const volatile s16 *dirty = (const volatile s16 *)(object_of(dlg) + 8); int y0 = dirty[1], y1 = dirty[3], x1 = dirty[2]; u32 n = BLOCK; CRUMB = 7;
    ink(PANEL); fill_rect(0, 0, 799, 479); if (n > 8) return;
    if (models.open) model_list(dlg, n);
    else {
        if (y0 < 92) edit_header(dlg, is_down(item_of(dlg, ID_BACK)), is_down(item_of(dlg, ID_SAVE)), 0);
        if (y0 < 160 && y1 >= 76) mini_chain(dlg);
        if (y0 < 246 && y1 >= 158) model_row(dlg, n);
        if (y1 >= 246 && x1 >= 690) page_keys(dlg);
    }
    notice(dlg); CRUMB = 9;
}

/* escolhe um modelo pelo caminho original: marca a linha na lista da Ampero e avisa a tela, com as travas dela */
static void choose_model(u32 dlg, u32 k) {
    u32 list = item_of(dlg, ID_LIST); if (!list || k >= MODELS(BLOCK)) return;
    B32(object_of(list) + 0x98) = k; struct msg m = {0x26, dlg, list, 2}; adjust_original(&m);
}

/* tecla solta numa tela que cobre o dialogo: lista de modelos ou volume */
static void act(u32 dlg, int at) {
    if (volume.open) { volume_act(dlg, at); return; }
    if (at == SPOT_BACK) models.want = 0;
    else if (at == SPOT_UP) { if (models.page) models.page--; }
    else if (at == SPOT_DOWN) { if ((models.page + 1u) * 10 < MODELS(BLOCK)) models.page++; }
    else choose_model(dlg, 10u * models.page + (u32)at - SPOT_TILE);
}
static void spot_box(int at, s16 *r) {
    static const s16 list[3][4] = {{16, 8, 160, 84}, {706, 84, 799, 251}, {706, 300, 799, 471}}, vol[9][4] = {
        {640, 8, 799, 84}, {16, 186, 116, 275}, {684, 186, 784, 275}, {16, 8, 160, 84}, {16, 380, 116, 469}, {684, 380, 784, 469}, {592, 280, 784, 369}, {122, 180, 678, 276}, {122, 374, 678, 470}};
    if (!volume.open && at >= SPOT_TILE) { int i = at - SPOT_TILE, x = 18 + i % 2 * 344, y = 84 + i / 2 * 77; r[0] = (s16)x; r[1] = (s16)y; r[2] = (s16)(x + 346); r[3] = (s16)(y + 82); return; }
    const s16 *b = volume.open ? vol[at - 1] : list[at - SPOT_BACK]; for (int i = 0; i < 4; i++) r[i] = b[i];
}

void machine_adjust(const struct msg *m) {
    u32 dlg = m->win, id = m->id;
    if (id == MSG_PAINT) { adjust(dlg); return; }
    if (id >= 0x400 && id <= 0x40b && (models.open || !armed)) return;     /* gesto dos botoes giratorios: escondidos, ou ainda o toque que abriu a tela */
    if (id == 0x26) {
        u32 from = id_of(m->from); int at = pad.id == (int)from ? pad.at : 0;
        if (from == PAD_CHAIN || from == PAD_MODEL || from == PAD_PAGE) {
            if (m->data != 2 || !at) return;
            u32 n = BLOCK, now = MODEL(n); pad.at = 0;
            if (from == PAD_CHAIN) { for (u32 k = 0; k < 9; k++) if (POS(k) == at - 1) BLOCK = (u8)k; }
            else if (from == PAD_PAGE) { int pages = knob_pages(), p = KNOB_PAGE; p += at == 2 || (pages == 2 && p) ? -1 : 1; if (p >= 0 && p < pages) KNOB_PAGE = (u8)p; }
            else if (at == SPOT_WINDOW) { if (MODELS(n) > 1) { models.want = 1; models.page = (u8)(now / 10); } }
            else if (at == SPOT_NEXT || now) choose_model(dlg, at == SPOT_NEXT ? now + 1 : now - 1);
            return;
        }
    }
    adjust_original(m);
    if (id == 0x1d) {                                          /* tela criada */
        armed = 0; models.want = models.open = 0; pad.id = pad.at = pad.down = 0;
        for (u32 i = 0; i < 3; i++) B32(object_of(item_of(dlg, 0x821 + i)) + 0x10) = (u32)machine_slider | 1;
    }
}

/* soma do que uma parte da tela mostra: mudou, repinta so ela */
static u32 mix(u32 h, u32 v) { return (h ^ v) * 16777619u; }
static u32 mix_text(u32 h, const char *s) { while (*s) h = mix(h, (u8)*s++); return mix(h, 7); }
static void renew(u32 dlg, u32 *old, u32 now, int x0, int y0, int x1, int y1) {
    if (*old == now) return;
    s16 r[4] = {(s16)x0, (s16)y0, (s16)x1, (s16)y1}; *old = now; invalidate_rect(dlg, r);
}
static void adjust_tick(u32 dlg) {
    static u32 seen[8]; u32 n = BLOCK, h; if (n > 8) return;
    if (FINGER_ON != 1 && !GESTURE) armed = 1;
    if (models.want != models.open) {                          /* fora do toque: a lista ocupa a tela inteira */
        u32 p = item_of(dlg, PAD_MODEL); models.open = models.want; pad.at = pad.down = 0;
        for (u32 i = 0; i < 3; i++) (models.open ? hide_window : show_window)(item_of(dlg, 0x821 + i));
        if (models.open) { place_window(p, 0, 0, 800, 480); to_top(p); } else place_window(p, 156, 156, 624, 82);
        invalidate(dlg);
    }
    renew(dlg, &seen[0], mix_text(1, text_of(item_of(dlg, ID_TITLE), 0x44)), 0, 0, 799, 82);
    h = n; for (u32 k = 0; k < 9; k++) h = mix(mix(h, POS(k)), ON(k) | (TARGETS(k) & 3u) << 8); renew(dlg, &seen[1], h, 0, 76, 799, 158);
    h = mix(mix(mix(n, MODEL(n)), ON(n)), models.page); if (models.open) renew(dlg, &seen[2], h, 0, 84, 799, 479); else renew(dlg, &seen[2], h, 0, 159, 799, 246);
    renew(dlg, &seen[3], mix(mix(mix(KNOB_PAGE, n), param_count(n, MODEL(n))), 1), 690, 246, 799, 479);
    renew(dlg, &seen[4], (u32)shown(item_of(dlg, 0x834)), 170, 100, 630, 276);
    if (models.open) return;
    for (u32 i = 0; i < 3; i++) {
        u32 w = item_of(dlg, 0x821 + i), o = object_of(w);
        h = mix_text(mix_text(mix(mix(mix(3, B32(o + 0x34)), B32(o + 0x48)), KNOB_PAGE * 3u + i < param_count(n, MODEL(n))), text_of(w, 0x38)), text_of(item_of(dlg, 0x813 + i), 0x44));
        h = mix(h, FINGER_ON == 1 && COLUMN == i);
        if (h != seen[5 + i]) { seen[5 + i] = h; invalidate(w); }
    }
}
/* a cada volta do programa com a edicao aberta */
void machine_tick(void) {
    /* a v0.9.6 prende o dedo que arrasta um valor dentro deste retangulo; na tela de ajuste ele acompanha as colunas novas */
    static const s16 limits[4] = {24, 248, 686, 476};
    if (ADJUSTING) for (int i = 0; i < 4; i++) *(volatile s16 *)(0x2000549eu + 2 * (u32)i) = limits[i];
    if (ADJUSTING && ADJUST_DLG) { CRUMB = 2; adjust_tick(ADJUST_DLG); }
    CRUMB = 3;
}
