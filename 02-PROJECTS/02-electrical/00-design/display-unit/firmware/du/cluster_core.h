/*
 * cluster_core.h — RX-7 ICU cluster renderer
 *
 * PORTABLE C++. No Arduino headers, no platform calls, no dynamic allocation.
 * The identical file compiles for:
 *   - Teensy 4.1   (du.ino provides the display push)
 *   - Desktop      (du_sim/sim_sdl.cpp provides an SDL2 window)
 *
 * That is the point: the preview on your PC runs THIS code, not a lookalike.
 * What you see is what the car will draw.
 *
 * ARCHITECTURE
 *   Framebuffer   8bpp buffer in RAM + tile-based dirty tracking
 *   Widgets       Digit, DigitField, SegBar, Warn, text - all rect fills
 *   Cluster       layout, static background, per-frame update
 *
 * RULE: composition into RAM is free. Only CHANGED tiles are transmitted.
 */

#ifndef CLUSTER_CORE_H
#define CLUSTER_CORE_H

#include <stdint.h>
#include <string.h>
#include <math.h>
#include "du_gfx.h"
#include "warn_bands.h"

/* ================= geometry =================
 * 12.3-inch bar panel (D-193): 1280 x 480. At 8bpp the framebuffer is
 * 614,400 bytes - PSRAM territory on the Teensy (D-170, EXTMEM in
 * du.ino); the desktop does not care. */
static const int SCR_W = 1280;
static const int SCR_H = 480;

static const int TILE   = 16;                       /* dirty granularity */
static const int TILES_X = SCR_W / TILE;            /* 80 */
static const int TILES_Y = SCR_H / TILE;            /* 30 */

/* ================= palette (D-750) =================
 * One byte a pixel, an index into du_gfx.h's palette: sixteen inks of sixteen levels (index = ink << 4 | level).
 * The names the pages have always used are entries in it: everything lit is the one green, its empty track the
 * trough, a fault the warning fade's amber or red. */
static const uint8_t C_BLACK  = 0x00;
static const uint8_t C_GRID   = (INK_GRID   << 4) | 15;
static const uint8_t C_DIM    = (INK_TROUGH << 4) | 15;   /* unlit segments, off icons */
static const uint8_t C_MID    = (INK_G      << 4) | 15;   /* labels                    */
static const uint8_t C_GREEN  = (INK_G      << 4) | 15;   /* == C_MID                  */
static const uint8_t C_BRIGHT = (INK_G      << 4) | 15;   /* == C_MID                  */
static const uint8_t C_RED    = (INK_W5     << 4) | 15;   /* redline, warning          */
static const uint8_t C_AMBER  = (INK_W2     << 4) | 15;   /* sensor fault              */

/* ================= sensor status =================
 * A missing sensor must NEVER render as a real zero. */
enum SensorStatus : uint8_t {
    SENSOR_OK = 0,
    SENSOR_OPEN,     /* reading pinned at full scale - disconnected  */
    SENSOR_SHORT,    /* reading pinned at zero - chafed to ground    */
    SENSOR_STALE,    /* CAN message stopped arriving                 */
    SENSOR_RANGE     /* plausible-looking but physically impossible  */
};

inline uint8_t faultColour(SensorStatus s) {
    switch (s) {
        case SENSOR_OPEN:  return C_AMBER;
        case SENSOR_SHORT: return C_RED;
        case SENSOR_STALE: return C_MID;
        case SENSOR_RANGE: return C_RED;
        default:           return 0;      /* 0 = no fault */
    }
}

/* ================= vehicle state ================= */

/* PMU channel telemetry, from CAN 0x130 (multiplexed). Drives the
 * diagnostics page - the thing no factory cluster can show you. */
static const int PMU_CHANNELS = 24;

/* The engine caught: rpm above this. For OIL_GRACE_MS after it the oil pressure is still building, so it neither
 * warns nor counts as a minimum - every start used to flash the gauge red. The ECU's own protection is not touched. */
static const int      ENGINE_RUN_RPM = 400;
static const uint32_t OIL_GRACE_MS   = 3000;
struct RunClock {
    uint32_t t0 = 0; bool on = false;
    uint32_t ms(bool valid, int rpm, uint32_t now) {
        if (!valid || rpm <= ENGINE_RUN_RPM) { on = false; return 0; }
        if (!on) { on = true; t0 = now; }
        return now - t0;
    }
};

struct VehicleState {
    int rpm = 0;
    int speed = 0;            /* mph                       */
    int waterC = 0;
    int oilPressCbar = 0;     /* 0.01 bar                  */
    uint32_t runMs = 60000;   /* since the engine caught (RunClock, the host); the default reads as long running */
    int oilTempC = 0;
    int fuelPct = 0;
    int voltsX10 = 0;
    int afrX10 = 0;           /* the wideband, AFR in tenths - the ECU's lambda x 14.65 (engine D-723, Y120) */
    int latGx100 = 0;         /* +right, hundredths of g, +-100 full scale */
    int lonGx100 = 0;         /* +accel, -brake                            */
    int headingDeg = 0;       /* 0-359, 0 = north                          */
    int pitchDeg = 0;         /* +climbing, -descending, +-45              */

    SensorStatus sRpm   = SENSOR_OK;
    SensorStatus sSpeed = SENSOR_OK;
    SensorStatus sWater = SENSOR_OK;
    SensorStatus sOilP  = SENSOR_OK;
    SensorStatus sOilT  = SENSOR_OK;
    SensorStatus sFuel  = SENSOR_OK;
    SensorStatus sVolts = SENSOR_OK;
    SensorStatus sAfr   = SENSOR_OK;   /* RANGE when the ECU flags the sensor, STALE when 0x603 stops */
    SensorStatus sImu   = SENSOR_OK;

    bool wOil = false, wTemp = false, wBatt = false;
    bool wBrake = false, wFuel = false;

    /* the drive page's own (D-750) */
    int gear = 0;             /* the ECU's 0x604/0: 0 neutral                       */
    SensorStatus sGear  = SENSOR_STALE;
    int battPct = 0;          /* the pack's state of charge, 0x222 - no source yet  */
    SensorStatus sBatt  = SENSOR_STALE;
    uint32_t odoX10 = 0;      /* miles, tenths                                      */
    uint32_t tripX10 = 0;
    bool turnL = false, turnR = false, highBeam = false;   /* the tell-tales, as lit now */
    bool charge = false;      /* the charge lamp line (IC05): the volts gauge goes red    */

    /* PMU channel telemetry */
    uint16_t chCurrent[PMU_CHANNELS] = {0};   /* 0.01 A */
    uint16_t chLimit  [PMU_CHANNELS] = {0};   /* 0.01 A */
    uint8_t  chState  [PMU_CHANNELS] = {0};   /* ch_status: 0 off 1 on 2 trip 3 retry */
};

/* ================= framebuffer ================= */
class Framebuffer {
public:
    uint8_t  buf[SCR_W * SCR_H];
    uint8_t  dirty[(TILES_X * TILES_Y + 7) / 8];
    uint32_t pixelsWritten = 0;     /* instrumentation */
    uint32_t clippedPixels = 0;     /* anything drawn off-screen. Tests assert
                                     * this stays zero - silent clipping hides
                                     * layout bugs until they reach a panel. */

    void clearAll(uint8_t c) {
        memset(buf, c, sizeof(buf));
        memset(dirty, 0xFF, sizeof(dirty));
        pixelsWritten += SCR_W * SCR_H;
    }
    void clearDirty() { memset(dirty, 0, sizeof(dirty)); }

    bool tileDirty(int tx, int ty) const {
        int i = ty * TILES_X + tx;
        return (dirty[i >> 3] >> (i & 7)) & 1;
    }
    void markTile(int tx, int ty) {
        int i = ty * TILES_X + tx;
        dirty[i >> 3] |= (uint8_t)(1u << (i & 7));
    }

