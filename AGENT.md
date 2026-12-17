# AGENT.md — mygraph 使用、验收与扩展说明

给 AI 代理和协作者看。先读 [README.md](README.md)，再按本文操作。

## 0. Agent 操作流程：下载 → 启动 → 测试 → 得出结论

### 1）下载

```bash
git clone https://github.com/Lin-evershine/graph-algorithms.git
cd graph-algorithms
```

SSH 也可以：`git clone git@github.com:Lin-evershine/graph-algorithms.git`。

下载后应该看到 `README.md`、`AGENT.md`、`mygraph/`、`tests/`。不需要 `pip install`，不需要虚拟环境，不需要联网。

### 2）启动

要求 Python 3.10+；只用标准库。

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

期望：输出 `startup OK`，退出码 0。能成功 import 并跑通上面的小例子，才算启动成功。

### 3）测试

```bash
python3 -B -m unittest discover -s tests -t .
python3 -B demo.py
```

期望：

- unittest 最后输出 `Ran 318 tests in ...` 和 `OK`，退出码 0；
- `demo.py` 退出码 0，没有 traceback。

C++ 版（可选，和 Python 测试分开算）：

```bash
CCACHE_DISABLE=1 g++ -std=c++17 -O2 -I. your_test.cpp -o your_test
./your_test
```

`graph_algorithms.cpp` 没有 `main`，`your_test.cpp` 里 `#include "graph_algorithms.cpp"` 后接 `main`。不要用 `bits/stdc++.h`。

### 4）得出结论

只有下面全部满足，才在报告里写「通过」：

1. `python3 --version` 满足 3.10+；
2. unittest 输出包含 `Ran 318 tests` 和 `OK`，退出码 0；
3. `demo.py` 退出码 0、无 traceback；
4. 启动脚本输出 `startup OK`、退出码 0。

报告模板：

```text
结论：通过 / 不通过
环境：Python x.y.z
下载：git clone ...（可写 commit）
命令与结果：
- python3 -B -m unittest discover -s tests -t . -> Ran 318 tests ... OK
- python3 -B demo.py -> exit 0
- 启动脚本 -> startup OK
未验证项：C++ 编译 / 大图性能 / 其余限制
```

失败时保留 stderr，指出失败的测试名和断言，不要为了通过去改测试；没有实际运行的命令不要写成通过。C++ 版目前没有同步 Python 侧新增的连通度、哈密顿、匈牙利、平面嵌入等算法；平面嵌入对不连通图按分量返回面，外表面没有合并。不要把「测试通过」扩大成「所有限制都解决」。

## 1. 工作边界

- **只改库和文档**：[mygraph/](mygraph)、[tests/test_graph.py](tests/test_graph.py)、[demo.py](demo.py)、[README.md](README.md)、[AGENT.md](AGENT.md)、[graph_algorithms.cpp](graph_algorithms.cpp)。
- **不要改作业文件**：`my图*.cpp`、`my图7/8/9.py`、`训练1.py`、`my图14_肥鱼平面图.cpp` 等是用户作业/验证程序，不是库的一部分。
- 改前备份到系统临时目录（用 `BACKUP_DIR` 指定），例如：
  ```bash
  cp mygraph/algorithms.py "$BACKUP_DIR/algorithms_before_xxx.py"
  cp mygraph/graph.py "$BACKUP_DIR/graph_before_xxx.py"
  ```
- 不要删除 `tests/`、用户文件和历史备份。
- 没有用户授权，不要 `git commit` / `git push`。
- 结论只写实测过的；未验证的明确写「未验证」。

## 2. 环境

- 工作目录：仓库根目录
- Python 3.10+，只用标准库，不依赖 `networkx`、`pip` 或虚拟环境。
- C++ 编译器：`g++ -std=c++17`。
- 本机 `ccache` 在沙箱下可能报权限错误，C++ 编译前加 `CCACHE_DISABLE=1`。

## 3. 验收命令

```bash
# 在仓库根目录执行

python3 --version
python3 -B -m unittest discover -s tests -t .
# 期望：Ran 318 tests ... OK

python3 -B demo.py
# 期望：退出码 0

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
assert g.hamiltonian_path() == [0, 1, 2]
assert g.planar_embedding() is not None
print("smoke OK")
PY
```

C++ 版（可选）：

```bash
# 在仓库根目录执行
CCACHE_DISABLE=1 g++ -std=c++17 -O2 -I. your_test.cpp -o your_test
./your_test
```

`graph_algorithms.cpp` 没有 `main`；测试文件里 `#include "graph_algorithms.cpp"` 后接 `main`，或者把题目 `main` 接在文件末尾。C++ 版目前覆盖核心算法、FF/Dinic 最大流、`PlanarChecker` 快速平面判定，**没有同步** Python 侧后来新增的连通度、哈密顿、匈牙利、平面嵌入等算法。

## 4. 代码结构

```text
mygraph/
  __init__.py      # 导出 Graph、Edge 和 8 个类型类
  graph.py         # 顶层 Graph：任意顶点名，负责 _as_algo 映射、转发、图运算
  algorithms.py    # _GraphBase 默认提示 + 8 个类型类 + 算法实现
tests/test_graph.py  # unittest，当前 318 项
demo.py            # 演示脚本
README.md          # 面向用户的用法与检测说明
AGENT.md           # 本文件
```

