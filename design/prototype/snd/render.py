# Renders the two interface sounds at 48 kHz. Nothing is recorded: every part is built from how the real thing vibrates.
import numpy as np, wave, sys
SR=48000; rng=np.random.default_rng(7)
def t_(d): return np.arange(int(SR*d))/SR
def shape(x,fn):  # filter by a magnitude curve in the frequency domain
    n=len(x);F=np.fft.rfft(x,2*n);f=np.fft.rfftfreq(2*n,1/SR);return np.fft.irfft(F*fn(f),2*n)[:n]
def bp(fc,bw): return lambda f: np.exp(-0.5*((np.log2(np.maximum(f,1)/fc))/bw)**2)
def lp(fc,o=2): return lambda f: 1/np.sqrt(1+(f/fc)**(2*o))
def hp(fc,o=2): return lambda f: 1/np.sqrt(1+(fc/np.maximum(f,1))**(2*o))
def ramp(n): return 0.5-0.5*np.cos(np.linspace(0,np.pi,n))
def ir(T60=.34,pre=.004,dur=.6):
    t=t_(dur);out=np.zeros((2,len(t)))
    for ch in range(2):
        n=rng.standard_normal(len(t))*np.exp(-6.91*t/T60)
        n=shape(n,lambda f:lp(3200,1)(f)*(1-np.exp(-f/180)));n[:int(pre*SR)]=0
        for d,g in [(.0063,.5),(.0097,.38),(.0131,.3),(.0179,.22),(.0233,.15)]:
            k=int((d+ch*.0011)*SR);n[k]+=g*3
        out[ch]=n
    return out/np.abs(out).max()
IR=ir()
def verb(dry,wet,pan=None):
    # dry may be mono, or (2,n) when parts are placed left and right
    D=np.vstack([dry,dry]) if dry.ndim==1 else dry;m=D.mean(0)
    n=D.shape[1]+IR.shape[1];out=np.zeros((2,n))
    for ch in range(2):
        F=np.fft.rfft(m,2*n)*np.fft.rfft(IR[ch],2*n);r=np.fft.irfft(F,2*n)[:n];r=shape(r,hp(320,2))
        out[ch,:D.shape[1]]+=D[ch];out[ch]+=r/np.abs(r).max()*np.abs(m).max()*wet
    for ch in range(2):out[ch]=shape(out[ch],hp(140,2))
    return out
