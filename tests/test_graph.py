# mygraph 的测试
# 跑法：python3 -m unittest discover -s tests -t .
# 出错时现在不抛异常了，改成 print 一句提示 + 返回 None/False
import contextlib
import io
import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from mygraph import (  # noqa: E402
    DirectedUnweightedMultiGraph,
    DirectedUnweightedSimpleGraph,
    DirectedWeightedMultiGraph,
    DirectedWeightedSimpleGraph,
    Edge,
    Graph,
    UndirectedUnweightedMultiGraph,
    UndirectedUnweightedSimpleGraph,
    UndirectedWeightedMultiGraph,
    UndirectedWeightedSimpleGraph,
)


def make_graph(vertices, edges, weighted=False, directed=False,
               allow_self_loop=True, allow_multi_edge=True):
    g = Graph(weighted, directed, allow_self_loop, allow_multi_edge)
    for v in vertices:
        g.add_vertex(v)
    for e in edges:
        g.add_edge(*e)
    return g


def edge_pairs(g):
    return [(e.tail, e.head, e.weight) for e in g.list_edges()]


def run_quiet(func, *args, **kwargs):
    # 把函数跑一遍，同时把 print 的东西抓下来
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        result = func(*args, **kwargs)
    return result, out.getvalue()


def sub_neighbors(sub, u):
    for e in sub.list_edges():
        if e.tail == u:
            yield e, e.head
        elif not sub.directed and e.head == u:
            yield e, e.tail


def path_edge_count(sub, a, b):
    # 在子图里数一数 a 到 b 那条路用了几条边
    if a == b:
        return 0
    visited = {a}
    parent_edge = {}
    stack = [a]
    while len(stack) > 0:
        u = stack.pop()
        if u == b:
            break
        for e, nxt in sub_neighbors(sub, u):
            if nxt in visited:
                continue
            visited.add(nxt)
            parent_edge[nxt] = e
            stack.append(nxt)
    if b not in parent_edge:
        return None
    cnt = 0
    cur = b
    while cur != a:
        e = parent_edge[cur]
        cnt += 1
        cur = e.tail if e.head == cur else e.head
    return cnt


def assert_path_subgraph(tc, original, sub, a, b):
    # 子图得是原图里的一条 a 到 b 的简单路，不能偷偷带旁支
    tc.assertIsNotNone(sub)
    tc.assertIn(a, sub)
    tc.assertIn(b, sub)
    tc.assertEqual(sub.edge_count(), sub.vertex_count() - 1)
    for e in sub.list_edges():
        tc.assertTrue(original.has_edge(e.tail, e.head),
                      "子图里的边 %s 不在原图" % e)
    tc.assertEqual(path_edge_count(sub, a, b), sub.edge_count())
    tc.assertEqual(sub.directed, original.directed)
    tc.assertEqual(sub.weighted, original.weighted)


def check_euler_trail(tc, g, path):
    # 欧拉迹：相邻两步都得有边，每条边正好用一次
    tc.assertIsNotNone(path)
    edges = g.list_edges()
    if len(edges) == 0:
        tc.assertEqual(path, [])
        return
    tc.assertEqual(len(path), len(edges) + 1)
    used = []
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        tc.assertTrue(g.has_edge(u, v),
                      "欧拉迹里 %s 到 %s 没有边" % (u, v))
        used.append(tuple(sorted((u, v))))
    want = [tuple(sorted((e.tail, e.head))) for e in edges]
    tc.assertEqual(sorted(used), sorted(want))


def check_blocks(tc, g, result):
    # 每个块都是原图的子图，每条非自环边正好属于一个块
    total = []
    for b in result:
        tc.assertGreater(b.edge_count(), 0)
        for e in b.list_edges():
            tc.assertTrue(g.has_edge(e.tail, e.head))
            total.append(tuple(sorted((e.tail, e.head))))
    want = [tuple(sorted((e.tail, e.head))) for e in g.list_edges()
            if e.tail != e.head]
    tc.assertEqual(sorted(total), sorted(want))


def block_vertex_sets(result):
    ans = []
    for b in result:
        ans.append(tuple(sorted(b.vertices())))
    ans.sort()
    return ans


def mst_weight(g):
    total = 0
    for e in g.list_edges():
        if e.weight is None:
            total += 1
        else:
            total += e.weight
    return total


def is_strongly_connected(g):
    vs = g.vertices()
    if len(vs) <= 1:
        return True
    for s in vs:
        seen = set()
        seen.add(s)
        stack = [s]
        while len(stack) > 0:
            u = stack.pop()
            for e in g.list_edges():
                if e.tail == u and e.head not in seen:
                    seen.add(e.head)
                    stack.append(e.head)
        if len(seen) != len(vs):
            return False
    return True


def sorted_comps(comps):
    out = []
    for c in comps:
        out.append(sorted(c))
    out.sort()
    return out


def check_edge_coloring(tc, g, colors):
    edges = g.list_edges()
    tc.assertEqual(len(colors), len(edges))
    by_color = {}
    for i, e in enumerate(edges):
        by_color.setdefault(colors[i], []).append(e)
    for c, es in by_color.items():
        used = set()
        for e in es:
            tc.assertNotIn(e.tail, used)
            tc.assertNotIn(e.head, used)
            used.add(e.tail)
            used.add(e.head)
    max_deg = max(g.degree(v) for v in g.vertices())
    tc.assertLessEqual(max(colors), max_deg + 1)
    tc.assertGreaterEqual(max(colors), max_deg)


class TestConstruct(unittest.TestCase):
    def test_defaults(self):
        g = Graph()
        self.assertFalse(g.weighted)
        self.assertFalse(g.directed)
        self.assertTrue(g.allow_self_loop)
        self.assertTrue(g.allow_multi_edge)
        self.assertEqual(g.vertex_count(), 0)
        self.assertEqual(g.edge_count(), 0)
        self.assertEqual(len(g), 0)

    def test_custom_flags(self):
        g = Graph(True, True, False, False)
        self.assertTrue(g.weighted)
        self.assertTrue(g.directed)
        self.assertFalse(g.allow_self_loop)
        self.assertFalse(g.allow_multi_edge)

    def test_repr(self):
        g = make_graph([0, 1], [(0, 1)])
        text = repr(g)
        self.assertIn("2 个点", text)
        self.assertIn("1 条边", text)


