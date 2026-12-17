# mygraph 演示，直接 python3 demo.py
from mygraph import Graph


def 无权图():
    print("== 无权无向图 ==")
    g = Graph()
    for v in [0, 1, 2, 3]:
        g.add_vertex(v)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    g.add_edge(0, 3)

    print("顶点：", g.vertices())
    print("边：  ", g.list_edges())
    print("度(1)：", g.degree(1))
    path = g.dfs_path(0, 2)
    print("0->2 的一条路：", path.vertices(), path.list_edges())
    print("0->2 的最短距离：", g.shortest_distance(0, 2))
    sub = g.induced_subgraph([0, 1, 2])
    print("点导出子图 {0,1,2}：", sub.vertices(), sub.list_edges())
    print()


def 带权图():
    print("== 带权有向图（有负权）==")
    g = Graph(weighted=True, directed=True)
    for v in [0, 1, 2, 3]:
        g.add_vertex(v)
    g.add_edge(0, 1, 4)
    g.add_edge(0, 2, 1)
    g.add_edge(2, 1, -2)
    g.add_edge(1, 3, 2)

    print("边：", g.list_edges())
    print("0->1 最短距离（直连 4，绕 0->2->1 是 -1）：", g.shortest_distance(0, 1))
    print("0->3 最短距离：", g.shortest_distance(0, 3))
    print("点 1 的入度/出度/总度：",
          g.degree(1, "in"), g.degree(1, "out"), g.degree(1, "total"))
    print()


def 负环():
    print("== 负环 ==")
    g = Graph(weighted=True, directed=True)
    for v in [0, 1, 2]:
        g.add_vertex(v)
    g.add_edge(0, 1, 1)
    g.add_edge(1, 2, -2)
    g.add_edge(2, 1, -2)

    print("0->2 的结果：", g.shortest_distance(0, 2))

    # 负环在别的分支上，不影响 0->2
    h = Graph(weighted=True, directed=True)
    for v in [0, 1, 2, 3]:
        h.add_vertex(v)
    h.add_edge(0, 1, 1)
    h.add_edge(1, 3, -5)
    h.add_edge(3, 1, -5)
    h.add_edge(0, 2, 2)
    print("0->2 不经过负环，距离：", h.shortest_distance(0, 2))
    print()


def 重边和边导出():
    print("== 重边、边导出子图 ==")
    g = Graph()
    for v in [0, 1, 2]:
        g.add_vertex(v)
    g.add_edge(0, 1)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    print("全部边：", g.list_edges())
    sub = g.edge_induced_subgraph([(0, 1)])
    print("边导出子图 [(0, 1)]，两条重边都留下：", sub.list_edges())
    print()


def 交和并():
    print("== 两张图做交和并 ==")
    a = Graph()
    for v in [0, 1, 2]:
        a.add_vertex(v)
    a.add_edge(0, 1)
    a.add_edge(1, 2)

    b = Graph()
    for v in [1, 2, 3]:
        b.add_vertex(v)
    b.add_edge(1, 2)
    b.add_edge(2, 3)

    print("a：", a.vertices(), a.list_edges())
    print("b：", b.vertices(), b.list_edges())
    u = a.union(b)
    print("并：", u.vertices(), u.list_edges())
    inter = a.intersection(b)
    print("交：", inter.vertices(), inter.list_edges())

    # 类型不一样就不让做
    c = Graph(directed=True)
    c.add_vertex(0)
    print("有向图和无向图做并：", a.union(c))
    print()


def 连通分支():
    print("== 无向图的连通分支 ==")
    g = Graph()
    for v in [0, 1, 2, 3, 4, 5]:
        g.add_vertex(v)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    g.add_edge(3, 4)
    print("图：", g.vertices(), g.list_edges())
    print("输出：")
    g.components()
    print()


def 割点():
    print("== 无向图的割点 ==")
    g = Graph()
    for v in [0, 1, 2, 3, 4, 5]:
        g.add_vertex(v)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    g.add_edge(2, 0)
    g.add_edge(2, 3)
    g.add_edge(3, 4)
    g.add_edge(4, 5)
    g.add_edge(5, 3)
    print("图：", g.vertices(), g.list_edges())
    print("割点：", g.cut_vertices())
    print()


