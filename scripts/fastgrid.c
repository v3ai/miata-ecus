/* fastgrid.c: the grid search behind finish_route.py (built and loaded by fastgrid.py).

   The board window is a grid of nx x ny cells on nl copper layers, cell (l, j, i) at index (l * ny + j) * nx + i.
   Python rasterises the rules into byte masks (which cells a track may use, where a via may go, the start and goal
   copper); this file only searches them:

   dt_octile   distance from every cell to the nearest goal cell in 8-connected grid steps (1 and sqrt 2), ignoring
               obstacles: a lower bound on the true path length, so A* guided by it stays optimal
   astar       the cheapest path from the start copper to the goal copper (or, plane mode, to any via site outside
               the start copper): steps cost their length times the layer's cost, a change of direction costs BEND,
               a layer change (only where a via may go, only to via_layers) costs VIA. With a soft grid, a
               blocked cell with soft > 0 (other nets' tracks, for a rip-up search) is usable at that extra cost
               per mm (the caller raises it for a net ripped before: negotiated congestion). Returns
               the path as cell indexes from start to goal, or -1 (no path) / -2 (limit reached). */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define SQ2 1.41421356237309515f

void dt_octile(int nx, int ny, const uint8_t *goal, float *d) {
    const float INF = 1e30f;
    for (int k = 0; k < nx * ny; k++) d[k] = goal[k] ? 0.0f : INF;
    for (int j = 0; j < ny; j++)
        for (int i = 0; i < nx; i++) {
            float *c = &d[j * nx + i];
            if (i > 0 && d[j * nx + i - 1] + 1.0f < *c) *c = d[j * nx + i - 1] + 1.0f;
            if (j > 0) {
                if (d[(j - 1) * nx + i] + 1.0f < *c) *c = d[(j - 1) * nx + i] + 1.0f;
                if (i > 0 && d[(j - 1) * nx + i - 1] + SQ2 < *c) *c = d[(j - 1) * nx + i - 1] + SQ2;
                if (i < nx - 1 && d[(j - 1) * nx + i + 1] + SQ2 < *c) *c = d[(j - 1) * nx + i + 1] + SQ2;
            }
        }
    for (int j = ny - 1; j >= 0; j--)
        for (int i = nx - 1; i >= 0; i--) {
            float *c = &d[j * nx + i];
            if (i < nx - 1 && d[j * nx + i + 1] + 1.0f < *c) *c = d[j * nx + i + 1] + 1.0f;
            if (j < ny - 1) {
                if (d[(j + 1) * nx + i] + 1.0f < *c) *c = d[(j + 1) * nx + i] + 1.0f;
                if (i < nx - 1 && d[(j + 1) * nx + i + 1] + SQ2 < *c) *c = d[(j + 1) * nx + i + 1] + SQ2;
                if (i > 0 && d[(j + 1) * nx + i - 1] + SQ2 < *c) *c = d[(j + 1) * nx + i - 1] + SQ2;
            }
        }
}

typedef struct { float f, g; int32_t s; int8_t d; } node;

static void push(node *h, int64_t *n, node x) {
    int64_t k = (*n)++;
    while (k > 0) {
        int64_t p = (k - 1) / 2;
        if (h[p].f < x.f || (h[p].f == x.f && h[p].g >= x.g)) break;
        h[k] = h[p]; k = p;
    }
    h[k] = x;
}

static node pop(node *h, int64_t *n) {
    node top = h[0], x = h[--(*n)];
    int64_t k = 0;
    for (;;) {
        int64_t c = 2 * k + 1;
        if (c >= *n) break;
        if (c + 1 < *n && (h[c + 1].f < h[c].f || (h[c + 1].f == h[c].f && h[c + 1].g > h[c].g))) c++;
        if (x.f < h[c].f || (x.f == h[c].f && x.g >= h[c].g)) break;
        h[k] = h[c]; k = c;
    }
    h[k] = x;
    return top;
}

static const int DI[8] = {1, -1, 0, 0, 1, 1, -1, -1};
static const int DJ[8] = {0, 0, 1, -1, 1, -1, 1, -1};

/* free_ / own / goal: nl*ny*nx bytes; via: ny*nx bytes; lcost: nl floats; via_layers: nl bytes (1 = a via may land
   on this layer); h: ny*nx heuristic in grid steps (NULL in plane mode); G cell size (mm); soft: nl*ny*nx bytes or
   NULL (floats: a blocked cell with soft > 0 is usable at soft extra cost per mm; SOFT is unused, kept for the ABI).
   out: room for out_max cell indexes. Returns the path length in cells, -1 no path, -2 limit, -3 out too small. */
