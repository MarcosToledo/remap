/* Remap OG V4. Por cima da v0.9.6:
   1. a fonte Jost, suavizada, no lugar da Exo 2 em todas as telas (letras sem acento; o resto continua com a original);
   2. a tela de ajuste do efeito, redesenhada em volta dos controles da Hotone, que continuam fazendo o trabalho;
   3. (V2) o que a Remap Machine tinha a mais: volume do preset e tempo, som do IN ao OUT na EDIT, cadeia tocavel no ajuste
      e lista de modelos em paginas. As rotinas originais usadas aqui foram achadas no trabalho da Machine;
   4. (V3) dourado so no que um footswitch ligou: o que esta ligado sem depender dele fica claro, e o que se toca fica cinza,
      com risco embaixo; branco e o que esta debaixo do dedo. Tocar no BPM da tela de tocar marca o tempo;
   5. (V4) segurar o nome do preset abre os tres controles rapidos do Quick Access Para na metade de baixo da tela de tocar. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef short s16;
#include "letras.h"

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
#define set_tempo     FW(void (*)(u32), 0x28ab8)                                         /* ms entre batidas */
#define tap_tempo     FW(void (*)(void), 0x1f04c)
#define edit_original FW(void (*)(struct msg *), 0x42be8)
#define adjust_original FW(void (*)(struct msg *), 0x4779c)
#define icon          FW(void (*)(const void *, int, int, int, int, u32), 0x800a574a)     /* dados, largura, altura, x, y, cor */

#define EDIT(n)   B8(0x20005440u + (n))      /* [2] pagina: 1 = ajuste; [6] bloco; [13] pagina dos parametros */
#define DIALOG    B32(0x20005480)
#define EDIT_DIALOG B32(0x2000547c)
#define FS_CARD   B32(0x800affc4)            /* janela dos cartoes FS1 e FS2 */
#define LEVEL     B16(0x200089f4)            /* volume do preset, 0 a 255 */
#define TEMPO_MS  B16(0x20008bf2)
#define PLACE(b)  B16(0x200089f6u + 2 * (b)) /* lugar do bloco na ordem do som */
#define MODELS(b) B16(0x20005514u + 2 * (b))
#define MODEL(b)  B16(0x20008a0eu + 2 * (b))
#define ON(b)     B8(0x20008b8eu + (b))
#define TARGETS(b) B16(0x20008bdau + 2 * (b)) /* bit 0 = FS1, bit 1 = FS2 */
#define FS_LAYER(i) B32(0x2000a0bcu + 4 * (i)) /* 0 = o footswitch troca de preset */

#define F100 0x801da0b0u
#define F80  0x80191ab8u
#define F60  0x801f5ff4u
#define F42  0x80162934u
#define F34  0x803209a8u
#define F30  0x802f7f64u
#define F20  0x80428c6cu
#define BGR(c) (((c) & 0xff) << 16 | ((c) & 0xff00) | (c) >> 16)
#define GOLD  0xEFBE73
#define WHITE 0xFFFFFF                      /* debaixo do dedo */
#define GREY  0x84867B
#define DIM   0x55564E
#define INK   0xC6C7B7
#define LINE  0x5A5D52

/* ------------------------------------------------------------ letras ---- */
#define GC B32(0x200083e8)                   /* contexto do emWin; +0x1c = fonte em uso */
static u32 smooth(u32 c, u32 font)
{
    static const u32 pair[][3] = JOST_PARES;
    if (c < 32) return 0;
    for (u32 i = 0; i < sizeof pair / sizeof *pair; i++) if (pair[i][0] == font) return c <= pair[i][2] ? pair[i][1] : 0;
    return 0;
}
void letter_draw(u32 c)
{
    u32 g = GC, f = B32(g + 0x1c), j = smooth(c & 0xffff, f);
    if (!j) { FW(void (*)(u32), 0xe5e8)(c); return; }
    B32(g + 0x1c) = j; FW(void (*)(u32), 0xe4f8)(c); B32(g + 0x1c) = f;
}
int letter_width(u32 c, int *w)
{
    u32 g = GC, f = B32(g + 0x1c), j = smooth(c & 0xffff, f);
    if (!j) return FW(int (*)(u32, int *), 0xe8c4)(c, w);
    B32(g + 0x1c) = j; int r = FW(int (*)(u32, int *), 0xe598)(c, w); B32(g + 0x1c) = f;
    return r;
}

/* ------------------------------------------------------- tela de ajuste ---- */
struct msg { int id; u32 win, src; void *data; };
struct touch { int x, y; u8 pressed; };
enum { PAINT = 0x0f, TOUCH = 0x240, INIT = 0x1d, NOTIFY = 0x26 };
static const char names[9][4] = {"FX1", "FX2", "AMP", "NR", "CAB", "EQ", "FX3", "DLY", "RVB"};
static const u16 ids[] = {0x801, 0x803, 0x804, 0x805, 0x806, 0x807, 0x821, 0x822, 0x823, 0x802, 0x811, 0};      /* 0x831, a lista da Hotone, fica escondida e guarda a escolha */
static u32 seen_dialog, drawn, old;          /* old: rotina original do dialogo de ajuste */
static u32 drawn_slider[3];
static u8 list_open, close_in, list_page, zone, hot;   /* zone: onde o dedo desceu; hot: o que esta aceso debaixo dele */
static u8 fresh;                             /* o dedo que abriu a tela ainda nao soltou */

static void rect(u32 c, int x0, int y0, int x1, int y1) { gui_color(BGR(c)); fill_rect(x0, y0, x1, y1); }
static void put(const char *s, int x0, int y0, int x1, int y1, u32 font, u32 c, int align)
{
    s16 r[4] = {(s16)x0, (s16)y0, (s16)x1, (s16)y1};
    gui_color(BGR(c)); gui_font(font); gui_text_mode(2); gui_text_in(s, r, align);
}
/* o bloco responde a um footswitch agora? (a mesma conta que a tela de tocar faz) */
static int on_foot(u32 b)
{
    u32 t = TARGETS(b); return (FS_LAYER(0) && (t & 1)) || (FS_LAYER(1) && (t & 2) && FW(int (*)(void), 0x800a264c)() == 2);
}
static u32 lamp(u32 b) { return !ON(b) ? GREY : on_foot(b) ? GOLD : INK; }
static u8 *record(u32 w) { u8 *p = wm_object(w), *q = p; wm_unlock(&q); return p; }
static void number(char *to, u32 n) { if (n > 9) *to++ = (char)('0' + n / 10); *to++ = (char)('0' + n % 10); *to = 0; }

