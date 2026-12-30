/* Remap Machine: the screens that v0.9.6 still drew the old way (drum, EXP, global, save, tuner, looper, reset,
   calibrate, lock, move block, notice and knob volume). Included by machine.c.

   Each old dialog stays alive under a single window that covers the whole screen: the dialog keeps the original
   behaviour, the cover draws and takes the touches, and hands them over as the messages the dialog already knows. */

#define HW        0x20008700u                                  /* Settings and preset in memory */
#define HW16(o)   B16(HW + (o))
#define LANGUAGE  HW16(0x2b6)                                  /* 0 = English */
#define load_string FW(const char *(*)(u32), 0x1bcdc)
#define widget_call FW(void (*)(u32, const struct msg *), 0x33a94)
#define create_child FW(u32 (*)(int, int, int, int, u32, u32, u32, int), 0x31eb4)
#define param_name FW(const char *(*)(u32, u32, u32), 0x14fa0)
#define param_value FW(const char *(*)(u32, u32, u32, u32), 0x150f4)
enum { MSG_DELETE = 11, MSG_INIT = 0x1d, MSG_NOTIFY = 0x26, MSG_KNOB = 0x400 };
enum { S_NONE, S_POSITION, S_NOTICE, S_SAVE, S_TUNER, S_DRUM, S_LOOPER, S_EXP, S_GLOBAL, S_RESET, S_CALIBRATE, S_LOCK = 13 };     /* From 3 on, the number of the state */

/* ---- Controls ---- */
enum { C_KEY, C_TEXT, C_GLASS, C_TILE, C_RULE, C_CURVE, C_BLOCK, C_TWO, C_ART, C_BAR, C_RAIL, C_PAD, C_HOLD, C_CARET, C_NOTHING };
enum { TAP, DRAG, PRESS, RELEASE };
#define FACE  0xF3EEE1
#define AMBER 0xF7BE59
#define TRACK 0x2B2820
struct control_box { u8 kind, st, font, icon, id, arg, drag, align; s16 x, y, w, h; int v; const char *a, *b; u32 tint; };
struct cover {
    u32 win, dlg, stock, screen, hash[72]; s16 box[72][4], ox, oy; u8 count, prev, down, id, arg, moved, half; s16 x0, y0; int from;
    struct control_box c[72]; char pool[1600]; u16 used;
} covers[2];                                                   /* 0 = the screen, 1 = a notice on top of it */
static struct cover *C;

static const char *keep(const char *s) {                       /* Copies a text that may change or move */
    char *p = C->pool + C->used; int n = 0; while (s && s[n] && n < 60 && C->used + n < 1590) { p[n] = s[n] == '\n' ? ' ' : s[n]; n++; }
    p[n] = 0; C->used = (u16)(C->used + n + 1); return p;
}
static const char *join(const char *a, const char *b, const char *c) { char *p = C->pool + C->used; keep(a); C->used--; keep(b); C->used--; keep(c); return p; }
static const char *number(int v) { char t[12]; int_to_str((u32)v, t); return keep(t); }
static struct control_box *add(int kind, int x, int y, int w, int h) {
    struct control_box *q = &C->c[C->count < 71 ? C->count++ : 71]; for (u32 i = 0; i < sizeof *q; i++) ((u8 *)q)[i] = 0;
    q->kind = (u8)kind; q->x = (s16)x; q->y = (s16)y; q->w = (s16)w; q->h = (s16)h; return q;
}
static struct control_box *act_on(struct control_box *q, int id, int arg) { q->id = (u8)id; q->arg = (u8)arg; return q; }
static struct control_box *touch_key(int x, int y, int w, int h, const char *s, int font, int st, int id, int arg) {
    struct control_box *q = act_on(add(C_KEY, x, y, w, h), id, arg); q->a = s; q->font = (u8)font; q->st = (u8)st; return q;
}
static void key_icon(int x, int y, int w, int h, int c, int id, int arg) { touch_key(x, y, w, h, "", T25, K, id, arg)->icon = (u8)c; }
/* align: 0 = starts at x, 1 = centred in w, 2 = ends at x + w; cy = middle of the capitals */
static struct control_box *text(int x, int cy, int w, const char *s, int font, u32 color, int align) {
    struct control_box *q = add(C_TEXT, x, cy - faces[font].cap, w, 2 * faces[font].cap); q->a = s; q->font = (u8)font; q->tint = color; q->align = (u8)align; return q;
}
static void pane(int x, int y, int w, int h) { add(C_GLASS, x, y, w, h); }
static struct control_box *tile(int x, int y, int w, int h, const char *label, const char *value, int font, int id, int arg) {
    struct control_box *q = act_on(add(C_TILE, x, y, w, h), id, arg); q->a = label; q->b = value; q->font = (u8)font; q->align = 1; return q;
}
static struct control_box *rule(int kind, int x, int y, int w, int h, const char *label, const char *value, int v, int lo, int hi, int id, int arg) {
    struct control_box *q = act_on(add(kind, x, y, w, h), id, arg); q->a = label; q->b = value; q->drag = 1; q->align = 1; q->v = hi > lo ? (v < lo ? 0 : v > hi ? 1000 : (v - lo) * 1000 / (hi - lo)) : 0; return q;
}
static void two(int x, int y, int w, int h, const char *label, const char *value, int on, int id, int arg) {
    struct control_box *q = act_on(add(C_TWO, x, y, w, h), id, arg); q->a = label; q->b = value; q->st = on ? ONK : OFFK;
}
static struct control_box *art(u32 bitmap, int x, int y, int w, int h) { struct control_box *q = add(C_ART, x, y, w, h); q->tint = bitmap; return q; }
static void title(const char *s, int back) { if (back) touch_key(24, 14, 128, 54, "BACK", T25, K, 1, 0)->icon = LEFT24; text(160, 41, 480, s, T32, INK, 1); }

static void number_and_unit(const char *s, char *n, char *u) {
    int i = 0, k = 0; while (*s == ' ') s++;
    if ((*s >= '0' && *s <= '9') || *s == '-' || *s == '+' || *s == '.') while (*s && *s != ' ' && !(*s >= 'A' && *s <= 'z') && *s != '%') { if (i < 11) n[i++] = *s; s++; }
    else { while (*s && i < 30) n[i++] = *s++; }
    while (*s == ' ') s++;
    while (*s && k < 7) u[k++] = *s++;
    n[i] = u[k] = 0;
}
/* Value and unit, together between x and x + w */
static void amount(const char *s, int x, int cy, int w, int f, int align, u32 color, u32 dim) {
    char n[32], u[8]; number_and_unit(s, n, u); int g = f + 3 > T21 ? T21 : f + 3; if (faces[g].cap > 18) g = T25;
    int uw = u[0] ? width(u, g) + 6 : 0; f = fit(n, f, T18, w - uw); int all = width(n, f) + uw, at = align == 1 ? x + (w - all) / 2 : align ? x + w - all : x;
    at = put(n, at, cy, f, color); if (uw) put(u, at + 6, cy + (faces[f].cap - faces[g].cap) / 2, g, dim);
}