    void fillRect(int x, int y, int w, int h, uint8_t c) {
        if (w <= 0 || h <= 0) return;
        const uint32_t asked = (uint32_t)w * h;
        if (x < 0) { w += x; x = 0; }
        if (y < 0) { h += y; y = 0; }
        if (x + w > SCR_W) w = SCR_W - x;
        if (y + h > SCR_H) h = SCR_H - y;
        if (w <= 0 || h <= 0) { clippedPixels += asked; return; }
        clippedPixels += asked - (uint32_t)w * h;

        for (int r = y; r < y + h; r++)
            memset(&buf[r * SCR_W + x], c, (size_t)w);

        pixelsWritten += (uint32_t)w * h;

        int tx0 = x / TILE, tx1 = (x + w - 1) / TILE;
        int ty0 = y / TILE, ty1 = (y + h - 1) / TILE;
        for (int ty = ty0; ty <= ty1; ty++)
            for (int tx = tx0; tx <= tx1; tx++)
                markTile(tx, ty);
    }

    /* How many pixels would actually go over the wire this frame */
    uint32_t dirtyPixels() const {
        uint32_t n = 0;
        for (int ty = 0; ty < TILES_Y; ty++)
            for (int tx = 0; tx < TILES_X; tx++)
                if (tileDirty(tx, ty)) n += TILE * TILE;
        return n;
    }
};

/* ================= 5x7 pixel font, drawn as rects ================= */
struct Glyph { char c; uint8_t col[5]; };
static const Glyph FONT[] = {
    {'A',{0x7E,0x11,0x11,0x11,0x7E}}, {'B',{0x7F,0x49,0x49,0x49,0x36}},
    {'C',{0x3E,0x41,0x41,0x41,0x22}}, {'D',{0x7F,0x41,0x41,0x41,0x3E}},
    {'E',{0x7F,0x49,0x49,0x49,0x41}}, {'F',{0x7F,0x09,0x09,0x09,0x01}},
    {'G',{0x3E,0x41,0x49,0x49,0x7A}}, {'H',{0x7F,0x08,0x08,0x08,0x7F}},
    {'I',{0x00,0x41,0x7F,0x41,0x00}}, {'K',{0x7F,0x08,0x14,0x22,0x41}},
    {'L',{0x7F,0x40,0x40,0x40,0x40}}, {'M',{0x7F,0x02,0x0C,0x02,0x7F}},
    {'N',{0x7F,0x04,0x08,0x10,0x7F}}, {'O',{0x3E,0x41,0x41,0x41,0x3E}},
    {'P',{0x7F,0x09,0x09,0x09,0x06}}, {'R',{0x7F,0x09,0x19,0x29,0x46}},
    {'S',{0x46,0x49,0x49,0x49,0x31}}, {'T',{0x01,0x01,0x7F,0x01,0x01}},
    {'U',{0x3F,0x40,0x40,0x40,0x3F}}, {'V',{0x1F,0x20,0x40,0x20,0x1F}},
    {'W',{0x7F,0x20,0x18,0x20,0x7F}}, {'X',{0x63,0x14,0x08,0x14,0x63}},
    {'Y',{0x03,0x04,0x78,0x04,0x03}}, {'Z',{0x61,0x51,0x49,0x45,0x43}},
    {'0',{0x3E,0x51,0x49,0x45,0x3E}}, {'1',{0x00,0x42,0x7F,0x40,0x00}},
    {'2',{0x42,0x61,0x51,0x49,0x46}}, {'3',{0x21,0x41,0x45,0x4B,0x31}},
    {'4',{0x18,0x14,0x12,0x7F,0x10}}, {'5',{0x27,0x45,0x45,0x45,0x39}},
    {'6',{0x3C,0x4A,0x49,0x49,0x30}}, {'7',{0x01,0x71,0x09,0x05,0x03}},
    {'8',{0x36,0x49,0x49,0x49,0x36}}, {'9',{0x06,0x49,0x49,0x29,0x1E}},
    {'-',{0x08,0x08,0x08,0x08,0x08}}, {'.',{0x00,0x40,0x00,0x00,0x00}},
    {'%',{0x62,0x64,0x08,0x13,0x23}}, {'*',{0x06,0x09,0x09,0x06,0x00}},
    {'/',{0x20,0x10,0x08,0x04,0x02}}, {' ',{0,0,0,0,0}}
};
static const int FONT_N = sizeof(FONT) / sizeof(FONT[0]);

inline void drawText(Framebuffer &fb, const char *s, int x, int y,
                     int scale, uint8_t c) {
    int px = x;
    for (const char *p = s; *p; p++) {
        char ch = *p;
        if (ch >= 'a' && ch <= 'z') ch = (char)(ch - 32);
        const Glyph *g = nullptr;
        for (int i = 0; i < FONT_N; i++) if (FONT[i].c == ch) { g = &FONT[i]; break; }
        if (g) {
            for (int col = 0; col < 5; col++)
                for (int row = 0; row < 7; row++)
                    if (g->col[col] & (1u << row))
                        fb.fillRect(px + col * scale, y + row * scale, scale, scale, c);
        }
        px += 6 * scale;
    }
}

inline int textWidth(const char *s, int scale) {
    int n = 0;
    for (const char *p = s; *p; p++) n++;
    return n ? (n * 6 * scale - scale) : 0;
}

/* Centre a string on cx, so units of different length - F, PSI, % - share
 * one vertical axis instead of being left-aligned. */
inline void drawTextCentred(Framebuffer &fb, const char *s, int cx, int y,
                            int scale, uint8_t c) {
    drawText(fb, s, cx - textWidth(s, scale) / 2, y, scale, c);
}

/* Render an integer as text. For low-refresh pages where a full redraw is
 * cheap - the driving page uses DigitField and diffs instead.
 * decimals > 0 inserts a point that many places from the right. */
inline void drawNum(Framebuffer &fb, int v, int x, int y, int scale,
                    uint8_t c, int decimals = 0, int minDigits = 1) {
    char buf[12];
    int n = 0;
    bool neg = v < 0;
    if (neg) v = -v;
    do { buf[n++] = (char)('0' + v % 10); v /= 10; } while (v && n < 10);
    while (n < minDigits || n <= decimals) buf[n++] = '0';
    if (neg) buf[n++] = '-';

    int px = x;
    for (int i = n - 1; i >= 0; i--) {
        char s[2] = { buf[i], 0 };
        drawText(fb, s, px, y, scale, c);
        px += 6 * scale;
        if (decimals > 0 && i == decimals) {
            drawText(fb, ".", px - scale, y, scale, c);
            px += 4 * scale;
        }
    }
}

inline int numWidth(int v, int scale, int decimals = 0, int minDigits = 1) {
    int n = 0; if (v < 0) { v = -v; n++; }
    int d = 0; int t = v;
    do { d++; t /= 10; } while (t);
    if (d < minDigits) d = minDigits;
    if (d <= decimals) d = decimals + 1;
    return (n + d) * 6 * scale + (decimals > 0 ? 4 * scale : 0);
}

/* ================= seven-segment digit ================= */
static const uint8_t SEG_MAP[10] =
    { 0x3F,0x06,0x5B,0x4F,0x66,0x6D,0x7D,0x07,0x7F,0x6F };
static const uint8_t SEG_DASH  = 0x40;   /* middle bar only */
static const uint8_t SEG_BLANK = 0x00;

class Digit {
public:
    int x=0,y=0,w=0,h=0,t=0;
    uint8_t prevMask = 0xFF;      /* 0xFF = never drawn */
    uint8_t prevCol  = 0;
    uint8_t colour   = C_GREEN;

    void place(int px,int py,int pw,int ph,int pt) {
        x=px; y=py; w=pw; h=ph; t=pt; prevMask=0xFF;
    }

    void segment(Framebuffer &fb, int i, uint8_t c) const {
        int hh = h / 2;
        switch (i) {
            case 0: fb.fillRect(x+t,     y,           w-2*t, t     , c); break;
            case 1: fb.fillRect(x+w-t,   y+t,         t,     hh-t  , c); break;
            case 2: fb.fillRect(x+w-t,   y+hh,        t,     hh-t  , c); break;
            case 3: fb.fillRect(x+t,     y+h-t,       w-2*t, t     , c); break;
            case 4: fb.fillRect(x,       y+hh,        t,     hh-t  , c); break;
            case 5: fb.fillRect(x,       y+t,         t,     hh-t  , c); break;
            case 6: fb.fillRect(x+t,     y+hh-t/2,    w-2*t, t     , c); break;
        }
    }