/* seta fina: dir -1 aponta para a esquerda */
static void chevron(int cx, int cy, int half, int dir, u32 c)
{
    gui_color(BGR(c));
    for (int i = -half; i <= half; i++) {
        int x = cx + dir * (half / 2 - (i < 0 ? -i : i));
        fill_rect(x - 1, cy + i, x + 1, cy + i);
    }
}
/* dir -1 aponta para cima */
static void chevron_up(int cx, int cy, int half, int dir, u32 c)
{
    gui_color(BGR(c));
    for (int i = -half; i <= half; i++) {
        int y = cy + dir * (half / 2 - (i < 0 ? -i : i));
        fill_rect(cx + i, y - 1, cx + i, y + 1);
    }
}
static void ruler(int x, int y, int w, int v, int span)
{
    int at = v * (w - 1) / span; at = at < 0 ? 0 : at > w - 1 ? w - 1 : at;
    for (int m = 0; m <= 10; m++) { int a = x + m * (w - 1) / 10; rect(a <= x + at ? INK : DIM, a, y - (m % 5 ? 14 : 22), a + 1, y - 2); }
    rect(DIM, x, y, x + w, y + 1);
    if (at) rect(INK, x, y - 4, x + at, y + 4);
}
static const char *text_of(u32 w, u32 at)     /* texto guardado num controle da Hotone */
{
    u32 h = w ? *(u32 *)(record(w) + at) : 0; return h ? (const char *)record(h) : "";
}
static void redraw(u32 w, int x0, int y0, int x1, int y1) { s16 r[4] = {(s16)x0, (s16)y0, (s16)x1, (s16)y1}; invalidate_rect(w, r); }
static u32 pages(u32 b) { u32 n = param_count(b, MODEL(b)) & 0xff; return n ? (n + 2) / 3 : 1; }

static void paint_slider(u8 *o, u32 k)
{
    u32 b = EDIT(6), md = MODEL(b), n = EDIT(13) * 3u + k;
    rect(0, 0, 0, 220, 170);
    if (b > 8 || n >= (param_count(b, md) & 0xff)) return;
    char t[24]; const char *s = param_name(b, md, n); u32 i = 0;  /* em maiusculas, menos 400Hz */
    for (; s && s[i] && i < 23; i++) t[i] = (s[0] > '9' && s[i] >= 'a' && s[i] <= 'z') ? (char)(s[i] - 32) : s[i];
    t[i] = 0;
    gui_font(F34); put(t, 0, 0, 215, 36, text_width(t) > 212 ? F30 : F34, GREY, 12);
    int v = *(int *)(o + 0x34), lo = *(int *)(o + 0x44), hi = *(int *)(o + 0x48);
    s = param_text(b, md, n, (u32)v);
    u32 cut = 0;                                                              /* numero grande, unidade pequena */
    for (i = 0; s && s[i] && i < 23; i++) t[i] = s[i];
    t[i] = 0;
    while (t[cut] == '-' || t[cut] == '+' || t[cut] == '.' || t[cut] == '/' || (t[cut] >= '0' && t[cut] <= '9')) cut++;
    if (cut && t[cut]) {
        char unit[24]; u32 j = 0, q = cut; while (t[q] == ' ') q++;
        for (; t[q]; ) unit[j++] = t[q++];
        unit[j] = 0; t[cut] = 0;
        gui_font(F80); int w = text_width(t);
        gui_font(F34); if (w + 6 + text_width(unit) <= 215) {
            put(t, 0, 36, 215, 116, F80, INK, 12); put(unit, w + 6, 69, 215, 103, F34, GREY, 12);
        } else { put(t, 0, 36, 215, 116, F60, INK, 12); gui_font(F60); w = text_width(t); put(unit, w + 5, 66, 218, 100, F34, GREY, 12); }
    } else {
        u32 f = F80; gui_font(f); if (text_width(t) > 212) { f = F60; gui_font(f); if (text_width(t) > 212) f = F42; }
        put(t, 0, 36, 215, 116, f, INK, 12);
    }
    ruler(0, 143, 206, v - lo, hi > lo ? hi - lo : 1);
}

/* o que o dedo pode tocar no fundo da tela de ajuste */
enum { Z_NONE, Z_PREV, Z_NAME, Z_NEXT, Z_UP, Z_DOWN, Z_CHAIN = 10, Z_TILE = 20, Z_OTHER = 99 };
#define PER_PAGE 12
static u32 list_pages(u32 b) { return (MODELS(b) + PER_PAGE - 1u) / PER_PAGE; }

/* os nove blocos na ordem do som; o que se ajusta agora fica na moldura */
static void paint_chain(void)
{
    rect(LINE, 20, 128, 779, 129);
    for (u32 b = 0; b < 9; b++) {
        u32 at = PLACE(b); if (at > 8) continue;
        int x = 20 + (int)at * 85, on = ON(b), sel = b == EDIT(6), lit = hot == Z_CHAIN + at;
        if (sel) { rect(INK, x - 2, 88, x + 81, 136); rect(0, x, 90, x + 79, 134); rect(LINE, x, 128, x + 79, 129); }
        put(names[b], x, 90, x + 79, 124, F34, lit ? WHITE : on ? INK : GREY, 14);
        if (on) rect(lamp(b), x + 12, 125, x + 67, 132);
    }
}

