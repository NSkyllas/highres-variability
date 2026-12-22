#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;

// Four daily series per location, ordered tas, tasmin, tasmax, pr.
// Every yearly value is NaN unless its whole input window is observed.
namespace {
const int WIDTH = 93, SEASON = 183, MONTHS3 = 92;

bool complete(const float *x, int a, int b, int days) {
  if (a < 0 || b > days) return false;
  for (int t = a; t < b; ++t) if (!isfinite(x[t])) return false;
  return true;
}

// Favourable-day summaries. Runs stop at the window boundaries.
void windows(const float *tas, const float *lo, const float *pr, int a, int n, float *out) {
  const float limit[3] = {1, 2, 5};
  for (int r = 0; r < 3; ++r) {
    int total = 0, spells = 0, longest = 0, bridge = 0, starts = 0;
    int q[3] = {}, fit[3] = {}, run = 0, before = 0, stop = -9;
    for (int i = 0; i <= n; ++i) {
      const int t = a + i;
      const bool yes = i < n && tas[t] > 5 && lo[t] >= 0 && pr[t] < limit[r];
      if (yes) { ++run; ++total; continue; }
      if (run) {
        const int begin = i - run;
        ++spells;
        longest = max(longest, run);
        bridge = max(bridge, begin - stop == 1 ? before + 1 + run : run);
        for (int k = 0; k < 3; ++k) {
          q[k] += run >= 7 * (k + 1);
          fit[k] += run / (7 * (k + 1));
        }
        starts += max(0, run - 13);
        before = run;
        stop = i;
      }
      run = 0;
    }
    if (r) { out[10 + r] = longest; continue; }
    const int v[11] = {total, spells, longest, q[0], q[1], q[2], fit[0], fit[1], fit[2], starts, bridge};
    copy(v, v + 11, out);
  }
}
}  // namespace

extern "C" int opportunities(int n, int days, int years, const float *x, const int *first,
                             const int *leap, float *out) {
  vector<int> dry(days);
  for (int p = 0; p < n; ++p, x += 4 * days) {
    const float *tas = x, *lo = x + days, *hi = x + 2 * days, *pr = x + 3 * days;
    fill(dry.begin(), dry.end(), 0);
    for (int i = 0; i < days;) {
      if (!(pr[i] < 1)) { ++i; continue; }
      int j = i;
      while (j < days && pr[j] < 1) ++j;
      fill(dry.begin() + i, dry.begin() + j, j - i);
      i = j;
    }
    for (int y = 0; y < years; ++y, out += WIDTH) {
      fill(out, out + WIDTH, NAN);
      const int jan = first[y], march = jan + 59 + leap[y], april = march + 31, july = march + 122;
      float *o = out;

      // Warming cue up to 30 June, then the days strictly after it.
      int gdd250 = -1;
      const bool spring = complete(tas, jan, july, days) && complete(lo, jan, july + 60, days);
      for (int c = 0; c < 4; ++c, o += 7) {
        if (!spring) continue;
        int cue = -1, run = 0;
        double sum = 0;
        const double target[3] = {100, 250, 500};
        for (int t = c < 3 ? jan : march; t < july && cue < 0; ++t) {
          if (c < 3) {
            sum += max(0.f, tas[t] - 5);
            if (sum >= target[c]) cue = t;
          } else {
            run = tas[t] > 10 ? run + 1 : 0;
            if (run == 6) cue = t;
          }
        }
        o[6] = 0;
        if (cue < 0) continue;
        if (c == 1) gdd250 = cue;
        float low = INFINITY;
        int count = 0;
        for (int k = 1; k <= 60; ++k) {
          const float v = lo[cue + k];
          low = min(low, v);
          if (v < 0 && !isfinite(o[4])) o[4] = k;
          count += k <= 30 && v < 0;
          if (k == 14) o[1] = low;
          if (k == 30) o[2] = low;
        }
        o[0] = cue - march;
        o[3] = low;
        o[5] = count;
        o[6] = 1 + (count > 0);
      }

      // Rain in the seven days after a dry spell whose last day falls in April-September.
      if (complete(pr, jan, april + SEASON + 7, days)) {
        fill(o, o + 12, 0.f);
        for (int e = april; e < april + SEASON; ++e) {
          if (!dry[e] || dry[e + 1]) continue;
          double sum = 0;
          bool heavy = false;
          for (int t = e + 1; t <= e + 7; ++t) { sum += pr[t]; heavy |= pr[t] >= 20; }
          for (int k = 0; k < 3; ++k) {
            if (dry[e] < 7 * (k + 1)) continue;
            o[4 * k] += 1; o[4 * k + 1] += sum; o[4 * k + 2] += heavy; o[4 * k + 3] += sum >= 20;
          }
        }
        // Hot days inside long dry spells, by full spell length.
        if (complete(hi, april, april + SEASON, days)) {
          float *h = o + 12;
          fill(h, h + 8, 0.f);
          for (int t = april; t < april + SEASON; ++t) {
            const bool a = hi[t] >= 25, b = hi[t] >= 30, c = dry[t] >= 7, d = dry[t] >= 14;
            h[0] += a; h[1] += b; h[2] += c; h[3] += d;
            h[4] += a && c; h[5] += a && d; h[6] += b && c; h[7] += b && d;
          }
        }
      }
      o += 20;

      const int start[3] = {march, march + 92, april}, size[3] = {MONTHS3, MONTHS3, SEASON};
      for (int k = 0; k < 3; ++k, o += 2) {
        if (!complete(tas, start[k], start[k] + size[k], days) ||
            !complete(pr, start[k], start[k] + size[k], days)) continue;
        double t = 0, r = 0;
        for (int i = start[k]; i < start[k] + size[k]; ++i) { t += tas[i]; r += pr[i]; }
        o[0] = t / size[k];
        o[1] = r;
      }

      const int from[3] = {march, april, gdd250 + 1}, length[3] = {MONTHS3, SEASON, MONTHS3};
      for (int k = 0; k < 3; ++k, o += 13) {
        if (k == 2 && gdd250 < 0) continue;
        const int a = from[k], b = a + length[k];
        if (complete(tas, a, b, days) && complete(lo, a, b, days) && complete(pr, a, b, days))
          windows(tas, lo, pr, a, length[k], o);
      }
    }
  }
  return WIDTH;
}
