# AGENT.md — mygraph 验收手册

**你的角色是验收者，不是开发者。** 目标只有：下载仓库、启动、运行测试、核对接口、给出「通过 / 不通过」结论。不要修改仓库里的任何文件，不要修 bug，不要提交代码，不要新增功能。发现问题只报告证据。

仓库只包含 Python 库，**不包含 C++ 单文件版**；看到 `.cpp` 文件应视为异常。

## 1. 下载

```bash
git clone https://github.com/Lin-evershine/graph-algorithms.git
cd graph-algorithms
```

SSH：`git clone git@github.com:Lin-evershine/graph-algorithms.git`。

下载后应看到：

```text
README.md  AGENT.md  LICENSE  demo.py
mygraph/__init__.py  mygraph/graph.py  mygraph/algorithms.py
tests/__init__.py     tests/test_graph.py
```

不需要 `pip install`，不需要虚拟环境，不需要联网运行。

## 2. 启动

要求 Python 3.10+，只用标准库。

```bash
python3 --version

python3 -B - <<'PY'
from mygraph import Graph

g = Graph()
for v in range(3):
    g.add_vertex(v)
g.add_edge(0, 1)
g.add_edge(1, 2)
assert g.is_tree()
assert g.diameter() == 2
assert sorted(g.bridges()) == [(0, 1), (1, 2)]
print("startup OK")
PY
```

期望输出 `startup OK`，退出码 0。

## 3. 测试

```bash
python3 -B -m unittest discover -s tests -t .
python3 -B demo.py
```

期望：

- unittest 最后输出 `Ran 318 tests in ...` 和 `OK`，退出码 0；
- `demo.py` 退出码 0，没有 traceback。

## 4. 接口验收清单

每一项核对三件事：**功能、返回格式、失败行为**。表中「失败」未特别说明时指 `print` 中文提示并返回 `None` 或 `False`。

### 4.1 基础、顶点、边

| 接口 | 功能 | 返回格式 | 验收要点 |
| --- | --- | --- | --- |
| `Graph(weighted=False, directed=False, allow_self_loop=True, allow_multi_edge=True)` | 构造顶层图 | `Graph` | 默认无向、无权；四个开关可读 |
| `类型类(n, edges=None)` | 构造 `1..n` 图 | 类型类实例 | 8 个类型类；边可 `(u,v)` 或 `(u,v,w)` |
| `len(g)` / `v in g` | 顶点数 / 是否有点 | `int` / `bool` | — |
| `vertex_count()` / `edge_count()` | 点数 / 边数 | `int` | 空图为 0 |
| `vertices()` | 顶点列表 | `list` | 按加入顺序 |
| `has_vertex(v)` | 顶点是否存在 | `bool` | — |
| `add_vertex(v)` | 加顶点 | `bool` | 已存在返回 `False` 并提示 |
| `add_edge(tail, head, weight=None)` | 加边 | `Edge` 或 `None` | 顶点不存在 `None`；无权忽略权；加权缺省权 `1`；简单图拒绝重边/自环 |
| `remove_edge(eid)` | 删边 | 被删的 `Edge` 或 `None` | 编号不存在 `None` |
| `remove_last_vertex()` | 删最后加入的顶点 | 顶点名或 `None` | 关联边一起删 |
| `list_edges()` | 全部边 | `list[Edge]` | 按边编号顺序 |
| `get_edge(eid)` | 取边 | `Edge` 或 `None` | — |
| `has_edge(u, v)` | 两点是否有边 | `bool` | 无向不分方向 |
| `degree(v, mode="total")` | 度数 | `int` | 无向自环算 2；有向 `"in"`/`"out"`/`"total"` |

### 4.2 子图、图运算、矩阵