/* todos os modelos do bloco, 12 por vez */
static void paint_list(u32 b)
{
    char t[24]; u32 k = 0, total = MODELS(b), now = MODEL(b);
    for (; names[b][k] && k < 3; k++) t[k] = names[b][k];
    for (const char *s = ": MODELS"; *s; ) t[k++] = *s++;
    t[k] = 0; put(t, 200, 20, 600, 72, F42, INK, 14);
    for (u32 i = 0; i < PER_PAGE; i++) {
        u32 md = list_page * (u32)PER_PAGE + i; if (md >= total) break;
        int x = 20 + (int)(i % 2) * 352, y = 92 + (int)(i / 2) * 63, on = md == now, lit = hot == Z_TILE + i;
        const char *s = effect_name(b, md); u32 f = on ? F42 : F34;
        number(t, md + 1); put(t, x, y + 12, x + 36, y + 54, F34, on ? INK : GREY, 13);
        gui_font(f); if (text_width(s) > 288) f = on ? F34 : F30;
        put(s, x + 48, y + 12, x + 336, y + 54, f, lit ? WHITE : on ? INK : GREY, 12);
        if (on) rect(lit ? WHITE : INK, x, y + 56, x + 335, y + 60); else rect(lit ? WHITE : DIM, x, y + 57 - lit, x + 335, y + 58 + lit);
    }
    u32 n = list_pages(b); if (n < 2) return;
    if (list_page) chevron_up(762, 180, 22, -1, hot == Z_UP ? WHITE : GREY);
    if (list_page + 1u < n) chevron_up(762, 385, 22, 1, hot == Z_DOWN ? WHITE : GREY);
    number(t, list_page + 1u); k = 0; while (t[k]) k++;
    t[k++] = '/'; number(t + k, n); put(t, 724, 266, 799, 300, F34, GREY, 14);
}

static void paint_dialog(void)
{
    u32 b = EDIT(6); char t[12]; const s16 *dirty = (const s16 *)(record(seen_dialog) + 8);     /* parte pedida: x0 y0 x1 y1 */
    rect(0, 0, 0, 799, 479);
    if (b > 8) return;
    if (list_open) { paint_list(b); return; }
    if (dirty[1] < 137 && dirty[3] > 87) paint_chain();
    if (dirty[3] < 138) return;
    int on = ON(b); u32 k = 0;
    while (names[b][k] && k < 3) { t[k] = names[b][k]; k++; }
    t[k++] = ' '; t[k++] = 'O'; if (on) t[k++] = 'N'; else { t[k++] = 'F'; t[k++] = 'F'; }
    t[k] = 0;
    put(t, 20, 222, 166, 258, F34, on ? INK : GREY, 14);
    const char *s = effect_name(b, MODEL(b));
    u32 f = F80; gui_font(f); if (text_width(s) > 500) { f = F60; gui_font(f); if (text_width(s) > 500) f = F42; }
    put(s, 244, 132, 750, 222, f, INK, 14);
    if (MODELS(b) > 1) {
        put("TAP FOR ALL MODELS", 244, 222, 750, 258, F34, hot == Z_NAME ? WHITE : GREY, 14);
        chevron(222, 178, 22, -1, hot == Z_PREV ? WHITE : GREY); chevron(770, 178, 22, 1, hot == Z_NEXT ? WHITE : GREY);
    }
    u32 n = pages(b);
    if (n > 1) { number(t, EDIT(13) + 1u); k = 0; while (t[k]) k++; t[k++] = '/'; number(t + k, n); put(t, 712, 364, 799, 398, F34, GREY, 14); }
}

static void open_list(u32 d, int open)
{
    list_open = (u8)open; close_in = 0; zone = hot = 0; list_page = (u8)(MODEL(EDIT(6)) / PER_PAGE);
    for (u32 i = 1; ids[i]; i++) {
        u32 w = dialog_item(d, ids[i]);
        if (w) { if (open) window_hide(w); else window_show(w); }
    }
    invalidate(d);
}

/* escolhe pelo caminho da Hotone, com as travas e os avisos dela: marca a linha na lista escondida e avisa o dialogo */
static void choose_model(u32 md)
{
    u32 d = seen_dialog, list = dialog_item(d, 0x831);
    if (!list || md >= MODELS(EDIT(6))) return;
    *(u32 *)(record(list) + 0x98) = md;
    struct msg m = {NOTIFY, d, list, (void *)2}; adjust_original(&m);
}

static u8 zone_at(int x, int y)
{
    u32 b = EDIT(6); if (b > 8) return 0;
    if (list_open) {
        if (x >= 716) return y < 84 ? 0 : y < 276 ? (list_page ? Z_UP : 0) : list_page + 1u < list_pages(b) ? Z_DOWN : 0;
        if (y < 92 || y >= 470 || x < 12) return 0;
        u32 i = (u32)(y - 92) / 63 * 2 + (x >= 364);
        return list_page * (u32)PER_PAGE + i < MODELS(b) ? (u8)(Z_TILE + i) : 0;
    }
    if (y >= 82 && y < 138) return x < 20 || x > 784 ? 0 : (u8)(Z_CHAIN + (x - 20) / 85);
    if (y < 138 || y >= 264 || x < 190 || MODELS(b) < 2) return 0;
    return x < 290 ? Z_PREV : x < 700 ? Z_NAME : Z_NEXT;
}
static void light(u8 z)                       /* acende o que esta debaixo do dedo */
{
    if (z == Z_OTHER) z = 0;
    if (z == hot) return;
    int chain = (z ? z : hot) >= Z_CHAIN && !list_open; hot = z;
    if (list_open) invalidate(seen_dialog); else if (chain) redraw(seen_dialog, 0, 88, 799, 136); else redraw(seen_dialog, 190, 138, 799, 262);
}
static void touch_dialog(const struct touch *t)
{
    u8 z = t ? zone_at(t->x, t->y) : 0;
    if (t && t->pressed == 1) { if (!zone) zone = z ? z : Z_OTHER; light(z == zone ? z : 0); return; }
    u8 was = zone; zone = 0; light(0);
    if (!t || t->pressed || was != z || !z) return;
    u32 b = EDIT(6), total = MODELS(b), md = MODEL(b);
    if (z >= Z_TILE) { choose_model(list_page * (u32)PER_PAGE + z - Z_TILE); close_in = 2; }
    else if (z >= Z_CHAIN) { for (u32 k = 0; k < 9; k++) if (PLACE(k) == z - Z_CHAIN) EDIT(6) = (u8)k; }
    else if (z == Z_UP || z == Z_DOWN) { list_page = (u8)(list_page + (z == Z_DOWN ? 1 : -1)); invalidate(seen_dialog); }
    else if (z == Z_NAME) open_list(seen_dialog, 1);
    else choose_model(z == Z_NEXT ? (md + 1 < total ? md + 1 : 0) : md ? md - 1 : total - 1);
}

