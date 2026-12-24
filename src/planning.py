from heapq import heappush,heappop

def plan(start,goal,blocked,algo='A*',size=(18,13)):
    """Both planners use unit-cost orthogonal moves. Return path and expanded nodes."""
    if algo not in ('A*','Dijkstra'): raise ValueError(algo)
    if start in blocked or goal in blocked: return [],0
    q=[(0,0,start)]
    parents={start:None}
    costs={start:0}
    visited=0
    while q:
        _,g,node=heappop(q)
        if g!=costs[node]: continue
        visited+=1
        if node==goal:
            path=[]
            while node is not None:
                path.append(node)
                node=parents[node]
            return path[::-1],visited
        x,y=node
        for a,b in [(x+1,y),(x-1,y),(x,y-1),(x,y+1)]:
            n=a,b
            if not (0<=a<size[0] and 0<=b<size[1]) or n in blocked: continue
            if g+1>=costs.get(n,float('inf')): continue
            parents[n]=node
            costs[n]=g+1
            h=abs(goal[0]-a)+abs(goal[1]-b) if algo=='A*' else 0
            heappush(q,(g+1+h,g+1,n))
    return [],visited
