import cv2
def quality(frame):
    if frame is None or not frame.size: return 'invalid'
    grey=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    if grey.mean()<40: return 'dark'
    if grey.mean()>225: return 'overexposed'
    if cv2.Laplacian(grey,cv2.CV_64F).var()<60: return 'blurry'
    return 'ok'
