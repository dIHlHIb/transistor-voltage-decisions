// Independent alpha transient audit. V, ps, mA, fF. Build with C++17, no fast math.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <random>
#include <string>
#include <vector>
#include <sys/statvfs.h>
using namespace std;

template<int P> inline double mos(double d,double s,double g,double vt,double beta) {
    double head=max(0.,max(P*(g-d),P*(g-s))-vt);
    return beta*head*copysign(min(abs(d-s),head),d-s);
}
#include "decks.h"

void require(bool ok) { if(!ok) exit(2); }
void space(){
    struct statvfs fs;
    require(statvfs(".",&fs)==0 && (double)fs.f_bavail*fs.f_frsize>=4e9);
}
struct Score {
    double probe=100, time=-1, guard=100, cut=100, body=100;
};
template<class D> struct Sweep {
    static constexpr int n=D::n, sets=1<<n;
    using State=array<double,n>;
    struct Params {
        double x[D::dim];
        State charge; // mA during each active interval
        array<int,n> phase,width;
    };
    struct Row { double guard[2*n],r[n],k[sets]; };
    vector<Row> rows;
    Sweep():rows(D::stop+1) {
        ifstream file(string("evidence/")+D::tag+".rows");
        for(auto &b:rows) {
            for(double &x:b.guard) {file>>x; x/=1e6;}
            for(double &x:b.r) {file>>x; x/=1e6;}
            for(int j=1;j<sets;j++){file>>b.k[j]; b.k[j]/=1e8;}
        }
        require(file.good());
        double extra;
        require(!(file>>extra));
    }
    static State rhs(State v,double ticks,const Params& p,State inv,State drive){
        double f=clamp((ticks-16)/48.,0.,1.);
        D::flows(v.data(),p.x,f,drive.data());
        for(int j=0;j<n;j++) drive[j]*=inv[j];
        return drive;
    }
    template<int scale> Score trace(const Params &p) const {
        constexpr double h=0.125/scale;
        State v,inv,cap,A{};
        for(int j=0;j<n;j++){
            v[j]=p.x[D::dim-n+j];
            cap[j]=D::cdev[j]+p.x[D::dim-2*n+j];
            inv[j]=1/cap[j];
        }
        Score s;
        for(int k=0;k<D::stop;k++) {
            State ext;
            for(int j=0;j<n;j++)
                ext[j]=(k+80-p.phase[j])%80 < p.width[j]? p.charge[j]:0.;
            for(int l=0;l<scale;l++) {
                // Kutta 3/8 rule, all stages see this interval's constant forcing.
                double a=k+l*1./scale;
                State z,b1=rhs(v,a,p,inv,ext);
                for(int j=0;j<n;j++) z[j]=v[j]+h/3*b1[j];
                State b2=rhs(z,a+1./(3*scale),p,inv,ext);
                for(int j=0;j<n;j++) z[j]=v[j]+h*(b2[j]-b1[j]/3);
                State b3=rhs(z,a+2./(3*scale),p,inv,ext);
                for(int j=0;j<n;j++) z[j]=v[j]+h*(b1[j]-b2[j]+b3[j]);
                State b4=rhs(z,a+1./scale,p,inv,ext);
                for(int j=0;j<n;j++)
                    v[j]+=h/8*(b1[j]+3*(b2[j]+b3[j])+b4[j]);
                if((k-D::first)*scale+l+1>=0) {
                    double gap=D::sign*(D::target-v[D::out]);
                    if(gap<s.probe) {s.probe=gap;s.time=(k+(l+1.)/scale)/8;}
                }
            }
            const Row &b=rows[k+1];
            State q;
            for(int j=0;j<n;j++) {
                require(isfinite(v[j]));
                A[j]=max(0.,A[j]+0.125*(abs(ext[j])-.0005));
                double u=D::sign==1?v[j]:.94-v[j];
                q[j]=cap[j]*(u-b.r[j])-A[j];
                double pad=D::mem[j]*A[j]/.005;
                s.guard=min(s.guard,pad+min(b.guard[2*j]-v[j],b.guard[2*j+1]+v[j]));
            }
            double sum[sets]={};
            for(int m=1;m<sets;m++){
                sum[m]=sum[m&(m-1)]+q[__builtin_ctz(m)];
                s.cut=min(s.cut,b.k[m]-sum[m]);
            }
            s.body=min(s.body,D::junction(v.data(),p.x[0]));
        }
        return s;
    }
    void batch(int kind){
        space();
        int count=kind==0?5000:1<<D::dim;
        const char *label=kind==0?"random":kind==1?"corner_pulse":"corner_zero";
        mt19937_64 rng(D::seed);
        auto uniform=[&](){return double(rng()>>11)*0x1p-53;};
        Score all;
        int worst=-1,rep=0;
        double diff=0.;
        Params saved{};
        for(int index=0;index<count;index++){
            Params p{};
            for(int j=0;j<D::dim;j++){
                double a=D::lower[j],b=D::upper[j];
                p.x[j]=!kind?a+uniform()*(b-a):((index>>j)&1?b:a);
            }
            for(int j=0;j<n;j++){
                p.phase[j]=(D::first-1)%80;
                p.width[j]=1;
                p.charge[j]=kind==2?0.:D::sign*.04;
                if(!kind){
                    p.phase[j]=rng()%80;
                    p.width[j]=1+rng()%80;
                    p.charge[j]=.04/p.width[j]*(rng()&1?1:-1);
                }
            }
            auto check=[&](Score u){
                if(!(u.probe>0 && u.guard>=-1e-9 && u.cut>=-1e-9 && u.body>=-1e-9)) {
                    fprintf(stderr,"INVESTIGATE %s %s %d %.13g %.13g %.13g %.13g\n",
                            D::tag,label,index,u.probe,u.guard,u.cut,u.body);
                    exit(3);
                }
            };
            Score s=trace<1>(p);
            check(s);
            if(s.probe<all.probe){all.probe=s.probe;all.time=s.time;worst=index;saved=p;}
            all.guard=min(all.guard,s.guard);
            all.body=min(all.body,s.body);
            all.cut=min(all.cut,s.cut);
            if(index%(!kind?19:997)==0){
                auto fine=trace<4>(p);
                check(fine);
                diff=max(diff,abs(fine.probe-s.probe));
                rep++;
            }
            if((index+1)%16384==0){
                space();
                fprintf(stderr,"%s %s %d/%d min %.9g V\n",D::tag,label,index+1,count,all.probe);
            }
        }
        auto fine=trace<4>(saved);
        diff=max(diff,abs(fine.probe-all.probe));
        require(fine.probe>0&&fine.guard>=-1e-9&&fine.cut>=-1e-9&&fine.body>=-1e-9);
        printf("%s,%s,%d,%d,%.6f,%.12g,%.12g,%.12g,%.12g,%.12g,%d,%.12g\n",
               D::tag,label,count,worst,all.time,all.probe,fine.probe,
               all.guard,all.cut,all.body,rep+1,diff*1e6);
        fflush(stdout);
        require(diff<=5e-6);
    }
};
int main(int argc,char **argv){
    puts("deck,group,N,worst_index,time_ps,min_V,fine_worst_V,guard_min_V,cut_min_fC,body_min_V,rechecks,max_diff_uV");
    for(int k=0;k<3;k++){
        if(argc>1 && atoi(argv[1])!=k) continue;
        Sweep<D19>().batch(k); Sweep<D05>().batch(k); Sweep<D08>().batch(k); Sweep<D12>().batch(k);
    }
}