static void draw_box(const struct control_box *q, int dn) {
    int x = q->x, y = q->y, w = q->w, h = q->h, st = q->st, c = SINK * dn, cx = x + w / 2; u32 color = text_ink[st]; char t[64];
    copy(t, q->a ? q->a : "", 60);
    switch (q->kind) {
    case C_TEXT: { int f = q->font >= T190 ? q->font : fit(t, q->font, T18, w), tw = width(t, f); put(t, q->align == 1 ? cx - tw / 2 : q->align == 2 ? x + w - tw : x, q->align == 3 ? y + h / 2 : y + faces[q->font].cap + c, f, q->tint); break; }
    case C_GLASS: glass(x, y, w, h); break;
    case C_KEY: {
        int cy = y + h / 2 + c, arrow = q->icon >= LEFT24 && q->icon <= RIGHT36, room = w - (arrow ? 44 : 14); cap(st, x, y, w, h, dn);
        if (!t[0]) { icon(q->icon, cx, cy, color); if (q->align) icon(q->icon, cx + 12, cy, color); break; }
        int f = fit(t, q->font, T18, room), tw = width(t, f), left = q->icon == LEFT24 || q->icon == LEFT36, big = q->icon >= LEFT36 ? 30 : 25, at = cx - (tw + (arrow ? big : 0)) / 2;
        if (q->b) { put(q->b, x + 18, cy, T22, color); at = x + 62; if (width(t, f) > w - 76) f = fit(t, f, T18, w - 76); }
        if (arrow && left) { icon(q->icon, at + 7, cy, color); at += big; }
        at = put(t, at, cy, f, color); if (arrow && !left) icon(q->icon, at + big - 8, cy, color); break;
    }
    case C_TILE: {
        int tall = h > 110, cy = y + c; cap(K, x, y, w, h, dn); mid(t, cx, cy + (tall ? h * 4 / 25 + 16 : 23), fit(t, T22, T18, w - 16), INK);
        cy += tall ? h * 21 / 50 + 26 : 64; icon(LEFT24, x + 20, cy, INK); icon(RIGHT24, x + w - 20, cy, INK);
        copy(t, q->b, 40); int dot = q->tint ? 34 : 0, f = fit(t, q->font, T18, w - 66 - dot), tw = width(t, f), at = cx - (tw + dot) / 2;
        if (dot) { ink(INK); fill_round(at, cy - 12, at + 23, cy + 11, 11); ink(q->tint - 1); fill_round(at + 3, cy - 9, at + 20, cy + 8, 8); }
        put(t, at + dot, cy, f, INK); break;
    }
    case C_RULE: {
        int small = h < 110, p = x + 37 + (w - 74) * q->v / 1000, cy; cap(K, x, y, w, h, 0);
        if (small) { cy = y + 47; put(t, x + 16, y + 15, T22, INK); amount(q->b, x + w - 126, y + 15, 110, T25, 2, INK, INK); }
        else {
            int vh = h - 88 > 96 ? 96 : h - 88; cy = y + 7 + vh + (h - vh - 9) / 2; sized(P_INSET, x + 11, y + 11, w - 22, vh + 2);
            if (vh > 80) {
                mid(t, cx, y + 29, fit(t, T22, T18, w - 34), DIM); amount(q->b, x + 18, y + 70, w - 36, T50, 1, CREAM, DIM); ink(INK);
                for (int k = 0; k <= 10; k++) { int a = x + 36 + (w - 74) * k / 10; fill_rect(a, y + (k % 5 ? 126 : 118), a + 1, y + 135); }
                sign(x + 26, y + h - 26, 0); sign(x + w - 27, y + h - 26, 1);
            } else { put(t, x + 23, y + 11 + vh / 2, fit(t, T22, T18, w - 130), DIM); amount(q->b, x + w - 118, y + 11 + vh / 2, 96, T32, 2, CREAM, DIM); }
        }
        sized(P_TRACKF, x + 16, cy - 8, w - 32, 0); ink(CREAM); if (p > x + 46) fill_round(x + 20, cy - 4, p - 14, cy + 3, 3);
        draw_bitmap(small ? grip_small[dn] : grip[dn], small ? p - 27 : p - 27, small ? cy - 17 : cy - 25); break;
    }
    case C_CURVE: {
        int top = y + 110, run = h - 142, p = top + run * (1000 - q->v) / 1000; cap(K, x, y, w, h, 0); sized(P_INSET, x + 11, y + 11, w - 22, 74);
        mid(t, cx, y + 27, T22, DIM); amount(q->b, x + 14, y + 57, w - 28, T32, 1, CREAM, DIM); ink(INK);
        for (int k = 0; k <= 10; k++) { int a = top + run * k / 10, l = k % 5 ? 10 : 18; fill_rect(cx - 24 - l, a, cx - 25, a + 1); fill_rect(cx + 24, a, cx + 23 + l, a + 1); }
        ink(TRACK); fill_round(cx - 8, top - 12, cx + 7, top + run + 11, 8); draw_bitmap(grip_flat[dn], cx - 32, p - 20); break;
    }
    case C_BLOCK: cap(st, x, y, w, h, dn); small_icon('A' + q->icon, cx, y + 32 + c, color); mid(block_names[q->icon], cx, y + 65 + c, T21, color); break;
    case C_TWO: cap(st, x, y, w, h, dn); mid(t, cx, y + h / 2 - 20 + c, fit(t, T22, T18, w - 12), color); copy(t, q->b, 20); mid(t, cx, y + h / 2 + 18 + c, T38, color); break;
    case C_ART: draw_bitmap(q->tint, x, y + c); break;
    case C_BAR: {                                              /* Outline with the part already gone; icon = 1: only the marker */
        ink(CREAM); fill_round(x, y, x + w - 1, y + h - 1, h / 2); ink(GLASS); fill_round(x + 3, y + 3, x + w - 4, y + h - 4, h / 2 - 3); int run = w - 14, e = x + 7 + run * q->v / 1000;
        ink(q->tint); if (q->icon) { if (q->v >= 0) { int a = x + 7 + (run - 48) * q->v / 1000; fill_round(a, y + 7, a + 47, y + h - 8, (h - 16) / 2); } }
        else if (e > x + 7 + h - 14) fill_round(x + 7, y + 7, e, y + h - 8, (h - 16) / 2);
        else if (q->v > 0) fill_rect(x + 7 + h / 4, y + 10, x + 11 + h / 4, y + h - 11);
        break;
    }
    case C_HOLD: ink(INK); fill_round(x, y, x + w - 1, y + h - 1, h / 2); ink(FACE); fill_round(x + 2, y + 2, x + w - 3, y + h - 3, h / 2 - 2); if (q->v) { ink(INK); fill_round(x + 2, y + 2, x + 2 + (w - 5) * q->v / 1000, y + h - 3, h / 2 - 2); } break;
    case C_CARET: ink(CREAM); fill_rect(x, y, x + w - 1, y + h - 1); break;
    case C_RAIL: ink(TRACK); fill_round(x, y, x + w - 1, y + h - 1, 12); draw_bitmap(roll[dn], x - 4, y + (h - 72) * q->v / 1000); break;
    case C_PAD: {
        int s = q->icon, on = st == LIT, side = s ? 756 : 48, f = fit(t, T50, T21, 324); u32 ink_ = on ? ONLIT : CREAM; draw_bitmap(fs_art[on][dn][s], s ? 400 : 16, 332);
        put(t, s ? side - width(t, f) : side, 398 + c, f, ink_); const char *l = "TAP TO CHANGE"; put(l, s ? side - width(l, T22) : side, 447 + c, T22, ink_); break;
    }
    }
}
static int is_held(const struct cover *k, const struct control_box *q) { return k->down && q->id && q->id == k->id && q->arg == k->arg; }

static void build(void);
static void position_blocks(const struct cover *k);
/* Rebuilds the list of controls and asks to repaint only what changed */
static void refresh(struct cover *k) {
    if (!k->win) return;
    C = k; k->prev = k->count; k->count = 0; k->used = 0; build(); int n = k->count > k->prev ? k->count : k->prev;
    for (int i = 0; i < n; i++) {
        u32 h = 0; const struct control_box *q = &k->c[i]; s16 *o = k->box[i], r[4] = {(s16)(q->x - 8), (s16)(q->y - 8), (s16)(q->x + q->w + 8), (s16)(q->y + q->h + 16)};
        if (i < k->count) {
            h = 5381u + (u32)is_held(k, q); const u8 *p = (const u8 *)q; for (u32 j = 0; j < 20; j++) h = h * 33 + p[j];
            h = h * 33 + q->tint; for (const char *s = q->a; s && *s; s++) h = h * 33 + (u8)*s;
            for (const char *s = q->b; s && *s; s++) h = h * 33 + (u8)*s;
        }
        if (h == k->hash[i]) continue;
        for (int pass = 0; pass < 2; pass++) {
            const s16 *b = pass ? r : o; if (pass ? i >= k->count : !k->hash[i]) continue;
            s16 z[4] = {(s16)(b[0] - k->ox), (s16)(b[1] - k->oy), (s16)(b[2] - k->ox), (s16)(b[3] - k->oy)}; invalidate_rect(k->win, z);
        }
        k->hash[i] = h; for (int j = 0; j < 4; j++) o[j] = r[j];
    }
}
static void paint(struct cover *k) {
    const volatile s16 *d = (const volatile s16 *)(object_of(k->win) + 8); int x0 = d[0], y0 = d[1], x1 = d[2], y1 = d[3]; whole_screen(1);
    if (k->screen == S_NOTICE) { ink(INK); fill_rect(80, 90, 719, 389); ink(PANEL); fill_rect(83, 93, 716, 386); } else { ink(PANEL); fill_rect(0, 0, 799, 479); }
    if (k->screen == S_POSITION) { signal_path(); fill_rect(624, 269, 793, 272); }
    for (int i = 0; i < k->count; i++) {
        const struct control_box *q = &k->c[i]; if (q->x - 8 > x1 || q->x + q->w + 8 < x0 || q->y - 14 > y1 || q->y + q->h + 16 < y0) continue;
        draw_box(q, is_held(k, q));
    }
    if (k->screen == S_POSITION) position_blocks(k);
    whole_screen(0);
}