void adjust_window(struct msg *m)
{
    u8 *o = record(m->win); u32 id = *(u16 *)(o + 0x30);
    if (m->id == TOUCH && fresh) {                                            /* sem isto, soltar o dedo mexia no valor embaixo dele */
        const struct touch *t = m->data;
        if (!t || !t->pressed) fresh = 0;
        return;
    }
    /* 0x400 a 0x40b: a Hotone olha a posicao do dedo e manda o ajuste da regua (toque parado ou arrasto) ao dialogo,
       mesmo que a regua esteja escondida pela lista */
    if (m->win == seen_dialog && m->id >= 0x400 && m->id < 0x40c && (fresh || list_open)) return;
    if (m->win == seen_dialog) {
        if (m->id == PAINT) { paint_dialog(); return; }
        if (m->id == TOUCH) touch_dialog(m->data);
        ((void (*)(struct msg *))old)(m); return;
    }
    if (id >= 0x821 && id <= 0x823) {
        if (m->id == PAINT) { paint_slider(o, id - 0x821); return; }
        FW(void (*)(struct msg *), 0x1fe61)(m); return;
    }
    if (id == 0x801 && m->id == TOUCH && list_open) {                         /* BACK com a lista aberta so fecha a lista */
        const struct touch *t = m->data;
        if (t && !t->pressed) close_in = 1;
        return;
    }
    if (m->id == PAINT && id != 0x801 && id != 0x802) {
        u32 b = EDIT(6), touched = is_down(m->win) ? WHITE : GREY;
        rect(0, 0, 0, 130, 160);
        if (b > 8) return;
        if (id == 0x803) {
            int on = ON(b); u32 c = lamp(b);
            icon((const void *)(0x800a5c00u + 0x8b8u * b), 72, 62, 0, 4, c);
            if (on) rect(c, 4, 74, 67, 81); else rect(DIM, 4, 77, 67, 78);
        } else if (id == 0x804) chevron(30, 35, 13, -1, touched);
        else if (id == 0x805) chevron(27, 35, 13, 1, touched);
        else if (id == 0x806 && EDIT(13)) chevron(43, 40, 20, -1, touched);
        else if (id == 0x807 && EDIT(13) + 1u < pages(b)) chevron(43, 40, 20, 1, touched);
        return;
    }
    if (id == 0x811) FW(void (*)(struct msg *), 0x2b1ac)(m); else FW(void (*)(struct msg *), 0x419d)(m);
}

/* rotina do dialogo de ajuste no lugar da da Hotone: quando a tela nasce, troca o desenho antes da primeira pintura */
void adjust_dialog(struct msg *m)
{
    adjust_original(m);
    if (m->id != INIT) return;
    u32 d = m->win, me = (u32)adjust_window;
    u8 *o = record(d);
    old = *(u32 *)(o + 0x10); *(u32 *)(o + 0x10) = me;
    seen_dialog = d; drawn = ~0u; fresh = 4;
    for (u32 i = 0; ids[i]; i++) {
        u32 w = dialog_item(d, ids[i]);
        if (w) *(u32 *)(record(w) + 0x10) = me;
    }
    window_hide(dialog_item(d, 0x831));
    open_list(d, 0);
}

/* ------------------------------------------------ edicao: volume do preset e tempo ---- */
enum { L_BACK = 1, L_SAVE, L_LESS, L_MORE, L_SLOWER, L_FASTER, L_TAP, L_LEVEL, L_TEMPO };
static struct { u8 open, want, zone, hot, save; s16 level, bpm; } vol;       /* level e bpm: valor pedido, -1 = nenhum */
static const s16 keys[7][4] = {{20, 166, 0, 79}, {633, 779, 0, 79}, {20, 190, 326, 410}, {210, 380, 326, 410}, {420, 526, 326, 410}, {547, 653, 326, 410}, {674, 780, 326, 410}};

static int level_now(void) { return (LEVEL * 100 + 127) / 255; }
static int bpm_now(void) { int ms = TEMPO_MS, b = ms ? (60000 + ms / 2) / ms : 120; return b < 40 ? 40 : b > 250 ? 250 : b; }
static void digits(char *t, int v) { if (v > 99) { *t++ = (char)('0' + v / 100); v %= 100; *t++ = (char)('0' + v / 10); *t++ = (char)('0' + v % 10); *t = 0; } else number(t, (u32)v); }