class TestVertices(unittest.TestCase):
    def test_add_and_order(self):
        g = Graph()
        g.add_vertex(5)
        g.add_vertex(2)
        g.add_vertex(9)
        self.assertEqual(g.vertices(), [5, 2, 9])
        self.assertEqual(len(g), 3)
        self.assertIn(5, g)
        self.assertNotIn(7, g)

    def test_duplicate_vertex(self):
        g = Graph()
        g.add_vertex(1)
        ok, msg = run_quiet(g.add_vertex, 1)
        self.assertFalse(ok)
        self.assertIn("已经在图里", msg)
        self.assertEqual(g.vertex_count(), 1)

    def test_remove_last_vertex(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        removed = g.remove_last_vertex()
        self.assertEqual(removed, 2)
        self.assertEqual(g.vertices(), [0, 1])
        self.assertEqual(g.edge_count(), 1)
        self.assertFalse(g.has_edge(1, 2))

    def test_remove_last_vertex_removes_self_loop(self):
        g = make_graph([0, 1], [(1, 1), (0, 1)])
        g.remove_last_vertex()
        self.assertEqual(g.vertices(), [0])
        self.assertEqual(g.edge_count(), 0)

    def test_remove_last_vertex_empty(self):
        g = Graph()
        result, msg = run_quiet(g.remove_last_vertex)
        self.assertIsNone(result)
        self.assertIn("图是空的", msg)

    def test_edge_ids_not_reused_after_vertex_removal(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        first = g.list_edges()[0].id
        g.remove_last_vertex()
        g.add_vertex(3)
        g.add_edge(0, 3)
        new_edge = g.list_edges()[-1]
        self.assertGreater(new_edge.id, first)


class TestEdges(unittest.TestCase):
    def test_unweighted_ignores_weight(self):
        g = make_graph([0, 1], [], weighted=False)
        edge = g.add_edge(0, 1, 99)
        self.assertEqual(edge.weight, None)
        self.assertIsNone(g.list_edges()[0].weight)

    def test_weighted_defaults_to_one(self):
        g = make_graph([0, 1], [], weighted=True)
        edge = g.add_edge(0, 1)
        self.assertEqual(edge.weight, 1)

    def test_weighted_explicit_weight(self):
        g = make_graph([0, 1], [], weighted=True)
        edge = g.add_edge(0, 1, 2.5)
        self.assertEqual(edge.weight, 2.5)

    def test_endpoint_missing_does_nothing(self):
        g = make_graph([0, 1], [])
        edge, msg = run_quiet(g.add_edge, 0, 7)
        self.assertIsNone(edge)
        self.assertEqual(msg, "")      # 这个情况按要求就是啥也不干
        self.assertEqual(g.edge_count(), 0)

    def test_self_loop_allowed(self):
        g = make_graph([0], [(0, 0)])
        self.assertEqual(g.edge_count(), 1)

    def test_self_loop_forbidden(self):
        g = make_graph([0], [], allow_self_loop=False)
        edge, msg = run_quiet(g.add_edge, 0, 0)
        self.assertIsNone(edge)
        self.assertIn("不允许自环", msg)
        self.assertEqual(g.edge_count(), 0)

    def test_multi_edge_allowed(self):
        g = make_graph([0, 1], [(0, 1), (0, 1)])
        self.assertEqual(g.edge_count(), 2)

    def test_multi_edge_forbidden(self):
        g = make_graph([0, 1], [(0, 1)], allow_multi_edge=False)
        edge, msg = run_quiet(g.add_edge, 0, 1)
        self.assertIsNone(edge)
        self.assertIn("不允许重边", msg)
        self.assertEqual(g.edge_count(), 1)

    def test_multi_edge_forbidden_undirected_reverse(self):
        g = make_graph([0, 1], [(0, 1)], allow_multi_edge=False)
        edge, msg = run_quiet(g.add_edge, 1, 0)
        self.assertIsNone(edge)
        self.assertIn("不允许重边", msg)

    def test_multi_edge_forbidden_allows_opposite_directed(self):
        g = make_graph([0, 1], [(0, 1)], directed=True,
                       allow_multi_edge=False)
        g.add_edge(1, 0)
        self.assertEqual(g.edge_count(), 2)

    def test_list_edges(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)], weighted=True)
        self.assertEqual(edge_pairs(g), [(0, 1, 1), (1, 2, 1)])
        self.assertTrue(all(isinstance(e, Edge) for e in g.list_edges()))

    def test_remove_edge(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        target = g.list_edges()[0]
        removed = g.remove_edge(target.id)
        self.assertEqual(removed, target)
        self.assertEqual(edge_pairs(g), [(1, 2, None)])
        self.assertFalse(g.has_edge(0, 1))

    def test_remove_self_loop_undirected(self):
        g = make_graph([0, 1], [(0, 0), (0, 1)])
        g.remove_edge(g.list_edges()[0].id)
        self.assertEqual(g.edge_count(), 1)

    def test_remove_edge_missing(self):
        g = make_graph([0, 1], [(0, 1)])
        removed, msg = run_quiet(g.remove_edge, 12345)
        self.assertIsNone(removed)
        self.assertIn("不存在", msg)

    def test_get_edge(self):
        g = make_graph([0, 1], [(0, 1)])
        eid = g.list_edges()[0].id
        self.assertEqual(g.get_edge(eid).head, 1)
        missing, msg = run_quiet(g.get_edge, 999)
        self.assertIsNone(missing)
        self.assertIn("不存在", msg)

    def test_has_edge(self):
        g = make_graph([0, 1, 2], [(0, 1), (0, 1)])
        self.assertTrue(g.has_edge(0, 1))
        self.assertTrue(g.has_edge(1, 0))
        self.assertFalse(g.has_edge(1, 2))

    def test_has_edge_directed(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        self.assertTrue(g.has_edge(0, 1))
        self.assertFalse(g.has_edge(1, 0))


class TestDegree(unittest.TestCase):
    def test_undirected_path(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(g.degree(0), 1)
        self.assertEqual(g.degree(1), 2)
        self.assertEqual(g.degree(2), 1)

    def test_undirected_self_loop_counts_twice(self):
        g = make_graph([0, 1], [(0, 0), (0, 1)])
        self.assertEqual(g.degree(0), 3)
        self.assertEqual(g.degree(1), 1)

    def test_undirected_mode_ignored(self):
        g = make_graph([0, 1], [(0, 1)])
        self.assertEqual(g.degree(0, "in"), 1)
        self.assertEqual(g.degree(0, "out"), 1)

    def test_directed_in_out_total(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (0, 2)], directed=True)
        self.assertEqual(g.degree(0, "out"), 2)
        self.assertEqual(g.degree(0, "in"), 0)
        self.assertEqual(g.degree(0, "total"), 2)
        self.assertEqual(g.degree(2, "in"), 2)
        self.assertEqual(g.degree(2, "out"), 0)
        self.assertEqual(g.degree(2, "total"), 2)

    def test_directed_self_loop(self):
        g = make_graph([0], [(0, 0)], directed=True)
        self.assertEqual(g.degree(0, "in"), 1)
        self.assertEqual(g.degree(0, "out"), 1)
        self.assertEqual(g.degree(0, "total"), 2)

    def test_degree_missing_vertex(self):
        g = make_graph([0], [])
        result, msg = run_quiet(g.degree, 9)
        self.assertIsNone(result)
        self.assertIn("不在图里", msg)

    def test_degree_bad_mode(self):
        g = make_graph([0], [])
        result, msg = run_quiet(g.degree, 0, "sideways")
        self.assertIsNone(result)
        self.assertIn("mode 只能", msg)


class TestInducedSubgraph(unittest.TestCase):
    def test_vertex_induced(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 3), (0, 3)])
        sub = g.induced_subgraph([0, 1, 2])
        self.assertEqual(sub.vertices(), [0, 1, 2])
        self.assertEqual(sorted(edge_pairs(sub)),
                         sorted([(0, 1, None), (1, 2, None)]))
        self.assertEqual(g.vertex_count(), 4)
        self.assertEqual(g.edge_count(), 4)

    def test_vertex_induced_keeps_internal_parallel_edges(self):
        g = make_graph([0, 1, 2], [(0, 1), (0, 1), (1, 2)])
        sub = g.induced_subgraph({0, 1})
        self.assertEqual(sub.edge_count(), 2)
        self.assertEqual(sub.vertex_count(), 2)

    def test_vertex_induced_inherits_flags(self):
        g = make_graph([0, 1], [(0, 1)], weighted=True, directed=True,
                       allow_self_loop=False, allow_multi_edge=False)
        sub = g.induced_subgraph([0, 1])
        self.assertTrue(sub.weighted)
        self.assertTrue(sub.directed)
        self.assertFalse(sub.allow_self_loop)
        self.assertFalse(sub.allow_multi_edge)

    def test_vertex_induced_self_loop(self):
        g = make_graph([0, 1], [(0, 0), (0, 1)])
        sub = g.induced_subgraph([0, 1])
        self.assertEqual(sub.edge_count(), 2)

    def test_vertex_induced_missing_vertex(self):
        g = make_graph([0, 1], [(0, 1)])
        sub, msg = run_quiet(g.induced_subgraph, [0, 5])
        self.assertIsNone(sub)
        self.assertIn("点导出子图失败", msg)

    def test_vertex_induced_isolated_vertex(self):
        g = make_graph([0, 1], [(0, 1)])
        sub = g.induced_subgraph([0])
        self.assertEqual(sub.vertices(), [0])
        self.assertEqual(sub.edge_count(), 0)

    def test_vertex_induced_empty(self):
        g = make_graph([0, 1], [(0, 1)])
        sub = g.induced_subgraph([])
        self.assertEqual(sub.vertex_count(), 0)
        self.assertEqual(sub.edge_count(), 0)

    def test_edge_induced_directed(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 3)],
                       directed=True)
        sub = g.edge_induced_subgraph([(0, 1), (2, 3)])
        self.assertEqual(sorted(sub.vertices()), [0, 1, 2, 3])
        self.assertEqual(sorted(edge_pairs(sub)),
                         sorted([(0, 1, None), (2, 3, None)]))

    def test_edge_induced_undirected_reverse(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        sub = g.edge_induced_subgraph([(1, 0)])
        self.assertEqual(sub.edge_count(), 1)
        self.assertEqual(sorted(sub.vertices()), [0, 1])

    def test_edge_induced_multi_edges_all_included(self):
        g = make_graph([0, 1, 2], [(0, 1), (0, 1), (0, 1), (1, 2)])
        sub = g.edge_induced_subgraph([(0, 1)])
        self.assertEqual(sub.edge_count(), 3)
        self.assertEqual(sorted(sub.vertices()), [0, 1])

    def test_edge_induced_duplicate_pairs(self):
        g = make_graph([0, 1], [(0, 1), (0, 1)])
        sub = g.edge_induced_subgraph([(0, 1), (0, 1)])
        self.assertEqual(sub.edge_count(), 2)

    def test_edge_induced_undirected_duplicate_reverse_pair(self):
        g = make_graph([0, 1], [(0, 1), (0, 1)])
        sub = g.edge_induced_subgraph([(0, 1), (1, 0)])
        self.assertEqual(sub.edge_count(), 2)

    def test_edge_induced_accepts_edge_objects(self):
        g = make_graph([0, 1], [(0, 1)])
        sub = g.edge_induced_subgraph(g.list_edges())
        self.assertEqual(sub.edge_count(), 1)

    def test_edge_induced_missing_edge(self):
        # 有向图方向反了，这条边就算不存在
        g = make_graph([0, 1], [(0, 1)], directed=True)
        sub, msg = run_quiet(g.edge_induced_subgraph, [(1, 0)])
        self.assertIsNone(sub)
        self.assertIn("不存在", msg)

    def test_edge_induced_missing_vertex(self):
        g = make_graph([0, 1], [(0, 1)])
        sub, msg = run_quiet(g.edge_induced_subgraph, [(0, 9)])
        self.assertIsNone(sub)
        self.assertIn("不在图里", msg)

    def test_edge_induced_bad_item(self):
        # 42、dict、字符串都不能被当成边对
        g = make_graph([0, 1], [(0, 1)])
        for bad in [42, {0: 0, 1: 1}, "01"]:
            sub, msg = run_quiet(g.edge_induced_subgraph, [bad])
            self.assertIsNone(sub)
            self.assertIn("格式不对", msg)

    def test_edge_induced_empty(self):
        g = make_graph([0, 1], [(0, 1)])
        sub = g.edge_induced_subgraph([])
        self.assertEqual(sub.vertex_count(), 0)
        self.assertEqual(sub.edge_count(), 0)

    def test_edge_induced_inherits_flags(self):
        g = make_graph([0, 1], [(0, 1)], weighted=True, directed=True,
                       allow_self_loop=False)
        sub = g.edge_induced_subgraph([(0, 1)])
        self.assertTrue(sub.weighted)
        self.assertTrue(sub.directed)
        self.assertFalse(sub.allow_self_loop)

    def test_subgraph_is_independent(self):
        g = make_graph([0, 1], [(0, 1)])
        sub = g.induced_subgraph([0, 1])
        sub.remove_edge(sub.list_edges()[0].id)
        self.assertEqual(sub.edge_count(), 0)
        self.assertEqual(g.edge_count(), 1)


class TestDfsPath(unittest.TestCase):
    def test_undirected_path(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 3), (0, 3)])
        sub = g.dfs_path(0, 3)
        assert_path_subgraph(self, g, sub, 0, 3)

    def test_undirected_unreachable(self):
        g = make_graph([0, 1, 2], [(0, 1)])
        sub, msg = run_quiet(g.dfs_path, 0, 2)
        self.assertIsNone(sub)
        self.assertIn("没有路", msg)

    def test_directed_follows_direction(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)], directed=True)
        sub = g.dfs_path(0, 2)
        assert_path_subgraph(self, g, sub, 0, 2)
        back, msg = run_quiet(g.dfs_path, 2, 0)
        self.assertIsNone(back)
        self.assertIn("没有路", msg)

    def test_directed_ignores_reverse_edge(self):
        g = make_graph([0, 1], [(1, 0)], directed=True)
        sub, msg = run_quiet(g.dfs_path, 0, 1)
        self.assertIsNone(sub)
        self.assertIn("没有路", msg)

    def test_same_vertex(self):
        g = make_graph([0, 1], [(0, 1)])
        sub = g.dfs_path(0, 0)
        self.assertEqual(sub.vertices(), [0])
        self.assertEqual(sub.edge_count(), 0)

    def test_missing_vertex(self):
        g = make_graph([0, 1], [(0, 1)])
        sub, msg = run_quiet(g.dfs_path, 0, 9)
        self.assertIsNone(sub)
        self.assertIn("不在图里", msg)

    def test_path_uses_only_path_edges(self):
        # 三角形 0-1-2-0：路最多两条边，不能把第三条当旁支塞进来
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (0, 2)])
        sub = g.dfs_path(0, 2)
        assert_path_subgraph(self, g, sub, 0, 2)
        self.assertLessEqual(sub.edge_count(), 2)

    def test_path_with_side_branch_not_included(self):
        # 0-1-2 是路，另有一条 1-3 挂在中间，子图不能把 1-3 带上
        g = make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (1, 3)])
        sub = g.dfs_path(0, 2)
        assert_path_subgraph(self, g, sub, 0, 2)
        self.assertFalse(sub.has_edge(1, 3))
        self.assertNotIn(3, sub)

    def test_weighted_path_keeps_weights(self):
        g = make_graph([0, 1, 2], [(0, 1, 4), (1, 2, 6)], weighted=True)
        sub = g.dfs_path(0, 2)
        self.assertEqual(sorted(edge_pairs(sub)),
                         sorted([(0, 1, 4), (1, 2, 6)]))

    def test_parallel_edges(self):
        g = make_graph([0, 1], [(0, 1), (0, 1)])
        sub = g.dfs_path(0, 1)
        self.assertEqual(sub.edge_count(), 1)

    def test_self_loop_does_not_break_path(self):
        g = make_graph([0, 1, 2], [(0, 0), (0, 1), (1, 2)])
        sub = g.dfs_path(0, 2)
        assert_path_subgraph(self, g, sub, 0, 2)
        self.assertFalse(sub.has_edge(0, 0))