/* ---- What goes to the original dialog ---- */
static u32 item(u32 id) { return item_of(C->dlg, id); }
static void tell(u32 id, u32 from, u32 data) { struct msg m = {id, C->dlg, from, data}; FW(void (*)(const struct msg *), C->stock)(&m); }
static void press_item(u32 id, u32 code) { tell(MSG_NOTIFY, item(id), code); }                /* 1 = pressed, 2 = released */
static void click(u32 id) { press_item(id, 1); press_item(id, 2); }
static const char *item_text(u32 id) { u32 h = item(id), t = h ? B32(object_of(h) + 0x44) : 0; return keep(t ? (const char *)object_of(t) : ""); }
/* Knob n of the old screen. how = TAP: one step to the side v; DRAG: v from 0 to 100. finger = where the dialog reads x */
static void knob(int n, int how, int v, u32 finger, int left, int length) {
    if (how == DRAG) { tell(MSG_KNOB + 2 + 4 * (u32)n, 0, (u32)v); return; }
    int x = left + (v < 0 ? length / 4 : length * 3 / 4); B32(finger) = (u32)x; tell(MSG_KNOB + 4 * (u32)n, 0, 0);
}
static const char *preset_title(const char *what) {
    char t[24], n[24]; preset_label(preset_number(), t); copy(n, (const volatile char *)NAME, 18); return join(join(what, "  ", t), "  ", n);
}

/* ---- Drum ---- */
static struct { s16 top, start; u8 rolling; } drum;
#define DRUM_FINGER 0x20013268u
#define DRUM_NAME(i) ((const char *)B32(0x20005940u + 4 * (u32)(i)))
#define DRUM_ON B8(HW + 0x520)
static void drum_screen(void) {
    int now = HW16(0x210); title("DRUM", 1);
    for (int i = 0; i < 4; i++) {
        int n = drum.top + i; const char *s = n < 100 ? DRUM_NAME(n) : ""; while (*s == ' ' || (*s >= '0' && *s <= '9' && s[0] && (s[1] == '.' || s[2] == '.')) || *s == '.') s++;
        char t[4]; t[0] = (char)('0' + (n + 1) / 10 % 10); t[1] = (char)('0' + (n + 1) % 10); t[2] = 0; if (n == 99) { t[0] = '1'; t[1] = t[2] = '0'; t[3] = 0; }
        struct control_box *q = touch_key(24, 84 + 56 * i, 416, 47, keep(s), T25, n == now ? ONK : K, 2, i); q->b = keep(t); q->drag = 2;
    }
    struct control_box *r = act_on(add(C_RAIL, 456, 88, 40, 212), 3, 0); r->v = drum.top * 1000 / 96; r->drag = 2;
    touch_key(516, 84, 260, 216, " ", T25, DRUM_ON ? ONK : K, 4, 0); act_on(art(DRUM_ON ? P_STOPBIG : P_PLAYBIG, 613, 121, 66, 66), 4, 0); act_on(text(516, 226, 260, DRUM_ON ? "STOP" : "PLAY", T38, DRUM_ON ? CREAM : INK, 1), 4, 0);
    int bpm = HW16(0x212), vol = HW16(0x214), sync = HW16(0x2c0); vol = (vol * 99 + 127) / 255;
    rule(C_RULE, 24, 318, 290, 148, "TEMPO", join(number(bpm), "BPM", ""), bpm, 40, 250, 5, 0); rule(C_RULE, 326, 318, 290, 148, "VOLUME", number(vol), vol, 0, 99, 5, 1);
    two(628, 318, 148, 148, "BPM SYNC", sync ? "ON" : "OFF", sync, 5, 2);
}
static void drum_act(int id, int arg, int how, int v) {
    if (id == 1) click(0x801);
    else if (id == 2 && how == TAP) FW(void (*)(u32), 0x276c4)((u32)(drum.top + arg));
    else if (id == 4) click(0x802);
    else if (id == 5) { static const s16 left[3] = {33, 290, 545}; knob(arg, how, v, DRUM_FINGER, left[arg], 220); }
}