static void paint_level(u32 w)
{
    char t[24]; const s16 *dirty = (const s16 *)(record(w) + 8);
    rect(0, 0, 0, 799, 479);
    if (dirty[1] < 84) put(text_of(dialog_item(EDIT_DIALOG, 0x811), 0x44), 170, 8, 630, 87, F34, INK, 14);
    for (int i = 0; i < 2 && dirty[1] < 312; i++) {
        int x = 20 + 400 * i, v = i ? bpm_now() : level_now();
        if (dirty[0] > x + 370 || dirty[2] < x) continue;
        put(i ? "TEMPO" : "PRESET LEVEL", x, 112, x + 360, 146, F34, GREY, 12);
        digits(t, v); put(t, x, 146, x + 260, 246, F100, INK, 12);
        if (i) { gui_font(F100); put("BPM", x + text_width(t) + 12, 200, 799, 234, F34, GREY, 12); }
        ruler(x, 284, 360, i ? v - 40 : v, i ? 210 : 100);
    }
    for (int i = 0; i < 7; i++) {
        const s16 *k = keys[i]; if (dirty[1] > k[3] || dirty[3] < k[2]) continue;
        int cx = (k[0] + k[1]) / 2; u32 on = vol.hot == i + 1, c = on ? WHITE : INK;
        rect(on ? WHITE : LINE, k[0], i < 2 ? 70 : 402, k[1] - 1, i < 2 ? 72 : 404);
        if (i == 0) put("< BACK", k[0], 14, k[1], 79, F34, c, 14);
        else if (i == 1) put("SAVE", k[0], 14, k[1], 79, F34, c, 14);
        else if (i == 6) put("TAP", k[0], 344, k[1], 392, F42, c, 14);
        else { rect(c, cx - 14, 367, cx + 13, 369); if (i % 2) rect(c, cx - 2, 354, cx, 382); }
    }
    if (dirty[3] < 420) return;
    for (u32 i = 0; i < sizeof t; i++) t[i] = 0;
    volume_str(t); put("KNOB", 20, 430, 100, 464, F34, GREY, 12); gui_font(F34); put(t, 28 + text_width("KNOB"), 426, 180, 468, F42, INK, 12);
    put("LEVEL IS SAVED IN THE PRESET. THE KNOB IS NOT.", 200, 432, 780, 462, F30, GREY, 13);
}
static u8 level_zone(int x, int y)
{
    for (int i = 0; i < 7; i++) if (x >= keys[i][0] - 10 && x < keys[i][1] + 10 && y >= keys[i][2] && y <= keys[i][3] + 14) return (u8)(i + 1);
    return y < 110 || y > 315 ? 0 : x < 400 ? L_LEVEL : L_TEMPO;
}
/* janela do 10o lugar da EDIT, que a v0.9.6 deixava fora da tela. Fechada, fica transparente sobre o VOL; aberta, cobre tudo. */
void level_window(struct msg *m)
{
    if (m->id == PAINT) { if (vol.open) paint_level(m->win); return; }
    if (m->id != TOUCH) { if (m->id != 0x11) FW(void (*)(struct msg *), 0x419d)(m); return; }
    const struct touch *t = m->data;
    if (!vol.open) {                                                          /* tocar no VOL abre */
        if (t && t->pressed == 1) vol.zone = 1; else { if (t && !t->pressed && vol.zone) vol.want = 1; vol.zone = 0; }
        return;
    }
    u8 z = t ? level_zone(t->x, t->y) : 0, was = vol.hot;
    if (t && t->pressed == 1) {
        if (!vol.zone) { vol.zone = z ? z : Z_OTHER; if (z == L_TAP) tap_tempo(); }          /* TAP conta quando o dedo encosta */
        if (vol.zone == L_LEVEL || vol.zone == L_TEMPO) {
            int v = t->x - (vol.zone == L_LEVEL ? 20 : 420); v = v < 0 ? 0 : v > 359 ? 359 : v;
            if (vol.zone == L_LEVEL) vol.level = (s16)((v * 100 + 180) / 359); else vol.bpm = (s16)(40 + (v * 210 + 180) / 359);
        }
        vol.hot = z == vol.zone && z < L_LEVEL ? z : 0;
    } else {
        int hit = t && !t->pressed && z == vol.zone ? z : 0, step = z == L_MORE || z == L_FASTER ? 1 : -1; vol.zone = vol.hot = 0;
        if (hit == L_BACK) vol.want = 0;
        else if (hit == L_SAVE) vol.save = 1;
        else if (hit == L_LESS || hit == L_MORE) { int v = level_now() + step; if (v >= 0 && v <= 100) vol.level = (s16)v; }
        else if (hit == L_SLOWER || hit == L_FASTER) { int v = bpm_now() + step; if (v >= 40 && v <= 250) vol.bpm = (s16)v; }
    }
    for (int i = 0; i < 2; i++) { u8 k = i ? vol.hot : was; if (was != vol.hot && k) redraw(m->win, keys[k - 1][0], keys[k - 1][2], keys[k - 1][1], keys[k - 1][3]); }
}
void edit_dialog(struct msg *m)
{
    if (m->id >= 0x400 && m->id < 0x40c && vol.open) return;                  /* gesto nos cartoes, que estao cobertos */
    edit_original(m);
    if (m->id != INIT) return;
    vol.open = vol.want = vol.zone = vol.hot = vol.save = 0;
    u32 w = dialog_item(m->win, 0x80c); if (w) *(u32 *)(record(w) + 0x10) = (u32)level_window;
}
static void level_tick(u32 d)
{
    static u32 seen[3]; static int seen_bpm; u32 w = dialog_item(d, 0x80c); if (!w) return;
    if (vol.want != vol.open) {
        u8 *flags = record(w) + 0x28; vol.open = vol.want; vol.zone = vol.hot = 0; vol.level = vol.bpm = -1;
        if (vol.open) { *flags &= (u8)~1; set_window(w, 0, 0, 800, 480); to_top(w); } else { *flags |= 1; set_window(w, 632, 228, 148, 126); }
        if (FS_CARD) { if (vol.open) window_hide(FS_CARD); else window_show(FS_CARD); }
        invalidate(w); if (!vol.open) invalidate(d);
    }
    if (!vol.open) { int b = bpm_now(); if (b != seen_bpm) { seen_bpm = b; redraw(d, 624, 326, 799, 358); } return; }
    if (vol.save) { vol.save = 0; struct msg m = {NOTIFY, d, dialog_item(d, 0x802), (void *)2}; edit_original(&m); return; }
    if (vol.level >= 0) { u32 v = ((u32)vol.level * 255 + 50) / 100; vol.level = -1; if (v != LEVEL) set_level(v); }
    if (vol.bpm >= 0) { int b = vol.bpm; vol.bpm = -1; if (b != bpm_now()) set_tempo((60000 + (u32)b / 2) / (u32)b); }
    char t[24]; for (u32 i = 0; i < sizeof t; i++) t[i] = 0;
    volume_str(t); u32 now[3] = {(u32)level_now(), (u32)bpm_now(), (u32)t[0] | (u32)t[1] << 8 | (u32)t[2] << 16};
    static const s16 part[3][4] = {{18, 146, 392, 300}, {418, 146, 799, 300}, {20, 424, 190, 470}};
    for (int i = 0; i < 3; i++) if (seen[i] != now[i]) { seen[i] = now[i]; invalidate_rect(w, part[i]); }
}