def 强连通定向():
    print("== 强连通定向 ==")
    g = Graph()
    for v in [0, 1, 2]:
        g.add_vertex(v)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    g.add_edge(2, 0)
    d = g.strong_orientation()
    print("三角形定向：", d.list_edges())

    p = Graph()
    for v in [0, 1, 2]:
        p.add_vertex(v)
    p.add_edge(0, 1)
    p.add_edge(1, 2)
    print("路径有割边：", p.strong_orientation())
    print()


def 最大流():
    print("== 最大流 ==")
    g = Graph(weighted=True, directed=True)
    for v in [0, 1, 2, 3]:
        g.add_vertex(v)
    g.add_edge(0, 1, 3)
    g.add_edge(0, 2, 2)
    g.add_edge(1, 2, 1)
    g.add_edge(1, 3, 2)
    g.add_edge(2, 3, 3)
    print("图：", g.list_edges())
    print("0->3 最大流：", g.max_flow(0, 3))
    print()


def 单源全源最短路():
    print("== 单源 / 全源最短路 ==")
    g = Graph(weighted=True, directed=True)
    for v in [0, 1, 2, 3]:
        g.add_vertex(v)
    g.add_edge(0, 1, 4)
    g.add_edge(0, 2, 1)
    g.add_edge(2, 1, 1)
    g.add_edge(1, 3, 2)
    print("图：", g.list_edges())
    print("Dijkstra 0：", g.dijkstra(0))
    print("Bellman-Ford 0：", g.shortest_distances(0))
    print("全源：", g.all_pairs_shortest_distances())
    print()


def 强连通分量():
    print("== 有向图强连通分量 ==")
    g = Graph(directed=True)
    for v in [0, 1, 2, 3]:
        g.add_vertex(v)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    g.add_edge(2, 0)
    g.add_edge(2, 3)
    print("图：", g.list_edges())
    print("分量：", g.strongly_connected_components())
    print()


def 边覆盖():
    print("== 边覆盖 / 极大匹配 ==")
    g = Graph()
    for v in [0, 1, 2, 3]:
        g.add_vertex(v)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    g.add_edge(2, 3)
    print("图：", g.list_edges())
    print("极大匹配：", g.maximal_matching().list_edges())
    print("最大匹配边：", g.maximum_matching_edges())
    print("最小边覆盖：", g.minimum_edge_cover().list_edges())
    print()


def 边染色():
    print("== 边染色（二分图 DCEC / 一般图 Misra-Gries）==")
    g = Graph()
    for v in [0, 1, 2, 3, 4, 5]:
        g.add_vertex(v)
    for u in [0, 1, 2]:
        for v in [3, 4, 5]:
            g.add_edge(u, v)
    colors = g.edge_coloring()
    print("K3,3 每条边的颜色：", colors)
    print("K3,3 颜色数：", len(set(colors)))

    t = Graph()
    for v in [0, 1, 2]:
        t.add_vertex(v)
    t.add_edge(0, 1)
    t.add_edge(1, 2)
    t.add_edge(2, 0)
    colors = t.edge_coloring()
    print("三角形每条边的颜色：", colors)
    print("三角形颜色数：", len(set(colors)))
    print()


def 平面性():
    print("== 平面性判定 ==")

    def build(n, edges):
        g = Graph()
        for v in range(n):
            g.add_vertex(v)
        for u, v in edges:
            g.add_edge(u, v)
        return g

    k4 = build(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])
    k5 = build(5, [(i, j) for i in range(5) for j in range(i + 1, 5)])
    print("K4 可平面：", k4.is_planar())
    print("K5 可平面：", k5.is_planar())
    print()


def 最小生成树():
    print("== 最小生成树 ==")
    g = Graph(weighted=True)
    for v in [0, 1, 2, 3]:
        g.add_vertex(v)
    g.add_edge(0, 1, 1)
    g.add_edge(1, 2, 2)
    g.add_edge(2, 3, 3)
    g.add_edge(0, 3, 4)
    g.add_edge(0, 2, 5)
    print("图：", g.list_edges())
    print("Kruskal：", g.kruskal().list_edges())
    print("Prim：  ", g.prim().list_edges())
    print()


