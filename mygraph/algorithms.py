# 各种图类型的算法类
# 顶点统一是 1..n，构造时给 n 和边集
# 无权图的边是 (u, v)，有权图的边是 (u, v, w)
import heapq
from collections import deque


def _dmp_planar(g, want_faces=False):
    # DMP 平面性判定：只返回 True/False
    # 片段和面都增量维护，不每次从头重拆
    m = len(g.edges)
    if m == 0:
        return True
    if len(g.vertex) <= 2:
        return True

    def edge_id(u, v):
        for eid in g.adj[u]:
            e = g.edges[eid]
            if (e[0] == u and e[1] == v) or (e[0] == v and e[1] == u):
                return eid
        return -1

    # 找初始圈，显式栈迭代
    parent = {}
    parent_edge = {}
    dfn = {}
    timer = [0]
    cycle = [None]

    for start in g.vertex:
        if start in dfn:
            continue
        dfn[start] = timer[0]
        timer[0] += 1
        stack = [(start, -1, 0)]
        while len(stack) > 0:
            u, parent_eid, idx = stack[-1]
            if idx < len(g.adj[u]):
                eid = g.adj[u][idx]
                stack[-1] = (u, parent_eid, idx + 1)
                if eid == parent_eid:
                    continue
                e = g.edges[eid]
                v = e[1] if e[0] == u else e[0]
                if v == u:
                    continue
                if v not in dfn:
                    parent[v] = u
                    parent_edge[v] = eid
                    dfn[v] = timer[0]
                    timer[0] += 1
                    stack.append((v, eid, 0))
                elif dfn[v] < dfn[u] and cycle[0] is None:
                    path = []
                    x = u
                    while x != v:
                        path.append(x)
                        x = parent[x]
                    path.append(v)
                    path.reverse()
                    cycle[0] = path
                    break
            else:
                stack.pop()
        if cycle[0] is not None:
            break
    if cycle[0] is None:
        return True

    h_vertices = set(cycle[0])
    h_edges = set()
    for i in range(len(cycle[0])):
        u = cycle[0][i]
        v = cycle[0][(i + 1) % len(cycle[0])]
        eid = edge_id(u, v)
        if eid == -1:
            return False
        h_edges.add(eid)

    # 每个面：[顶点循环列表, 顶点集合]
    faces = []
    faces.append([list(cycle[0]), set(cycle[0])])
    faces.append([list(reversed(cycle[0])), set(cycle[0])])

    # 所有非自环边在两端挂一份，路径搜索用
    adj2 = {}
    for eid in range(m):
        e = g.edges[eid]
        if e[0] == e[1]:
            continue
        adj2.setdefault(e[0], []).append(eid)
        adj2.setdefault(e[1], []).append(eid)

    def build_bridges(edge_ids):
        # 按定义拆片段：H-H 的非 H 边单独成片，其余按 G-V_H 连通分支归组
        hh = []
        rest = []
        for eid in edge_ids:
            e = g.edges[eid]
            if e[0] in h_vertices and e[1] in h_vertices:
                hh.append(eid)
            else:
                rest.append(eid)

        result = []
        for eid in hh:
            e = g.edges[eid]
            vs = set()
            vs.add(e[0])
            vs.add(e[1])
            result.append((set([eid]), vs, set(vs)))

        adj3 = {}
        for eid in rest:
            e = g.edges[eid]
            for v in (e[0], e[1]):
                if v not in h_vertices:
                    adj3.setdefault(v, []).append(eid)

        seen_v = set()
        for start in adj3:
            if start in seen_v:
                continue
            comp = set()
            verts = set()
            stack = [start]
            seen_v.add(start)
            while len(stack) > 0:
                v = stack.pop()
                for eid in adj3.get(v, []):
                    if eid in comp:
                        continue
                    comp.add(eid)
                    e = g.edges[eid]
                    verts.add(e[0])
                    verts.add(e[1])
                    for w in (e[0], e[1]):
                        if w not in h_vertices and w not in seen_v:
                            seen_v.add(w)
                            stack.append(w)
            fixed = verts & h_vertices
            result.append((comp, verts, fixed))
        return result

    non_h = []
    for eid in range(m):
        e = g.edges[eid]
        if eid not in h_edges and e[0] != e[1]:
            non_h.append(eid)
    bridges = build_bridges(non_h)

    def split_face(face, a, b, inner):
        i = face.index(a)
        j = face.index(b)
        arc1 = []
        k = i
        while True:
            arc1.append(face[k])
            if k == j:
                break
            k = (k + 1) % len(face)
        arc2 = []
        k = j
        while True:
            arc2.append(face[k])
            if k == i:
                break
            k = (k + 1) % len(face)
        f1 = arc1 + list(reversed(inner))
        f2 = arc2 + list(inner)
        return f1, f2

    while len(bridges) > 0:
        # 先扫完所有片段，遇到 F=∅ 直接非平面
        fits_list = []
        chosen = None
        for idx in range(len(bridges)):
            comp, verts, fixed = bridges[idx]
            fits = []
            for fi in range(len(faces)):
                if fixed <= faces[fi][1]:
                    fits.append(fi)
                    if len(fits) == 2:
                        break
            if len(fits) == 0:
                return False
            fits_list.append(fits)
            if len(fits) == 1 and chosen is None:
                chosen = idx

        if chosen is None:
            chosen = 0
        idx = chosen
        comp, verts, fixed = bridges[idx]
        fits = fits_list[idx]
        fi = fits[0]
        face = faces[fi][0]

        # 找一条两端固定、中间不碰其他固定点的路
        fixed_list = list(fixed)
        found_fix = None
        for ai in range(len(fixed_list)):
            if found_fix is not None:
                break
            for bi in range(ai + 1, len(fixed_list)):
                a = fixed_list[ai]
                b = fixed_list[bi]
                prev = {}
                prev_edge = {}
                prev[a] = None
                q = deque()
                q.append(a)
                found = False
                while len(q) > 0:
                    u = q.popleft()
                    if u == b:
                        found = True
                        break
                    for eid in adj2.get(u, []):
                        if eid not in comp:
                            continue
                        e = g.edges[eid]
                        v = e[1] if e[0] == u else e[0]
                        if v != b and v in fixed:
                            continue
                        if v not in prev:
                            prev[v] = u
                            prev_edge[v] = eid
                            q.append(v)
                if found:
                    found_fix = (a, b, prev, prev_edge)
                    break
        if found_fix is None:
            return False

        a, b, prev, prev_edge = found_fix
        path_v = []
        x = b
        while x is not None:
            path_v.append(x)
            x = prev[x]
        path_v.reverse()
        path_e = []
        for i in range(len(path_v) - 1):
            path_e.append(prev_edge[path_v[i + 1]])

        inner = path_v[1:-1]
        f1, f2 = split_face(face, a, b, inner)
        faces[fi] = [f1, set(f1)]
        faces.append([f2, set(f2)])

        for v in path_v:
            h_vertices.add(v)
        for eid in path_e:
            h_edges.add(eid)

        # 只重拆当前片段剩下的边，其它片段不动
        remaining = set(comp)
        for eid in path_e:
            remaining.discard(eid)
        bridges.pop(idx)
        bridges.extend(build_bridges(remaining))

    if want_faces:
        g._dmp_last_faces = faces
    return True