/* ---------------------------------------------------- edicao: som do IN ao OUT ---- */
/* depois do fundo original */
void edit_background(u32 a, u32 b, u32 c, u32 d)
{
    FW(void (*)(u32, u32, u32, u32), 0x800a57f2)(a, b, c, d);
    char t[8];
    put("IN", 2, 162, 24, 182, F20, GREY, 12); rect(LINE, 2, 183, 23, 185);
    for (int i = 0; i < 4; i++) { chevron(171 + 153 * i, 184, 5, 1, INK); chevron(171 + 153 * i, 324, 5, 1, INK); }
    chevron(17, 324, 5, 1, INK);
    put("OUT", 652, 278, 700, 298, F20, GREY, 12);
    digits(t, bpm_now()); gui_font(F30); int w = text_width(t);               /* o VOL agora abre uma tela: traco de botao */
    put(t, 652, 327, 720, 357, F30, INK, 12); put("BPM", 652 + w + 7, 327, 779, 357, F30, GREY, 12);
    rect(LINE, 632, 354, 779, 356);
}
/* cartoes FS1 e FS2: a dica do gesto que soma o bloco ao grupo */
void fs_card(struct msg *m)
{
    FW(void (*)(struct msg *), 0x800afbe0)(m);
    if (m->id != PAINT) return;
    put("HOLD: ADD", 4, 83, 128, 103, F20, GREY, 14); put("HOLD: ADD", 132, 83, 256, 103, F20, GREY, 14);
}
/* arruma os cartoes de baixo a cada volta; com a tela do volume aberta nao ha o que arrumar */
void edit_cards(u32 d) { if (!vol.open) FW(void (*)(u32), 0x800afa3c)(d); }

/* entra no lugar da rotina periodica da edicao */
u32 edit_tick(void)
{
    u32 r = old_edit_tick(), d = DIALOG;
    if (get_state() == 2 && !EDIT(2) && EDIT_DIALOG) level_tick(EDIT_DIALOG);
    if (get_state() == 2 && !EDIT(2) && EDIT_DIALOG) {                         /* tirar ou por o bloco num footswitch muda a cor do botao de ligar */
        static u32 was; u32 is = 0;
        for (u32 b = 0; b < 9; b++) is = is << 2 | (TARGETS(b) & 3);
        u32 w = is != was ? dialog_item(EDIT_DIALOG, 0x80d) : 0; was = is; if (w) invalidate(w);
    }
    if (get_state() != 2 || EDIT(2) != 1 || !d || d != seen_dialog) return r;
    if (fresh && !B32(0x200131c4)) fresh--;                                   /* ja sem dedo na tela */
    if (close_in && !--close_in) open_list(d, 0);
    u32 b = EDIT(6);
    if (b < 9 && EDIT(13) >= pages(b)) EDIT(13) = 0;                          /* o modelo novo pode ter menos paginas */
    u32 key = b << 24 | (u32)MODEL(b) << 8 | (u32)EDIT(13) << 1 | (ON(b) != 0);
    if (b > 8) return r;
    for (u32 k = 0; k < 9; k++) key = key * 31 + PLACE(k) * 2u + (ON(k) != 0);
    if (key != drawn) { drawn = key; invalidate(d); FW(void (*)(u32), 0x32992)(d); }
    for (u32 k = 0; k < 3; k++) {
        u32 w = dialog_item(d, 0x821 + (int)k); if (!w) continue;
        u32 v = *(u32 *)(record(w) + 0x34) ^ key << 12;
        if (v != drawn_slider[k]) { drawn_slider[k] = v; invalidate(w); }
    }
    return r;
}

/* ------------------------------------------------------ cores e BPM (V3) ---- */
/* botao de texto com risco embaixo: parado, letra clara e risco de cinza escuro; tocado, tudo branco */
void text_button(const char *s, int x0, int x1, int y0, int y1, u32 c)
{
    int on = c != GREY;
    FW(void (*)(const char *, int, int, u32, u32), 0x800a4d36)(s, (x0 + x1) / 2, (y0 + y1) / 2, F34, on ? c : INK);
    rect(on ? c : LINE, x0, y1 - 9, x1, y1 - 7);
}
/* o mesmo nos botoes da Hotone (BACK, SAVE...): entra entre a letra e o risco; r5 = topo do risco, r0 = cor da letra ja virada */
u32 underline(u32 c) { return c == BGR(INK) ? BGR(LINE) : c; }
__attribute__((naked)) void button_line(void)
{
    __asm__("add.w r9, r5, #2\n push {r3, lr}\n bl underline\n movw r1, #0x15e3\n movt r1, #1\n blx r1\n pop {r3, pc}");
}
/* itens do MENU: a mesma regra */
void menu_text(const char *s, int cx, int cy, u32 font, u32 c) { FW(void (*)(const char *, int, int, u32, u32), 0x800a4d36)(s, cx, cy, font, c == GREY ? INK : c); }
void menu_line(u32 c) { gui_color(c == BGR(GREY) ? BGR(LINE) : c); }
/* icone da tela de tocar: [sp, 8] tem um bit por bloco que responde a um footswitch, r6 e o bloco */
__attribute__((naked)) void play_icon(void)
{
    __asm__("ldr r3, [sp, #8]\n lsrs r3, r6\n lsls r3, r3, #31\n movw r12, #0xc7b7\n movt r12, #0xc6\n"
            "it ne\n ldrne r12, =0xefbe73\n bx lr\n .ltorg");
}
__attribute__((naked)) void play_bar(void)                                    /* a barra embaixo dele, com a cor ja virada */
{
    __asm__("ldr r0, [sp, #8]\n lsrs r0, r6\n lsls r0, r0, #31\n movw r0, #0xc7c6\n movt r0, #0xb7\n"
            "it ne\n ldrne r0, =0x73beef\n bx lr\n .ltorg");
}
/* EDIT: icone, barra e botao de ligar */
u32 edit_light(u32 b) { return b < 9 ? lamp(b) : INK; }
u32 edit_light_bgr(u32 b) { return BGR(edit_light(b)); }
__attribute__((naked)) void edit_icon(void) { __asm__("mov r0, r5\n b.w edit_light"); }
__attribute__((naked)) void edit_bar(void) { __asm__("mov r0, r5\n b.w edit_light_bgr"); }
u32 power_light(u32 state) { return state == '1' ? edit_light(FW(u32 (*)(void), 0x800af788)()) : GREY; }   /* 0x800af788 = bloco na moldura */
__attribute__((naked)) void edit_power(void) { __asm__("push {r1, r2, r3, lr}\n mov r0, r5\n bl power_light\n pop {r1, r2, r3, pc}"); }

