"""Independent checks for PDSA traces, capacity limits and schedule counts."""
import json
from pathlib import Path
from itertools import product
from collections import deque
from xml.etree import ElementTree

base = Path(__file__).resolve().parents[1]
rows = {q["id"]: q for path in (base/"src/originals").glob("D*.json")
        for q in json.loads(path.read_text())}
for q in rows.values():
    if "figure" in q:
        assert q["figure"]["description"]
        svg = ElementTree.parse(base/"public"/q["figure"]["path"]).getroot()
        assert svg.attrib["viewBox"]

checked_nats = set()

def check(name, value):
    q = rows[name]
    k = q["answer"]
    if not q["options"]:
        checked_nats.add(name)
    expected = q["options"][ord(k)-65].strip("$") if q["options"] else k
    assert str(value) == expected, (name, value, expected)

# Four updates expand the second component to 3a + 5b.
check("D2-05", 3*1 + 5*3)
check("D2-08", sum(i % j == 0 for i in range(1, 9) for j in range(1, i+1)))
check("D2-10", sum(next((d for d in range(2, n) if n%d == 0), -1) for n in range(2,11)))
check("D2-11", 7*45)
check("D2-14", sum(1 << i for i in range(6)))

def count_calls(n, children, leaf):
    if n <= 1:
        return leaf(n)
    return sum(count_calls(x, children, leaf) for x in children(n))

