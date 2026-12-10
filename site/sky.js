/* UBE sky engine: the round 13 Live Sky renderer (air, clouds, cirrus, sea, Middelgrunden) as a background for every page.
   UBESky2(canvas, { fov(asp, narrow), reduce }) returns { ok, set(state, instant), start(), stop() }.
   state: H (sun hour angle, degrees from solar noon, spring equinox at 55.68 N), cov, cir, turb, yaw, pitch, ex. */
// Shaders for the sky over the Sound. Physically based single scattering (Rayleigh, Mie, ozone) with a transmittance table,
// volumetric cumulus from a GPU-made Perlin-Worley texture, a cirrus sheet, and a deep-water wind sea that mirrors them.
// Units are metres. World axes: x east, y up, z south. The camera looks east over the water.
window.SKY_GLSL = (() => {
  const VS = `#version 300 es
  layout(location=0) in vec2 q; out vec2 vUv; void main(){ vUv=q*0.5+0.5; gl_Position=vec4(q,0.0,1.0); }`;

  const ATMO = `
  const float PI=3.14159265;
  const float R=6360e3, HA=60e3, HR=8000.0, HM=1200.0;
  const vec3 BR=vec3(5.802e-6,13.558e-6,33.1e-6);
  const float BMS=3.996e-6, BME=4.44e-6;
  const vec3 BO=vec3(0.650e-6,1.881e-6,0.085e-6);
  uniform float uTurb;
  float altAlong(float h0,float t,float mu){ float r0=R+h0; float s=h0*(2.0*R+h0)+t*t+2.0*t*r0*mu; return s/(sqrt(R*R+s)+R); }
  float distTop(float h,float mu){ float r=R+h; float c=(HA-h)*(2.0*R+HA+h); return -r*mu+sqrt(max(r*r*mu*mu+c,0.0)); }
  float distGround(float h,float mu){ if(mu>=0.0) return -1.0; float r=R+h; float d=r*r*mu*mu-h*(2.0*R+h); if(d<0.0) return -1.0; return -r*mu-sqrt(d); }
  vec3 dens(float h){ return vec3(exp(-h/HR), exp(-h/HM), max(0.0,1.0-abs(h-25000.0)/15000.0)); }
  vec3 ext(vec3 od){ return BR*od.x+BME*uTurb*od.y+BO*od.z; }
  `;

  // transmittance table: u = sqrt((mu+0.15)/1.15), v = sqrt(h/HA)
  const TRANS_FS = `#version 300 es
  precision highp float; in vec2 vUv; out vec4 O; ${ATMO}
  void main(){
    float mu=vUv.x*vUv.x*1.15-0.15, h=vUv.y*vUv.y*HA;
    float L=distTop(h,mu); vec3 od=vec3(0.0); const int N=48;
    for(int i=0;i<N;i++){ float a=float(i)/float(N), b=float(i+1)/float(N); float s0=L*a*a, s1=L*b*b; od+=dens(altAlong(h,0.5*(s0+s1),mu))*(s1-s0); }
    O=vec4(exp(-ext(od)),1.0);
  }`;

  const TRANS_FN = `
  uniform sampler2D uTrans;
  vec3 trans(float h,float mu){ if(distGround(h,mu)>0.0) return vec3(0.0); float u=sqrt(clamp((mu+0.15)/1.15,0.0,1.0)), v=sqrt(clamp(h/HA,0.0,1.0)); return texture(uTrans,vec2(u,v)).rgb; }
  // soft version for twilight: lets a little light through just past the planet's edge
  vec3 transSoft(float h,float mu){ float r=R+h; float muH=-sqrt(max(0.0,1.0-(R*R)/(r*r))); float k=smoothstep(muH-0.012,muH+0.004,mu); float u=sqrt(clamp((max(mu,muH+0.0005)+0.15)/1.15,0.0,1.0)), v=sqrt(clamp(h/HA,0.0,1.0)); return texture(uTrans,vec2(u,v)).rgb*k; }
  `;

  // 3D noise, one layer per draw: r = Perlin-Worley, g = Worley fbm, b = finer Worley fbm, a = Perlin fbm
  const NOISE_FS = `#version 300 es
  precision highp float; out vec4 O; uniform float uZ; uniform float uN;
  vec3 h33(vec3 p){ p=fract(p*vec3(0.1031,0.1030,0.0973)); p+=dot(p,p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
  float worley(vec3 p,float per){ vec3 id=floor(p), f=fract(p); float d=9.0;
    for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++) for(int z=-1;z<=1;z++){ vec3 o=vec3(x,y,z); vec3 pt=o+h33(mod(id+o,per))-f; d=min(d,dot(pt,pt)); }
    return clamp(1.0-sqrt(d),0.0,1.0); }
  float g3(vec3 i,vec3 f,vec3 o,float per){ return dot(h33(mod(i+o,per))*2.0-1.0, f-o); }
  float perlin(vec3 p,float per){ vec3 i=floor(p), f=fract(p); vec3 u=f*f*f*(f*(f*6.0-15.0)+10.0);
    float a=mix(mix(g3(i,f,vec3(0,0,0),per),g3(i,f,vec3(1,0,0),per),u.x), mix(g3(i,f,vec3(0,1,0),per),g3(i,f,vec3(1,1,0),per),u.x), u.y);
    float b=mix(mix(g3(i,f,vec3(0,0,1),per),g3(i,f,vec3(1,0,1),per),u.x), mix(g3(i,f,vec3(0,1,1),per),g3(i,f,vec3(1,1,1),per),u.x), u.y);
    return mix(a,b,u.z); }
  float rmp(float v,float a,float b,float c,float d){ return c+(v-a)/(b-a)*(d-c); }
  void main(){
    vec3 p=vec3(gl_FragCoord.xy/uN, uZ);
    float pf=0.0, amp=0.5, fr=4.0, tot=0.0; for(int i=0;i<5;i++){ pf+=perlin(p*fr,fr)*amp; tot+=amp; amp*=0.55; fr*=2.0; } pf=pf/tot*0.5+0.5;
    float w1=worley(p*4.0,4.0), w2=worley(p*8.0,8.0), w3=worley(p*16.0,16.0), w4=worley(p*32.0,32.0);
    float wf=w1*0.625+w2*0.25+w3*0.125;
    float pw=clamp(rmp(pf,wf-1.0,1.0,0.0,1.0),0.0,1.0);
    float pf2=perlin(p*16.0,16.0)*0.5+0.5;
    O=vec4(pw, wf, w2*0.625+w3*0.25+w4*0.125, pf2);
  }`;

  // the sky, the clouds and the air over the sea, at a reduced resolution
  const SKY_FS = `#version 300 es
  precision highp float; precision highp sampler3D; in vec2 vUv; out vec4 O;
  ${ATMO}${TRANS_FN}
  uniform vec3 uFw,uRt,uUp; uniform float uTan,uAsp,uH0,uSunI,uTime;
  uniform vec3 uSun; uniform sampler3D uNoise; uniform int uSteps; uniform float uFrame;
  uniform float uCov,uCloudD,uCirrus,uSeed; uniform vec2 uWind; uniform vec3 uAmbTop,uAmbBot;
  float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
  float n2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
  float fbm2(vec2 p){ float s=0.0,a=0.5; for(int i=0;i<5;i++){ s+=a*n2(p); p=p*2.03+vec2(17.1,9.7); a*=0.5; } return s; }
  float rmp(float v,float a,float b,float c,float d){ return c+(v-a)/(b-a)*(d-c); }
  float phR(float nu){ return 3.0/(16.0*PI)*(1.0+nu*nu); }
  float phM(float nu,float g){ float gg=g*g; return 3.0/(8.0*PI)*((1.0-gg)*(1.0+nu*nu))/((2.0+gg)*pow(1.0+gg-2.0*g*nu,1.5)); }
  float hg(float nu,float g){ float gg=g*g; return (1.0-gg)/(4.0*PI*pow(1.0+gg-2.0*g*nu,1.5)); }

  // single scattering along the ray, up to tMax; returns in-scattered light and the transmittance
  vec3 scatter(vec3 d,float tMax,out vec3 T){
    float mu=d.y; float tg=distGround(uH0,mu); float L=tg>0.0?tg:distTop(uH0,mu); L=min(L,tMax);
    float nu=dot(d,uSun); vec3 sr=vec3(0.0), sm=vec3(0.0), ms=vec3(0.0), od=vec3(0.0);
    const int N=22;
    for(int i=0;i<N;i++){
      float a=float(i)/float(N), b=float(i+1)/float(N); float s0=L*a*a, s1=L*b*b, s=0.5*(s0+s1), ds=s1-s0;
      float h=altAlong(uH0,s,mu); vec3 dn=dens(h);
      od+=dn*ds*0.5; vec3 Tv=exp(-ext(od)); od+=dn*ds*0.5;
      vec3 P=vec3(d.x*s,R+uH0+d.y*s,d.z*s); float mus=dot(normalize(P),uSun);
      vec3 Ts=transSoft(h,mus);
      sr+=Tv*Ts*dn.x*ds; sm+=Tv*Ts*dn.y*ds;
      // a cheap stand-in for light scattered more than once: isotropic, and softer at the planet's edge
      vec3 Tsm=transSoft(h,mus+0.06);
      ms+=Tv*Tsm*(dn.x*BR+dn.y*BMS*uTurb)*ds;
    }
    T=exp(-ext(od));
    return uSunI*(sr*BR*phR(nu)+sm*BMS*uTurb*phM(nu,0.76)+ms*0.055);
  }

  // ---- cumulus ----
  const float CB=1500.0, CT=2900.0;
  float shellDist(float h0,float mu,float H){ float r=R+h0; float c=(h0-H)*(2.0*R+h0+H); return -r*mu+sqrt(max(r*r*mu*mu-c,0.0)); }
  float cloudD(vec3 P,float hf,float lod,float dist){
    vec2 wp=P.xz+uWind*uTime;
    vec4 wm=texture(uNoise,vec3(wp*0.000021+uSeed,0.37)); float cov=clamp((wm.r*0.7+wm.a*0.3-0.35)*2.2,0.0,1.0)*uCov;
    if(cov<0.02) return 0.0;
    float prof=smoothstep(0.0,0.06,hf)*smoothstep(1.0,0.35,hf)*(1.0-0.35*hf);
    vec4 n=texture(uNoise,vec3(wp.x,P.y*2.86,wp.y)*0.000147+vec3(0.0,uTime*0.0006,0.0));
    float base=rmp(n.r,-(1.0-n.g),1.0,0.0,1.0);
    base=clamp(rmp(base*prof,1.0-cov,1.0,0.0,1.0),0.0,1.0);
    if(base<=0.0 || lod>0.5) return base;
    // two octaves of billows eat into the edges: the finer one only where it can still be seen
    vec3 q=vec3(wp.x,P.y*1.3,wp.y);
    float d1=texture(uNoise,q*0.00062+vec3(uTime*0.003,0.0,0.0)).b;
    float fine=1.0-smoothstep(9000.0,16000.0,dist);
    float d2=fine>0.0?texture(uNoise,q*0.0026+vec3(0.0,uTime*0.006,0.0)).b:0.5;
    float dn=mix(d1,d1*0.66+d2*0.34,fine);
    float det=mix(dn,1.0-dn,clamp(hf*3.0,0.0,1.0));
    float de=clamp(rmp(base,det*0.75,1.0,0.0,1.0),0.0,1.0);
    return smoothstep(0.0,0.35,de);
  }
  vec4 clouds(vec3 d,vec3 skyBehind,out float tHit){
    tHit=1e9; float mu=d.y; if(mu<0.0) return vec4(0.0,0.0,0.0,1.0);
    float t0=shellDist(uH0,mu,CB), t1=shellDist(uH0,mu,CT); t1=min(t1,t0+18000.0);
    if(t0>70000.0) return vec4(0.0,0.0,0.0,1.0);
    float ds=(t1-t0)/float(uSteps); float j=hash(gl_FragCoord.xy+fract(uFrame*0.618034)*17.0);
    vec3 col=vec3(0.0); float T=1.0; float nu=dot(d,uSun);
    float ph=mix(hg(nu,0.78),hg(nu,-0.25),0.3)+0.02;
    vec3 Psun=d*t0; float hsun=altAlong(uH0,t0,mu)+400.0; float mus=dot(normalize(vec3(Psun.x,R+uH0+Psun.y,Psun.z)),uSun);
    vec3 sunC=uSunI*transSoft(hsun,mus)*1.4;
    float acc=0.0;
    for(int i=0;i<96;i++){
      if(i>=uSteps) break;
      float t=t0+(float(i)+j)*ds; vec3 P=d*t; float h=altAlong(uH0,t,mu); float hf=(h-CB)/(CT-CB);
      float de=cloudD(P,hf,0.0,t);
      if(de>0.003){
        if(acc==0.0) tHit=t; acc+=1.0;
        float lod=0.0; float st=45.0, sp=0.0; for(int k=0;k<5;k++){ sp+=st; vec3 Q=P+uSun*(sp-st*0.5); float hq=hf+uSun.y*(sp-st*0.5)/(CT-CB); lod+=cloudD(Q,hq,1.0,t)*st; st*=1.8; }
        float bl=exp(-lod*0.045)+0.3*exp(-lod*0.009)+0.08*exp(-lod*0.002);
        float pw=1.0-exp(-de*1.6);
        vec3 amb=mix(uAmbBot,uAmbTop,clamp(hf,0.0,1.0))+skyBehind*mix(0.18,0.42,clamp(hf,0.0,1.0));
        float msl=0.55*exp(-lod*0.006)+0.45*exp(-lod*0.0015);
        vec3 S=(sunC*(bl*ph*mix(0.55,1.0,pw)+msl*0.032)+amb)*de;
        float sig=0.045*de; float tr=exp(-sig*ds);
        col+=T*S*(1.0-tr)/max(sig,1e-6)*0.045; T*=tr;
        if(T<0.02) break;
      }
    }
    float fog=1.0-exp(-max(tHit,t0)/38000.0);
    col=mix(col,skyBehind*(1.0-T),fog*0.7);
    return vec4(col,T);
  }

  // ---- cirrus at 8 km: long fibres combed out along the jet, with hooks where the wind shears them ----
  vec4 cirrus(vec3 d){
    if(d.y<0.0 || uCirrus<0.01) return vec4(0.0);
    float t=shellDist(uH0,d.y,8000.0); if(t>160000.0) return vec4(0.0);
    vec2 w=d.xz*t+uWind*uTime*2.0;
    vec2 p=mat2(0.94,0.34,-0.34,0.94)*w*0.00003;
    vec2 q=vec2(p.x*0.4,p.y*1.6);
    q+=vec2(fbm2(q*0.7+3.1)*1.2, fbm2(q*1.1-1.7)*0.5);
    float base=fbm2(q*0.9), fil=fbm2(q*vec2(2.0,5.0)+7.0);
    float den=smoothstep(0.5,0.8,base)*smoothstep(0.3,0.72,fil);
    // fades out low in the sky, where the fibres would crowd into lines finer than a pixel
    den*=uCirrus*smoothstep(160000.0,40000.0,t)*smoothstep(0.06,0.3,d.y);
    vec3 P=d*t; float mus=dot(normalize(vec3(P.x,R+uH0+P.y,P.z)),uSun);
    float nu=dot(d,uSun);
    vec3 c=uSunI*transSoft(8000.0,mus)*(hg(nu,0.6)*0.9+0.08)*1.3+uAmbTop*0.7;
    return vec4(c*den,den*0.5);
  }

  void main(){
    vec2 ndc=vUv*2.0-1.0; vec3 d=normalize(uFw+ndc.x*uTan*uAsp*uRt+ndc.y*uTan*uUp);
    vec3 T; float tg=distGround(uH0,d.y);
    if(tg>0.0){ vec3 S=scatter(d,tg,T); O=vec4(S,dot(T,vec3(0.2126,0.7152,0.0722))); return; }
    vec3 sky=scatter(d,1e9,T);
    float hz=1.0-clamp(d.y*3.0,0.0,1.0);
    sky+=vec3(0.0011,0.0017,0.0036)*(0.6+1.6*hz)+vec3(0.0042,0.0028,0.0016)*hz*hz*hz;
    vec4 ci=cirrus(d); sky=sky*(1.0-ci.a)+ci.rgb;
    float th; vec4 cl=clouds(d,sky,th);
    O=vec4(sky*cl.a+cl.rgb, cl.a);
  }`;

  // the full-resolution picture: sky from the low-resolution pass, the sun and its shafts, the turbines, the stars and the sea
  const COMP_FS = `#version 300 es
  precision highp float; precision highp sampler3D; in vec2 vUv; out vec4 O;
  ${ATMO}${TRANS_FN}
  uniform sampler2D uSky; uniform sampler3D uNoise; uniform vec2 uRes, uSkyRes;
  uniform vec3 uFw,uRt,uUp; uniform float uTan,uAsp,uH0,uSunI,uTime,uExpo,uStars,uSunR,uRed,uWarm,uGlare,uSunOn;
  uniform vec3 uSun; uniform vec3 uAmbTop; uniform vec2 uSunPx;
  uniform vec4 uW[40]; uniform vec4 uW2[40]; uniform int uWN, uRays; uniform float uTD;
  float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
  float hash3(vec3 p){ p=fract(p*0.3183099+vec3(0.71,0.113,0.419)); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  vec2 toUv(vec3 d){ vec3 c=vec3(dot(d,uRt),dot(d,uUp),dot(d,uFw)); if(c.z<=0.01) return vec2(-1.0); return vec2(c.x/(c.z*uTan*uAsp), c.y/(c.z*uTan))*0.5+0.5; }
  vec3 skyAt(vec3 d){ vec2 u=toUv(d); if(u.x<0.0||u.x>1.0||u.y<0.0||u.y>1.0){ float k=clamp(d.y,0.0,1.0); return mix(texture(uSky,clamp(u,0.001,0.999)).rgb,uAmbTop*1.6,k*0.5); } return texture(uSky,u).rgb; }
  vec3 gLights;
  // Middelgrunden: twenty turbines in a 3.4 km curve, 64 m hubs, 38 m blades
  vec4 turbines(vec3 d,float px){
    gLights=vec3(0.0);
    float az=atan(d.z,d.x), el=asin(clamp(d.y,-1.0,1.0));
    vec4 res=vec4(0.0);
    for(int i=0;i<20;i++){
      float f=float(i)/19.0*2.0-1.0;
      vec2 pos=uTD*vec2(2600.0+620.0*f*f, f*1650.0-260.0);
      float D=length(pos); float az0=atan(pos.y,pos.x);
      float dip=D*D/(2.0*R);
      float base=(-uH0-dip)/D, hub=(64.0-uH0-dip)/D, Rr=38.0/D;
      vec2 p=vec2((az-az0), el);
      if(abs(p.x)>Rr+px*3.0 || p.y<base-px || p.y>hub+Rr+px) continue;
      float tw=mix(2.1,1.2,clamp((p.y-base)/(hub-base),0.0,1.0))/D;
      float dT=max(abs(p.x)-tw, max(base-p.y,p.y-hub));
      float a0=uTime*1.65+float(i)*1.31; vec2 pa=p-vec2(0.0,hub); float dB=9.0;
      for(int k=0;k<3;k++){ float a=a0+float(k)*2.0944; vec2 bb=vec2(sin(a),cos(a))*Rr; float hh=clamp(dot(pa,bb)/dot(bb,bb),0.0,1.0); dB=min(dB,length(pa-bb*hh)-mix(1.9,0.5,hh)/D); }
      float dN=length(pa*vec2(0.55,1.0))-1.9/D;
      float dd=min(dT,min(dB,dN));
      float cov=1.0-smoothstep(-px*0.5,px*0.9,dd);
      if(cov>0.0){
        // a white cylinder lit by the sun: brighter on the side that faces it
        float side=clamp(p.x/max(tw,1e-6),-1.0,1.0); vec3 vh=vec3(cos(az0),0.0,sin(az0)), rh=vec3(-sin(az0),0.0,cos(az0));
        vec3 nrm=-vh*sqrt(max(0.0,1.0-side*side))+rh*side; if(dB<dT && dB<dN) nrm=normalize(-vh+vec3(0.0,0.3,0.0));
        float lit=max(dot(nrm,uSun),0.0);
        vec3 sunAt=uSunI*trans(64.0,uSun.y)*0.06;
        vec3 c=vec3(0.82,0.84,0.86)*(sunAt*lit+uAmbTop*0.75);
        res=vec4(mix(res.rgb,c,cov),max(res.a,cov));
      }
      // red aviation lights, blinking together
      float ld=length(pa-vec2(0.0,2.2/D)); gLights+=vec3(1.0,0.06,0.03)*uRed*step(0.5,fract(uTime*0.5))*exp(-ld*ld/(px*px*2.2))*3.0;
    }
    return res;
  }
  // Sweden, low on the horizon, 21 to 26 km away
  float coast(vec3 d,float px){
    float az=atan(d.z,d.x), el=asin(clamp(d.y,-1.0,1.0));
    if(az<-0.25 || az>0.75) return 0.0;
    float D=24000.0; float dip=D*D/(2.0*R);
    float hgt=(18.0+14.0*sin(az*9.0)+9.0*sin(az*23.0+1.0)+6.0*sin(az*57.0));
    float top=(hgt-uH0-dip)/D, base=(-uH0-dip)/D;
    float m=smoothstep(az<-0.2?-0.25:-0.2,-0.18,az)*smoothstep(0.75,0.7,az);
    return m*step(base,el)*(1.0-smoothstep(top-px*0.5,top+px*0.5,el));
  }
  // stars with magnitudes from -1 to 5.5, as many at each magnitude as the real sky has (N below m grows as 10^(0.6 m))
  vec3 stars(vec3 d,float px){
    const float S=70.0;
    vec3 id=floor(d*S); float h=hash3(id); vec3 c=vec3(0.0);
    if(h<0.095){
      vec3 sd=normalize(id+vec3(hash3(id+1.7),hash3(id+3.1),hash3(id+5.3)));
      if(all(equal(floor(sd*S),id))){
        float a0=0.2512, a1=1995.3;
        float m=log(a0+hash3(id+7.7)*(a1-a0))/1.3816;
        float fl=pow(10.0,-0.4*(m-1.0));
        float r=length(d-sd), w=px*(0.72+0.22*min(fl,4.0));
        float tw=1.0+0.4*sin(uTime*(2.3+h*70.0)+h*400.0)*(1.0-smoothstep(0.02,0.35,d.y));
        c=mix(vec3(0.72,0.82,1.0),vec3(1.0,0.84,0.66),hash3(id+9.0))*fl*tw*exp(-r*r/(w*w))*0.8;
      }
    }
    // the Milky Way, faint over a city's glow: patchy light with dark lanes of dust
    float band=exp(-pow(dot(d,normalize(vec3(0.25,0.55,-0.8))),2.0)*24.0);
    if(band>0.01){ float n1=texture(uNoise,d*1.3+0.2).r, n2=texture(uNoise,d*4.1).g; c+=vec3(0.55,0.6,0.78)*band*(0.35+0.9*n1)*(1.0-0.55*smoothstep(0.45,0.8,n2))*0.022; }
    return c;
  }

  // ---- the sea ----
  // forty deep-water waves from 28 m down to a few centimetres, each moving at the speed its length gives it (w^2 = g k).
  // A wave is exp(sin x - 1): narrow crests, broad troughs. Each fades out once a pixel's footprint along it passes half its
  // length, and what it would have added goes into the roughness used for the reflection and the glitter.
  vec2 seaSlopes(vec2 x,float fp,float gr,vec2 vd,vec2 vp,out vec2 vu){
    vec2 g=vec2(0.0); vu=vec2(0.0); float hl=0.0, md=1.0; vec2 sw=vec2(0.0);
    for(int i=0;i<40;i++){
      vec4 w=uW[i], w2=uW2[i];
      if(i>=uWN || fp>0.65*w2.w){ vu+=w.w*vec2(0.6,0.4); break; }
      float ca=dot(w.xy,vd), cc=dot(w.xy,vp);
      float fpa=fp*sqrt(cc*cc+ca*ca*gr*gr);
      float vis=1.0-smoothstep(0.25,0.65,fpa/w2.w);
      // the short waves ride on the long ones, which carry them back and forth and bend their crests
      float ph=w.z*dot(w.xy,i<4?x:x+sw)-sqrt(9.81*w.z)*uTime+w2.y;
      float e=exp(sin(ph)-1.0);
      float m=i<4?1.0:md;
      g+=w2.x*w.z*e*cos(ph)*w.xy*(vis*m);
      if(i<4){ hl+=e; sw-=w.xy*w2.x*cos(ph)*1.1; if(i==3) md=0.55+0.225*hl; }
      vu+=(1.0-vis*vis)*w2.z*m*m*vec2(ca*ca,cc*cc);
    }
    return g;
  }
  vec3 sea(vec3 d,float t,vec3 inscat,float trT,float px){
    vec3 P=d*t; vec2 x=P.xz;
    float gam=max(-d.y,1e-4), gr=1.0/gam;
    vec2 vd=normalize(d.xz), vp=vec2(-vd.y,vd.x);
    vec2 vu; vec2 g=seaSlopes(x,t*px,gr,vd,vp,vu);
    // a face tilted away from us more steeply than we look down is hidden by the crest in front: we see the next wave's face
    float tg=gam/sqrt(1.0-gam*gam), al=dot(g,vd);
    if(al<-tg) g-=vd*(2.0*al+2.0*tg);
    vec3 n=normalize(vec3(-g.x,1.0,-g.y));
    float cosV=max(dot(-d,n),0.0);
    // the waves too small to draw: the faces we can see lean toward us, so on average they mirror sky above the horizon
    float sa=sqrt(vu.x), b=sa/(sa+gam);
    vec3 r=reflect(d,n), refl=vec3(0.0);
    for(int k=0;k<3;k++){
      float qv=k==0?0.6:(k==1?1.18:1.9), zv=k==0?-0.97:(k==1?0.0:0.97);
      vec3 rk=normalize(r+vec3(0.0,2.0*sa*mix(zv,qv,b),0.0)); rk.y=max(rk.y,0.003);
      refl+=skyAt(rk)*(1.0/3.0);
    }
    float cE=min(1.0,cosV+1.25*sa*b);
    float F=0.02+0.98*pow(1.0-cE,5.0);
    vec3 sunHere=uSunI*trans(2.0,uSun.y)*0.09;
    vec3 water=(uAmbTop*2.4+sunHere*max(uSun.y,0.0)*7.0)*vec3(0.008,0.016,0.018);
    vec3 col=mix(water,refl,F);
    // sun glitter (Cox and Munk): the chance that a facet has just the slope that sends the sun to us
    vec3 hv=normalize(uSun-d);
    vec2 dz=-hv.xz/max(hv.y,0.05)-g;
    float za=dot(dz,vd), zc=dot(dz,vp);
    float s2a=vu.x+0.0004, s2c=vu.y+0.0004;
    float pdf=exp(-0.5*(za*za/s2a+zc*zc/s2c))/(6.2832*sqrt(s2a*s2c));
    float Fs=0.02+0.98*pow(1.0-max(dot(-d,hv),0.0),5.0);
    float ch=max(hv.y,0.05);
    col+=sunHere*Fs*pdf/(4.0*ch*ch*ch*ch*max(gam,0.01))*0.35;
    return col*trT+inscat;
  }

  // how clear of cloud the way is from this pixel to the sun, for the shafts
  float shaftVis(){
    vec2 dv=uSunPx-vUv; float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(0.06711056,0.00583715))));
    float acc=0.0;
    for(int i=0;i<48;i++){ if(i>=uRays) break; acc+=texture(uSky,vUv+dv*((float(i)+j)/float(uRays))).a; }
    return acc/float(uRays);
  }

  void main(){
    vec2 ndc=vUv*2.0-1.0; vec3 d=normalize(uFw+ndc.x*uTan*uAsp*uRt+ndc.y*uTan*uUp);
    float px=2.0*uTan/uRes.y;
    vec4 s=texture(uSky,vUv);
    float tg=distGround(uH0,d.y);
    vec3 col;
    if(tg>0.0){ col=sea(d,tg,s.rgb,s.a,px); }
    else {
      col=s.rgb;
      // the sun's disc, darker at its rim, dimmed by any cloud in front of it
      float nu=dot(d,uSun); float ang=acos(clamp(nu,-1.0,1.0));
      vec3 Tc=trans(uH0,uSun.y);
      float cloudT=texture(uSky,uSunPx).a;
      float sv=(uSunOn>0.5 && ang<0.75 && uSun.y>-0.03)?shaftVis():cloudT;
      float disc=1.0-smoothstep(uSunR*0.92,uSunR*1.04,ang);
      float limb=sqrt(max(0.0,1.0-pow(ang/uSunR,2.0)));
      col+=uSunI*Tc*disc*(0.35+0.65*limb)*180.0*mix(0.25,1.0,cloudT);
      // crepuscular rays: near a low sun the glowing haze dims where the shadows of clouds cross it
      float low=1.0-smoothstep(0.06,0.4,uSun.y);
      col*=mix(1.0,0.5+0.5*sv,exp(-ang/0.5)*low*0.6*s.a);
      col+=uSunI*Tc*sv*(exp(-ang/0.0045)*2.2+exp(-ang/0.016)*0.55+exp(-ang/0.07)*0.09+exp(-ang/0.3)*0.02*low)*uGlare;
      col+=stars(d,px)*uStars*dot(trans(uH0,max(d.y,0.0)),vec3(0.33));
      float cs=coast(d,px); vec3 coastC=mix(vec3(0.02,0.025,0.03)+uAmbTop*0.5, s.rgb*0.78, 0.55);
      col=mix(col,coastC,cs);
      col+=vec3(1.0,0.72,0.42)*uWarm*cs*step(0.6,hash(floor(vec2(atan(d.z,d.x)*2200.0,1.0))))*0.8;
    }
    vec4 tb=turbines(d,px);
    if(tb.a>0.0){ vec3 hz=texture(uSky,vUv).rgb; col=mix(col,mix(tb.rgb,hz,0.28),tb.a); }
    col+=gLights/max(uExpo,1e-3)*0.6;
    // exposure and a filmic curve
    col*=uExpo;
    col=max(col,0.0);
    vec3 a=col*(2.51*col+0.03), b=col*(2.43*col+0.59)+0.14; col=clamp(a/b,0.0,1.0);
    col=pow(col,vec3(1.0/2.2));
    vec2 q=vUv-0.5; col*=1.0-0.22*dot(q,q)*1.4;
    col+=(hash(gl_FragCoord.xy+fract(uTime))-0.5)*0.012;
    O=vec4(col,1.0);
  }`;
  return { VS, TRANS_FS, NOISE_FS, SKY_FS, COMP_FS };
})();