/* ---- EXP pedal ---- */
#define EXP_PAGE  B8(0x20005b47)
#define EXP_KNOB  B8(0x20005b45)
#define EXP_LIST1 B8(0x20005b4b)
#define EXP_LIST2 B8(0x20005b4c)
#define exp_step  FW(void (*)(u32, u32), 0x7b9c)
#define ctrl_get  FW(void (*)(u32, u16 *), 0x13a58)
#define ctrl_set  FW(void (*)(u32, const u16 *), 0x27320)
static struct { u8 tab, slot; } expr;
struct target { u16 mod[4], model[4], par[4]; };
static void exp_change(int list, int sub, int page, int what, int v) {             /* The original step up or down, with the old screen set to that page for an instant */
    u8 a = EXP_LIST1, b = EXP_LIST2, c = EXP_PAGE, d = EXP_KNOB; EXP_LIST1 = (u8)list; EXP_LIST2 = (u8)sub; EXP_PAGE = (u8)page; EXP_KNOB = (u8)(12 + what);
    exp_step((u32)(12 + what), v < 0 ? 1 : 2); EXP_LIST1 = a; EXP_LIST2 = b; EXP_PAGE = c; EXP_KNOB = d;
}
static const char *blocks_of(int ctrl) {
    u16 on[12]; for (int i = 0; i < 12; i++) on[i] = 0;
    ctrl_get((u32)ctrl, on); char t[40]; int n = 0; t[0] = 0; for (int i = 0; i < 9; i++) if (on[i]) { if (n) t[n++] = ' '; n += copy(t + n, block_names[i], 3); }
    return n ? keep(t) : "NONE";
}
static const char *target_name(u32 mod, u32 model, u32 par) { return mod < 9 ? join(block_names[mod], " ", param_name(mod, model, par)) : mod == 12 ? "VOLUME" : mod == 13 ? "TEMPO" : "NONE"; }
static void exp_screen(void) {
    static const char tabs[4][12] = {"CURRENT", "QUICK PARA", "CTRL", "EXP"}, one[4][2] = {"1", "2", "3", "4"}; u16 mod, model, par, volume_on = 1; struct target t;
    title(preset_title("EXP"), 1); touch_key(648, 14, 128, 54, "SAVE", T25, K, 2, 0);
    for (int i = 0; i < 4; i++) touch_key(24 + 190 * i + (i > 1 ? 1 : 0), 84, 181, 46, tabs[i], T25, i == expr.tab ? ONK : K, 3, i);
    FW(void (*)(u32, u16 *, u16 *, u16 *), 0x13d04)(1, t.mod, t.model, t.par); FW(void (*)(u32, u16 *), 0x13d88)(1, &volume_on);
    if (!expr.tab) {
        static const char row[6][8] = {"CTRL 1", "CTRL 2", "CTRL 3", "PARA 1", "PARA 2", "PARA 3"}; pane(24, 152, 752, 306);
        for (int i = 0; i < 6; i++) {
            int x = 48 + i / 3 * 372, y = 182 + i % 3 * 48; text(x, y + 1, 96, row[i], T22, DIM, 0); const char *s; if (i < 3) s = blocks_of(i); else { quick_get((u32)i - 3, &mod, &model, &par); s = target_name(mod, model, par); }
            text(x + 100, y, 236, s, T25, CREAM, 0);
        }
        text(48, 356, 60, "EXP", T22, DIM, 0); text(560, 356, 192, volume_on ? "VOL OFF" : "VOL ON", T22, volume_on ? DIM : CREAM, 2);
        for (int i = 0; i < 4; i++) { int x = 124 + i % 2 * 226, y = 356 + i / 2 * 50; text(x, y, 20, one[i], T22, DIM, 0); text(x + 26, y, 190, target_name(t.mod[i], t.model[i], t.par[i]), T25, CREAM, 0); }
    } else if (expr.tab == 1) {
        static const char row[3][8] = {"PARA 1", "PARA 2", "PARA 3"};
        for (int i = 0; i < 3; i++) {
            int x = 24 + 254 * i; quick_get((u32)i, &mod, &model, &par); text(x, 163, 244, row[i], T25, INK, 1);
            tile(x, 186, 244, 110, "MODULE", mod < 9 ? block_names[mod] : target_name(mod, 0, 0), T32, 4, i); text(x, 323, 244, mod < 9 ? keep(model_name(mod, model)) : "", T22, INK, 1);
            tile(x, 350, 244, 110, "PARAMETER", mod < 9 ? keep(param_name(mod, model, par)) : "--", T32, 5, i);
        }
    } else if (expr.tab == 2) {
        for (int r = 0; r < 3; r++) {
            static const char row[3][8] = {"CTRL 1", "CTRL 2", "CTRL 3"}; u16 on[12]; for (int i = 0; i < 12; i++) on[i] = 0;
            ctrl_get((u32)r, on); text(24, 193 + 108 * r, 92, row[r], T25, INK, 0);
            for (int i = 0; i < 9; i++) { struct control_box *q = act_on(add(C_BLOCK, 122 + i * 367 / 5, 150 + 108 * r, 66, 88), 6, 9 * r + i); q->icon = (u8)i; q->st = on[i] ? ONK : OFFK; }
        }
    } else {
        static const char curves[3][5] = {"LINE", "EXP", "LOG"}; static const u32 plots[3] = {P_CURVE0, P_CURVE1, P_CURVE2}; u32 s = expr.slot, m = t.mod[s]; u16 lo[4], hi[4], curve[4]; const char *a = "--", *b = "--";
        FW(void (*)(u32, u32, u16 *, u16 *, u16 *), 0x13b9c)(1, 1, lo, hi, curve); text(24, 174, 90, "TARGET", T22, INK, 0);
        for (int i = 0; i < 4; i++) touch_key(116 + 66 * i, 146, 56, 54, one[i], T25, i == (int)s ? ONK : K, 7, i);
        touch_key(392, 146, 190, 54, volume_on ? "VOLUME OFF" : "VOLUME ON", T25, volume_on ? OFFK : ONK, 8, 0); touch_key(594, 146, 182, 54, "CALIBRATE", T25, K, 9, 0)->icon = RIGHT24;
        if (m < 9) {
            int from = (int)param_min(m, t.model[s], t.par[s]), to = (int)param_max(m, t.model[s], t.par[s]);
            a = keep(param_value(m, t.model[s], t.par[s], (u32)((to - from) * lo[s] / 100 + from))); b = keep(param_value(m, t.model[s], t.par[s], (u32)((to - from) * hi[s] / 100 + from)));
        }
        tile(24, 216, 184, 118, "MODULE", m < 9 ? block_names[m] : "OFF", T32, 10, 0); tile(24, 346, 184, 118, "PARAMETER", m < 9 ? keep(param_name(m, t.model[s], t.par[s])) : "--", T32, 10, 2);
        rule(C_RULE, 220, 216, 182, 248, "MIN", a, lo[s], 0, 100, 11, 0); rule(C_RULE, 414, 216, 182, 248, "MAX", b, hi[s], 0, 100, 11, 1);
        pane(612, 220, 160, 116); int c = curve[s] < 3 ? curve[s] : 0; art(plots[c], 628, 230, 128, 96); tile(608, 354, 168, 110, "CURVE", curves[c], T32, 11, 2);
    }
}
static void exp_act(int id, int arg, int how, int v) {
    if (id == 1) click(0x801); else if (id == 2) click(0x802); else if (id == 3) expr.tab = (u8)arg; else if (id == 7) expr.slot = (u8)arg;
    else if (id == 4) exp_change(1, arg, 0, 0, v); else if (id == 5) exp_change(1, arg, 0, 2, v);
    else if (id == 6) { u16 on[12]; for (int i = 0; i < 12; i++) on[i] = 0; ctrl_get((u32)arg / 9, on); on[arg % 9] = !on[arg % 9]; ctrl_set((u32)arg / 9, on); }
    else if (id == 8) { u16 n; FW(void (*)(u32, u16 *), 0x13d88)(1, &n); FW(void (*)(u32, u32), 0x27bec)(1, !n); }
    else if (id == 9) { u32 list = item(0x831); u8 a = EXP_LIST1; EXP_LIST1 = 3; B16(object_of(list) + 0x90) = 2; press_item(0x831, 2); EXP_LIST1 = a; }
    else if (id == 10) exp_change(3, 0, expr.slot, arg, v);
    else if (id == 11 && how == TAP) exp_change(3, 1, expr.slot, arg, v);
    else if (id == 11) {
        u16 lim[3][4]; FW(void (*)(u32, u32, u16 *, u16 *, u16 *), 0x13b9c)(1, 1, lim[0], lim[1], lim[2]); lim[arg][expr.slot] = (u16)v;
        FW(void (*)(u32, u32, u16 *, u16 *, u16 *), 0x278a4)(1, 1, lim[0], lim[1], lim[2]);
    }
}