- `Graph` 的顶点名可以是任意可哈希对象；内部通过 `_as_algo()` 映射成 `1..n`，算法在类型类上跑，再映射回原名。
- 8 个类型类的名字就是 `(有向/无向)(加权/无权)(简单/多重)Graph`。
- 有向图不适用的无向算法，在 `_GraphBase` 里有默认提示（`print` + `return None`）。

## 5. 接口契约

- 失败：`print` 中文提示，返回 `None` / `False`，不抛异常。
- 无向 `degree` 自环算 2；有向 `degree(v, mode)` 支持 `"in"` / `"out"` / `"total"`。
- 边编号从 0 开始，删除后不复用。
- 关键返回类型（改代码/写测试前先对齐）：

| 接口 | 返回 |
| --- | --- |
| `maximum_matching_edges()` | 边列表 `[(u, v), ...]`（不是子图） |
| `perfect_matching()` | 完美匹配边列表；不存在 `None` |
| `maximal_matching()` / `minimum_edge_cover()` | 匹配/边覆盖子图 `Graph` |
| `hungarian()` | `(最大权, 匹配边列表)`；非二分图返回 `None` |
| `flow_matching()` | 二分图最大匹配数，独立最大流实现 |
| `edge_disjoint_paths(s, t)` / `vertex_disjoint_paths(s, t)` | 路径列表，每条是顶点序列 |
| `planar_embedding()` | 面列表；连通图完整；不连通图按分量返回面并集 |
| `dual_graph()` | 对偶图，顶点是面编号 `0..k-1` |
| `face_coloring()` | `{面编号: 颜色}` |
| `condensation()` | `(每个分量的顶点列表, 缩点 DAG)`；DAG 顶点 `1..k` |
| `minimum_weight_perfect_matching()` | `(最小权, 匹配边列表)`；不存在 `None` |
| `min_cut(s, t)` | `(最大流值, 割边列表)` |
| `five_color()` / `greedy_vertex_coloring()` | `{顶点: 颜色}` |
| `hungarian()` | 最大权匹配，不是最大基数匹配 |

最大基数匹配用 `bipartite_matching()`（二分图）或 `maximum_matching()`（一般图）。

## 6. 已知限制（不要声称超出）

- `planar_embedding()`：不连通平面图按每个连通分量分别返回面，外表面没有合并；连通图（含桥、割点、树）完整。
- `vertex_connectivity()`：枚举点对 + 拆点最大流，适合小图。
- `minimum_weight_perfect_matching()`：精确子集 DP，O(2^n · n²)，n 大不可用。
- `hamiltonian_path()` / `hamiltonian_cycle()`：回溯精确搜索，最坏 O(n!)。
- `postman()`：只支持无向、非负权、连通图；不连通或负权返回 `None`。
- `flow_matching()`、`hungarian()`：只对二分图有意义。
- `max_flow()`：Ford-Fulkerson；`edmonds_karp()`：BFS 增广；C++ 侧有 `dinic_max_flow()`。
- C++ 版没有同步本轮新增算法；不要拿 C++ 版声称支持它们。

## 7. 常见故障排查

| 现象 | 原因 / 处理 |
| --- | --- |
| `AttributeError: 'list' object has no attribute 'list_edges'` | `maximum_matching_edges()` 已改为返回边列表；用 `len(edges)` 或直接打印，原 demo 已修 |
| 测试里拿 `hungarian()` 和 int 比较 | `hungarian()` 返回 `(最大权, 匹配边列表)`，取 `res[0]` / `res[1]` |
| `perfect_matching()` 上调用 `.edge_count()` | 已改为返回边列表；用 `len(pm)` |
| `edge_disjoint_paths` / `vertex_disjoint_paths` 和数字比较 | 已改为返回路径列表；用 `len(paths)` |
| `planar_embedding()` 返回 `None` | 图非平面、有向，或内部块嵌入失败；不连通图返回各分量面的并集而不是 `None` |
| `flow_matching()` / `hungarian()` 返回 `None` | 图不是二分图，或有向图 |
| `postman()` 返回 `None` | 图不连通、有负权或有向图 |
| `ccache` 权限报错 | 编译前加 `CCACHE_DISABLE=1` |
| 出现了 `__pycache__` | 用 `python3 -B` 运行 |

## 8. 扩展步骤

1. 在 [mygraph/algorithms.py](mygraph/algorithms.py) 对应类型类里加实现；有向图不适用时在 `_GraphBase` 加默认提示。
2. 在 [mygraph/graph.py](mygraph/graph.py) 加同名转发，映射原顶点名和返回值。
3. 在 [tests/test_graph.py](tests/test_graph.py) 补正例、反例、边界用例（有向拒绝、空图、孤立点、字符串顶点名）。
4. 跑全量单测和 demo。
5. 更新 [README.md](README.md) 的接口表和已知限制。

## 9. 交付前检查表

- [ ] `python3 -B -m unittest discover -s tests -t .` 全绿
- [ ] `python3 -B demo.py` 退出码 0
- [ ] 新增/修改接口在 `Graph` 和类型类两侧都有转发/默认提示
- [ ] 测试覆盖新接口的正例、反例、边界
- [ ] README/AGENT 的接口、返回类型、限制与实际一致
- [ ] 没有改动 `my图*`、`训练1.py` 等作业文件
- [ ] 没有 git commit/push（除非用户明确要求）