class _GraphBase:
    # 子类改这三个开关
    directed = False
    weighted = False
    simple = False

    def __init__(self, n, edges=None):
        self.n = n
        self.vertex = {}
        for v in range(1, n + 1):
            self.vertex[v] = None
        self.edges = []
        self.adj = {}
        for v in self.vertex:
            self.adj[v] = []
        self._edge_set = set()
        if edges is not None:
            for e in edges:
                self.add_edge(*e)

    @classmethod
    def _from_data(cls, vertices, edges):
        # 算法里造子图用，顶点可以是 1..n 里挑出来的一部分
        new = cls.__new__(cls)
        new.n = len(vertices)
        new.vertex = {}
        for v in vertices:
            new.vertex[v] = None
        new.edges = []
        new.adj = {}
        for v in vertices:
            new.adj[v] = []
        new._edge_set = set()
        for e in edges:
            new.add_edge(*e)
        return new

    def add_edge(self, u, v, w=None):
        if u not in self.vertex or v not in self.vertex:
            return False
        if self.simple:
            if u == v:
                print("简单图不能加自环或重边：%s -> %s" % (u, v))
                return False
            if self.directed:
                key = (u, v)
            else:
                if u < v:
                    key = (u, v)
                else:
                    key = (v, u)
            if key in self._edge_set:
                print("简单图不能加自环或重边：%s -> %s" % (u, v))
                return False
        if not self.weighted:
            w = None
        elif w is None:
            w = 1
        eid = len(self.edges)
        self.edges.append((u, v, w))
        if self.simple:
            if self.directed:
                key = (u, v)
            else:
                if u < v:
                    key = (u, v)
                else:
                    key = (v, u)
            self._edge_set.add(key)
        self.adj[u].append(eid)
        if not self.directed and v != u:
            self.adj[v].append(eid)
        return True

    def _has_edge(self, u, v):
        for e in self.edges:
            if self.directed:
                if e[0] == u and e[1] == v:
                    return True
            else:
                if (e[0] == u and e[1] == v) or (e[0] == v and e[1] == u):
                    return True
        return False

    def list_edges(self):
        return list(self.edges)

    def vertices(self):
        return list(self.vertex.keys())

    def degree(self, v, mode="total"):
        if v not in self.vertex:
            print("顶点 %s 不在图里" % v)
            return None
        if mode not in ("total", "in", "out"):
            print("mode 只能是 total、in 或 out")
            return None
        if not self.directed:
            d = 0
            for eid in self.adj[v]:
                e = self.edges[eid]
                if e[0] == e[1]:
                    d += 2
                else:
                    d += 1
            return d
        in_d = 0
        out_d = 0
        for e in self.edges:
            if e[0] == v:
                out_d += 1
            if e[1] == v:
                in_d += 1
        if mode == "in":
            return in_d
        if mode == "out":
            return out_d
        return in_d + out_d

    def _nexts(self, v):
        # 从 v 沿每条边能走到哪，返回 (边编号, 下一个点)
        for eid in self.adj[v]:
            e = self.edges[eid]
            if self.directed:
                yield eid, e[1]
            else:
                yield eid, (e[1] if e[0] == v else e[0])

    # ---------------- 遍历 ----------------

    def dfs_path(self, a, b):
        if a not in self.vertex or b not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (a, b))
            return None
        if a == b:
            new = self._from_data([a], [])
            return new

        visited = set()
        visited.add(a)
        parent = {}
        parent[a] = None
        parent_edge = {}
        stack = [a]
        while len(stack) > 0:
            u = stack.pop()
            if u == b:
                break
            for eid, nxt in self._nexts(u):
                if nxt in visited:
                    continue
                visited.add(nxt)
                parent[nxt] = u
                parent_edge[nxt] = eid
                stack.append(nxt)

        if b not in visited:
            print("%s 到 %s 没有路" % (a, b))
            return None

        path_v = set()
        path_e = set()
        cur = b
        while cur is not None:
            path_v.add(cur)
            if cur in parent_edge:
                path_e.add(parent_edge[cur])
            cur = parent[cur]

        kept_v = []
        for v in self.vertex:
            if v in path_v:
                kept_v.append(v)
        kept_e = []
        for eid in path_e:
            e = self.edges[eid]
            kept_e.append(e)
        return self._from_data(kept_v, kept_e)

    def dfs_tree(self, root):
        # 从 root 出发的 DFS 树，返回只含树边的子图
        if root not in self.vertex:
            print("顶点 %s 不在图里" % root)
            return None
        seen = {root}
        edges = []
        stack = [(root, 0)]
        while len(stack) > 0:
            u, idx = stack[-1]
            if idx < len(self.adj[u]):
                eid = self.adj[u][idx]
                stack[-1] = (u, idx + 1)
                e = self.edges[eid]
                if self.directed:
                    if e[0] != u:
                        continue
                    v = e[1]
                else:
                    v = e[1] if e[0] == u else e[0]
                if v not in seen:
                    seen.add(v)
                    edges.append((e[0], e[1]))
                    stack.append((v, 0))
            else:
                stack.pop()
        return self._from_data(list(self.vertex), edges)

    def bfs_tree(self, root):
        # 从 root 出发的 BFS 树，返回只含树边的子图
        if root not in self.vertex:
            print("顶点 %s 不在图里" % root)
            return None
        seen = {root}
        edges = []
        q = deque([root])
        while len(q) > 0:
            u = q.popleft()
            for eid in self.adj[u]:
                e = self.edges[eid]
                if self.directed:
                    if e[0] != u:
                        continue
                    v = e[1]
                else:
                    v = e[1] if e[0] == u else e[0]
                if v not in seen:
                    seen.add(v)
                    edges.append((e[0], e[1]))
                    q.append(v)
        return self._from_data(list(self.vertex), edges)

    def shortest_distance(self, a, b):
        if a not in self.vertex or b not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (a, b))
            return None
        if self.weighted:
            return self._bellman_ford(a, b)
        return self._bfs(a, b)

    def bfs_distance(self, a, b):
        return self.shortest_distance(a, b)

    def _bfs(self, a, b):
        if a == b:
            return 0
        dist = {}
        dist[a] = 0
        q = deque()
        q.append(a)
        while len(q) > 0:
            u = q.popleft()
            for eid, nxt in self._nexts(u):
                if nxt in dist:
                    continue
                dist[nxt] = dist[u] + 1
                if nxt == b:
                    return dist[nxt]
                q.append(nxt)
        print("%s 到 %s 不可达" % (a, b))
        return None

    def _bellman_ford(self, a, b):
        n = len(self.vertex)
        relax = []
        for e in self.edges:
            if not isinstance(e[2], (int, float)):
                print("边的权 %s 不是数字，算不了最短路" % (e[2],))
                return None
            relax.append((e[0], e[1], e[2]))
            if not self.directed and e[0] != e[1]:
                relax.append((e[1], e[0], e[2]))

        dist = {}
        for v in self.vertex:
            dist[v] = float("inf")
        dist[a] = 0

        for _ in range(n - 1):
            changed = False
            for u, v, w in relax:
                if dist[u] == float("inf"):
                    continue
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            if not changed:
                break

        seeds = set()
        for u, v, w in relax:
            if dist[u] != float("inf") and dist[u] + w < dist[v]:
                seeds.add(u)
        if len(seeds) > 0:
            seen = set(seeds)
            stack = list(seeds)
            while len(stack) > 0:
                u = stack.pop()
                for eid, nxt in self._nexts(u):
                    if nxt not in seen:
                        seen.add(nxt)
                        stack.append(nxt)
            if b in seen:
                print("%s 到 %s 的最短路会经过负环，没有最短距离" % (a, b))
                return None

        if dist[b] == float("inf"):
            print("%s 到 %s 不可达" % (a, b))
            return None
        return dist[b]

    def dijkstra(self, source):
        # 单源最短路，要求非负权；无权图按权 1
        if source not in self.vertex:
            print("顶点 %s 不在图里" % source)
            return None
        for e in self.edges:
            if e[2] is not None and e[2] < 0:
                print("有负权边，Dijkstra 用不了")
                return None

        INF = float("inf")
        dist = {}
        for v in self.vertex:
            dist[v] = INF
        dist[source] = 0
        heap = [(0, source)]
        while len(heap) > 0:
            d, u = heapq.heappop(heap)
            if d != dist[u]:
                continue
            for eid, v in self._nexts(u):
                w = self.edges[eid][2]
                if w is None:
                    w = 1
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        for v in dist:
            if dist[v] == INF:
                dist[v] = None
        return dist

    def shortest_distances(self, source):
        # 单源到所有点：无权 BFS，有权 Bellman-Ford（支持负权）
        if source not in self.vertex:
            print("顶点 %s 不在图里" % source)
            return None

        if not self.weighted:
            dist = {}
            dist[source] = 0
            q = deque()
            q.append(source)
            while len(q) > 0:
                u = q.popleft()
                for eid, v in self._nexts(u):
                    if v not in dist:
                        dist[v] = dist[u] + 1
                        q.append(v)
            ans = {}
            for v in self.vertex:
                ans[v] = dist.get(v)
            return ans

        n = len(self.vertex)
        relax = []
        for e in self.edges:
            if not isinstance(e[2], (int, float)):
                print("边的权 %s 不是数字，算不了最短路" % (e[2],))
                return None
            relax.append((e[0], e[1], e[2]))
            if not self.directed and e[0] != e[1]:
                relax.append((e[1], e[0], e[2]))

        dist = {}
        for v in self.vertex:
            dist[v] = float("inf")
        dist[source] = 0
        for _ in range(n - 1):
            changed = False
            for u, v, w in relax:
                if dist[u] == float("inf"):
                    continue
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            if not changed:
                break

        for u, v, w in relax:
            if dist[u] != float("inf") and dist[u] + w < dist[v]:
                print("%s 能走到负环，距离没有定义" % source)
                return None

        ans = {}
        for v in self.vertex:
            if dist[v] == float("inf"):
                ans[v] = None
            else:
                ans[v] = dist[v]
        return ans

    def all_pairs_shortest_distances(self):
        # Floyd-Warshall，返回 {u: {v: 距离}}
        names = list(self.vertex)
        n = len(names)
        idx = {}
        for i, v in enumerate(names):
            idx[v] = i

        INF = float("inf")
        d = []
        for i in range(n):
            row = []
            for j in range(n):
                row.append(INF)
            row[i] = 0
            d.append(row)

        for e in self.edges:
            u = idx[e[0]]
            v = idx[e[1]]
            if e[2] is None:
                w = 1
            else:
                w = e[2]
            if not isinstance(w, (int, float)):
                print("边的权 %s 不是数字，算不了最短路" % (w,))
                return None
            if w < d[u][v]:
                d[u][v] = w
            if not self.directed and w < d[v][u]:
                d[v][u] = w

        for k in range(n):
            for i in range(n):
                if d[i][k] == INF:
                    continue
                dik = d[i][k]
                row_i = d[i]
                row_k = d[k]
                for j in range(n):
                    if row_k[j] != INF and dik + row_k[j] < row_i[j]:
                        row_i[j] = dik + row_k[j]

        for i in range(n):
            if d[i][i] < 0:
                print("图里有负环，没有全源最短路")
                return None

        ans = {}
        for i, u in enumerate(names):
            row = {}
            for j, v in enumerate(names):
                if d[i][j] == INF:
                    row[v] = None
                else:
                    row[v] = d[i][j]
            ans[u] = row
        return ans

    def max_flow(self, source, sink):
        # Ford-Fulkerson：DFS 找增广路，容量取边权，无权按 1
        if source not in self.vertex or sink not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (source, sink))
            return None
        if source == sink:
            print("源和汇不能是同一个点")
            return None

        names = list(self.vertex)
        n = len(names)
        idx = {}
        for i, v in enumerate(names):
            idx[v] = i

        g = []
        for i in range(n):
            g.append([])
        to = []
        cap = []

        for e in self.edges:
            if e[0] == e[1]:
                continue
            if e[2] is None:
                w = 1
            else:
                w = e[2]
            if not isinstance(w, (int, float)):
                print("边的容量不是数字")
                return None
            if w < 0:
                print("边的容量不能是负数")
                return None
            a = idx[e[0]]
            b = idx[e[1]]
            g[a].append(len(to))
            to.append(b)
            cap.append(w)
            g[b].append(len(to))
            to.append(a)
            cap.append(0)
            if not self.directed:
                g[b].append(len(to))
                to.append(a)
                cap.append(w)
                g[a].append(len(to))
                to.append(b)
                cap.append(0)

        s = idx[source]
        t = idx[sink]
        flow = 0

        while True:
            parent = [-1] * n
            parent[s] = -2
            stack = [(s, 0)]
            found = False
            while len(stack) > 0:
                u, i = stack[-1]
                if u == t:
                    found = True
                    break
                if i < len(g[u]):
                    eid = g[u][i]
                    stack[-1] = (u, i + 1)
                    v = to[eid]
                    if cap[eid] > 0 and parent[v] == -1:
                        parent[v] = eid
                        stack.append((v, 0))
                else:
                    stack.pop()
            if not found:
                break

            add = None
            v = t
            while v != s:
                eid = parent[v]
                if add is None or cap[eid] < add:
                    add = cap[eid]
                v = to[eid ^ 1]
            v = t
            while v != s:
                eid = parent[v]
                cap[eid] -= add
                cap[eid ^ 1] += add
                v = to[eid ^ 1]
            flow += add

        return flow

    # ---------------- 有向图用不到的算法 ----------------

    def weak_components(self):
        # 忽略方向后的连通分支
        adj = {}
        for v in self.vertex:
            adj[v] = []
        for e in self.edges:
            if e[0] == e[1]:
                continue
            adj[e[0]].append(e[1])
            adj[e[1]].append(e[0])
        seen = set()
        res = []
        for s in self.vertex:
            if s in seen:
                continue
            comp = []
            stack = [s]
            seen.add(s)
            while len(stack) > 0:
                u = stack.pop()
                comp.append(u)
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v)
                        stack.append(v)
            comp.sort()
            res.append(comp)
        return res

    def is_weakly_connected(self):
        return len(self.weak_components()) <= 1

    def is_strongly_connected(self):
        if not self.directed:
            print("无向图请用 is_connected")
            return None
        return len(self.strongly_connected_components()) <= 1

    def condensation(self):
        # 有向图缩点，返回 (每个分量的顶点列表, DAG)
        # DAG 顶点编号 1..k，第 i 个对应分量 i-1
        if not self.directed:
            print("缩点只对有向图")
            return None
        comps = self.strongly_connected_components()
        scc_id = {}
        for i in range(len(comps)):
            for v in comps[i]:
                scc_id[v] = i
        edges = []
        seen = set()
        for e in self.edges:
            a = scc_id[e[0]]
            b = scc_id[e[1]]
            if a == b:
                continue
            if (a, b) in seen:
                continue
            seen.add((a, b))
            edges.append((a + 1, b + 1, e[2]))
        k = len(comps)
        dag = self._from_data(list(range(1, k + 1)), edges)
        return ([list(c) for c in comps], dag)

    def edmonds_karp(self, source, sink):
        # BFS 增广最大流
        if source not in self.vertex or sink not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (source, sink))
            return None
        if source == sink:
            print("源和汇不能是同一个点")
            return None
        names = list(self.vertex)
        idx = {}
        for i in range(len(names)):
            idx[names[i]] = i
        n = len(names)
        to = []
        cap = []
        g = []
        for i in range(n):
            g.append([])
        for e in self.edges:
            if e[0] == e[1]:
                continue
            w = 1 if e[2] is None else e[2]
            if w < 0:
                print("边的容量不能是负数")
                return None
            a = idx[e[0]]
            b = idx[e[1]]
            g[a].append(len(to))
            to.append(b)
            cap.append(w)
            g[b].append(len(to))
            to.append(a)
            cap.append(0)
            if not self.directed:
                g[b].append(len(to))
                to.append(a)
                cap.append(w)
                g[a].append(len(to))
                to.append(b)
                cap.append(0)
        s = idx[source]
        t = idx[sink]
        flow = 0
        while True:
            parent = [-1] * n
            parent[s] = -2
            q = deque([s])
            found = False
            while len(q) > 0:
                u = q.popleft()
                if u == t:
                    found = True
                    break
                for eid in g[u]:
                    v = to[eid]
                    if cap[eid] > 0 and parent[v] == -1:
                        parent[v] = eid
                        q.append(v)
            if not found:
                break
            add = None
            v = t
            while v != s:
                eid = parent[v]
                if add is None or cap[eid] < add:
                    add = cap[eid]
                v = to[eid ^ 1]
            v = t
            while v != s:
                eid = parent[v]
                cap[eid] -= add
                cap[eid ^ 1] += add
                v = to[eid ^ 1]
            flow += add
        return flow

    def min_cut(self, source, sink):
        # 返回 (最大流值, 割边列表)
        if source not in self.vertex or sink not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (source, sink))
            return None
        if source == sink:
            print("源和汇不能是同一个点")
            return None
        names = list(self.vertex)
        idx = {}
        for i in range(len(names)):
            idx[names[i]] = i
        n = len(names)
        to = []
        cap = []
        g = []
        for i in range(n):
            g.append([])
        for e in self.edges:
            if e[0] == e[1]:
                continue
            w = 1 if e[2] is None else e[2]
            if w < 0:
                print("边的容量不能是负数")
                return None
            a = idx[e[0]]
            b = idx[e[1]]
            g[a].append(len(to))
            to.append(b)
            cap.append(w)
            g[b].append(len(to))
            to.append(a)
            cap.append(0)
            if not self.directed:
                g[b].append(len(to))
                to.append(a)
                cap.append(w)
                g[a].append(len(to))
                to.append(b)
                cap.append(0)
        s = idx[source]
        t = idx[sink]
        flow = 0
        while True:
            parent = [-1] * n
            parent[s] = -2
            q = deque([s])
            found = False
            while len(q) > 0:
                u = q.popleft()
                if u == t:
                    found = True
                    break
                for eid in g[u]:
                    v = to[eid]
                    if cap[eid] > 0 and parent[v] == -1:
                        parent[v] = eid
                        q.append(v)
            if not found:
                break
            add = None
            v = t
            while v != s:
                eid = parent[v]
                if add is None or cap[eid] < add:
                    add = cap[eid]
                v = to[eid ^ 1]
            v = t
            while v != s:
                eid = parent[v]
                cap[eid] -= add
                cap[eid ^ 1] += add
                v = to[eid ^ 1]
            flow += add
        # 残量图从 s 可达的集合
        S = set()
        S.add(s)
        q = deque([s])
        while len(q) > 0:
            u = q.popleft()
            for eid in g[u]:
                v = to[eid]
                if cap[eid] > 0 and v not in S:
                    S.add(v)
                    q.append(v)
        cut = []
        for e in self.edges:
            if e[0] == e[1]:
                continue
            a = idx[e[0]]
            b = idx[e[1]]
            if a in S and b not in S:
                cut.append((e[0], e[1]))
            elif not self.directed and b in S and a not in S:
                cut.append((e[0], e[1]))
        return (flow, cut)

    def multi_source_sink(self, sources, sinks):
        # 多源多汇最大流：超级源连所有源，超级汇连所有汇
        for v in list(sources) + list(sinks):
            if v not in self.vertex:
                print("顶点 %s 不在图里" % v)
                return None
        names = list(self.vertex)
        idx = {}
        for i in range(len(names)):
            idx[names[i]] = i
        n = len(names)
        S = n
        T = n + 1
        to = []
        cap = []
        g = []
        for i in range(n + 2):
            g.append([])
        total = 1
        for e in self.edges:
            if e[0] == e[1]:
                continue
            w = 1 if e[2] is None else e[2]
            if w < 0:
                print("边的容量不能是负数")
                return None
            total += w
            a = idx[e[0]]
            b = idx[e[1]]
            g[a].append(len(to))
            to.append(b)
            cap.append(w)
            g[b].append(len(to))
            to.append(a)
            cap.append(0)
            if not self.directed:
                g[b].append(len(to))
                to.append(a)
                cap.append(w)
                g[a].append(len(to))
                to.append(b)
                cap.append(0)
        INF = total + 1
        for s in sources:
            a = idx[s]
            g[S].append(len(to))
            to.append(a)
            cap.append(INF)
            g[a].append(len(to))
            to.append(S)
            cap.append(0)
        for t in sinks:
            b = idx[t]
            g[b].append(len(to))
            to.append(T)
            cap.append(INF)
            g[T].append(len(to))
            to.append(b)
            cap.append(0)
        flow = 0
        while True:
            parent = [-1] * (n + 2)
            parent[S] = -2
            q = deque([S])
            found = False
            while len(q) > 0:
                u = q.popleft()
                if u == T:
                    found = True
                    break
                for eid in g[u]:
                    v = to[eid]
                    if cap[eid] > 0 and parent[v] == -1:
                        parent[v] = eid
                        q.append(v)
            if not found:
                break
            add = None
            v = T
            while v != S:
                eid = parent[v]
                if add is None or cap[eid] < add:
                    add = cap[eid]
                v = to[eid ^ 1]
            v = T
            while v != S:
                eid = parent[v]
                cap[eid] -= add
                cap[eid ^ 1] += add
                v = to[eid ^ 1]
            flow += add
        return flow

    def components(self):
        print("有向图没有连通分支这个说法")
        return None

    def cut_vertices(self):
        print("有向图没有割点这个说法")
        return None

    def blocks(self):
        print("有向图没有块这个说法")
        return None

    def is_bipartite(self):
        print("有向图没有二分图这个说法")
        return None

    def is_eulerian(self):
        print("有向图没有欧拉图这个说法")
        return None

    def euler_trail(self):
        print("有向图没有欧拉迹这个说法")
        return None

    def maximum_matching(self):
        print("有向图没有匹配这个说法")
        return None

    def bipartite_matching(self):
        print("有向图没有匹配这个说法")
        return None

    def maximum_matching_edges(self):
        print("有向图没有匹配这个说法")
        return None

    def maximal_matching(self):
        print("有向图没有匹配这个说法")
        return None

    def minimum_edge_cover(self):
        print("有向图没有边覆盖这个说法")
        return None

    def edge_coloring(self):
        print("有向图没有边染色这个说法")
        return None

    def is_planar(self):
        print("有向图没有平面图这个说法")
        return None

    def planar_embedding(self):
        print("有向图没有平面嵌入这个说法")
        return None

    def five_color(self):
        print("有向图没有点染色这个说法")
        return None

    def edge_connectivity(self):
        print("有向图没有边连通度这个说法")
        return None

    def vertex_connectivity(self):
        print("有向图没有点连通度这个说法")
        return None

    def edge_disjoint_paths(self, s, t):
        print("有向图没有边不相交路径这个说法")
        return None

    def vertex_disjoint_paths(self, s, t):
        print("有向图没有点不相交路径这个说法")
        return None

    def minimum_weight_perfect_matching(self):
        print("有向图没有完美匹配这个说法")
        return None

    def postman(self):
        print("有向图没有邮递员这个说法")
        return None

    def fleury(self):
        print("有向图没有欧拉迹这个说法")
        return None

    def hamiltonian_path(self):
        print("有向图没有哈密顿路这个说法")
        return None

    def hamiltonian_cycle(self):
        print("有向图没有哈密顿圈这个说法")
        return None

    def hungarian(self):
        print("有向图没有匹配这个说法")
        return None

    def perfect_matching(self):
        print("有向图没有完美匹配这个说法")
        return None

    def flow_matching(self):
        print("有向图没有匹配这个说法")
        return None

    def independent_set_approx(self):
        print("有向图没有点独立集这个说法")
        return None

    def vertex_cover_approx(self):
        print("有向图没有点覆盖这个说法")
        return None

    def dominating_set_approx(self):
        print("有向图没有点支配集这个说法")
        return None

    def clique_approx(self):
        print("有向图没有团这个说法")
        return None

    def edge_dominating_set_approx(self):
        print("有向图没有边支配集这个说法")
        return None

    def greedy_vertex_coloring(self):
        print("有向图没有点染色这个说法")
        return None

    def bridges(self):
        print("有向图没有割边这个说法")
        return None

    def is_tree(self):
        print("有向图没有树这个说法")
        return None

    def is_forest(self):
        print("有向图没有森林这个说法")
        return None

    def distance_matrix(self):
        print("有向图没有这个距离矩阵")
        return None

    def eccentricity(self, v):
        print("有向图没有偏心度这个说法")
        return None

    def radius(self):
        print("有向图没有半径这个说法")
        return None

    def diameter(self):
        print("有向图没有直径这个说法")
        return None

    def center(self):
        print("有向图没有中心这个说法")
        return None

    def prim(self):
        print("有向图没有最小生成树这个说法")
        return None

    def kruskal(self):
        print("有向图没有最小生成树这个说法")
        return None

    def strong_orientation(self):
        print("有向图没有强连通定向这个说法")
        return None

    def strongly_connected_components(self):
        print("无向图没有强连通分量这个说法")
        return None


