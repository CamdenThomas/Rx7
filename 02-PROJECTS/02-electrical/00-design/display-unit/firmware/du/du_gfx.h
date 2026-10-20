/*
 * du_gfx.h - the DU screen's palette and its anti-aliased drawing (D-750, Y146)
 *
 * The framebuffer holds one byte a pixel, an index into a 256-entry palette: sixteen inks of sixteen levels each,
 * index = ink << 4 | level, a level being the ink's coverage over black (0 black, 15 the full ink). The BT817 shows
 * it as a PALETTED565 bitmap (bt817.h) with this palette beside it; the simulator, the tests and the 3D model's
 * screen turn it to RGB with du_palette_rgb(). So the car, the desk and the app draw the same pixels.
 *
 * Every shape is drawn anti-aliased by its distance field: a pixel's coverage is how far its centre lies inside the
 * edge, clamped to one pixel, quantised to the sixteen levels. Where a shape's soft edge meets another ink, the
 * stronger coverage wins (gfx_put) - a palette cannot mix two inks, and over the black screen nothing needs to.
 *
 * Pure (no Arduino): tests/test_suite.cpp holds it.
 */
#ifndef DU_GFX_H
#define DU_GFX_H

#include <stdint.h>
#include <math.h>
#include "fonts.h"

/* ---------------- the inks (D-750: all one green; the warning fade yellow - orange - red) ---------------- */
enum Ink : uint8_t {
    INK_BG = 0,        /* black                                                */
    INK_G,             /* the green: every figure, bar and mark                */
    INK_GD,            /* the green, dimmed: labels and units                  */
    INK_TROUGH,        /* a bar's or the tach's empty track                    */
    INK_GRID,          /* the G meter's rings, the tach's ticks                */
    INK_W1,            /* the warning fade: yellow                             */
    INK_W2,            /*                   amber                              */
    INK_W3,            /*                   orange                             */
    INK_W4,            /*                   orange-red                         */
    INK_W5,            /*                   red                                */
    INK_REDZONE,       /* the tach's track past the redline                    */
    INK_TICKRED,       /* the redline's figures                                */
    INK_BOX,           /* the gear / AFR panels' fill                          */
    INK_BOXLINE,       /* their outline                                        */
    INK_GDARK,         /* the G meter's trail                                  */
    INK_OFF,           /* a tell-tale that is off (the turn arrows, high beam) */
    INK_COUNT
};

static const uint32_t INK_RGB[INK_COUNT] = {
    0x000000, 0x3ff0a8, 0x5fa58a, 0x0d1f19, 0x16362a, 0xffd23d, 0xffb11f, 0xff8a1f,
    0xff6a25, 0xff4a2f, 0x3a1311, 0xff8a7a, 0x0a1813, 0x1d3f32, 0x139466, 0x123327,
};

static inline uint8_t px_idx(uint8_t ink, uint8_t level) { return (uint8_t)((ink << 4) | (level & 15)); }
static const uint8_t PX_FULL = 15;

/* A palette entry as 0xRRGGBB: the ink scaled by its level. */
static inline uint32_t du_palette_rgb(uint8_t idx)
{
    uint32_t c = INK_RGB[(idx >> 4) % INK_COUNT], l = idx & 15;
    uint32_t r = ((c >> 16) & 255) * l / 15, g = ((c >> 8) & 255) * l / 15, b = (c & 255) * l / 15;
    return (r << 16) | (g << 8) | b;
}

/* The same as RGB565, for the BT817's PALETTED565 palette (512 bytes, little-endian). */
static inline uint16_t du_palette_565(uint8_t idx)
{
    uint32_t c = du_palette_rgb(idx);
    return (uint16_t)((((c >> 19) & 31) << 11) | (((c >> 10) & 63) << 5) | ((c >> 3) & 31));
}

/* ---------------- the warning fade (D-750) ----------------
 * A gauge's severity: 0 normal (green); from its first band to its third it fades yellow (just past the first)
 * through orange (at the second) to red (the third and beyond). t1-t3 are the record's du_warn_* params; `low`
 * means abnormal at or below them (fuel, oil pressure, volts low), else at or above (temperatures, volts high). */
static inline float warn_sev(float v, float t1, float t2, float t3, bool low)
{
    if (low) { v = -v; t1 = -t1; t2 = -t2; t3 = -t3; }
    if (v < t1) return 0.0f;
    if (v >= t3) return 1.0f;
    if (v < t2) return 0.5f * (v - t1) / (t2 - t1) + 0.001f;      /* just past t1 is already yellow, never green */
    return 0.5f + 0.5f * (v - t2) / (t3 - t2);
}

