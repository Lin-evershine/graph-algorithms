# mygraph 图算法库

纯 Python 标准库实现的面向对象图算法库。当前 **318 项单测全部通过**，不需要安装任何第三方包。本仓库只包含 Python 库，**不包含 C++ 单文件版**。

## 仓库内容

| 文件 | 作用 |
| --- | --- |
| [mygraph/graph.py](mygraph/graph.py) | 顶层 `Graph`：任意顶点名，所有公开算法入口 |
| [mygraph/algorithms.py](mygraph/algorithms.py) | 8 个类型类（顶点 1..n）和算法实现 |
| [mygraph/__init__.py](mygraph/__init__.py) | 导出 `Graph`、`Edge` 和 8 个类型类 |
| [tests/test_graph.py](tests/test_graph.py) | 单测，318 项 |
| [tests/__init__.py](tests/__init__.py) | 测试包标记 |
| [demo.py](demo.py) | 演示脚本 |
| [README.md](README.md) | 本文件，面向使用者和验收者 |
| [AGENT.md](AGENT.md) | 面向验收 Agent 的流程、接口验收清单和报告模板 |

## 快速开始

```python
from mygraph import Graph

g = Graph()                # 无向、无权，默认允许自环和重边
for v in range(4):
    g.add_vertex(v)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 3)

print(g.shortest_distance(0, 3))   # 3
print(sorted(g.bridges()))         # [(0, 1), (1, 2), (2, 3)]
print(g.is_tree())                 # True
print(g.diameter())                # 3
print(g.center())                  # [1, 2]
```

加权、有向：

```python
w = Graph(weighted=True)
for v in range(3):
    w.add_vertex(v)
w.add_edge(0, 1, 5)
w.add_edge(1, 2, 2)
print(w.shortest_distance(0, 2))   # 7

d = Graph(directed=True)
for v in range(3):
    d.add_vertex(v)
d.add_edge(0, 1)
d.add_edge(1, 2)
print(d.strongly_connected_components())  # 3 个分量
```

顶点固定为 `1..n` 时可以直接用 8 个类型类：

```python
from mygraph import UndirectedUnweightedSimpleGraph, UndirectedWeightedSimpleGraph

h = UndirectedUnweightedSimpleGraph(4, [(1, 2), (2, 3), (3, 4), (4, 1)])
print(h.is_bipartite())            # True
print(h.maximum_matching())        # 2
print(h.maximum_matching_edges())  # [(1, 2), (3, 4)] 这样的边列表

k = UndirectedWeightedSimpleGraph(2, [(1, 2, 3)])
print(k.hungarian())               # (3, [(1, 2)])：最大权匹配
```

类型类：`UndirectedUnweightedSimpleGraph`、`UndirectedUnweightedMultiGraph`、`UndirectedWeightedSimpleGraph`、`UndirectedWeightedMultiGraph`、`DirectedUnweightedSimpleGraph`、`DirectedUnweightedMultiGraph`、`DirectedWeightedSimpleGraph`、`DirectedWeightedMultiGraph`。构造为 `类名(n, edges=None)`，边是 `(u, v)` 或 `(u, v, w)`。

## 全局约定

- **顶点**：顶层 `Graph` 的顶点名是任意可哈希对象（`int`、`str`、元组等）；类型类顶点固定 `1..n`。
- **边**：`Edge` 有 `id`、`tail`、`head`、`weight` 四个属性。边编号从 0 开始，删掉的编号不复用。无权图 `weight` 为 `None`；加权图未给权默认 `1`。
- **失败**：统一 `print` 中文提示并返回 `None` 或 `False`，不抛异常。有向图不支持的无向算法返回 `None` 并提示。
- **修改操作**：返回新图，不共享可变容器；原图不变。
- **无向图**：边不分方向；`degree` 中自环算 2；有向图 `degree` 的 `mode` 为 `"in"` / `"out"` / `"total"`（默认 `"total"`）。

## 接口详解

写法：`方法(参数) -> 返回格式`；缩进行写功能、参数、失败/边界。

### 1. 构造与顶点、边

- `Graph(weighted=False, directed=False, allow_self_loop=True, allow_multi_edge=True)` -> `Graph`
  - 顶层图；默认无向、无权、允许自环和重边。四个开关可读。
- `类型类(n, edges=None)` -> 类型类实例
  - 顶点 `1..n`；`edges` 可为 `(u, v)` 或 `(u, v, w)` 的列表。