class UndirectedUnweightedSimpleGraph(_GraphBase):
    directed = False
    weighted = False
    simple = True

    def components(self):
        # 返回每个连通分支的全部顶点，每个分支按编号排好
        seen = set()
        result = []
        for v in self.vertex:
            if v in seen:
                continue
            stack = [v]
            seen.add(v)
            comp = []
            while len(stack) > 0:
                u = stack.pop()
                comp.append(u)
                for eid, nxt in self._nexts(u):
                    if nxt not in seen:
                        seen.add(nxt)
                        stack.append(nxt)
            comp.sort()
            result.append(comp)
        return result

    def cut_vertices(self):
        # 霍普克罗夫特-塔扬求割点，显式栈迭代
        dfn = {}
        low = {}
        timer = [0]
        cuts = set()
        child = {}

        for start in self.vertex:
            if start in dfn:
                continue
            dfn[start] = timer[0]
            low[start] = timer[0]
            timer[0] += 1
            child[start] = 0
            stack = [(start, -1, 0)]
            while len(stack) > 0:
                u, parent_eid, idx = stack[-1]
                if idx < len(self.adj[u]):
                    eid = self.adj[u][idx]
                    stack[-1] = (u, parent_eid, idx + 1)
                    if eid == parent_eid:
                        continue
                    e = self.edges[eid]
                    if e[0] == u:
                        v = e[1]
                    else:
                        v = e[0]
                    if v not in dfn:
                        child[u] += 1
                        dfn[v] = timer[0]
                        low[v] = timer[0]
                        timer[0] += 1
                        child[v] = 0
                        stack.append((v, eid, 0))
                    else:
                        if dfn[v] < low[u]:
                            low[u] = dfn[v]
                else:
                    stack.pop()
                    if len(stack) > 0:
                        pu, ppe, pidx = stack[-1]
                        if low[u] < low[pu]:
                            low[pu] = low[u]
                        if ppe == -1:
                            if child[pu] > 1:
                                cuts.add(pu)
                        elif low[u] >= dfn[pu]:
                            cuts.add(pu)

        ans = list(cuts)
        ans.sort()
        return ans

    def blocks(self):
        # DFSBlk 迭代版：边栈 + dfn/low，避免深图递归
        dfn = {}
        low = {}
        child = {}
        timer = [0]
        estack = []
        result = []

        def make_block(eids):
            keep = set()
            for eid in eids:
                e = self.edges[eid]
                keep.add(e[0])
                keep.add(e[1])
            kept_v = sorted(keep)
            kept_e = []
            for eid in eids:
                kept_e.append(self.edges[eid])
            result.append(self._from_data(kept_v, kept_e))

        def pop_block(stop_eid):
            eids = []
            while True:
                eid = estack.pop()
                eids.append(eid)
                if eid == stop_eid:
                    break
            make_block(eids)

        for start in self.vertex:
            if start in dfn:
                continue
            timer[0] += 1
            dfn[start] = timer[0]
            low[start] = timer[0]
            child[start] = 0
            stack = [(start, -1, 0)]
            while len(stack) > 0:
                u, parent_eid, idx = stack[-1]
                if idx < len(self.adj[u]):
                    eid = self.adj[u][idx]
                    stack[-1] = (u, parent_eid, idx + 1)
                    if eid == parent_eid:
                        continue
                    e = self.edges[eid]
                    if e[0] == u:
                        v = e[1]
                    else:
                        v = e[0]
                    if v not in dfn:
                        estack.append(eid)
                        child[u] += 1
                        timer[0] += 1
                        dfn[v] = timer[0]
                        low[v] = timer[0]
                        child[v] = 0
                        stack.append((v, eid, 0))
                    elif dfn[v] < dfn[u]:
                        estack.append(eid)
                        low[u] = min(low[u], dfn[v])
                else:
                    stack.pop()
                    if len(stack) == 0:
                        continue
                    pu, ppe, pidx = stack[-1]
                    low[pu] = min(low[pu], low[u])
                    if ppe == -1:
                        if child[pu] > 1:
                            pop_block(parent_eid)
                    elif low[u] >= dfn[pu]:
                        pop_block(parent_eid)
            if len(estack) > 0:
                eids = list(estack)
                estack.clear()
                make_block(eids)
        return result

    def _bipartite_color(self):
        color = {}
        for start in self.vertex:
            if start in color:
                continue
            color[start] = 0
            q = deque()
            q.append(start)
            while len(q) > 0:
                u = q.popleft()
                for eid, v in self._nexts(u):
                    if v not in color:
                        color[v] = 1 - color[u]
                        q.append(v)
                    elif color[v] == color[u]:
                        return None
        return color

    def is_bipartite(self):
        return self._bipartite_color() is not None

    def _euler_connected(self):
        active = [v for v in self.vertex if len(self.adj[v]) > 0]
        if len(active) == 0:
            return True
        seen = set()
        stack = [active[0]]
        seen.add(active[0])
        while len(stack) > 0:
            u = stack.pop()
            for eid, v in self._nexts(u):
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        for v in active:
            if v not in seen:
                return False
        return True

    def is_eulerian(self):
        if not self._euler_connected():
            return False
        for v in self.vertex:
            if self.degree(v) % 2 == 1:
                return False
        return True

    def euler_trail(self):
        odd = []
        for v in self.vertex:
            if self.degree(v) % 2 == 1:
                odd.append(v)
        if len(odd) != 0 and len(odd) != 2:
            print("奇度顶点有 %d 个，没有欧拉迹" % len(odd))
            return None
        if not self._euler_connected():
            print("图不连通，没有欧拉迹")
            return None

        active = [v for v in self.vertex if len(self.adj[v]) > 0]
        if len(active) == 0:
            return []
        if len(odd) == 2:
            start = min(odd)
        else:
            start = min(active)

        used = set()
        ptr = {}
        for v in self.vertex:
            ptr[v] = 0
        path = []
        stack = [start]
        while len(stack) > 0:
            u = stack[-1]
            while ptr[u] < len(self.adj[u]) and self.adj[u][ptr[u]] in used:
                ptr[u] += 1
            if ptr[u] < len(self.adj[u]):
                eid = self.adj[u][ptr[u]]
                e = self.edges[eid]
                used.add(eid)
                if e[0] == u:
                    nxt = e[1]
                else:
                    nxt = e[0]
                stack.append(nxt)
            else:
                path.append(stack.pop())
        path.reverse()
        return path

    def maximum_matching(self):
        color = self._bipartite_color()
        if color is not None:
            return self._hopcroft_karp(color)
        return self._blossom()

    def bipartite_matching(self):
        # 二分图专用，直接跑 Hopcroft-Karp；不是二分图就提示
        color = self._bipartite_color()
        if color is None:
            print("不是二分图，bipartite_matching 用不了")
            return None
        return self._hopcroft_karp(color)

    def _hopcroft_karp(self, color):
        return len(self._hopcroft_karp_pairs(color))

    def _hopcroft_karp_pairs(self, color):
        left = [v for v in self.vertex if color[v] == 0]
        adj = {}
        for v in left:
            adj[v] = []
        for e in self.edges:
            if color[e[0]] == 0:
                adj[e[0]].append(e[1])
            else:
                adj[e[1]].append(e[0])
        for v in adj:
            adj[v] = list(set(adj[v]))

        pair_l = {}
        pair_r = {}
        dist = {}
        INF = float("inf")

        def bfs():
            q = deque()
            found = False
            for u in left:
                if u not in pair_l:
                    dist[u] = 0
                    q.append(u)
                else:
                    dist[u] = INF
            while len(q) > 0:
                u = q.popleft()
                for v in adj[u]:
                    if v in pair_r:
                        nxt = pair_r[v]
                        if dist[nxt] == INF:
                            dist[nxt] = dist[u] + 1
                            q.append(nxt)
                    else:
                        found = True
            return found

        def dfs(u):
            for v in adj[u]:
                if v in pair_r:
                    nxt = pair_r[v]
                    if dist[nxt] == dist[u] + 1 and dfs(nxt):
                        pair_l[u] = v
                        pair_r[v] = u
                        return True
                else:
                    pair_l[u] = v
                    pair_r[v] = u
                    return True
            dist[u] = INF
            return False

        while bfs():
            for u in left:
                if u not in pair_l:
                    dfs(u)
        return pair_l

    def _blossom(self):
        match, names = self._blossom_match()
        ans = 0
        for x in match:
            if x != -1:
                ans += 1
        return ans // 2

    def _blossom_match(self):
        names = list(self.vertex)
        n = len(names)
        idx = {}
        for i, v in enumerate(names):
            idx[v] = i
        g = []
        for i in range(n):
            g.append([])
        for e in self.edges:
            if e[0] == e[1]:
                continue
            a = idx[e[0]]
            b = idx[e[1]]
            if b not in g[a]:
                g[a].append(b)
            if a not in g[b]:
                g[b].append(a)

        # 先按连通分量分组，匹配不会跨分量
        seen = [False] * n
        comps = []
        for s in range(n):
            if seen[s]:
                continue
            comp = []
            stack = [s]
            seen[s] = True
            while len(stack) > 0:
                u = stack.pop()
                comp.append(u)
                for v in g[u]:
                    if not seen[v]:
                        seen[v] = True
                        stack.append(v)
            comps.append(comp)

        match = [-1] * n
        p = [-1] * n
        base = list(range(n))
        used = [False] * n
        blossom = [False] * n

        def lca(a, b):
            used_path = set()
            while True:
                a = base[a]
                used_path.add(a)
                if match[a] == -1:
                    break
                a = p[match[a]]
            while True:
                b = base[b]
                if b in used_path:
                    return b
                b = p[match[b]]

        def mark_path(v, b, children):
            while base[v] != b:
                blossom[base[v]] = True
                blossom[base[match[v]]] = True
                p[v] = children
                children = match[v]
                v = p[match[v]]

        def find_path(root, comp):
            for i in comp:
                used[i] = False
                p[i] = -1
                base[i] = i
            q = deque()
            q.append(root)
            used[root] = True
            while len(q) > 0:
                v = q.popleft()
                for to in g[v]:
                    if base[v] == base[to] or match[v] == to:
                        continue
                    if to == root or (match[to] != -1 and p[match[to]] != -1):
                        curbase = lca(v, to)
                        for i in comp:
                            blossom[i] = False
                        mark_path(v, curbase, to)
                        mark_path(to, curbase, v)
                        for i in comp:
                            if blossom[base[i]]:
                                base[i] = curbase
                                if not used[i]:
                                    used[i] = True
                                    q.append(i)
                    elif p[to] == -1:
                        p[to] = v
                        if match[to] == -1:
                            return to
                        to = match[to]
                        used[to] = True
                        q.append(to)
            return -1

        for comp in comps:
            for i in comp:
                if match[i] == -1:
                    v = find_path(i, comp)
                    while v != -1:
                        pv = p[v]
                        ppv = match[pv]
                        match[v] = pv
                        match[pv] = v
                        v = ppv
        return match, names
    def _edge_id_between(self, u, v):
        for eid in self.adj[u]:
            e = self.edges[eid]
            if e[0] == u and e[1] == v:
                return eid
            if not self.directed and e[0] == v and e[1] == u:
                return eid
        return -1

    def _maximum_matching_edge_ids(self):
        color = self._bipartite_color()
        ids = []
        if color is not None:
            pair_l = self._hopcroft_karp_pairs(color)
            for u, v in pair_l.items():
                ids.append(self._edge_id_between(u, v))
        else:
            match, names = self._blossom_match()
            for i in range(len(match)):
                if match[i] != -1 and i < match[i]:
                    ids.append(self._edge_id_between(names[i], names[match[i]]))
        return ids

    def maximum_matching_edges(self):
        # 返回最大匹配的边列表 [(u, v), ...]
        ids = self._maximum_matching_edge_ids()
        return [(self.edges[eid][0], self.edges[eid][1]) for eid in ids]

    def maximal_matching(self):
        # 贪心极大匹配：按边顺序，两端都没饱和就选
        saturated = set()
        chosen = []
        for e in self.edges:
            if e[0] == e[1]:
                continue
            if e[0] in saturated or e[1] in saturated:
                continue
            chosen.append(e)
            saturated.add(e[0])
            saturated.add(e[1])
        keep = set()
        for e in chosen:
            keep.add(e[0])
            keep.add(e[1])
        return self._from_data(sorted(keep), chosen)

    def minimum_edge_cover(self):
        # 最小边覆盖：最大匹配 + 给每个未饱和点补一条边
        for v in self.vertex:
            if len(self.adj[v]) == 0:
                print("图里有孤立点 %s，没有边覆盖" % v)
                return None

        ids = self._maximum_matching_edge_ids()
        used = set(ids)
        matched = set()
        for eid in ids:
            e = self.edges[eid]
            matched.add(e[0])
            matched.add(e[1])
        for v in self.vertex:
            if v in matched:
                continue
            eid = self.adj[v][0]
            used.add(eid)

        edges = []
        keep = set()
        for eid in sorted(used):
            e = self.edges[eid]
            edges.append(e)
            keep.add(e[0])
            keep.add(e[1])
        return self._from_data(sorted(keep), edges)

    def edge_coloring(self):
        # 二分图用 DCEC（Δ 色），一般图用 Misra-Gries（Δ+1 色）
        if self.directed:
            print("有向图没有边染色这个说法")
            return None
        if self._bipartite_color() is not None:
            return self._dcec_edge_coloring()
        return self._misra_gries_edge_coloring()

    def _dcec_edge_coloring(self):
        color = self._bipartite_color()

        edges = []
        for i, e in enumerate(self.edges):
            if e[0] != e[1]:
                edges.append((e[0], e[1], i))
        if len(edges) == 0:
            return []

        colors = [0] * len(self.edges)
        counter = [0]

        def deg_map(es):
            d = {}
            for u, v, _ in es:
                d[u] = d.get(u, 0) + 1
                d[v] = d.get(v, 0) + 1
            return d

        def euler_partition(es):
            # 把边拆成若干极长迹
            adj = {}
            for e in es:
                adj.setdefault(e[0], []).append(e)
                adj.setdefault(e[1], []).append(e)
            used = set()
            parts = []
            while len(used) < len(es):
                d = {}
                for e in es:
                    if e[2] in used:
                        continue
                    d[e[0]] = d.get(e[0], 0) + 1
                    d[e[1]] = d.get(e[1], 0) + 1
                start = None
                for v in d:
                    if d[v] % 2 == 1:
                        start = v
                        break
                if start is None:
                    for e in es:
                        if e[2] not in used:
                            start = e[0]
                            break
                trail = []
                u = start
                while True:
                    nxt = None
                    for e in adj.get(u, []):
                        if e[2] not in used:
                            nxt = e
                            break
                    if nxt is None:
                        break
                    used.add(nxt[2])
                    trail.append(nxt)
                    u = nxt[1] if nxt[0] == u else nxt[0]
                parts.append(trail)
            return parts

        def bipartite_max_matching(es, allowed):
            # Kuhn，返回匹配边的编号集合
            left_adj = {}
            for e in es:
                if e[0] not in allowed or e[1] not in allowed:
                    continue
                if color[e[0]] == 0:
                    l, r = e[0], e[1]
                else:
                    l, r = e[1], e[0]
                left_adj.setdefault(l, []).append((r, e))

            match_r = {}
            match_edge = {}

            def dfs(u, seen):
                for r, e in left_adj.get(u, []):
                    if r in seen:
                        continue
                    seen.add(r)
                    if r not in match_r or dfs(match_r[r], seen):
                        match_r[r] = u
                        match_edge[r] = e
                        return True
                return False

            for u in left_adj:
                dfs(u, set())
            return set(e[2] for e in match_edge.values())

        def md_matching(es, delta):
            # 算法 9.2
            d = deg_map(es)
            xs = set()
            ys = set()
            for u, v, _ in es:
                if color[u] == 0:
                    xs.add(u)
                else:
                    ys.add(u)
                if color[v] == 0:
                    xs.add(v)
                else:
                    ys.add(v)

            x_low = set()
            for v in xs:
                if d.get(v, 0) < delta:
                    x_low.add(v)
            y_low = set()
            for v in ys:
                if d.get(v, 0) < delta:
                    y_low.add(v)

            m1 = set()
            if len(x_low) != len(xs):
                allowed = set(xs) | set(ys)
                for v in x_low:
                    allowed.discard(v)
                m1 = bipartite_max_matching(es, allowed)
            m2 = set()
            if len(y_low) != len(ys):
                allowed = set(xs) | set(ys)
                for v in y_low:
                    allowed.discard(v)
                m2 = bipartite_max_matching(es, allowed)

            m = m1 & m2
            diff = m1 ^ m2

            diff_edges = []
            for e in es:
                if e[2] in diff:
                    diff_edges.append(e)
            adj = {}
            for e in diff_edges:
                adj.setdefault(e[0], []).append(e)
                adj.setdefault(e[1], []).append(e)

            seen = set()
            for e0 in diff_edges:
                if e0[2] in seen:
                    continue
                comp = []
                stack = [e0]
                seen.add(e0[2])
                verts = set()
                while len(stack) > 0:
                    e = stack.pop()
                    comp.append(e)
                    verts.add(e[0])
                    verts.add(e[1])
                    for x in adj.get(e[0], []):
                        if x[2] not in seen:
                            seen.add(x[2])
                            stack.append(x)
                    for x in adj.get(e[1], []):
                        if x[2] not in seen:
                            seen.add(x[2])
                            stack.append(x)

                start = None
                for v in verts:
                    if d.get(v, 0) == delta:
                        start = v
                        break
                if start is None:
                    start = comp[0][0]

                used = set()
                u = start
                idx = 0
                while True:
                    nxt = None
                    for e in adj.get(u, []):
                        if e[2] not in used:
                            nxt = e
                            break
                    if nxt is None:
                        break
                    used.add(nxt[2])
                    if idx % 2 == 0:
                        m.add(nxt[2])
                    idx += 1
                    u = nxt[1] if nxt[0] == u else nxt[0]
            return m

        def dcec(es):
            if len(es) == 0:
                return
            d = deg_map(es)
            delta = max(d.values())
            if delta == 1:
                counter[0] += 1
                c = counter[0]
                for e in es:
                    colors[e[2]] = c
                return

            work = list(es)
            if delta % 2 == 1:
                m = md_matching(work, delta)
                counter[0] += 1
                c = counter[0]
                for e in work:
                    if e[2] in m:
                        colors[e[2]] = c
                work = []
                for e in es:
                    if e[2] not in m:
                        work.append(e)

            parts = euler_partition(work)
            e1 = []
            e2 = []
            for trail in parts:
                for idx, e in enumerate(trail):
                    if idx % 2 == 0:
                        e1.append(e)
                    else:
                        e2.append(e)
            dcec(e1)
            dcec(e2)

        dcec(edges)
        return colors

    def _misra_gries_edge_coloring(self):
        # 一般图 Δ+1 边染色（Misra-Gries），返回按边顺序的颜色列表
        m = len(self.edges)
        ec = [0] * m

        delta = 0
        for v in self.vertex:
            d = 0
            for eid in self.adj[v]:
                e = self.edges[eid]
                if e[0] != e[1]:
                    d += 1
            if d > delta:
                delta = d
        max_color = delta + 1

        def other(e, v):
            if e[0] == v:
                return e[1]
            return e[0]

        def missing(v):
            used = set()
            for eid in self.adj[v]:
                if ec[eid] != 0:
                    used.add(ec[eid])
            for c in range(1, max_color + 1):
                if c not in used:
                    return c
            return 0

        while True:
            start_eid = -1
            for eid in range(m):
                e = self.edges[eid]
                if e[0] != e[1] and ec[eid] == 0:
                    start_eid = eid
                    break
            if start_eid == -1:
                break

            e0 = self.edges[start_eid]
            u = e0[0]
            v0 = e0[1]

            # 构造极大 u 扇
            fan_v = [v0]
            fan_e = [start_eid]
            fan_set = set()
            fan_set.add(v0)
            while True:
                last = fan_v[-1]
                last_colors = set()
                for eid in self.adj[last]:
                    if ec[eid] != 0:
                        last_colors.add(ec[eid])

                nxt_v = None
                nxt_eid = -1
                for eid in self.adj[u]:
                    e = self.edges[eid]
                    if e[0] == e[1]:
                        continue
                    if ec[eid] == 0:
                        continue
                    w = other(e, u)
                    if w in fan_set:
                        continue
                    if ec[eid] in last_colors:
                        continue
                    nxt_v = w
                    nxt_eid = eid
                    break
                if nxt_v is None:
                    break
                fan_v.append(nxt_v)
                fan_e.append(nxt_eid)
                fan_set.add(nxt_v)

            l = len(fan_v) - 1
            v_l = fan_v[l]
            c_l = missing(v_l)
            c_u = missing(u)

            k = -1
            for i in range(l):
                if ec[fan_e[i]] == c_l:
                    k = i
                    break

            if k != -1:
                # 翻转 c_l / c_u 交替路
                path = []
                seen = set()
                seen.add(u)
                cur = u
                cur_color = c_l
                while True:
                    eid = -1
                    for x in self.adj[cur]:
                        if ec[x] == cur_color:
                            eid = x
                            break
                    if eid == -1:
                        break
                    e = self.edges[eid]
                    w = other(e, cur)
                    if w in seen:
                        break
                    path.append(eid)
                    seen.add(w)
                    cur = w
                    cur_color = c_u if cur_color == c_l else c_l

                for eid in path:
                    if ec[eid] == c_l:
                        ec[eid] = c_u
                    else:
                        ec[eid] = c_l

                if fan_v[k - 1] in seen:
                    w_index = l
                else:
                    w_index = k - 1
            else:
                w_index = l

            # 旋转扇，再给 v_w 的边染 c_l
            for i in range(1, w_index + 1):
                ec[fan_e[i - 1]] = ec[fan_e[i]]
            ec[fan_e[w_index]] = c_l

        return ec

    def bridges(self):
        # 无向图割边，返回 [(u, v), ...]
        if self.directed:
            print("有向图没有割边这个说法")
            return None
        dfn = {}
        low = {}
        timer = [0]
        res = []
        for start in self.vertex:
            if start in dfn:
                continue
            dfn[start] = timer[0]
            low[start] = timer[0]
            timer[0] += 1
            stack = [(start, -1, 0)]
            while len(stack) > 0:
                u, pe, idx = stack[-1]
                if idx < len(self.adj[u]):
                    eid = self.adj[u][idx]
                    stack[-1] = (u, pe, idx + 1)
                    if eid == pe:
                        continue
                    e = self.edges[eid]
                    v = e[1] if e[0] == u else e[0]
                    if v not in dfn:
                        dfn[v] = timer[0]
                        low[v] = timer[0]
                        timer[0] += 1
                        stack.append((v, eid, 0))
                    else:
                        low[u] = min(low[u], dfn[v])
                else:
                    stack.pop()
                    if len(stack) > 0:
                        pu, ppe, pidx = stack[-1]
                        low[pu] = min(low[pu], low[u])
                        if low[u] > dfn[pu]:
                            e = self.edges[pe]
                            res.append((e[0], e[1]))
        return res

    def is_forest(self):
        if self.directed:
            print("有向图没有森林这个说法")
            return None
        n = len(self.vertex)
        c = len(self.components())
        return len(self.edges) == n - c

    def is_tree(self):
        if self.directed:
            print("有向图没有树这个说法")
            return None
        if len(self.vertex) == 0:
            return False
        return self.is_forest() and len(self.components()) == 1

    def distance_matrix(self):
        # 按边数计距离，加权图也忽略权
        if self.directed:
            print("有向图没有这个距离矩阵")
            return None
        res = {}
        for s in self.vertex:
            dist = {s: 0}
            q = deque([s])
            while len(q) > 0:
                u = q.popleft()
                for eid, v in self._nexts(u):
                    if v not in dist:
                        dist[v] = dist[u] + 1
                        q.append(v)
            res[s] = {v: dist.get(v) for v in self.vertex}
        return res

    def _eccentricities(self):
        mat = self.distance_matrix()
        if mat is None:
            return None
        res = {}
        for v in self.vertex:
            if any(d is None for d in mat[v].values()):
                print("图不连通，偏心度没有定义")
                return None
            res[v] = max(mat[v].values())
        return res

    def eccentricity(self, v):
        if self.directed:
            print("有向图没有偏心度这个说法")
            return None
        if v not in self.vertex:
            print("顶点 %s 不在图里" % v)
            return None
        dist = {v: 0}
        q = deque([v])
        while len(q) > 0:
            u = q.popleft()
            for eid, w in self._nexts(u):
                if w not in dist:
                    dist[w] = dist[u] + 1
                    q.append(w)
        if len(dist) != len(self.vertex):
            print("图不连通，偏心度没有定义")
            return None
        return max(dist.values())

    def radius(self):
        if self.directed:
            print("有向图没有半径这个说法")
            return None
        ecc = self._eccentricities()
        if ecc is None:
            return None
        if len(ecc) == 0:
            return 0
        return min(ecc.values())

    def diameter(self):
        if self.directed:
            print("有向图没有直径这个说法")
            return None
        ecc = self._eccentricities()
        if ecc is None:
            return None
        if len(ecc) == 0:
            return 0
        return max(ecc.values())

    def center(self):
        if self.directed:
            print("有向图没有中心这个说法")
            return None
        ecc = self._eccentricities()
        if ecc is None:
            return None
        if len(ecc) == 0:
            return []
        r = min(ecc.values())
        return [v for v in self.vertex if ecc[v] == r]

    def _fleury_connected(self, u, v, skip_eid, used):
        seen = {u}
        stack = [u]
        while len(stack) > 0:
            x = stack.pop()
            if x == v:
                return True
            for eid in self.adj[x]:
                if eid == skip_eid or eid in used:
                    continue
                e = self.edges[eid]
                y = e[1] if e[0] == x else e[0]
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        return v in seen

    def fleury(self):
        # 无向图欧拉迹，逐边避开桥
        if self.directed:
            print("有向图没有欧拉迹这个说法")
            return None
        deg = {}
        for v in self.vertex:
            deg[v] = 0
        for e in self.edges:
            if e[0] == e[1]:
                deg[e[0]] += 2
            else:
                deg[e[0]] += 1
                deg[e[1]] += 1
        odd = [v for v in self.vertex if deg[v] % 2 == 1]
        if len(odd) not in (0, 2):
            return None
        start = odd[0] if odd else None
        if start is None:
            for v in self.vertex:
                if len(self.adj[v]) > 0:
                    start = v
                    break
        if start is None:
            return []
        seen = {start}
        stack = [start]
        while len(stack) > 0:
            x = stack.pop()
            for eid in self.adj[x]:
                e = self.edges[eid]
                y = e[1] if e[0] == x else e[0]
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        for e in self.edges:
            if e[0] not in seen:
                return None
        used = set()
        path = [start]
        u = start
        while len(used) < len(self.edges):
            cand = []
            for eid in self.adj[u]:
                if eid in used:
                    continue
                e = self.edges[eid]
                if e[0] == e[1]:
                    cand.append((eid, u))
                else:
                    v = e[1] if e[0] == u else e[0]
                    cand.append((eid, v))
            if len(cand) == 0:
                break
            chosen = None
            if len(cand) == 1:
                chosen = cand[0]
            else:
                for eid, v in cand:
                    if not self._fleury_connected(u, v, eid, used):
                        continue
                    chosen = (eid, v)
                    break
                if chosen is None:
                    chosen = cand[0]
            used.add(chosen[0])
            u = chosen[1]
            path.append(u)
        if len(used) != len(self.edges):
            return None
        return path

    def hamiltonian_path(self):
        # 回溯精确搜索
        if self.directed:
            print("有向图没有哈密顿路这个说法")
            return None
        n = len(self.vertex)
        if n == 0:
            return []
        adj = {}
        for v in self.vertex:
            adj[v] = list(set(
                self.edges[eid][1] if self.edges[eid][0] == v else self.edges[eid][0]
                for eid in self.adj[v]
            ))
        def dfs(u, path, seen):
            if len(path) == n:
                return True
            for v in adj[u]:
                if v in seen:
                    continue
                seen.add(v)
                path.append(v)
                if dfs(v, path, seen):
                    return True
                path.pop()
                seen.remove(v)
            return False
        for s in self.vertex:
            path = [s]
            seen = {s}
            if dfs(s, path, seen):
                return path[:]
        return None

    def hamiltonian_cycle(self):
        if self.directed:
            print("有向图没有哈密顿圈这个说法")
            return None
        n = len(self.vertex)
        if n < 3:
            return None
        adj = {}
        for v in self.vertex:
            adj[v] = list(set(
                self.edges[eid][1] if self.edges[eid][0] == v else self.edges[eid][0]
                for eid in self.adj[v]
            ))
        def dfs(u, path, seen):
            if len(path) == n:
                return u in adj[path[0]]
            for v in adj[u]:
                if v in seen:
                    continue
                seen.add(v)
                path.append(v)
                if dfs(v, path, seen):
                    return True
                path.pop()
                seen.remove(v)
            return False
        for s in self.vertex:
            path = [s]
            seen = {s}
            if dfs(s, path, seen):
                return path[:]
        return None

    def hungarian(self):
        # 二分图最大权匹配（匈牙利算法），返回 (最大权, 匹配边列表)
        if self.directed:
            print("有向图没有匹配这个说法")
            return None
        color = self._bipartite_color()
        if color is None:
            print("不是二分图，匈牙利算法用不了")
            return None
        left = [v for v in self.vertex if color[v] == 0]
        right = [v for v in self.vertex if color[v] == 1]
        n = max(len(left), len(right))
        if n == 0:
            return (0, [])
        li = {}
        for i in range(len(left)):
            li[left[i]] = i
        ri = {}
        for j in range(len(right)):
            ri[right[j]] = j
        w = []
        for i in range(n):
            w.append([0] * n)
        edge_w = {}
        for e in self.edges:
            if e[0] == e[1]:
                continue
            if color[e[0]] == 0:
                a, b = e[0], e[1]
            else:
                a, b = e[1], e[0]
            i = li[a]
            j = ri[b]
            ww = 1 if e[2] is None else e[2]
            key = (i, j)
            if key not in edge_w or ww > edge_w[key]:
                edge_w[key] = ww
                w[i][j] = ww
        INF = 10 ** 30
        u = [0] * (n + 1)
        v = [0] * (n + 1)
        p = [0] * (n + 1)
        way = [0] * (n + 1)
        for i in range(1, n + 1):
            p[0] = i
            j0 = 0
            minv = [INF] * (n + 1)
            used = [False] * (n + 1)
            while True:
                used[j0] = True
                i0 = p[j0]
                delta = INF
                j1 = 0
                for j in range(1, n + 1):
                    if not used[j]:
                        cur = -w[i0 - 1][j - 1] - u[i0] - v[j]
                        if cur < minv[j]:
                            minv[j] = cur
                            way[j] = j0
                        if minv[j] < delta:
                            delta = minv[j]
                            j1 = j
                for j in range(0, n + 1):
                    if used[j]:
                        u[p[j]] += delta
                        v[j] -= delta
                    else:
                        minv[j] -= delta
                j0 = j1
                if p[j0] == 0:
                    break
            while True:
                j1 = way[j0]
                p[j0] = p[j1]
                j0 = j1
                if j0 == 0:
                    break
        pairs = []
        total = 0
        for j in range(1, n + 1):
            i = p[j]
            if i == 0:
                continue
            key = (i - 1, j - 1)
            if key in edge_w:
                pairs.append((left[i - 1], right[j - 1]))
                total += edge_w[key]
        return (total, pairs)

    def perfect_matching(self):
        # 存在完美匹配就返回匹配边子图，否则 None
        if self.directed:
            print("有向图没有完美匹配这个说法")
            return None
        if len(self.vertex) % 2 == 1:
            return None
        if self.maximum_matching() * 2 != len(self.vertex):
            return None
        return self.maximum_matching_edges()

    def flow_matching(self):
        # 用最大流求二分图最大匹配：源 -> 左 -> 右 -> 汇，容量都是 1
        if self.directed:
            print("有向图没有匹配这个说法")
            return None
        color = self._bipartite_color()
        if color is None:
            print("不是二分图，流匹配用不了")
            return None
        left = [v for v in self.vertex if color[v] == 0]
        right = [v for v in self.vertex if color[v] == 1]
        li = {}
        for i in range(len(left)):
            li[left[i]] = i
        ri = {}
        for j in range(len(right)):
            ri[right[j]] = j
        L = len(left)
        R = len(right)
        S = 0
        T = L + R + 1
        N = T + 1
        to = []
        cap = []
        g = [[] for _ in range(N)]
        def add(a, b, c):
            g[a].append(len(to))
            to.append(b)
            cap.append(c)
            g[b].append(len(to))
            to.append(a)
            cap.append(0)
        for i in range(L):
            add(S, 1 + i, 1)
        for j in range(R):
            add(1 + L + j, T, 1)
        seen = set()
        for e in self.edges:
            if e[0] == e[1]:
                continue
            if color[e[0]] == 0:
                a, b = e[0], e[1]
            else:
                a, b = e[1], e[0]
            i = li[a]
            j = ri[b]
            key = (i, j)
            if key in seen:
                continue
            seen.add(key)
            add(1 + i, 1 + L + j, 1)
        flow = 0
        while True:
            parent = [-1] * N
            parent[S] = -2
            q = deque([S])
            found = False
            while len(q) > 0:
                x = q.popleft()
                if x == T:
                    found = True
                    break
                for eid in g[x]:
                    y = to[eid]
                    if cap[eid] > 0 and parent[y] == -1:
                        parent[y] = eid
                        q.append(y)
            if not found:
                break
            addf = None
            x = T
            while x != S:
                eid = parent[x]
                if addf is None or cap[eid] < addf:
                    addf = cap[eid]
                x = to[eid ^ 1]
            x = T
            while x != S:
                eid = parent[x]
                cap[eid] -= addf
                cap[eid ^ 1] += addf
                x = to[eid ^ 1]
            flow += addf
        return flow

    def independent_set_approx(self):
        # 贪心极大独立集：按度数从小到大选点
        if self.directed:
            print("有向图没有点独立集这个说法")
            return None
        order = sorted(self.vertex, key=lambda v: len(self.adj[v]))
        chosen = []
        blocked = set()
        for v in order:
            if v in blocked:
                continue
            chosen.append(v)
            blocked.add(v)
            for eid in self.adj[v]:
                e = self.edges[eid]
                blocked.add(e[1] if e[0] == v else e[0])
        return chosen

    def vertex_cover_approx(self):
        # 贪心独立集的补集，极大点覆盖
        if self.directed:
            print("有向图没有点覆盖这个说法")
            return None
        ind = self.independent_set_approx()
        s = set(ind)
        return [v for v in self.vertex if v not in s]

    def dominating_set_approx(self):
        # 贪心支配集：每次选能覆盖最多未支配点的顶点
        if self.directed:
            print("有向图没有点支配集这个说法")
            return None
        remaining = set(self.vertex)
        chosen = []
        while len(remaining) > 0:
            best = None
            best_cnt = -1
            for v in self.vertex:
                cnt = 0
                if v in remaining:
                    cnt += 1
                for eid in self.adj[v]:
                    e = self.edges[eid]
                    y = e[1] if e[0] == v else e[0]
                    if y in remaining:
                        cnt += 1
                if cnt > best_cnt:
                    best_cnt = cnt
                    best = v
            chosen.append(best)
            remaining.discard(best)
            for eid in self.adj[best]:
                e = self.edges[eid]
                remaining.discard(e[1] if e[0] == best else e[0])
        return chosen

    def clique_approx(self):
        # 贪心团：每次选与当前团都相邻且度数最大的点
        if self.directed:
            print("有向图没有团这个说法")
            return None
        candidates = set(self.vertex)
        chosen = []
        while len(candidates) > 0:
            best = None
            best_deg = -1
            for v in candidates:
                d = len(self.adj[v])
                if d > best_deg:
                    best_deg = d
                    best = v
            chosen.append(best)
            candidates.discard(best)
            keep = set()
            for eid in self.adj[best]:
                e = self.edges[eid]
                y = e[1] if e[0] == best else e[0]
                if y in candidates:
                    keep.add(y)
            candidates = keep
        return chosen

    def edge_dominating_set_approx(self):
        # 贪心边支配集，返回边编号列表
        if self.directed:
            print("有向图没有边支配集这个说法")
            return None
        remaining = set(self.edges.keys())
        chosen = []
        while len(remaining) > 0:
            best = None
            best_cnt = -1
            for eid in remaining:
                e = self.edges[eid]
                cnt = 1
                for v in (e[0], e[1]):
                    for x in self.adj[v]:
                        if x in remaining:
                            cnt += 1
                if cnt > best_cnt:
                    best_cnt = cnt
                    best = eid
            chosen.append(best)
            e = self.edges[best]
            rem = {best}
            for v in (e[0], e[1]):
                for x in self.adj[v]:
                    if x in remaining:
                        rem.add(x)
            remaining -= rem
        return chosen

    def greedy_vertex_coloring(self):
        # 按度数降序贪心点染色，返回 {顶点: 颜色}
        if self.directed:
            print("有向图没有点染色这个说法")
            return None
        order = sorted(self.vertex, key=lambda v: -len(self.adj[v]))
        color = {}
        for v in order:
            used = set()
            for eid in self.adj[v]:
                e = self.edges[eid]
                y = e[1] if e[0] == v else e[0]
                if y in color:
                    used.add(color[y])
            c = 1
            while c in used:
                c += 1
            color[v] = c
        return color

    def edge_connectivity(self):
        # Stoer-Wagner 全局最小边割
        if self.directed:
            print("有向图没有边连通度这个说法")
            return None
        if len(self.vertex) <= 1:
            return 0
        adj = {}
        for v in self.vertex:
            adj[v] = {}
        for e in self.edges:
            if e[0] == e[1]:
                continue
            a = e[0]
            b = e[1]
            adj[a][b] = adj[a].get(b, 0) + 1
            adj[b][a] = adj[b].get(a, 0) + 1
        active = set(self.vertex)
        best = None
        while len(active) > 1:
            used = set()
            weight = {}
            for v in active:
                weight[v] = 0
            prev = None
            last = None
            for step in range(len(active)):
                sel = None
                for v in active:
                    if v in used:
                        continue
                    if sel is None or weight[v] > weight[sel]:
                        sel = v
                used.add(sel)
                if len(used) == len(active):
                    last = sel
                    if best is None or weight[last] < best:
                        best = weight[last]
                    # 合并 last 到 prev
                    for v in list(adj[last].keys()):
                        if v == prev or v == last or v not in active:
                            continue
                        adj[prev][v] = adj[prev].get(v, 0) + adj[last][v]
                        adj[v][prev] = adj[v].get(prev, 0) + adj[v].get(last, 0)
                    active.discard(last)
                    break
                prev = sel
                for v in adj[sel]:
                    if v in active and v not in used:
                        weight[v] += adj[sel][v]
        return best if best is not None else 0

    def _vertex_min_cut(self, s, t, verts):
        n = len(verts)
        idx = {}
        for i in range(n):
            idx[verts[i]] = i
        to = []
        cap = []
        g = [[] for _ in range(2 * n)]
        def add(u, v, c):
            g[u].append(len(to))
            to.append(v)
            cap.append(c)
            g[v].append(len(to))
            to.append(u)
            cap.append(0)
        INF = n + 1
        for i in range(n):
            c = INF if i == idx[s] or i == idx[t] else 1
            add(2 * i, 2 * i + 1, c)
        for e in self.edges:
            if e[0] == e[1]:
                continue
            a = idx[e[0]]
            b = idx[e[1]]
            add(2 * a + 1, 2 * b, INF)
            add(2 * b + 1, 2 * a, INF)
        src = 2 * idx[s] + 1
        dst = 2 * idx[t]
        flow = 0
        while True:
            parent = [-1] * (2 * n)
            parent[src] = -2
            q = deque([src])
            found = False
            while len(q) > 0:
                u = q.popleft()
                if u == dst:
                    found = True
                    break
                for eid in g[u]:
                    v = to[eid]
                    if cap[eid] > 0 and parent[v] == -1:
                        parent[v] = eid
                        q.append(v)
            if not found:
                break
            addf = None
            v = dst
            while v != src:
                eid = parent[v]
                if addf is None or cap[eid] < addf:
                    addf = cap[eid]
                v = to[eid ^ 1]
            v = dst
            while v != src:
                eid = parent[v]
                cap[eid] -= addf
                cap[eid ^ 1] += addf
                v = to[eid ^ 1]
            flow += addf
        return flow

    def vertex_connectivity(self):
        # 枚举点对，拆点最大流的最小值
        if self.directed:
            print("有向图没有点连通度这个说法")
            return None
        n = len(self.vertex)
        if n <= 1:
            return 0
        verts = list(self.vertex)
        if len(self.edges) >= n * (n - 1) // 2:
            return n - 1
        best = n - 1
        for i in range(n):
            for j in range(i + 1, n):
                val = self._vertex_min_cut(verts[i], verts[j], verts)
                if val < best:
                    best = val
        return best

    def edge_disjoint_paths(self, s, t):
        # 返回边不相交路径列表，每条是顶点序列
        if self.directed:
            print("有向图没有边不相交路径这个说法")
            return None
        if s not in self.vertex or t not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (s, t))
            return None
        if s == t:
            print("起点和终点不能相同")
            return None
        verts = list(self.vertex)
        n = len(verts)
        idx = {}
        for i in range(n):
            idx[verts[i]] = i
        to = []
        cap = []
        g = []
        for i in range(n):
            g.append([])
        for e in self.edges:
            if e[0] == e[1]:
                continue
            a = idx[e[0]]
            b = idx[e[1]]
            g[a].append(len(to)); to.append(b); cap.append(1)
            g[b].append(len(to)); to.append(a); cap.append(0)
            g[b].append(len(to)); to.append(a); cap.append(1)
            g[a].append(len(to)); to.append(b); cap.append(0)
        src = idx[s]
        dst = idx[t]
        paths = []
        while True:
            parent = [-1] * n
            parent[src] = -2
            q = deque([src])
            found = False
            while len(q) > 0:
                u = q.popleft()
                if u == dst:
                    found = True
                    break
                for eid in g[u]:
                    v = to[eid]
                    if cap[eid] > 0 and parent[v] == -1:
                        parent[v] = eid
                        q.append(v)
            if not found:
                break
            path = []
            v = dst
            while v != src:
                path.append(v)
                v = to[parent[v] ^ 1]
            path.append(src)
            path.reverse()
            paths.append([verts[x] for x in path])
            addf = None
            v = dst
            while v != src:
                eid = parent[v]
                if addf is None or cap[eid] < addf:
                    addf = cap[eid]
                v = to[eid ^ 1]
            v = dst
            while v != src:
                eid = parent[v]
                cap[eid] -= addf
                cap[eid ^ 1] += addf
                v = to[eid ^ 1]
        return paths

    def vertex_disjoint_paths(self, s, t):
        # 返回点不相交路径列表，每条是顶点序列
        if self.directed:
            print("有向图没有点不相交路径这个说法")
            return None
        if s not in self.vertex or t not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (s, t))
            return None
        if s == t:
            print("起点和终点不能相同")
            return None
        verts = list(self.vertex)
        n = len(verts)
        idx = {}
        for i in range(n):
            idx[verts[i]] = i
        to = []
        cap = []
        g = [[] for _ in range(2 * n)]
        def add(u, v, c):
            g[u].append(len(to)); to.append(v); cap.append(c)
            g[v].append(len(to)); to.append(u); cap.append(0)
        INF = n + 1
        for i in range(n):
            c = INF if verts[i] == s or verts[i] == t else 1
            add(2 * i, 2 * i + 1, c)
        for e in self.edges:
            if e[0] == e[1]:
                continue
            a = idx[e[0]]
            b = idx[e[1]]
            add(2 * a + 1, 2 * b, 1)
            add(2 * b + 1, 2 * a, 1)
        src = 2 * idx[s] + 1
        dst = 2 * idx[t]
        paths = []
        while True:
            parent = [-1] * (2 * n)
            parent[src] = -2
            q = deque([src])
            found = False
            while len(q) > 0:
                u = q.popleft()
                if u == dst:
                    found = True
                    break
                for eid in g[u]:
                    v = to[eid]
                    if cap[eid] > 0 and parent[v] == -1:
                        parent[v] = eid
                        q.append(v)
            if not found:
                break
            raw = []
            v = dst
            while v != src:
                raw.append(v)
                v = to[parent[v] ^ 1]
            raw.append(src)
            raw.reverse()
            path = []
            for x in raw:
                name = verts[x // 2]
                if len(path) == 0 or path[-1] != name:
                    path.append(name)
            paths.append(path)
            addf = None
            v = dst
            while v != src:
                eid = parent[v]
                if addf is None or cap[eid] < addf:
                    addf = cap[eid]
                v = to[eid ^ 1]
            v = dst
            while v != src:
                eid = parent[v]
                cap[eid] -= addf
                cap[eid ^ 1] += addf
                v = to[eid ^ 1]
        return paths

    def minimum_weight_perfect_matching(self):
        # 精确子集 DP，返回 (最小权, 匹配边列表)，不存在返回 None
        if self.directed:
            print("有向图没有完美匹配这个说法")
            return None
        verts = list(self.vertex)
        n = len(verts)
        if n % 2 == 1:
            return None
        if n == 0:
            return (0, [])
        idx = {}
        for i in range(n):
            idx[verts[i]] = i
        w = []
        for i in range(n):
            w.append([None] * n)
        for e in self.edges:
            if e[0] == e[1]:
                continue
            a = idx[e[0]]
            b = idx[e[1]]
            ww = 1 if e[2] is None else e[2]
            if w[a][b] is None or ww < w[a][b]:
                w[a][b] = ww
                w[b][a] = ww
        dp = [None] * (1 << n)
        dp[0] = (0, [])
        for mask in range(1, 1 << n):
            if bin(mask).count("1") % 2 == 1:
                continue
            i = (mask & -mask).bit_length() - 1
            rest = mask ^ (1 << i)
            best = None
            m = rest
            while m:
                lb = m & -m
                j = lb.bit_length() - 1
                prev = dp[rest ^ lb]
                if w[i][j] is not None and prev is not None:
                    cand = prev[0] + w[i][j]
                    if best is None or cand < best[0]:
                        best = (cand, prev[1] + [(verts[i], verts[j])])
                m ^= lb
            dp[mask] = best
        return dp[(1 << n) - 1]

    def postman(self):
        # 无向图中国邮递员，Edmonds-Johnson 思路：奇点最短路 + 最小权完美匹配
        if self.directed:
            print("有向图没有邮递员这个说法")
            return None
        if len(self.vertex) == 0:
            return 0
        comps = self.components()
        if comps is None or len(comps) > 1:
            print("图不连通，邮递员问题没有定义")
            return None
        total = 0
        deg = {}
        for v in self.vertex:
            deg[v] = 0
        for e in self.edges:
            w = 1 if e[2] is None else e[2]
            if w < 0:
                print("边权不能是负数")
                return None
            total += w
            if e[0] == e[1]:
                deg[e[0]] += 2
            else:
                deg[e[0]] += 1
                deg[e[1]] += 1
        odd = [v for v in self.vertex if deg[v] % 2 == 1]
        if len(odd) == 0:
            return total
        dist = {}
        for s in odd:
            d = self.dijkstra(s)
            if d is None:
                print("有负权，邮递员用不了")
                return None
            dist[s] = d
        k = len(odd)
        INF = 10 ** 30
        dp = [INF] * (1 << k)
        dp[0] = 0
        for mask in range(1, 1 << k):
            if bin(mask).count("1") % 2 == 1:
                continue
            i = (mask & -mask).bit_length() - 1
            rest = mask ^ (1 << i)
            m = rest
            while m:
                lb = m & -m
                j = lb.bit_length() - 1
                d = dist[odd[i]]
                if d is not None:
                    d = d[odd[j]]
                if d is not None and d < INF:
                    cand = d + dp[rest ^ lb]
                    if cand < dp[mask]:
                        dp[mask] = cand
                m ^= lb
        return total + dp[(1 << k) - 1]

    def is_planar(self):
        # 只对无向图，返回 True/False
        if self.directed:
            print("有向图没有平面图这个说法")
            return None
        for block in self.blocks():
            if not _dmp_planar(block):
                return False
        return True

    def planar_embedding(self):
        # 一般无向平面图的面嵌入：块嵌入 + 割点处旋转顺序拼接
        if self.directed:
            print("有向图没有平面嵌入这个说法")
            return None
        comps = self.components()
        if comps is None:
            return None
        if len(comps) > 1:
            # 不连通图按每个分量分别嵌入，返回各分量面的并集
            res = []
            for comp in comps:
                vs = set(comp)
                es = [(e[0], e[1], e[2]) for e in self.edges
                      if e[0] in vs and e[1] in vs]
                sub = self._from_data(list(comp), es)
                fs = sub.planar_embedding()
                if fs is None:
                    return None
                res.extend(fs)
            return res
        blocks = self.blocks()
        if blocks is None:
            return None
        block_rots = []
        for blk in blocks:
            blk._dmp_last_faces = None
            ok = _dmp_planar(blk, True)
            if not ok:
                return None
            faces = getattr(blk, "_dmp_last_faces", None)
            rb = {}
            if faces:
                for cyc, _ in faces:
                    k = len(cyc)
                    for i in range(k):
                        x = cyc[i - 1]
                        y = cyc[i]
                        z = cyc[(i + 1) % k]
                        rb[(y, x)] = (y, z)
            else:
                # 单边块（桥）或无边块
                for e in blk.edges:
                    if e[0] == e[1]:
                        continue
                    u, v = e[0], e[1]
                    rb[(u, v)] = (u, v)
                    rb[(v, u)] = (v, u)
            block_rots.append(rb)
        rot = {}
        for rb in block_rots:
            for key, val in rb.items():
                rot[key] = val
        # 在每个割点处把各块的旋转循环串成一个循环
        for v in self.vertex:
            loops = []
            for rb in block_rots:
                nbrs = [u for (x, u) in rb.keys() if x == v]
                if len(nbrs) == 0:
                    continue
                order = []
                seen = set()
                cur = nbrs[0]
                while cur not in seen:
                    seen.add(cur)
                    order.append(cur)
                    cur = rb[(v, cur)][1]
                loops.append(order)
            if len(loops) > 1:
                for i in range(len(loops)):
                    last = loops[i][-1]
                    nxt_first = loops[(i + 1) % len(loops)][0]
                    rot[(v, last)] = (v, nxt_first)
        visited = set()
        faces = []
        for (v, u) in list(rot.keys()):
            if (v, u) in visited:
                continue
            cyc = []
            a, b = v, u
            while (a, b) not in visited:
                visited.add((a, b))
                cyc.append(a)
                if (b, a) not in rot:
                    break
                c = rot[(b, a)][1]
                a, b = b, c
            faces.append(cyc)
        return faces

    def _kempe_chain(self, adj, color, start, c1, c2, skip):
        seen = {start}
        stack = [start]
        while len(stack) > 0:
            x = stack.pop()
            for y in adj[x]:
                if y == skip or y in seen:
                    continue
                if y in color and color[y] in (c1, c2):
                    seen.add(y)
                    stack.append(y)
        return seen

    def five_color(self):
        # 五色定理：按度 <=5 删除，反向着色，必要时换 Kempe 链
        if self.directed:
            print("有向图没有点染色这个说法")
            return None
        if not self.is_planar():
            return None
        adj = {}
        for v in self.vertex:
            adj[v] = set()
        for e in self.edges:
            if e[0] == e[1]:
                continue
            adj[e[0]].add(e[1])
            adj[e[1]].add(e[0])
        verts = list(self.vertex)
        deg = {}
        for v in verts:
            deg[v] = len(adj[v])
        alive = set(verts)
        removed = []
        while len(alive) > 0:
            pick = None
            for v in verts:
                if v in alive and deg[v] <= 5:
                    pick = v
                    break
            if pick is None:
                return None
            removed.append(pick)
            alive.discard(pick)
            for u in adj[pick]:
                if u in alive:
                    deg[u] -= 1
        color = {}
        for v in reversed(removed):
            used = set()
            nb = {}
            for u in adj[v]:
                if u in color:
                    used.add(color[u])
                    if color[u] not in nb:
                        nb[color[u]] = u
            if len(used) < 5:
                c = 1
                while c in used:
                    c += 1
                color[v] = c
                continue
            a = nb.get(1)
            b = nb.get(2)
            c3 = nb.get(3)
            d = nb.get(4)
            if a is not None and b is not None:
                chain = self._kempe_chain(adj, color, a, 1, 2, v)
                if b not in chain:
                    for x in chain:
                        if color[x] == 1:
                            color[x] = 2
                        elif color[x] == 2:
                            color[x] = 1
                    color[v] = 1
                    continue
            if c3 is not None and d is not None:
                chain = self._kempe_chain(adj, color, c3, 3, 4, v)
                for x in chain:
                    if color[x] == 3:
                        color[x] = 4
                    elif color[x] == 4:
                        color[x] = 3
                color[v] = 3
            else:
                return None
        return color

    def _edge_weight(self, e):
        # 无权图按权 1 算
        if e[2] is None:
            return 1
        return e[2]

    def kruskal(self):
        # 按边权从小到大选，并查集判环，返回生成森林
        parent = {}
        for v in self.vertex:
            parent[v] = v

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        order = []
        for e in self.edges:
            if e[0] == e[1]:
                continue
            order.append((self._edge_weight(e), e))
        order.sort(key=lambda pair: pair[0])

        chosen = []
        for w, e in order:
            a = find(e[0])
            b = find(e[1])
            if a == b:
                continue
            parent[a] = b
            chosen.append(e)
        return self._from_data(list(self.vertex), chosen)

    def prim(self):
        # 从每个没访问过的点开始，用堆找连出去最小的边
        seen = set()
        chosen = []
        for start in self.vertex:
            if start in seen:
                continue
            seen.add(start)
            heap = []
            for eid in self.adj[start]:
                e = self.edges[eid]
                if e[0] == e[1]:
                    continue
                if e[0] == start:
                    nxt = e[1]
                else:
                    nxt = e[0]
                heapq.heappush(heap, (self._edge_weight(e), eid, nxt))
            while len(heap) > 0:
                w, eid, v = heapq.heappop(heap)
                if v in seen:
                    continue
                seen.add(v)
                chosen.append(self.edges[eid])
                for nid in self.adj[v]:
                    e2 = self.edges[nid]
                    if e2[0] == e2[1]:
                        continue
                    if e2[0] == v:
                        nxt = e2[1]
                    else:
                        nxt = e2[0]
                    if nxt not in seen:
                        heapq.heappush(heap, (self._edge_weight(e2), nid, nxt))
        return self._from_data(list(self.vertex), chosen)

    def _make_directed(self, edges):
        if self.weighted:
            if self.simple:
                cls = DirectedWeightedSimpleGraph
            else:
                cls = DirectedWeightedMultiGraph
        else:
            if self.simple:
                cls = DirectedUnweightedSimpleGraph
            else:
                cls = DirectedUnweightedMultiGraph
        return cls(self.n, edges)

    def strong_orientation(self):
        # 无向图定向成强连通有向图：树边父->子，回边后代->祖先
        # 有割边或者不连通都不行，显式栈迭代
        for i in range(1, self.n + 1):
            if i not in self.vertex:
                print("这个图顶点不是 1..n，没法直接定向")
                return None

        if len(self.vertex) == 0:
            return self._make_directed([])

        start = min(self.vertex)
        dfn = {}
        low = {}
        timer = [0]
        has_bridge = [False]
        oriented = []

        dfn[start] = timer[0]
        low[start] = timer[0]
        timer[0] += 1
        stack = [(start, -1, 0)]
        while len(stack) > 0:
            u, parent_eid, idx = stack[-1]
            if idx < len(self.adj[u]):
                eid = self.adj[u][idx]
                stack[-1] = (u, parent_eid, idx + 1)
                if eid == parent_eid:
                    continue
                e = self.edges[eid]
                if e[0] == u:
                    v = e[1]
                else:
                    v = e[0]
                if v not in dfn:
                    dfn[v] = timer[0]
                    low[v] = timer[0]
                    timer[0] += 1
                    stack.append((v, eid, 0))
                else:
                    if dfn[v] < low[u]:
                        low[u] = dfn[v]
                    if dfn[v] < dfn[u]:
                        oriented.append((u, v, e[2]))
            else:
                stack.pop()
                if len(stack) > 0:
                    pu, ppe, pidx = stack[-1]
                    if low[u] < low[pu]:
                        low[pu] = low[u]
                    if low[u] > dfn[pu]:
                        has_bridge[0] = True
                    oriented.append((pu, u, self.edges[parent_eid][2]))

        if len(dfn) != len(self.vertex):
            print("图不连通，没有强连通定向")
            return None
        if has_bridge[0]:
            print("图里有割边，没有强连通定向")
            return None
        return self._make_directed(oriented)


class UndirectedUnweightedMultiGraph(UndirectedUnweightedSimpleGraph):
    # 无向、无权、允许自环和重边
    simple = False


class UndirectedWeightedSimpleGraph(UndirectedUnweightedSimpleGraph):
    # 无向、有权、简单图
    weighted = True

    def shortest_distance(self, a, b):
        if a not in self.vertex or b not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (a, b))
            return None
        return self._bellman_ford(a, b)


