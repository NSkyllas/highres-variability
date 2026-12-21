#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;

struct Event {
  int16_t start, end, gap, interruptions, flags, active;
  float peak, mean, severity;
};
static_assert(sizeof(Event) == 24);

// Input is one uninterrupted calendar. Missing days always break a spell.
// Keep the two open ends separately, even for one-day records.
extern "C" int scan(int n, int days, const float *x, const uint8_t *qa,
                    float threshold, int below, int heat, int bridge,
                    Event *out, int64_t *offset) {
  int count = 0;
  offset[0] = 0;
  for (int p = 0; p < n; ++p, x += days, qa += days) {
    auto hit = [&](int t) {
      return below ? x[t] < threshold : x[t] >= threshold;
    };
    int last = -1;
    for (int i = 0; i < days;) {
      if (!isfinite(x[i])) last = -1;
      if (!hit(i)) { ++i; continue; }
      int a = i, active = 0, hot = 0, flag = 0;
      double sum = 0;
      float peak = x[i];
      while (i < days) {
        if (!hit(i)) {
          if (!bridge || !isfinite(x[i]) || i+1 == days || !hit(i+1)) break;
          ++i;
        }
        sum += x[i];
        peak = below ? min(peak,x[i]) : max(peak,x[i]);
        hot += x[i] >= 30;
        flag |= qa[i];
        ++active;
        ++i;
      }
      if (heat && (active < heat || hot < 3)) {
        if (!a || !isfinite(x[a-1])) last = -1;
        continue;
      }
      if (!a || !isfinite(x[a-1])) flag |= 1;
      if (i == days || !isfinite(x[i])) flag |= 2;
      Event &e = out[count++];
      e.start = a; e.end = i-1;
      e.gap = last < 0 ? -1 : a-last;
      e.active = active; e.interruptions = i-a-active;
      e.flags = flag; e.peak = peak; e.mean = sum/active;
      e.severity = abs(sum - double(threshold)*active);
      last = i;
    }
    offset[p+1] = count;
  }
  return count;
}

// Separate days inside a window from whole events assigned by onset.
extern "C" void aggregate(int n, int days, int windows, const float *x,
              const Event *ev, const int64_t *offset, const int *bounds, float *out) {
  for (int p = 0; p < n; ++p, x += days) {
    for (int j = 0; j < windows; ++j, out += 10) {
      const int a = bounds[2*j], b = bounds[2*j+1];
      fill(out,out+10,NAN);
      if (a == b) continue;
      int valid = 0;
      for (int t = a; t < b; ++t) valid += isfinite(x[t]);
      out[0] = valid;
      if (valid < b-a) continue;
      auto begin = lower_bound(ev+offset[p],ev+offset[p+1],a,
                         [](const Event &e,int day){return e.end < day;});
      int count=0, exposed=0, longest=0, first=-1, final=-1, full=0, maxclip=0;
      double severity=0, total=0;
      for (auto e=begin; e < ev+offset[p+1] && e->start < b; ++e) {
        int left=max(a,int(e->start)), right=min(b-1,int(e->end));
        if (first < 0) first=left-a;
        final=right-a;
        exposed += right-left+1;
        maxclip=max(maxclip,right-left+1);
        if (e->start < a || (e->flags & 1)) continue;
        ++count;
        if (e->flags & 2) continue;
        ++full;
        int duration=e->end-e->start+1;
        total+=duration;
        severity+=e->severity;
        longest=max(longest,duration);
      }
      out[1]=count; out[2]=exposed; out[3]=full; out[9]=maxclip;
      if (full) {out[4]=total/full; out[5]=longest; out[6]=severity;}
      if (exposed) {out[7]=first; out[8]=final;}
    }
  }
}

#include <vector>
// One vote per fully observed event. The gap before the first event is unknown.
extern "C" void pool(int n,const Event *events,const int64_t *offset,float *out) {
  vector<float> duration, gap, peak, severity;
  auto quantile=[](vector<float>&v,double p) -> float {
    if (v.empty()) return NAN;
    double j=p*(v.size()-1);
    return v[int(j)]+(j-int(j))*(v[int(ceil(j))]-v[int(j)]);
  };
  for(int i=0;i<n;++i,out+=20) {
    duration.clear(); gap.clear(); peak.clear(); severity.clear();
    int d3=0,d4=0,d5=0,d7=0,d10=0,d14=0;
    double sum=0,sq=0;
    for(auto e=events+offset[i];e<events+offset[i+1];++e) {
      if(e->flags & 3) continue;
      int d=e->end-e->start+1;
      duration.push_back(d);
      peak.push_back(e->peak);
      severity.push_back(e->severity);
      if(e->gap>=0)gap.push_back(e->gap);
      sum+=d; sq+=double(d)*d;
      d3+=d>=3; d4+=d>=4; d5+=d>=5; d7+=d>=7; d10+=d>=10; d14+=d>=14;
    }
    for(auto v:{&duration,&gap,&peak,&severity})sort(v->begin(),v->end());
    int m=duration.size();
    out[0]=m;out[1]=m?sum/m:NAN;
    out[2]=m>1?sqrt(max(0.,(sq-sum*sum/m)/(m-1))):NAN;
    out[3]=quantile(duration,.5);out[4]=quantile(duration,.9);
    out[5]=quantile(gap,.5);out[6]=quantile(gap,.9);
    out[7]=quantile(peak,.1);out[8]=quantile(peak,.9);
    out[9]=quantile(severity,.9);
    out[10]=d3;out[11]=d5;out[12]=d7;out[13]=d14;
    out[14]=m?100.*d14/m:NAN;out[15]=d7?100.*d14/d7:NAN;
    out[16]=d3?100.*d4/d3:NAN;out[17]=d5?100.*d10/d5:NAN;
    out[18]=gap.size();out[19]=quantile(duration,.1);
  }
}
