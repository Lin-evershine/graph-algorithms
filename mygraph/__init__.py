# 图的面向对象实现，用法：
#   from mygraph import Graph
#   g = Graph(directed=True, weighted=True)
#   g.add_vertex(0)
#   g.add_vertex(1)
#   g.add_edge(0, 1, 3)
#
# 也可以直接用 8 个类型类，顶点是 1..n：
#   from mygraph import UndirectedUnweightedSimpleGraph
#   g = UndirectedUnweightedSimpleGraph(3, [(1, 2), (2, 3)])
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
from .graph import Edge, Graph