class UndirectedWeightedMultiGraph(UndirectedWeightedSimpleGraph):
    # 无向、有权、允许自环和重边
    simple = False


class DirectedUnweightedSimpleGraph(_GraphBase):
    # 有向、无权、简单图
    directed = True
    weighted = False
    simple = True

    def strongly_connected_components(self):
        # Tarjan 求强连通分量，迭代版，不关心权重
        dfn = {}
        low = {}
        on_stack = set()
        st = []
        timer = [0]
        result = []

        for start in self.vertex:
            if start in dfn:
                continue
            stack = [(start, 0)]
            while len(stack) > 0:
                u, idx = stack[-1]
                if idx == 0:
                    timer[0] += 1
                    dfn[u] = timer[0]
                    low[u] = timer[0]
                    st.append(u)
                    on_stack.add(u)
                if idx < len(self.adj[u]):
                    eid = self.adj[u][idx]
                    stack[-1] = (u, idx + 1)
                    v = self.edges[eid][1]
                    if v not in dfn:
                        stack.append((v, 0))
                    elif v in on_stack:
                        low[u] = min(low[u], dfn[v])
                else:
                    stack.pop()
                    if len(stack) > 0:
                        pu = stack[-1][0]
                        low[pu] = min(low[pu], low[u])
                    if low[u] == dfn[u]:
                        comp = []
                        while True:
                            w = st.pop()
                            on_stack.discard(w)
                            comp.append(w)
                            if w == u:
                                break
                        comp.sort()
                        result.append(comp)
        return result