class TestComponents(unittest.TestCase):
    def test_three_components(self):
        g = make_graph([0, 1, 2, 3, 4, 5],
                       [(0, 1), (1, 2), (3, 4)])
        mins, out = run_quiet(g.components)
        self.assertEqual(mins, [0, 3, 5])
        self.assertEqual(out, "3\n0 3 5\n")

    def test_all_connected(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        mins, out = run_quiet(g.components)
        self.assertEqual(mins, [0])
        self.assertEqual(out, "1\n0\n")

    def test_empty_graph(self):
        g = Graph()
        mins, out = run_quiet(g.components)
        self.assertEqual(mins, [])
        self.assertEqual(out, "0\n\n")

    def test_isolated_vertices(self):
        g = make_graph([0, 1, 2], [])
        mins, out = run_quiet(g.components)
        self.assertEqual(mins, [0, 1, 2])
        self.assertEqual(out, "3\n0 1 2\n")

    def test_self_loop_and_multi_edge(self):
        g = make_graph([0, 1, 2], [(0, 0), (0, 1), (0, 1)])
        mins, out = run_quiet(g.components)
        self.assertEqual(mins, [0, 2])
        self.assertEqual(out, "2\n0 2\n")

    def test_min_is_smallest_id_not_add_order(self):
        g = Graph()
        for v in [5, 2, 0]:
            g.add_vertex(v)
        g.add_edge(5, 2)
        mins, out = run_quiet(g.components)
        self.assertEqual(mins, [0, 2])
        self.assertEqual(out, "2\n0 2\n")

    def test_weighted_undirected(self):
        g = make_graph([0, 1, 2], [(0, 1, 7)], weighted=True)
        mins, out = run_quiet(g.components)
        self.assertEqual(mins, [0, 2])
        self.assertEqual(out, "2\n0 2\n")

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        mins, out = run_quiet(g.components)
        self.assertIsNone(mins)
        self.assertIn("有向图", out)


class TestCutVertices(unittest.TestCase):
    def test_path(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(g.cut_vertices(), [1])

    def test_triangle_no_cut(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        self.assertEqual(g.cut_vertices(), [])

    def test_star(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (0, 2), (0, 3)])
        self.assertEqual(g.cut_vertices(), [0])

    def test_two_triangles_joined(self):
        # 两个三角形用 2-3 这条边连起来，2 和 3 都是割点
        g = make_graph([0, 1, 2, 3, 4, 5],
                       [(0, 1), (1, 2), (2, 0), (2, 3),
                        (3, 4), (4, 5), (5, 3)])
        self.assertEqual(g.cut_vertices(), [2, 3])

    def test_disconnected_path_and_triangle(self):
        g = make_graph([0, 1, 2, 3, 4, 5],
                       [(0, 1), (1, 2), (3, 4), (4, 5), (5, 3)])
        self.assertEqual(g.cut_vertices(), [1])

    def test_isolated_vertices(self):
        g = make_graph([0, 1, 2], [])
        self.assertEqual(g.cut_vertices(), [])

    def test_single_edge(self):
        g = make_graph([0, 1], [(0, 1)])
        self.assertEqual(g.cut_vertices(), [])

    def test_empty_graph(self):
        g = Graph()
        self.assertEqual(g.cut_vertices(), [])

    def test_self_loop_ignored(self):
        g = make_graph([0, 1, 2], [(0, 0), (0, 1), (1, 2)])
        self.assertEqual(g.cut_vertices(), [1])

    def test_multi_edge(self):
        # 0 和 1 之间两条边，再加 1-2；删 1 之后 0 和 2 分开，1 还是割点
        g = make_graph([0, 1, 2], [(0, 1), (0, 1), (1, 2)])
        self.assertEqual(g.cut_vertices(), [1])

    def test_multi_edge_triangle(self):
        # 三角形，0-1 之间有两条边，没有割点
        g = make_graph([0, 1, 2],
                       [(0, 1), (0, 1), (1, 2), (2, 0)])
        self.assertEqual(g.cut_vertices(), [])

    def test_weighted(self):
        g = make_graph([0, 1, 2],
                       [(0, 1, 3), (1, 2, 4)], weighted=True)
        self.assertEqual(g.cut_vertices(), [1])

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        result, msg = run_quiet(g.cut_vertices)
        self.assertIsNone(result)
        self.assertIn("有向图", msg)


class TestBlocks(unittest.TestCase):
    def test_single_edge(self):
        g = make_graph([0, 1], [(0, 1)])
        result = g.blocks()
        self.assertEqual(block_vertex_sets(result), [(0, 1)])
        check_blocks(self, g, result)

    def test_path(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        result = g.blocks()
        self.assertEqual(block_vertex_sets(result), [(0, 1), (1, 2)])
        check_blocks(self, g, result)

    def test_triangle(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        result = g.blocks()
        self.assertEqual(block_vertex_sets(result), [(0, 1, 2)])
        self.assertEqual(result[0].edge_count(), 3)
        check_blocks(self, g, result)

    def test_two_triangles_joined_by_edge(self):
        g = make_graph([0, 1, 2, 3, 4, 5],
                       [(0, 1), (1, 2), (2, 0), (2, 3),
                        (3, 4), (4, 5), (5, 3)])
        result = g.blocks()
        # 桥 2-3 自己也算一个块
        self.assertEqual(block_vertex_sets(result),
                         [(0, 1, 2), (2, 3), (3, 4, 5)])
        check_blocks(self, g, result)

    def test_two_triangles_share_edge(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 2), (2, 0), (2, 3), (3, 0)])
        result = g.blocks()
        self.assertEqual(block_vertex_sets(result), [(0, 1, 2, 3)])
        check_blocks(self, g, result)

    def test_star(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (0, 2), (0, 3)])
        result = g.blocks()
        self.assertEqual(block_vertex_sets(result),
                         [(0, 1), (0, 2), (0, 3)])
        check_blocks(self, g, result)

    def test_disconnected_with_isolated_vertex(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 0)])
        result = g.blocks()
        self.assertEqual(block_vertex_sets(result), [(0, 1, 2)])
        check_blocks(self, g, result)

    def test_isolated_vertices_only(self):
        g = make_graph([0, 1, 2], [])
        self.assertEqual(g.blocks(), [])

    def test_empty_graph(self):
        self.assertEqual(Graph().blocks(), [])

    def test_self_loop_ignored(self):
        g = make_graph([0], [(0, 0)])
        self.assertEqual(g.blocks(), [])

    def test_multi_edge(self):
        g = make_graph([0, 1, 2], [(0, 1), (0, 1), (1, 2)])
        result = g.blocks()
        self.assertEqual(block_vertex_sets(result), [(0, 1), (1, 2)])
        for b in result:
            if sorted(b.vertices()) == [0, 1]:
                self.assertEqual(b.edge_count(), 2)
        check_blocks(self, g, result)

    def test_weighted(self):
        g = make_graph([0, 1, 2],
                       [(0, 1, 3), (1, 2, 4), (2, 0, 5)], weighted=True)
        result = g.blocks()
        self.assertEqual(block_vertex_sets(result), [(0, 1, 2)])
        self.assertEqual(sorted(edge_pairs(result[0])),
                         sorted([(0, 1, 3), (1, 2, 4), (2, 0, 5)]))
        check_blocks(self, g, result)

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        result, msg = run_quiet(g.blocks)
        self.assertIsNone(result)
        self.assertIn("有向图", msg)


class TestBipartite(unittest.TestCase):
    def test_even_cycle(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 2), (2, 3), (3, 0)])
        self.assertTrue(g.is_bipartite())

    def test_odd_cycle(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        self.assertFalse(g.is_bipartite())

    def test_tree(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (0, 2), (2, 3)])
        self.assertTrue(g.is_bipartite())

    def test_disconnected_bipartite(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (2, 3)])
        self.assertTrue(g.is_bipartite())

    def test_disconnected_with_odd_cycle(self):
        g = make_graph([0, 1, 2, 3, 4, 5],
                       [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5)])
        self.assertFalse(g.is_bipartite())

    def test_self_loop(self):
        g = make_graph([0, 1], [(0, 0), (0, 1)])
        self.assertFalse(g.is_bipartite())

    def test_multi_edge(self):
        g = make_graph([0, 1, 2], [(0, 1), (0, 1), (1, 2)])
        self.assertTrue(g.is_bipartite())

    def test_isolated_vertex(self):
        g = make_graph([0, 1, 2], [(0, 1)])
        self.assertTrue(g.is_bipartite())

    def test_empty_graph(self):
        self.assertTrue(Graph().is_bipartite())

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        result, msg = run_quiet(g.is_bipartite)
        self.assertIsNone(result)
        self.assertIn("有向图", msg)


