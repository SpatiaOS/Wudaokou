"""Body-mounted detail in physical metres, shared by static and moving vehicles.

All trims are fitted to their own three-dimensional vehicle body and follow its
parent object. No camera-relative geometry or projection is used.
"""
from math import sqrt,cos,sin,pi,hypot,dist,ceil
from collections import defaultdict
import numpy as np

# Rear glass sill, header and half-widths. Door joints and shoulder heights
# were measured on the individual, scaled, CC0 meshes.
GLASS=[(1.106,1.365,.56,.516),(1.011,1.312,.588,.508),
       (1.056,1.337,.547,.48),(1.191,1.577,.614,.529),
       (1.194,1.781,.739,.666),(1.031,1.342,.652,.557),
       (1.098,1.355,.593,.49),(1.148,1.363,.56,.527),
       (1.153,1.478,.59,.482),(1.122,1.348,.565,.492),
       (1.255,1.581,.591,.527)]
# Front, B pillar, rear joint; elevation and slope of the window sill.
DOOR=[(.78,-.138,-1.208,1.016,.039),(.653,-.226,-1.09,.966,.041),
      (.779,-.242,-1.206,1.009,.049),(.731,-.181,-1.194,1.153,.048),
      (1.38,.31,-.908,1.185,-.003),(.758,-.143,-1.225,1.025,.044),
      (.851,-.165,-1.247,.985,.035),(.81,-.205,-1.194,.991,.046),
      (.691,-.198,-1.023,1.098,.081),(.796,-.218,-1.188,.988,.043),
      (.709,-.22,-1.124,1.108,.056)]