/* ---- Global ---- */
#define GL(n)     B8(0x20005c70u + (n))
#define GL_FINGER 0x20013334u
static struct { u8 tab, sub, stale, ready, todo, how; s16 v; u8 page, k; struct { char name[20], value[20]; int v, lo, hi; } cell[4][3]; } global;
static const u8 pages_of[6] = {4, 2, 4, 2, 1, 1};
static void run_stock(void);
static void gather(void) {                                     /* Turns the old pages, out of sight, and copies what each one shows */
    u8 page = GL(3); u16 lang = LANGUAGE; LANGUAGE = 0;         /* The letters of the pedal's screens only cover English */
    for (u32 p = 0; p < pages_of[global.tab]; p++) {
        GL(3) = (u8)p; for (int i = 0; i < 2; i++) { GL(5) = 1; run_stock(); GL(3) = (u8)p; }
        for (u32 k = 0; k < 3; k++) {
            u32 bar = object_of(item(0x814 + k)), t = B32(object_of(item(0x811 + k)) + 0x44), s = B32(bar + 0x38); int show = B8(bar + 0x28) & 2;
            copy(global.cell[p][k].name, t && show ? (const char *)object_of(t) : "", 18); copy(global.cell[p][k].value, s && show ? (const char *)object_of(s) : "", 18);
            global.cell[p][k].v = (int)B32(bar + 0x34); global.cell[p][k].lo = (int)B32(bar + 0x44); global.cell[p][k].hi = (int)B32(bar + 0x48);
        }
    }
    LANGUAGE = lang; static const char names[9][10] = {"ENGLISH", "CHINESE S", "CHINESE T", "ESPANOL", "DEUTSCH", "ITALIANO", "JAPANESE", "KOREAN", "RUSSIAN"};
    if (global.tab == 3 && lang < 9) copy(global.cell[0][1].value, names[lang], 10);
    GL(3) = page; global.stale = 0; global.ready = 1;
}
static u32 led_color(const char *s) {                          /* 1 + colour, or 0 when the text is not one */
    static const struct { char a, b; u32 c; } list[] = {{'R', 'E', 0xF2422B}, {'G', 'R', 0x3FBF4A}, {'B', 'L', 0x3D7DFF}, {'W', 'H', 0xFFFFFF}, {'Y', 'E', 0xF5D02A}, {'O', 'R', 0xF58A1F}, {'P', 'U', 0xA45CF0}, {'C', 'Y', 0x35CFE0}, {'P', 'I', 0xF06CB4}, {'M', 'A', 0xE04CD8}};
    char a = s[0], b = s[1]; if (b >= 'a') b = (char)(b - 32);
    for (u32 i = 0; i < 10; i++) if (list[i].a == a && list[i].b == b) return list[i].c + 1;
    return 0;
}
#define CELL(p, k) global.cell[p][k]
static struct control_box *global_tile(int x, int y, int w, int h, int p, int k, int font) { return tile(x, y, w, h, CELL(p, k).name, CELL(p, k).value, font, 5, 3 * p + k); }
static void global_rule(int kind, int x, int y, int w, int h, const char *name, int p, int k) { rule(kind, x, y, w, h, name ? name : CELL(p, k).name, CELL(p, k).value, CELL(p, k).v, CELL(p, k).lo, CELL(p, k).hi, 5, 3 * p + k); }
static int cell_on(int p, int k) { return CELL(p, k).value[0] == 'O' && (CELL(p, k).value[1] | 32) == 'n'; }
static void global_screen(void) {
    static const char tabs[6][8] = {"I/O", "USB", "EXP/FS", "DISPLAY", "ABOUT", "RESET"}; int eq = global.tab == 0 && global.sub, on = cell_on(1, 0);
    title(eq ? "GLOBAL EQ" : "GLOBAL", 1);
    if (eq) {
        touch_key(648, 14, 128, 54, on ? "EQ ON" : "EQ OFF", T25, on ? ONK : OFFK, 5, 3);
        global_rule(C_CURVE, 24, 84, 178, 272, "LOW", 1, 2); global_rule(C_CURVE, 212, 84, 258, 272, "MID", 2, 2); global_rule(C_CURVE, 480, 84, 178, 272, "HIGH", 3, 1); global_rule(C_CURVE, 668, 84, 108, 272, "VOL", 3, 2);
        global_tile(24, 370, 178, 96, 1, 1, T25); global_tile(212, 370, 150, 96, 2, 0, T25); global_tile(370, 370, 100, 96, 2, 1, T21); global_tile(480, 370, 178, 96, 3, 0, T25); return;
    }
    if (global.tab == 2) { if (global.sub) touch_key(648, 14, 128, 54, "FS", T25, K, 4, 0)->icon = LEFT24; else touch_key(648, 14, 128, 54, "LEDS", T25, K, 4, 1)->icon = RIGHT24; }
    for (int i = 0; i < 6; i++) touch_key(24 + i * 762 / 6, 84, 117, 46, tabs[i], T22, i == global.tab ? ONK : K, 3, i);
    if (global.tab == 0) {
        global_rule(C_RULE, 24, 148, 244, 152, 0, 0, 0); global_tile(278, 148, 244, 152, 0, 1, T32); global_tile(532, 148, 244, 152, 0, 2, T32);
        two(24, 312, 244, 152, "GLOBAL EQ", on ? "ON" : "OFF", on, 5, 3); touch_key(278, 312, 498, 152, "OPEN GLOBAL EQ", T32, K, 4, 1)->icon = RIGHT36;
    } else if (global.tab == 1) {
        global_tile(24, 148, 370, 152, 0, 0, T38); global_tile(406, 148, 370, 152, 0, 1, T38); global_rule(C_RULE, 24, 312, 370, 152, 0, 0, 2); global_rule(C_RULE, 406, 312, 370, 152, 0, 1, 0);
    } else if (global.tab == 4) {
        const char *s = (const char *)0x8009f800, *p = s; pane(24, 152, 752, 306); char t[24]; int n = 0; while (*p && *p != ' ' && n < 22) t[n++] = *p++;
        t[n] = 0; text(40, 243, 720, keep(t), T62, CREAM, 1); while (*p == ' ' || *p == '(') p++;
        for (n = 0; *p && *p != ')' && n < 22;) t[n++] = *p++;
        t[n] = 0; text(40, 325, 720, keep(t), T32, DIM, 1); text(40, 405, 720, "Hotone Audio Co., Ltd. All rights reserved.", T25, DIM, 1);
    } else if (global.tab < 4) {
        int n = 0, first = global.tab == 2 && global.sub ? 5 : 0, last = global.tab == 2 ? global.sub ? 12 : 5 : 6;
        for (int i = first; i < last; i++) if (CELL(i / 3, i % 3).name[0] && n < 6) {
            struct control_box *q = global_tile(24 + n % 3 * 254, 148 + n / 3 * 164, 244, 152, i / 3, i % 3, T32); q->tint = global.tab == 2 && global.sub && n < 3 ? led_color(q->b) : 0; n++;
        }
    }
}
static void global_act(int id, int arg, int how, int v) {
    if (id == 1) { if (global.tab == 0 && global.sub) global.sub = 0; else click(0x801); }
    else if (id == 3) { if (arg == 5) { click(0x807); return; } global.tab = (u8)arg; global.sub = 0; GL(1) = GL(2) = (u8)arg; GL(3) = 0; GL(5) = 1; global.stale = 1; }
    else if (id == 4) global.sub = (u8)arg;
    else if (id == 5) { static const s16 left[3] = {109, 310, 512}; u32 k = (u32)arg % 3; GL(3) = (u8)(arg / 3); if (arg == 3 && !global.tab) v = cell_on(1, 0) ? -1 : 1; knob((int)k, how, v, GL_FINGER, left[k], 180); global.stale = 1; }
}

/* ---- Looper ---- */
#define LOOP_FINGER 0x200132acu
#define LOOP_PAGE B8(0x20005ad1)
static int loop_state(void) { u16 s = 0; FW(void (*)(u16 *, int), 0x13f88)(&s, 1); return s; }
static int loop_function(int s) { u16 n = 0; FW(void (*)(u32, u16 *), 0x140a4)((u32)s, &n); return n < 9 ? n : 0; }
static void looper_screen(void) {
    static const char states[6][5] = {"LOOP", "REC", "PLAY", "DUB", "STOP", "LOOP"}, does[9][13] = {"REC / PLAY", "DRUM + REC", "STOP / CLEAR", "DRUM + STOP", "EFFECTS", "1/2 SPEED", "REVERSE", "DRUM", "EXIT"};
    int st = loop_state(), half = HW16(0x218), rev = HW16(0x21a), dr = DRUM_ON, sync = HW16(0x23a), pre = HW16(0x216), rec = (HW16(0x21c) * 99 + 127) / 255, lev = (HW16(0x21e) * 99 + 127) / 255, busy = st == 1 || st == 3; char t[24];
    if (st > 5) st = 0;
    touch_key(24, 14, 128, 54, "BACK", T25, K, 1, 0)->icon = LEFT24; key_icon(164, 14, 70, 54, LEFT24, 2, 0xa); key_icon(566, 14, 70, 54, RIGHT24, 2, 0xb); touch_key(648, 14, 128, 54, "CLEAR", T25, K, 2, 9);
    preset_label(preset_number(), t); const char *label = keep(t); copy(t, (const volatile char *)NAME, 18); text(242, 41, 316, join(label, "  ", t), T32, INK, 1);
    pane(24, 88, 452, 150); text(48, 134, 190, states[st], T50, CREAM, 0); const char *time = item_text(0x813); int n = 0; for (; time[n] && time[n] != 'S'; n++) t[n] = time[n]; t[n] = 0;
    text(238, 134, 176, keep(t), T62, CREAM, 2); text(420, 148, 30, "s", T25, DIM, 0);
    u32 bar = object_of(item(0x821)); int to = (int)B32(bar + 0x48), v = (int)B32(bar + 0x34); struct control_box *q = add(C_BAR, 48, 188, 404, 38); q->v = to > 0 ? v * 1000 / to : 0; if (q->v > 1000) q->v = 1000; q->v -= q->v % 4; q->tint = AMBER;
    rule(C_RULE, 492, 84, 284, 72, "REC", number(rec), rec, 0, 99, 3, 0); rule(C_RULE, 492, 168, 284, 72, "LOOP", number(lev), lev, 0, 99, 3, 2);
    touch_key(24, 256, 72, 60, " ", T25, K, 2, 4); art(busy ? P_DUB : P_REC, 44, 270, 32, 32)->id = 2; C->c[C->count - 1].arg = 4;
    touch_key(106, 256, 72, 60, " ", T25, K, 2, 3); art(st == 2 ? P_STOP : P_PLAY, 126, 270, 32, 32)->id = 2; C->c[C->count - 1].arg = 3;
    touch_key(190, 256, 112, 60, "1/2 SPD", T25, half ? ONK : OFFK, 2, 5); touch_key(312, 256, 78, 60, "REV", T25, rev ? ONK : OFFK, 2, 6); touch_key(400, 256, 92, 60, "DRUM", T25, dr ? ONK : OFFK, 2, 7);
    touch_key(502, 256, 88, 60, "SYNC", T25, sync ? ONK : OFFK, 2, 8); touch_key(602, 256, 82, 60, "PRE", T25, pre ? ONK : K, 4, 1); touch_key(694, 256, 82, 60, "POST", T25, pre ? K : ONK, 4, 0);
    for (int s = 0; s < 2; s++) {
        int f = loop_function(s), lit = f == 0 || f == 1 ? st >= 1 && st <= 3 : f == 5 ? half : f == 6 ? rev : f == 7 ? dr : 0;
        q = act_on(add(C_PAD, s ? 400 : 16, 332, 384, 146), 5, s); q->icon = (u8)s; q->a = does[f]; q->st = lit ? LIT : K;
    }
}
static void looper_act(int id, int arg, int how, int v) {
    static const s16 left[3] = {109, 310, 512};
    if (id == 1) click(0x802); else if (id == 2) click(0x800u + (u32)arg);
    else if (id == 3) knob(arg, how, v, LOOP_FINGER, left[arg], 180);
    else if (id == 4) { if (HW16(0x216) != arg) knob(1, TAP, 1, LOOP_FINGER, left[1], 180); }
    else if (id == 5) { u8 p = LOOP_PAGE; LOOP_PAGE = 1; if (loop_function(arg) == 8) knob(arg, DRAG, 0, 0, 0, 0); else knob(arg, TAP, 1, LOOP_FINGER, left[arg], 180); LOOP_PAGE = p; }
}