class TestEuler(unittest.TestCase):
    def test_cycle_is_eulerian(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 2), (2, 3), (3, 0)])
        self.assertTrue(g.is_eulerian())
        path = g.euler_trail()
        check_euler_trail(self, g, path)
        self.assertEqual(path[0], 0)
        self.assertEqual(path[-1], 0)

    def test_triangle_is_eulerian(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        self.assertTrue(g.is_eulerian())
        check_euler_trail(self, g, g.euler_trail())

    def test_path_not_eulerian_but_has_trail(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertFalse(g.is_eulerian())
        path = g.euler_trail()
        check_euler_trail(self, g, path)
        self.assertEqual(path, [0, 1, 2])

    def test_star_has_no_trail(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (0, 2), (0, 3)])
        self.assertFalse(g.is_eulerian())
        path, msg = run_quiet(g.euler_trail)
        self.assertIsNone(path)
        self.assertIn("奇度顶点", msg)

    def test_disconnected_two_cycles(self):
        g = make_graph([0, 1, 2, 3, 4, 5],
                       [(0, 1), (1, 2), (2, 0),
                        (3, 4), (4, 5), (5, 3)])
        self.assertFalse(g.is_eulerian())
        path, msg = run_quiet(g.euler_trail)
        self.assertIsNone(path)
        self.assertIn("不连通", msg)

    def test_isolated_vertex_ignored(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 0)])
        self.assertTrue(g.is_eulerian())
        check_euler_trail(self, g, g.euler_trail())

    def test_self_loop(self):
        g = make_graph([0], [(0, 0)])
        self.assertTrue(g.is_eulerian())
        path = g.euler_trail()
        check_euler_trail(self, g, path)
        self.assertEqual(path, [0, 0])

    def test_multi_edge(self):
        g = make_graph([0, 1], [(0, 1), (0, 1)])
        self.assertTrue(g.is_eulerian())
        check_euler_trail(self, g, g.euler_trail())

    def test_empty_graph(self):
        g = Graph()
        self.assertTrue(g.is_eulerian())
        self.assertEqual(g.euler_trail(), [])

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        result, msg = run_quiet(g.is_eulerian)
        self.assertIsNone(result)
        self.assertIn("有向图", msg)
        path, msg = run_quiet(g.euler_trail)
        self.assertIsNone(path)
        self.assertIn("有向图", msg)


class TestMaximumMatching(unittest.TestCase):
    def test_path(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(g.maximum_matching(), 1)

    def test_even_cycle(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 2), (2, 3), (3, 0)])
        self.assertEqual(g.maximum_matching(), 2)

    def test_complete_bipartite_k22(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (0, 3), (2, 1), (2, 3)])
        self.assertEqual(g.maximum_matching(), 2)

    def test_complete_bipartite_k33(self):
        edges = []
        for u in [0, 1, 2]:
            for v in [3, 4, 5]:
                edges.append((u, v))
        g = make_graph([0, 1, 2, 3, 4, 5], edges)
        self.assertEqual(g.maximum_matching(), 3)

    def test_disconnected_edges(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (2, 3)])
        self.assertEqual(g.maximum_matching(), 2)

    def test_star(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (0, 2), (0, 3)])
        self.assertEqual(g.maximum_matching(), 1)

    def test_isolated_vertices(self):
        g = make_graph([0, 1, 2], [])
        self.assertEqual(g.maximum_matching(), 0)

    def test_empty(self):
        self.assertEqual(Graph().maximum_matching(), 0)

    def test_multi_edge(self):
        g = make_graph([0, 1, 2], [(0, 1), (0, 1), (1, 2)])
        self.assertEqual(g.maximum_matching(), 1)

    def test_self_loop_only(self):
        g = make_graph([0, 1], [(0, 0), (1, 1)])
        self.assertEqual(g.maximum_matching(), 0)

    def test_self_loop_with_edge(self):
        # 有自环就不是二分图，走花算法；0-1 能匹配
        g = make_graph([0, 1], [(0, 0), (0, 1)])
        self.assertEqual(g.maximum_matching(), 1)

    def test_odd_cycle(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        self.assertEqual(g.maximum_matching(), 1)

    def test_odd_cycle_with_tail(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 2), (2, 0), (2, 3)])
        self.assertEqual(g.maximum_matching(), 2)

    def test_blossom_five_vertices(self):
        # 三角形 0-1-2 再挂 2-3-4-2
        g = make_graph([0, 1, 2, 3, 4],
                       [(0, 1), (1, 2), (2, 0),
                        (2, 3), (3, 4), (4, 2)])
        self.assertEqual(g.maximum_matching(), 2)

    def test_petersen(self):
        # 彼得森图，10 个点，最大匹配 5
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 4), (4, 0),
            (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
            (5, 7), (7, 9), (9, 6), (6, 8), (8, 5),
        ]
        g = make_graph(list(range(10)), edges)
        self.assertEqual(g.maximum_matching(), 5)

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        result, msg = run_quiet(g.maximum_matching)
        self.assertIsNone(result)
        self.assertIn("有向图", msg)


class TestShortestDistance(unittest.TestCase):
    def test_unweighted_bfs_hops(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 3), (0, 3)])
        self.assertEqual(g.shortest_distance(0, 3), 1)
        self.assertEqual(g.shortest_distance(0, 2), 2)
        self.assertEqual(g.shortest_distance(3, 0), 1)

    def test_bfs_alias(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(g.bfs_distance(0, 2), 2)

    def test_unreachable(self):
        g = make_graph([0, 1, 2], [(0, 1)])
        result, msg = run_quiet(g.shortest_distance, 0, 2)
        self.assertIsNone(result)
        self.assertIn("不可达", msg)

    def test_same_vertex(self):
        g = make_graph([0], [])
        self.assertEqual(g.shortest_distance(0, 0), 0)

    def test_directed_distance(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 3)],
                       directed=True)
        self.assertEqual(g.shortest_distance(0, 3), 3)
        back, msg = run_quiet(g.shortest_distance, 3, 0)
        self.assertIsNone(back)
        self.assertIn("不可达", msg)

    def test_weighted_prefers_cheaper_detour(self):
        # 0->1 直连权 10，绕 0->2->1 是 2，应该取 2
        g = make_graph([0, 1, 2], [(0, 1, 10), (0, 2, 1), (2, 1, 1)],
                       weighted=True, directed=True)
        self.assertEqual(g.shortest_distance(0, 1), 2)

    def test_weighted_undirected(self):
        g = make_graph([0, 1, 2], [(0, 1, 5), (1, 2, 2), (0, 2, 10)],
                       weighted=True)
        self.assertEqual(g.shortest_distance(0, 2), 7)

    def test_weighted_unreachable(self):
        g = make_graph([0, 1, 2], [(0, 1, 3)], weighted=True)
        result, msg = run_quiet(g.shortest_distance, 0, 2)
        self.assertIsNone(result)
        self.assertIn("不可达", msg)

    def test_negative_weight_simple_path(self):
        g = make_graph([0, 1, 2], [(0, 1, -1), (1, 2, 3)],
                       weighted=True, directed=True)
        self.assertEqual(g.shortest_distance(0, 2), 2)

    def test_negative_weight_unreachable(self):
        g = make_graph([0, 1, 2], [(0, 1, -3)], weighted=True)
        result, msg = run_quiet(g.shortest_distance, 0, 2)
        self.assertIsNone(result)
        self.assertIn("不可达", msg)

    def test_negative_cycle_on_path(self):
        # 0 -> 1 <-> 2 有负环，而且负环能走到 b=2
        g = make_graph([0, 1, 2], [(0, 1, -2), (1, 2, -2), (2, 1, -2)],
                       weighted=True, directed=True)
        result, msg = run_quiet(g.shortest_distance, 0, 2)
        self.assertIsNone(result)
        self.assertIn("负环", msg)

    def test_negative_cycle_not_reaching_target(self):
        # 1 <-> 3 是负环，0->2 在另一条分支上，正常返回
        g = make_graph([0, 1, 2, 3],
                       [(0, 1, 1), (1, 3, -5), (3, 1, -5), (0, 2, 2)],
                       weighted=True, directed=True)
        self.assertEqual(g.shortest_distance(0, 2), 2)

    def test_unreachable_negative_cycle_ignored(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1, 5), (2, 3, -1), (3, 2, -1)],
                       weighted=True, directed=True)
        self.assertEqual(g.shortest_distance(0, 1), 5)

    def test_same_vertex_on_negative_cycle(self):
        g = make_graph([0, 1], [(0, 1, -1), (1, 0, -1)],
                       weighted=True, directed=True)
        result, msg = run_quiet(g.shortest_distance, 0, 0)
        self.assertIsNone(result)
        self.assertIn("负环", msg)

    def test_same_vertex_without_negative_cycle(self):
        g = make_graph([0, 1], [(0, 1, 3)], weighted=True)
        self.assertEqual(g.shortest_distance(0, 0), 0)

    def test_undirected_negative_edge_is_negative_cycle(self):
        # 无向图里一条负权边能来回走，本身就是负环
        g = make_graph([0, 1], [(0, 1, -1)], weighted=True)
        result, msg = run_quiet(g.shortest_distance, 0, 1)
        self.assertIsNone(result)
        self.assertIn("负环", msg)

    def test_non_numeric_weight(self):
        g = make_graph([0, 1], [(0, 1, "heavy")], weighted=True)
        result, msg = run_quiet(g.shortest_distance, 0, 1)
        self.assertIsNone(result)
        self.assertIn("不是数字", msg)

    def test_missing_vertex(self):
        g = make_graph([0], [])
        result, msg = run_quiet(g.shortest_distance, 0, 9)
        self.assertIsNone(result)
        self.assertIn("不在图里", msg)


