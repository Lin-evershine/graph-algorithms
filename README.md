# mygraph 图算法库

纯 Python 标准库实现的面向对象图算法库，外加一份 C++17 单文件 OJ 版。Python 侧当前 **318 项单测全部通过**，不需要安装任何第三方包。

## 文件结构

| 文件 | 作用 |
| --- | --- |
| [mygraph/graph.py](mygraph/graph.py) | 顶层 `Graph`：任意顶点名，所有公开算法入口 |
| [mygraph/algorithms.py](mygraph/algorithms.py) | 8 个类型类（顶点 1..n）和算法实现 |
| [mygraph/__init__.py](mygraph/__init__.py) | 导出 `Graph`、`Edge` 和 8 个类型类 |
| [tests/test_graph.py](tests/test_graph.py) | 单测，318 项 |
| [demo.py](demo.py) | 演示脚本 |
| [graph_algorithms.cpp](graph_algorithms.cpp) | C++17 单文件 OJ 版（核心算法 + Dinic + PlanarChecker） |
| [AGENT.md](AGENT.md) | 给 AI/协作者的使用、验收和扩展说明 |

`my图*.cpp`、`my图7/8/9.py`、`训练1.py` 等是作业文件，不属于本库，不要改。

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

加权、有向、简单图用构造参数：

```python
w = Graph(weighted=True)       # 有权、无向
for v in range(3):
    w.add_vertex(v)
w.add_edge(0, 1, 5)
w.add_edge(1, 2, 2)
print(w.shortest_distance(0, 2))   # 7

d = Graph(directed=True)       # 有向、无权
for v in range(3):
    d.add_vertex(v)
d.add_edge(0, 1)
d.add_edge(1, 2)
print(d.strongly_connected_components())  # 3 个分量
```

顶点固定为 `1..n` 时，可以直接用 8 个类型类（构造即约束）：

```python
from mygraph import UndirectedUnweightedSimpleGraph

h = UndirectedUnweightedSimpleGraph(4, [(1, 2), (2, 3), (3, 4), (4, 1)])
print(h.is_bipartite())        # True
print(h.maximum_matching())    # 2
print(h.maximum_matching_edges())  # [(1, 2), (3, 4)] 这样的边列表

k = UndirectedWeightedSimpleGraph(2, [(1, 2, 3)])
print(k.hungarian())           # (3, [(1, 2)])：最大权匹配
```

类型类列表：`UndirectedUnweightedSimpleGraph`、`UndirectedUnweightedMultiGraph`、`UndirectedWeightedSimpleGraph`、`UndirectedWeightedMultiGraph`、`DirectedUnweightedSimpleGraph`、`DirectedUnweightedMultiGraph`、`DirectedWeightedSimpleGraph`、`DirectedWeightedMultiGraph`。

## 核心约定

- **顶点**：顶层 `Graph` 的顶点名可以是任意可哈希对象（`int`、`str`、元组）；类型类顶点固定为 `1..n`。
- **边**：`Edge` 有 `id`、`tail`、`head`、`weight` 四个属性；边编号从 0 开始，删掉的编号不再复用。无权图 `weight` 为 `None`，加权图未给权默认 `1`。
- **失败**：统一 `print` 一句中文提示，返回 `None` 或 `False`，不抛异常。有向图不支持的无向算法会提示并返回 `None`。
- **无向图**：边不分方向；`degree` 中自环算 2；有向图 `degree(v, mode)` 支持 `"in"` / `"out"` / `"total"`。

## 主要接口

| 分类 | 接口 |
| --- | --- |
| 基础 | `add_vertex`、`add_edge`、`remove_edge`、`remove_last_vertex`、`degree`、`induced_subgraph`、`edge_induced_subgraph`、`union`、`intersection`、`copy` |
| 矩阵/图运算 | `adjacency_matrix`、`incidence_matrix`、`complement`、`disjoint_union`、`join`、`spanning_subgraph` |
| 遍历/树 | `dfs_path`、`dfs_tree`、`bfs_tree`、`bfs_distance`、`is_connected`、`are_connected`、`is_tree`、`is_forest` |
| 最短路 | `shortest_distance`、`dijkstra`、`shortest_distances`、`all_pairs_shortest_distances` |
| 连通/双连通 | `components`、`cut_vertices`、`blocks`、`bridges`、`block_cut_graph`、`weak_components`、`is_weakly_connected`、`is_strongly_connected`、`condensation` |
| 连通度 | `edge_connectivity`、`vertex_connectivity`、`edge_disjoint_paths`、`vertex_disjoint_paths` |
| 匹配/覆盖 | `is_bipartite`、`bipartite_matching`、`maximum_matching`、`maximum_matching_edges`、`maximal_matching`、`minimum_edge_cover`、`hungarian`、`flow_matching`、`perfect_matching`、`minimum_weight_perfect_matching` |
| 欧拉/哈密顿 | `is_eulerian`、`euler_trail`、`fleury`、`hamiltonian_path`、`hamiltonian_cycle` |
| 生成树/邮差 | `prim`、`kruskal`、`postman` |
| 有向/流 | `strongly_connected_components`、`strong_orientation`、`max_flow`、`edmonds_karp`、`min_cut`、`multi_source_sink` |
| 染色/平面 | `edge_coloring`、`greedy_vertex_coloring`、`five_color`、`is_planar`、`planar_embedding`、`dual_graph`、`face_coloring` |
| 近似 | `independent_set_approx`、`vertex_cover_approx`、`dominating_set_approx`、`clique_approx`、`edge_dominating_set_approx` |
| 图度量 | `distance_matrix`、`eccentricity`、`radius`、`diameter`、`center` |