| 接口 | 功能 | 返回格式 | 验收要点 |
| --- | --- | --- | --- |
| `induced_subgraph(vertices)` | 点导出子图 | `Graph` 或 `None` | 保留给定顶点间全部边；顶点不存在 `None` |
| `edge_induced_subgraph(edges)` | 边导出子图 | `Graph` 或 `None` | 输入 `(u,v)` 或 `Edge`；同点对的多条边全取 |
| `union(other)` / `intersection(other)` | 并 / 交 | `Graph` 或 `None` | 四个开关必须完全相同，否则 `None` |
| `copy()` | 独立副本 | `Graph` | 修改副本不影响原图 |
| `adjacency_matrix(mode="count")` | 邻接矩阵 | `{u: {v: 值}}` | `"count"` 是重数（无向自环 2，有向 1）；`"weight"` 是最小权、缺边 `None`、对角 `0` |
| `incidence_matrix()` | 关联矩阵 | `{eid: {v: 值}}` | 无向普通边 1、自环 2；有向尾 -1、头 1、自环 0 |
| `complement()` | 补图 | `Graph` 或 `None` | 只对简单无向图；有自环/重边/有向返回 `None` |
| `disjoint_union(other)` | 不交并 | `Graph` 或 `None` | 顶点 `(0,v)` / `(1,v)`；要求 directed/weighted 相同 |
| `join(other)` | 联 | `Graph` 或 `None` | 不交并 + 两图间所有点对边 |
| `spanning_subgraph(edge_ids)` | 生成子图 | `Graph` | 保留全部顶点，只留指定边编号；不存在的编号忽略 |

### 4.3 遍历、连通、双连通、度量

| 接口 | 功能 | 返回格式 | 验收要点 |
| --- | --- | --- | --- |
| `dfs_path(a, b)` | DFS 路径 | 路径子图 `Graph` 或 `None` | 不可达 `None` |
| `dfs_tree(root)` / `bfs_tree(root)` | DFS/BFS 树 | 子图 `Graph` 或 `None` | 全部顶点 + 树边；根不存在 `None` |
| `is_connected()` / `are_connected(u, v)` | 无向连通判定 | `bool` 或 `None` | 有向图返回 `None` |
| `components()` | 连通分量 | `list` 或 `None` | **返回每个分量的最小顶点名（升序），并 print 两行**；有向图 `None` |
| `cut_vertices()` | 割点 | `list` 或 `None` | 无向；有向 `None` |
| `blocks()` | 点双连通块 | `list[Graph]` 或 `None` | 每块是点导出子图；有向 `None` |
| `bridges()` | 割边 | `[(u,v)]` 或 `None` | 无向；有向 `None` |
| `block_cut_graph()` | 块-割点二分图 | `Graph` 或 `None` | 顶点 `("B", i)`、`("C", v)`；有向 `None` |
| `is_tree()` / `is_forest()` | 树/森林判定 | `bool` 或 `None` | 空图 `is_tree=False`、`is_forest=True`；有向 `None` |
| `weak_components()` | 忽略方向的分量 | `list[list]` | 通用 |
| `is_weakly_connected()` | 弱连通 | `bool` | 通用 |
| `is_strongly_connected()` | 强连通 | `bool` 或 `None` | 有向；无向 `None` |
| `condensation()` | SCC 缩点 | `(groups, dag)` 或 `None` | `groups` 原顶点列表；`dag` 顶点 `1..k`；无向 `None` |
| `strongly_connected_components()` | SCC | `list[list]` 或 `None` | 有向；无向 `None` |
| `strong_orientation()` | 强连通定向 | 有向 `Graph` 或 `None` | 无向图；有向/不连通/有桥 `None` |
| `shortest_distance(a, b)` | 两点最短路 | 数值或 `None` | 无权 BFS；加权 Bellman-Ford（支持负权）；不可达 `None` |
| `bfs_distance(a, b)` | 同 `shortest_distance` | 数值或 `None` | — |
| `dijkstra(source)` | 单源最短路 | `{v: 距离或 None}` 或 `None` | 非负权；有负权 `None` |
| `shortest_distances(source)` | 单源全部距离 | `{v: 距离或 None}` 或 `None` | 加权负环 `None` |
| `all_pairs_shortest_distances()` | 全源最短路 | `{u: {v: 距离或 None}}` 或 `None` | Floyd；负环 `None` |
| `distance_matrix()` | 无向距离表 | `{u: {v: int/None}}` 或 `None` | 按边数，加权也忽略权；有向 `None` |
| `eccentricity(v)` | 偏心度 | `int` 或 `None` | 不连通/点不存在/有向 `None` |
| `radius()` / `diameter()` | 半径 / 直径 | `int` 或 `None` | 空图 0；不连通/有向 `None` |
| `center()` | 中心顶点 | `list` 或 `None` | 空图 `[]`；不连通/有向 `None` |

### 4.4 连通度、匹配、覆盖、欧拉、生成树、流

