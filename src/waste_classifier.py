NAMES=['plastic','paper','cardboard','metal','other']
# Conservative TACO category IDs. Ambiguous composites stay in other.
GROUPS=[[4,5,7,21,24,27,29,36,37,38,39,40,41,44,47,48,49,55],
        [20,30,31,32,33,34,56],[13,14,15,17,18,19],[0,8,10,12,28,50,52]]
def material(i):
    return next((k for k,g in enumerate(GROUPS) if i in g),4)