class TestUnionIntersection(unittest.TestCase):
    def test_union_basic(self):
        a = make_graph([0, 1], [(0, 1)])
        b = make_graph([2, 3], [(2, 3)])
        u = a.union(b)
        self.assertEqual(u.vertices(), [0, 1, 2, 3])
        self.assertEqual(u.edge_count(), 2)
        self.assertTrue(u.has_edge(0, 1))
        self.assertTrue(u.has_edge(2, 3))

    def test_union_same_edge_once(self):
        a = make_graph([0, 1], [(0, 1)])
        b = make_graph([0, 1], [(0, 1)])
        u = a.union(b)
        self.assertEqual(u.vertex_count(), 2)
        self.assertEqual(u.edge_count(), 1)

    def test_union_undirected_reverse_same_edge(self):
        a = make_graph([0, 1], [(0, 1)])
        b = make_graph([0, 1], [(1, 0)])
        self.assertEqual(a.union(b).edge_count(), 1)

    def test_union_directed_reverse_two_edges(self):
        a = make_graph([0, 1], [(0, 1)], directed=True)
        b = make_graph([0, 1], [(1, 0)], directed=True)
        u = a.union(b)
        self.assertEqual(u.edge_count(), 2)
        self.assertTrue(u.has_edge(0, 1))
        self.assertTrue(u.has_edge(1, 0))

    def test_union_multi_edge_takes_max(self):
        a = make_graph([0, 1], [(0, 1), (0, 1)])
        b = make_graph([0, 1], [(0, 1)])
        self.assertEqual(a.union(b).edge_count(), 2)

    def test_union_self_loop(self):
        a = make_graph([0], [(0, 0)])
        b = make_graph([0], [])
        u = a.union(b)
        self.assertEqual(u.edge_count(), 1)
        self.assertTrue(u.has_edge(0, 0))

    def test_union_weighted_different_weight_kept(self):
        a = make_graph([0, 1], [(0, 1, 3)], weighted=True)
        b = make_graph([0, 1], [(0, 1, 5)], weighted=True)
        u = a.union(b)
        self.assertEqual(u.edge_count(), 2)
        self.assertEqual(sorted(edge_pairs(u)),
                         sorted([(0, 1, 3), (0, 1, 5)]))

    def test_union_with_self(self):
        a = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        u = a.union(a)
        self.assertEqual(u.vertex_count(), 3)
        self.assertEqual(u.edge_count(), 2)

    def test_intersection_basic(self):
        a = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        b = make_graph([1, 2, 3], [(1, 2), (2, 3)])
        inter = a.intersection(b)
        self.assertEqual(inter.vertices(), [1, 2])
        self.assertEqual(edge_pairs(inter), [(1, 2, None)])

    def test_intersection_multi_edge_takes_min(self):
        a = make_graph([0, 1], [(0, 1), (0, 1)])
        b = make_graph([0, 1], [(0, 1)])
        self.assertEqual(a.intersection(b).edge_count(), 1)

    def test_intersection_undirected_reverse(self):
        a = make_graph([0, 1], [(0, 1)])
        b = make_graph([0, 1], [(1, 0)])
        self.assertEqual(a.intersection(b).edge_count(), 1)

    def test_intersection_directed_reverse_empty(self):
        a = make_graph([0, 1], [(0, 1)], directed=True)
        b = make_graph([0, 1], [(1, 0)], directed=True)
        inter = a.intersection(b)
        self.assertEqual(inter.vertex_count(), 2)
        self.assertEqual(inter.edge_count(), 0)

    def test_intersection_weighted(self):
        a = make_graph([0, 1], [(0, 1, 3)], weighted=True)
        b = make_graph([0, 1], [(0, 1, 3)], weighted=True)
        c = make_graph([0, 1], [(0, 1, 5)], weighted=True)
        self.assertEqual(a.intersection(b).edge_count(), 1)
        self.assertEqual(a.intersection(c).edge_count(), 0)

    def test_intersection_self_loop(self):
        a = make_graph([0, 1], [(0, 0), (0, 1)])
        b = make_graph([0], [(0, 0)])
        inter = a.intersection(b)
        self.assertEqual(inter.vertices(), [0])
        self.assertEqual(inter.edge_count(), 1)
        self.assertTrue(inter.has_edge(0, 0))

    def test_intersection_with_self(self):
        a = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        inter = a.intersection(a)
        self.assertEqual(inter.vertex_count(), 3)
        self.assertEqual(inter.edge_count(), 2)

    def test_type_mismatch_directed(self):
        a = make_graph([0], [])
        b = make_graph([0], [], directed=True)
        result, msg = run_quiet(a.union, b)
        self.assertIsNone(result)
        self.assertIn("类型不一样", msg)
        result, msg = run_quiet(a.intersection, b)
        self.assertIsNone(result)
        self.assertIn("类型不一样", msg)

    def test_type_mismatch_weighted(self):
        a = make_graph([0], [])
        b = make_graph([0], [], weighted=True)
        result, msg = run_quiet(a.union, b)
        self.assertIsNone(result)
        self.assertIn("类型不一样", msg)

    def test_type_mismatch_self_loop(self):
        a = make_graph([0], [])
        b = make_graph([0], [], allow_self_loop=False)
        result, msg = run_quiet(a.intersection, b)
        self.assertIsNone(result)
        self.assertIn("类型不一样", msg)

    def test_type_mismatch_multi_edge(self):
        a = make_graph([0], [])
        b = make_graph([0], [], allow_multi_edge=False)
        result, msg = run_quiet(a.union, b)
        self.assertIsNone(result)
        self.assertIn("类型不一样", msg)

    def test_not_a_graph(self):
        a = make_graph([0], [])
        result, msg = run_quiet(a.union, "不是图")
        self.assertIsNone(result)
        self.assertIn("不是图", msg)

    def test_results_independent(self):
        a = make_graph([0, 1], [(0, 1)])
        b = make_graph([1, 2], [(1, 2)])
        u = a.union(b)
        u.remove_edge(u.list_edges()[0].id)
        self.assertEqual(a.edge_count(), 1)
        self.assertEqual(b.edge_count(), 1)


class TestGraphTypes(unittest.TestCase):
    # 8 个类型类单独用：构造就是 (n, 边集)，顶点 1..n

    def test_undirected_unweighted_simple(self):
        g = UndirectedUnweightedSimpleGraph(3, [(1, 2), (2, 3)])
        self.assertEqual(g.vertices(), [1, 2, 3])
        self.assertEqual(g.shortest_distance(1, 3), 2)
        self.assertEqual(g.dfs_path(1, 3).vertices(), [1, 2, 3])
        self.assertEqual(g.components(), [[1, 2, 3]])
        self.assertEqual(g.cut_vertices(), [2])

    def test_simple_rejects_self_loop_and_multi_edge(self):
        g = UndirectedUnweightedSimpleGraph(2, [(1, 2)])
        ok, msg = run_quiet(g.add_edge, 1, 1)
        self.assertFalse(ok)
        self.assertIn("简单图", msg)
        ok, msg = run_quiet(g.add_edge, 1, 2)
        self.assertFalse(ok)
        self.assertIn("简单图", msg)

    def test_undirected_unweighted_multi(self):
        g = UndirectedUnweightedMultiGraph(2, [(1, 2), (1, 2), (1, 1)])
        self.assertEqual(len(g.list_edges()), 3)
        self.assertEqual(g.maximum_matching(), 1)

    def test_undirected_weighted_simple(self):
        g = UndirectedWeightedSimpleGraph(
            3, [(1, 2, 5), (2, 3, 2), (1, 3, 10)])
        self.assertEqual(g.shortest_distance(1, 3), 7)
        self.assertTrue(g.is_eulerian())
        self.assertEqual(g.euler_trail(), [1, 2, 3, 1])

    def test_undirected_weighted_multi(self):
        g = UndirectedWeightedMultiGraph(
            2, [(1, 2, 3), (1, 2, 4)])
        self.assertEqual(len(g.list_edges()), 2)
        self.assertEqual(g.shortest_distance(1, 2), 3)

    def test_directed_unweighted_simple(self):
        g = DirectedUnweightedSimpleGraph(3, [(1, 2), (2, 3)])
        self.assertEqual(g.shortest_distance(1, 3), 2)
        back, msg = run_quiet(g.shortest_distance, 3, 1)
        self.assertIsNone(back)
        self.assertIn("不可达", msg)

    def test_directed_unweighted_multi(self):
        g = DirectedUnweightedMultiGraph(2, [(1, 2), (1, 2)])
        self.assertEqual(len(g.list_edges()), 2)
        self.assertEqual(g.shortest_distance(1, 2), 1)

    def test_directed_weighted_simple(self):
        g = DirectedWeightedSimpleGraph(
            3, [(1, 2, 4), (1, 3, 1), (3, 2, -2)])
        self.assertEqual(g.shortest_distance(1, 2), -1)

    def test_directed_weighted_multi(self):
        g = DirectedWeightedMultiGraph(
            2, [(1, 2, 1), (1, 2, 2)])
        self.assertEqual(len(g.list_edges()), 2)
        self.assertEqual(g.shortest_distance(1, 2), 1)

    def test_directed_has_no_undirected_algorithms(self):
        g = DirectedUnweightedSimpleGraph(2, [(1, 2)])
        result, msg = run_quiet(g.is_eulerian)
        self.assertIsNone(result)
        self.assertIn("有向图", msg)

    def test_top_graph_maps_vertex_names(self):
        g = Graph()
        for v in ["a", "b", "c"]:
            g.add_vertex(v)
        g.add_edge("a", "b")
        g.add_edge("b", "c")
        self.assertEqual(g.shortest_distance("a", "c"), 2)
        self.assertEqual(g.dfs_path("a", "c").vertices(), ["a", "b", "c"])
        self.assertEqual(g.cut_vertices(), ["b"])

    def test_top_graph_keeps_components_semantics(self):
        g = Graph()
        for v in [5, 2, 0]:
            g.add_vertex(v)
        g.add_edge(5, 2)
        mins, out = run_quiet(g.components)
        self.assertEqual(mins, [0, 2])
        self.assertEqual(out, "2\n0 2\n")


class TestMST(unittest.TestCase):
    def test_kruskal_simple(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1, 1), (1, 2, 2), (2, 3, 3),
                        (0, 3, 4), (0, 2, 5)], weighted=True)
        sub = g.kruskal()
        self.assertEqual(sub.vertex_count(), 4)
        self.assertEqual(sub.edge_count(), 3)
        self.assertEqual(mst_weight(sub), 6)

    def test_prim_simple(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1, 1), (1, 2, 2), (2, 3, 3),
                        (0, 3, 4), (0, 2, 5)], weighted=True)
        sub = g.prim()
        self.assertEqual(sub.edge_count(), 3)
        self.assertEqual(mst_weight(sub), 6)

    def test_prim_and_kruskal_same_weight(self):
        g = make_graph([0, 1, 2, 3, 4],
                       [(0, 1, 4), (0, 2, 1), (2, 1, 1), (1, 3, 2),
                        (2, 4, 7), (3, 4, 3)], weighted=True)
        self.assertEqual(mst_weight(g.prim()), mst_weight(g.kruskal()))

    def test_disconnected_forest(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1, 2), (2, 3, 5)], weighted=True)
        sub = g.kruskal()
        self.assertEqual(sub.vertex_count(), 4)
        self.assertEqual(sub.edge_count(), 2)
        self.assertEqual(mst_weight(sub), 7)

    def test_self_loop_ignored(self):
        g = make_graph([0, 1], [(0, 0, 1), (0, 1, 3)], weighted=True)
        sub = g.kruskal()
        self.assertEqual(sub.edge_count(), 1)
        self.assertEqual(mst_weight(sub), 3)

    def test_multi_edge_takes_min(self):
        g = make_graph([0, 1], [(0, 1, 5), (0, 1, 2)], weighted=True)
        sub = g.kruskal()
        self.assertEqual(sub.edge_count(), 1)
        self.assertEqual(mst_weight(sub), 2)

    def test_unweighted_treated_as_one(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        sub = g.prim()
        self.assertEqual(sub.vertex_count(), 3)
        self.assertEqual(sub.edge_count(), 2)

    def test_empty_graph(self):
        g = Graph()
        sub = g.kruskal()
        self.assertEqual(sub.vertex_count(), 0)
        self.assertEqual(sub.edge_count(), 0)

    def test_isolated_vertices(self):
        g = make_graph([0, 1, 2], [])
        sub = g.prim()
        self.assertEqual(sub.vertex_count(), 3)
        self.assertEqual(sub.edge_count(), 0)

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1, 3)], weighted=True, directed=True)
        sub, msg = run_quiet(g.prim)
        self.assertIsNone(sub)
        self.assertIn("有向图", msg)
        sub, msg = run_quiet(g.kruskal)
        self.assertIsNone(sub)
        self.assertIn("有向图", msg)

    def test_vertex_names_mapped(self):
        g = Graph(weighted=True)
        for v in ["a", "b", "c"]:
            g.add_vertex(v)
        g.add_edge("a", "b", 1)
        g.add_edge("b", "c", 2)
        sub = g.kruskal()
        self.assertEqual(sorted(sub.vertices()), ["a", "b", "c"])
        self.assertEqual(mst_weight(sub), 3)


