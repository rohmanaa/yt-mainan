// Stage 6 - BVH ray tracer: bake AO per texel dan render preview PBR.
// ao:     rt ao mesh.bin points.bin out.bin
// render: rt render mesh.bin texdir jobs.txt
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
#include <string>
#include <cstdint>
#include <thread>
#include <atomic>
struct V{float x,y,z;V operator+(V o)const{return{x+o.x,y+o.y,z+o.z};}V operator-(V o)const{return{x-o.x,y-o.y,z-o.z};}V operator*(float s)const{return{x*s,y*s,z*s};}V operator*(V o)const{return{x*o.x,y*o.y,z*o.z};}};
static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static V norm(V a){float l=sqrtf(dot(a,a));return l>1e-12f?a*(1/l):V{0,0,1};}
// per vertex: pos3 nrm3 tan4 uv2 ; per tri: int set
struct Vert{V p,n,t;float w,u,v;};
struct Tri{Vert v[3];int set;};
static std::vector<Tri> T;static std::vector<int> idx;
struct Node{V lo,hi;int a,n;};static std::vector<Node> nodes;
static float ax(V v,int i){return i==0?v.x:i==1?v.y:v.z;}
static V cen(int i){return(T[i].v[0].p+T[i].v[1].p+T[i].v[2].p)*(1/3.f);}
static void build(int node,int a,int b){
  V lo={1e9,1e9,1e9},hi={-1e9,-1e9,-1e9},cl=lo,ch=hi;
  for(int i=a;i<b;i++){for(auto&q:T[idx[i]].v){lo={std::min(lo.x,q.p.x),std::min(lo.y,q.p.y),std::min(lo.z,q.p.z)};hi={std::max(hi.x,q.p.x),std::max(hi.y,q.p.y),std::max(hi.z,q.p.z)};}
    V c=cen(idx[i]);cl={std::min(cl.x,c.x),std::min(cl.y,c.y),std::min(cl.z,c.z)};ch={std::max(ch.x,c.x),std::max(ch.y,c.y),std::max(ch.z,c.z)};}
  nodes[node]={lo,hi,a,b-a};
  if(b-a<=4)return;
  V e=ch-cl;int k=e.x>e.y?(e.x>e.z?0:2):(e.y>e.z?1:2);int m=(a+b)/2;
  std::nth_element(idx.begin()+a,idx.begin()+m,idx.begin()+b,[&](int i,int j){return ax(cen(i),k)<ax(cen(j),k);});
  int c=nodes.size();nodes.push_back({});nodes.push_back({});nodes[node].a=c;nodes[node].n=0;
  build(c,a,m);build(c+1,m,b);
}
struct Hit{float t,u,v;int tri;};
static bool trace(V o,V d,float tmax,Hit*h){
  V inv={1/d.x,1/d.y,1/d.z};int st[64],sp=0;st[sp++]=0;bool any=false;float best=tmax;
  while(sp){Node&n=nodes[st[--sp]];
    float t0=(n.lo.x-o.x)*inv.x,t1=(n.hi.x-o.x)*inv.x,mn=std::min(t0,t1),mx=std::max(t0,t1);
    t0=(n.lo.y-o.y)*inv.y;t1=(n.hi.y-o.y)*inv.y;mn=std::max(mn,std::min(t0,t1));mx=std::min(mx,std::max(t0,t1));
    t0=(n.lo.z-o.z)*inv.z;t1=(n.hi.z-o.z)*inv.z;mn=std::max(mn,std::min(t0,t1));mx=std::min(mx,std::max(t0,t1));
    if(mx<std::max(mn,0.f)||mn>best)continue;
    if(!n.n){st[sp++]=n.a;st[sp++]=n.a+1;continue;}
    for(int i=n.a;i<n.a+n.n;i++){Tri&q=T[idx[i]];V e1=q.v[1].p-q.v[0].p,e2=q.v[2].p-q.v[0].p,p=cross(d,e2);float det=dot(e1,p);if(fabsf(det)<1e-14f)continue;
      float id=1/det;V s=o-q.v[0].p;float u=dot(s,p)*id;if(u<0||u>1)continue;V r=cross(s,e1);float v=dot(d,r)*id;if(v<0||u+v>1)continue;float t=dot(e2,r)*id;
      if(t>1e-5f&&t<best){if(!h)return true;best=t;*h={t,u,v,idx[i]};any=true;}}
  }
  return any;
}
static void load(const char*f){FILE*F=fopen(f,"rb");int n;if(!F||fread(&n,4,1,F)!=1)exit(1);T.resize(n);
  for(auto&t:T){for(auto&q:t.v)if(fread(&q,sizeof(Vert),1,F)!=1)exit(1);if(fread(&t.set,4,1,F)!=1)exit(1);}fclose(F);
  idx.resize(n);for(int i=0;i<n;i++)idx[i]=i;nodes.reserve(n*2+2);nodes.push_back({});build(0,0,n);}