/* ---- Tuner ---- */
#define TUNE_FINGER 0x2001320cu
static int whole_part(u32 f) {                                 /* float to integer, without the maths library */
    int e = (int)(f >> 23 & 255) - 127, v = e < 0 ? 0 : e > 20 ? 1 << 20 : (int)((f & 0x7fffff) | 0x800000) >> (23 - e); return f >> 31 ? -v : v;
}
static void tuner_screen(void) {
    static const char modes[3][7] = {"THRU", "BYPASS", "MUTE"}; int on = B32(HW + 0x550) == 1, off = whole_part(B32(HW + 0x15c)), mode = HW16(0x222), far = off < -100 || off > 100; if (mode > 2) mode = 0;
    title("TUNER", 1); pane(24, 88, 548, 370); const char *s = item_text(0x803), *sharp = item_text(0x804); char t[4]; int n = 0; while (*s == ' ') s++;
    if (*s >= 'A' && *s <= 'G') t[n++] = *s;
    t[n] = 0; if (n) { text(148, 216, 300, keep(t), T190, CREAM, 1); while (*sharp == ' ') sharp++; if (*sharp || s[1] == '#' || s[1] == 'b') art(P_SHARP, 390, 112, 26, 50); } else text(148, 216, 300, "--", T62, DIM, 1);
    struct control_box *q = add(C_BAR, 58, 360, 480, 42); q->icon = 1; q->v = !on || !n || far ? -1 : (off + 100) * 5; q->tint = on && off >= -10 && off <= 10 ? AMBER : CREAM;
    art(P_MARK, 295, 406, 6, 14); art(P_FLAT, 60, 410, 24, 36); art(P_SHARP2, 512, 410, 24, 36);
    text(592, 98, 184, "REF PITCH", T22, INK, 1); text(592, 136, 126, number(HW16(0x220)), T50, INK, 2); text(726, 143, 50, "Hz", T25, INK, 0);
    touch_key(592, 170, 87, 62, "-", T50, K, 2, 0); touch_key(689, 170, 87, 62, "+", T50, K, 2, 1);
    for (int i = 0; i < 3; i++) touch_key(592, 254 + 70 * i, 184, 58, modes[i], T25, (i + 1) % 3 == mode ? ONK : K, 3, (i + 1) % 3);
}
static void tuner_act(int id, int arg, int how, int v) {
    (void)how; (void)v; if (id == 1) click(0x801); else if (id == 2) knob(0, TAP, arg ? 1 : -1, TUNE_FINGER, 33, 220);
    else for (int i = 0; i < 3 && HW16(0x222) != arg; i++) knob(1, TAP, HW16(0x222) < arg ? 1 : -1, TUNE_FINGER, 545, 220);
}

/* ---- Save ---- */
#define SAVE_CURSOR(o) ((int)B16((o) + 0x56))                 /* Letters before the cursor */
static void save_key(int x, int y, int n, u32 id, int kind) {
    char t[24]; for (int i = 0; i < 24; i++) t[i] = 0;
    button_text(item(id), t, 20); (void)n; touch_key(x, y, 69, 82, keep(t), kind ? T25 : T32, kind, 3, (int)(id - 0x800));
}
static void save_screen(void) {
    char t[24]; u32 o = object_of(item(0x833)), h = B32(o + 0x44); int n = 0; if (h) for (const char *s = (const char *)object_of(h); *s && n < 17; s++) t[n++] = *s;
    t[n] = 0; touch_key(24, 14, 128, 54, "BACK", T25, K, 1, 0)->icon = LEFT24; touch_key(648, 14, 128, 54, "SAVE", T25, K, 2, 2);
    touch_key(164, 14, 62, 54, "", T25, K, 2, 3)->align = 1; C->c[C->count - 1].icon = LEFT24; key_icon(236, 14, 62, 54, LEFT24, 2, 5); text(300, 41, 200, item_text(0x832), T38, INK, 1);
    key_icon(502, 14, 62, 54, RIGHT24, 2, 0x24); touch_key(574, 14, 62, 54, "", T25, K, 2, 4)->align = 1; C->c[C->count - 1].icon = RIGHT24;
    pane(24, 88, 752, 80); int at = SAVE_CURSOR(o); char part[24]; copy(part, t, 20); int f = fit(part, T50, T18, 610); for (int i = 0; i <= n; i++) part[i] = t[i];
    if (at > n) at = n;
    part[at] = 0; int x = 46 + (at ? width(part, f) : 0); struct control_box *q = act_on(text(46, 128, 616, keep(t), f, CREAM, 0), 4, 0); if (NOW / 300 & 1) add(C_CARET, x + 2, 106, 4, 44);
    q->y = 88; q->h = 80; q->align = 3; text(680, 128, 74, join(number(n), " / 16", ""), T22, DIM, 2);
    for (int i = 0; i < 26; i++) { int r = i < 10 ? 0 : i < 19 ? 1 : 2, c = i - (r == 0 ? 0 : r == 1 ? 10 : 19); save_key(24 + (r == 0 ? 0 : r == 1 ? 76 : 152) + c * 379 / 5, 186 + 97 * r, i, 0x806u + (u32)i, K); }
    save_key(24, 283, 0, 0x820, OFFK); save_key(24, 380, 0, 0x821, OFFK);
    touch_key(100, 380, 69, 82, " ", T25, OFFK, 3, 0x22); act_on(art(P_SPACE, 117, 411, 36, 20), 3, 0x22); touch_key(706, 380, 69, 82, " ", T25, OFFK, 3, 0x23)->drag = 3; act_on(art(P_ERASE, 721, 407, 40, 28), 3, 0x23)->drag = 3;
}
#define set_cursor FW(void (*)(u32, int), 0x1ec54)
static void save_act(int id, int arg, int how, int v) {
    (void)v;
    if (id == 4) {                                             /* A tap on the name puts the cursor there */
        char t[24], part[24]; u32 box = item(0x833), h = B32(object_of(box) + 0x44); int n = 0, at = 0; if (h) for (const char *s = (const char *)object_of(h); *s && n < 17; s++) t[n++] = *s;
        t[n] = 0; copy(part, t, 20); int f = fit(part, T50, T18, 610);
        for (int i = 1; i <= n; i++) { for (int j = 0; j < i; j++) part[j] = t[j]; part[i - 1] = 0; int a = width(part, f); part[i - 1] = t[i - 1]; part[i] = 0; if (C->x0 - 46 >= (a + width(part, f)) / 2) at = i; }
        set_cursor(box, at); return;
    }
    if (id == 1) click(0x801); else if (id == 2) click(0x800u + (u32)arg);
    else if (id == 3) { if (arg == 0x23) press_item(0x823, how == PRESS ? 1 : 2); else click(0x800u + (u32)arg); }
}

