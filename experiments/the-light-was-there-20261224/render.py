"""Synthetic slit-scan exposures of one moving scene. No source photographs."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
W,H=960,1200

def times(mode,width=W):
    x=(np.arange(width)+.5)/width
    if mode=='with':return x
    if mode=='against':return 1-x
    if mode=='instant':return np.full(width,.5)
    raise ValueError(mode)

def scene(t, width=W, height=H):
    x=(np.arange(width)[None,:]+.5)/width
    y=(np.arange(height)[:,None]+.5)/height
    t=np.asarray(t)[None,:] if np.ndim(t) else t
    # One source event: a narrow bar of light traverses a wall and a suspended cloth.
    # Exposure time is assigned independently to each sensor column by the caller.
    rng=np.random.default_rng(4921)
    noise=rng.standard_normal((height,width))
    coarse=Image.fromarray(rng.integers(20,235,(96,76),dtype=np.uint8)).resize((width,height),Image.Resampling.BICUBIC)
    mott=(np.asarray(coarse,dtype=float)-127)/127
    floor=np.clip((y-.83)*6.5,0,1)
    beam_center=.055+.89*t+.12*(y-.5)+.013*np.sin(2*np.pi*t)
    def beam(xx,shift=0):
        delta=abs(xx-beam_center-shift)
        return np.exp(-(delta/.073)**6)*(.84+.16*np.sin(np.pi*t))
    light=beam(x)
    room=(.045+.006*mott+.011*(1-y))*(1-floor*.37)
    room+=light*(.27+.022*mott)*(1-floor*.53)
    room+=.013*np.exp(-((y-.833)/.003)**2)
    # A thin suspension cord and a cloth, with fixed top and moving lower hem.
    top=.195+.016*np.sin(np.pi*np.clip((x-.19)/.62,0,1))
    down=np.clip((y-top)/.56,0,1)
    sway=down**1.55*(.022*np.sin(2*np.pi*t+.9)+.012*np.sin(5*np.pi*t-4*y))
    u=(x-.205-sway)/.59
    left=.205+sway+.004*np.sin(21*y+3*t)
    right=.795+sway+.006*np.sin(18*y-4*t)
    hem=.746+.018*np.sin(2*np.pi*u+3*t)+.01*np.sin(7*np.pi*u-7*t)+.015*(u-.5)**2
    # Continuous relief field; its derivative supplies directional lighting.
    phase=2*np.pi*(3.4*u+.26*np.sin(4*y+3*t)+.25*down*np.sin(2*np.pi*t))
    fine=2*np.pi*(7.8*u-.20*np.sin(8*y-4*t))
    z=.018*np.sin(phase)+.006*np.sin(fine)+.014*down*np.sin(2*np.pi*u-2*np.pi*t)
    slope=.018*2*np.pi*3.4/.59*np.cos(phase)+.006*2*np.pi*7.8/.59*np.cos(fine)+.014*down*2*np.pi/.59*np.cos(2*np.pi*u-2*np.pi*t)
    shade=np.clip((.72-.44*slope)/np.sqrt(1+slope*slope),.12,1)
    cloth_light=beam(x,.028*z/.025)
    cloth=(.07+.105*shade)+cloth_light*(.33+.66*shade)
    cloth*=.97+.024*mott+.009*np.sin(y*height*2*np.pi/3.8)+.008*np.sin(x*width*2*np.pi/3.1)
    # Seam at lower hem and narrow side seams, with no decorative pattern.
    cloth*=1-.22*np.exp(-((y-(hem-.008))/.0022)**2)-.12*np.exp(-((x-left-.007)/.002)**2)-.10*np.exp(-((right-x-.007)/.002)**2)
    mask=np.clip((x-left)*width,0,1)*np.clip((right-x)*width,0,1)*np.clip((y-top)*height,0,1)*np.clip((hem-y)*height,0,1)
    shadow=np.clip((x-left-.014)*width/11,0,1)*np.clip((right+.021-x)*width/11,0,1)*np.clip((y-top-.008)*height/8,0,1)*np.clip((hem+.017-y)*height/13,0,1)
    room*=1-.57*shadow
    cord_y=.179+.031*(1-((x-.5)/.5)**2)
    cord=np.exp(-((y-cord_y)*height/.8)**2)*(.07+.29*light)
    room+=cord
    # Three small wooden clips, fixed in space; their shadows share the event.
    clip_mask=np.zeros((height,width))
    for cx in (.245,.5,.755):
        cy=.179+.031*(1-((cx-.5)/.5)**2)
        cm=np.clip((.0065-abs(x-cx))*width,0,1)*np.clip((.018-abs(y-cy+.009))*height,0,1)
        clip_mask=np.maximum(clip_mask,cm)
    c=(room*(1-mask)+cloth*mask)*(1-clip_mask)+(.07+.33*light)*clip_mask
    # Restrained colour split: reflected room light cooler than the cloth and daylight.
    warm=np.clip(light*.76+mask*.30,0,1)
    rgb=np.stack([c*(.90+.17*warm),c*(.99+.025*warm),c*(1.10-.26*warm)],axis=-1)
    # Film-like response; no clipping to a flat white rectangle.
    rgb=np.clip(rgb,0,None); rgb=rgb/(.57+rgb)
    rgb=np.power(rgb,1.12)*.94
    rgb+=noise[...,None]*(.007+.008*rgb)
    return np.uint8(np.clip(rgb*255+.5,0,255))

def image(mode,width=W,height=H):return Image.fromarray(scene(times(mode,width),width,height))

def export(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    for mode in ('with','against','instant'):
        image(mode).save(out/(mode+'.jpg'),quality=94,subsampling=0,optimize=True)
if __name__=='__main__':export(sys.argv[1])