def 最大匹配():
    print("== 最大匹配 ==")
    a = Graph()
    for v in [0, 1, 2, 3]:
        a.add_vertex(v)
    a.add_edge(0, 1)
    a.add_edge(1, 2)
    a.add_edge(2, 3)
    a.add_edge(3, 0)
    print("偶数环是二分图，最大匹配：", a.maximum_matching())
    print("二分图专用匹配：", a.bipartite_matching())

    b = Graph()
    for v in [0, 1, 2]:
        b.add_vertex(v)
    b.add_edge(0, 1)
    b.add_edge(1, 2)
    b.add_edge(2, 0)
    print("三角形不是二分图，最大匹配：", b.maximum_matching())
    print()


def 块():
    print("== 无向图的块 ==")
    g = Graph()
    for v in [0, 1, 2, 3, 4, 5]:
        g.add_vertex(v)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    g.add_edge(2, 0)
    g.add_edge(2, 3)
    g.add_edge(3, 4)
    g.add_edge(4, 5)
    g.add_edge(5, 3)
    print("图：", g.vertices(), g.list_edges())
    blocks = g.blocks()
    for i, b in enumerate(blocks):
        print("块 %d：%s %s" % (i + 1, b.vertices(), b.list_edges()))
    print()


def 二分图和欧拉():
    print("== 二分图 ==")
    a = Graph()
    for v in [0, 1, 2, 3]:
        a.add_vertex(v)
    a.add_edge(0, 1)
    a.add_edge(1, 2)
    a.add_edge(2, 3)
    a.add_edge(3, 0)
    print("四边形是二分图：", a.is_bipartite())

    b = Graph()
    for v in [0, 1, 2]:
        b.add_vertex(v)
    b.add_edge(0, 1)
    b.add_edge(1, 2)
    b.add_edge(2, 0)
    print("三角形是二分图：", b.is_bipartite())

    print("== 欧拉 ==")
    print("四边形是欧拉图：", a.is_eulerian())
    print("欧拉迹：", a.euler_trail())

    p = Graph()
    for v in [0, 1, 2]:
        p.add_vertex(v)
    p.add_edge(0, 1)
    p.add_edge(1, 2)
    print("路径 0-1-2 是欧拉图：", p.is_eulerian())
    print("欧拉迹：", p.euler_trail())

    star = Graph()
    for v in [0, 1, 2, 3]:
        star.add_vertex(v)
    star.add_edge(0, 1)
    star.add_edge(0, 2)
    star.add_edge(0, 3)
    print("星形有欧拉迹吗：", star.euler_trail())
    print()


def 删除():
    print("== 删除 ==")
    g = Graph()
    for v in [0, 1, 2]:
        g.add_vertex(v)
    g.add_edge(0, 1)
    g.add_edge(1, 2)
    print("删之前：", g.vertices(), g.list_edges())
    print("删编号 0 的边：", g.remove_edge(0))
    print("删最后一个顶点：", g.remove_last_vertex())
    print("删之后：", g.vertices(), g.list_edges())
    print()


def 出错演示():
    print("== 出错就提示，不崩 ==")
    g = Graph()
    for v in [0, 1]:
        g.add_vertex(v)
    g.add_edge(0, 1)

    print("删不存在的边：", g.remove_edge(99))
    print("点导出带不存在的点：", g.induced_subgraph([0, 99]))
    print("查不存在的点：", g.degree(99))
    print("重边图里加重复点：", g.add_vertex(1))


if __name__ == "__main__":
    无权图()
    带权图()
    负环()
    交和并()
    连通分支()
    割点()
    块()
    二分图和欧拉()
    最大匹配()
    边覆盖()
    边染色()
    平面性()
    最小生成树()
    强连通定向()
    强连通分量()
    单源全源最短路()
    最大流()
    重边和边导出()
    删除()
    出错演示()