class DirectedUnweightedMultiGraph(DirectedUnweightedSimpleGraph):
    simple = False


class DirectedWeightedSimpleGraph(DirectedUnweightedSimpleGraph):
    # 有向、有权、简单图
    weighted = True

    def shortest_distance(self, a, b):
        if a not in self.vertex or b not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (a, b))
            return None
        return self._bellman_ford(a, b)


class DirectedWeightedMultiGraph(DirectedWeightedSimpleGraph):
    simple = False

# ======================================================================
# 算法接口速查（所有方法都在图类型类上，顶点统一 1..n）
#
# 构造：Cls(n, edges)
#   顶点是 1..n；无权边写 (u, v)，有权边写 (u, v, w)
#   简单图遇自环/重边会打印提示并拒绝
#
# 统一约定：
#   - 成功时正常返回，不打印
#   - 失败时打印一句中文提示，返回 None（判定类返回 False）
#   - “子图”指同类型图对象，用 .vertices() / .list_edges() 取内容
#   - 加权图上的结构类算法一律忽略权
#   - 行号指本文件当前版本；同名多实现时，先写实际实现，再写默认提示
# ======================================================================
#
# ---------------- 路径 / 最短路 ----------------
# dfs_path(a, b)
#   用途：DFS 找 a 到 b 的一条路径
#   行号：398（_GraphBase）
#   输入：a、b 顶点
#   输出：路径子图；不可达返回 None
#
# bfs_distance(a, b)
#   用途：两点最短距离（无权重按 BFS，有权重走最短路）
#   行号：455（_GraphBase，内部调 shortest_distance）
#   输入：a、b 顶点
#   输出：距离数值；不可达返回 None
#
# shortest_distance(a, b)
#   用途：两点最短距离
#   行号：447（_GraphBase）；1905（无向加权覆盖）；1978（有向加权覆盖）
#   输入：a、b 顶点
#   输出：距离数值；不可达或负环返回 None
#   说明：无权 BFS，有权 Bellman-Ford，支持负权
#
# dijkstra(source)
#   用途：非负权单源最短路
#   行号：526（_GraphBase）
#   输入：source 顶点
#   输出：{顶点: 距离}，不可达记 None；有负权返回 None
#
# shortest_distances(source)
#   用途：单源到所有点的最短距离
#   行号：559（_GraphBase）
#   输入：source 顶点
#   输出：{顶点: 距离}，不可达记 None；负环返回 None
#
# all_pairs_shortest_distances()
#   用途：全源最短路（Floyd-Warshall）
#   行号：619（_GraphBase）
#   输入：无
#   输出：{u: {v: 距离}}，不可达记 None；负环返回 None
#
# ---------------- 连通性 / 双连通 ----------------
# components()
#   用途：无向图连通分支
#   行号：847（实现）；773（有向图默认提示）
#   输入：无
#   输出：[[顶点, ...], ...]，每个分支内部升序；有向图返回 None
#
# cut_vertices()
#   用途：无向图割点
#   行号：868（实现）；777（有向图默认提示）
#   输入：无
#   输出：升序顶点列表；有向图返回 None
#
# blocks()
#   用途：无向图点双连通分量（块）
#   行号：922（实现）；781（有向图默认提示）
#   输入：无
#   输出：子图列表；每条非自环边恰属于一个块；有向图返回 None
#
# ---------------- 二分图 / 匹配 / 覆盖 ----------------
# is_bipartite()
#   用途：二分图判定
#   行号：1018（实现）；785（有向图默认提示）
#   输入：无
#   输出：True / False；有向图返回 None
#
# bipartite_matching()
#   用途：二分图最大匹配（Hopcroft-Karp，O(E√V)）
#   行号：1097（实现）；801（有向图默认提示）
#   输入：无
#   输出：int 匹配数；非二分图或有向图返回 None
#
# maximum_matching()
#   用途：无向图最大匹配
#   行号：1091（实现）；797（有向图默认提示）
#   输入：无
#   输出：int 匹配数；二分图走 Hopcroft-Karp，一般图走 Blossom；有向图返回 None
#
# maximum_matching_edges()
#   用途：最大匹配的具体边
#   行号：1309（实现）；805（有向图默认提示）
#   输入：无
#   输出：匹配边组成的子图；有向图返回 None
#
# maximal_matching()
#   用途：贪心极大匹配（不保证最大）
#   行号：1321（实现）；809（有向图默认提示）
#   输入：无
#   输出：匹配边组成的子图；有向图返回 None
#
# minimum_edge_cover()
#   用途：最小边覆盖
#   行号：1339（实现）；813（有向图默认提示）
#   输入：无
#   输出：边覆盖子图；有孤立点或有向图返回 None
#
# ---------------- 欧拉 / 生成树 ----------------
# is_eulerian()
#   用途：欧拉图判定
#   行号：1039（实现）；789（有向图默认提示）
#   输入：无
#   输出：True / False；有向图返回 None
#
# euler_trail()
#   用途：欧拉迹
#   行号：1047（实现）；793（有向图默认提示）
#   输入：无
#   输出：迹的边组成的子图；不存在或有向图返回 None
#
# prim()
#   用途：无向图最小生成森林（堆实现）
#   行号：1784（实现）；825（有向图默认提示）
#   输入：无
#   输出：子图，保留全部顶点，边是选中的树边；有向图返回 None
#
# kruskal()
#   用途：无向图最小生成森林（排序 + 并查集）
#   行号：1755（实现）；829（有向图默认提示）
#   输入：无
#   输出：子图，保留全部顶点，边是选中的树边；有向图返回 None
#
# ---------------- 有向图 ----------------
# strongly_connected_components()
#   用途：有向图强连通分量（Tarjan，迭代）
#   行号：1923（实现）；837（无向图默认提示）
#   输入：无
#   输出：[[顶点, ...], ...]，每个分量内部升序；无向图返回 None
#
# strong_orientation()
#   用途：无向图强连通定向（Robbins）
#   行号：1833（实现）；833（有向图默认提示）
#   输入：无
#   输出：定向后的有向子图；不连通、有割边或有向图返回 None
#
# ---------------- 染色 / 平面 / 流 ----------------
# edge_coloring()
#   用途：无向图边染色
#   行号：1368（实现）；817（有向图默认提示）
#   输入：无
#   输出：按边顺序的颜色列表，第 i 个是第 i 条边的颜色；有向图返回 None
#   说明：二分图用 DCEC 得 Δ 色，一般图用 Misra-Gries 得 Δ+1 色；自环颜色记 0
#
# is_planar()
#   用途：无向图平面性判定（DMP）
#   行号：1739（实现）；821（有向图默认提示）
#   输入：无
#   输出：True / False；有向图返回 None
#
# max_flow(source, sink)
#   用途：最大流（Ford-Fulkerson，DFS 找增广路）
#   行号：678（_GraphBase）
#   输入：source、sink 顶点
#   输出：最大流数值；源汇相同、负容量或顶点缺失返回 None
#
# ---------------- 基础数据 ----------------
# vertices()
#   行号：355
#   输出：顶点列表（1..n）
# list_edges()
#   行号：352
#   输出：边列表，元素是 (u, v) 或 (u, v, w)
# degree(v)
#   行号：358
#   输出：v 的度数；有权图按权和，无权图按边数
# add_edge(u, v, w=None)
#   行号：305
#   输出：True / False；端点缺失返回 False
# ======================================================================