    /* Redraw ONLY the segments whose state changed. 3->4 touches 3 rects. */
    void draw(Framebuffer &fb, uint8_t mask, uint8_t col) {
        if (mask == prevMask && col == prevCol) return;
        uint8_t diff = (prevMask == 0xFF || col != prevCol) ? 0x7F
                                                            : (uint8_t)(mask ^ prevMask);
        for (int i = 0; i < 7; i++)
            if (diff & (1u << i))
                segment(fb, i, (mask & (1u << i)) ? col : C_BLACK);
        prevMask = mask; prevCol = col;
    }
};

/* ================= multi-digit field ================= */
template <int N>
class DigitField {
public:
    Digit d[N];
    bool blankLeading = true;

    /* Optional centring: digits are laid out about centreX and shift as the
     * number gains or loses a digit, so the readout stays visually centred
     * under its label instead of drifting right. -1 disables. */
    int  centreX = -1;
    int  dw=0, dh=0, dgap=0, dt=0, dy=0;
    int  prevShown = -1, prevStartX = 0;

    /* Decimal point: index of the digit it follows. -1 = none. */
    int  dpAfter = -1;
    int  prevDpX = -1, prevDpY = -1;

    void place(int x,int y,int w,int h,int gap,int t) {
        dw=w; dh=h; dgap=gap; dt=t; dy=y;
        for (int i = 0; i < N; i++) d[i].place(x + i*(w+gap), y, w, h, t);
        prevDpX = -1;
    }
    void setCentre(int cx) { centreX = cx; prevShown = -1; }
    void setDecimal(int afterIndex) { dpAfter = afterIndex; prevDpX = -1; }

    void drawPoint(Framebuffer &fb, uint8_t col) {
        if (dpAfter < 0 || dpAfter >= N) return;
        int sz = dt + 1;
        int px = d[dpAfter].x + dw + (dgap - sz) / 2;
        int py = dy + dh - sz;
        if (px != prevDpX || py != prevDpY) {
            if (prevDpX >= 0) fb.fillRect(prevDpX, prevDpY, sz, sz, C_BLACK);
            prevDpX = px; prevDpY = py;
        }
        fb.fillRect(px, py, sz, sz, col);
    }

    void draw(Framebuffer &fb, int value, uint8_t col, SensorStatus st) {
        uint8_t f = faultColour(st);
        if (f) {
            for (int i = 0; i < N; i++) d[i].draw(fb, SEG_DASH, f);
            drawPoint(fb, f);
            return;
        }
        if (value < 0) value = 0;

        if (centreX >= 0) {
            /* Fields that show every digit always occupy all N slots.
             * Only blank-leading fields shrink as the value shrinks. */
            int shown = N;
            if (blankLeading) {
                shown = 1;
                int v = value;
                while (v >= 10) { v /= 10; shown++; }
                if (shown > N) shown = N;
            }
            if (shown != prevShown) {
                int span   = shown*dw + (shown-1)*dgap;
                int startX = centreX - span/2;
                if (prevShown > 0) {                    /* wipe old footprint */
                    int oldSpan = prevShown*dw + (prevShown-1)*dgap;
                    fb.fillRect(prevStartX, dy, oldSpan, dh, C_BLACK);
                }
                for (int i = 0; i < N; i++) {
                    int slot = i - (N - shown);         /* right-aligned slots */
                    d[i].place(startX + slot*(dw+dgap), dy, dw, dh, dt);
                }
                prevShown = shown; prevStartX = startX;
            }
        }

        int div = 1;
        for (int i = 1; i < N; i++) div *= 10;
        bool seen = false;
        for (int i = 0; i < N; i++, div /= 10) {
            int dig = (value / div) % 10;
            bool blank = blankLeading && !seen && dig == 0 && i < N-1;
            if (!blank) seen = true;

            /* When centring, a blanked slot sits OUTSIDE the field to the
             * left. Drawing it - even as black - would erase whatever is
             * next to the field. The footprint wipe already cleared it, so
             * skip it entirely. Found by the overlap test, not by eye. */
            if (blank && centreX >= 0) { d[i].prevMask = SEG_BLANK; continue; }

            d[i].draw(fb, blank ? SEG_BLANK : SEG_MAP[dig], col);
        }
        drawPoint(fb, col);
    }
};

/* ================= segmented bar ================= */
class SegBar {
public:
    int x=0,y=0,segW=0,segH=0,gap=0,count=0;
    int redFrom = -1;
    int prevLit = -1;
    SensorStatus prevStatus = SENSOR_OK;
    bool prevWasFault = false;

    void place(int px,int py,int n,int sw,int sh,int g) {
        x=px; y=py; count=n; segW=sw; segH=sh; gap=g; prevLit=-1;
    }
    void segRect(Framebuffer &fb, int i, uint8_t c) const {
        fb.fillRect(x + i*(segW+gap), y, segW, segH, c);
    }
    /* Hollow outline - unmistakably not a reading */
    void segOutline(Framebuffer &fb, int i, uint8_t c) const {
        int bx = x + i*(segW+gap);
        fb.fillRect(bx, y,          segW, 1, c);
        fb.fillRect(bx, y+segH-1,   segW, 1, c);
    }

    void drawTrough(Framebuffer &fb) {
        for (int i = 0; i < count; i++) segRect(fb, i, C_DIM);
        prevLit = 0; prevWasFault = false;
    }

    void draw(Framebuffer &fb, int lit, SensorStatus st) {
        uint8_t f = faultColour(st);
        if (f) {
            if (!prevWasFault || st != prevStatus) {
                for (int i = 0; i < count; i++) { segRect(fb,i,C_BLACK); segOutline(fb,i,f); }
                prevWasFault = true; prevStatus = st; prevLit = -1;
            }
            return;
        }
        if (prevWasFault) {                       /* recovering from fault */
            for (int i = 0; i < count; i++) segRect(fb, i, C_DIM);
            prevWasFault = false; prevLit = 0;
        }
        if (lit < 0) lit = 0;
        if (lit > count) lit = count;
        if (lit == prevLit) return;

        if (lit > prevLit)
            for (int i = prevLit; i < lit; i++)
                segRect(fb, i, (redFrom >= 0 && i >= redFrom) ? C_RED : C_GREEN);
        else
            for (int i = lit; i < prevLit; i++) segRect(fb, i, C_DIM);
        prevLit = lit;
    }
};

/* ================= warning icons =================
 * 16x16 bitmaps, LSB = leftmost pixel. Drawn as rects, scaled.
 * Symbols, not labels - readable at a glance, no reading required. */
struct Icon { uint16_t row[16]; };

/* Oil can, side view. Handle left, body centre, spout rising right.
 * No drip - the can alone reads cleanly at this size.
 * Vertically centred in the 16x16 box so it aligns with everything else.
 *
 *                ##    <- spout tip
 *              ###
 *            ###
 *          ###
 *        ###
 *     ## ########      <- handle meets body
 *     #  ########
 *     #  ########
 *     #  ########
 *     ## ########
 *        ########
 */
static const Icon ICON_OIL = {{
  0x0000, 0x0000,
  0xC000, 0xE000, 0x7000, 0x3800, 0x1C00, 0x0F00,
  0x0FF6, 0x0FF1, 0x0FF1, 0x0FF1, 0x0FF6, 0x0FF0,
  0x0000, 0x0000 }};

static const Icon ICON_TEMP = {{
  0x0180,0x03C0,0x03C0,0x0BC0,0x03C0,0x0BC0,0x03C0,0x0BC0,
  0x07E0,0x0FF0,0x0FF0,0x0FF0,0x0FF0,0x07E0,0x0000,0x0000 }};

static const Icon ICON_BATT = {{
  0x0000,0x0630,0x3FFC,0x2004,0x2004,0x2184,0x2184,0x27E4,
  0x2184,0x2184,0x2004,0x27E4,0x2004,0x3FFC,0x0000,0x0000 }};

static const Icon ICON_BRAKE = {{
  0x03C0,0x0C30,0x1008,0x2184,0x4182,0x4182,0x8181,0x8001,
  0x8181,0x4182,0x4002,0x2004,0x1008,0x0C30,0x03C0,0x0000 }};

static const Icon ICON_FUEL = {{
  0x0000,0x03F8,0x0208,0x03F8,0x02F8,0x02F8,0x0208,0x0238,
  0x0228,0x0238,0x0208,0x0208,0x07FC,0x0000,0x0000,0x0000 }};

