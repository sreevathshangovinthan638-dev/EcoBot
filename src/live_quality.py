"""Bounded luminance correction for webcam frames. Never fabricate dark detail."""
import cv2
import numpy as np

def setup(cap):
    # Request driver-managed focus and exposure only when supported.
    if not hasattr(cap,'getBackendName'):return
    try:
        backend=cap.getBackendName()
        if backend=='DSHOW':cap.set(cv2.CAP_PROP_AUTO_EXPOSURE,.75)
        elif backend=='V4L2':cap.set(cv2.CAP_PROP_AUTO_EXPOSURE,3)
        cap.set(cv2.CAP_PROP_AUTOFOCUS,1)
    except cv2.error:pass

def prepare(frame):
    if frame is None or not frame.size:return frame,False,'No frame'
    yuv=cv2.cvtColor(frame,cv2.COLOR_BGR2YCrCb)
    y=yuv[:,:,0]
    mean=float(y.mean())
    low,high=np.percentile(y[::3,::3],[3,97])
    info=f'Light {mean:.0f}/255'
    if high<24 or mean<12:return frame,False,info+' • Open shutter or add light'
    if low>231 or mean>242:return frame,False,info+' • Reduce glare'
    if high-low<14:return frame,False,info+' • Very low contrast'
    # Measure before sharpening to avoid accepting amplified sensor noise.
    smooth=cv2.GaussianBlur(y,(5,5),1)
    mag=cv2.magnitude(cv2.Sobel(smooth,cv2.CV_32F,1,0),cv2.Sobel(smooth,cv2.CV_32F,0,1))
    edge=float(np.percentile(mag[::2,::2],99.5))
    if mean<88 or mean>180:
        gamma=float(np.clip(np.log(110/255)/np.log(mean/255),.55,1.65))
        lut=np.round(255*(np.arange(256)/255.)**gamma).astype('uint8')
        y=cv2.LUT(y,lut)
        enhanced=cv2.createCLAHE(clipLimit=1.6,tileGridSize=(8,8)).apply(y)
        y=cv2.addWeighted(y,.65,enhanced,.35,0)
        info+=f' → {y.mean():.0f}'
    if edge<26:
        yuv[:,:,0]=y
        return cv2.cvtColor(yuv,cv2.COLOR_YCrCb2BGR),False,info+' • Hold still and refocus'
    if edge<80:
        y=cv2.addWeighted(y,1.35,cv2.GaussianBlur(y,(5,5),1),-.35,0)
    yuv[:,:,0]=y
    return cv2.cvtColor(yuv,cv2.COLOR_YCrCb2BGR),True,info+' • Detection active'

class Stable:
    def __init__(self): self.last=[]
    def update(self,boxes,threshold):
        fresh=[b for b in boxes if b[3]>threshold]
        matches=[b for b in fresh if any(a[2]==b[2] and (a[0]-b[0])**2+(a[1]-b[1])**2<=.08**2 for a in self.last)]
        self.last=fresh
        return max(matches,key=lambda b:b[3],default=None)
