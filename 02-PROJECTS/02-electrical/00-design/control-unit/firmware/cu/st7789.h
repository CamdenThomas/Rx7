/*
 * st7789.h — the face's screen: the ER-TFT1.47A1-1 (ST7789V3, 172 x 320 IPS) on SPI1,
 * used sideways, green on black (Y101; P201, D-718, D-714)
 *
 * Draws screen.h's pages: it owns no content, only how a page looks. The panel is
 * mounted with its long side across the face, so the frame here is 320 wide by 172
 * tall (MADCTL's MV), and the panel's 172 columns sit at an offset inside the
 * controller's 240 (SCR_COL_OFFSET) - both confirmed on the bench (R11). Text is a
 * 5 x 7 bitmap scaled up in blocks, one rectangle a lit run, so a page is a few
 * hundred small writes, not a frame buffer.
 *
 * The bus is four calls the host supplies (cu.ino on SPI1 - 27 SCK1, 26 MOSI1, 20 CS,
 * 21 DC, 16 reset; the tests on a mock that keeps a 320 x 172 frame):
 *   void scr_hal_cmd(uint8_t c)                         DC low, one command byte
 *   void scr_hal_data(const uint8_t *d, uint32_t n)     DC high, n bytes
 *   void scr_hal_reset(uint8_t asserted)                the reset line, active low
 *   void scr_hal_delay_ms(uint32_t ms)
 *
 * Owns (R6), from 02-PROJECTS/02-electrical/data and 00-CAR:
 *   parts          P201 (the panel), 00-CAR SP-8276 (its outline, pins, supply)
 *   dcu_channels   SN34 (the SPI lines and the reset)
 *   decisions      D-714 tags 3 and 12 (what shows; dark with the climate off)
 * Commands from the ST7789V's datasheet (Sitronix, the panel's controller): SWRESET
 * 0x01, SLPOUT 0x11, NORON 0x13, INVON 0x21, DISPON 0x29, CASET 0x2A, RASET 0x2B,
 * RAMWR 0x2C, MADCTL 0x36, COLMOD 0x3A.
 */

#ifndef DCU_ST7789_H
#define DCU_ST7789_H

#include <stdint.h>
#include <string.h>
#include "screen.h"

void scr_hal_cmd(uint8_t c);
void scr_hal_data(const uint8_t *d, uint32_t n);
void scr_hal_reset(uint8_t asserted);
void scr_hal_delay_ms(uint32_t ms);

#define SCR_W            320        /* sideways: the panel's 320 rows across */
#define SCR_H            172
#define SCR_COL_OFFSET    34        /* the panel's 172 columns inside the controller's 240 -
                                     * confirm on the bench (the usual 1.47 in figure)       */
#define SCR_MADCTL      0x70        /* MV | MX | MY: landscape - confirm the way up          */
#define SCR_BLACK     0x0000u
#define SCR_GREEN     0x87E0u       /* RGB565 yellow-green, near the LEDs' 568 nm (D-718) -
                                     * confirm against the lit keys on the bench             */
#define SCR_SPI_HZ  30000000        /* 30 MHz: under the ST7789's 62.5 (Y100)                */

/* ---------------- the controller ---------------- */
static inline void scr_cmd1(uint8_t c, uint8_t v) { scr_hal_cmd(c); scr_hal_data(&v, 1); }

static inline void scr_init(void)
{
    scr_hal_reset(1); scr_hal_delay_ms(10); scr_hal_reset(0); scr_hal_delay_ms(120);
    scr_hal_cmd(0x01); scr_hal_delay_ms(150);                 /* SWRESET */
    scr_hal_cmd(0x11); scr_hal_delay_ms(120);                 /* SLPOUT  */
    scr_cmd1(0x3A, 0x55);                                     /* COLMOD: 16 bits a pixel */
    scr_cmd1(0x36, SCR_MADCTL);                               /* MADCTL: sideways        */
    scr_hal_cmd(0x21);                                        /* INVON: an IPS panel     */
    scr_hal_cmd(0x13);                                        /* NORON   */
    scr_hal_cmd(0x29); scr_hal_delay_ms(10);                  /* DISPON  */
}

/* A window in the sideways frame: x across 0..319, y down 0..171. With MV the
 * controller's columns are the frame's x and its rows the frame's y, the panel's
 * 172 sitting at SCR_COL_OFFSET in the 240. */