### 返回类型备忘

| 接口 | 返回 |
| --- | --- |
| `maximum_matching_edges()` | 边列表 `[(u, v), ...]` |
| `perfect_matching()` | 完美匹配边列表；不存在返回 `None` |
| `maximal_matching()` / `minimum_edge_cover()` | 匹配/边覆盖的顶点导出子图（`Graph`） |
| `hungarian()` | `(最大权, 匹配边列表)`；非二分图返回 `None` |
| `flow_matching()` | 二分图最大匹配数（独立最大流实现） |
| `edge_disjoint_paths(s, t)` / `vertex_disjoint_paths(s, t)` | 路径列表，每条路径是顶点序列 |
| `planar_embedding()` | 面列表，每个面是顶点循环；连通图完整，不连通图按分量返回 |
| `dual_graph()` | 对偶图（顶点是面编号 `0..k-1`） |
| `face_coloring()` | `{面编号: 颜色}` |
| `condensation()` | `(每个分量的顶点列表, 缩点 DAG)`，DAG 顶点 `1..k` |
| `minimum_weight_perfect_matching()` | `(最小权, 匹配边列表)`；不存在返回 `None` |
| `edmonds_karp` / `min_cut` / `multi_source_sink` | `min_cut` 返回 `(最大流值, 割边列表)`，其余返回最大流值 |
| `five_color()` / `greedy_vertex_coloring()` | `{顶点: 颜色}` |

## 给 Agent 的操作流程

完整版见 [AGENT.md](AGENT.md)，最少四步：

```bash
git clone https://github.com/Lin-evershine/graph-algorithms.git
cd graph-algorithms
python3 --version                                # 需要 3.10+
python3 -B -m unittest discover -s tests -t .    # 期望 Ran 318 tests ... OK
python3 -B demo.py                               # 期望退出码 0
```

启动最小例子（输出 `startup OK`）见 AGENT.md 的「启动」一节。

判定标准：unittest 输出包含 `Ran 318 tests` 和 `OK` 且退出码 0、demo 退出码 0、启动例子输出 `startup OK`，才可以下结论「通过」；没有实际运行的命令不要写成通过。失败时保留 stderr 和失败测试名，不要改测试掩盖。C++ 版和 Python 测试分开算，且目前没有同步 Python 侧新增算法。

## 怎么检测

在工作目录执行：

```bash
# 在仓库根目录执行

python3 --version
# 需要 Python 3.10+

python3 -B -m unittest discover -s tests -t .
# 期望：Ran 318 tests ... OK

python3 -B demo.py
# 期望：退出码 0，正常走完全部演示
```

最小冒烟：

```python
from mygraph import Graph

g = Graph()
for v in range(3):
    g.add_vertex(v)
g.add_edge(0, 1)
g.add_edge(1, 2)
assert g.is_tree()
assert g.diameter() == 2
assert sorted(g.bridges()) == [(0, 1), (1, 2)]
assert g.hamiltonian_path() == [0, 1, 2]
assert g.planar_embedding() is not None
print("smoke OK")
```

C++ 版没有 `main`，编译时把测试的 `main` 接在后面：

```bash
# 在仓库根目录执行
# 假设仓库根目录有 your_main.cpp，里面 #include "graph_algorithms.cpp"
CCACHE_DISABLE=1 g++ -std=c++17 -O2 -I. your_main.cpp -o your_main
./your_main
```

本机 `ccache` 在沙箱下可能报权限错误，所以编译前加 `CCACHE_DISABLE=1`。C++ 版目前覆盖核心算法、最大流（FF + Dinic）和快速平面判定（`PlanarChecker`），**没有同步** Python 侧这轮新增的连通度、哈密顿、匈牙利、平面嵌入等算法。

## 已知限制

- `planar_embedding()` 不连通平面图按每个连通分量分别返回面，外表面没有合并；连通图（含带桥、割点、树）完整。
- `vertex_connectivity()` 枚举点对 + 拆点最大流，适合小图。
- `minimum_weight_perfect_matching()` 是精确子集 DP，O(2^n · n²)，n 大不要用。
- `hamiltonian_path()` / `hamiltonian_cycle()` 回溯精确搜索，最坏 O(n!)。
- `postman()` 只支持无向、非负权、连通图。
- `flow_matching()` 只支持二分图；`hungarian()` 求的是最大权匹配，不是最大基数匹配（最大基数用 `bipartite_matching()` / `maximum_matching()`）。
- `max_flow()` 是 Ford-Fulkerson，`edmonds_karp()` 是 BFS 增广，C++ 侧另有 Dinic。

## 修改与扩展

1. 算法实现加到 [mygraph/algorithms.py](mygraph/algorithms.py) 对应类型类；有向图不适用时在 `_GraphBase` 加默认提示。
2. 在 [mygraph/graph.py](mygraph/graph.py) 的 `Graph` 加同名转发，把 `1..n` 映射回原顶点名。
3. 在 [tests/test_graph.py](tests/test_graph.py) 加正例、反例、边界用例。
4. 跑全量单测和 demo，再更新本文档和 [AGENT.md](AGENT.md)。