/* The ink a severity paints: green at 0, then the five fade inks, yellow ... red. */
static inline uint8_t warn_ink(float sev)
{
    if (sev <= 0.0f) return INK_G;
    int k = (int)(sev * 4.0f + 0.5f);
    if (k > 4) k = 4;
    return (uint8_t)(INK_W1 + k);
}

/* ---------------- drawing ----------------
 * FB is the cluster's Framebuffer (buf, markTile, clippedPixels, pixelsWritten). */
template <class FB>
static inline void gfx_put(FB &fb, int x, int y, uint8_t ink, uint8_t level, int W, int H, int TILE_)
{
    if (level == 0) return;
    if (x < 0 || y < 0 || x >= W || y >= H) { fb.clippedPixels++; return; }
    uint8_t &p = fb.buf[y * W + x];
    uint8_t ci = p >> 4, cl = p & 15;
    /* a mark over a fill (a panel, a track) wins once it covers half the pixel - else thin lines vanish into it */
    bool overFill = ci == INK_BOX || ci == INK_TROUGH || ci == INK_REDZONE;
    if (level >= PX_FULL || cl == 0 || (ci == ink ? level > cl : (overFill ? level >= 8 : level >= cl))) {
        p = px_idx(ink, ci == ink && level < cl ? cl : level);
        fb.pixelsWritten++;
        fb.markTile(x / TILE_, y / TILE_);
    }
}

/* the coverage of a signed distance (negative inside), as a level */
static inline uint8_t cov_level(float d)
{
    float c = 0.5f - d;
    if (c <= 0.0f) return 0;
    if (c >= 1.0f) return PX_FULL;
    return (uint8_t)(c * 15.0f + 0.5f);
}

struct Gfx {
    int W, H, TILE;

    template <class FB> void clear(FB &fb, int x, int y, int w, int h) const { fb.fillRect(x, y, w, h, 0); }

    /* a rounded rectangle, filled (r up to half the shorter side: a capsule) */
    template <class FB> void roundRect(FB &fb, float x0, float y0, float w, float h, float r, uint8_t ink, uint8_t lvl = PX_FULL) const {
        float cx = x0 + w / 2, cy = y0 + h / 2, hx = w / 2 - r, hy = h / 2 - r;
        for (int y = (int)floorf(y0) - 1; y <= (int)ceilf(y0 + h); y++)
            for (int x = (int)floorf(x0) - 1; x <= (int)ceilf(x0 + w); x++) {
                float qx = fabsf(x + 0.5f - cx) - hx, qy = fabsf(y + 0.5f - cy) - hy;
                float ox = qx > 0 ? qx : 0, oy = qy > 0 ? qy : 0;
                float d = sqrtf(ox * ox + oy * oy) + (qx > qy ? (qx < 0 ? qx : 0) : (qy < 0 ? qy : 0)) - r;
                uint8_t l = cov_level(d);
                if (l) gfx_put(fb, x, y, ink, (uint8_t)(l * lvl / 15), W, H, TILE);
            }
    }

    /* a disc, and a ring of a given width */
    template <class FB> void disc(FB &fb, float cx, float cy, float r, uint8_t ink, uint8_t lvl = PX_FULL) const {
        for (int y = (int)floorf(cy - r) - 1; y <= (int)ceilf(cy + r); y++)
            for (int x = (int)floorf(cx - r) - 1; x <= (int)ceilf(cx + r); x++) {
                float dx = x + 0.5f - cx, dy = y + 0.5f - cy;
                uint8_t l = cov_level(sqrtf(dx * dx + dy * dy) - r);
                if (l) gfx_put(fb, x, y, ink, (uint8_t)(l * lvl / 15), W, H, TILE);
            }
    }
    template <class FB> void ring(FB &fb, float cx, float cy, float r, float width, uint8_t ink) const {
        float ro = r + width / 2;
        for (int y = (int)floorf(cy - ro) - 1; y <= (int)ceilf(cy + ro); y++)
            for (int x = (int)floorf(cx - ro) - 1; x <= (int)ceilf(cx + ro); x++) {
                float dx = x + 0.5f - cx, dy = y + 0.5f - cy;
                uint8_t l = cov_level(fabsf(sqrtf(dx * dx + dy * dy) - r) - width / 2);
                if (l) gfx_put(fb, x, y, ink, l, W, H, TILE);
            }
    }

