#include "oracle.hpp"
#include "profile_layout.hpp"

#include <cmath>
#include <algorithm>
#include <random>
#include <numeric>
#include <fstream>
#include <iostream>

using namespace pango;


struct Bracket { int lo, hi; double fraction; };
Bracket bracket(const std::vector<int>& axis, int value) {
    auto it = std::lower_bound(axis.begin(), axis.end(), value);
    if (it == axis.end()) throw std::runtime_error("out of sample domain");
    if (*it == value) return {value,value,0};
    if (it == axis.begin()) throw std::runtime_error("out of sample domain");
    return {it[-1],*it,double(value-it[-1])/(*it-it[-1])};
}

std::vector<int> expand(const std::vector<int>& knots, int stride) {
    std::vector<int> result;
    for (auto q : knots)
        for (int r=0; r<stride; ++r) result.push_back(q*stride+r);
    return result;
}

Bracket phase(const std::vector<int>& knots, int value, int stride) {
    auto answer = bracket(knots,value/stride);
    answer.lo = answer.lo*stride+value%stride;
    answer.hi = answer.hi*stride+value%stride;
    return answer;
}

template<class Read>
int interpolate(Bracket x, Bracket y, Read read) {
    auto line = [&](int yy) {
        double a=read(x.lo,yy);
        return x.lo==x.hi ? a : a+(read(x.hi,yy)-a)*x.fraction;
    };
    double a=line(y.lo);
    return int(std::floor((y.lo==y.hi ? a : a+(line(y.hi)-a)*y.fraction)+.5));
}


int main() {
    constexpr int cx=144, cy=576, y=29;
    Graph graph(2*cx+1,2*cy+1,true);
    Oracle oracle(graph);
    const int source=decodePort("S_EQ1"), target=decodePort("A_HM");
    oracle.run({cx,cy,source});
    const std::vector<int> xk{0,1,2,3,4,6,8,11}, yk(yKnots.begin(),yKnots.end());
    const auto rawX=expand(xk,10), rawY=expand(yk,12);
    auto value=[&](int xx,int yy) {
        int d=oracle.get({cx+xx,cy+yy,target});
        if (d<0||d>=30000) throw std::runtime_error("unreachable");
        return d;
    };
    std::cout<<"dx,dy,gold,ordinary,residue\n";
    for(int x=1;x<=119;++x){
        int d=value(x,y);
        int plain=interpolate(bracket(rawX,x), bracket(rawY,y),value);
        int grouped=interpolate(phase(xk,x,10),phase(yk,y,12),value);
        std::cout<<x<<','<<y<<','<<d<<','<<plain<<','<<grouped<<'\n';
    }
}