check("D3-08", count_calls(7, lambda n: (n-1,n-2), lambda n:n))
check("D3-14", count_calls(50, lambda n:(n//2,(n+2)//3), lambda _:1))
def copies(n):
    return 0 if n<2 else n + copies(n//2) + copies(n-n//2)
check("D3-10",copies(7))

def outputs(n, capacity, nxt=1, stack=(), prefix=()):
    if len(prefix)==n:
        yield prefix
    if nxt<=n and len(stack)<capacity:
        yield from outputs(n,capacity,nxt+1,stack+(nxt,),prefix)
    if stack:
        yield from outputs(n,capacity,nxt,stack[:-1],prefix+(stack[-1],))

check("D4-07", min(c for c in range(1,6) if (2,4,3,5,1) in outputs(5,c)))
check("D4-11",len(set(outputs(5,2))))
target=(3,2,5,4,7,1,6)
check("D4-13",max(i for perm in outputs(7,7) for i in range(8) if target[:i]==perm[:i]))
bars=[2,1,5,6,2,3]
check("D4-14", max((j-i)*min(bars[i:j]) for i in range(6) for j in range(i+1,7)))

q=deque(range(1,8))
while len(q)>1:
    q.rotate(-2)
    q.popleft()
check("D5-14",q[0])
jobs=deque(enumerate([5,3,7]))
time=0
while jobs:
    job,left=jobs.popleft()
    time+=min(2,left)
    if left>2:
        jobs.append((job,left-2))
    elif job==0:
        check("D5-08",time)
valid=[]
for seq in product([-1,1],repeat=6):
    depths=[sum(seq[:i]) for i in range(1,7)]
    if min(depths)>=0 and max(depths)<=2 and depths[-1]==0:
        valid.append(max(depths))
assert len(valid)==4 and valid.count(1)==1 and rows["D5-15"]["answer"]=="ABD"
print("PDSA traces, stack permutations, queues and SVG checks passed")

# Linked lists, trees and hashing
from itertools import permutations, combinations
from fractions import Fraction

check("D6-02", 17 - 1)
check("D6-05", sum(max(0, length-1) for length in range(10)))
left, right = [1,4,7,10], [2,3,8,9,11]
comparisons = 0
while left and right:
    comparisons += 1
    (left if left[0] < right[0] else right).pop(0)
check("D6-08", comparisons)

successor = list(range(1,12)) + [7]
slow = fast = rounds = 0
while True:
    slow, fast = successor[slow], successor[successor[fast]]
    rounds += 1
    if slow == fast:
        break
check("D6-11", rounds)
a, b = list("abcdXYZ") + [None], list("efghijkXYZ") + [None]
check("D6-13", next(i for i, (p,q) in enumerate(zip(a+b,b+a)) if p==q))
seq = list(range(1,13))
for _ in range(2):
    seq = [seq.pop(0 if i%2 == 0 else -1) for i in range(12)]
check("D6-14", seq[7])

check("D7-05", sum(2*i>86 for i in range(1,87)))
check("D7-08", next(n for n in range(42) if 12+2*(41-12-n)==40))
def bst(keys):
    slots = {}
    for key in keys:
        pos = 1
        while pos in slots:
            pos = 2*pos + (key > slots[pos])
        slots[pos] = key
    return slots

check("D7-10", sum(bst(p)==dict(enumerate([4,2,5,1,3],1))
                   for p in permutations(range(1,6))))
check("D7-11", sum(i.bit_length()-1 for i in range(1,21)))
def shapes(pre, post):
    if not pre:
        return 1
    if pre[0] != post[-1]:
        return 0
    return sum(shapes(pre[1:i+1],post[:i])*shapes(pre[i+1:],post[i:-1])
               for i in range(len(pre)))
check("D7-13", shapes("ABCDEF","CBFEDA"))
def distance(i,j):
    steps = 0
    while i!=j:
        i,j = max(i,j)//2,min(i,j)
        steps += 1
    return steps
check("D7-14", sum(distance(i,j)==3 for i,j in combinations(range(1,10),2)))

def insert(keys,m=7,square=False):
    table = [None]*m
    for key in keys:
        for i in range(m):
            slot = (key + (i*i if square else i))%m
            if table[slot] is None:
                table[slot] = key
                break
        else:
            raise ValueError("No free slot in probe sequence")
    return table

check("D8-01",47%11)
check("D8-02",30/12)
check("D8-04",insert([5,12,13,19]).index(19))
check("D8-05",[v for v in [9,17,12,4,7,2] if v%5==2].index(7)+1)
check("D8-08",insert([10,21,32,43],11,True).index(43))
assert [i for i in [5,6,7,11] if len({k*i%12 for k in range(12)})==12]==[5,7,11]
q = rows["D8-10"]
orders = [tuple(map(int,op.strip("$").split(","))) for op in q["options"]]
assert [idx for idx,p in enumerate(orders) if insert(p)==[None,8,15,2,9,None,None]]==[ord(q["answer"])-65]
check("D8-11", sum(Fraction(1,5) for _ in combinations(range(10),2)))
check("D8-13",sum(insert(p)==[None,1,8,3,10,None,None] for p in permutations([1,8,3,10])))
table = insert([8,1,3,4,6,7],8)
costs = [next(i+1 for i in range(8) if table[(start+i)%8] is None) for start in range(8)]
check("D8-14",sum(costs)/len(costs))
print("Linked list traces, tree shapes and hash table checks passed")

# Linear search, binary search and elementary sorts
from statistics import mean
from bisect import bisect_left, bisect_right

def array_for(name):
    path = base / "public" / rows[name]["figure"]["path"]
    labels = [e.text for e in ElementTree.parse(path).getroot()
              if e.tag.endswith("text") and e.get("y")=="59"]
    return [int(s) if s.isdigit() else s for s in labels]

def choice(name):
    q = rows[name]
    return q["options"][ord(q["answer"])-65].replace("$","")

check("D9-01",array_for("D9-01").index(7))
check("D9-02",sum(v != 15 for v in array_for("D9-02")))
check("D9-04",bisect_left(array_for("D9-04"),11)+1)
check("D9-05",mean(range(1,25)))
check("D9-08",mean([*range(1,10),9,9,9]))
order = list("ABCDE")
total = 0
for item in "DBDEB":
    i = order.index(item)
    total += i+1
    order.insert(0,order.pop(i))
check("D9-10",total)
check("D9-11",mean(min(p) for p in combinations(range(1,9),2)))
def scan_cost(order):
    costs = dict(A=4,B=1,C=1)
    freq = dict(A=5,B=3,C=2)
    return sum(freq[x]*sum(costs[y] for y in order[:i+1]) for i,x in enumerate(order))
assert choice("D9-13").split()==list(min(permutations("ABC"),key=scan_cost))
check("D9-14",mean(next((i+1 for i,b in enumerate(seq) if b),5)
                    for seq in product([0,1],repeat=5)))

def probes(a,x):
    seen=[]
    lo,hi=0,len(a)-1
    while lo<=hi:
        m=(lo+hi)//2
        seen.append(a[m])
        if x==a[m]:
            break
        if x<a[m]:
            hi=m-1
        else:
            lo=m+1
    return seen

check("D10-01",probes(array_for("D10-01"),0)[0])
check("D10-02",len(probes(array_for("D10-02"),29)))
assert choice("D10-04")==", ".join(map(str,probes(array_for("D10-04"),10)))
check("D10-05",bisect_left(array_for("D10-05"),6))
check("D10-07",bisect_right(array_for("D10-07"),5))
check("D10-08",max(n for n in range(1,100)
                    if max(len(probes(range(n),x)) for x in range(-1,n+1))<=6))
check("D10-11",sum(len(probes(range(15),x)) for x in range(15)))
a=array_for("D10-13")
check("D10-13",a.index(min(a)))
idx=1
visited=[idx]
while idx<37:
    idx*=2
    visited.append(idx)
lo,hi=visited[-2:]
while hi-lo>1:
    m=(lo+hi)//2
    visited.append(m)
    if m<37:
        lo=m
    else:
        hi=m
check("D10-14",len(visited))

def bubble(a,end):
    swaps=0
    for i in range(1,end):
        if a[i-1]>a[i]:
            a[i-1],a[i]=a[i],a[i-1]
            swaps+=1
    return swaps

def selection(a,passes):
    for i in range(passes):
        j=min(range(i,len(a)),key=lambda k:str(a[k])[0])
        a[i],a[j]=a[j],a[i]
    return a

assert choice("D11-01")==",".join(map(str,selection(array_for("D11-01"),1)))
check("D11-02",bubble(array_for("D11-02"),5))
a=array_for("D11-04")
assert choice("D11-04")==",".join(map(str,sorted(a[:5])+a[5:]))
check("D11-05",sum(range(13)))
assert choice("D11-07")==" ".join(s[1] for s in selection(array_for("D11-07"),3))
check("D11-08",sum(x>y for x,y in combinations(array_for("D11-08"),2)))
a=[5,2,4,1,3]
comparisons=0
for i in range(1,len(a)):
    j=i
    while j>0:
        comparisons+=1
        if a[j-1]<=a[j]:
            break
        a[j-1],a[j]=a[j],a[j-1]
        j-=1
check("D11-10",comparisons)
check("D11-11",sum(Fraction(1,2) for _ in combinations(range(12),2)))
a=array_for("D11-13")
comparisons=0
for end in range(len(a),1,-1):
    comparisons+=end-1
    if not bubble(a,end):
        break
check("D11-13",comparisons)
count=0
for perm in permutations(range(6)):
    a=list(perm)
    bubble(a,6)
    count+=a==sorted(a)
check("D11-14",count)
print("Search costs, array traces and sorting enumeration passed")

# Merge sort, quicksort and graph questions
from functools import lru_cache

def interleavings(m,n):
    for positions in combinations(range(m+n),m):
        # Each step takes one item until the front comparison is no longer needed.
        left,right=m,n
        for i in range(m+n):
            if i in positions:
                left-=1
            else:
                right-=1
            if not left or not right:
                yield i+1
                break

check("D12-13",list(interleavings(3,4)).count(6))
check("D12-14",mean(interleavings(2,3)))
def merge_bounds(n, worst):
    if n<2:
        return 0
    a,b=n//2,n-n//2
    return merge_bounds(a,worst)+merge_bounds(b,worst)+(n-1 if worst else a)

check("D12-08",merge_bounds(32,False))
check("D12-10",merge_bounds(7,True))
def min_cost(files):
    if len(files)==1:
        return 0
    return min(a+b+min_cost([v for i,v in enumerate(files) if i not in (j,k)]+[a+b])
               for (j,a),(k,b) in combinations(enumerate(files),2))
check("D12-11",min_cost([3,5,8,11]))

@lru_cache(None)
def quick_costs(n):
    if n<2:
        return {0}
    return {n-1+a+b for i in range(n) for a in quick_costs(i) for b in quick_costs(n-1-i)}

def selected(name):
    q=rows[name]
    return {q["options"][ord(c)-65].strip("$") for c in q["answer"]}

check("D13-05",max(quick_costs(10)))
check("D13-08",min(quick_costs(31)))
check("D13-11",mean(max(i,19-i)<=14 for i in range(20)))
check("D13-14",f"{mean(b==5 for a,b,c in combinations(range(1,10),3)):.3f}")
assert selected("D13-15")=={str(i) for i in quick_costs(7)&{9,10,11,20}}
a=[7,2,9,1,5]
i=0
for j in range(len(a)-1):
    if a[j]<a[-1]:
        a[i],a[j]=a[j],a[i]
        i+=1
a[i],a[-1]=a[-1],a[i]
assert choice("D13-04")==",".join(map(str,a))

def graph(name,x=0):
    desc=rows[name]["figure"]["description"]
    edges={}
    for item in desc.split("Edges: ")[1].rstrip(".").split(", "):
        edge,_,weight=item.partition(" weight ")
        a,b=edge.replace(" to ","–").split("–")
        edges[a,b]=x if weight=="x" else int(weight or 1)
        if desc.startswith("Undirected"):
            edges[b,a]=edges[a,b]
    return edges

vertices="ABCDEF"
def paths(edges,v="A",end="F",visited=""):
    if v==end:
        yield ()
        return
    for u,w in edges:
        if u==v and w not in visited:
            for suffix in paths(edges,w,end,visited+v):
                yield ((u,w),)+suffix

def orders(edges):
    return {" ".join(seq) for seq in permutations(vertices)
            if all(seq.index(a)<seq.index(b) for a,b in edges)}

assert selected("D14-06")==orders(graph("D14-06"))&set(rows["D14-06"]["options"])
check("D14-11",len(orders(graph("D14-11"))))
def is_tree(edges):
    reached={"A"}
    for _ in range(5):
        for a,b in edges:
            if a in reached or b in reached:
                reached.update([a,b])
    return len(reached)==6

edges=[e for e in graph("D14-14") if e[0]<e[1]]
check("D14-14",sum(is_tree(t) for t in combinations(edges,5)))
def walks(edges,u,v,n):
    if n==0:
        return int(u==v)
    return sum(walks(edges,b,v,n-1) for a,b in edges if a==u)

edges=graph("D14-15")
assert [walks(edges,*args) for args in [('A','A',2),('B','E',2),('A','F',3)]]==[2,2,2]
assert sum(walks(edges,u,u,3) for u in vertices)==12

def costs(edges):
    return sorted(sum(edges[e] for e in p) for p in paths(edges))

check("D16-02",costs(graph("D16-02"))[0])
distances=costs(graph("D16-08"))
check("D16-08",distances.count(distances[0]))
assert costs(graph("D16-09"))[0]==4
for x in [0,1,2,2.99,3,4,10]:
    dist=costs(graph("D16-10",x))
    assert (dist[0]==4+x and dist[1]>dist[0])==(x<3)
edges=graph("D16-11")
check("D16-11",min(sum(edges[e] for e in p)-max(edges[e] for e in p) for p in paths(edges)))
edges=graph("D16-14")
check("D16-14",max(costs({e:w for e,w in edges.items() if e!=bad})[0]
                   for bad in edges)-costs(edges)[0])
print("Merge interleavings, pivot costs, graph enumeration and weighted paths passed")

# Traverse the same edge sets supplied to screen readers and the review export.
def traversal_graph(number, remove=None):
    name = f"D15-{number:02}"
    description = rows[name]["figure"]["description"]
    adj = {v: set() for v in "ABCDEFG"}
    for edge in description.split("edges ")[1].rstrip(".").split(", "):
        u,v = edge.split("–")
        if u+v != remove:
            adj[u].add(v)
            adj[v].add(u)
    return adj

def bfs(adj,order="ABCDEFG"):
    queue = deque("A")
    parents = {"A":None}
    distance = {"A":0}
    count = {"A":1}
    snapshots=[]
    while queue:
        u = queue.popleft()
        for v in sorted(adj[u],key=order.index):
            if v not in parents:
                parents[v]=u
                distance[v]=distance[u]+1
                count[v]=0
                queue.append(v)
            if distance[v]==distance[u]+1:
                count[v]+=count[u]
        snapshots.append(tuple(queue))
    return parents,distance,count,snapshots

def dfs(adj):
    parent,depth,finish={},{},[]
    def visit(v,p,d):
        parent[v],depth[v]=p,d
        for w in sorted(adj[v]):
            if w not in parent:
                visit(w,v,d+1)
        finish.append(v)
    for root in adj:
        if root not in parent:
            visit(root,None,0)
    return parent,depth,finish

assert choice("D15-01")==" and ".join(v for v,d in bfs(traversal_graph(1))[1].items() if d==2)
check("D15-02",len(bfs(traversal_graph(2))[0]))
assert choice("D15-04")==", ".join(bfs(traversal_graph(4))[3][2])
check("D15-05",dfs(traversal_graph(5))[1]["E"])
assert {v for v,p in dfs(traversal_graph(6))[0].items() if p is None}=={"A","C","G"}
check("D15-07",bfs(traversal_graph(7))[2]["G"])
check("D15-08",dfs(traversal_graph(8))[2].index("B")+1)
g=traversal_graph(10)
bp,dp=bfs(g)[0],dfs(g)[0]
assert {v for v in bp if bp[v]!=dp[v]}=={"C","E"}
assert {v for v in rows["D15-10"]["options"] if bp[v]!=dp[v]}=={choice("D15-10")}

# Enumerate permutations independently at each vertex before advancing the queue.
def bfs_variants(adj, queue=("A",), parents=None):
    if parents is None:
        parents={"A":None}
    if not queue:
        yield parents
        return
    u=queue[0]
    for seq in permutations(adj[u]-parents.keys()):
        yield from bfs_variants(adj,queue[1:]+seq,parents|dict.fromkeys(seq,u))

possible={" ".join(p) for p in bfs_variants(traversal_graph(9))}
assert selected("D15-09")==possible.intersection(rows["D15-09"]["options"])
assert {(p["E"],p["G"]) for p in bfs_variants(traversal_graph(12))}=={
    ("B","D"),("B","E"),("C","E"),("C","F")}
check("D15-13",len({tuple(p) for p in bfs_variants(traversal_graph(13))}))
g=traversal_graph(11)
queue=deque("A")
seen=set()
removed=0
while queue:
    u=queue.popleft()
    removed+=1
    if u not in seen:
        seen.add(u)
        queue.extend(sorted(g[u]-seen))
check("D15-11",removed)
g=traversal_graph(14)
tree={v:set() for v in g}
for v,p in dfs(g)[0].items():
    if p:
        tree[v].add(p)
        tree[p].add(v)
def tree_distance(u,v,prev=None):
    if u==v:
        return 0
    return 1+min((tree_distance(w,v,u) for w in tree[u] if w!=prev), default=100)
check("D15-14",sum(tree_distance(u,v)>=3 for u in g for v in g[u] if u<v))
before=bfs(traversal_graph(15))[1]
assert selected("D15-15")=={e for e in rows["D15-15"]["options"]
    if len(d:=bfs(traversal_graph(15,e))[1])==7 and d["G"]>before["G"]}
print("BFS variants, DFS trees and reachability passed")

# Track every numerical item, including small Python traces. Recreate the
# operations here so running the test never executes code from question data.
values = [2, 4, 6, 8, 10]
check("D1-02", values[len(values)-2] - values[1])
v = [2]
for _ in range(2):
    v[0] += 1
check("D1-05", 9 + v[0])
shared = []
sums = []
for target, x in [(shared, 2), ([], 5), (shared, 3)]:
    target.append(x)
    sums.append(sum(target))
check("D1-08", sum(sums))
matrix = [[0]*3]*3
for i in range(3):
    matrix[i][i] += i+1
matrix[1] = list(matrix[1])
matrix[0][2] += 4
check("D1-11", sum(map(sum, matrix)))
states = [0, 0]
total = 0
for index, x in [(0,1), (1,2), (0,3), (0,4)]:
    states[index] = 2*states[index]+x
    total += states[index]
check("D1-14", total)
check("D2-02", sum(x for x in [5,2,7,4,1] if x%2))
check("D3-02", 1 + len(range(7, 0, -2)))
check("D3-05", sum((-1)**i * int(x) for i,x in enumerate(reversed("5824"))))
pending, expanded, calls = [10], set(), 0
while pending:
    n = pending.pop()
    calls += 1
    if n >= 2 and n not in expanded:
        expanded.add(n)
        pending.extend([n-2, n-1])
check("D3-11", calls)
stack = [7, 4]
for _ in range(3):
    stack.pop()
    stack.extend([0, 0])
check("D4-02", len(stack))
for key, pushes in [("D4-05", "([{"), ("D4-08", "abcdef")]:
    depth = peak = 0
    for token in rows[key]["prompt"].split(chr(96))[1].split():
        depth += 1 if token in pushes else -1
        peak = max(depth, peak)
    check(key, peak)
check("D5-02", 4-2+3-1)
line = deque([4,8,1,6,9])
line.rotate(-17)
check("D5-05", line[0])
incoming, outgoing, operations = [], [], 0
for arrivals, departures in [(8,3), (6,7)]:
    incoming.extend(range(arrivals))
    operations += arrivals
    for _ in range(departures):
        if not outgoing:
            while incoming:
                outgoing.append(incoming.pop())
                operations += 2
        outgoing.pop()
        operations += 1
check("D5-11", operations)
children = {"A":"BC","B":"DE","C":"F","D":"G"}
def edge_height(node):
    return max((1+edge_height(child) for child in children.get(node,"")), default=0)
check("D7-02", edge_height("A"))
check("D12-02", len(range(1,18,2)))
left, right = deque([1,3,5]), deque([2,4,6,8])
comparisons = 0
while left and right:
    comparisons += 1
    (left if left[0] < right[0] else right).popleft()
check("D12-05", comparisons)
check("D13-02", 19-1)
check("D14-02", sum([3,3,3,3,2,2,1,1])//2)
check("D14-05", (15-1)-9)
forest = {v:{v} for v in "ABCDEF"}
redundant = 0
for u,v in "AB AC BC BD CE DE DF EF".split():
    if v in forest[u]:
        redundant += 1
    else:
        merged = forest[u] | forest[v]
        for w in merged:
            forest[w] = merged
assert len(forest["A"]) == 6
check("D14-08", redundant)
check("D16-05", min(14, 7+4))
assert checked_nats == {k for k,row in rows.items() if not row["options"]}
print(f"All {len(checked_nats)} PDSA numerical keys checked")