- `len(g)` -> `int`；`v in g` -> `bool`
- `vertex_count()` / `edge_count()` -> `int`
- `vertices()` -> `list`：按加入顺序返回顶点。
- `has_vertex(v)` -> `bool`
- `add_vertex(v)` -> `bool`：成功 `True`；已存在 `print` 提示并 `False`。
- `add_edge(tail, head, weight=None)` -> `Edge | None`
  - 成功返回新 `Edge`；端点不存在返回 `None`；简单图拒绝自环/重边并提示；无权图忽略权；加权图未给权记 `1`。
- `remove_edge(eid)` -> `Edge | None`：删除并返回该边；编号不存在返回 `None`。
- `remove_last_vertex()` -> 顶点名 `| None`：删最近加入的顶点及其关联边。
- `list_edges()` -> `list[Edge]`：按边编号顺序。
- `get_edge(eid)` -> `Edge | None`
- `has_edge(u, v)` -> `bool`：无向图不分方向。
- `degree(v, mode="total")` -> `int`：无向自环算 2；有向图 `"in"` / `"out"` / `"total"`。

### 2. 子图与图运算

- `induced_subgraph(vertices)` -> `Graph | None`：点导出子图（保留给定顶点间全部边）。
- `edge_induced_subgraph(edges)` -> `Graph | None`：边导出子图（输入 `(u, v)` 或 `Edge`；重边按点对全取）。
- `union(other)` -> `Graph | None`：并；要求 `weighted/directed/allow_self_loop/allow_multi_edge` 四个开关完全相同，否则 `None`。
- `intersection(other)` -> `Graph | None`：交；类型要求同上。
- `copy()` -> `Graph`：独立副本。
- `adjacency_matrix(mode="count")` -> `dict[顶点, dict[顶点, int | None]]`
  - `"count"` 是边重数（无向自环 2、有向自环 1）；`"weight"` 是最小权，缺边 `None`，对角 `0`。
- `incidence_matrix()` -> `dict[边编号, dict[顶点, int]]`
  - 无向普通边两端 `1`、自环 `2`；有向尾 `-1`、头 `1`、自环 `0`。
- `complement()` -> `Graph | None`：补图；只对无自环、无重边的简单无向图，否则 `None`。
- `disjoint_union(other)` -> `Graph | None`：不交并；顶点用 `(0, v)` / `(1, v)` 区分；要求 `directed/weighted` 相同。
- `join(other)` -> `Graph | None`：联（不交并 + 两图间所有点对加边）；要求同上。
- `spanning_subgraph(edge_ids)` -> `Graph`：保留全部顶点、只留指定边编号；不存在的编号忽略。

### 3. 遍历、树、连通分支

- `dfs_path(a, b)` -> `Graph | None`：一条 DFS 路径的子图；不可达 `None`。
- `dfs_tree(root)` -> `Graph | None`：全部顶点 + DFS 树边的子图；`root` 不存在 `None`。
- `bfs_tree(root)` -> `Graph | None`：全部顶点 + BFS 树边的子图；`root` 不存在 `None`。
- `is_connected()` -> `bool | None`：无向图是否连通（空图、单点 `True`）；有向图 `None`。
- `are_connected(u, v)` -> `bool | None`：无向图两点是否连通；有向图 `None`；顶点不存在 `None`。
- `components()` -> `list | None`
  - 无向图：返回**每个连通分量里最小顶点名**组成的升序列表；同时 `print` 两行（分量数、最小顶点列表）。有向图返回 `None`。
- `cut_vertices()` -> `list | None`：无向图割点列表；有向图 `None`。
- `blocks()` -> `list[Graph] | None`：无向图点双连通块的子图列表；有向图 `None`。
- `bridges()` -> `list[(u, v)] | None`：无向图割边列表；有向图 `None`。
- `block_cut_graph()` -> `Graph | None`：块-割点二分图；顶点 `("B", i)` 是块、`("C", v)` 是割点，边连接块与割点；有向图 `None`。
- `is_tree()` / `is_forest()` -> `bool | None`：无向树/森林判定；空图 `is_tree` 为 `False`、`is_forest` 为 `True`；有向图 `None`。
- `weak_components()` -> `list[list]`：忽略方向后的连通分量（顶点列表的列表），有向/无向均可。
- `is_weakly_connected()` -> `bool`
- `is_strongly_connected()` -> `bool | None`：有向图；无向图 `None`。
- `condensation()` -> `(groups, dag) | None`：有向图缩点；`groups` 是每个 SCC 的原顶点列表，`dag` 是顶层 `Graph`（顶点编号 `1..k`，第 i 点对应 `groups[i-1]`）；无向图 `None`。
- `strongly_connected_components()` -> `list[list] | None`：有向图 SCC 列表；无向图 `None`。
- `strong_orientation()` -> `Graph | None`：无向图强连通定向后的有向图；有向图、不连通、有桥时 `None`。