| 接口 | 功能 | 返回格式 | 验收要点 |
| --- | --- | --- | --- |
| `edge_connectivity()` | 全局最小边割 | `int` 或 `None` | 无向；≤1 点 0；有向 `None` |
| `vertex_connectivity()` | 最小点割 | `int` 或 `None` | 无向；完全图 `n-1`；有向 `None` |
| `edge_disjoint_paths(s,t)` / `vertex_disjoint_paths(s,t)` | 边/点不相交路径 | `list[list]` 或 `None` | 每项是一条顶点序列；`s==t`、缺失、有向 `None` |
| `is_bipartite()` | 二分判定 | `bool` 或 `None` | 无向；有向 `None` |
| `bipartite_matching()` | 二分最大匹配数 | `int` 或 `None` | **非二分图返回 `None`**（不是 -1）；有向 `None` |
| `maximum_matching()` | 最大匹配数 | `int` 或 `None` | 二分 HK、一般 Blossom；有向 `None` |
| `maximum_matching_edges()` | 最大匹配边 | `[(u,v)]` 或 `None` | 边列表，不是子图 |
| `perfect_matching()` | 完美匹配 | `[(u,v)]` 或 `None` | 不存在 `None` |
| `maximal_matching()` | 极大匹配 | 子图 `Graph` 或 `None` | 贪心；有向 `None` |
| `minimum_edge_cover()` | 最小边覆盖 | 子图 `Graph` 或 `None` | 有孤立点 `None` |
| `hungarian()` | 二分最大权匹配 | `(最大权, [(u,v)])` 或 `None` | 非二分/有向 `None`；缺边不计入 pairs |
| `flow_matching()` | 流求二分匹配数 | `int` 或 `None` | 非二分/有向 `None` |
| `minimum_weight_perfect_matching()` | 最小权完美匹配 | `(最小权, [(u,v)])` 或 `None` | 无向；精确 DP；不存在 `None` |
| `is_eulerian()` | 欧拉判定 | `bool` 或 `None` | 无向；有向 `None` |
| `euler_trail()` | 欧拉迹 | 顶点序列 `list` 或 `None` | Hierholzer；不存在 `None` |
| `fleury()` | 欧拉迹 | 顶点序列 `list` 或 `None` | Fleury；不存在 `None` |
| `hamiltonian_path()` / `hamiltonian_cycle()` | 哈密顿路/圈 | 顶点序列 `list` 或 `None` | 无向；不存在 `None` |
| `prim()` / `kruskal()` | 最小生成森林 | 子图 `Graph` 或 `None` | 无向；有向 `None` |
| `postman()` | 中国邮递员最小总权 | `int` 或 `None` | 无向、连通、非负权；否则 `None` |
| `max_flow(source, sink)` | 最大流（FF） | 数值或 `None` | 加权权为容量，无权容量 1；无向双向容量；源汇相同/负容量 `None` |
| `edmonds_karp(source, sink)` | 最大流（BFS） | 数值或 `None` | 同上 |
| `min_cut(source, sink)` | 最小割 | `(最大流值, [(u,v)])` 或 `None` | 割边列表；失败条件同上 |
| `multi_source_sink(sources, sinks)` | 多源多汇最大流 | 数值或 `None` | 顶点缺失/负容量 `None` |

### 4.5 染色、平面、近似

| 接口 | 功能 | 返回格式 | 验收要点 |
| --- | --- | --- | --- |
| `edge_coloring()` | 边染色 | `list[int]` 或 `None` | 颜色从 1；第 i 项对应 `list_edges()[i]`；二分 Δ 色、一般 Δ+1；有向 `None` |
| `greedy_vertex_coloring()` | 贪心点染色 | `{v: 颜色}` 或 `None` | 无向；有向 `None` |
| `five_color()` | 五色定理着色 | `{v: 颜色}` 或 `None` | 无向平面图；非平面/有向 `None` |
| `is_planar()` | 平面判定 | `bool` 或 `None` | 无向；有向 `None` |
| `planar_embedding()` | 平面嵌入 | 面列表 `list[list]` 或 `None` | 连通图含桥/割点/树；不连通按分量；≤2 点/有向/非平面 `None` |
| `dual_graph()` | 对偶图 | `Graph` 或 `None` | 面编号 `0..k-1`；允许自环/重边 |
| `face_coloring()` | 面染色 | `{面编号: 颜色}` 或 `None` | 依赖 `planar_embedding()` |
| `independent_set_approx()` | 极大独立集 | 顶点列表或 `None` | 无向；近似 |
| `vertex_cover_approx()` | 极大点覆盖 | 顶点列表或 `None` | 无向；近似 |
| `dominating_set_approx()` | 支配集 | 顶点列表或 `None` | 无向；近似 |
| `clique_approx()` | 团 | 顶点列表或 `None` | 无向；近似 |
| `edge_dominating_set_approx()` | 边支配集 | 边编号列表或 `None` | 无向；返回 `list[int]` |