static inline void scr_window(uint16_t x, uint16_t y, uint16_t w, uint16_t h)
{
    uint16_t x1 = (uint16_t)(x + w - 1), y0 = (uint16_t)(y + SCR_COL_OFFSET), y1 = (uint16_t)(y0 + h - 1);
    uint8_t c[4] = { (uint8_t)(x >> 8), (uint8_t)x, (uint8_t)(x1 >> 8), (uint8_t)x1 };
    uint8_t r[4] = { (uint8_t)(y0 >> 8), (uint8_t)y0, (uint8_t)(y1 >> 8), (uint8_t)y1 };
    scr_hal_cmd(0x2A); scr_hal_data(c, 4);
    scr_hal_cmd(0x2B); scr_hal_data(r, 4);
    scr_hal_cmd(0x2C);
}

static inline void scr_fill(int x, int y, int w, int h, uint16_t colour)
{
    if (x < 0) { w += x; x = 0; }
    if (y < 0) { h += y; y = 0; }
    if (x + w > SCR_W) w = SCR_W - x;
    if (y + h > SCR_H) h = SCR_H - y;
    if (w <= 0 || h <= 0) return;
    scr_window((uint16_t)x, (uint16_t)y, (uint16_t)w, (uint16_t)h);
    uint8_t line[2 * 64];
    for (int i = 0; i < 64; i++) { line[2 * i] = (uint8_t)(colour >> 8); line[2 * i + 1] = (uint8_t)colour; }
    uint32_t left = (uint32_t)w * (uint32_t)h;
    while (left) {
        uint32_t n = left > 64 ? 64 : left;
        scr_hal_data(line, 2 * n);
        left -= n;
    }
}

/* ---------------- the font: 5 x 7, the glyphs the pages use ---------------- */
typedef struct { char c; uint8_t col[5]; } glyph_t;      /* five columns, bit 0 the top row */
static const glyph_t SCR_FONT[] = {
    {'0', {0x3E, 0x51, 0x49, 0x45, 0x3E}}, {'1', {0x00, 0x42, 0x7F, 0x40, 0x00}},
    {'2', {0x42, 0x61, 0x51, 0x49, 0x46}}, {'3', {0x21, 0x41, 0x45, 0x4B, 0x31}},
    {'4', {0x18, 0x14, 0x12, 0x7F, 0x10}}, {'5', {0x27, 0x45, 0x45, 0x45, 0x39}},
    {'6', {0x3C, 0x4A, 0x49, 0x49, 0x30}}, {'7', {0x01, 0x71, 0x09, 0x05, 0x03}},
    {'8', {0x36, 0x49, 0x49, 0x49, 0x36}}, {'9', {0x06, 0x49, 0x49, 0x29, 0x1E}},
    {'-', {0x08, 0x08, 0x08, 0x08, 0x08}}, {'%', {0x23, 0x13, 0x08, 0x64, 0x62}},
    {'A', {0x7E, 0x11, 0x11, 0x11, 0x7E}}, {'D', {0x7F, 0x41, 0x41, 0x22, 0x1C}},
    {'E', {0x7F, 0x49, 0x49, 0x49, 0x41}}, {'F', {0x7F, 0x09, 0x09, 0x09, 0x01}},
    {'H', {0x7F, 0x08, 0x08, 0x08, 0x7F}}, {'N', {0x7F, 0x04, 0x08, 0x10, 0x7F}},
    {'O', {0x3E, 0x41, 0x41, 0x41, 0x3E}}, {'R', {0x7F, 0x09, 0x19, 0x29, 0x46}},
    {'S', {0x46, 0x49, 0x49, 0x49, 0x31}}, {'T', {0x01, 0x01, 0x7F, 0x01, 0x01}},
    {'B', {0x7F, 0x49, 0x49, 0x49, 0x36}}, {'I', {0x00, 0x41, 0x7F, 0x41, 0x00}},
    {'L', {0x7F, 0x40, 0x40, 0x40, 0x40}}, {'+', {0x08, 0x08, 0x3E, 0x08, 0x08}},
    {'V', {0x1F, 0x20, 0x40, 0x20, 0x1F}}, {'o', {0x00, 0x06, 0x09, 0x09, 0x06}},   /* 'o': the degree mark */
};

static inline const uint8_t *scr_glyph(char c)
{
    for (unsigned i = 0; i < sizeof SCR_FONT / sizeof SCR_FONT[0]; i++)
        if (SCR_FONT[i].c == c) return SCR_FONT[i].col;
    return 0;
}