/* BPM da tela de tocar: risco de botao, branco enquanto o dedo esta nele */
void bpm_line(void) { int on = B8(0x800aed84) && B8(0x800aed85) == 10; rect(on ? WHITE : LINE, 637, 120, 779, 122); }
__attribute__((naked)) void bpm_label(void)
{
    __asm__("push {r0, r1, r2, r3, r4, lr}\n bl bpm_line\n pop {r0, r1, r2, r3, r4, lr}\n ldr.w r12, =0x800a4cd1\n bx r12\n .ltorg");
}
/* onde o dedo caiu (r1 = y, r2 = x): o BPM passa a ser a zona 10, que a v0.9.6 ja usa no TAP TEMPO do menu */
__attribute__((naked)) void bpm_zone(void)
{
    __asm__("sub.w r0, r1, #86\n cmp r0, #44\n bhs 1f\n cmp.w r2, #620\n blt 1f\n movs r0, #10\n ldr.w r12, =0x800ae9bb\n bx r12\n"
            "1: ldr.w r12, =0x800aea45\n bx r12\n .ltorg");
}

/* ------------------------------------------------------ controles rapidos (V4) ---- */
#define PLAY_WIN  B32(0x800a4a84)
#define FINGER    B8(0x800aed84)
#define ZONE      B8(0x800aed85)
#define PRESSED_AT B32(0x800aed88)
#define NOW       B32(0x20008ca4)            /* ms */
#define PLAY_MODE B8(0x800aed80)             /* 0 = tocar, 1 = menu, 2 = presets */
#define LOCKED    B8(0x800aed81)
#define GO_TO     B8(0x800aed8c)             /* a tela de tocar abre a tela com este numero */
#define EXP_DIALOG B32(0x20005b68)
#define exp_original FW(void (*)(struct msg *), 0x45024)
#define QUICK(i, k) B16(0x20008bf6u + 6 * (k) + 2 * (i))   /* k: 0 bloco, 1 modelo, 2 parametro */
#define param_low  FW(int (*)(u32, u32, u32), 0x141d0)
#define param_high FW(int (*)(u32, u32, u32), 0x14300)
#define param_get  FW(void (*)(u32, u32, u32, u16 *), 0x14110)
#define param_set  FW(void (*)(u32, u32, u32, u32), 0x2871c)     /* a mesma que a tela de ajuste da Hotone usa */
enum { HOLD_MS = 600, Q_TOP = 212, Q_CLOSE = 4, Q_CHOOSE = 5, Q_NONE = 9, Q_LEVEL = 0xc, Q_TEMPO = 0xd };
struct quick { u32 block, model, par; int val, lo, hi; };        /* hi <= lo: nada configurado */
static struct { u8 open, finger, zone, hot, drag, go; s16 x0; int want[3]; } q;
static u8 exp_page;