### 4.6 8 个类型类

`UndirectedUnweightedSimpleGraph`、`UndirectedUnweightedMultiGraph`、`UndirectedWeightedSimpleGraph`、`UndirectedWeightedMultiGraph`、`DirectedUnweightedSimpleGraph`、`DirectedUnweightedMultiGraph`、`DirectedWeightedSimpleGraph`、`DirectedWeightedMultiGraph`。

顶点固定 `1..n`，方法名、参数、返回格式与顶层 `Graph` 相同；有向类只提供有向算法，其余返回 `None` 并提示。

## 5. 综合抽查（可选，建议跑）

```python
from mygraph import Graph

g = Graph()
for v in range(4):
    g.add_vertex(v)
g.add_edge(0, 1); g.add_edge(1, 2); g.add_edge(2, 3)

assert g.shortest_distance(0, 3) == 3
assert sorted(g.bridges()) == [(0, 1), (1, 2), (2, 3)]
assert g.is_tree() and g.diameter() == 3 and g.center() == [1, 2]
assert g.hamiltonian_path() == [0, 1, 2, 3]
assert g.planar_embedding() is not None

t = Graph()
for v in range(3):
    t.add_vertex(v)
t.add_edge(0, 1); t.add_edge(1, 2); t.add_edge(2, 0)
assert t.maximum_matching() == 1
assert t.edge_coloring() == [1, 2, 3] or set(t.edge_coloring()) == {1, 2, 3}
assert t.is_planar()
print("interface smoke OK")
```

期望输出 `interface smoke OK`，退出码 0。

## 6. 结论判定

只有下面全部满足，才写「通过」：

1. clone 成功，仓库有 README/AGENT/mygraph/tests，且没有 `.cpp` 文件；
2. `python3 --version` 满足 3.10+；
3. unittest 输出包含 `Ran 318 tests` 和 `OK`，退出码 0；
4. `demo.py` 退出码 0、无 traceback；
5. 启动脚本输出 `startup OK`、退出码 0；
6. 综合抽查输出 `interface smoke OK`、退出码 0。

报告模板：

```text
结论：通过 / 不通过
仓库：https://github.com/Lin-evershine/graph-algorithms
提交：<clone 到的 commit>
环境：Python x.y.z
命令与结果：
- python3 -B -m unittest discover -s tests -t . -> Ran 318 tests ... OK
- python3 -B demo.py -> exit 0
- 启动脚本 -> startup OK
- 综合抽查 -> interface smoke OK
接口抽查：<列出额外手工核对的接口和结果>
未验证/限制：<按需写，例如大图性能未测>
```

失败时保留 stderr、失败测试名和断言原文，不要为了通过去改代码或测试；没有实际运行的命令不要写成通过。

## 7. 已知限制（验收时不要把这些当成缺陷）

- `planar_embedding()`：不连通图按分量返回面并集，外表面没有合并；连通图（含桥、割点、树）完整。
- `vertex_connectivity()`：枚举点对 + 拆点最大流，小图可用，大图慢。
- `minimum_weight_perfect_matching()`：精确子集 DP，O(2^n·n²)。
- `hamiltonian_path()` / `hamiltonian_cycle()`：回溯精确，最坏 O(n!)。
- `postman()`：只支持无向、连通、非负权图。
- `flow_matching()`、`hungarian()`：只对二分图有意义。
- `components()`：返回每个分量的最小顶点名（不是全部顶点），并且会 `print` 两行。
- `bipartite_matching()`：非二分图返回 `None`；`maximum_matching_edges()`：返回边列表，不是子图。
- 仓库不含 C++ 版，验收时不需要编译 C++。