def sampler(vs,ix,axis):
    """Frontmost contact along a body normal, binned on a 10 cm grid."""
    tri=vs[ix].reshape(-1,3,3).astype(float)
    if axis==1:tri=tri[:,:,[1,0,2]]
    a=tri[:,0];e=tri[:,1]-a;f=tri[:,2]-a
    det=e[:,1]*f[:,2]-e[:,2]*f[:,1]
    valid=abs(det)>1.e-11
    a=a[valid];e=e[valid];f=f[valid]
    inv=1./det[valid]
    u=np.column_stack([f[:,2],-f[:,1]])*inv[:,None]
    v=np.column_stack([-e[:,2],e[:,1]])*inv[:,None]
    lo=np.floor(tri[valid,:,1:].min(1)*10).astype(int)
    hi=np.floor(tri[valid,:,1:].max(1)*10).astype(int)
    bins=defaultdict(list)
    for i,((x0,y0),(x1,y1)) in enumerate(zip(lo.tolist(),hi.tolist())):
        for j in range(x0,x1+1):
            for k in range(y0,y1+1):
                bins[j,k].append(i)
    grid={key:(a[t],u[t],v[t],e[t,0],f[t,0]) for key,t in bins.items()}
    def contact(side,y,z):
        b=grid.get((int(y*10//1),int(z*10//1)))
        if not b:return
        anchor,u,v,e,f=b
        dy=y-anchor[:,1];dz=z-anchor[:,2]
        t=dy*u[:,0]+dz*u[:,1];s=dy*v[:,0]+dz*v[:,1]
        good=(s>=-.0001)&(t>=-.0001)&(s+t<=1.0001)
        p=side*(anchor[:,0]+t*e+s*f)
        if axis==1:good&=(p<.962)&(p>.54)
        if not np.any(good):return
        x=float(p[good].max())
        if x<(.52 if axis else .873):return
        return x*side
    return contact

def tube(b,coords,r,mat,axis=0):
    if len(coords)<2:return
    path=np.asarray(coords,dtype=np.float64)
    n=6 if r>.0043 else 5
    t=np.linspace(0,2*pi,n,endpoint=False)
    normal=np.array([1,0,0] if not axis else [0,1,0],dtype=np.float64)
    slope=np.gradient(path,axis=0)
    slope/=np.maximum(1.e-10,np.linalg.norm(slope,axis=1)[:,None])
    ax=np.cross(slope,normal)
    ax/=np.maximum(1.e-10,np.linalg.norm(ax,axis=1)[:,None])
    ay=np.cross(slope,ax)
    loops=path[:,None]+r*(ax[:,None]*np.cos(t)[None,:,None]+ay[:,None]*np.sin(t)[None,:,None])
    faces=[(p+j,p+(j+1)%n,p+(j+1)%n+n,p+j+n) for p in range(0,(len(path)-1)*n,n) for j in range(n)]
    size=len(loops)*n
    b.mesh(loops.reshape(-1,3).tolist(),faces+[tuple(reversed(range(n))),tuple(range(size-n,size))],
           mat,[True]*len(faces)+[False,False])
def lens(b,glow,m,rear,sign,j,L,tail):
    """A rounded lens with a compression seal and separate light ribbons."""
    d=sign
    inside=[.417,.43,.384,.418,.516,.417,.426,.418,.433,.401,.433][j]
    outside=[.812,.763,.796,.852,.956,.844,.852,.816,.803,.823,.842][j]
    angle=[.054,.048,.042,.035,.009,.044,.062,.061,.057,.056,.058][j]
    half=[.048,.062,.055,.066,.071,.052,.056,.052,.056,.046,.061][j]
    def xyz(t,h,dx):
        y=d*(inside+(outside-inside)*t);z=tail+angle*t+half*(.704+.328*t)*h
        x=rear(-1,y,z)
        if x is None or x>-.339*L:return None
        return x-dx,y,z
    for level,(xoff,mat) in enumerate([(.0045,m.black),(.0105,m.red)]):
        # The outer edge is curved in both directions on a corner lamp.
        rows=[]
        for i in range(27):
            w=i/26;u=(.014+w*.972) if level else w
            r=(.88 if level else 1.)*(.726+.274*min(1,5.25*min(w,1.-w))**.47)
            row=[xyz(u,r*q/3,xoff+.002*(1.-(q/3)**2)) for q in range(-3,4)]
            if None in row:continue
            if rows and max(dist(p,q) for p,q in zip(row,rows[-1]))>.132:break
            rows.append(row)
        faces=[];mats=[]
        for i in range(len(rows)-1):
            for k in range(6):
                u=i*7+k
                ids=(u,u+1,u+8,u+7)
                faces.append(ids if sign>0 else ids[::-1])
                mats.append(m.red if level and k!=2 else m.dark if level else mat)
        if faces:
            b.mesh(sum(rows,[]),faces,mats,True)
            if level:
                for k in (0,6):tube(b,[row[k] for row in rows],.0031,m.seal)
                for row in [rows[0],rows[-1]]:tube(b,row,.003,m.seal)
    def ribbon(body,y0,y1,low,high,r,mat,off):
        t=np.linspace(y0,y1,max(3,int(abs(y0-y1)*29)))
        points=[]
        for v in t:
            h=low+(v-y0)/(y1-y0)*(high-low)
            pos=xyz(v,h,off)
            if pos is None or (points and dist(pos,points[-1])>.09):break
            points.append(pos)
        tube(body,points,r,mat)
    top=.387 if j in (2,3,7,9) else .286
    ribbon(b,.064,.942,top,top,.014,m.red,.017)
    ribbon(glow,.066,.937,top,top,.0111,m.strip,.024)
    ribbon(glow,.112,.888,-.34,-.348,.0057,m.strip,.023)
    level=.189 if j%2 else .283
    ribbon(b,level,.39,.036,.036,.0051,m.back,.019)
    # A vertical joint separates the cluster on the lid and the flank.
    at=(.558-inside)/(outside-inside)
    if .09<at<.69:
        ls=[xyz(at,t,.033) for t in (-.928,-.44,.02,.43,.904)]
        if None not in ls:tube(b,ls,.0028,m.seal)
    if j in (0,1,3,4,7,10):
        for i in range(5):
            ys=.727+.044*i
            coords=[xyz(ys,t,.02) for t in (-.58,-.35,.0,.145)]
            if None not in coords:tube(glow,coords,.0046,m.strip)
def detail(b,glow,m,j,vs,ix,L,zplate,tail,cab=False):
    rear=sampler(vs,ix,0)
    panel=sampler(vs,ix,1)
    def line(pts,r,mat,side=-1,flank=False,step=.039,extra=0.,maxgap=.13):
        # Segment length is capped across handles and sharp corners. Every
        # strip can be viewed continuously from the left, right and above.
        sample=panel if flank else rear
        pts3=[]
        for ii,((u,v),(p,q)) in enumerate(zip(pts,pts[1:])):
            n=max(1,ceil(hypot(p-u,q-v)/step))
            for k in range(int(ii>0),n+1):
                y=u+(p-u)*k/n;z=v+(q-v)*k/n
                x=sample(side,y,z)
                if x is None or (not flank and z<1.045 and abs(x)<L*.345):
                    tube(b,pts3,r,mat,flank);pts3=[];continue
                x+=side*(.00155+extra)
                pos=(y,x,z) if flank else (x,y,z)
                if pts3 and dist(pos,pts3[-1])>=maxgap:
                    tube(b,pts3,r,mat,flank);pts3=[]
                pts3.append(pos)
        tube(b,pts3,r,mat,flank)
    lo,hi,ll,hh=GLASS[j]
    # Demister filaments and a dark perimeter seal.
    def gl(u,t):
        return u*(ll+(hh-ll)*t),(lo+(hi-lo)*t)+.013*(1.-u*u)
    if j in (7,10):
        # Fitted piece of dark safety glass, below the perimeter seal.
        rows=12;cols=29
        pts=[]
        for i in range(rows):
            for l in range(cols):
                y,z=gl(2*l/(cols-1)-1,i/(rows-1))
                x=rear(-1,y,z)
                if x is not None:pts.append((x-.005,y,z))
        if len(pts)==rows*cols:
            faces=[]
            for k in range(rows-1):
                for l in range(cols-1):
                    t=k*cols+l
                    faces.append((t,t+cols,t+cols+1,t+1))
            b.mesh(pts,faces,m.tint,True)
    pad=.0061 if j in (7,10) else 0.
    for t in [0.,1.]:
        line([gl(x/12,t) for x in range(-12,13)],.0047,m.seal,step=.043,extra=pad)
    for i in range(1,9):
        line([gl(.91*x/9,i/9) for x in range(-9,10)],.000586,m.rotor,step=.046,extra=.0011+pad,maxgap=.189)
    for d in (-1,1):
        line([gl(d,k/17) for k in range(18)],.0047,m.seal,step=.015,extra=pad)
    if j not in (3,4,5,8,10):
        line([gl(-.236,.086),gl(.236,.086)],.012,m.red,step=.026,extra=.006)
    else:
        line([gl(-.29,.974),gl(.29,.974)],.017,m.red,step=.026,extra=.002)
        line([gl(-.536,.111),gl(.366,.183)],.013,m.dark,step=.026,extra=.026)
        line([gl(.011,.027),gl(-.128,.141)],.012,m.black,step=.018,extra=.029)
    # The deck-lid pressing and its bright trim are interrupted by a small
    # neutral medallion. Sensor bezels sit below the plate recess.
    z=min(tail+.06,lo-.094)
    if j==7:z=.936
    for d in [-1,1]:
        line([(d*.042,z),(d*.166,z-.005),(d*.299,z-.004),(d*.393,z+.003)],.0082 if j%3 else .0113,m.chrome,step=.021,extra=.0045)
        lens(b,glow,m,rear,d,j,L,tail)
        # Recessed lid shut lines run down to the bumper.
        bottom=max(.452,zplate-.121)
        line([(0,bottom),(d*.393,bottom),(d*.471,bottom+.021),(d*.501,bottom+.057),
              (d*.558,tail-.018),(d*.558,tail+.051),(d*.565,min(lo-.038,tail+.096))],.00275,m.dark,step=.016,extra=.0009)
        line([(d*.565,min(lo-.038,tail+.096)),(d*.609,lo-.022)],.00263,m.dark,step=.012,extra=.0014)
        q=.451 if j in (3,8,10) else .341 if j==7 else .316
        line([(0,q+.018),(d*.399,q+.015),(d*.535,q),(d*.711,q-.002)],.014,m.seal,step=.019)
        line([(0,q+.032),(d*.361,q+.033),(d*.528,q+.026),(d*.784,q+.028)],.0059,m.rotor,step=.021)
        for u in (.32,.707):
            z0=max(.424,bottom-.071)
            x=rear(-1,d*u,z0)
            if x and abs(x)>L*.369:
                b.cyl((x+.005,d*u,z0),(x-.006,d*u,z0),.0108,m.dark,12)
                b.cyl((x-.005,d*u,z0),(x-.008,d*u,z0),.0081,m.rotor,10)
    x=rear(-1,0,z)
    if x is not None:
        b.cyl((x+.022,0,z),(x-.011,0,z),.046,m.dark,28)
        b.torus((x-.012,0,z),(1,0,0),.044,.0045,m.chrome,28,5)
        b.cyl((x-.013,-.02,z-.01),(x-.013,.006,z+.023),.0046,m.rim,6)
        b.cyl((x-.013,.006,z+.023),(x-.013,.022,z-.015),.0046,m.rim,6)
    # Metal bead and rubber seals. Door shut lines are left shallow and
    # narrow so only grazing light picks them up from the opposite kerb.
    a,c,e,h,dz=DOOR[j]
    def belt(x):return h+dz*(a-x)/(a-e)
    sill=.279 if j in (0,1,2,4,5,6,7,9) else .375
    for d in (-1,1):
        def sidepath(p,r,k,step=.052,extra=0.):line(p,r,k,d,True,step,extra,maxgap=.08)
        if j==7:
            # Follow the actual changes of inclination around the C-pillar.
            path=[(e,belt(e)),(-1.26,1.135),(-1.22,1.235),(-1.102,1.295),
                  (-.955,1.343),(-.731,1.387),(-.417,1.404),(-.158,1.40),
                  (.101,1.343),(.268,1.251),(.451,1.133)]
            sidepath(path,.007,m.black,step=.025,extra=.0068)
            sidepath(path,.0036,m.chrome,step=.025,extra=.012)
            sidepath([(-.989,1.056),(-1.010,1.32)],.009,m.black,step=.023)
        sidepath([(a-.076,h),(c,belt(c)),(e,belt(e))],.011,m.black)
        sidepath([(a-.082,h-.013),(c,belt(c)-.013),(e,belt(e)-.013)],.0064,m.chrome,extra=.0021)
        sidepath([(a,h-.038),(a+.015,.745),(a-.014,sill+.091),(a-.049,sill),(e+.408,sill),
            (e+.346,sill+.069),(e+.261,sill+.283),(e+.067,sill+.517),(e,belt(e))],.0027,m.dark,step=.034)
        sidepath([(c-.024,sill),(c-.016,.564),(c,belt(c))],.0025,m.dark,step=.039)
        sidepath([(c,belt(c)),(c-.026,hi-.013)],.015,m.seal,step=.019,extra=.002)
        sidepath([(a-.038,sill+.034),(c,sill+.038),(e+.387,sill+.042)],.009,m.rotor)
        if cab:
            # Small inset municipal mark on the front door of either cab.
            x=.326;z=.686;y=panel(d,x,z)
            if y is not None:
                badge=b.local((x,y+.004*d,z),pi if d>0 else 0)
                badge.box((0,0,0),(.315,.018,.115),m.wh)
                badge.box((0,-.008,.044),(.291,.006,.009),m.green)
                badge.cyl((-.099,-.0098,-.004),(-.099,-.013,-.004),.039,m.green,16)
                badge.box((-.099,-.014,.01),(.044,.003,.009),m.wh)
                badge.box((-.099,-.014,-.006),(.009,.003,.032),m.wh)
                badge.text('北京出租',(.043,-.012,-.005),.04,m.navy,width=.183,depth=.0025)
        if j!=4:
            for handle in (c+.143,e+.201):
                H=belt(handle)-.126
                sidepath([(handle-.09,H),(handle+.09,H)],.016,m.seal,step=.018,extra=.007)
                sidepath([(handle-.086,H+.003),(handle+.084,H+.003)],.0115,m.chrome,step=.027,extra=.018)