static inline float rnd(uint32_t&s){s^=s<<13;s^=s>>17;s^=s<<5;return(s&0xffffff)/16777216.f;}
template<class F>static void par(int n,F f){std::atomic<int>next(0);int nt=std::max(1u,std::thread::hardware_concurrency());std::vector<std::thread>th;for(int k=0;k<nt;k++)th.emplace_back([&]{for(;;){int i=next.fetch_add(64);if(i>=n)break;for(int j=i;j<std::min(n,i+64);j++)f(j);}});for(auto&t:th)t.join();}
struct Tex{int w=0;std::vector<uint8_t>c,n,o;};static Tex tx[8];
static V samp(const std::vector<uint8_t>&d,int w,float u,float v){float x=u*w-.5f,y=v*w-.5f;int x0=(int)floorf(x),y0=(int)floorf(y);float fx=x-x0,fy=y-y0;V r={0,0,0};
  for(int j=0;j<2;j++)for(int i=0;i<2;i++){int X=std::min(w-1,std::max(0,x0+i)),Y=std::min(w-1,std::max(0,y0+j));const uint8_t*p=&d[(Y*w+X)*3];float k=(i?fx:1-fx)*(j?fy:1-fy);r=r+V{p[0]/255.f,p[1]/255.f,p[2]/255.f}*k;}return r;}
static float lin(float c){return c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}
static float srgb(float c){c=std::max(0.f,std::min(1.f,c));return c<=.0031308f?c*12.92f:1.055f*powf(c,1/2.4f)-.055f;}
struct Light{V d,c;float soft;};
struct Job{char out[256];V eye,at;float fov,ortho;int W,H,rig;};
static V envmap(V r,const std::vector<Light>&L,float rough){float h=r.y*.5f+.5f;V c=V{.10f,.11f,.13f}*(1-h)+V{.55f,.62f,.75f}*h;float e=2+60*(1-rough)*(1-rough);
  for(auto&l:L){float a=std::max(0.f,dot(r,l.d));c=c+l.c*(powf(a,e)*.6f);}return c;}