class TestStrongOrientation(unittest.TestCase):
    def test_triangle(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        d = g.strong_orientation()
        self.assertIsNotNone(d)
        self.assertTrue(d.directed)
        self.assertEqual(d.edge_count(), 3)
        self.assertTrue(is_strongly_connected(d))

    def test_even_cycle(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 2), (2, 3), (3, 0)])
        d = g.strong_orientation()
        self.assertTrue(d.directed)
        self.assertTrue(is_strongly_connected(d))

    def test_bridge_returns_none(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        d, msg = run_quiet(g.strong_orientation)
        self.assertIsNone(d)
        self.assertIn("割边", msg)

    def test_disconnected_returns_none(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (2, 3)])
        d, msg = run_quiet(g.strong_orientation)
        self.assertIsNone(d)
        self.assertIn("不连通", msg)

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        d, msg = run_quiet(g.strong_orientation)
        self.assertIsNone(d)
        self.assertIn("有向图", msg)

    def test_single_vertex(self):
        g = make_graph([0], [])
        d = g.strong_orientation()
        self.assertTrue(d.directed)
        self.assertEqual(d.vertex_count(), 1)
        self.assertEqual(d.edge_count(), 0)

    def test_empty_graph(self):
        g = Graph()
        d = g.strong_orientation()
        self.assertTrue(d.directed)
        self.assertEqual(d.vertex_count(), 0)
        self.assertEqual(d.edge_count(), 0)

    def test_multi_edge(self):
        g = make_graph([0, 1], [(0, 1), (0, 1)])
        d = g.strong_orientation()
        self.assertEqual(d.edge_count(), 2)
        self.assertTrue(is_strongly_connected(d))

    def test_weighted_keeps_weights(self):
        g = make_graph([0, 1, 2],
                       [(0, 1, 3), (1, 2, 4), (2, 0, 5)], weighted=True)
        d = g.strong_orientation()
        self.assertTrue(d.directed)
        self.assertEqual(sorted(e.weight for e in d.list_edges()),
                         [3, 4, 5])
        self.assertTrue(is_strongly_connected(d))

    def test_vertex_names_mapped(self):
        g = Graph()
        for v in ["a", "b", "c"]:
            g.add_vertex(v)
        g.add_edge("a", "b")
        g.add_edge("b", "c")
        g.add_edge("c", "a")
        d = g.strong_orientation()
        self.assertTrue(d.directed)
        self.assertEqual(sorted(d.vertices()), ["a", "b", "c"])
        self.assertTrue(is_strongly_connected(d))


class TestSCC(unittest.TestCase):
    def test_single(self):
        g = make_graph([0], [], directed=True)
        self.assertEqual(g.strongly_connected_components(), [[0]])

    def test_path(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)], directed=True)
        self.assertEqual(
            sorted_comps(g.strongly_connected_components()),
            [[0], [1], [2]])

    def test_cycle(self):
        g = make_graph([0, 1, 2],
                       [(0, 1), (1, 2), (2, 0)], directed=True)
        self.assertEqual(
            sorted_comps(g.strongly_connected_components()),
            [[0, 1, 2]])

    def test_two_cycles(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 0), (2, 3), (3, 2)], directed=True)
        self.assertEqual(
            sorted_comps(g.strongly_connected_components()),
            [[0, 1], [2, 3]])

    def test_self_loop(self):
        g = make_graph([0, 1], [(0, 0), (0, 1)], directed=True)
        self.assertEqual(
            sorted_comps(g.strongly_connected_components()),
            [[0], [1]])

    def test_weighted_ignores_weight(self):
        g = make_graph([0, 1, 2],
                       [(0, 1, 5), (1, 2, 7), (2, 0, 9)],
                       weighted=True, directed=True)
        self.assertEqual(
            sorted_comps(g.strongly_connected_components()),
            [[0, 1, 2]])

    def test_undirected_returns_none(self):
        g = make_graph([0, 1], [(0, 1)])
        result, msg = run_quiet(g.strongly_connected_components)
        self.assertIsNone(result)
        self.assertIn("无向图", msg)

    def test_vertex_names_mapped(self):
        g = Graph(directed=True)
        for v in ["a", "b"]:
            g.add_vertex(v)
        g.add_edge("a", "b")
        g.add_edge("b", "a")
        self.assertEqual(g.strongly_connected_components(),
                         [["a", "b"]])

    def test_empty(self):
        g = Graph(directed=True)
        self.assertEqual(g.strongly_connected_components(), [])


class TestShortestDistances(unittest.TestCase):
    def test_dijkstra_directed(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1, 4), (0, 2, 1), (2, 1, 1), (1, 3, 2)],
                       weighted=True, directed=True)
        d = g.dijkstra(0)
        self.assertEqual(d[0], 0)
        self.assertEqual(d[1], 2)
        self.assertEqual(d[2], 1)
        self.assertEqual(d[3], 4)

    def test_dijkstra_unreachable(self):
        g = make_graph([0, 1, 2],
                       [(0, 1, 3)], weighted=True, directed=True)
        d = g.dijkstra(0)
        self.assertEqual(d[1], 3)
        self.assertIsNone(d[2])

    def test_dijkstra_negative_rejected(self):
        g = make_graph([0, 1], [(0, 1, -1)],
                       weighted=True, directed=True)
        d, msg = run_quiet(g.dijkstra, 0)
        self.assertIsNone(d)
        self.assertIn("负权", msg)

    def test_shortest_distances_unweighted(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 2)], directed=True)
        d = g.shortest_distances(0)
        self.assertEqual(d[0], 0)
        self.assertEqual(d[1], 1)
        self.assertEqual(d[2], 2)
        self.assertIsNone(d[3])

    def test_shortest_distances_bellman_ford(self):
        g = make_graph([0, 1, 2],
                       [(0, 1, 4), (0, 2, 1), (2, 1, -2)],
                       weighted=True, directed=True)
        d = g.shortest_distances(0)
        self.assertEqual(d[1], -1)
        self.assertEqual(d[2], 1)

    def test_shortest_distances_negative_cycle(self):
        g = make_graph([0, 1, 2],
                       [(0, 1, 1), (1, 2, -2), (2, 1, -2)],
                       weighted=True, directed=True)
        d, msg = run_quiet(g.shortest_distances, 0)
        self.assertIsNone(d)
        self.assertIn("负环", msg)

    def test_all_pairs_directed(self):
        g = make_graph([0, 1, 2],
                       [(0, 1, 2), (1, 2, 3), (2, 0, 4)],
                       weighted=True, directed=True)
        d = g.all_pairs_shortest_distances()
        self.assertEqual(d[0][2], 5)
        self.assertEqual(d[2][1], 6)

    def test_all_pairs_undirected(self):
        g = make_graph([0, 1, 2],
                       [(0, 1, 2), (1, 2, 3)], weighted=True)
        d = g.all_pairs_shortest_distances()
        self.assertEqual(d[0][2], 5)
        self.assertEqual(d[2][0], 5)

    def test_all_pairs_unweighted(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        d = g.all_pairs_shortest_distances()
        self.assertEqual(d[0][2], 2)

    def test_all_pairs_negative_cycle(self):
        g = make_graph([0, 1], [(0, 1, -1), (1, 0, -1)],
                       weighted=True, directed=True)
        d, msg = run_quiet(g.all_pairs_shortest_distances)
        self.assertIsNone(d)
        self.assertIn("负环", msg)

    def test_vertex_names_mapped(self):
        g = Graph(weighted=True, directed=True)
        for v in ["a", "b"]:
            g.add_vertex(v)
        g.add_edge("a", "b", 5)
        d = g.shortest_distances("a")
        self.assertEqual(d["a"], 0)
        self.assertEqual(d["b"], 5)
        all_d = g.all_pairs_shortest_distances()
        self.assertEqual(all_d["a"]["b"], 5)
        self.assertIsNone(all_d["b"]["a"])


class TestMaxFlow(unittest.TestCase):
    def test_classic_directed(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1, 3), (0, 2, 2), (1, 2, 1),
                        (1, 3, 2), (2, 3, 3)],
                       weighted=True, directed=True)
        self.assertEqual(g.max_flow(0, 3), 5)

    def test_unweighted(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (0, 2), (1, 3), (2, 3)],
                       directed=True)
        self.assertEqual(g.max_flow(0, 3), 2)

    def test_undirected(self):
        g = make_graph([0, 1, 2],
                       [(0, 1, 2), (1, 2, 1)], weighted=True)
        self.assertEqual(g.max_flow(0, 2), 1)

    def test_no_path(self):
        g = make_graph([0, 1, 2], [(0, 1, 3)],
                       weighted=True, directed=True)
        self.assertEqual(g.max_flow(0, 2), 0)

    def test_source_equals_sink(self):
        g = make_graph([0, 1], [(0, 1, 1)],
                       weighted=True, directed=True)
        result, msg = run_quiet(g.max_flow, 0, 0)
        self.assertIsNone(result)
        self.assertIn("同一个点", msg)

    def test_missing_vertex(self):
        g = make_graph([0, 1], [(0, 1, 1)],
                       weighted=True, directed=True)
        result, msg = run_quiet(g.max_flow, 0, 9)
        self.assertIsNone(result)
        self.assertIn("不在图里", msg)

    def test_negative_capacity(self):
        g = make_graph([0, 1], [(0, 1, -2)],
                       weighted=True, directed=True)
        result, msg = run_quiet(g.max_flow, 0, 1)
        self.assertIsNone(result)
        self.assertIn("不能是负数", msg)

    def test_self_loop_ignored(self):
        g = make_graph([0, 1], [(0, 0, 5), (0, 1, 2)],
                       weighted=True, directed=True)
        self.assertEqual(g.max_flow(0, 1), 2)

    def test_vertex_names_mapped(self):
        g = Graph(weighted=True, directed=True)
        for v in ["s", "a", "t"]:
            g.add_vertex(v)
        g.add_edge("s", "a", 3)
        g.add_edge("a", "t", 2)
        self.assertEqual(g.max_flow("s", "t"), 2)


