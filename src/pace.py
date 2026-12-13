"""Budget CPU paths across a native timed shot. All frames retain full spatial and temporal resolution."""
from statistics import median
import math

class ExposurePlan:
    def __init__(self,start,end,deadline,initial,options):
        self.start,self.end=start,end
        self.deadline=deadline
        self.samples=initial
        self.last=start-1
        self.history=[]
        self.settings=options
        self.index=sum(start>=s for s in (1,193,321,449,705,833,1025,1217,1409))
        # Save headroom on the valley shots for the audience, stone vault and rigging.
        self.ratio=(.83,.88,.95,1.,.96,1.,.97,1.,.985)[self.index-1]
    def observe(self,frame,seconds,samples):
        if frame!=self.start:self.history.append((seconds,samples))
        self.history=self.history[-22:]
    def count(self,f,now,config=None):
        config=self.settings if config is None else config
        low=max(2,min(12,int(config.get('min',2))))
        high=max(low,min(20,int(config.get('max',9))))
        def done(q):return max(low,min(high,int(q)))
        if 'fixed' in config:
            self.samples=done(config['fixed'])
            self.last=f
            return self.samples
        if not self.history:
            self.samples=done(config.get('start',{}).get(str(self.index),self.samples))
            self.last=f
            return self.samples
        self.samples=done(self.samples)
        elapsed=f-self.last
        if len(self.history)<4 or elapsed<5:return self.samples
        window=self.history[-min(9,elapsed):]
        budget=(self.deadline-now)/max(1,self.end-f)
        target=budget*config.get('ratios',{}).get(str(self.index),self.ratio)
        # A surplus near the end should not make otherwise similar shots slow down.
        goal=max(1.,min(float(config.get('target_ceiling_s',target)),target))
        # A fixed portion of each exposure is geometry, denoising and file I/O.
        floor=max(3.,min(13.,median(t for t,s in window)*.17))
        cost=median(max(.75,(t-floor)/s) for t,s in window)
        stable=(goal-floor)/cost
        pace=cost*self.samples+floor
        # Favour a constant sample budget. Require sustained idle time for an increase.
        if pace>goal*1.12 and (elapsed>=8 or pace>goal*1.37):
            new=done(min(self.samples-1,math.floor(stable+.34)))
        elif elapsed>=14 and stable>=self.samples+.97 and pace<goal*.90:
            new=done(self.samples+1)
        else:return self.samples
        if new!=self.samples:
            self.samples=new
            self.last=f
        return self.samples