### 4. 最短路与图度量

- `shortest_distance(a, b)` -> 数值 `| None`：无名图按边数 BFS，加权图用 Bellman-Ford（支持负权）；不可达或负环可达 `None`；端点不存在 `None`。
- `bfs_distance(a, b)` -> 数值 `| None`：等同于 `shortest_distance`。
- `dijkstra(source)` -> `dict[顶点, 数值 | None] | None`：非负权单源；无权图按边数；存在负权 `None`；不可达点距离 `None`。
- `shortest_distances(source)` -> `dict[顶点, 数值 | None] | None`：单源全部点；无权 BFS、加权 Bellman-Ford；负环 `None`。
- `all_pairs_shortest_distances()` -> `dict[顶点, dict[顶点, 数值 | None]] | None`：Floyd 全源；负环 `None`。
- `distance_matrix()` -> `dict[顶点, dict[顶点, int | None]] | None`：无向图按边数计的距离表（加权也忽略权）；不可达写 `None`；有向图 `None`。
- `eccentricity(v)` -> `int | None`：无向图偏心度；图不连通或顶点不存在 `None`；有向图 `None`。
- `radius()` / `diameter()` -> `int | None`：无向连通图的半径/直径；空图为 `0`；不连通/有向图 `None`。
- `center()` -> `list | None`：无向连通图的中心顶点列表；空图 `[]`；不连通/有向图 `None`。

### 5. 连通度与不相交路径

- `edge_connectivity()` -> `int | None`：无向图全局最小边割（Stoer-Wagner）；≤1 点返回 `0`；有向图 `None`。
- `vertex_connectivity()` -> `int | None`：无向图最小点割；≤1 点返回 `0`；完全图返回 `n-1`；有向图 `None`。
- `edge_disjoint_paths(s, t)` -> `list[list] | None`：无向图从 `s` 到 `t` 的边不相交路径列表（每条为顶点序列）；`s==t`、端点不存在、有向图返回 `None`。
- `vertex_disjoint_paths(s, t)` -> `list[list] | None`：点不相交路径列表（除端点外不共点）；其余同上。

### 6. 匹配与覆盖

- `is_bipartite()` -> `bool | None`：无向图；有向图 `None`。
- `bipartite_matching()` -> `int | None`：二分图最大匹配数（Hopcroft-Karp）；**不是二分图返回 `None` 并提示**；有向图 `None`。
- `maximum_matching()` -> `int | None`：最大匹配数；二分图用 HK，一般图用 Blossom；有向图 `None`。
- `maximum_matching_edges()` -> `list[(u, v)] | None`：最大匹配的边列表；有向图 `None`。
- `perfect_matching()` -> `list[(u, v)] | None`：完美匹配边列表；不存在（含奇数点）返回 `None`。
- `maximal_matching()` -> `Graph | None`：贪心极大匹配子图；有向图 `None`。
- `minimum_edge_cover()` -> `Graph | None`：最小边覆盖子图；有孤立点或边覆盖不存在返回 `None` 并提示；有向图 `None`。
- `hungarian()` -> `(最大权, list[(u, v)]) | None`：二分图**最大权匹配**（匈牙利算法，O(n³)）；非二分图/有向图 `None`。缺边按权 0 处理、不进入 `pairs`；负权边不会选入。
- `flow_matching()` -> `int | None`：用最大流求二分图最大匹配数；非二分图/有向图 `None`。
- `minimum_weight_perfect_matching()` -> `(最小权, list[(u, v)]) | None`：无向图最小权完美匹配，精确子集 DP（O(2^n·n²)）；奇数点、不存在完美匹配、有向图 `None`。

### 7. 欧拉、哈密顿、生成树、邮差