/* ramp — pitch indicator symbol */
static const Icon ICON_SLOPE = {{
  0x0000,0x0000,0x8000,0xC000,0xE000,0xF000,0xF800,0xFC00,
  0xFE00,0xFF00,0xFF80,0xFFC0,0xFFE0,0xFFF0,0xFFF8,0xFFFC }};

inline void drawIcon(Framebuffer &fb, const Icon &ic, int x, int y,
                     int scale, uint8_t c, uint8_t bg) {
    for (int r = 0; r < 16; r++)
        for (int b = 0; b < 16; b++) {
            uint8_t col = (ic.row[r] & (1u << b)) ? c : bg;
            fb.fillRect(x + b*scale, y + r*scale, scale, scale, col);
        }
}

/* ================= warning lamp, symbol ================= */
class WarnIcon {
public:
    const Icon *ic = nullptr;
    int x=0, y=0, scale=2;
    bool prev = false, init = false;

    void place(const Icon *i, int px, int py, int s) {
        ic=i; x=px; y=py; scale=s; init=false;
    }
    void draw(Framebuffer &fb, bool on) {
        if (init && on == prev) return;
        drawIcon(fb, *ic, x, y, scale, on ? C_RED : C_DIM, C_BLACK);
        prev = on; init = true;
    }
};

/* ================= G meter ================= */
class GMeter {
public:
    int cx=0, cy=0, r=0;
    int dotR = 4;
    int prevX = -9999, prevY = -9999;
    int peakX = -9999, peakY = -9999;

    void place(int x, int y, int radius) { cx=x; cy=y; r=radius; prevX=-9999; }

    /* integer midpoint circle, 1px outline */
    static void ring(Framebuffer &fb, int cx, int cy, int r, uint8_t c) {
        int x = r, y = 0, err = 0;
        while (x >= y) {
            fb.fillRect(cx+x, cy+y, 1,1, c);  fb.fillRect(cx+y, cy+x, 1,1, c);
            fb.fillRect(cx-y, cy+x, 1,1, c);  fb.fillRect(cx-x, cy+y, 1,1, c);
            fb.fillRect(cx-x, cy-y, 1,1, c);  fb.fillRect(cx-y, cy-x, 1,1, c);
            fb.fillRect(cx+y, cy-x, 1,1, c);  fb.fillRect(cx+x, cy-y, 1,1, c);
            if (err <= 0) { y++; err += 2*y + 1; }
            if (err  > 0) { x--; err -= 2*x + 1; }
        }
    }

    void drawStatic(Framebuffer &fb) {
        ring(fb, cx, cy, r,       C_MID);
        ring(fb, cx, cy, (r*2)/3, C_DIM);
        ring(fb, cx, cy, r/3,     C_DIM);
        fb.fillRect(cx - r, cy, 2*r+1, 1, C_DIM);
        fb.fillRect(cx, cy - r, 1, 2*r+1, C_DIM);
        prevX = -9999; peakX = -9999;
    }

    /* lat/lon in hundredths of g, +-100 = +-1.0 g full scale */
    void draw(Framebuffer &fb, int latX100, int lonX100, SensorStatus st) {
        uint8_t f = faultColour(st);
        int nx = cx + (latX100 * r) / 100;
        int ny = cy - (lonX100 * r) / 100;
        if (nx < cx-r) nx = cx-r;   if (nx > cx+r) nx = cx+r;
        if (ny < cy-r) ny = cy-r;   if (ny > cy+r) ny = cy+r;

        if (nx == prevX && ny == prevY && !f) return;

        /* erase old dot, then repair the graticule it sat on */
        if (prevX != -9999) {
            fb.fillRect(prevX-dotR, prevY-dotR, dotR*2, dotR*2, C_BLACK);
            fb.fillRect(cx - r, cy, 2*r+1, 1, C_DIM);
            fb.fillRect(cx, cy - r, 1, 2*r+1, C_DIM);
            ring(fb, cx, cy, (r*2)/3, C_DIM);
            ring(fb, cx, cy, r/3,     C_DIM);
            ring(fb, cx, cy, r,       C_MID);
        }
        /* peak-hold ghost, nearly free */
        int mag = latX100*latX100 + lonX100*lonX100;
        int pmag = (peakX==-9999) ? -1
                 : (peakX-cx)*(peakX-cx)*10000/(r*r) + (peakY-cy)*(peakY-cy)*10000/(r*r);
        if (peakX != -9999) fb.fillRect(peakX-2, peakY-2, 4,4, C_MID);
        if (mag > pmag) { peakX = nx; peakY = ny; }

        fb.fillRect(nx-dotR, ny-dotR, dotR*2, dotR*2, f ? f : C_BRIGHT);
        prevX = nx; prevY = ny;
    }
};

/* ================= compass ================= */
class Compass {
public:
    DigitField<3> deg;
    int sufX=0, sufY=0, sufScale=3, sufW=0;
    int prevIdx = -1;

    void place(int degX, int degY, int dw, int dh, int gap, int t,
               int suffixX, int suffixY, int scale, int suffixW) {
        deg.place(degX, degY, dw, dh, gap, t);
        deg.blankLeading = false;
        sufX=suffixX; sufY=suffixY; sufScale=scale; sufW=suffixW;
        prevIdx = -1;
    }
    static const char *cardinal(int hdg) {
        static const char *C[8] = {"N","NE","E","SE","S","SW","W","NW"};
        return C[(((hdg % 360) + 360 + 22) / 45) % 8];
    }
    void draw(Framebuffer &fb, int hdg, SensorStatus st) {
        uint8_t f = faultColour(st);
        hdg = ((hdg % 360) + 360) % 360;
        deg.draw(fb, hdg, C_GREEN, st);

        int idx = f ? -2 : (((hdg + 22) / 45) % 8);
        if (idx != prevIdx) {
            /* sufX is a CENTRE, so N and NE share an axis */
            fb.fillRect(sufX - sufW/2, sufY, sufW, sufScale * 7, C_BLACK);
            drawTextCentred(fb, f ? "--" : cardinal(hdg), sufX, sufY, sufScale,
                            f ? f : C_BRIGHT);
            prevIdx = idx;
        }
    }
};

/* ================= pitch — symbol + signed angle ================= */
class Incline {
public:
    DigitField<2> num;
    int signX=0, signY=0, signW=0, signH=0;
    int prevDeg = -999;

    void place(int numX, int numY, int dw, int dh, int gap, int t,
               int sx, int sy, int sw, int sh) {
        num.place(numX, numY, dw, dh, gap, t);
        num.blankLeading = false;
        signX=sx; signY=sy; signW=sw; signH=sh;
        prevDeg = -999;
    }

    void draw(Framebuffer &fb, int deg, SensorStatus st) {
        uint8_t f = faultColour(st);
        if (deg >  45) deg =  45;
        if (deg < -45) deg = -45;

        int a = deg < 0 ? -deg : deg;
        num.draw(fb, a, f ? f : (deg == 0 ? C_GREEN : C_BRIGHT), st);

        if (deg != prevDeg) {
            uint8_t c = f ? f : C_BRIGHT;
            fb.fillRect(signX, signY, signW, signH, C_BLACK);
            if (deg > 0) {                       /* plus */
                fb.fillRect(signX, signY + signH/2 - 2, signW, 4, c);
                fb.fillRect(signX + signW/2 - 2, signY, 4, signH, c);
            } else if (deg < 0) {                /* minus */
                fb.fillRect(signX, signY + signH/2 - 2, signW, 4, c);
            }
            prevDeg = deg;
        }
    }
};

/* ================= the drive page's pieces (D-750) =================
 * Each remembers what it last drew and redraws only its own box when that changes, so a frame pushes little. */

/* thousands with a space ("4 250"), tenths with a point ("14.7") */
inline void fmtInt(char *o, long v) {
    char t[16]; int n = 0; bool neg = v < 0; if (neg) v = -v;
    do { if (n && n % 4 == 3) t[n++] = ' '; t[n++] = (char)('0' + v % 10); v /= 10; } while (v);
    int k = 0; if (neg) o[k++] = '-';
    while (n) o[k++] = t[--n];
    o[k] = 0;
}
inline void fmtX10(char *o, long v) {
    bool neg = v < 0; if (neg) v = -v;
    char w[16]; fmtInt(w, v / 10);
    snprintf(o, 20, "%s%s.%ld", neg ? "-" : "", w, v % 10);
}