static int quick_shown(void) { return q.open && !PLAY_MODE && !LOCKED; }
static struct quick quick_read(int i)
{
    struct quick r = {QUICK(i, 0), 0, QUICK(i, 2), 0, 0, 0};
    if (r.block == Q_LEVEL) { r.val = level_now(); r.hi = 100; }
    else if (r.block == Q_TEMPO) { r.val = bpm_now(); r.lo = 40; r.hi = 250; }
    else if (r.block < 9) {
        r.model = MODEL(r.block);
        if (r.par < (param_count(r.block, r.model) & 0xff)) {
            u16 v = 0; param_get(r.block, r.model, r.par, &v); r.val = v;
            r.lo = param_low(r.block, r.model, r.par); r.hi = param_high(r.block, r.model, r.par);
        }
    }
    return r;
}
static int quick_x(int i) { return 20 + 260 * i; }
static void quick_paint(int i)
{
    struct quick r = quick_read(i); char t[28], unit[12]; u32 k = 0, n = 0; int x = quick_x(i);
    const char *s = r.block == Q_LEVEL ? "PRESET LEVEL" : r.block == Q_TEMPO ? "TEMPO" : r.hi > r.lo ? param_name(r.block, r.model, r.par) : "NOT SET";
    if (r.block < 9 && r.hi > r.lo) { for (; k < 3 && names[r.block][k]; k++) t[k] = names[r.block][k]; t[k++] = ' '; }
    for (u32 j = 0; s && s[j] && k < sizeof t - 1; j++) t[k++] = (s[0] > '9' && s[j] >= 'a' && s[j] <= 'z') ? (char)(s[j] - 32) : s[j];
    t[k] = 0; u32 f = F34; gui_font(f); if (text_width(t) > 244) { f = F30; gui_font(f); if (text_width(t) > 244) f = F20; }
    put(t, x, 218, x + 250, 252, f, GREY, 12);
    if (r.hi <= r.lo) { rect(DIM, x, 372, x + 239, 373); return; }
    if (r.block < 9) { s = param_text(r.block, r.model, r.par, (u32)r.val); for (k = 0; s && s[k] && k < sizeof t - 1; k++) t[k] = s[k]; t[k] = 0; }
    else digits(t, r.val);
    unit[0] = 0; k = 0;                                                       /* numero grande, unidade pequena */
    while (t[k] == '-' || t[k] == '+' || t[k] == '.' || t[k] == '/' || (t[k] >= '0' && t[k] <= '9')) k++;
    if (k && t[k]) { u32 j = k; while (t[j] == ' ') j++; while (t[j] && n < sizeof unit - 1) unit[n++] = t[j++]; unit[n] = 0; t[k] = 0; }
    if (r.block == Q_TEMPO) { unit[0] = 'B'; unit[1] = 'P'; unit[2] = 'M'; unit[3] = 0; }
    static const u32 size[] = {F100, F80, F60, F42, F34}; static const u8 low[] = {54, 46, 42, 38, 33}; u32 z = 0; int w, u;
    gui_font(F34); u = unit[0] ? text_width(unit) + 8 : 0;
    for (;; z++) { gui_font(size[z]); w = text_width(t); if (w + u <= 244 || z == 4) break; }
    put(t, x, 248, x + 250, 348, size[z], INK, 12);
    if (u) put(unit, x + w + 8, 248 + low[z], x + 250, 282 + low[z], F34, GREY, 12);
    ruler(x, 372, 240, r.val - r.lo, r.hi - r.lo);
}
/* depois da tela de tocar original */
void play_paint(void)
{
    FW(void (*)(void), 0x800adffe)();
    if (PLAY_MODE || LOCKED || !PLAY_WIN) return;
    const s16 *dirty = (const s16 *)(record(PLAY_WIN) + 8);
    if (dirty[3] < 200) return;
    if (!q.open) { put("HOLD FOR QUICK CONTROLS", 200, 202, 600, 224, F20, GREY, 14); return; }
    rect(0, 0, Q_TOP, 799, 479);
    for (int i = 0; i < 3; i++) if (dirty[0] <= quick_x(i) + 255 && dirty[2] >= quick_x(i) && dirty[1] < 390) quick_paint(i);
    text_button("CLOSE", 20, 259, 404, 479, q.hot == Q_CLOSE ? WHITE : GREY);
    text_button("CHOOSE >", 540, 779, 404, 479, q.hot == Q_CHOOSE ? WHITE : GREY);
}
static u8 quick_zone(int x, int y)
{
    if (y < Q_TOP) return Q_NONE;
    if (y >= 404) return x < 270 ? Q_CLOSE : x >= 530 ? Q_CHOOSE : Q_NONE;
    return (u8)(x < 270 ? 1 : x < 530 ? 2 : 3);
}
static void quick_light(u8 z)
{
    if (z == q.hot) return;
    u8 k = z ? z : q.hot; q.hot = z; redraw(PLAY_WIN, k == Q_CLOSE ? 20 : 540, 404, k == Q_CLOSE ? 259 : 779, 479);
}
void play_touch(const struct touch *t)
{
    if (!quick_shown() || (!q.finger && (FINGER || !t || !t->pressed || t->y < Q_TOP))) {
        if (q.finger) { q.finger = 0; q.hot = 0; }
        FW(void (*)(const struct touch *), 0x800ae928)(t); return;
    }
    if (!t) { q.finger = 0; quick_light(0); return; }
    u8 z = quick_zone(t->x, t->y); int i = q.zone - 1;
    if (t->pressed) {
        if (!q.finger) { q.finger = 1; q.zone = z; q.x0 = (s16)t->x; q.drag = 0; i = z - 1; }
        if (q.zone == Q_CLOSE || q.zone == Q_CHOOSE) quick_light(z == q.zone ? z : 0);
        else if (i < 3) {
            int d = t->x - q.x0; if (d > 8 || d < -8) q.drag = 1;
            if (q.drag) {
                struct quick r = quick_read(i); int a = t->x - quick_x(i); a = a < 0 ? 0 : a > 239 ? 239 : a;
                if (r.hi > r.lo) q.want[i] = r.lo + (a * (r.hi - r.lo) + 119) / 239 + 1;
            }
        }
        return;
    }
    q.finger = 0; quick_light(0);
    if (z != q.zone) return;
    if (z == Q_CLOSE) { q.open = 0; invalidate(PLAY_WIN); }
    else if (z == Q_CHOOSE) q.go = 1;
    else if (i < 3 && !q.drag) {                                              /* toque parado: metade esquerda -1, direita +1, como no ajuste */
        struct quick r = quick_read(i); if (r.hi <= r.lo) return;
        int v = r.hi - r.lo == 1 ? r.lo + r.hi - r.val : r.val + (t->x < quick_x(i) + 120 ? -1 : 1);
        if (v >= r.lo && v <= r.hi) q.want[i] = v + 1;
    }
}
/* a cada volta, na tela de tocar */
void play_tick(void)
{
    static u32 seen[3];
    FW(void (*)(void), 0x800aec1e)();
    if (!PLAY_WIN) return;
    if (FINGER && ZONE == 7 && !PLAY_MODE && !LOCKED && NOW - PRESSED_AT >= HOLD_MS) {     /* segurou o nome; zona 0: soltar nao faz mais nada */
        ZONE = 0; q.open ^= 1; q.finger = q.hot = 0; invalidate(PLAY_WIN);
    }
    if (!quick_shown()) { for (int i = 0; i < 3; i++) q.want[i] = 0; q.go = 0; return; }
    if (q.go) { q.go = 0; exp_page = 1; GO_TO = B8(0x800aee2d); return; }     /* o mesmo caminho do EXP PEDAL do menu */
    for (int i = 0; i < 3; i++) {
        struct quick r = quick_read(i);
        if (q.want[i]) {
            int v = q.want[i] - 1; q.want[i] = 0;
            if (r.hi > r.lo && v != r.val && v >= r.lo && v <= r.hi) {
                if (r.block == Q_LEVEL) set_level(((u32)v * 255 + 50) / 100);
                else if (r.block == Q_TEMPO) set_tempo((60000 + (u32)v / 2) / (u32)v);
                else param_set(r.block, r.model, r.par, (u32)v);
                r = quick_read(i);
            }
        }
        u32 key = (r.block << 24 | r.model << 12 | r.par << 4) * 31 + (u32)r.val * 2 + 1;
        if (key != seen[i]) { seen[i] = key; redraw(PLAY_WIN, quick_x(i), Q_TOP, quick_x(i) + 255, 390); }
    }
}
/* EXP PEDAL aberta pelo CHOOSE: ja entra em Quick Access Para */
u32 exp_tick(void)
{
    u32 r = FW(u32 (*)(void), 0x57b4)();
    if (exp_page && get_state() == 7 && EXP_DIALOG) {
        u32 d = EXP_DIALOG, list = dialog_item(d, 0x830); exp_page = 0;
        if (list) {
            *(s16 *)(record(list) + 0x90) = 1; invalidate(list); B8(0x20005b54) = 1;       /* o toque tambem levanta este aviso */
            struct msg m = {NOTIFY, d, list, (void *)2}; exp_original(&m);
        }
    }
    return r;
}
