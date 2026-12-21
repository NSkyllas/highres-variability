// Daily fields are in physical units. Each series has 30 years, starting in
// 1990.
#include <algorithm>
#include <cmath>
#include <numeric>
#include <vector>
using namespace std;
constexpr int D = 10957, Y = 30, K = 23, EXTRA = 9, M = 6 * K + EXTRA + 12 * 5;
static int run(int &n, bool flag, int best) {
  n = flag ? n + 1 : 0;
  return max(best, n);
}
static void series(const float *a, const int *bounds, const int *doy,
                   float *z) {
  const float *lo = a + D, *hi = lo + D, *p = hi + D;
  double sum[365] = {}, annual[Y][365] = {}, clim[D];
  int count[365] = {}, valid[Y][365] = {};
  for (int y = 0; y < Y; y++)
    for (int i = bounds[y * 12]; i < bounds[y * 12 + 12]; i++) {
      int j = doy[i];
      if (j >= 0 && isfinite(a[i])) {
        sum[j] += a[i];
        count[j]++;
        annual[y][j] = a[i];
        valid[y][j] = 1;
      }
    }
  for (int y = 0; y < Y; y++) {
    double s = 0;
    int n = 0;
    auto add = [&](int j, int w) {
      j = (j + 365) % 365;
      s += w * (sum[j] - annual[y][j]);
      n += w * (count[j] - valid[y][j]);
    };
    for (int j = -15; j <= 15; j++)
      add(j, 1);
    double cycle[365];
    for (int j = 0; j < 365; j++) {
      cycle[j] = n >= 310 ? s / n : NAN;
      add(j - 15, -1);
      add(j + 16, 1);
    }
    const int *b = bounds + y * 12;
    for (int i = b[0]; i < b[12]; i++)
      clim[i] = doy[i] < 0 ? (cycle[58] + cycle[59]) / 2 : cycle[doy[i]];
    int starts[] = {0, -1, 2, 5, 8, 3}, ends[] = {12, 2, 5, 8, 11, 9};
    for (int w = 0; w < 18; w++) {
      if (w == 1 && !y)
        continue;
      int first = b[w < 6 ? starts[w] : w - 6],
          last = b[w < 6 ? ends[w] : w - 5], len = last - first;
      double t = 0, l = 0, h = 0, r = 0, wetmm = 0, g = 0, change = 0, u = 0,
             v = 0, xy = 0, prev = 0, initial = 0;
      int frost = 0, summer = 0, wet = 0, dr = 0, wr = 0, cr = 0, hr = 0,
          dry = 0, rain = 0, cold = 0, hot = 0;
      int onset = -1, end = -1, on = 0, off = 0, lf = -1, ff = -1,
          threshold[3] = {100, 250, 500}, date[3] = {-1, -1, -1};
      double tn = 1e9, tx = -1e9, rx = 0, rx5 = 0, roll = 0;
      for (int i = first; i < last; i++) {
        t += a[i];
        l += lo[i];
        h += hi[i];
        r += p[i];
        if (w >= 6)
          continue;
        double e = a[i] - clim[i];
        u += e;
        v += e * e;
        if (i > first) {
          xy += prev * e;
          change += abs(a[i] - a[i - 1]);
        } else
          initial = e;
        prev = e;
        g += max(0., a[i] - 5.);
        frost += lo[i] < 0;
        summer += hi[i] > 25;
        if (p[i] >= 1) {
          wet++;
          wetmm += p[i];
        }
        dry = run(dr, p[i] < 1, dry);
        rain = run(wr, p[i] >= 1, rain);
        cold = run(cr, lo[i] < 0, cold);
        hot = run(hr, hi[i] >= 25, hot);
        tn = min(tn, double(lo[i]));
        tx = max(tx, double(hi[i]));
        rx = max(rx, double(p[i]));
        roll += p[i];
        if (i >= first + 5)
          roll -= p[i - 5];
        if (i >= first + 4)
          rx5 = max(rx5, roll);
        if (w == 0) {
          for (int j = 0; j < 3; j++)
            if (date[j] < 0 && g >= threshold[j])
              date[j] = i;
          if (i < b[6]) {
            if (lo[i] < 0)
              lf = i;
            on = a[i] > 5 ? on + 1 : 0;
            if (on == 6 && onset < 0)
              onset = i - 5;
          } else {
            if (lo[i] < 0 && ff < 0)
              ff = i;
            off = a[i] < 5 ? off + 1 : 0;
            if (off == 6 && end < 0)
              end = i - 5;
          }
        }
      }
      int base = w < 6 ? w * K : 6 * K + EXTRA + (w - 6) * 5;
      auto put = [&](int k, double val) { z[(base + k) * Y + y] = val; };
      put(0, t / len);
      put(1, l / len);
      put(2, h / len);
      put(3, r);
      put(4, (h - l) / len);
      if (w >= 6)
        continue;
      if (isfinite(t)) {
        put(5, g);
        put(6, change / (len - 1));
        if (isfinite(v)) {
          put(7, sqrt(max(0., (v - u * u / len) / (len - 1))));
          double left = u - prev, right = u - initial;
          double dl = v - prev * prev - left * left / (len - 1),
                 dh = v - initial * initial - right * right / (len - 1);
          if (dl > 1e-10 && dh > 1e-10)
            put(8, (xy - left * right / (len - 1)) / sqrt(dl * dh));
        }
      }
      if (isfinite(l)) {
        put(9, tn);
        put(10, frost);
        put(11, cold);
      }
      if (isfinite(h)) {
        put(12, tx);
        put(13, summer);
        put(14, hot);
      }
      if (isfinite(r)) {
        put(15, 100. * wet / len);
        if (wet)
          put(16, wetmm / wet);
        put(17, rx);
        put(18, rx5);
        put(19, dry);
        put(20, rain);
        put(21, 100. * (dry >= 14));
      }
      if (isfinite(l))
        put(22, 100. * (frost > 0));
      if (!w) {
        if (isfinite(t)) {
          for (int j = 0; j < 3; j++)
            if (date[j] >= 0)
              put(6 * K + j, date[j] - b[2]);
          if (onset >= 0)
            put(6 * K + 3, onset - b[2]);
          if (end >= 0)
            put(6 * K + 4, end - b[2]);
          if (onset >= 0 && end >= 0)
            put(6 * K + 5, end - onset);
        }
        if (isfinite(l)) {
          if (lf >= 0)
            put(6 * K + 6, lf - b[2]);
          if (ff >= 0)
            put(6 * K + 7, ff - b[2]);
          if (lf >= 0 && ff >= 0)
            put(6 * K + 8, ff - lf - 1);
        }
      }
    }
  }
}
static void summary(const float *x, float *out) {
  double t = 0, u = 0, tt = 0, tu = 0, uu = 0, vals[Y];
  int n = 0;
  for (int i = 0; i < Y; i++)
    if (isfinite(x[i])) {
      double v = x[i];
      vals[n++] = v;
      t += i;
      u += v;
      tt += i * i;
      tu += i * v;
      uu += v * v;
    }
  out[5] = n;
  if (n < 20)
    return;
  double s = tt - t * t / n, c = tu - t * u / n, q = uu - u * u / n;
  out[0] = u / n;
  out[1] = sqrt(max(0., q / (n - 1)));
  out[2] = sqrt(max(0., (q - c * c / s) / (n - 2)));
  out[3] = 10 * c / s;
  sort(vals, vals + n);
  auto quantile = [&](double p) {
    double j = p * (n - 1);
    int k = int(j);
    return vals[k] + (j - k) * (vals[k + 1] - vals[k]);
  };
  out[4] = quantile(.75) - quantile(.25);
}
extern "C" int metrics(int n, const float *a, const int *b, const int *d,
                       float *out, bool aggregate) {
#pragma omp parallel for num_threads(3)
  for (int i = 0; i < n; i++) {
    float z[M * Y];
    fill(z, z + M * Y, NAN);
    series(a + 4 * D * i, b, d, z);
    if (aggregate) {
      for (int j = 0; j < M; j++)
        summary(z + j * Y, out + 6 * (i * M + j));
    } else
      copy(z, z + M * Y, out + i * M * Y);
  }
  return M;
}
