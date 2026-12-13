"""A distant hill precinct inspired by the early imperial Capitoline temple.
The hill position is composed for the camera, not an archaeological survey."""
from sculpture import *
from forumfinish import CLAY,ASH,DARK,RED,BRASS,GREEN,COPPER,PANEL
SITE=(-667.,371.,59.4)
AZ=.687
def ground(x,y,level):
    if abs(x-SITE[0])>124 or abs(y-SITE[1])>124:return level
    dx=x-SITE[0];dy=y-SITE[1]
    a,b=xy(AZ)
    r=math.hypot(max(0,abs(a*dx+b*dy)-36),max(0,abs(-b*dx+a*dy)-44))
    fade=clamp(r/62.)
    return mix(SITE[2]-.16-.054*r,level,fade*fade*(3-2*fade))

def horse(g,x,y,z,k):
    # A small bronze quadriga on the ridge, four pairs of independently bent legs.
    start=len(g.v);m=BRASS if k%2 else 'Bronze'
    g.ball(0,0,1.71,.437,1.198,.531,m,14,9)
    g.ball(0,-.791,1.758,.453,.586,.592,m,14,9)
    g.ball(0,.761,1.775,.486,.618,.566,m,12,8)
    g.beam((0,-.817,1.951),(0,-1.322,2.964),.471,m,14,.241)
    g.wire([(0,-.449,2.034),(0,-.623,2.446),(0,-1.051,2.984),(0,-1.294,3.126)],.126,GREEN,9)
    g.ball(0,-1.384,2.913,.26,.332,.296,m,12,8)
    g.beam((0,-1.55,2.89),(0,-1.909,2.447),.209,m,12,.162)
    g.ball(0,-1.918,2.436,.176,.193,.162,m,10,7)
    for sg in (-1,1):
        g.beam((sg*.156,-1.342,3.06),(sg*.221,-1.317,3.381),.094,m,7,.009)
        g.ball(sg*.234,-1.532,2.963,.046,.048,.041,COPPER,7,5)
        for front in (False,True):
            dy=(-.834 if front else .73)
            lift=front and sg==(1 if k%2 else -1)
            a=V((.28*sg,dy,1.573))
            b=V((.323*sg,dy+(-.666 if lift else .11 if front else .364),1.03 if lift else .812))
            c=V((.331*sg,dy+(-.331 if lift else -.086 if front else .122),.461 if lift else .193))
            g.beam(a,b,.203,m,8,.112);g.beam(b,c,.115,m,8,.086)
            g.ball(*b,.126,.132,.137,m,8,6)
            g.ball(*(c-V((0,.051,.079))),.126,.196,.137,COPPER,9,6)
    g.wire([(0,1.091,1.976),(.147,1.548,1.518),(.119,1.72,.921),(.324,1.941,.737)],lambda i:.167-i*.031,GREEN,8)
    g.transform(start,(x,y,z),.083*(k-1.5),1.059)