int64_t astar(int nx, int ny, int nl, const uint8_t *free_, const uint8_t *via, const uint8_t *own,
              const uint8_t *goal, const float *lcost, const uint8_t *via_layers, const float *h, float G,
              float VIA, float BEND, int plane, int64_t limit, float *cost_out, int32_t *out, int64_t out_max,
              const float *soft, float SOFT) {
    int64_t N = (int64_t)nl * nx * ny, A = (int64_t)nx * ny;
    float *cost = malloc(N * sizeof(float));
    int32_t *came = malloc(N * sizeof(int32_t));
    int8_t *cdir = malloc(N);
    int64_t cap = 1 << 20, n = 0;
    node *heap = malloc(cap * sizeof(node));
    float hmin = lcost[0];
    for (int l = 1; l < nl; l++) if (lcost[l] < hmin) hmin = lcost[l];
    for (int64_t k = 0; k < N; k++) { cost[k] = 1e30f; came[k] = -1; cdir[k] = -1; }
    for (int64_t s = 0; s < N; s++)
        if (own[s]) {
            float hh = plane ? 0.0f : h[s % A] * G * hmin;
            cost[s] = 0.0f;
            node x = {hh, 0.0f, (int32_t)s, -1};
            if (n == cap) { cap *= 2; heap = realloc(heap, cap * sizeof(node)); }
            push(heap, &n, x);
        }
    int64_t found = -1, steps = 0, ret = -1;
    while (n > 0) {
        node x = pop(heap, &n);
        int64_t s = x.s;
        if (x.g > cost[s] + 1e-6f) continue;
        int l = (int)(s / A), j = (int)((s % A) / nx), i = (int)(s % nx);
        if (!plane && goal[s]) { found = s; break; }
        if (plane && !own[s] && via[s % A]) { found = s; break; }
        if (++steps > limit) { ret = -2; break; }
        for (int k = 0; k < 8; k++) {
            int ni = i + DI[k], nj = j + DJ[k];
            if (ni < 0 || ni >= nx || nj < 0 || nj >= ny) continue;
            int64_t t = (int64_t)l * A + (int64_t)nj * nx + ni;
            int sc = soft && !(own[t] || goal[t] || free_[t]) && soft[t] > 0.0f;
            if (!(own[t] || goal[t] || free_[t] || sc)) continue;
            float step = G * (k < 4 ? 1.0f : SQ2);
            float ng = x.g + step * lcost[l] + ((x.d >= 0 && x.d != k) ? BEND : 0.0f) + (sc ? step * soft[t] : 0.0f);
            if (ng < cost[t]) {
                cost[t] = ng; came[t] = (int32_t)s; cdir[t] = (int8_t)k;
                float hh = plane ? 0.0f : h[t % A] * G * hmin;
                node y = {ng + hh, ng, (int32_t)t, (int8_t)k};
                if (n == cap) { cap *= 2; heap = realloc(heap, cap * sizeof(node)); }
                push(heap, &n, y);
            }
        }
        if (!plane && via[s % A]) {
            for (int ol = 0; ol < nl; ol++) {
                if (ol == l || !via_layers[ol]) continue;
                int64_t t = (int64_t)ol * A + (s % A);
                int sc = soft && !(own[t] || goal[t] || free_[t]) && soft[t] > 0.0f;
                if (!(own[t] || goal[t] || free_[t] || sc)) continue;
                float ng = x.g + VIA + (sc ? G * soft[t] : 0.0f);
                if (ng < cost[t]) {
                    cost[t] = ng; came[t] = (int32_t)s; cdir[t] = -1;
                    float hh = h[t % A] * G * hmin;
                    node y = {ng + hh, ng, (int32_t)t, -1};
                    if (n == cap) { cap *= 2; heap = realloc(heap, cap * sizeof(node)); }
                    push(heap, &n, y);
                }
            }
        }
    }
    if (found >= 0) {
        int64_t len = 0;
        for (int64_t s = found; s >= 0; s = came[s]) {
            if (len >= out_max) { len = -3; break; }
            out[len++] = (int32_t)s;
        }
        if (len > 0)
            for (int64_t a = 0, b = len - 1; a < b; a++, b--) { int32_t t = out[a]; out[a] = out[b]; out[b] = t; }
        *cost_out = cost[found];
        ret = len;
    }
    free(cost); free(came); free(cdir); free(heap);
    return ret;
}