    /* a line with round ends */
    template <class FB> void line(FB &fb, float x0, float y0, float x1, float y1, float width, uint8_t ink, uint8_t lvl = PX_FULL) const {
        float hw = width / 2, vx = x1 - x0, vy = y1 - y0, ll = vx * vx + vy * vy;
        int xa = (int)floorf(fminf(x0, x1) - hw) - 1, xb = (int)ceilf(fmaxf(x0, x1) + hw);
        int ya = (int)floorf(fminf(y0, y1) - hw) - 1, yb = (int)ceilf(fmaxf(y0, y1) + hw);
        for (int y = ya; y <= yb; y++)
            for (int x = xa; x <= xb; x++) {
                float px = x + 0.5f - x0, py = y + 0.5f - y0;
                float t = ll > 0 ? (px * vx + py * vy) / ll : 0;
                t = t < 0 ? 0 : (t > 1 ? 1 : t);
                float dx = px - t * vx, dy = py - t * vy;
                uint8_t l = cov_level(sqrtf(dx * dx + dy * dy) - hw);
                if (l) gfx_put(fb, x, y, ink, (uint8_t)(l * lvl / 15), W, H, TILE);
            }
    }

    /* a convex or concave polygon, by 4 x 4 samples a pixel */
    template <class FB> void poly(FB &fb, const float *xy, int n, uint8_t ink) const {
        float xa = 1e9f, xb = -1e9f, ya = 1e9f, yb = -1e9f;
        for (int i = 0; i < n; i++) { xa = fminf(xa, xy[2 * i]); xb = fmaxf(xb, xy[2 * i]); ya = fminf(ya, xy[2 * i + 1]); yb = fmaxf(yb, xy[2 * i + 1]); }
        for (int y = (int)floorf(ya); y <= (int)ceilf(yb); y++)
            for (int x = (int)floorf(xa); x <= (int)ceilf(xb); x++) {
                int in = 0;
                for (int sy = 0; sy < 4; sy++)
                    for (int sx = 0; sx < 4; sx++) {
                        float px = x + (sx + 0.5f) / 4, py = y + (sy + 0.5f) / 4;
                        bool c = false;
                        for (int i = 0, j = n - 1; i < n; j = i++) {
                            float xi = xy[2 * i], yi = xy[2 * i + 1], xj = xy[2 * j], yj = xy[2 * j + 1];
                            if ((yi > py) != (yj > py) && px < (xj - xi) * (py - yi) / (yj - yi) + xi) c = !c;
                        }
                        in += c;
                    }
                if (in) gfx_put(fb, x, y, ink, (uint8_t)((in * 15 + 8) / 16), W, H, TILE);
            }
    }

    /* ---- text ---- */
    static const du_glyph_t *glyph(const du_font_t &f, uint16_t code) {
        for (int i = 0; i < f.n; i++) if (f.g[i].code == code) return &f.g[i];
        return nullptr;
    }
    /* the next character of a UTF-8 string (the degree sign is the one beyond ASCII) */
    static uint16_t next(const char *&s) {
        uint8_t c = (uint8_t)*s++;
        if (c < 0x80) return c;
        if ((c & 0xE0) == 0xC0 && *s) { uint16_t r = (uint16_t)(((c & 0x1F) << 6) | ((uint8_t)*s++ & 0x3F)); return r; }
        while ((*s & 0xC0) == 0x80) s++;
        return '?';
    }
    static int width(const du_font_t &f, const char *s, int spacing = 0) {
        int w = 0;
        while (*s) { const du_glyph_t *g = glyph(f, next(s)); w += (g ? g->adv : f.px / 3) + spacing; }
        return w - spacing;
    }
    /* how far the string's glyphs reach above (up) and below (down) its baseline */
    static void extent(const du_font_t &f, const char *s, int &up, int &down) {
        while (*s) {
            const du_glyph_t *g = glyph(f, next(s));
            if (!g || !g->h) continue;
            if (g->top > up) up = g->top;
            if (g->h - g->top > down) down = g->h - g->top;
        }
    }
    /* draw s with its baseline at y, starting at x; returns the pen's end */
    template <class FB> int text(FB &fb, const du_font_t &f, int x, int y, const char *s, uint8_t ink, int spacing = 0) const {
        while (*s) {
            const du_glyph_t *g = glyph(f, next(s));
            if (!g) { x += f.px / 3 + spacing; continue; }
            const uint8_t *bits = f.bits + g->off;
            for (int r = 0; r < g->h; r++)
                for (int c = 0; c < g->w; c++) {
                    int i = r * g->w + c;
                    uint8_t l = (uint8_t)((bits[i >> 1] >> ((i & 1) ? 0 : 4)) & 15);
                    if (l) gfx_put(fb, x + g->xoff + c, y - g->top + r, ink, l, W, H, TILE);
                }
            x += g->adv + spacing;
        }
        return x;
    }
};

#endif /* DU_GFX_H */