/* ---- Factory reset, calibration and lock ---- */
#define RESET_STATE B8(0x20005d95)                             /* 0 = question, 1 = running, 2 = done */
#define CAL_STEP  B8(0x20005da8)
#define CAL_DONE  B8(0x20005daa)
static void reset_screen(void) {
    u32 bar = object_of(item(0x807)); int running = RESET_STATE == 1, done = RESET_STATE == 2, to = (int)B32(bar + 0x48), v = (int)B32(bar + 0x34); title("FACTORY RESET", !running && !done);
    if (running) {
        int p = to > 0 ? v * 100 / to : 0; if (p > 100) p = 100;
        pane(24, 90, 752, 368); text(40, 187, 720, "PLEASE DO NOT SHUT DOWN", T38, CREAM, 1); struct control_box *q = add(C_BAR, 98, 270, 604, 42); q->v = p * 10; q->tint = CREAM; text(300, 372, 200, join(number(p), "%", ""), T50, CREAM, 1); return;
    }
    pane(24, 90, 752, 220);
    if (done) { art(P_DONE, 360, 116, 80, 70); text(40, 236, 720, "RESET COMPLETE", T38, CREAM, 1); touch_key(24, 334, 752, 126, "OK", T50, K, 2, 4); return; }
    art(P_WARN, 365, 108, 70, 62); text(40, 206, 720, "ALL USER DATA WILL BE LOST", T38, CREAM, 1); text(40, 262, 720, "ARE YOU SURE TO CONTINUE?", T25, DIM, 1);
    touch_key(24, 334, 370, 126, "NO", T50, K, 2, 2); touch_key(406, 334, 370, 126, "YES", T50, K, 2, 3);
}
static void reset_act(int id, int arg, int how, int v) { (void)how; (void)v; click(id == 1 ? 0x802 : 0x800u + (u32)arg); }

static void calibrate_screen(void) {
    int step = CAL_STEP; if (step >= 2 && (B32(HW + 0x19ac) == 1 || B32(HW + 0x19b0) != 1)) step = 1;      /* No reading from the pedal: v0.9.6 stays on this step */
    title("CALIBRATE", step < 2 || !CAL_DONE);
    if (step >= 2 && CAL_DONE) { pane(24, 90, 752, 220); art(P_DONE, 360, 116, 80, 70); text(40, 236, 720, "CALIBRATION COMPLETE", T38, CREAM, 1); touch_key(24, 334, 752, 126, "OK", T50, K, 1, 0); return; }
    int failed = step >= 2; touch_key(648, 14, 128, 54, failed ? "REPEAT" : "NEXT", T25, K, 2, 0)->icon = failed ? 0 : RIGHT24; pane(24, 90, 752, 368);
    if (failed) art(P_WARN, 365, 190, 70, 62); else art(step ? P_PEDAL1 : P_PEDAL0, 150, 106, 500, 250);
    text(40, 408, 720, failed ? "Calibration failed" : step ? "Press the pedal fully down towards toe" : "Lift the pedal fully up towards heel", T32, CREAM, 1);
}
static void calibrate_act(int id, int arg, int how, int v) { (void)arg; (void)how; (void)v; click(id == 1 ? 0x802 : 0x803); }

static u32 lock_since;
static void lock_screen(void) {
    char t[24]; u16 who = preset_number() & 0xffff, next = 0; FW(void (*)(u16 *), 0x16650)(&next); if (next < 198) who = next;
    pane(24, 24, 752, 312); art(P_LOCK, 322, 44, 34, 40); text(368, 66, 200, "LOCKED", T32, CREAM, 0);
    preset_label(who, t); const char *label = keep(t); copy(t, FW(const char *(*)(u32), 0x138f0)(who), 18); text(40, 170, 720, label, T150, CREAM, 1); text(40, 286, 720, keep(t), T50, DIM, 1);
    act_on(add(C_KEY, 24, 356, 752, 108), 2, 0)->drag = 3; C->c[C->count - 1].a = " "; struct control_box *q = act_on(text(40, 396, 720, "HOLD TO UNLOCK", T38, INK, 1), 2, 0); q->drag = 3;
    int ms = C->down ? (int)(NOW - lock_since) : 0, k = ms > 1000 ? 25 : ms / 40; q = act_on(add(C_HOLD, 270, 430, 260, 16), 2, 0); q->drag = 3; q->v = k * 40;
}
static void lock_act(int id, int arg, int how, int v) { (void)id; (void)arg; (void)v; if (how == PRESS) lock_since = NOW; press_item(0x808, how == PRESS ? 1 : 2); }

/* ---- Move a block, and the notice ---- */
static void position_screen(void) {
    u32 n = B8(0x20005446); title(join("MOVE ", n < 9 ? block_names[n] : "", ""), 1); pane(24, 360, 752, 98); text(40, 409, 720, "TOUCH THE NEW PLACE", T38, CREAM, 1);
    for (int i = 0; i < 9; i++) { struct control_box *q = act_on(add(C_ART, GRID_X(i), GRID_Y(i), 140, 114), 2, 3 + i); q->kind = C_NOTHING; for (u32 k = 0; k < 9; k++) if (POS(k) == i) q->v = (int)(MODEL(k) << 8 | (u32)ON(k) << 7 | k << 3 | TARGETS(k) << 4 << 20); }
}
static void position_blocks(const struct cover *k) {
    u32 moving = B8(0x20005446);
    for (int pass = 0; pass < 2; pass++) for (u32 n = 0; n < 9; n++) {
        int at = POS(n), x = GRID_X(at), y = GRID_Y(at), me = n == moving; if (at > 8 || me != pass) continue;
        if (me) { ink(0xA79F8A); fill_round(x, y, x + 139, y + 116, 14); ink(0xC9C0AB); fill_round(x, y + 4, x + 139, y + 116, 14); y -= 9; }
        edit_block(n, ON(n) != 0, x, y, k->down && k->id == 2 && k->arg == 3 + at, 0);
    }
}
static void position_act(int id, int arg, int how, int v) { (void)how; (void)v; click(id == 1 ? 0x801 : 0x800u + (u32)arg); }

static void notice_screen(void) {
    pane(103, 115, 594, 156); text(110, 164, 580, "SYSTEM OVERLOAD", T38, CREAM, 1); text(110, 222, 580, "Please try to reorganize your effect chain", T25, DIM, 1);
    touch_key(280, 295, 240, 72, "OK", T32, K, 1, 0);
}
static void notice_act(int id, int arg, int how, int v) { (void)id; (void)arg; (void)how; (void)v; click(0x804); }

/* ---- Cover window ---- */
typedef void (*screen_fn)(void); typedef void (*act_fn)(int, int, int, int);
static const screen_fn drawers[14] = {0, position_screen, notice_screen, save_screen, tuner_screen, drum_screen, looper_screen, exp_screen, global_screen, reset_screen, calibrate_screen, 0, 0, lock_screen};
static const act_fn actors[14] = {0, position_act, notice_act, save_act, tuner_act, drum_act, looper_act, exp_act, global_act, reset_act, calibrate_act, 0, 0, lock_act};
static void build(void) { u16 l = LANGUAGE; LANGUAGE = 0; drawers[C->screen](); LANGUAGE = l; }