/* A line of up to three runs of text (a figure and its unit), anchored left, centre or right on its baseline. */
struct TextLine {
    enum { LEFT, CENTRE, RIGHT };
    struct Run { const du_font_t *f; char s[24]; uint8_t ink; int spacing; int gap; };
    int x = 0, y = 0, align = LEFT;
    Run run[3]; int n = 0;
    int bx0 = 0, by0 = 0, bx1 = -1, by1 = -1;      /* what it last covered */
    char key[96] = "";                              /* its last content, inks included */

    void place(int x_, int y_, int a) { x = x_; y = y_; align = a; }
    void begin() { n = 0; }
    void add(const du_font_t &f, const char *s, uint8_t ink, int gap = 0, int spacing = 0) {
        if (n >= 3) return;
        Run &r = run[n++]; r.f = &f; size_t k = strlen(s); if (k > sizeof r.s - 1) k = sizeof r.s - 1; memcpy(r.s, s, k); r.s[k] = 0;
        r.ink = ink; r.gap = gap; r.spacing = spacing;
    }
    int width() const {
        int w = 0;
        for (int i = 0; i < n; i++) w += Gfx::width(*run[i].f, run[i].s, run[i].spacing) + (i ? run[i].gap : 0);
        return w;
    }
    /* draw if it changed; true when it did */
    template <class FB> bool draw(FB &fb, const Gfx &g, bool force = false) {
        char k[96]; int p = 0;
        for (int i = 0; i < n && p < 90; i++) p += snprintf(k + p, sizeof k - p, "%s|%d|", run[i].s, run[i].ink);
        k[p] = 0;
        if (!force && !strcmp(k, key)) return false;
        strcpy(key, k);
        if (bx1 >= bx0) fb.fillRect(bx0, by0, bx1 - bx0 + 1, by1 - by0 + 1, 0);
        int w = width(), x0 = align == LEFT ? x : align == CENTRE ? x - w / 2 : x - w;
        int top = 0, bot = 0;                      /* the glyphs' own reach above and below the baseline */
        for (int i = 0; i < n; i++) Gfx::extent(*run[i].f, run[i].s, top, bot);
        int pen = x0;
        for (int i = 0; i < n; i++) { if (i) pen += run[i].gap; pen = g.text(fb, *run[i].f, pen, y, run[i].s, run[i].ink, run[i].spacing); }
        bx0 = x0 - 2; bx1 = x0 + w + 2; by0 = y - top - 1; by1 = y + bot + 1;
        if (bx1 <= bx0 + 4 || top + bot == 0) { bx0 = 0; bx1 = -1; }      /* nothing drawn */
        return true;
    }
};

/* A gauge: its label, its figure and unit, its rounded bar - every part in the gauge's ink (green, or the warning
 * fade's when its reading is abnormal, D-750). */
struct Gauge {
    TextLine label, value;
    float bx = 0, by = 0, bw = 0, bh = 0;
    int lastFill = -1; uint8_t lastInk = 0xFF;
    template <class FB> void draw(FB &fb, const Gfx &g, const char *lab, const char *val, const char *unit, float frac,
                                  float sev, bool valid, bool force) {
        uint8_t ink = valid ? warn_ink(sev) : INK_G;
        label.begin(); label.add(FONT_LAB18, lab, valid && sev > 0 ? ink : INK_GD, 0, 1); label.draw(fb, g, force);
        value.begin();
        value.add(FONT_VAL30, valid ? val : "- -", valid ? ink : INK_GD);
        value.add(FONT_UNIT15, unit, valid && sev > 0 ? ink : INK_GD, 5);
        value.draw(fb, g, force);
        if (frac < 0) frac = 0; if (frac > 1) frac = 1;
        int fill = valid ? (int)(frac * bw + 0.5f) : 0;
        if (!force && fill == lastFill && ink == lastInk) return;
        lastFill = fill; lastInk = ink;
        fb.fillRect((int)bx - 1, (int)by - 1, (int)bw + 3, (int)bh + 3, 0);
        g.roundRect(fb, bx, by, bw, bh, bh / 2, INK_TROUGH);
        if (fill >= (int)bh) g.roundRect(fb, bx, by, (float)fill, bh, bh / 2, ink);
    }
};

/* The tach: a shallow arc across the top. Its track, the redline's zone, the fill to the rpm - green, fading yellow
 * through orange to red from du_warn_rpm's first band to the redline. Redrawn only between the old fill's end and
 * the new's. */
struct Tach {
    float cx = 640, cy = 0, R = 0, a0 = 0, hw = 10;
    int lastRpm = -1;
    static const int MAXR = 8000;
    void place(float half, float sag, float y0, float width) {
        R = (half * half + sag * sag) / (2 * sag); cy = y0 + R; a0 = asinf(half / R); hw = width / 2;
    }
    void at(float f, float r, float &x, float &y) const { float a = -a0 + 2 * a0 * f; x = cx + r * sinf(a); y = cy - r * cosf(a); }
    float fracAtX(float x) const { float a = asinf((x - cx) / R); return (a + a0) / (2 * a0); }
    /* the distance from a point to a band of the arc from f0 to f1 (round ends), less the half width */
    float bandDist(float px, float py, float f0, float f1) const {
        float dx = px - cx, dy = cy - py, d = sqrtf(dx * dx + dy * dy), a = atan2f(dx, dy);
        float fa = (a + a0) / (2 * a0);
        if (fa >= f0 && fa <= f1) return fabsf(d - R) - hw;
        float ex, ey; at(fa < f0 ? f0 : f1, R, ex, ey);
        return sqrtf((px - ex) * (px - ex) + (py - ey) * (py - ey)) - hw;
    }
    static uint8_t inkAt(float f) {
        float rpm = f * MAXR;
        return warn_ink(warn_sev(rpm, DU_WARN_RPM_1, DU_WARN_RPM_2, DU_WARN_RPM_3, false));
    }
    template <class FB> void drawStatic(FB &fb, const Gfx &g, int W) {
        for (int k = 0; k <= 16; k++) {
            float f = k / 16.0f, x0, y0, x1, y1;
            at(f, R - hw - 5, x0, y0); at(f, R - hw - ((k & 1) ? 9.5f : 14.0f), x1, y1);
            g.line(fb, x0, y0, x1, y1, (k & 1) ? 1.3f : 2.0f, k >= 14 ? INK_TICKRED : INK_GRID);
            if (!(k & 1)) {
                float tx, ty; at(f, R - hw - 28, tx, ty);
                char s[2] = { (char)('0' + k / 2), 0 };
                int w = Gfx::width(FONT_TICK16, s);
                g.text(fb, FONT_TICK16, (int)(tx - w / 2.0f), (int)(ty + 6), s, k >= 14 ? INK_TICKRED : INK_GD);
            }
        }
        (void)W;
        lastRpm = -1;
    }
    /* the band's pixels between x0 and x1 */
    template <class FB> void band(FB &fb, int x0, int x1, float fFill, int W, int H, int TILE_) {
        float xa, ya, xb, yb; at(0, R, xa, ya); at(1, R, xb, yb);
        if (x0 < (int)(xa - hw - 2)) x0 = (int)(xa - hw - 2);
        if (x1 > (int)(xb + hw + 2)) x1 = (int)(xb + hw + 2);
        for (int x = x0; x <= x1; x++) {
            float fx = x + 0.5f; if (fx < cx - R) continue;
            float yc = cy - sqrtf(R * R - (fx - cx) * (fx - cx));
            for (int y = (int)(yc - hw - 3); y <= (int)(yc + hw + 3); y++) {
                if (x < 0 || y < 0 || x >= W || y >= H) continue;
                float py = y + 0.5f;
                uint8_t lt = cov_level(bandDist(fx, py, 0, 1));
                uint8_t lf = fFill > 0.002f ? cov_level(bandDist(fx, py, 0, fFill)) : 0;
                float fa = fracAtX(fx);
                uint8_t v;
                if (lf && lf >= lt) v = px_idx(inkAt(fa), lf);
                else if (lt) v = px_idx(fa >= 7.0f / 8 ? INK_REDZONE : INK_TROUGH, lt);
                else v = 0;
                if (fb.buf[y * W + x] != v) { fb.buf[y * W + x] = v; fb.pixelsWritten++; fb.markTile(x / TILE_, y / TILE_); }
            }
        }
    }
    template <class FB> void draw(FB &fb, int rpm, bool valid, int W, int H, int TILE_, bool force) {
        if (!valid) rpm = 0;
        if (rpm < 0) rpm = 0; if (rpm > MAXR) rpm = MAXR;
        if (!force && rpm == lastRpm) return;
        float f0 = lastRpm < 0 ? 1.0f : (float)lastRpm / MAXR, f1 = (float)rpm / MAXR;
        float xa, ya, xb, yb; at(f0 < f1 ? f0 : f1, R, xa, ya); at(f0 < f1 ? f1 : f0, R, xb, yb);
        if (force || lastRpm < 0) { at(0, R, xa, ya); at(1, R, xb, yb); }
        band(fb, (int)(xa - hw - 3), (int)(xb + hw + 3), f1, W, H, TILE_);
        lastRpm = rpm;
    }
};