window.UBESky2 = function (cv, opts) {
  'use strict';
  opts = opts || {};
  const api = { ok: false, set() {}, start() {}, stop() {} };
  const RM = opts.reduce != null ? opts.reduce : matchMedia('(prefers-reduced-motion: reduce)').matches;
  const DEV = false;
  const root = document.documentElement;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const lerp = (a, b, t) => a + (b - a) * t;
  const norm = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const D2R = Math.PI / 180;
  const narrow = () => innerWidth <= 760;

  // ---------- the day: the spring equinox in Copenhagen, looking east over the Sound ----------
  const LAT = 55.68 * D2R;
  function sunFromH(Hd) {
    const H = Hd * D2R, sh = Math.cos(LAT) * Math.cos(H), h = Math.asin(sh);
    let A = Math.acos(clamp((-sh * Math.sin(LAT)) / (Math.cos(h) * Math.cos(LAT)), -1, 1));
    const Hn = ((Hd % 360) + 360) % 360; if (Hn < 180) A = 2 * Math.PI - A;
    return [Math.cos(h) * Math.sin(A), Math.sin(h), -Math.cos(h) * Math.cos(A)];
  }
  // one key per section: hour angle of the sun (degrees from solar noon), clouds, haze, camera
  const KEYS = [
    { H: -84, cov: 0.58, cir: 0.75, turb: 1.25, yaw: -5, pitch: 8 },   // first light: who owns the sun
    { H: -62, cov: 0.46, cir: 0.55, turb: 1.10, yaw: -3, pitch: 9 },   // 861 watts
    { H: -22, cov: 0.50, cir: 0.30, turb: 0.95, yaw: 0, pitch: 10 },   // ten needs
    { H: 93, cov: 0.50, cir: 0.85, turb: 1.40, yaw: -2, pitch: 8 },    // dusk: hidden in things
    { H: 140, cov: 0.30, cir: 0.40, turb: 1.00, yaw: 0, pitch: 12 },   // night: the tomato
    { H: 205, cov: 0.26, cir: 0.30, turb: 1.00, yaw: 2, pitch: 13 },   // night: the loop
    { H: 262, cov: 0.45, cir: 0.60, turb: 1.20, yaw: -3, pitch: 8 },   // blue hour: Middelgrunden
    { H: 271, cov: 0.52, cir: 0.75, turb: 1.25, yaw: -4, pitch: 8 },   // first light again
    { H: 276, cov: 0.58, cir: 0.75, turb: 1.25, yaw: -5, pitch: 8 },   // sunrise: who owns the sun
  ];
  // exposure and cloud ambient follow the sun's height
  const EXPO = [[-12, 14], [-8, 9], [-6, 6.2], [-4, 3.6], [-2, 1.9], [0, 1.15], [2.3, 0.95], [3.5, 0.8], [8, 0.58], [15, 0.45], [33, 0.33], [60, 0.3]];
  const curve = (tab, x) => { if (x <= tab[0][0]) return tab[0][1]; for (let i = 1; i < tab.length; i++) if (x <= tab[i][0]) { const [x0, y0] = tab[i - 1], [x1, y1] = tab[i]; const t = (x - x0) / (x1 - x0); return Math.exp(lerp(Math.log(y0), Math.log(y1), t)); } return tab[tab.length - 1][1]; };
  function ambient(hd) {
    const day = sm(-6, 12, hd), gold = sm(-3, 3, hd) * (1 - sm(6, 16, hd));
    const k = Math.exp(lerp(Math.log(0.0025), Math.log(1), sm(-12, 10, hd)));
    const top = [lerp(0.30, 0.40, day) + gold * 0.04, lerp(0.34, 0.55, day) - gold * 0.06, lerp(0.62, 0.80, day) - gold * 0.12].map(v => v * k);
    const bot = [lerp(0.20, 0.30, day) + gold * 0.06, lerp(0.17, 0.31, day), lerp(0.22, 0.34, day) - gold * 0.05].map(v => v * k);
    return { top, bot };
  }

  // ---------- WebGL ----------
  const gl = cv.getContext('webgl2', { antialias: false, alpha: false, depth: false, preserveDrawingBuffer: false, powerPreference: 'high-performance' });
  if (!gl) { root.classList.add('nogl'); return api; }
  const G = window.SKY_GLSL;
  const floatOK = !!gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear');
  function sh(type, src) { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) + '\n' + src.split('\n').map((l, i) => (i + 1) + ': ' + l).join('\n').slice(0, 4000)); return s; }
  function prog(fs) { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, G.VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const x = gl.getActiveUniform(p, i); u[x.name.replace('[0]', '')] = gl.getUniformLocation(p, x.name); } return { p, u }; }
  let PTR, PNO, PSKY, PCOMP;
  try { PTR = prog(G.TRANS_FS); PNO = prog(G.NOISE_FS); PSKY = prog(G.SKY_FS); PCOMP = prog(G.COMP_FS); } catch (e) { console.error(e); root.classList.add('nogl'); return api; }
  const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const draw = () => gl.drawArrays(gl.TRIANGLES, 0, 3);
  // transmittance table, once
  const tTrans = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tTrans);
  gl.texStorage2D(gl.TEXTURE_2D, 1, floatOK ? gl.RGBA16F : gl.RGBA8, 256, 64);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  const fbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tTrans, 0);
  gl.viewport(0, 0, 256, 64); gl.useProgram(PTR.p); gl.uniform1f(PTR.u.uTurb, 1.0); draw();
  let turbBaked = 1.0;
  // cloud noise, once: 64 cubed, made on the GPU one slice at a time
  const NN = 64; const tNoise = gl.createTexture(); gl.bindTexture(gl.TEXTURE_3D, tNoise);
  gl.texStorage3D(gl.TEXTURE_3D, 1, gl.RGBA8, NN, NN, NN);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.REPEAT], [gl.TEXTURE_WRAP_R, gl.REPEAT]]) gl.texParameteri(gl.TEXTURE_3D, k, v);
  gl.useProgram(PNO.p); gl.uniform1f(PNO.u.uN, NN); gl.viewport(0, 0, NN, NN);
  for (let z = 0; z < NN; z++) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, tNoise, 0, z); gl.uniform1f(PNO.u.uZ, (z + 0.5) / NN); draw(); }
  // the sky target, at a reduced size
  const tSky = gl.createTexture(); let skyW = 0, skyH = 0;
  let fresh = true;
  function skyTarget(w, h) {
    if (w === skyW && h === skyH) return; skyW = w; skyH = h; fresh = true;
    gl.bindTexture(gl.TEXTURE_2D, tSky); gl.texImage2D(gl.TEXTURE_2D, 0, floatOK ? gl.RGBA16F : gl.RGBA8, w, h, 0, gl.RGBA, floatOK ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  }
  const fboSky = gl.createFramebuffer();

  // the wind sea: forty deep-water waves from 28 m down to 6 cm, heading east-north-east before the westerly.
  // Each carries the same steepness, so slope is shared evenly across scales; the longest three are a little steeper.
  const WN = 40, W1 = new Float32Array(WN * 4), W2 = new Float32Array(WN * 4);
  {
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    let lam = 28; const vars = [];
    for (let i = 0; i < WN; i++) {
      const k = 2 * Math.PI / lam, s = i < 3 ? 0.095 : 0.077, th = -0.1 + (rnd() * 2 - 1) * lerp(0.8, 1.1, i / (WN - 1));
      W1.set([Math.cos(th), Math.sin(th), k, 0], i * 4);
      W2.set([s / k, rnd() * 2 * Math.PI, s * s * 0.1076, lam], i * 4);
      vars.push(s * s * 0.1076); lam *= 0.855;
    }
    let tail = 0; for (let i = WN - 1; i >= 0; i--) { tail += vars[i]; W1[i * 4 + 3] = tail; }
  }
  gl.useProgram(PCOMP.p); gl.uniform4fv(PCOMP.u.uW, W1); gl.uniform4fv(PCOMP.u.uW2, W2);

  // ---------- camera and the two passes ----------
  const camera = { fw: [1, 0, 0], rt: [0, 0, 1], up: [0, 1, 0], tan: 0.45, asp: 1.6 };
  function setCamera(S, asp) {
    const fovY = (opts.fov ? opts.fov(asp, narrow()) : (narrow() ? 64 : 50)) * D2R, yaw = (S.yaw + (narrow() ? 3 : 0)) * D2R, pitch = (S.pitch + (narrow() ? -2 : 0)) * D2R;
    camera.fw = [Math.cos(pitch) * Math.cos(yaw), Math.sin(pitch), Math.cos(pitch) * Math.sin(yaw)];
    camera.rt = norm(cross(camera.fw, [0, 1, 0])); camera.up = cross(camera.rt, camera.fw); camera.tan = Math.tan(fovY / 2); camera.asp = asp;
  }
  let T = 0, frameNo = 0;
  const common = (u, S, sun, amb) => {
    gl.uniform3fv(u.uFw, camera.fw); gl.uniform3fv(u.uRt, camera.rt); gl.uniform3fv(u.uUp, camera.up); gl.uniform1f(u.uTan, camera.tan); gl.uniform1f(u.uAsp, camera.asp);
    gl.uniform1f(u.uH0, S.h0 || 22.0); gl.uniform1f(u.uSunI, 20.0); gl.uniform1f(u.uTime, T); gl.uniform3fv(u.uSun, sun); gl.uniform1f(u.uTurb, S.turb);
    gl.uniform3fv(u.uAmbTop, amb.top);
  };
  function skyPass(S, sun, amb, alpha, steps) {
    gl.bindFramebuffer(gl.FRAMEBUFFER, fboSky); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tSky, 0);
    gl.viewport(0, 0, skyW, skyH); gl.useProgram(PSKY.p); common(PSKY.u, S, sun, amb);
    gl.uniform1f(PSKY.u.uCov, S.cov); gl.uniform1f(PSKY.u.uCirrus, S.cir); gl.uniform1f(PSKY.u.uCloudD, 1.0); gl.uniform1f(PSKY.u.uSeed, 0.31);
    gl.uniform2f(PSKY.u.uWind, 6.0, 1.5); gl.uniform3fv(PSKY.u.uAmbBot, amb.bot); gl.uniform1i(PSKY.u.uSteps, steps); gl.uniform1f(PSKY.u.uFrame, frameNo++);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tTrans); gl.uniform1i(PSKY.u.uTrans, 0);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_3D, tNoise); gl.uniform1i(PSKY.u.uNoise, 1);
    gl.enable(gl.BLEND); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA); gl.blendColor(0, 0, 0, alpha);
    draw(); gl.disable(gl.BLEND);
  }

  // ---------- quality: a short test of this GPU sets how finely clouds, sea and shafts are drawn ----------
  const TIERS = [{ sk: 0.42, steps: 30, waves: 22, rays: 14 }, { sk: 0.55, steps: 42, waves: 32, rays: 22 }, { sk: 0.7, steps: 60, waves: 40, rays: 36 }];
  let tier = -1;
  // milliseconds for one 640 x 360 sky pass at 60 steps, after a warm-up, less the cost of the read that waits for it
  const benchMs = (() => {
    try {
      const S = KEYS[0], sun = sunFromH(S.H), amb = ambient(Math.asin(sun[1]) / D2R); setCamera(S, 16 / 9);
      const px = new Uint8Array(4), sync = () => { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); };
      skyTarget(160, 90); skyPass(S, sun, amb, 1, 60); sync();
      let t0 = performance.now(); sync(); const tSync = performance.now() - t0;
      skyTarget(640, 360); t0 = performance.now(); skyPass(S, sun, amb, 1, 60); sync();
      const one = performance.now() - t0 - tSync; if (one > 20) return one;
      t0 = performance.now(); for (let i = 0; i < 3; i++) skyPass(S, sun, amb, 1, 60); sync();
      return Math.max(0.05, (performance.now() - t0 - tSync) / 3);
    } catch (e) { return 99; }
  })();
  function pickTier() {
    const r = Math.min(devicePixelRatio || 1, narrow() ? 1.5 : 1.75), px = (cv.clientWidth || innerWidth) * r * (cv.clientHeight || innerHeight) * r;
    for (let t = TIERS.length - 1; t > 0; t--) { const q = TIERS[t]; if (benchMs * (px * q.sk * q.sk) / (640 * 360) * (q.steps / 60) < 10) return t; }
    return 0;
  }
  fresh = true;
  let Q = 1, qAcc = 0, qN = 0, last = performance.now(), prevSun = [0, 1, 0], prevExpo = 1;
  let S = null, TG = null, running = false, visible = true, raf = 0, still = 0;
  function toScreen(d, w, h) { const c = camera; const z = dot(d, c.fw); if (z <= 0.02) return null; return [(dot(d, c.rt) / (z * c.tan * c.asp) * 0.5 + 0.5) * w, (0.5 - dot(d, c.up) / (z * c.tan) * 0.5) * h]; }
  function frame(now) {
    raf = 0;
    if (!S) return;
    const raw = (now - last) / 1000, dt = Math.min(0.05, raw); last = now; if (!RM) T += dt;
    if (raw < 0.25) { qAcc += raw; qN++; if (qN >= 30) { const avg = qAcc / qN; if (avg > 0.024) { if (tier > 0) tier--; else if (Q > 0.5) Q *= 0.87; } else if (avg < 0.014 && Q < 1) Q = Math.min(1, Q * 1.06); qAcc = 0; qN = 0; } }
    let moving = false;
    const kk = RM ? 1 : 1 - Math.exp(-dt / (opts.tau || 0.8));
    for (const k in TG) { const d = TG[k] - S[k]; if (Math.abs(d) > 0.002) { S[k] += d * kk; moving = true; } else S[k] = TG[k]; }
    const cw = cv.clientWidth || innerWidth, ch = cv.clientHeight || innerHeight;
    if (tier < 0) tier = pickTier();
    const TI = TIERS[Math.max(0, tier)];
    const dpr = Math.min(devicePixelRatio || 1, narrow() ? 1.5 : 1.75) * Q;
    const W = Math.max(2, Math.round(cw * dpr)), H = Math.max(2, Math.round(ch * dpr));
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
    skyTarget(Math.max(2, Math.round(W * TI.sk)), Math.max(2, Math.round(H * TI.sk)));
    setCamera(S, cw / ch);
    const sun = sunFromH(S.H);
    const hd = Math.asin(sun[1]) / D2R;
    const expo = curve(EXPO, hd) * (S.ex || 1);
    const amb = ambient(hd);
    if (Math.abs(S.turb - turbBaked) > 0.04) { turbBaked = S.turb; gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tTrans, 0); gl.viewport(0, 0, 256, 64); gl.useProgram(PTR.p); gl.uniform1f(PTR.u.uTurb, turbBaked); draw(); }
    const jump = dot(sun, prevSun) < 0.99966 || Math.abs(Math.log(expo / prevExpo)) > 0.2; prevSun = sun; prevExpo = expo;
    skyPass(S, sun, amb, fresh || jump ? 1 : moving ? 0.5 : 0.18, TI.steps); fresh = false;
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.useProgram(PCOMP.p); common(PCOMP.u, S, sun, amb);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tTrans); gl.uniform1i(PCOMP.u.uTrans, 0);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_3D, tNoise); gl.uniform1i(PCOMP.u.uNoise, 1);
    gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, tSky); gl.uniform1i(PCOMP.u.uSky, 2);
    gl.uniform2f(PCOMP.u.uRes, W, H); gl.uniform2f(PCOMP.u.uSkyRes, skyW, skyH);
    gl.uniform1f(PCOMP.u.uExpo, expo); gl.uniform1f(PCOMP.u.uSunR, 0.0085); gl.uniform1f(PCOMP.u.uGlare, 1.0);
    gl.uniform1f(PCOMP.u.uStars, sm(-4, -11, hd) * 0.9 / expo); gl.uniform1f(PCOMP.u.uRed, sm(1.5, -2.5, hd)); gl.uniform1f(PCOMP.u.uWarm, sm(0, -5, hd) * 1.2 / expo);
    gl.uniform1i(PCOMP.u.uWN, TI.waves); gl.uniform1i(PCOMP.u.uRays, TI.rays);
    const sp = toScreen(sun, cw, ch), onScreen = !!sp && sp[0] > 0 && sp[0] < cw && sp[1] > 0 && sp[1] < ch;
    gl.uniform1f(PCOMP.u.uSunOn, onScreen ? 1 : 0);
    gl.uniform2f(PCOMP.u.uSunPx, sp ? clamp(sp[0] / cw, 0, 1) : 0.5, sp ? clamp(1 - sp[1] / ch, 0, 1) : 0.5);
    gl.uniform1f(PCOMP.u.uTD, S.td || 1.0);
    draw();
    if (opts.onFrame) opts.onFrame({ hd, sp, cw, ch, tier, Q });
    still = moving ? 0 : still + 1;
    schedule();
  }
  function schedule() { if (running && visible && S && !raf && !(RM && still > 45)) raf = requestAnimationFrame(frame); }
  api.ok = true;
  api.set = (st, instant) => { TG = Object.assign({}, TG || {}, st); if (!S || instant) { S = Object.assign({}, TG); fresh = true; } still = 0; schedule(); };
  api.start = () => { running = true; last = performance.now(); schedule(); };
  api.stop = () => { running = false; if (raf) cancelAnimationFrame(raf); raf = 0; };
  api.stats = () => ({ tier, Q, S, TG });
  api.project = d => toScreen(d, cv.clientWidth || innerWidth, cv.clientHeight || innerHeight);
  if ('IntersectionObserver' in window) new IntersectionObserver(es => { visible = es[0].isIntersecting; if (visible) { last = performance.now(); schedule(); } }).observe(cv);
  addEventListener('resize', () => { fresh = true; still = 0; schedule(); });
  return api;
};