- `is_eulerian()` -> `bool | None`：无向图欧拉判定（忽略孤立点后连通且全偶度）；有向图 `None`。
- `euler_trail()` -> `list | None`：无向图欧拉迹顶点序列（Hierholzer）；不存在 `None`。
- `fleury()` -> `list | None`：无向图欧拉迹顶点序列（Fleury 避桥）；不存在 `None`。
- `hamiltonian_path()` -> `list | None`：无向图一条哈密顿路（顶点序列）；不存在 `None`。
- `hamiltonian_cycle()` -> `list | None`：无向图一条哈密顿圈（顶点序列）；不存在 `None`。
- `prim()` / `kruskal()` -> `Graph | None`：无向图最小生成森林的子图；有向图 `None`。
- `postman()` -> `int | None`：无向连通非负权图的中国邮递员最小总权（Edmonds-Johnson：原边权和 + 奇点最短路最小权完美匹配）；不连通、负权、有向图 `None`。

### 8. 流

- `max_flow(source, sink)` -> 数值 `| None`：Ford-Fulkerson 最大流；加权用权作容量，无权容量 1，无向图双向容量；源汇相同、端点不存在、负容量返回 `None`。
- `edmonds_karp(source, sink)` -> 数值 `| None`：BFS 增广最大流；失败条件同上。
- `min_cut(source, sink)` -> `(最大流值, list[(u, v)]) | None`：最小割；第二项是割边列表；失败条件同上。
- `multi_source_sink(sources, sinks)` -> 数值 `| None`：多源多汇最大流（超级源/超级汇）；端点不存在、负容量返回 `None`。

### 9. 染色与平面

- `edge_coloring()` -> `list[int] | None`：边染色；返回颜色列表，第 i 个颜色对应 `list_edges()[i]`，颜色从 1 开始；二分图 DCEC 用 Δ 色，一般图 Misra-Gries 用 Δ+1 色；有向图 `None`。
- `greedy_vertex_coloring()` -> `dict[顶点, int] | None`：按度数降序贪心点染色；颜色从 1 开始；有向图 `None`。
- `five_color()` -> `dict[顶点, int] | None`：无向平面图五色定理着色；非平面/有向图 `None`。
- `is_planar()` -> `bool | None`：无向图平面性（DMP）；有向图 `None`。
- `planar_embedding()` -> `list[list] | None`：平面嵌入的面列表，每个面是顶点循环；连通图（含桥、割点、树）完整；不连通图按分量返回面并集（外表面未合并）；有向图、非平面、顶点数 ≤2 返回 `None`。
- `dual_graph()` -> `Graph | None`：对偶图；顶点是面编号 `0..k-1`，允许自环/重边（桥对应自环）；依赖 `planar_embedding()`。
- `face_coloring()` -> `dict[int, int] | None`：面染色；键是面编号，值是颜色；依赖 `planar_embedding()`。

### 10. 近似算法

以下都只对无向图，有向图返回 `None`；返回顶点列表或边编号列表，不保证最优。

- `independent_set_approx()` -> `list | None`：贪心极大独立集；按度数升序选点，删除邻点。
- `vertex_cover_approx()` -> `list | None`：贪心独立集的补集，极大点覆盖。
- `dominating_set_approx()` -> `list | None`：贪心支配集。
- `clique_approx()` -> `list | None`：贪心团。
- `edge_dominating_set_approx()` -> `list[int] | None`：贪心边支配集；返回**边编号列表**。

## 检测与验收

```bash
cd graph-algorithms
python3 --version                                # 需要 3.10+
python3 -B -m unittest discover -s tests -t .    # 期望 Ran 318 tests ... OK
python3 -B demo.py                               # 期望退出码 0
```

完整验收步骤、逐接口验收清单和报告模板见 [AGENT.md](AGENT.md)。

## 已知限制

- `planar_embedding()` 不连通图按分量返回面并集，外表面没有合并；连通图完整。
- `vertex_connectivity()` 枚举点对 + 拆点最大流，适合小图。
- `minimum_weight_perfect_matching()` 是精确子集 DP，O(2^n·n²)。
- `hamiltonian_path()` / `hamiltonian_cycle()` 回溯精确搜索，最坏 O(n!)。
- `postman()` 只支持无向连通非负权图。
- `flow_matching()`、`hungarian()` 只对二分图有意义。
- `components()` 的返回格式是「每个分量的最小顶点名」而不是全部顶点，且会 `print` 两行；需要全部分量顶点时用 `blocks()`/`cut_vertices()` 或直接遍历邻接。
- 仓库不含 C++ 单文件版；C++ 版只作为本地 OJ 辅助工具，不在本仓库交付。