class TestBipartiteMatching(unittest.TestCase):
    def test_k33(self):
        edges = []
        for u in [0, 1, 2]:
            for v in [3, 4, 5]:
                edges.append((u, v))
        g = make_graph([0, 1, 2, 3, 4, 5], edges)
        self.assertEqual(g.bipartite_matching(), 3)

    def test_path(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(g.bipartite_matching(), 1)

    def test_odd_cycle_rejected(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        result, msg = run_quiet(g.bipartite_matching)
        self.assertIsNone(result)
        self.assertIn("不是二分图", msg)

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        result, msg = run_quiet(g.bipartite_matching)
        self.assertIsNone(result)
        self.assertIn("有向图", msg)

    def test_same_as_maximum_on_bipartite(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (0, 3), (2, 1), (2, 3)])
        self.assertEqual(g.bipartite_matching(), g.maximum_matching())


class TestEdgeCover(unittest.TestCase):
    def test_maximal_matching_path(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 3)])
        sub = g.maximal_matching()
        self.assertEqual(sub.edge_count(), 2)

    def test_maximal_matching_triangle(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        sub = g.maximal_matching()
        self.assertEqual(sub.edge_count(), 1)

    def test_maximal_matching_self_loop(self):
        g = make_graph([0, 1], [(0, 0), (0, 1)])
        sub = g.maximal_matching()
        self.assertEqual(sub.edge_count(), 1)

    def test_maximum_matching_edges_k22(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (0, 3), (2, 1), (2, 3)])
        edges = g.maximum_matching_edges()
        self.assertEqual(len(edges), 2)
        self.assertEqual(len(set(edges)), 2)

    def test_minimum_edge_cover_path(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        sub = g.minimum_edge_cover()
        self.assertEqual(sub.edge_count(), 2)
        self.assertEqual(sub.vertex_count(), 3)

    def test_minimum_edge_cover_star(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (0, 2), (0, 3)])
        sub = g.minimum_edge_cover()
        self.assertEqual(sub.edge_count(), 3)

    def test_minimum_edge_cover_isolated(self):
        g = make_graph([0, 1, 2], [(0, 1)])
        sub, msg = run_quiet(g.minimum_edge_cover)
        self.assertIsNone(sub)
        self.assertIn("孤立点", msg)

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        for fn in [g.maximal_matching, g.maximum_matching_edges,
                   g.minimum_edge_cover]:
            sub, msg = run_quiet(fn)
            self.assertIsNone(sub)
            self.assertIn("有向图", msg)

    def test_vertex_names_mapped(self):
        g = Graph()
        for v in ["a", "b", "c"]:
            g.add_vertex(v)
        g.add_edge("a", "b")
        g.add_edge("b", "c")
        sub = g.minimum_edge_cover()
        self.assertEqual(sorted(sub.vertices()), ["a", "b", "c"])
        self.assertEqual(sub.edge_count(), 2)


class TestEdgeColoring(unittest.TestCase):
    def test_path(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)
        self.assertEqual(len(set(colors)), 2)

    def test_star(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (0, 2), (0, 3)])
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)
        self.assertEqual(len(set(colors)), 3)

    def test_k33(self):
        edges = []
        for u in [0, 1, 2]:
            for v in [3, 4, 5]:
                edges.append((u, v))
        g = make_graph([0, 1, 2, 3, 4, 5], edges)
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)
        self.assertEqual(len(set(colors)), 3)

    def test_c4(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 2), (2, 3), (3, 0)])
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)
        self.assertEqual(len(set(colors)), 2)

    def test_k23(self):
        edges = []
        for u in [0, 1]:
            for v in [2, 3, 4]:
                edges.append((u, v))
        g = make_graph([0, 1, 2, 3, 4], edges)
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)
        self.assertEqual(len(set(colors)), 3)

    def test_triangle(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)
        self.assertEqual(max(colors), 3)

    def test_c5(self):
        g = make_graph([0, 1, 2, 3, 4],
                       [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)
        self.assertEqual(max(colors), 3)

    def test_k4(self):
        edges = []
        for i in range(4):
            for j in range(i + 1, 4):
                edges.append((i, j))
        g = make_graph([0, 1, 2, 3], edges)
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)

    def test_k5(self):
        edges = []
        for i in range(5):
            for j in range(i + 1, 5):
                edges.append((i, j))
        g = make_graph([0, 1, 2, 3, 4], edges)
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)
        self.assertEqual(max(colors), 5)

    def test_petersen(self):
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 4), (4, 0),
            (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
            (5, 7), (7, 9), (9, 6), (6, 8), (8, 5),
        ]
        g = make_graph(list(range(10)), edges)
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)
        self.assertEqual(max(colors), 4)

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        colors, msg = run_quiet(g.edge_coloring)
        self.assertIsNone(colors)
        self.assertIn("有向图", msg)

    def test_empty(self):
        g = Graph()
        self.assertEqual(g.edge_coloring(), [])

    def test_weighted(self):
        g = make_graph([0, 1, 2], [(0, 1, 5), (1, 2, 7)],
                       weighted=True)
        colors = g.edge_coloring()
        check_edge_coloring(self, g, colors)

    def test_vertex_names_mapped(self):
        g = Graph()
        for v in ["a", "b", "c"]:
            g.add_vertex(v)
        g.add_edge("a", "b")
        g.add_edge("b", "c")
        colors = g.edge_coloring()
        self.assertEqual(len(colors), g.edge_count())
        check_edge_coloring(self, g, colors)


class TestPlanarity(unittest.TestCase):
    def test_triangle(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        self.assertTrue(g.is_planar())

    def test_c4(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 2), (2, 3), (3, 0)])
        self.assertTrue(g.is_planar())

    def test_k4(self):
        edges = []
        for i in range(4):
            for j in range(i + 1, 4):
                edges.append((i, j))
        g = make_graph([0, 1, 2, 3], edges)
        self.assertTrue(g.is_planar())

    def test_k5(self):
        edges = []
        for i in range(5):
            for j in range(i + 1, 5):
                edges.append((i, j))
        g = make_graph([0, 1, 2, 3, 4], edges)
        self.assertFalse(g.is_planar())

    def test_k33(self):
        edges = []
        for u in [0, 1, 2]:
            for v in [3, 4, 5]:
                edges.append((u, v))
        g = make_graph([0, 1, 2, 3, 4, 5], edges)
        self.assertFalse(g.is_planar())

    def test_cube(self):
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 0),
            (4, 5), (5, 6), (6, 7), (7, 4),
            (0, 4), (1, 5), (2, 6), (3, 7),
        ]
        g = make_graph(list(range(8)), edges)
        self.assertTrue(g.is_planar())

    def test_petersen(self):
        edges = [
            (0, 1), (1, 2), (2, 3), (3, 4), (4, 0),
            (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
            (5, 7), (7, 9), (9, 6), (6, 8), (8, 5),
        ]
        g = make_graph(list(range(10)), edges)
        self.assertFalse(g.is_planar())

    def test_tree(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertTrue(g.is_planar())

    def test_empty(self):
        g = Graph()
        self.assertTrue(g.is_planar())

    def test_single(self):
        g = make_graph([0], [])
        self.assertTrue(g.is_planar())

    def test_directed_rejected(self):
        g = make_graph([0, 1], [(0, 1)], directed=True)
        result, msg = run_quiet(g.is_planar)
        self.assertIsNone(result)
        self.assertIn("有向图", msg)

    def test_weighted(self):
        edges = []
        for i in range(4):
            for j in range(i + 1, 4):
                edges.append((i, j, 1))
        g = make_graph([0, 1, 2, 3], edges, weighted=True)
        self.assertTrue(g.is_planar())

    def test_vertex_names_mapped(self):
        g = Graph()
        for v in ["a", "b", "c", "d"]:
            g.add_vertex(v)
        for u, v in [("a", "b"), ("b", "c"), ("c", "d"), ("d", "a")]:
            g.add_edge(u, v)
        self.assertTrue(g.is_planar())


class TestMoreAlgorithms(unittest.TestCase):
    def test_bridges_path(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(sorted(g.bridges()), [(0, 1), (1, 2)])

    def test_bridges_triangle(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        self.assertEqual(g.bridges(), [])

    def test_bridges_between_two_blocks(self):
        g = make_graph([0, 1, 2, 3, 4, 5],
                       [(0, 1), (1, 2), (2, 0), (2, 3),
                        (3, 4), (4, 5), (5, 3)])
        self.assertEqual(g.bridges(), [(2, 3)])

    def test_tree_and_forest(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertTrue(g.is_tree())
        self.assertTrue(g.is_forest())
        tri = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        self.assertFalse(tri.is_tree())
        self.assertFalse(tri.is_forest())
        self.assertFalse(Graph().is_tree())
        self.assertTrue(Graph().is_forest())
        two = make_graph([0, 1, 2, 3], [(0, 1), (2, 3)])
        self.assertTrue(two.is_forest())
        self.assertFalse(two.is_tree())

    def test_distance_matrix(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        m = g.distance_matrix()
        self.assertEqual(m[0][0], 0)
        self.assertEqual(m[0][2], 2)
        self.assertEqual(m[1][2], 1)

    def test_metrics_path(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(g.eccentricity(0), 2)
        self.assertEqual(g.eccentricity(1), 1)
        self.assertEqual(g.radius(), 1)
        self.assertEqual(g.diameter(), 2)
        self.assertEqual(g.center(), [1])

    def test_metrics_disconnected(self):
        g = make_graph([0, 1, 2], [(0, 1)])
        r, msg = run_quiet(g.radius)
        self.assertIsNone(r)
        self.assertIn("不连通", msg)

    def test_vertex_names_mapped(self):
        g = Graph()
        for v in ["a", "b", "c"]:
            g.add_vertex(v)
        g.add_edge("a", "b")
        g.add_edge("b", "c")
        self.assertEqual(sorted(g.bridges()), [("a", "b"), ("b", "c")])
        self.assertTrue(g.is_tree())
        self.assertEqual(g.diameter(), 2)
        self.assertEqual(g.center(), ["b"])


class TestBasicExtended(unittest.TestCase):
    def test_adjacency_matrix_count(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        m = g.adjacency_matrix()
        self.assertEqual(m[0][1], 1)
        self.assertEqual(m[1][2], 1)
        self.assertEqual(m[0][2], 0)
        self.assertEqual(m[0][0], 0)

    def test_adjacency_matrix_weight(self):
        g = make_graph([0, 1, 2], [(0, 1, 5), (0, 2, 2)], weighted=True)
        m = g.adjacency_matrix("weight")
        self.assertEqual(m[0][1], 5)
        self.assertEqual(m[0][2], 2)
        self.assertIsNone(m[1][2])

    def test_incidence_matrix(self):
        g = make_graph([0, 1], [(0, 1)])
        m = g.incidence_matrix()
        eid = g.list_edges()[0].id
        self.assertEqual(m[eid][0], 1)
        self.assertEqual(m[eid][1], 1)

    def test_complement(self):
        g = make_graph([0, 1, 2], [(0, 1)])
        c = g.complement()
        self.assertTrue(c.has_edge(0, 2))
        self.assertTrue(c.has_edge(1, 2))
        self.assertFalse(c.has_edge(0, 1))

    def test_disjoint_union_join(self):
        a = make_graph([0, 1], [(0, 1)])
        b = make_graph([0, 1], [])
        u = a.disjoint_union(b)
        self.assertEqual(u.vertex_count(), 4)
        self.assertEqual(u.edge_count(), 1)
        j = a.join(b)
        self.assertEqual(j.vertex_count(), 4)
        self.assertEqual(j.edge_count(), 5)

    def test_spanning_subgraph(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        eid = g.list_edges()[0].id
        h = g.spanning_subgraph([eid])
        self.assertEqual(h.vertex_count(), 3)
        self.assertEqual(h.edge_count(), 1)

    def test_connected(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertTrue(g.is_connected())
        self.assertTrue(g.are_connected(0, 2))
        h = make_graph([0, 1, 2], [(0, 1)])
        self.assertFalse(h.is_connected())
        self.assertFalse(h.are_connected(0, 2))


class TestDirectedAndFlow(unittest.TestCase):
    def test_weak_components(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (2, 3)], directed=True)
        comps = g.weak_components()
        self.assertEqual(sorted([sorted(c) for c in comps]),
                         [[0, 1], [2, 3]])
        self.assertFalse(g.is_weakly_connected())

    def test_strongly_connected(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)], directed=True)
        self.assertTrue(g.is_strongly_connected())
        h = make_graph([0, 1, 2], [(0, 1), (1, 2)], directed=True)
        self.assertFalse(h.is_strongly_connected())

    def test_condensation(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (1, 0), (1, 2), (2, 3), (3, 2)],
                       directed=True)
        groups, dag = g.condensation()
        self.assertEqual(sorted([sorted(c) for c in groups]),
                         [[0, 1], [2, 3]])
        self.assertEqual(dag.vertex_count(), 2)
        self.assertEqual(dag.edge_count(), 1)

    def test_edmonds_karp(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1, 3), (0, 2, 2), (1, 2, 1),
                        (1, 3, 2), (2, 3, 3)],
                       weighted=True, directed=True)
        self.assertEqual(g.edmonds_karp(0, 3), 5)

    def test_min_cut(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1, 3), (0, 2, 2), (1, 2, 1),
                        (1, 3, 2), (2, 3, 3)],
                       weighted=True, directed=True)
        value, cut = g.min_cut(0, 3)
        self.assertEqual(value, 5)
        self.assertTrue(len(cut) > 0)

    def test_multi_source_sink(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 3, 2), (1, 3, 3), (2, 3, 1)],
                       weighted=True, directed=True)
        self.assertEqual(g.multi_source_sink([0, 1], [3]), 5)