def save(name,st,peak_db=-3):
    st=st/np.abs(st).max()*10**(peak_db/20)
    # trim the silent tail
    e=np.abs(st).max(0);last=np.nonzero(e>10**(-62/20))[0][-1]+int(.01*SR);st=st[:,:last]
    st[:,-int(.02*SR):]*=ramp(int(.02*SR))[::-1]
    with wave.open(name,'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st.T*32767).astype('<i2').tobytes())
    print(name,round(st.shape[1]/SR,3),'s')

def placard_tap():
    """a fingertip tap on a small satin-aluminium placard screwed to a bulkhead: a soft, short 'tock' with a little metal shimmer.
    Modes of a clamped plate (ratios after Leissa, Vibration of Plates), each a close pair so it beats slightly; a fingertip
    is soft, so the high modes are barely excited; the screws damp everything quickly"""
    t=t_(.5);x=np.zeros_like(t);f0=790
    R=[1.0,2.04,2.99,3.64,4.58,5.05,6.13,7.01];T=[.15,.105,.08,.066,.054,.048,.04,.034]
    for i,(r,T60) in enumerate(zip(R,T)):
        f=f0*r;a=(1/(i+1)**.6)*np.exp(-f/4200)
        for det,ph in [(-.0026,rng.uniform(0,6.28)),(.0031,rng.uniform(0,6.28))]:
            x+=.5*a*np.sin(2*np.pi*f*(1+det)*t+ph)*np.exp(-6.91*t/T60)
    th=.55*np.sin(2*np.pi*172*t)*np.exp(-t/.011)+.2*np.sin(2*np.pi*268*t)*np.exp(-t/.008)   # the bulkhead behind it
    nz=rng.standard_normal(len(t))*np.exp(-t/.0011);nz=shape(nz,bp(2600,1.1))*.9               # skin on metal
    x=x+th+nz;a=int(.0013*SR);x[:a]*=ramp(a)
    x=shape(x,lp(8500,2))
    return verb(x,.16)

ZZ=[[0,1.3],[0.05,0],[0.09,1],[0.14,0.25],[0.18,1.3],[0.25,0],[0.31,1],[0.36,0.4],[0.4,1],[0.52,0],[0.58,1.3],[0.64,0.5],[0.7,1],[0.86,1]]
def lamp_strike(dur=.48):
    """a caution pushbutton lamp striking. The press bottoms out with a soft knock, the relay pulls in, then each time the
    light catches there is a small, clean electrical tick, placed a little left or right like sparks across the lamp face.
    The ballast hum is kept faint and stops as the light settles, so the whole thing reads as crackle, not drone"""
    T=dur+.36;t=t_(T);n=len(t);X=np.zeros((2,n))
    def put(sig,at,pan):
        L=min(len(sig),n-at);gl=np.cos((pan+1)*np.pi/4);gr=np.sin((pan+1)*np.pi/4)
        X[0,at:at+L]+=sig[:L]*gl*1.41;X[1,at:at+L]+=sig[:L]*gr*1.41
    lv=np.zeros(n)
    for k,(p,v) in enumerate(ZZ):
        a=int(p*dur*SR);b=int(ZZ[k+1][0]*dur*SR) if k+1<len(ZZ) else n;lv[a:b]=min(v,1.1)
    tail=int(.86*dur*SR);lv[tail:]=np.exp(-(t[tail:]-t[tail])/.05)
    sm=np.zeros(n);c=np.exp(-1/(.004*SR));acc=0
    for i in range(n):acc=acc*c+(1-c)*lv[i];sm[i]=acc
    hum=sum(a*np.sin(2*np.pi*f*t+rng.uniform(0,6.28)) for f,a in [(120,.35),(240,1),(360,.35),(480,.18)])
    put(shape(hum,lambda f:lp(700,2)(f)*hp(160,2)(f))*sm*.05,0,0)
    prev=0
    for p,v in ZZ:
        a=int(p*dur*SR);up=v>.6 and prev<=.6;down=v<=.6 and prev>.6;prev=v
        if not(up or down):continue
        for j in range(2 if up else 1):
            L=int(.01*SR);tt=np.arange(L)/SR;g=(rng.uniform(.7,1) if up else rng.uniform(.28,.4))*(1 if j==0 else .45)
            b=shape(rng.standard_normal(L)*np.exp(-tt/rng.uniform(.0008,.0016)),bp(rng.uniform(3600,5200),.75));b/=np.abs(b).max()
            ping=np.sin(2*np.pi*rng.uniform(3800,4700)*tt)*np.exp(-tt/.003)*.2
            put((b+ping)*g*.5,a+int(j*rng.uniform(.002,.006)*SR),rng.uniform(-.55,.55))
    L=int(.06*SR);tt=np.arange(L)/SR
    knock=(np.sin(2*np.pi*430*tt)*np.exp(-tt/.016)*.8+np.sin(2*np.pi*1180*tt)*np.exp(-tt/.007)*.35)
    knock+=shape(rng.standard_normal(L)*np.exp(-tt/.0012),bp(1900,1.0))*.5;knock[:int(.0012*SR)]*=ramp(int(.0012*SR))
    put(knock*.75,0,-.05)
    arm=shape(rng.standard_normal(L)*np.exp(-tt/.002),bp(1500,.9));arm/=np.abs(arm).max()
    con=shape(rng.standard_normal(L)*np.exp(-tt/.0008),bp(5400,.7));con/=np.abs(con).max()
    body=np.sin(2*np.pi*1870*tt)*np.exp(-tt/.009)*.18
    put((arm*.45+np.roll(con,int(.005*SR))*.35+body)*.7,int(.012*SR),.1)
    settle=int(.7*dur*SR);sk=np.sin(2*np.pi*640*tt)*np.exp(-tt/.02)*.25+np.sin(2*np.pi*1720*tt)*np.exp(-tt/.009)*.1
    put(sk,settle,0)
    for ch in range(2):X[ch]=shape(X[ch],lp(9500,2))
    return verb(X,.22)

save(sys.argv[1]+'/placard-tap.wav',placard_tap())
save(sys.argv[1]+'/lamp-strike.wav',lamp_strike())