/* The G meter: rings, the cross, the dot and its fading trail (the last few positions). */
struct GMeter2 {
    float cx = 0, cy = 0, r = 100;
    static const int TRAIL = 10;
    float tx[TRAIL] = {}, ty[TRAIL] = {}; int nt = 0;
    int lastX = -9999, lastY = -9999;
    template <class FB> void rings(FB &fb, const Gfx &g) {
        g.disc(fb, cx, cy, r, INK_BOX);
        g.ring(fb, cx, cy, r, 1.4f, INK_GRID);
        g.ring(fb, cx, cy, r * 2 / 3, 1.0f, INK_GRID);
        g.ring(fb, cx, cy, r / 3, 1.0f, INK_GRID);
        g.line(fb, cx - r, cy, cx + r, cy, 1.0f, INK_GRID);
        g.line(fb, cx, cy - r, cx, cy + r, 1.0f, INK_GRID);
    }
    template <class FB> void draw(FB &fb, const Gfx &g, int lat, int lon, bool valid, bool force) {
        if (!valid) { lat = 0; lon = 0; }
        if (lat > 100) lat = 100; if (lat < -100) lat = -100;     /* full scale is the ring */
        if (lon > 100) lon = 100; if (lon < -100) lon = -100;
        float x = cx + lat * (r - 8) / 100.0f, y = cy - lon * (r - 8) / 100.0f;
        int ix = (int)x, iy = (int)y;
        if (!force && ix == lastX && iy == lastY) return;
        lastX = ix; lastY = iy;
        for (int i = TRAIL - 1; i > 0; i--) { tx[i] = tx[i - 1]; ty[i] = ty[i - 1]; }
        tx[0] = x; ty[0] = y; if (nt < TRAIL) nt++;
        fb.fillRect((int)(cx - r - 2), (int)(cy - r - 2), (int)(2 * r + 5), (int)(2 * r + 5), 0);
        rings(fb, g);
        for (int i = nt - 1; i >= 1; i--) g.disc(fb, tx[i], ty[i], 3.0f, INK_GDARK, (uint8_t)(15 - i * 14 / TRAIL));
        g.disc(fb, x, y, 7.3f, valid ? INK_G : INK_GRID);
    }
};

/* the turn arrows and the high-beam mark: lit, or their dim off ink */
inline void arrowPts(float *p, float x, float y, int dir) {         /* the concept's arrow, a third smaller */
    const float a[14] = { 0, 0, 21.3f, -14.7f, 21.3f, -6, 40, -6, 40, 6, 21.3f, 6, 21.3f, 14.7f };
    for (int i = 0; i < 7; i++) { p[2 * i] = x + dir * a[2 * i]; p[2 * i + 1] = y + a[2 * i + 1]; }
}

/* ================= pages ================= */
enum Page : uint8_t { PAGE_DRIVE = 0, PAGE_DIAG, PAGE_TRIP, PAGE_COUNT };

/* PMU channel names, indexed 0..23 = O1..O24. Matches SPEC.md. */
static const char *CH_NAME[PMU_CHANNELS] = {
    "MOTOR BUS", "HEAD LOW",  "HEAD HIGH", "DEFOG",
    "FUEL PUMP", "TAIL PARK", "COMFORT 1", "WIPE LOW",
    "WIPE HIGH", "ACCESSORY", "COMFORT 2", "IGNITION",
    "BP ECU",    "FAN RLY",   "STARTER",   "BLOWER",
    "TURN L",    "TURN R",    "HATCH REL", "FDOOR REL",
    "SPARE 21",  "KEEPALIVE", "SPARE 23",  "SPARE 24"   /* pins.csv as of D-815 (Y144) */
};

/* ================= the cluster ================= */
class Cluster {
public:
    /* The layout (D-750): the concept at 1920 x 720 over 1.5. Three columns, their centres 420 apart, under the
     * tach's band, scaled to fill it (his word: "scale things to be latger beloow the tack"); the left's heading, the
     * middle's rpm and the right's first gauge share the band's first line; the G figure, the grid's foot and the last
     * gauge's bar its last. */
    static const int LX = 255, CX = 640, RX = 1025;
    static const int TOP = 144, BOT = 462;
    Gfx gfx { SCR_W, SCR_H, TILE };
    Tach tach;
    GMeter2 gm;
    TextLine speed, mph, rpmLine, heading, pitch, gLine, gearLine, afrLine, odo, trip, brake;
    Gauge gauges[6];
    struct { bool l = false, r = false, hb = false, init = false; } tt;
    uint8_t frame = 0;

    /* where the gauges' rows fall: the first label on TOP + 2, the last bar's foot on BOT + 5 */
    static float rowY(int k) { return TOP + k * ((BOT + 8 - 23.0f - TOP) / 5.0f); }   /* the last bar's foot at BOT + 8 */
    /* the grid's boxes: 153 x 40, 13 apart across and 11 down, the lower row's foot just under the band's last line */
    static constexpr float BOX_W = 180.0f, BOX_H = 52.0f, BOX_GX = 14.0f, BOX_GY = 12.0f;
    /* the high-beam mark's corner (it is 39 x 27): his word (2026-10-20), between the G meter and the grid, level with
       the grid's middle and as far from the meter's rim as from the boxes (34 px each way) */
    static const int HB_X = 381, HB_Y = 397;
    static float boxX(int k) { return (k % 2) ? CX + BOX_GX / 2 : CX - BOX_GX / 2 - BOX_W; }
    static float boxY(int k) { return (BOT + 8.0f) - 2 * BOX_H - BOX_GY + (k / 2) * (BOX_H + BOX_GY); }

    void layout() {
        tach.cx = CX; tach.place(520.0f, 36.7f, 29.3f, 20.0f);
        gm.cx = LX; gm.cy = (TOP + BOT) / 2.0f - 4.0f; gm.r = 126;
        /* his word (2026-10-20): one gap from the tach's figures to the rpm, the rpm to the speed, and MPH to the boxes
           (32 px each, MPH kept under its figure) - measured off the glyphs: the 4 ends on 72, the boxes start on 354 */
        rpmLine.place(CX, TOP - 16, TextLine::CENTRE);
        speed.place(CX, TOP + 151, TextLine::CENTRE);
        mph.place(CX, TOP + 178, TextLine::CENTRE);
        /* the 2 x 2 grid of boxed figures under the speed (his word): GEAR | AFR over ODO | TRIP */
        TextLine *cell[4] = { &gearLine, &afrLine, &odo, &trip };
        for (int k = 0; k < 4; k++) cell[k]->place((int)(boxX(k) + BOX_W / 2), (int)(boxY(k) + BOX_H / 2 + 9.5f), TextLine::CENTRE);
        brake.place(CX - 150, TOP - 16, TextLine::RIGHT);       /* on the rpm's line */
        heading.place(LX + 12, TOP, TextLine::RIGHT);
        pitch.place(LX + 58, TOP, TextLine::LEFT);
        gLine.place(LX, BOT, TextLine::CENTRE);
        for (int k = 0; k < 6; k++) {
            float y = rowY(k);
            gauges[k].label.place(RX - 150, (int)y, TextLine::LEFT);
            gauges[k].value.place(RX + 150, (int)(y + 2), TextLine::RIGHT);
            gauges[k].bx = RX - 150.0f; gauges[k].by = y + 11.0f; gauges[k].bw = 300.0f; gauges[k].bh = 12.0f;
        }
    }