class TestMoreAlgorithms2(unittest.TestCase):
    def test_fleury(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        p = g.fleury()
        self.assertEqual(len(p), 3)
        tri = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        p = tri.fleury()
        self.assertEqual(len(p), 4)

    def test_hamiltonian(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(g.hamiltonian_path(), [0, 1, 2])
        self.assertIsNone(g.hamiltonian_cycle())
        tri = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        self.assertEqual(len(tri.hamiltonian_cycle()), 3)

    def test_hungarian_and_perfect(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 2), (0, 3), (1, 2), (1, 3)])
        res = g.hungarian()
        self.assertEqual(res[0], 2)
        self.assertEqual(len(res[1]), 2)
        self.assertEqual(g.flow_matching(), 2)
        pm = g.perfect_matching()
        self.assertIsNotNone(pm)
        self.assertEqual(len(pm), 2)
        self.assertIsNone(make_graph([0, 1, 2], [(0, 1), (1, 2)]).perfect_matching())

    def test_approx_sets(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(g.independent_set_approx(), [0, 2])
        self.assertEqual(g.vertex_cover_approx(), [1])
        self.assertEqual(g.dominating_set_approx(), [1])
        self.assertEqual(len(g.clique_approx()), 2)
        self.assertEqual(len(g.edge_dominating_set_approx()), 1)

    def test_vertex_coloring(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        c = g.greedy_vertex_coloring()
        self.assertNotEqual(c[0], c[1])
        self.assertNotEqual(c[1], c[2])


class TestMoreAlgorithms3(unittest.TestCase):
    def test_block_cut_graph(self):
        g = make_graph([0, 1, 2, 3, 4],
                       [(0, 1), (1, 2), (2, 0), (0, 3), (3, 4), (4, 0)])
        bc = g.block_cut_graph()
        self.assertEqual(bc.vertex_count(), 3)
        self.assertEqual(bc.edge_count(), 2)

    def test_connectivity(self):
        tri = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        self.assertEqual(tri.edge_connectivity(), 2)
        self.assertEqual(tri.vertex_connectivity(), 2)
        path = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(path.edge_connectivity(), 1)
        self.assertEqual(path.vertex_connectivity(), 1)

    def test_disjoint_paths(self):
        tri = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        self.assertEqual(len(tri.edge_disjoint_paths(0, 2)), 2)
        self.assertEqual(len(tri.vertex_disjoint_paths(0, 2)), 2)
        path = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        self.assertEqual(len(path.edge_disjoint_paths(0, 2)), 1)

    def test_min_weight_perfect_matching(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1, 1), (1, 2, 2), (2, 3, 1)],
                       weighted=True)
        res = g.minimum_weight_perfect_matching()
        self.assertIsNotNone(res)
        self.assertEqual(res[0], 2)
        self.assertEqual(len(res[1]), 2)
        self.assertIsNone(make_graph([0, 1, 2], [(0, 1), (1, 2)]).minimum_weight_perfect_matching())

    def test_postman(self):
        tri = make_graph([0, 1, 2], [(0, 1, 1), (1, 2, 1), (2, 0, 1)], weighted=True)
        self.assertEqual(tri.postman(), 3)
        path = make_graph([0, 1, 2], [(0, 1, 1), (1, 2, 1)], weighted=True)
        self.assertEqual(path.postman(), 4)


class TestPlanarEmbedding(unittest.TestCase):
    def test_k4_embedding_and_dual(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)])
        faces = g.planar_embedding()
        self.assertIsNotNone(faces)
        self.assertEqual(len(faces), 4)
        for cyc in faces:
            self.assertEqual(len(cyc), 3)
        dual = g.dual_graph()
        self.assertEqual(dual.vertex_count(), 4)
        self.assertEqual(dual.edge_count(), 6)

    def test_triangle_embedding_and_face_coloring(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)])
        faces = g.planar_embedding()
        self.assertEqual(len(faces), 2)
        fc = g.face_coloring()
        self.assertIsNotNone(fc)
        self.assertEqual(len(set(fc.values())), 2)

    def test_five_color(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)])
        c = g.five_color()
        self.assertIsNotNone(c)
        self.assertLessEqual(len(set(c.values())), 5)
        for e in g.list_edges():
            self.assertNotEqual(c[e.tail], c[e.head])


class TestTrees(unittest.TestCase):
    def test_dfs_bfs_tree(self):
        g = make_graph([0, 1, 2, 3], [(0, 1), (1, 2), (2, 3), (0, 3)])
        t = g.dfs_tree(0)
        self.assertEqual(t.vertex_count(), 4)
        self.assertEqual(t.edge_count(), 3)
        t2 = g.bfs_tree(0)
        self.assertEqual(t2.vertex_count(), 4)
        self.assertEqual(t2.edge_count(), 3)

    def test_tree_vertex_names(self):
        g = Graph()
        for v in ["a", "b", "c"]:
            g.add_vertex(v)
        g.add_edge("a", "b")
        g.add_edge("b", "c")
        t = g.bfs_tree("a")
        self.assertEqual(sorted(t.vertices()), ["a", "b", "c"])
        self.assertEqual(t.edge_count(), 2)


class TestNameMatches(unittest.TestCase):
    def test_hungarian_weighted(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 2, 3), (0, 3, 2), (1, 2, 1), (1, 3, 4)],
                       weighted=True)
        res = g.hungarian()
        self.assertEqual(res[0], 7)
        self.assertEqual(len(res[1]), 2)

    def test_flow_matching_algo(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 2), (0, 3), (1, 2), (1, 3)])
        self.assertEqual(g.flow_matching(), 2)
        self.assertIsNone(make_graph([0, 1, 2], [(0, 1), (1, 2), (2, 0)]).flow_matching())

    def test_embedding_tri_tail(self):
        g = make_graph([0, 1, 2, 3],
                       [(0, 1), (0, 2), (1, 2), (0, 3)])
        faces = g.planar_embedding()
        self.assertEqual(len(faces), 2)
        d = g.dual_graph()
        self.assertEqual(d.vertex_count(), 2)
        self.assertEqual(d.edge_count(), 4)

    def test_embedding_two_tri_shared(self):
        g = make_graph([0, 1, 2, 3, 4],
                       [(0, 1), (1, 2), (2, 0), (0, 3), (3, 4), (4, 0)])
        self.assertEqual(len(g.planar_embedding()), 3)

    def test_embedding_tree(self):
        g = make_graph([0, 1, 2], [(0, 1), (1, 2)])
        faces = g.planar_embedding()
        self.assertEqual(len(faces), 1)
        d = g.dual_graph()
        self.assertEqual(d.vertex_count(), 1)
        self.assertEqual(d.edge_count(), 2)

    def test_embedding_disconnected(self):
        g = make_graph([0, 1, 2, 3, 4, 5],
                       [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3)])
        self.assertEqual(len(g.planar_embedding()), 4)


class TestCopy(unittest.TestCase):
    def test_copy_independent(self):
        g = make_graph([0, 1], [(0, 1, 3)], weighted=True)
        h = g.copy()
        self.assertEqual(edge_pairs(h), [(0, 1, 3)])
        h.add_vertex(2)
        self.assertEqual(g.vertex_count(), 2)
        self.assertEqual(h.vertex_count(), 3)


if __name__ == "__main__":
    unittest.main()
