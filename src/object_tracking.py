class Tracks:
    def __init__(self): self.seen=set()
    def first(self,key):
        if key is None or key in self.seen: return False
        self.seen.add(key)
        return True