    /* Drawn once a page change: the tach's ticks and figures, MPH, the gear / AFR panels, the G meter's rings. */
    void drawStatic(Framebuffer &fb, bool grid = true) {
        (void)grid;
        fb.clearAll(C_BLACK);
        tach.drawStatic(fb, gfx, SCR_W);
        mph.begin(); mph.add(FONT_MPH20, "MPH", INK_GD, 0, 6); mph.draw(fb, gfx, true);
        for (int k = 0; k < 4; k++) {
            gfx.roundRect(fb, boxX(k), boxY(k), BOX_W, BOX_H, 9.3f, INK_BOXLINE);
            gfx.roundRect(fb, boxX(k) + 1, boxY(k) + 1, BOX_W - 2, BOX_H - 2, 8.3f, INK_BOX);
        }
        gm.rings(fb, gfx);
        invalidate();
    }

    /* Called every frame. Only what changed is redrawn. */
    void update(Framebuffer &fb, const VehicleState &s) {
        if (page != PAGE_DRIVE) { if (page == PAGE_DIAG) updateDiag(fb, s); return; }
        bool force = !tt.init;
        char a[24], b[24];

        tach.draw(fb, s.rpm, s.sRpm == SENSOR_OK, SCR_W, SCR_H, TILE, force);
        rpmLine.begin();
        if (s.sRpm == SENSOR_OK) fmtInt(a, s.rpm); else strcpy(a, "- -");
        rpmLine.add(FONT_VAL30, a, INK_G); rpmLine.add(FONT_UNIT15, "RPM", INK_GD, 8);
        rpmLine.draw(fb, gfx, force);

        speed.begin();
        if (s.sSpeed == SENSOR_OK) snprintf(a, sizeof a, "%d", s.speed < 0 ? 0 : s.speed > 199 ? 199 : s.speed);
        else strcpy(a, "--");
        speed.add(FONT_SPEED, a, s.sSpeed == SENSOR_OK ? INK_G : INK_GD, 0, -3);
        speed.draw(fb, gfx, force);

        gearLine.begin();
        if (s.sGear == SENSOR_OK) { if (s.gear <= 0) strcpy(a, "N"); else snprintf(a, sizeof a, "%d", s.gear); } else strcpy(a, "-");
        gearLine.add(FONT_VAL26, a, INK_G); gearLine.add(FONT_UNIT15, "GEAR", INK_GD, 7); gearLine.draw(fb, gfx, force);

        afrLine.begin();
        bool afrOk = s.sAfr == SENSOR_OK, afrFlag = s.sAfr == SENSOR_RANGE;
        if (afrOk) fmtX10(a, s.afrX10); else strcpy(a, afrFlag ? "ERR" : "- -");
        afrLine.add(FONT_VAL26, a, afrFlag ? INK_W5 : afrOk ? INK_G : INK_GD);
        afrLine.add(FONT_UNIT15, "AFR", afrFlag ? INK_W5 : INK_GD, 6);
        afrLine.draw(fb, gfx, force);

        /* the warning with no gauge of its own: the brake, lit only while on */
        brake.begin(); brake.add(FONT_LAB18, s.wBrake ? "BRAKE" : "", INK_W5, 0, 2); brake.draw(fb, gfx, force);

        /* heading and pitch */
        static const char *DIRS[8] = { "N", "NE", "E", "SE", "S", "SW", "W", "NW" };
        bool imu = s.sImu == SENSOR_OK;
        int hd = ((s.headingDeg % 360) + 360) % 360;
        heading.begin();
        heading.add(FONT_VAL30, imu ? DIRS[((hd + 22) / 45) % 8] : "-", imu ? INK_G : INK_GD);
        snprintf(a, sizeof a, "%03d\xC2\xB0", hd);
        heading.add(FONT_VAL30, imu ? a : "", INK_GD, 9);
        heading.draw(fb, gfx, force);
        pitch.begin();
        snprintf(b, sizeof b, "%+d\xC2\xB0", s.pitchDeg);
        pitch.add(FONT_VAL30, imu ? b : "- -", imu ? INK_G : INK_GD, 0);
        if (pitch.draw(fb, gfx, force)) {
            float p[6] = { (float)LX + 30, (float)TOP, (float)LX + 50, (float)TOP, (float)LX + 40, (float)TOP - 18 };
            gfx.poly(fb, p, 3, INK_GD);
        }

        /* the G meter at a third of the frame rate, its figure */
        if (force || (++frame % 3) == 0) gm.draw(fb, gfx, s.latGx100, s.lonGx100, imu, force);
        int sq = s.latGx100 * s.latGx100 + s.lonGx100 * s.lonGx100, mag = 0;
        while ((mag + 1) * (mag + 1) <= sq) mag++;
        gLine.begin(); fmtX10(a, mag / 10);
        gLine.add(FONT_VAL30, imu ? a : "- -", imu ? INK_G : INK_GD); gLine.add(FONT_UNIT15, "G", INK_GD, 8);
        gLine.draw(fb, gfx, force);

        /* the odometer and the trip */
        odo.begin(); fmtInt(a, (long)(s.odoX10 / 10)); odo.add(FONT_VAL26, a, INK_G); odo.add(FONT_UNIT15, "ODO", INK_GD, 7); odo.draw(fb, gfx, force);
        trip.begin(); fmtX10(a, (long)s.tripX10); trip.add(FONT_VAL26, a, INK_G); trip.add(FONT_UNIT15, "TRIP", INK_GD, 7); trip.draw(fb, gfx, force);

        /* the six gauges, each warning in place (D-750) */
        bool running = s.sRpm == SENSOR_OK && s.rpm > ENGINE_RUN_RPM && s.runMs >= OIL_GRACE_MS;
        int waterF = (s.waterC * 9) / 5 + 32, oilTF = (s.oilTempC * 9) / 5 + 32, psi = (s.oilPressCbar * 145 + 500) / 1000;
        snprintf(a, sizeof a, "%d", waterF);
        gauges[0].draw(fb, gfx, "WATER", a, "\xC2\xB0" "F", (waterF - 100) / 160.0f,
                       warn_sev(s.waterC, DU_WARN_WATER_C_1, DU_WARN_WATER_C_2, DU_WARN_WATER_C_3, false), s.sWater == SENSOR_OK, force);
        snprintf(a, sizeof a, "%d", psi);
        gauges[1].draw(fb, gfx, "OIL PRESS", a, "psi", s.oilPressCbar / 700.0f,
                       running ? warn_sev(s.oilPressCbar, du_oil_min_cbar(s.rpm) * DU_WARN_OIL_PRESS_PCT_1 / 100.0f,
                                          du_oil_min_cbar(s.rpm) * DU_WARN_OIL_PRESS_PCT_2 / 100.0f,
                                          du_oil_min_cbar(s.rpm) * DU_WARN_OIL_PRESS_PCT_3 / 100.0f, true) : 0,
                       s.sOilP == SENSOR_OK, force);
        snprintf(a, sizeof a, "%d", oilTF);
        gauges[2].draw(fb, gfx, "OIL TEMP", a, "\xC2\xB0" "F", (oilTF - 100) / 200.0f,
                       warn_sev(s.oilTempC, DU_WARN_OIL_TEMP_C_1, DU_WARN_OIL_TEMP_C_2, DU_WARN_OIL_TEMP_C_3, false), s.sOilT == SENSOR_OK, force);
        snprintf(a, sizeof a, "%d", s.fuelPct);
        gauges[3].draw(fb, gfx, "FUEL", a, "%", s.fuelPct / 100.0f,
                       warn_sev(s.fuelPct, DU_WARN_FUEL_PCT_1, DU_WARN_FUEL_PCT_2, DU_WARN_FUEL_PCT_3, true), s.sFuel == SENSOR_OK, force);
        fmtX10(a, s.voltsX10);
        float sv = warn_sev(s.voltsX10, DU_WARN_VOLTS_LOW_X10_1, DU_WARN_VOLTS_LOW_X10_2, DU_WARN_VOLTS_LOW_X10_3, true);
        float sh = warn_sev(s.voltsX10, DU_WARN_VOLTS_HIGH_X10_1, DU_WARN_VOLTS_HIGH_X10_2, DU_WARN_VOLTS_HIGH_X10_3, false);
        if (sh > sv) sv = sh;
        if (s.charge) sv = 1.0f;                       /* the charge lamp line folds into the volts gauge */
        gauges[4].draw(fb, gfx, "VOLTS", a, "V", (s.voltsX10 - 100) / 60.0f, sv, s.sVolts == SENSOR_OK, force);
        snprintf(a, sizeof a, "%d", s.battPct);
        gauges[5].draw(fb, gfx, "BATTERY", a, "%", s.battPct / 100.0f,
                       warn_sev(s.battPct, DU_WARN_BATTERY_PCT_1, DU_WARN_BATTERY_PCT_2, DU_WARN_BATTERY_PCT_3, true), s.sBatt == SENSOR_OK, force);

        /* the tell-tales */
        if (force || s.turnL != tt.l || s.turnR != tt.r || s.highBeam != tt.hb) {
            float p[14];
            fb.fillRect(40, 30, 72, 40, 0); fb.fillRect(SCR_W - 112, 30, 72, 40, 0);
            arrowPts(p, 48, 52, 1); gfx.poly(fb, p, 7, s.turnL ? INK_G : INK_OFF);
            arrowPts(p, SCR_W - 48, 52, -1); gfx.poly(fb, p, 7, s.turnR ? INK_G : INK_OFF);
            /* the high-beam mark: the lamp's lens (two curves) and three level beams before it */
            float hx = HB_X, hy = HB_Y;
            fb.fillRect((int)hx - 4, (int)hy - 4, 48, 36, 0);
            uint8_t hi = s.highBeam ? INK_G : INK_OFF;
            float px = hx + 26.7f, py = hy + 2.7f;
            for (int i = 1; i <= 12; i++) {                  /* q(-14.7, 12) to (0, 24) and q(21.3, -12) back */
                float t0 = (i - 1) / 12.0f, t1 = i / 12.0f;
                float ax = hx + 26.7f + 2 * (1 - t0) * t0 * -14.7f, ay = hy + 2.7f + 24 * t0 * t0 + 2 * (1 - t0) * t0 * 12;
                float bx = hx + 26.7f + 2 * (1 - t1) * t1 * -14.7f, by = hy + 2.7f + 24 * t1 * t1 + 2 * (1 - t1) * t1 * 12;
                gfx.line(fb, ax, ay, bx, by, 2.6f, hi);
                float cx_ = hx + 26.7f + 2 * (1 - t0) * t0 * 21.3f, cy_ = hy + 2.7f + 24 * t0 * t0 + 2 * (1 - t0) * t0 * 12;
                float dx_ = hx + 26.7f + 2 * (1 - t1) * t1 * 21.3f, dy_ = hy + 2.7f + 24 * t1 * t1 + 2 * (1 - t1) * t1 * 12;
                gfx.line(fb, cx_, cy_, dx_, dy_, 2.6f, hi);
            }
            (void)px; (void)py;
            for (int i = 0; i < 3; i++) gfx.line(fb, hx + 1, hy + 6.7f + i * 8, hx + 13, hy + 6.7f + i * 8, 2.6f, hi);
            tt.l = s.turnL; tt.r = s.turnR; tt.hb = s.highBeam;
        }
        tt.init = true;
    }