static void perform(struct cover *k, int how, int v) {
    if (k->screen == S_GLOBAL) { global.todo = 1; global.page = k->id; global.k = k->arg; global.how = (u8)how; global.v = (s16)v; return; }      /* On the next pass, never in the middle of a page turn */
    C = k; actors[k->screen](k->id, k->arg, how, v);
}
static const struct control_box *under(const struct cover *k, int x, int y) {
    for (int i = k->count - 1; i >= 0; i--) { const struct control_box *q = &k->c[i]; if (q->id && x >= q->x - 5 && x <= q->x + q->w + 4 && y >= q->y - 5 && y <= q->y + q->h + 6) return q; }
    return 0;
}
static int percent(const struct control_box *q, int x, int y) {
    int p = q->kind == C_CURVE ? 100 - (y - q->y - 110) * 100 / (q->h - 142) : ((x - q->x - 37) * 100 + (q->w - 74) / 2) / (q->w - 74); return p < 0 ? 0 : p > 100 ? 100 : p;
}
static struct control_box held;
static void touched(struct cover *k, const volatile int *t) {
    if (!t) { if (k->down && held.drag == 3) perform(k, RELEASE, 0); k->down = 0; return; }
    int x = t[0] + k->ox, y = t[1] + k->oy, down = t[2] & 0xff; const struct control_box *q = under(k, x, y);
    if (down && !k->down) {
        if (!q || !q->id || k->half) { k->half = 1; return; }
        held = *q; k->down = 1; k->id = q->id; k->arg = q->arg; k->moved = 0; k->x0 = (s16)x; k->y0 = (s16)y; k->from = drum.top; if (q->drag == 3) perform(k, PRESS, 0);
        return;
    }
    if (!down) {
        k->half = 0; if (!k->down) return;
        k->down = 0; if (held.drag == 3) { perform(k, RELEASE, 0); return; }
        if (k->moved && held.drag) return;
        if (q && q->id == k->id && q->arg == k->arg) perform(k, TAP, held.kind == C_CURVE ? (y > held.y + 110 + (held.h - 142) / 2 ? -1 : 1) : x < held.x + held.w / 2 ? -1 : 1);
        return;
    }
    if (held.drag == 1) {
        int d = held.kind == C_CURVE ? y - k->y0 : x - k->x0; if (d > 6 || d < -6) k->moved = 1;
        if (k->moved) { int p = percent(&held, x, y); if (p != k->from || k->moved == 1) { k->from = p; k->moved = 2; perform(k, DRAG, p); } }
    } else if (held.drag == 2) {                               /* Drum list: rows follow the finger, the wheel runs through the whole list */
        int d = y - k->y0; if (d > 10 || d < -10) k->moved = 1;
        if (k->moved) { int top = held.kind == C_RAIL ? k->from + d * 96 / 140 : k->from - d / 56; drum.top = (s16)(top < 0 ? 0 : top > 96 ? 96 : top); }
    } else if (held.drag != 3 && (!q || q->id != k->id || q->arg != k->arg)) { k->down = 0; k->half = 1; }
}
static struct cover *cover_of(u32 win) { return covers[0].win == win ? &covers[0] : covers[1].win == win ? &covers[1] : 0; }
static void cover_proc(const struct msg *m) {
    struct cover *k = cover_of(m->win);
    if (k && m->id == MSG_PAINT) { paint(k); return; }
    if (k && m->id == MSG_TOUCH) { touched(k, (const volatile int *)m->data); if (k->win == m->win) refresh(k); return; }
    if (k && m->id == MSG_DELETE) k->win = 0;
    FW(void (*)(const struct msg *), 0x32018)(m);
}
static void cover(u32 dlg, u32 screen, u32 stock) {
    struct cover *k = &covers[screen == S_NOTICE]; const volatile s16 *r = (const volatile s16 *)object_of(dlg);
    for (u32 i = 0; i < sizeof *k; i++) ((u8 *)k)[i] = 0;
    k->dlg = dlg; k->screen = screen; k->stock = stock; k->ox = r[0]; k->oy = r[1];
    if (screen == S_EXP) { expr.tab = quick.choosing; expr.slot = 0; quick.choosing = 0; }
    if (screen == S_DRUM) { int t = HW16(0x210) - 1; drum.top = (s16)(t < 0 ? 0 : t > 96 ? 96 : t); }
    if (screen == S_GLOBAL) { global.tab = global.sub = global.todo = global.ready = 0; global.stale = 1; }
    k->win = create_child(0, 0, r[2] - r[0] + 1, r[3] - r[1] + 1, dlg, 10, (u32)cover_proc, 0); refresh(k);
}
static void dialog(const struct msg *m, u32 screen, u32 stock) {
    if (m->id == MSG_INIT) { FW(void (*)(const struct msg *), stock)(m); cover(m->win, screen, stock); return; }
    FW(void (*)(const struct msg *), stock)(m);
}
void machine_position(const struct msg *m) { dialog(m, S_POSITION, 0x48828); }
void machine_notice(const struct msg *m) { dialog(m, S_NOTICE, 0x429e4); }
void machine_save(const struct msg *m) { dialog(m, S_SAVE, 0x434ac); }
void machine_tuner(const struct msg *m) { dialog(m, S_TUNER, 0x43ad0); }
void machine_drum(const struct msg *m) { dialog(m, S_DRUM, 0x43f60); }
void machine_looper(const struct msg *m) { dialog(m, S_LOOPER, 0x4456c); }
void machine_exp(const struct msg *m) { dialog(m, S_EXP, 0x45024); }
void machine_global(const struct msg *m) { dialog(m, S_GLOBAL, 0x45a90); }
void machine_reset(const struct msg *m) { dialog(m, S_RESET, 0x4618c); }
void machine_calibrate(const struct msg *m) { dialog(m, S_CALIBRATE, 0x48254); }
void machine_lock(const struct msg *m) { dialog(m, S_LOCK, 0x48520); }

static const u32 stock_ticks[14] = {0, 0, 0, 0x2635c, 0x2c244, 0x9978, 0x1c388, 0x57b4, 0x16e08, 0xd4e4, 0xa988, 0, 0, 0x1bd30};
static void run_stock(void) {
    static const u32 finger[14] = {0, 0, 0, 0, TUNE_FINGER, DRUM_FINGER, LOOP_FINGER, 0x20013328, GL_FINGER, 0, 0, 0, 0, 0}; u32 s = STATE; if (s > 13 || !stock_ticks[s]) return;
    if (finger[s]) B32(finger[s] + 4) = 2000;                  /* Out of reach of the old gesture code, which runs in the same pass */
    FW(void (*)(void), stock_ticks[s])();
}
/* Runs on every pass of the program on these screens */
void machine_screen_tick(void) {
    u32 s = STATE; struct cover *k = &covers[0]; run_stock(); if (!k->win || STATE != s || k->screen != s) return;
    if (s == S_GLOBAL) { C = k; if (global.todo) { global.todo = 0; global_act(global.page, global.k, global.how, global.v); } if (global.stale) gather(); }
    refresh(k);
}
/* Called from the EDIT pass: the move screen has no state of its own */
static void position_tick(void) { if (covers[0].win && covers[0].screen == S_POSITION) refresh(&covers[0]); }

/* ---- Volume of the physical knob ---- */
void machine_knob(void) {
    char t[12]; int v = knob_volume(t); whole_screen(1); ink(PANEL); fill_rect(0, 78, 799, 231); glass(24, 84, 752, 132);
    put("VOLUME", 52, 119, T25, DIM); put("KNOB", 52, 149, T22, DIM); mid(t, 269, 150, T100, CREAM);
    for (int i = 0; i < 41; i++) {
        int on = 5 * i <= 2 * v, x = 384 + 9 * i, y = 102 + (i % 10 ? on ? 22 : 34 : on ? 10 : 24); ink(on ? CREAM : 0x6F6856);
        if (on) fill_round(x - 2, y, x + 2, 188, 2); else fill_rect(x - 1, y, x, 188);
    }
    whole_screen(0);
}
