def approach(x,distance):
    if x<.45: return 'LEFT'
    if x>.55: return 'RIGHT'
    return 'FORWARD' if distance>35 else 'PICK'