    /* ================= page control ================= */
    Page page = PAGE_DRIVE;

    /* Widgets cache their previous state. After any full repaint they must be
     * told to start again. Lives here, not in the host - it was drifting out
     * of date every time a widget was added. */
    void invalidate() {
        tt.init = false;
        tach.lastRpm = -1;
        gm.lastX = -9999; gm.nt = 0;
        TextLine *t[11] = { &speed, &mph, &rpmLine, &heading, &pitch, &gLine, &gearLine, &afrLine, &odo, &trip, &brake };
        for (int i = 0; i < 11; i++) { t[i]->key[0] = 0; t[i]->bx1 = -1; }
        for (int k = 0; k < 6; k++) {
            gauges[k].label.key[0] = 0; gauges[k].label.bx1 = -1;
            gauges[k].value.key[0] = 0; gauges[k].value.bx1 = -1;
            gauges[k].lastFill = -1; gauges[k].lastInk = 0xFF;
        }
    }

    void setPage(Framebuffer &fb, Page p, bool grid = false) {
        page = p;
        invalidate();
        switch (p) {
            case PAGE_DIAG:  drawStaticDiag(fb);  break;
            case PAGE_TRIP:  drawStaticTrip(fb);  break;
            default:         drawStatic(fb, grid); break;
        }
    }
    void nextPage(Framebuffer &fb) {
        setPage(fb, (Page)((page + 1) % PAGE_COUNT));
    }

    /* ================= diagnostics page =================
     * 24 channels, live current, soft-fuse setpoint, state.
     * Read while parked, so a 2 Hz full redraw of the dynamic area is fine -
     * that is what makes this page affordable at all. */
    static const int DG_ROWS = 12;
    static const int DG_TOP  = 56, DG_STEP = 34;
    static const int DG_COL0 = 18, DG_COL1 = 658;
    static const int DG_TAG = 0, DG_NAME = 46, DG_CUR = 164,   /* NAME past "O24" (36 px): X-007 render */
                     DG_LIM = 234, DG_BAR = 298, DG_BAR_W = 200;

    void drawStaticDiag(Framebuffer &fb) {
        fb.clearAll(C_BLACK);
        drawText(fb, "PMU CHANNELS", 18, 16, 3, C_MID);
        drawText(fb, "A     LIMIT", DG_COL0 + DG_CUR, 39, 1, C_DIM);   /* under the title, over the rule (X-007) */
        drawText(fb, "A     LIMIT", DG_COL1 + DG_CUR, 39, 1, C_DIM);
        fb.fillRect(18, 48, SCR_W - 36, 1, C_MID);

        for (int i = 0; i < PMU_CHANNELS; i++) {
            int col = (i < DG_ROWS) ? DG_COL0 : DG_COL1;
            int y   = DG_TOP + (i % DG_ROWS) * DG_STEP;
            drawText(fb, "O", col + DG_TAG, y, 2, C_DIM);
            drawNum(fb, i + 1, col + DG_TAG + 12, y, 2, C_DIM);
            drawText(fb, CH_NAME[i], col + DG_NAME, y, 2, C_MID);
        }
    }

    void updateDiag(Framebuffer &fb, const VehicleState &s) {
        for (int i = 0; i < PMU_CHANNELS; i++) {
            int col = (i < DG_ROWS) ? DG_COL0 : DG_COL1;
            int y   = DG_TOP + (i % DG_ROWS) * DG_STEP;

            uint8_t st = s.chState[i];
            uint8_t c  = (st == 2) ? C_RED : (st == 3) ? C_AMBER
                       : (st == 1) ? C_GREEN : C_DIM;

            /* clear only the dynamic span of the row */
            fb.fillRect(col + DG_CUR, y, DG_BAR + DG_BAR_W - DG_CUR, 16, C_BLACK);

            drawNum(fb, s.chCurrent[i], col + DG_CUR, y, 2, c, 2);
            drawNum(fb, s.chLimit[i],   col + DG_LIM, y, 2, C_DIM, 2);

            /* proportion of limit, so a channel near its trip point is obvious */
            int lit = s.chLimit[i] ? (s.chCurrent[i] * DG_BAR_W) / s.chLimit[i] : 0;
            if (lit > DG_BAR_W) lit = DG_BAR_W;
            fb.fillRect(col + DG_BAR, y + 3, DG_BAR_W, 10, C_DIM);
            if (lit > 0) fb.fillRect(col + DG_BAR, y + 3, lit, 10, c);
        }
    }

    /* Trip page static frame. Values are drawn by drawTripPage() in stats.h,
     * which is where the Stats struct lives. */
    void drawStaticTrip(Framebuffer &fb) {
        fb.clearAll(C_BLACK);
        drawText(fb, "TRIP", 18, 16, 3, C_MID);
        fb.fillRect(18, 48, SCR_W - 36, 1, C_MID);
    }
};

#endif /* CLUSTER_CORE_H */