/* The width of a string at a scale: 5 a glyph and 1 between, in font pixels. */
static inline int scr_text_w(const char *t, int scale) { int n = (int)strlen(t); return n ? (6 * n - 1) * scale : 0; }

/* A string at (x, y), its top left; each lit font pixel a scale x scale block, a
 * column's lit run one rectangle. Returns the x after it. */
static inline int scr_text(int x, int y, const char *t, int scale, uint16_t colour)
{
    for (; *t; t++) {
        const uint8_t *g = scr_glyph(*t);
        if (g) for (int cx = 0; cx < 5; cx++) {
            int r = 0;
            while (r < 7) {
                if (!((g[cx] >> r) & 1)) { r++; continue; }
                int r0 = r;
                while (r < 7 && ((g[cx] >> r) & 1)) r++;
                scr_fill(x + cx * scale, y + r0 * scale, scale, (r - r0) * scale, colour);
            }
        }
        x += 6 * scale;
    }
    return x;
}

/* The fan's bars: `of` bars rising left to right, `lit` of them filled, the rest outlined. */
static inline void scr_bars(int x, int y, int w, int h, int lit, int of, uint16_t colour)
{
    int gap = w / (3 * of), bw = (w - gap * (of - 1)) / of;
    for (int i = 0; i < of; i++) {
        int bh = h * (i + 1) / of, bx = x + i * (bw + gap), by = y + h - bh;
        if (i < lit) scr_fill(bx, by, bw, bh, colour);
        else {
            scr_fill(bx, by, bw, 2, colour); scr_fill(bx, by + bh - 2, bw, 2, colour);
            scr_fill(bx, by, 2, bh, colour); scr_fill(bx + bw - 2, by, 2, bh, colour);
        }
    }
}

/* ---------------- the pages (screen.h's content; I-001, I-004, D-492, D-714) ---------------- */
typedef struct { screen_t shown; uint8_t valid; } scr_state_t;

/* Draws the page if it changed since the last call: black, then its content. Returns 1
 * when it drew. The OFF page is black and nothing else (the backlight goes dark too,
 * lights.h's OUT36). */
static inline uint8_t scr_render(scr_state_t *st, const screen_t *s)
{
    if (st->valid && !memcmp(&st->shown, s, sizeof *s)) return 0;
    st->shown = *s; st->valid = 1;
    scr_fill(0, 0, SCR_W, SCR_H, SCR_BLACK);
    const uint16_t G = SCR_GREEN;
    switch (s->page) {
    case SCR_REST: {                                    /* the set temperature large on the left */
        int x = scr_text(12, 22, s->temp, 14, G);
        scr_text(x - 2, 22, "o", 5, G);
        if (s->fan_bars >= 0) scr_bars(206, 22, 100, 48, s->fan_bars, s->fan_of, G);
        int ms = (int)strlen(s->mode) > 7 ? 2 : 3;      /* the 8-letter words, clear of the big figure */
        scr_text(306 - scr_text_w(s->mode, ms), 90, s->mode, ms, G);
        scr_text(306 - scr_text_w(s->outside, 4), 128, s->outside, 4, G);
        break; }
    case SCR_TEMP: {
        int w = scr_text_w(s->temp, 20);
        int x = scr_text((SCR_W - w) / 2, 16, s->temp, 20, G);
        scr_text(x - 4, 16, "o", 6, G);
        break; }
    case SCR_FAN:
        scr_bars(40, 26, 240, 120, s->fan_bars < 0 ? 0 : s->fan_bars, s->fan_of, G);
        break;
    case SCR_MODE: {
        int len = (int)strlen(s->mode), scale = len > 7 ? 6 : (len > 4 ? 7 : 10);
        scr_text((SCR_W - scr_text_w(s->mode, scale)) / 2, (SCR_H - 7 * scale) / 2, s->mode, scale, G);
        break; }
    case SCR_DASH: {
        char t[6];
        snprintf(t, sizeof t, "%s%%", s->dash);
        int scale = (int)strlen(t) > 3 ? 12 : 14;            /* "100%" fits 320 at 12 */
        scr_text((SCR_W - scr_text_w(t, scale)) / 2, (SCR_H - 7 * scale) / 2, t, scale, G);
        break; }
    default:                                            /* SCR_OFF: dark */
        break;
    }
    return 1;
}

#endif /* DCU_ST7789_H */