def cladding(g):
    # A fifty-five by sixty metre base, three deep rows of columns at the front.
    g.box(0,0,-10.141,74,86,20.388,DARK)
    g.box(0,0,.056,75,87,.67,ASH)
    for sign in (-1,1):
        for j in range(10):
            g.box(sign*37.02,(j-4.5)*8.23,-4,.824,1.237,8.274,'Tufa')
        for j in range(10):
            x=(j-4.5)*7.221
            g.box(x,sign*43.1,-3.141,1.158,1.046,6.508,'Tufa')
            g.box(x,sign*42,1.029,6.996,1.035,1.465,'Lime4')
    g.box(0,0,2.197,54.86,60.,3.647,ASH)
    for i in range(18):
        g.box(0,-39.104+i*.539,.478+i*.202,34.146,.549,.236,'Lime3')
    for sg in (-1,1):
        g.box(sg*17.822,-34.96,2.122,1.436,10.56,4.271,'Tufa')
        g.box(sg*17.822,-34.96,4.316,1.695,10.727,.436,'Cornice')
        g.add(statue((sg+3)//2,'Bronze'),(sg*17.811,-38.766,4.512),0,1.57)
    for h,w,d,b,m in [(.738,56,61,.489,'Lime1'),(3.345,55.514,60.361,.359,'Plinth'),(3.889,55.9,61.029,.471,'Lime2')]:
        g.box(0,0,h,w,d,b,m)
    for j in range(3):
        x=(j-1)*12.648
        g.box(x,12.319,12.819,12.623,31.25,17.521,RED if j==1 else ASH)
        g.box(x,-3.387,11.277,7.596,1.123,14.671,BRASS)
        for i in range(2):
            for h in range(4):g.box(x+(i*2-1)*1.727,-3.976,6.052+3.475*h,2.828,.18,2.762,PANEL)
        g.box(x,-3.996,18.424,9.493,1.474,1.028,'Cornice')
    for k in range(3):
        for j in range(6):
            column(g,(j-2.5)*8.921,-26.442+k*8.679,4.093,17.128,2,1.283,'Cornice',False,'Marble')
    for sg in (-1,1):
        for j in range(5):column(g,sg*22.304,-.421+j*6.738,4.093,17.128,2,1.283,'Cornice',False,'Marble')
    for z,b,w,d,m in [(21.763,1.213,51.3,59.42,'Plinth'),(22.479,.361,52.364,60.231,'Cornice'),(23.302,1.479,51.78,59.81,RED),(24.166,.35,52.56,60.84,BRASS),(24.571,.526,53.42,61.579,'Lime3'),(24.93,.246,54.237,62.386,'Cornice')]:
        g.box(0,0,z,w,d,b,m)
    for sg in (-1,1):
        for j in range(34):
            x=(j-16.5)*1.49
            g.ball(x,sg*29.974,23.33,.429,.106,.477,BRASS,8,5)
            g.box(x,sg*30.618,24.489,.724,.421,.382,'Plinth')
        g.prism([(-26.621,25.019),(26.621,25.019),(0,32.726)],sg*30.59-.327,sg*30.59+.327,RED)
        g.poly([(27.347*sg,-31.418,25.629),(27.347*sg,31.418,25.629),(0,31.418,33.524),(0,-31.418,33.524)],COPPER)
        for j in range(106):
            y=(j-52.5)*.597
            g.beam((sg*27.296,y,25.627),(0,y,33.541),.156,BRASS if j%5 else 'Gold',6)
        for end in (-1,1):
            g.beam((sg*27.243,end*31.377,25.523),(0,end*31.377,33.358),.61,'Lime2',7)
            g.beam((sg*27.518,end*31.377,25.981),(0,end*31.377,33.779),.261,'Gilt',8)
        for j in range(-5,6):
            rate=2.49-.413*abs(j)
            g.add(statue((j+7)%4,'Gilt' if abs(j)<2 else 'Marble'),(j*4.162,31.132*sg,25.072),pi if sg>0 else 0,rate)
        for j in range(10):
            y=(j-4.5)*6.743
            g.lathe(26.69*sg,y,25.731,[(0,.667),(.713,.411),(.953,.637),(1.428,.443),(1.752,.071)],BRASS,11)
    g.box(0,-27.297,33.423,7.864,6.753,.93,BRASS)
    for k in range(4):horse(g,(k-1.5)*1.471,-28.998,33.882,k)
    for sg in (-1,1):
        g.wire([(sg*1.345,-25.89+1.191*cos(a),35.09+1.191*sin(a)) for a in np.linspace(0,tau,28)],.127,'Gilt',7)
        for j in range(10):g.beam((sg*1.345,-25.89,35.09),(sg*1.345,-25.89+1.191*cos(tau*j/10),35.09+1.191*sin(tau*j/10)),.027,'Gilt',6)
    g.box(0,-25.934,35.272,2.67,1.65,.471,COPPER)
    g.add(statue(3,'Gilt'),(0,-25.972,35.507),0,1.516)

def precinct():
    from latium import BATHS
    g=G();cladding(g)
    g.obj('Capitol • porch, three cellae and quadriga',BATHS,SITE,AZ)
    s['Capitol']='A six-column sanctuary with a gilded quadriga on a composed hilltop.'
    log('Hill sanctuary',len(g.v),'vertices')
