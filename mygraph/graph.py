# 面向对象的图，纯手写，没用什么花里胡哨的东西
# 顶点放字典里，靠字典的插入顺序记住"最后一个顶点"
# 边也放字典里，边编号从 0 开始，删掉的编号不再用
from .algorithms import (
    DirectedUnweightedMultiGraph,
    DirectedUnweightedSimpleGraph,
    DirectedWeightedMultiGraph,
    DirectedWeightedSimpleGraph,
    UndirectedUnweightedMultiGraph,
    UndirectedUnweightedSimpleGraph,
    UndirectedWeightedMultiGraph,
    UndirectedWeightedSimpleGraph,
)


class Edge:
    def __init__(self, eid, tail, head, weight=None):
        self.id = eid
        self.tail = tail
        self.head = head
        self.weight = weight

    def __repr__(self):
        if self.weight is None:
            return "Edge(%d, %s -> %s)" % (self.id, self.tail, self.head)
        return "Edge(%d, %s -> %s, w=%s)" % (self.id, self.tail, self.head, self.weight)


class Graph:
    # weighted: 有没有权
    # directed: 有没有方向
    # allow_self_loop: 允不允许自环
    # allow_multi_edge: 允不允许重边
    def __init__(self, weighted=False, directed=False,
                 allow_self_loop=True, allow_multi_edge=True):
        self.weighted = weighted
        self.directed = directed
        self.allow_self_loop = allow_self_loop
        self.allow_multi_edge = allow_multi_edge
        self.vertex = {}    # 顶点 -> None，顺序就是加进来的顺序
        self.edges = {}     # 边编号 -> Edge
        self.adj = {}       # 顶点 -> 和它有关的边编号（有向图只存出边）
        self.next_id = 0

    def __len__(self):
        return len(self.vertex)

    def __contains__(self, v):
        return v in self.vertex

    def vertex_count(self):
        return len(self.vertex)

    def edge_count(self):
        return len(self.edges)

    def vertices(self):
        return list(self.vertex.keys())

    def has_vertex(self, v):
        return v in self.vertex

    # ---------------- 加东西删东西 ----------------

    def add_vertex(self, v):
        if v in self.vertex:
            print("顶点 %s 已经在图里了" % v)
            return False
        self.vertex[v] = None
        self.adj[v] = []
        return True

    def add_edge(self, tail, head, weight=None):
        # 尾或头不在图里就啥也不干
        if tail not in self.vertex or head not in self.vertex:
            return None
        if tail == head and not self.allow_self_loop:
            print("这个图不允许自环：%s" % tail)
            return None
        if not self.allow_multi_edge and len(self._find_edges(tail, head)) > 0:
            print("这个图不允许重边：%s -> %s" % (tail, head))
            return None
        # 不带权的图忽略传进来的权，带权的图没给权就默认 1
        if not self.weighted:
            weight = None
        elif weight is None:
            weight = 1
        eid = self.next_id
        self.next_id += 1
        e = Edge(eid, tail, head, weight)
        self.edges[eid] = e
        self.adj[tail].append(eid)
        # 无向图两个端点都要记一下，自环只记一次
        if not self.directed and head != tail:
            self.adj[head].append(eid)
        return e

    def remove_last_vertex(self):
        if len(self.vertex) == 0:
            print("图是空的，没有顶点可以删")
            return None
        # 字典最后一个键就是最后加进来的顶点
        v = list(self.vertex.keys())[-1]
        self._remove_vertex(v)
        return v

    def remove_edge(self, x):
        if x not in self.edges:
            print("边 %s 不存在" % x)
            return None
        return self._remove_edge(x)

    def _remove_vertex(self, v):
        # 先把和 v 有关的边都删了
        to_del = []
        for eid, e in self.edges.items():
            if e.tail == v or e.head == v:
                to_del.append(eid)
        for eid in to_del:
            self._remove_edge(eid)
        del self.vertex[v]
        del self.adj[v]

    def _remove_edge(self, eid):
        e = self.edges.pop(eid)
        self.adj[e.tail].remove(eid)
        if not self.directed and e.head != e.tail:
            self.adj[e.head].remove(eid)
        return e

    # ---------------- 查边 ----------------

    def list_edges(self):
        return list(self.edges.values())

    def get_edge(self, x):
        if x not in self.edges:
            print("边 %s 不存在" % x)
            return None
        return self.edges[x]

    def has_edge(self, u, v):
        return len(self._find_edges(u, v)) > 0

    def _find_edges(self, u, v):
        # 找 u 到 v 的所有边，无向图反着也算，重边全返回
        ans = []
        for e in self.edges.values():
            if self.directed:
                if e.tail == u and e.head == v:
                    ans.append(e)
            else:
                if (e.tail == u and e.head == v) or (e.tail == v and e.head == u):
                    ans.append(e)
        return ans

    # ---------------- 度数 ----------------

    def degree(self, v, mode="total"):
        if v not in self.vertex:
            print("顶点 %s 不在图里" % v)
            return None
        if mode not in ("total", "in", "out"):
            print("mode 只能是 total、in 或 out")
            return None
        if not self.directed:
            # 无向图不分出入，自环算 2
            d = 0
            for eid in self.adj[v]:
                e = self.edges[eid]
                if e.tail == e.head:
                    d += 2
                else:
                    d += 1
            return d
        in_d = 0
        out_d = 0
        for e in self.edges.values():
            if e.tail == v:
                out_d += 1
            if e.head == v:
                in_d += 1
        if mode == "in":
            return in_d
        if mode == "out":
            return out_d
        return in_d + out_d

    # ---------------- 导出子图 ----------------

    def induced_subgraph(self, vertices):
        # 给一堆点，留下这些点以及它们之间的边
        vs = set(vertices)
        for v in vs:
            if v not in self.vertex:
                print("顶点 %s 不在图里，点导出子图失败" % v)
                return None
        new = self._new_graph()
        for v in self.vertex:
            if v in vs:
                new.add_vertex(v)
        for e in self.edges.values():
            if e.tail in vs and e.head in vs:
                new.add_edge(e.tail, e.head, e.weight)
        return new

    def edge_induced_subgraph(self, edges):
        # 给一堆 (尾, 头)，重边不做区分，一对就把它下面的重边全带上
        picked = []
        seen = set()
        for item in edges:
            if isinstance(item, Edge):
                u, v = item.tail, item.head
            else:
                if not isinstance(item, (tuple, list)) or len(item) < 2:
                    print("边的格式不对：%s，应该写成 (尾, 头)" % (item,))
                    return None
                u, v = item[0], item[1]
            if u not in self.vertex or v not in self.vertex:
                print("顶点 %s 或 %s 不在图里" % (u, v))
                return None
            if self.directed:
                key = (u, v)
            else:
                key = frozenset((u, v))
            if key in seen:
                continue
            seen.add(key)
            match = self._find_edges(u, v)
            if len(match) == 0:
                print("边 %s -> %s 不存在" % (u, v))
                return None
            picked.extend(match)
        new = self._new_graph()
        keep = set()
        for e in picked:
            keep.add(e.tail)
            keep.add(e.head)
        for v in self.vertex:
            if v in keep:
                new.add_vertex(v)
        ids = set()
        for e in picked:
            ids.add(e.id)
        for eid, e in self.edges.items():
            if eid in ids:
                new.add_edge(e.tail, e.head, e.weight)
        return new

    # ---------------- 矩阵导出 ----------------

    def adjacency_matrix(self, mode="count"):
        # 返回 {u: {v: 值}}
        # count：边重数（自环无向记 2、有向记 1）
        # weight：最小权，缺边 None
        verts = list(self.vertex.keys())
        mat = {}
        if mode == "weight":
            for u in verts:
                row = {}
                for v in verts:
                    row[v] = None
                row[u] = 0
                mat[u] = row
            for e in self.edges.values():
                u, v = e.tail, e.head
                w = e.weight if e.weight is not None else 1
                if mat[u][v] is None or w < mat[u][v]:
                    mat[u][v] = w
                if not self.directed:
                    if mat[v][u] is None or w < mat[v][u]:
                        mat[v][u] = w
        else:
            for u in verts:
                mat[u] = {v: 0 for v in verts}
            for e in self.edges.values():
                u, v = e.tail, e.head
                if u == v:
                    mat[u][u] += 1 if self.directed else 2
                else:
                    mat[u][v] += 1
                    if not self.directed:
                        mat[v][u] += 1
        return mat

    def incidence_matrix(self):
        # 返回 {边编号: {顶点: 值}}
        # 无向普通边两端 1，自环 2；有向尾 -1、头 1，自环 0
        verts = list(self.vertex.keys())
        res = {}
        for eid, e in self.edges.items():
            row = {v: 0 for v in verts}
            if e.tail == e.head:
                row[e.tail] = 0 if self.directed else 2
            else:
                row[e.tail] = -1 if self.directed else 1
                row[e.head] = 1
            res[eid] = row
        return res

    # ---------------- 补图 / 不交并 / 联 / 生成子图 ----------------

    def complement(self):
        # 只对简单无向图（无自环、无重边）
        if self.directed:
            print("补图只对无向图")
            return None
        seen = set()
        for e in self.edges.values():
            if e.tail == e.head:
                print("图里有自环，补图用不了")
                return None
            key = frozenset((e.tail, e.head))
            if key in seen:
                print("图里有重边，补图用不了")
                return None
            seen.add(key)
        g = self._new_graph()
        for v in self.vertex:
            g.add_vertex(v)
        verts = list(self.vertex.keys())
        for i in range(len(verts)):
            for j in range(i + 1, len(verts)):
                u, v = verts[i], verts[j]
                if not self._find_edges(u, v):
                    g.add_edge(u, v)
        return g

    def disjoint_union(self, other):
        # 不交并：两张图顶点用 (0, v) / (1, v) 区分
        if not isinstance(other, Graph):
            print("传进来的不是图")
            return None
        if self.directed != other.directed or self.weighted != other.weighted:
            print("两张图的类型不一样，没法做不交并")
            return None
        g = Graph(self.weighted, self.directed, True, True)
        for v in self.vertex:
            g.add_vertex((0, v))
        for v in other.vertex:
            g.add_vertex((1, v))
        for e in self.edges.values():
            g.add_edge((0, e.tail), (0, e.head), e.weight)
        for e in other.edges.values():
            g.add_edge((1, e.tail), (1, e.head), e.weight)
        return g

    def join(self, other):
        # 联：不交并后，把两张图之间的所有点对连起来
        if not isinstance(other, Graph):
            print("传进来的不是图")
            return None
        if self.directed != other.directed or self.weighted != other.weighted:
            print("两张图的类型不一样，没法做联")
            return None
        g = self.disjoint_union(other)
        if g is None:
            return None
        for u in self.vertex:
            for v in other.vertex:
                g.add_edge((0, u), (1, v))
        return g

    def spanning_subgraph(self, edge_ids):
        # 保留全部顶点，只留指定边
        g = self._new_graph()
        for v in self.vertex:
            g.add_vertex(v)
        seen = set()
        for eid in edge_ids:
            if eid in seen:
                continue
            seen.add(eid)
            if eid in self.edges:
                e = self.edges[eid]
                g.add_edge(e.tail, e.head, e.weight)
        return g

    # ---------------- 连通判定 ----------------

    def fleury(self):
        algo, back, forward = self._as_algo()
        res = algo.fleury()
        if res is None:
            return None
        return [back[v] for v in res]

    def hamiltonian_path(self):
        algo, back, forward = self._as_algo()
        res = algo.hamiltonian_path()
        if res is None:
            return None
        return [back[v] for v in res]

    def hamiltonian_cycle(self):
        algo, back, forward = self._as_algo()
        res = algo.hamiltonian_cycle()
        if res is None:
            return None
        return [back[v] for v in res]

    def hungarian(self):
        algo, back, forward = self._as_algo()
        return algo.hungarian()

    def perfect_matching(self):
        if self.directed:
            print("有向图没有完美匹配这个说法")
            return None
        if len(self.vertex) % 2 == 1:
            return None
        if self.maximum_matching() * 2 != len(self.vertex):
            return None
        return self.maximum_matching_edges()

    def flow_matching(self):
        algo, back, forward = self._as_algo()
        return algo.flow_matching()

    def independent_set_approx(self):
        algo, back, forward = self._as_algo()
        res = algo.independent_set_approx()
        if res is None:
            return None
        return [back[v] for v in res]

    def vertex_cover_approx(self):
        algo, back, forward = self._as_algo()
        res = algo.vertex_cover_approx()
        if res is None:
            return None
        return [back[v] for v in res]

    def dominating_set_approx(self):
        algo, back, forward = self._as_algo()
        res = algo.dominating_set_approx()
        if res is None:
            return None
        return [back[v] for v in res]

    def clique_approx(self):
        algo, back, forward = self._as_algo()
        res = algo.clique_approx()
        if res is None:
            return None
        return [back[v] for v in res]

    def edge_dominating_set_approx(self):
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
                for v in (e.tail, e.head):
                    for x in self.adj[v]:
                        if x in remaining:
                            cnt += 1
                if cnt > best_cnt:
                    best_cnt = cnt
                    best = eid
            chosen.append(best)
            e = self.edges[best]
            rem = {best}
            for v in (e.tail, e.head):
                for x in self.adj[v]:
                    if x in remaining:
                        rem.add(x)
            remaining -= rem
        return chosen

    def greedy_vertex_coloring(self):
        algo, back, forward = self._as_algo()
        res = algo.greedy_vertex_coloring()
        if res is None:
            return None
        ans = {}
        for v, c in res.items():
            ans[back[v]] = c
        return ans

    def block_cut_graph(self):
        if self.directed:
            print("有向图没有块-割点图这个说法")
            return None
        bs = self.blocks()
        if bs is None:
            return None
        cuts = set(self.cut_vertices() or [])
        g = Graph(False, False, False, False)
        for i in range(len(bs)):
            g.add_vertex(("B", i))
        for v in cuts:
            g.add_vertex(("C", v))
        for i in range(len(bs)):
            for v in bs[i].vertices():
                if v in cuts:
                    g.add_edge(("B", i), ("C", v))
        return g

    def edge_connectivity(self):
        algo, back, forward = self._as_algo()
        return algo.edge_connectivity()

    def vertex_connectivity(self):
        algo, back, forward = self._as_algo()
        return algo.vertex_connectivity()

    def edge_disjoint_paths(self, s, t):
        if s not in self.vertex or t not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (s, t))
            return None
        algo, back, forward = self._as_algo()
        res = algo.edge_disjoint_paths(forward[s], forward[t])
        if res is None:
            return None
        return [[back[v] for v in path] for path in res]

    def vertex_disjoint_paths(self, s, t):
        if s not in self.vertex or t not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (s, t))
            return None
        algo, back, forward = self._as_algo()
        res = algo.vertex_disjoint_paths(forward[s], forward[t])
        if res is None:
            return None
        return [[back[v] for v in path] for path in res]

    def minimum_weight_perfect_matching(self):
        algo, back, forward = self._as_algo()
        res = algo.minimum_weight_perfect_matching()
        if res is None:
            return None
        weight, pairs = res
        return (weight, [(back[u], back[v]) for u, v in pairs])

    def postman(self):
        algo, back, forward = self._as_algo()
        return algo.postman()

    def planar_embedding(self):
        algo, back, forward = self._as_algo()
        faces = algo.planar_embedding()
        if faces is None:
            return None
        return [[back[v] for v in cyc] for cyc in faces]

    def dual_graph(self):
        if self.directed:
            print("有向图没有对偶图这个说法")
            return None
        faces = self.planar_embedding()
        if faces is None:
            return None
        edge_faces = {}
        for fi in range(len(faces)):
            cyc = faces[fi]
            for i in range(len(cyc)):
                u = cyc[i]
                v = cyc[(i + 1) % len(cyc)]
                key = frozenset((u, v))
                edge_faces.setdefault(key, []).append(fi)
        g = Graph(False, False, True, True)
        for i in range(len(faces)):
            g.add_vertex(i)
        for key, fs in edge_faces.items():
            if len(fs) == 1:
                g.add_edge(fs[0], fs[0])
            else:
                g.add_edge(fs[0], fs[1])
        return g

    def face_coloring(self):
        if self.directed:
            print("有向图没有面染色这个说法")
            return None
        dual = self.dual_graph()
        if dual is None:
            return None
        return dual.greedy_vertex_coloring()

    def five_color(self):
        algo, back, forward = self._as_algo()
        res = algo.five_color()
        if res is None:
            return None
        ans = {}
        for v, c in res.items():
            ans[back[v]] = c
        return ans

    def weak_components(self):
        algo, back, forward = self._as_algo()
        comps = algo.weak_components()
        if comps is None:
            return None
        return [[back[v] for v in comp] for comp in comps]

    def is_weakly_connected(self):
        algo, back, forward = self._as_algo()
        return algo.is_weakly_connected()

    def is_strongly_connected(self):
        algo, back, forward = self._as_algo()
        return algo.is_strongly_connected()

    def condensation(self):
        algo, back, forward = self._as_algo()
        res = algo.condensation()
        if res is None:
            return None
        groups, dag = res
        groups = [[back[v] for v in comp] for comp in groups]
        top = Graph(self.weighted, True, False, False)
        for i in range(len(groups)):
            top.add_vertex(i + 1)
        for e in dag.edges:
            top.add_edge(e[0], e[1], e[2])
        return (groups, top)

    def edmonds_karp(self, source, sink):
        if source not in self.vertex or sink not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (source, sink))
            return None
        algo, back, forward = self._as_algo()
        return algo.edmonds_karp(forward[source], forward[sink])

    def min_cut(self, source, sink):
        if source not in self.vertex or sink not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (source, sink))
            return None
        algo, back, forward = self._as_algo()
        res = algo.min_cut(forward[source], forward[sink])
        if res is None:
            return None
        value, cut = res
        cut = [(back[u], back[v]) for u, v in cut]
        return (value, cut)

    def multi_source_sink(self, sources, sinks):
        sources = list(sources)
        sinks = list(sinks)
        for v in sources + sinks:
            if v not in self.vertex:
                print("顶点 %s 不在图里" % v)
                return None
        algo, back, forward = self._as_algo()
        return algo.multi_source_sink([forward[v] for v in sources],
                                      [forward[v] for v in sinks])

    def is_connected(self):
        if self.directed:
            print("有向图请用强连通或弱连通判定")
            return None
        if len(self.vertex) <= 1:
            return True
        comps = self.components()
        if comps is None:
            return None
        return len(comps) == 1

    def are_connected(self, u, v):
        if u not in self.vertex or v not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (u, v))
            return None
        if self.directed:
            print("有向图请用可达性判断")
            return None
        seen = {u}
        stack = [u]
        while len(stack) > 0:
            x = stack.pop()
            if x == v:
                return True
            for eid in self.adj[x]:
                e = self.edges[eid]
                y = e.head if e.tail == x else e.tail
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        return False

    def copy(self):
        new = self._new_graph()
        for v in self.vertex:
            new.add_vertex(v)
        for e in self.edges.values():
            new.add_edge(e.tail, e.head, e.weight)
        return new

    def _new_graph(self):
        return Graph(self.weighted, self.directed,
                     self.allow_self_loop, self.allow_multi_edge)

    # ---------------- 两张图做交和并 ----------------

    def _edge_key(self, e):
        # 判断“同一条边”：有向图看尾和头，无向图不看方向；权也要一样
        if self.directed:
            return (e.tail, e.head, e.weight)
        return (frozenset((e.tail, e.head)), e.weight)

    def _can_merge(self, other, what):
        # 只有四个开关完全一样的两张图才能做交并
        if not isinstance(other, Graph):
            print("传进来的不是图，没法做%s" % what)
            return False
        if (self.weighted != other.weighted
                or self.directed != other.directed
                or self.allow_self_loop != other.allow_self_loop
                or self.allow_multi_edge != other.allow_multi_edge):
            print("两张图的类型不一样，没法做%s" % what)
            return False
        return True

    def union(self, other):
        # 并：顶点和边都合到一起，同一条边只留一份；重边取两边里多的
        if not self._can_merge(other, "并"):
            return None
        new = self._new_graph()
        for v in self.vertex:
            new.add_vertex(v)
        for v in other.vertex:
            if v not in new.vertex:
                new.add_vertex(v)

        a_groups = {}
        for e in self.edges.values():
            k = self._edge_key(e)
            a_groups.setdefault(k, []).append(e)
        b_groups = {}
        for e in other.edges.values():
            k = self._edge_key(e)
            b_groups.setdefault(k, []).append(e)

        for k, a_list in a_groups.items():
            b_list = b_groups.get(k, [])
            n = max(len(a_list), len(b_list))
            for i in range(n):
                if i < len(a_list):
                    e = a_list[i]
                else:
                    e = b_list[i]
                new.add_edge(e.tail, e.head, e.weight)
        # b 里独有的边
        for k, b_list in b_groups.items():
            if k in a_groups:
                continue
            for e in b_list:
                new.add_edge(e.tail, e.head, e.weight)
        return new

    def intersection(self, other):
        # 交：只留两边都有的顶点和边；重边取两边里少的
        if not self._can_merge(other, "交"):
            return None
        new = self._new_graph()
        for v in self.vertex:
            if v in other.vertex:
                new.add_vertex(v)

        a_groups = {}
        for e in self.edges.values():
            k = self._edge_key(e)
            a_groups.setdefault(k, []).append(e)
        b_groups = {}
        for e in other.edges.values():
            k = self._edge_key(e)
            b_groups.setdefault(k, []).append(e)

        for k, a_list in a_groups.items():
            b_list = b_groups.get(k, [])
            n = min(len(a_list), len(b_list))
            for i in range(n):
                e = a_list[i]
                new.add_edge(e.tail, e.head, e.weight)
        return new

    # ---------------- 算法：交给对应的图类型类 ----------------

    def _as_algo(self):
        # 顶点重新编号成 1..n，造一个对应的类型类
        names = list(self.vertex)
        forward = {}
        back = {}
        for i, v in enumerate(names):
            forward[v] = i + 1
            back[i + 1] = v
        edges = []
        for e in self.edges.values():
            if self.weighted:
                edges.append((forward[e.tail], forward[e.head], e.weight))
            else:
                edges.append((forward[e.tail], forward[e.head]))
        simple = (not self.allow_self_loop) and (not self.allow_multi_edge)
        if self.directed:
            if self.weighted:
                if simple:
                    cls = DirectedWeightedSimpleGraph
                else:
                    cls = DirectedWeightedMultiGraph
            else:
                if simple:
                    cls = DirectedUnweightedSimpleGraph
                else:
                    cls = DirectedUnweightedMultiGraph
        else:
            if self.weighted:
                if simple:
                    cls = UndirectedWeightedSimpleGraph
                else:
                    cls = UndirectedWeightedMultiGraph
            else:
                if simple:
                    cls = UndirectedUnweightedSimpleGraph
                else:
                    cls = UndirectedUnweightedMultiGraph
        return cls(len(names), edges), back, forward

    def _from_algo(self, sub, back):
        new = self._new_graph()
        for v in sub.vertex:
            new.add_vertex(back[v])
        for e in sub.edges:
            if self.weighted:
                new.add_edge(back[e[0]], back[e[1]], e[2])
            else:
                new.add_edge(back[e[0]], back[e[1]])
        return new

    def prim(self):
        algo, back, forward = self._as_algo()
        sub = algo.prim()
        if sub is None:
            return None
        return self._from_algo(sub, back)

    def kruskal(self):
        algo, back, forward = self._as_algo()
        sub = algo.kruskal()
        if sub is None:
            return None
        return self._from_algo(sub, back)

    def strong_orientation(self):
        algo, back, forward = self._as_algo()
        sub = algo.strong_orientation()
        if sub is None:
            return None
        new = Graph(self.weighted, True,
                    self.allow_self_loop, self.allow_multi_edge)
        for v in sub.vertex:
            new.add_vertex(back[v])
        for e in sub.edges:
            if self.weighted:
                new.add_edge(back[e[0]], back[e[1]], e[2])
            else:
                new.add_edge(back[e[0]], back[e[1]])
        return new

    def strongly_connected_components(self):
        algo, back, forward = self._as_algo()
        comps = algo.strongly_connected_components()
        if comps is None:
            return None
        result = []
        for comp in comps:
            old = []
            for v in comp:
                old.append(back[v])
            result.append(old)
        return result

    def components(self):
        algo, back, forward = self._as_algo()
        comps = algo.components()
        if comps is None:
            return None
        mins = []
        for comp in comps:
            small = back[comp[0]]
            for v in comp[1:]:
                if back[v] < small:
                    small = back[v]
            mins.append(small)
        mins.sort()
        print(len(mins))
        print(*mins)
        return mins

    def cut_vertices(self):
        algo, back, forward = self._as_algo()
        ans = algo.cut_vertices()
        if ans is None:
            return None
        old = []
        for v in ans:
            old.append(back[v])
        return old

    def blocks(self):
        algo, back, forward = self._as_algo()
        ans = algo.blocks()
        if ans is None:
            return None
        result = []
        for b in ans:
            result.append(self._from_algo(b, back))
        return result

    def is_bipartite(self):
        algo, back, forward = self._as_algo()
        return algo.is_bipartite()

    def is_eulerian(self):
        algo, back, forward = self._as_algo()
        return algo.is_eulerian()

    def euler_trail(self):
        algo, back, forward = self._as_algo()
        path = algo.euler_trail()
        if path is None:
            return None
        ans = []
        for v in path:
            ans.append(back[v])
        return ans

    def maximum_matching(self):
        algo, back, forward = self._as_algo()
        return algo.maximum_matching()

    def bipartite_matching(self):
        algo, back, forward = self._as_algo()
        return algo.bipartite_matching()

    def maximum_matching_edges(self):
        algo, back, forward = self._as_algo()
        res = algo.maximum_matching_edges()
        if res is None:
            return None
        return [(back[u], back[v]) for u, v in res]

    def maximal_matching(self):
        algo, back, forward = self._as_algo()
        sub = algo.maximal_matching()
        if sub is None:
            return None
        return self._from_algo(sub, back)

    def minimum_edge_cover(self):
        algo, back, forward = self._as_algo()
        sub = algo.minimum_edge_cover()
        if sub is None:
            return None
        return self._from_algo(sub, back)

    def edge_coloring(self):
        algo, back, forward = self._as_algo()
        return algo.edge_coloring()

    def is_planar(self):
        algo, back, forward = self._as_algo()
        return algo.is_planar()

    def bridges(self):
        algo, back, forward = self._as_algo()
        res = algo.bridges()
        if res is None:
            return None
        return [(back[u], back[v]) for u, v in res]

    def is_tree(self):
        algo, back, forward = self._as_algo()
        return algo.is_tree()

    def is_forest(self):
        algo, back, forward = self._as_algo()
        return algo.is_forest()

    def distance_matrix(self):
        algo, back, forward = self._as_algo()
        mat = algo.distance_matrix()
        if mat is None:
            return None
        ans = {}
        for u, row in mat.items():
            old = {}
            for v, d in row.items():
                old[back[v]] = d
            ans[back[u]] = old
        return ans

    def eccentricity(self, v):
        if v not in self.vertex:
            print("顶点 %s 不在图里" % v)
            return None
        algo, back, forward = self._as_algo()
        return algo.eccentricity(forward[v])

    def radius(self):
        algo, back, forward = self._as_algo()
        return algo.radius()

    def diameter(self):
        algo, back, forward = self._as_algo()
        return algo.diameter()

    def center(self):
        algo, back, forward = self._as_algo()
        res = algo.center()
        if res is None:
            return None
        return [back[v] for v in res]

    def dfs_tree(self, root):
        if root not in self.vertex:
            print("顶点 %s 不在图里" % root)
            return None
        algo, back, forward = self._as_algo()
        sub = algo.dfs_tree(forward[root])
        if sub is None:
            return None
        return self._from_algo(sub, back)

    def bfs_tree(self, root):
        if root not in self.vertex:
            print("顶点 %s 不在图里" % root)
            return None
        algo, back, forward = self._as_algo()
        sub = algo.bfs_tree(forward[root])
        if sub is None:
            return None
        return self._from_algo(sub, back)

    def dfs_path(self, a, b):
        if a not in self.vertex or b not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (a, b))
            return None
        algo, back, forward = self._as_algo()
        sub = algo.dfs_path(forward[a], forward[b])
        if sub is None:
            return None
        return self._from_algo(sub, back)

    def shortest_distance(self, a, b):
        if a not in self.vertex or b not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (a, b))
            return None
        algo, back, forward = self._as_algo()
        return algo.shortest_distance(forward[a], forward[b])

    def dijkstra(self, source):
        if source not in self.vertex:
            print("顶点 %s 不在图里" % source)
            return None
        algo, back, forward = self._as_algo()
        d = algo.dijkstra(forward[source])
        if d is None:
            return None
        ans = {}
        for v, dist in d.items():
            ans[back[v]] = dist
        return ans

    def shortest_distances(self, source):
        if source not in self.vertex:
            print("顶点 %s 不在图里" % source)
            return None
        algo, back, forward = self._as_algo()
        d = algo.shortest_distances(forward[source])
        if d is None:
            return None
        ans = {}
        for v, dist in d.items():
            ans[back[v]] = dist
        return ans

    def all_pairs_shortest_distances(self):
        algo, back, forward = self._as_algo()
        d = algo.all_pairs_shortest_distances()
        if d is None:
            return None
        ans = {}
        for u, row in d.items():
            old_row = {}
            for v, dist in row.items():
                old_row[back[v]] = dist
            ans[back[u]] = old_row
        return ans

    def max_flow(self, source, sink):
        if source not in self.vertex or sink not in self.vertex:
            print("顶点 %s 或 %s 不在图里" % (source, sink))
            return None
        algo, back, forward = self._as_algo()
        return algo.max_flow(forward[source], forward[sink])

    def bfs_distance(self, a, b):
        return self.shortest_distance(a, b)

    def __repr__(self):
        return "Graph(%d 个点, %d 条边)" % (len(self.vertex), len(self.edges))