static V shade(V o,V d,const std::vector<Light>&L,uint32_t&seed,bool&hit){
  Hit h;hit=trace(o,d,1e9,&h);if(!hit)return{0,0,0};Tri&t=T[h.tri];float w=1-h.u-h.v;
  V P=o+d*h.t,N=norm(t.v[0].n*w+t.v[1].n*h.u+t.v[2].n*h.v),Tn=t.v[0].t*w+t.v[1].t*h.u+t.v[2].t*h.v;Tn=norm(Tn-N*dot(N,Tn));
  float u=t.v[0].u*w+t.v[1].u*h.u+t.v[2].u*h.v,vv=t.v[0].v*w+t.v[1].v*h.u+t.v[2].v*h.v;
  Tex&x=tx[t.set];V a=samp(x.c,x.w,u,vv),nm=samp(x.n,x.w,u,vv)*2-V{1,1,1},orm=samp(x.o,x.w,u,vv);
  a={lin(a.x),lin(a.y),lin(a.z)};V B=cross(N,Tn)*t.v[0].w;V Vd=d*-1.f;
  V g=norm(cross(t.v[1].p-t.v[0].p,t.v[2].p-t.v[0].p));if(dot(g,Vd)<0)g=g*-1.f;
  if(dot(N,g)<0){N=N*-1.f;Tn=Tn*-1.f;}
  V n=norm(Tn*nm.x+B*nm.y+N*nm.z);
  float ao=orm.x,ro=std::max(.06f,orm.y),me=orm.z,al=ro*ro;V F0=V{.04f,.04f,.04f}*(1-me)+a*me;float NV=std::max(.02f,dot(n,Vd));
  V col={0,0,0};
  for(auto&l:L){float NL=dot(n,l.d);if(NL<=0)continue;
    V j={rnd(seed)-.5f,rnd(seed)-.5f,rnd(seed)-.5f};V ld=norm(l.d+j*l.soft);
    if(trace(P+g*.0006f,ld,10,nullptr))continue;
    V H=norm(l.d+Vd);float NH=std::max(0.f,dot(n,H)),VH=std::max(0.f,dot(Vd,H));float dn=NH*NH*(al*al-1)+1;float D=al*al/(3.14159f*dn*dn);
    float k=al/2,G=(NL/(NL*(1-k)+k))*(NV/(NV*(1-k)+k));V Fr=F0+(V{1,1,1}-F0)*powf(1-VH,5);
    float spec=std::min(8.f,D*G/(4*NL*NV+1e-4f));
    col=col+((V{1,1,1}-Fr)*a*(1-me)+Fr*(spec*3.14159f*.5f))*l.c*NL;}
  float hh=n.y*.5f+.5f;V amb=V{.20f,.19f,.20f}*(1-hh)+V{.46f,.52f,.64f}*hh;
  col=col+a*amb*((1-me)*ao);
  V r=n*(2*dot(n,Vd))-Vd;V Fe=F0+(V{1,1,1}-F0)*(powf(1-NV,5)*(1-ro));
  col=col+Fe*envmap(r,L,ro)*(ao*(1-ro*.5f));
  return col;
}
int main(int argc,char**argv){
  std::string mode=argv[1];load(argv[2]);
  if(mode=="ao"){FILE*F=fopen(argv[3],"rb");int n;if(fread(&n,4,1,F)!=1)return 1;std::vector<float>p(n*6),out(n);if(fread(p.data(),24,n,F)!=(size_t)n)return 1;fclose(F);
    par(n,[&](int i){V P={p[i*6],p[i*6+1],p[i*6+2]},N={p[i*6+3],p[i*6+4],p[i*6+5]};uint32_t s=i*7919+1234567;
      V a=fabsf(N.x)<.9f?V{1,0,0}:V{0,1,0};V t=norm(cross(a,N)),b=cross(N,t);const int S=48;float occ=0;
      for(int k=0;k<S;k++){float r1=(k+rnd(s))/S,r2=fmodf(k*.618034f+rnd(s)*.05f,1.f);float r=sqrtf(r1),ph=6.28318f*r2;
        V d=t*(r*cosf(ph))+b*(r*sinf(ph))+N*sqrtf(std::max(0.f,1-r1));Hit h;if(trace(P+N*.0008f,d,.10f,&h))occ+=1-h.t/.10f;}
      out[i]=1-occ/S;});
    F=fopen(argv[4],"wb");fwrite(out.data(),4,n,F);fclose(F);return 0;}
  std::string td=argv[3];FILE*J=fopen(argv[4],"r");
  {FILE*F=fopen((td+"/sets.txt").c_str(),"r");int i,w;while(fscanf(F,"%d %d",&i,&w)==2){tx[i].w=w;const char*nm[3]={"c","n","o"};std::vector<uint8_t>*d[3]={&tx[i].c,&tx[i].n,&tx[i].o};
    for(int k=0;k<3;k++){d[k]->resize(w*w*3);FILE*G=fopen((td+"/"+std::to_string(i)+"_"+nm[k]+".raw").c_str(),"rb");if(fread(d[k]->data(),1,w*w*3,G)!=(size_t)w*w*3)return 1;fclose(G);}}fclose(F);}
  Job j;
  while(fscanf(J,"%255s %f %f %f %f %f %f %f %f %d %d %d",j.out,&j.eye.x,&j.eye.y,&j.eye.z,&j.at.x,&j.at.y,&j.at.z,&j.fov,&j.ortho,&j.W,&j.H,&j.rig)==12){
    V f=norm(j.at-j.eye),rt=norm(cross(f,V{0,1,0})),up=cross(rt,f);
    // lampu mengikuti kamera (rig studio); rig 1: samping keras, rig 2: belakang/hangat
    auto L3=[&](float x,float y,float z){return norm(rt*x+V{0,1,0}*y-f*z);};
    std::vector<Light>L;
    if(j.rig==0)L={{L3(-.6f,.65f,.75f),V{1.55f,1.48f,1.40f},.20f},{L3(.85f,.15f,.45f),V{.42f,.48f,.60f},.35f},{L3(.5f,.55f,-.8f),V{.9f,1.0f,1.35f},.08f}};
    else if(j.rig==1)L={{L3(1.f,.3f,.15f),V{2.2f,2.1f,1.95f},.05f},{L3(-.8f,.1f,.3f),V{.12f,.16f,.3f},.3f}};
    else L={{L3(-.4f,1.f,-.2f),V{1.9f,1.35f,.85f},.1f},{L3(.3f,.1f,1.f),V{.45f,.55f,.8f},.3f},{L3(.9f,.4f,-.6f),V{.5f,.6f,1.1f},.1f}};
    int W=j.W,H=j.H;std::vector<uint8_t>img(W*H*3);
    par(W*H,[&](int i){int X=i%W,Y=i/W;uint32_t s=i*9973+77;V acc={0,0,0};const int S=3;
      for(int a=0;a<S;a++)for(int b=0;b<S;b++){float px=(X+(a+.5f)/S)/W*2-1,py=1-(Y+(b+.5f)/S)/H*2,asp=(float)W/H;V o=j.eye,d=f;
        if(j.ortho>0)o=o+rt*(px*j.ortho*.5f*asp)+up*(py*j.ortho*.5f);else{float tn=tanf(j.fov*.00872665f);d=norm(f+rt*(px*tn*asp)+up*(py*tn));}
        bool hit;V c=shade(o,d,L,s,hit);
        if(hit){auto tm=[](float x){return x<.75f?x:.75f+.25f*(1-expf(-(x-.75f)/.25f));};c=c*.86f;c={srgb(tm(c.x)),srgb(tm(c.y)),srgb(tm(c.z))};}
        else{float r=sqrtf(px*px*.6f+py*py*.5f);float k=std::max(0.f,1-r*.75f);c=V{.055f,.075f,.12f}+V{.13f,.17f,.25f}*k;}
        acc=acc+c;}
      acc=acc*(1.f/(S*S));img[i*3]=(uint8_t)(acc.x*255+.5f);img[i*3+1]=(uint8_t)(acc.y*255+.5f);img[i*3+2]=(uint8_t)(acc.z*255+.5f);});
    FILE*F=fopen(j.out,"wb");fprintf(F,"P6\n%d %d\n255\n",W,H);fwrite(img.data(),1,img.size(),F);fclose(F);
  }
}
