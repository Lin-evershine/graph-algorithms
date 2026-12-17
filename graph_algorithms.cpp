
// ======================================================================
// C++ 图算法头文件
//
// 顶点：1..n（int n）
// 无权边：(u, v)，权按 1
// 有权边：add_edge(u, v, w)
//
// 失败约定：不抛异常，不打印；
//   数值类返回 -1，容器类返回空，判定类返回 false。
// ======================================================================

// ======================================================================
// 接口速查
//
// 构造：
//   Graph g(n);                    // 无权、无向、简单
//   Graph g(n, {{1,2},{2,3}});     // 无权、无向、简单
//   Graph g(n, false, true);       // 有权、无向
//   g.add_edge(u, v, w);           // 加边，权默认 1
//
// 约定：
//   - 失败不抛异常、不打印
//   - 数值返回 -1，容器返回空，判定返回 false
//   - 顶点编号 1..n
// ======================================================================
//
// ---------------- 路径 / 最短路 ----------------
// dfs_path(a,b)          用途：DFS 一条路径      返回：vector<int> 顶点序列，空不可达
// bfs_distance(a,b)      用途：无权 BFS 距离     返回：long long，-1 不可达
// shortest_distance(a,b) 用途：两点最短路       返回：long long，-1 不可达/负环
// dijkstra(s)            用途：非负权单源       返回：vector<long long>，-1 不可达；负权空
// shortest_distances(s)  用途：单源所有点       返回：vector<long long>，-1 不可达；负环空
// all_pairs_shortest_distances() 用途：Floyd   返回：二维表；负环空
//
// ---------------- 连通 / 双连通 ----------------
// components()           用途：连通分支         返回：vector<vector<int>>
// cut_vertices()         用途：割点             返回：vector<int> 升序
// blocks()               用途：点双连通块       返回：vector<vector<int>> 顶点集
//
// ---------------- 二分 / 匹配 / 覆盖 ----------------
// is_bipartite()         用途：二分判定         返回：bool
// bipartite_matching()   用途：二分 HK          返回：int；非二分 -1
// maximum_matching()     用途：最大匹配         返回：int；二分 HK，一般 Blossom
// maximum_matching_edges() 用途：匹配边        返回：vector<pair<int,int>>
// maximal_matching()     用途：贪心极大匹配     返回：vector<pair<int,int>>
// minimum_edge_cover()   用途：最小边覆盖       返回：vector<pair<int,int>>；孤立点空
//
// ---------------- 欧拉 / 生成树 ----------------
// is_eulerian()          用途：欧拉判定         返回：bool
// euler_trail()          用途：欧拉迹           返回：vector<int> 顶点序列；空不存在
// kruskal() / prim()     用途：最小生成森林     返回：vector<pair<int,int>> 边集
//
// ---------------- 有向 ----------------
// strongly_connected_components() 用途：SCC    返回：vector<vector<int>>；无向空
// strong_orientation()   用途：强连通定向       返回：vector<pair<int,int>> 有向边；空失败
//
// ---------------- 染色 / 平面 / 流 ----------------
// edge_coloring()        用途：边染色           返回：vector<int> 按边顺序；有向空
// is_planar()            用途：平面性判定       返回：bool；有向 false
// max_flow(s,t)          用途：最大流 FF        返回：long long；-1 参数错/负容量
// dinic_max_flow(s,t)    用途：最大流 Dinic     返回：long long；-1 参数错/负容量
// ======================================================================

#include <vector>
#include <utility>
#include <queue>
#include <stack>
#include <algorithm>
#include <limits>
#include <set>
#include <map>
#include <tuple>
#include <numeric>
#include <functional>
#include <unordered_set>
#include <unordered_map>
#include <cstring>
#include <cstdint>

using namespace std;

class PlanarChecker{
private:
    int n, m;
    vector<pair<int,int>> edges;
    vector<int> adj_to, adj_eid, adj_head;   // CSR 邻接：邻居 / 边号 / 每点起点
    vector<int> H;
    vector<int> father;
    vector<int> dep;
    vector<vector<int>> mian;
    vector<vector<uint64_t>> f_set;   // 每个面的点集，bitset
    vector<char> in_H;
    vector<char> vert_in_H;
    int H_size;
    vector<vector<int>> pian_bian, pian_fu;   // 活动片段：边 / 固定点（固定点=附着点）
    vector<int> huo;                          // 活动片段编号
    vector<int> bian_pian;                    // 初始片段划分的边标记
    vector<int> bian_mark, sheng_mark, group_mark, p_mark, inner_mark;   // 轮次标记
    int bian_round, sheng_round, group_round, p_round;
    vector<int> dian_vis;
    vector<int> fu_mark;
    vector<int> vis_p, fa_p, fa_eid;
    vector<int> tmp_P, tmp_Peid, tmp_cyc, tmp_seg1, tmp_seg2, tmp_inner, tmp_m1, tmp_m2, tmp_sheng, tmp_cand;
    vector<int> ke_cnt, ke_face;
    vector<vector<uint64_t>> dian_mian;   // 点 -> 它所在的面（bitset）
    vector<vector<int>> tmp_lin;              // sheng 的临时邻接
    vector<int> tmp_lin_mark, tmp_touched;
    vector<int> bfs_q, bfs_dist;
    int bfs_t;
    int lin_round;
    int vis_round;
    int pian_id;
    bool ke_ping_mian = true;
    void get_lin_dian(){
        adj_head.assign(n + 2, 0);
        for(int i = 0; i < m; i++){
            adj_head[edges[i].first + 1]++;
            adj_head[edges[i].second + 1]++;
        }
        for(int i = 1; i <= n + 1; i++) adj_head[i] += adj_head[i - 1];
        adj_to.resize(2 * m);
        adj_eid.resize(2 * m);
        vector<int> pos = adj_head;
        for(int i = 0; i < m; i++){
            int u = edges[i].first, v = edges[i].second;
            adj_to[pos[u]] = v;
            adj_eid[pos[u]] = i;
            pos[u]++;
            adj_to[pos[v]] = u;
            adj_eid[pos[v]] = i;
            pos[v]++;
        }
    }
    bool dfs_quan(int u, int fa){
        for(int k = adj_head[u]; k < adj_head[u + 1]; k++){
            int v = adj_to[k];
            if(v == fa) continue;
            if(dep[v] == -1){
                dep[v] = dep[u] + 1;
                father[v] = u;
                if(dfs_quan(v, u)) return true;
            }
            else if(dep[v] < dep[u]){
                H.clear();
                int x = u;
                while(x != v){
                    H.push_back(x);
                    x = father[x];
                }
                H.push_back(v);
                reverse(H.begin(), H.end());
                return true;
            }
        }
        return false;
    }
    void get_quan(){
        father.assign(n+1, -1);
        dep.assign(n+1, -1);
        for(int i = 1; i <= n; i++){
            if(dep[i] == -1 && adj_head[i] < adj_head[i + 1]){
                dep[i] = 0;
                if(dfs_quan(i, -1)) return;
            }
        }
    }
    void get_mian(){
        mian.clear();
        f_set.clear();
        mian.push_back(H);
        vector<int> tmp = H;
        reverse(tmp.begin(), tmp.end());
        mian.push_back(tmp);
        int W = (n + 64) / 64;
        f_set.assign(2, vector<uint64_t>(W, 0));
        int W2 = (m + 64) / 64;
        dian_mian.assign(n+1, vector<uint64_t>(W2, 0));
        for(int v : H){
            f_set[0][v >> 6] |= 1ULL << (v & 63);
            f_set[1][v >> 6] |= 1ULL << (v & 63);
            dian_mian[v][0] |= 1ULL;
            dian_mian[v][1 >> 6] |= 1ULL << (1 & 63);
        }
    }
    int find_eid(int u, int v){
        for(int k = adj_head[u]; k < adj_head[u + 1]; k++){
            if(adj_to[k] == v) return adj_eid[k];
        }
        return -1;
    }
    void biao_ji_H(){
        in_H.assign(m, 0);
        vert_in_H.assign(n+1, 0);
        for(int i = 0; i < (int)H.size(); i++){
            in_H[find_eid(H[i], H[(i + 1) % H.size()])] = true;
            vert_in_H[H[i]] = true;
        }
        H_size = H.size();
    }
    // 初始：一次性把所有片段分出来
    void dfs_pian_duan(int u, int id, int pian_id){
        for(int k = adj_head[u]; k < adj_head[u + 1]; k++){
            int v = adj_to[k], eid = adj_eid[k];
            if(in_H[eid] || bian_pian[eid]) continue;
            bian_pian[eid] = 1;
            pian_bian[id].push_back(eid);
            if(vert_in_H[v]){
                if(fu_mark[v] != pian_id){
                    fu_mark[v] = pian_id;
                    pian_fu[id].push_back(v);
                }
            }
            else if(dian_vis[v] != pian_id){
                dian_vis[v] = pian_id;
                dfs_pian_duan(v, id, pian_id);
            }
        }
    }
    void get_all_pian(){
        bian_pian.assign(m, 0);
        for(int e = 0; e < m; e++){
            if(in_H[e] || bian_pian[e]) continue;
            int u = edges[e].first, v = edges[e].second;
            pian_bian.push_back({});
            pian_fu.push_back({});
            int id = (int)pian_bian.size() - 1;
            huo.push_back(id);
            if(vert_in_H[u] && vert_in_H[v]){
                bian_pian[e] = 1;
                pian_bian[id].push_back(e);
                pian_fu[id].push_back(u);
                pian_fu[id].push_back(v);
                continue;
            }
            ++pian_id;
            bian_pian[e] = 1;
            pian_bian[id].push_back(e);
            if(vert_in_H[u]){
                if(fu_mark[u] != pian_id){
                    fu_mark[u] = pian_id;
                    pian_fu[id].push_back(u);
                }
            }
            else {
                dian_vis[u] = pian_id;
                dfs_pian_duan(u, id, pian_id);
            }
            if(vert_in_H[v]){
                if(fu_mark[v] != pian_id){
                    fu_mark[v] = pian_id;
                    pian_fu[id].push_back(v);
                }
            }
            else if(dian_vis[v] != pian_id){
                dian_vis[v] = pian_id;
                dfs_pian_duan(v, id, pian_id);
            }
        }
    }
    // 局部重划：只对 B 剩下的边重新分组
    void dfs_remake(int u, int id, vector<int> &nb, vector<int> &nf){
        for(int k = adj_head[u]; k < adj_head[u + 1]; k++){
            int v = adj_to[k], eid = adj_eid[k];
            if(sheng_mark[eid] != sheng_round || group_mark[eid] == group_round) continue;
            group_mark[eid] = group_round;
            nb.push_back(eid);
            if(vert_in_H[v]){
                if(fu_mark[v] != id){
                    fu_mark[v] = id;
                    nf.push_back(v);
                }
            }
            else if(dian_vis[v] != id){
                dian_vis[v] = id;
                dfs_remake(v, id, nb, nf);
            }
        }
    }
    void remake_pian(int B, const vector<int> &sheng){
        pian_bian[B].clear();
        pian_fu[B].clear();
        if(sheng.empty()) return;
        ++sheng_round;
        for(int e : sheng) sheng_mark[e] = sheng_round;
        ++group_round;
        bool first = true;
        for(int e : sheng){
            if(group_mark[e] == group_round) continue;
            vector<int> nb, nf;
            int u = edges[e].first, v = edges[e].second;
            if(vert_in_H[u] && vert_in_H[v]){
                group_mark[e] = group_round;
                nb.push_back(e);
                nf.push_back(u);
                nf.push_back(v);
            }
            else{
                ++pian_id;
                group_mark[e] = group_round;
                nb.push_back(e);
                if(vert_in_H[u]){
                    if(fu_mark[u] != pian_id){ fu_mark[u] = pian_id; nf.push_back(u); }
                }
                else{
                    dian_vis[u] = pian_id;
                    dfs_remake(u, pian_id, nb, nf);
                }
                if(vert_in_H[v]){
                    if(fu_mark[v] != pian_id){ fu_mark[v] = pian_id; nf.push_back(v); }
                }
                else if(dian_vis[v] != pian_id){
                    dian_vis[v] = pian_id;
                    dfs_remake(v, pian_id, nb, nf);
                }
            }
            if(first){
                pian_bian[B] = nb;
                pian_fu[B] = nf;
                first = false;
            }
            else{
                pian_bian.push_back(nb);
                pian_fu.push_back(nf);
                huo.push_back((int)pian_bian.size() - 1);
            }
        }
    }
    // 在片段 B 的边上找两个固定点之间的一条路
    void bfs_p(int s){
        int qh = 0, qt = 0;
        ++vis_round;
        vis_p[s] = vis_round;
        bfs_dist[s] = 0;
        bfs_q[qt++] = s;
        int best = -1;
        bfs_t = -1;
        while(qh < qt){
            int u = bfs_q[qh++];
            for(int k = adj_head[u]; k < adj_head[u + 1]; k++){
                int v = adj_to[k], eid = adj_eid[k];
                if(bian_mark[eid] != bian_round || vis_p[v] == vis_round) continue;
                vis_p[v] = vis_round;
                fa_p[v] = u;
                fa_eid[v] = eid;
                bfs_dist[v] = bfs_dist[u] + 1;
                if(vert_in_H[v]){
                    if(v != s && bfs_dist[v] > best){
                        best = bfs_dist[v];
                        bfs_t = v;
                    }
                    continue;
                }
                bfs_q[qt++] = v;
            }
        }
    }
public:
    PlanarChecker(int n, const vector<pair<int,int>> &edges){
        this->n = n;
        this->m = edges.size();
        this->edges = edges;
        get_lin_dian();
        dian_vis.assign(n+1, 0);
        fu_mark.assign(n+1, 0);
        vis_p.assign(n+1, 0);
        fa_p.assign(n+1, -1);
        fa_eid.assign(n+1, -1);
        tmp_lin.assign(n+1, {});
        tmp_lin_mark.assign(n+1, 0);
        bfs_q.assign(n+1, 0);
        bfs_dist.assign(n+1, 0);
        lin_round = 0;
        vis_round = 0;
        bian_mark.assign(m, 0);
        sheng_mark.assign(m, 0);
        group_mark.assign(m, 0);
        p_mark.assign(m, 0);
        inner_mark.assign(n + 1, 0);
        bian_round = 0;
        sheng_round = 0;
        group_round = 0;
        p_round = 0;
        pian_id = 0;
        get_quan();
        get_mian();
        biao_ji_H();
        get_all_pian();
        while(H_size < m){
            int pian_cnt = (int)huo.size();
            ke_cnt.assign(pian_cnt, 0);
            ke_face.assign(pian_cnt, -1);
            int Bidx = -1;
            for(int idx = 0; idx < pian_cnt; idx++){
                int i = huo[idx];
                auto &fu = pian_fu[i];
                int cnt = 0, first = -1;
                int W3 = (int)dian_mian[fu[0]].size();
                for(int w = 0; w < W3 && cnt < 2; w++){
                    uint64_t r = ~0ULL;
                    for(int x : fu) r &= dian_mian[x][w];
                    if(r){
                        if(cnt == 0) first = w * 64 + __builtin_ctzll(r);
                        cnt += __builtin_popcountll(r);
                    }
                }
                ke_cnt[idx] = cnt;
                if(first >= 0) ke_face[idx] = first;
                if(cnt == 0){
                    ke_ping_mian = false;
                    return;
                }
                if(cnt == 1){
                    Bidx = idx;
                    break;
                }
            }
            if(Bidx == -1) Bidx = 0;
            int B = huo[Bidx];
            int f = ke_face[Bidx];
            int s = pian_fu[B][0];
            ++bian_round;
            for(int e : pian_bian[B]) bian_mark[e] = bian_round;
            bfs_p(s);
            int t = bfs_t;
            tmp_P.clear();
            tmp_Peid.clear();
            int x = t;
            while(x != s && x != -1){
                tmp_P.push_back(x);
                tmp_Peid.push_back(fa_eid[x]);
                x = fa_p[x];
            }
            tmp_P.push_back(s);
            reverse(tmp_P.begin(), tmp_P.end());
            reverse(tmp_Peid.begin(), tmp_Peid.end());
            // 把 P 映射到面 f：f 的边界按 P 的两个端点切成两段，各接上 P
            tmp_cyc.swap(mian[f]);
            int len = (int)tmp_cyc.size();
            int ia = -1, ib = -1;
            for(int k = 0; k < len; k++){
                if(tmp_cyc[k] == tmp_P.front()) ia = k;
                if(tmp_cyc[k] == tmp_P.back()) ib = k;
            }
            tmp_seg1.clear();
            tmp_seg2.clear();
            for(int k = ia; ; k = (k + 1) % len){
                tmp_seg1.push_back(tmp_cyc[k]);
                if(k == ib) break;
            }
            for(int k = ib; ; k = (k + 1) % len){
                tmp_seg2.push_back(tmp_cyc[k]);
                if(k == ia) break;
            }
            tmp_inner.clear();
            for(int k = 1; k + 1 < (int)tmp_P.size(); k++) tmp_inner.push_back(tmp_P[k]);
            tmp_m1.clear();
            tmp_m1.insert(tmp_m1.end(), tmp_seg1.begin(), tmp_seg1.end());
            for(int k = (int)tmp_inner.size() - 1; k >= 0; k--) tmp_m1.push_back(tmp_inner[k]);
            tmp_m2.clear();
            tmp_m2.insert(tmp_m2.end(), tmp_seg2.begin(), tmp_seg2.end());
            for(int k = 0; k < (int)tmp_inner.size(); k++) tmp_m2.push_back(tmp_inner[k]);
            mian[f].swap(tmp_m1);
            int W = (n + 64) / 64;
            fill(f_set[f].begin(), f_set[f].end(), 0);
            for(int v : mian[f]) f_set[f][v >> 6] |= 1ULL << (v & 63);
            mian.push_back(tmp_m2);
            f_set.push_back(vector<uint64_t>(W, 0));
            for(int v : mian.back()) f_set.back()[v >> 6] |= 1ULL << (v & 63);
            // 更新 H
            for(int i = 0; i + 1 < (int)tmp_P.size(); i++){
                in_H[tmp_Peid[i]] = 1;
                H_size++;
            }
            for(int i = 1; i + 1 < (int)tmp_P.size(); i++) vert_in_H[tmp_P[i]] = 1;
            // 更新点 -> 面 bitset
            int f2 = (int)mian.size() - 1;
            for(int q = 0; q < (int)tmp_cyc.size(); q++){
                int x = tmp_cyc[q];
                dian_mian[x][f >> 6] &= ~(1ULL << (f & 63));
                if((f_set[f][x >> 6] >> (x & 63)) & 1ULL) dian_mian[x][f >> 6] |= 1ULL << (f & 63);
                if((f_set[f2][x >> 6] >> (x & 63)) & 1ULL) dian_mian[x][f2 >> 6] |= 1ULL << (f2 & 63);
            }
            for(int q = 0; q < (int)tmp_inner.size(); q++){
                int x = tmp_inner[q];
                dian_mian[x][f >> 6] |= 1ULL << (f & 63);
                dian_mian[x][f2 >> 6] |= 1ULL << (f2 & 63);
            }
            // 只更新片段 B：拿掉 P 的边，剩下重新分组
            ++p_round;
            for(int e : tmp_Peid) p_mark[e] = p_round;
            for(int v : tmp_inner) inner_mark[v] = p_round;
            tmp_sheng.clear();
            for(int e : pian_bian[B]){
                if(p_mark[e] != p_round) tmp_sheng.push_back(e);
            }
            if(tmp_sheng.empty()){
                huo[Bidx] = huo.back();
                huo.pop_back();
            }
            else{
                remake_pian(B, tmp_sheng);
            }
        }
    }
    bool check(){
        return ke_ping_mian;
    }
};


struct Edge {
    int u, v;
    long long w;
};

class Graph {
public:
    int n;
    bool directed, weighted, simple;
    std::vector<Edge> edges;
    std::vector<std::vector<int>> adj;
    std::unordered_set<long long> edge_set;

    Graph(int n_, bool directed_ = false, bool weighted_ = false,
          bool simple_ = true)
        : n(n_), directed(directed_), weighted(weighted_), simple(simple_),
          adj(n_ + 1) {}

    Graph(int n_, const std::vector<std::pair<int, int>>& es,
          bool directed_ = false, bool weighted_ = false, bool simple_ = true)
        : n(n_), directed(directed_), weighted(weighted_), simple(simple_),
          adj(n_ + 1) {
        for (const auto& e : es) add_edge(e.first, e.second, 1);
    }

    long long edge_key(int u, int v) const {
        if (!directed && u > v) std::swap(u, v);
        return 1LL * u * (n + 1) + v;
    }

    void add_edge(int u, int v, long long w = 1) {
        if (u < 1 || u > n || v < 1 || v > n) return;
        if (simple) {
            if (u == v) return;
            long long k = edge_key(u, v);
            if (edge_set.count(k)) return;
            edge_set.insert(k);
        }
        int eid = (int)edges.size();
        edges.push_back({u, v, weighted ? w : 1});
        adj[u].push_back(eid);
        if (!directed && u != v) adj[v].push_back(eid);
    }

    int other(int eid, int u) const {
        return edges[eid].u == u ? edges[eid].v : edges[eid].u;
    }

    int degree(int v) const {
        int d = 0;
        for (int eid : adj[v]) {
            if (directed && edges[eid].u != v) continue;
            d += weighted ? (int)edges[eid].w : 1;
        }
        return d;
    }

    // ---------------- 路径 / 最短路 ----------------

    // DFS 找 a 到 b 的一条路径，返回顶点序列；不可达返回空
    std::vector<int> dfs_path(int a, int b) const {
        if (a < 1 || a > n || b < 1 || b > n) return {};
        std::vector<int> parent(n + 1, -1);
        std::vector<char> vis(n + 1, 0);
        std::stack<int> st;
        st.push(a);
        vis[a] = 1;
        while (!st.empty()) {
            int u = st.top();
            st.pop();
            if (u == b) break;
            for (int eid : adj[u]) {
                int v = directed ? edges[eid].v : other(eid, u);
                if (!vis[v]) {
                    vis[v] = 1;
                    parent[v] = u;
                    st.push(v);
                }
            }
        }
        if (!vis[b]) return {};
        std::vector<int> path;
        for (int x = b; x != -1; x = parent[x]) path.push_back(x);
        std::reverse(path.begin(), path.end());
        return path;
    }

    // 无权 BFS 距离；不可达返回 -1
    long long bfs_distance(int a, int b) const {
        if (a < 1 || a > n || b < 1 || b > n) return -1;
        std::vector<long long> dist(n + 1, -1);
        std::queue<int> q;
        dist[a] = 0;
        q.push(a);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            if (u == b) break;
            for (int eid : adj[u]) {
                int v = directed ? edges[eid].v : other(eid, u);
                if (dist[v] == -1) {
                    dist[v] = dist[u] + 1;
                    q.push(v);
                }
            }
        }
        return dist[b];
    }

    // 两点最短路：无权 BFS，有权 Bellman-Ford；不可达/负环返回 -1
    long long shortest_distance(int a, int b) const {
        if (a < 1 || a > n || b < 1 || b > n) return -1;
        if (!weighted) return bfs_distance(a, b);
        std::vector<long long> d = bellman_ford(a);
        if (d.empty()) return -1;
        return d[b];
    }

    // 非负权单源最短路；负权返回空
    std::vector<long long> dijkstra(int s) const {
        if (s < 1 || s > n) return {};
        for (const auto& e : edges) {
            if (weighted && e.w < 0) return {};
        }
        const long long INF = std::numeric_limits<long long>::max() / 4;
        std::vector<long long> dist(n + 1, INF);
        dist[s] = 0;
        using P = std::pair<long long, int>;
        std::priority_queue<P, std::vector<P>, std::greater<P>> pq;
        pq.push({0, s});
        while (!pq.empty()) {
            auto [d, u] = pq.top();
            pq.pop();
            if (d != dist[u]) continue;
            for (int eid : adj[u]) {
                int v = directed ? edges[eid].v : other(eid, u);
                long long w = weighted ? edges[eid].w : 1;
                if (d + w < dist[v]) {
                    dist[v] = d + w;
                    pq.push({dist[v], v});
                }
            }
        }
        for (int i = 1; i <= n; ++i) {
            if (dist[i] == INF) dist[i] = -1;
        }
        return dist;
    }

    // 单源到所有点：无权 BFS，有权 Bellman-Ford；负环返回空
    std::vector<long long> shortest_distances(int s) const {
        if (s < 1 || s > n) return {};
        if (!weighted) {
            std::vector<long long> dist(n + 1, -1);
            std::queue<int> q;
            dist[s] = 0;
            q.push(s);
            while (!q.empty()) {
                int u = q.front();
                q.pop();
                for (int eid : adj[u]) {
                    int v = directed ? edges[eid].v : other(eid, u);
                    if (dist[v] == -1) {
                        dist[v] = dist[u] + 1;
                        q.push(v);
                    }
                }
            }
            return dist;
        }
        return bellman_ford(s);
    }

    // Floyd 全源最短路；负环返回空
    std::vector<std::vector<long long>> all_pairs_shortest_distances() const {
        const long long INF = std::numeric_limits<long long>::max() / 4;
        std::vector<std::vector<long long>> d(n + 1,
                                              std::vector<long long>(n + 1, INF));
        for (int i = 1; i <= n; ++i) d[i][i] = 0;
        for (const auto& e : edges) {
            long long w = weighted ? e.w : 1;
            d[e.u][e.v] = std::min(d[e.u][e.v], w);
            if (!directed) d[e.v][e.u] = std::min(d[e.v][e.u], w);
        }
        for (int k = 1; k <= n; ++k) {
            for (int i = 1; i <= n; ++i) {
                if (d[i][k] == INF) continue;
                for (int j = 1; j <= n; ++j) {
                    if (d[k][j] == INF) continue;
                    if (d[i][k] + d[k][j] < d[i][j]) {
                        d[i][j] = d[i][k] + d[k][j];
                    }
                }
            }
        }
        for (int i = 1; i <= n; ++i) {
            if (d[i][i] < 0) return {};
        }
        return d;
    }

    // ---------------- 连通性 / 双连通 ----------------

    // 无向图连通分支
    std::vector<std::vector<int>> components() const {
        if (directed) return {};
        std::vector<std::vector<int>> res;
        std::vector<char> seen(n + 1, 0);
        for (int s = 1; s <= n; ++s) {
            if (seen[s]) continue;
            std::vector<int> comp;
            std::stack<int> st;
            st.push(s);
            seen[s] = 1;
            while (!st.empty()) {
                int u = st.top();
                st.pop();
                comp.push_back(u);
                for (int eid : adj[u]) {
                    int v = other(eid, u);
                    if (!seen[v]) {
                        seen[v] = 1;
                        st.push(v);
                    }
                }
            }
            std::sort(comp.begin(), comp.end());
            res.push_back(comp);
        }
        return res;
    }

    // 无向图割点，升序
    std::vector<int> cut_vertices() const {
        if (directed) return {};
        std::vector<int> dfn(n + 1, 0), low(n + 1, 0), child(n + 1, 0);
        std::vector<char> is_cut(n + 1, 0);
        int timer = 0;
        for (int start = 1; start <= n; ++start) {
            if (dfn[start]) continue;
            dfn[start] = low[start] = ++timer;
            std::vector<std::tuple<int, int, int>> st;
            st.push_back({start, -1, 0});
            while (!st.empty()) {
                auto& [u, pe, idx] = st.back();
                if (idx < (int)adj[u].size()) {
                    int eid = adj[u][idx];
                    ++idx;
                    if (eid == pe) continue;
                    int v = other(eid, u);
                    if (!dfn[v]) {
                        ++child[u];
                        dfn[v] = low[v] = ++timer;
                        st.push_back({v, eid, 0});
                    } else {
                        low[u] = std::min(low[u], dfn[v]);
                    }
                } else {
                    int u2 = u, pe2 = pe;
                    st.pop_back();
                    if (!st.empty()) {
                        int pu = std::get<0>(st.back());
                        low[pu] = std::min(low[pu], low[u2]);
                        int ppe = std::get<1>(st.back());
                        if (ppe == -1) {
                            if (child[pu] > 1) is_cut[pu] = 1;
                        } else if (low[u2] >= dfn[pu]) {
                            is_cut[pu] = 1;
                        }
                    }
                    (void)pe2;
                }
            }
        }
        std::vector<int> res;
        for (int i = 1; i <= n; ++i) {
            if (is_cut[i]) res.push_back(i);
        }
        return res;
    }

    // 无向图点双连通分量（块），每个块返回顶点集
    std::vector<std::vector<int>> blocks(
        std::vector<std::vector<int>>* out_edges = nullptr) const {
        if (directed) return {};
        std::vector<int> dfn(n + 1, 0), low(n + 1, 0);
        int timer = 0;
        std::vector<int> estack;
        std::vector<std::vector<int>> res;

        for (int start = 1; start <= n; ++start) {
            if (dfn[start]) continue;
            dfn[start] = low[start] = ++timer;
            std::vector<std::tuple<int, int, int>> st;
            st.push_back({start, -1, 0});
            while (!st.empty()) {
                auto& [u, pe, idx] = st.back();
                if (idx < (int)adj[u].size()) {
                    int eid = adj[u][idx];
                    ++idx;
                    if (eid == pe) continue;
                    int v = other(eid, u);
                    if (!dfn[v]) {
                        estack.push_back(eid);
                        dfn[v] = low[v] = ++timer;
                        st.push_back({v, eid, 0});
                    } else if (dfn[v] < dfn[u]) {
                        estack.push_back(eid);
                        low[u] = std::min(low[u], dfn[v]);
                    }
                } else {
                    int u2 = u, pe2 = pe;
                    st.pop_back();
                    if (!st.empty()) {
                        int pu = std::get<0>(st.back());
                        low[pu] = std::min(low[pu], low[u2]);
                        if (low[u2] >= dfn[pu]) {
                            std::vector<int> vs, es;
                            while (!estack.empty()) {
                                int e = estack.back();
                                estack.pop_back();
                                es.push_back(e);
                                vs.push_back(edges[e].u);
                                vs.push_back(edges[e].v);
                                if (e == pe2) break;
                            }
                            std::sort(vs.begin(), vs.end());
                            vs.erase(std::unique(vs.begin(), vs.end()), vs.end());
                            res.push_back(vs);
                            if (out_edges) out_edges->push_back(es);
                        }
                    }
                }
            }
            if (!estack.empty()) {
                std::vector<int> vs, es;
                for (int e : estack) {
                    es.push_back(e);
                    vs.push_back(edges[e].u);
                    vs.push_back(edges[e].v);
                }
                estack.clear();
                std::sort(vs.begin(), vs.end());
                vs.erase(std::unique(vs.begin(), vs.end()), vs.end());
                res.push_back(vs);
                if (out_edges) out_edges->push_back(es);
            }
        }
        return res;
    }

    // ---------------- 二分图 / 匹配 / 覆盖 ----------------

    bool is_bipartite() const {
        if (directed) return false;
        std::vector<int> color(n + 1, -1);
        for (int s = 1; s <= n; ++s) {
            if (color[s] != -1) continue;
            std::queue<int> q;
            color[s] = 0;
            q.push(s);
            while (!q.empty()) {
                int u = q.front();
                q.pop();
                for (int eid : adj[u]) {
                    int v = other(eid, u);
                    if (color[v] == -1) {
                        color[v] = color[u] ^ 1;
                        q.push(v);
                    } else if (color[v] == color[u]) {
                        return false;
                    }
                }
            }
        }
        return true;
    }

    // 最大匹配：二分图用 HK，一般图用 Blossom；返回匹配数
    int maximum_matching() const {
        if (directed) return 0;
        std::vector<int> color;
        if (bipartite_color(color)) return hopcroft_karp(color);
        return blossom();
    }

    // 二分图最大匹配，非二分图返回 -1
    int bipartite_matching() const {
        std::vector<int> color;
        if (!bipartite_color(color)) return -1;
        return hopcroft_karp(color);
    }

    // 最大匹配的具体边
    std::vector<std::pair<int, int>> maximum_matching_edges() const {
        if (directed) return {};
        std::vector<int> color;
        std::vector<std::pair<int, int>> res;
        if (bipartite_color(color)) {
            std::vector<int> pair_l(n + 1, 0);
            hopcroft_karp_pairs(color, pair_l);
            for (int u = 1; u <= n; ++u) {
                if (pair_l[u]) res.push_back({u, pair_l[u]});
            }
        } else {
            std::vector<int> match(n + 1, -1);
            blossom_match(match);
            for (int u = 1; u <= n; ++u) {
                if (match[u] != -1 && u < match[u]) res.push_back({u, match[u]});
            }
        }
        return res;
    }

    // 贪心极大匹配
    std::vector<std::pair<int, int>> maximal_matching() const {
        if (directed) return {};
        std::vector<char> sat(n + 1, 0);
        std::vector<std::pair<int, int>> res;
        for (const auto& e : edges) {
            if (e.u == e.v || sat[e.u] || sat[e.v]) continue;
            res.push_back({e.u, e.v});
            sat[e.u] = sat[e.v] = 1;
        }
        return res;
    }

    // 最小边覆盖；有孤立点返回空
    std::vector<std::pair<int, int>> minimum_edge_cover() const {
        if (directed) return {};
        for (int v = 1; v <= n; ++v) {
            if (adj[v].empty()) return {};
        }
        std::vector<std::pair<int, int>> res = maximum_matching_edges();
        std::vector<char> covered(n + 1, 0);
        for (auto& p : res) covered[p.first] = covered[p.second] = 1;
        for (int v = 1; v <= n; ++v) {
            if (!covered[v]) {
                for (int eid : adj[v]) {
                    int w = other(eid, v);
                    res.push_back({v, w});
                    covered[v] = covered[w] = 1;
                    break;
                }
            }
        }
        return res;
    }

    // ---------------- 欧拉 / 生成树 ----------------

    bool is_eulerian() const {
        if (directed) return false;
        int start = -1;
        for (int v = 1; v <= n; ++v) {
            if (adj[v].empty()) continue;
            if (start == -1) start = v;
            if (degree(v) % 2) return false;
        }
        if (start == -1) return true;
        std::vector<char> seen(n + 1, 0);
        std::stack<int> st;
        st.push(start);
        seen[start] = 1;
        while (!st.empty()) {
            int u = st.top();
            st.pop();
            for (int eid : adj[u]) {
                int v = other(eid, u);
                if (!seen[v]) {
                    seen[v] = 1;
                    st.push(v);
                }
            }
        }
        for (int v = 1; v <= n; ++v) {
            if (!adj[v].empty() && !seen[v]) return false;
        }
        return true;
    }

    // 欧拉迹顶点序列；不存在返回空
    std::vector<int> euler_trail() const {
        if (directed) return {};
        int odd = 0, start = -1;
        for (int v = 1; v <= n; ++v) {
            if (adj[v].empty()) continue;
            if (degree(v) % 2) {
                ++odd;
                start = v;
            }
        }
        if (odd != 0 && odd != 2) return {};
        if (start == -1) {
            for (int v = 1; v <= n; ++v) {
                if (!adj[v].empty()) {
                    start = v;
                    break;
                }
            }
        }
        if (start == -1) return {};
        std::vector<char> used(edges.size(), 0);
        std::vector<int> ptr(n + 1, 0), circuit;
        std::stack<int> st;
        st.push(start);
        while (!st.empty()) {
            int u = st.top();
            bool advanced = false;
            while (ptr[u] < (int)adj[u].size()) {
                int eid = adj[u][ptr[u]];
                if (used[eid]) {
                    ++ptr[u];
                    continue;
                }
                used[eid] = 1;
                ++ptr[u];
                st.push(other(eid, u));
                advanced = true;
                break;
            }
            if (!advanced) {
                circuit.push_back(u);
                st.pop();
            }
        }
        std::reverse(circuit.begin(), circuit.end());
        return circuit;
    }

    // 最小生成森林，返回边集；有向图返回空
    std::vector<std::pair<int, int>> kruskal() const {
        if (directed) return {};
        std::vector<int> order(edges.size());
        std::iota(order.begin(), order.end(), 0);
        std::sort(order.begin(), order.end(), [&](int a, int b) {
            long long wa = weighted ? edges[a].w : 1;
            long long wb = weighted ? edges[b].w : 1;
            return wa < wb;
        });
        std::vector<int> parent(n + 1);
        std::iota(parent.begin(), parent.end(), 0);
        auto find = [&](int x) {
            int r = x;
            while (parent[r] != r) r = parent[r];
            while (parent[x] != x) {
                int p = parent[x];
                parent[x] = r;
                x = p;
            }
            return r;
        };
        std::vector<std::pair<int, int>> res;
        for (int eid : order) {
            int u = edges[eid].u, v = edges[eid].v;
            if (u == v) continue;
            int ru = find(u), rv = find(v);
            if (ru == rv) continue;
            parent[ru] = rv;
            res.push_back({u, v});
        }
        return res;
    }

    std::vector<std::pair<int, int>> prim() const {
        if (directed) return {};
        const long long INF = std::numeric_limits<long long>::max() / 4;
        std::vector<long long> key(n + 1, INF);
        std::vector<char> in(n + 1, 0);
        std::vector<int> pe(n + 1, -1);
        using P = std::pair<long long, int>;
        std::priority_queue<P, std::vector<P>, std::greater<P>> pq;
        std::vector<std::pair<int, int>> res;
        for (int s = 1; s <= n; ++s) {
            if (in[s]) continue;
            key[s] = 0;
            pq.push({0, s});
            while (!pq.empty()) {
                auto [d, u] = pq.top();
                pq.pop();
                if (in[u] || d != key[u]) continue;
                in[u] = 1;
                if (pe[u] != -1) res.push_back({edges[pe[u]].u, edges[pe[u]].v});
                for (int eid : adj[u]) {
                    int v = other(eid, u);
                    long long w = weighted ? edges[eid].w : 1;
                    if (!in[v] && w < key[v]) {
                        key[v] = w;
                        pe[v] = eid;
                        pq.push({w, v});
                    }
                }
            }
        }
        return res;
    }

    // ---------------- 有向图 ----------------

    // 强连通分量，每个分量升序
    std::vector<std::vector<int>> strongly_connected_components() const {
        if (!directed) return {};
        std::vector<int> dfn(n + 1, 0), low(n + 1, 0);
        std::vector<char> on(n + 1, 0);
        std::vector<int> stk;
        int timer = 0;
        std::vector<std::vector<int>> res;
        for (int s = 1; s <= n; ++s) {
            if (dfn[s]) continue;
            std::vector<std::tuple<int, int, int>> st;
            st.push_back({s, 0, 0});
            while (!st.empty()) {
                auto& [u, idx, init] = st.back();
                if (idx == 0 && init == 0) {
                    dfn[u] = low[u] = ++timer;
                    stk.push_back(u);
                    on[u] = 1;
                    init = 1;
                }
                if (idx < (int)adj[u].size()) {
                    int eid = adj[u][idx];
                    ++idx;
                    int v = edges[eid].v;
                    if (!dfn[v]) {
                        st.push_back({v, 0, 0});
                    } else if (on[v]) {
                        low[u] = std::min(low[u], dfn[v]);
                    }
                } else {
                    int u2 = u;
                    st.pop_back();
                    if (!st.empty()) {
                        int pu = std::get<0>(st.back());
                        low[pu] = std::min(low[pu], low[u2]);
                    }
                    if (low[u2] == dfn[u2]) {
                        std::vector<int> comp;
                        while (true) {
                            int w = stk.back();
                            stk.pop_back();
                            on[w] = 0;
                            comp.push_back(w);
                            if (w == u2) break;
                        }
                        std::sort(comp.begin(), comp.end());
                        res.push_back(comp);
                    }
                }
            }
        }
        return res;
    }

    // 无向图强连通定向；不连通或有桥返回空
    std::vector<std::pair<int, int>> strong_orientation() const {
        if (directed) return {};
        std::vector<int> dfn(n + 1, 0), low(n + 1, 0);
        int timer = 0;
        bool has_bridge = false;
        std::vector<std::pair<int, int>> res;
        for (int s = 1; s <= n; ++s) {
            if (dfn[s]) continue;
            dfn[s] = low[s] = ++timer;
            std::vector<std::tuple<int, int, int>> st;
            st.push_back({s, -1, 0});
            while (!st.empty()) {
                auto& [u, pe, idx] = st.back();
                if (idx < (int)adj[u].size()) {
                    int eid = adj[u][idx];
                    ++idx;
                    if (eid == pe) continue;
                    int v = other(eid, u);
                    if (!dfn[v]) {
                        dfn[v] = low[v] = ++timer;
                        st.push_back({v, eid, 0});
                    } else {
                        low[u] = std::min(low[u], dfn[v]);
                        if (dfn[v] < dfn[u]) res.push_back({u, v});
                    }
                } else {
                    int u2 = u, pe2 = pe;
                    st.pop_back();
                    if (!st.empty()) {
                        int pu = std::get<0>(st.back());
                        low[pu] = std::min(low[pu], low[u2]);
                        if (low[u2] > dfn[pu]) has_bridge = true;
                        res.push_back({pu, u2});
                    }
                    (void)pe2;
                }
            }
        }
        // 连通性检查
        int cnt = 0;
        for (int i = 1; i <= n; ++i) cnt += (dfn[i] != 0);
        if (cnt != n) return {};
        if (has_bridge) return {};
        return res;
    }

    // 无向图边染色，返回按边顺序的颜色；有向图返回空
    // 用 Misra-Gries，一般图上界 Delta+1；二分图也适用（不保证达到 Delta）
    std::vector<int> edge_coloring() const {
        if (directed) return {};
        int delta = 0;
        for (int v = 1; v <= n; ++v) {
            int d = 0;
            for (int eid : adj[v]) {
                if (edges[eid].u != edges[eid].v) ++d;
            }
            delta = std::max(delta, d);
        }
        int maxc = delta + 1;
        std::vector<int> ec(edges.size(), 0);
        std::vector<int> in_fan(n + 1, 0), seen_kempe(n + 1, 0);
        int fan_stamp = 0, kempe_stamp = 0;
        std::vector<uint64_t> mask((maxc + 64) / 64, 0);
        auto missing = [&](int v) {
            std::fill(mask.begin(), mask.end(), 0);
            mask[0] |= 1ULL;  // 颜色 0 不用
            for (int eid : adj[v]) {
                if (ec[eid]) mask[ec[eid] >> 6] |= 1ULL << (ec[eid] & 63);
            }
            for (int w = 0; w < (int)mask.size(); ++w) {
                uint64_t inv = ~mask[w];
                if (inv) {
                    int c = w * 64 + __builtin_ctzll(inv);
                    if (c >= 1 && c <= maxc) return c;
                }
            }
            return 0;
        };
        while (true) {
            int start = -1;
            for (int eid = 0; eid < (int)edges.size(); ++eid) {
                if (edges[eid].u != edges[eid].v && ec[eid] == 0) {
                    start = eid;
                    break;
                }
            }
            if (start == -1) break;
            int u = edges[start].u, v0 = edges[start].v;
            std::vector<int> fan_v{v0}, fan_e{start};
            ++fan_stamp;
            in_fan[v0] = fan_stamp;
            std::vector<uint64_t> last_mask((maxc + 64) / 64, 0);
            while (true) {
                int last = fan_v.back();
                std::fill(last_mask.begin(), last_mask.end(), 0);
                for (int eid : adj[last]) {
                    if (ec[eid]) last_mask[ec[eid] >> 6] |= 1ULL << (ec[eid] & 63);
                }
                int nv = -1, ne = -1;
                for (int eid : adj[u]) {
                    if (edges[eid].u == edges[eid].v || ec[eid] == 0) continue;
                    int w = other(eid, u);
                    if (in_fan[w] == fan_stamp) continue;
                    if (last_mask[ec[eid] >> 6] & (1ULL << (ec[eid] & 63))) continue;
                    nv = w;
                    ne = eid;
                    break;
                }
                if (nv == -1) break;
                fan_v.push_back(nv);
                fan_e.push_back(ne);
                in_fan[nv] = fan_stamp;
            }
            int l = (int)fan_v.size() - 1;
            int cl = missing(fan_v[l]);
            int cu = missing(u);
            int k = -1;
            for (int i = 0; i < l; ++i) {
                if (ec[fan_e[i]] == cl) {
                    k = i;
                    break;
                }
            }
            int w_idx;
            if (k != -1) {
                std::vector<int> path;
                ++kempe_stamp;
                seen_kempe[u] = kempe_stamp;
                int cur = u, curc = cl;
                while (true) {
                    int eid = -1;
                    for (int x : adj[cur]) {
                        if (ec[x] == curc) {
                            eid = x;
                            break;
                        }
                    }
                    if (eid == -1) break;
                    int w = other(eid, cur);
                    if (seen_kempe[w] == kempe_stamp) break;
                    path.push_back(eid);
                    seen_kempe[w] = kempe_stamp;
                    cur = w;
                    curc = (curc == cl ? cu : cl);
                }
                for (int eid : path) {
                    ec[eid] = (ec[eid] == cl ? cu : cl);
                }
                w_idx = (seen_kempe[fan_v[k - 1]] == kempe_stamp) ? l : k - 1;
            } else {
                w_idx = l;
            }
            for (int i = 1; i <= w_idx; ++i) {
                ec[fan_e[i - 1]] = ec[fan_e[i]];
            }
            ec[fan_e[w_idx]] = cl;
        }
        return ec;
    }

    // 无向图平面性判定（DMP）；有向图返回 false
    bool is_planar() const {
        if (directed) return false;
        std::vector<std::vector<int>> block_edges;
        auto bs = blocks(&block_edges);
        for (size_t bi = 0; bi < bs.size(); ++bi) {
            auto& verts = bs[bi];
            if ((int)verts.size() <= 2) continue;
            std::unordered_map<int, int> id;
            for (int i = 0; i < (int)verts.size(); ++i) id[verts[i]] = i + 1;
            std::vector<std::pair<int, int>> be;
            for (int eid : block_edges[bi]) {
                be.push_back({id[edges[eid].u], id[edges[eid].v]});
            }
            if ((int)be.size() > 3 * ((int)verts.size()) - 6) return false;
            PlanarChecker pc((int)verts.size(), be);
            if (!pc.check()) return false;
        }
        return true;
    }

    // 最大流，Ford-Fulkerson；源汇相同/负容量返回 -1
    long long max_flow(int s, int t) const {
        if (s < 1 || s > n || t < 1 || t > n || s == t) return -1;
        std::vector<int> to;
        std::vector<long long> cap;
        std::vector<std::vector<int>> g(n + 1);
        for (const auto& e : edges) {
            long long w = weighted ? e.w : 1;
            if (w < 0) return -1;
            if (e.u == e.v) continue;
            int a = e.u, b = e.v;
            g[a].push_back((int)to.size());
            to.push_back(b);
            cap.push_back(w);
            g[b].push_back((int)to.size());
            to.push_back(a);
            cap.push_back(0);
            if (!directed) {
                g[b].push_back((int)to.size());
                to.push_back(a);
                cap.push_back(w);
                g[a].push_back((int)to.size());
                to.push_back(b);
                cap.push_back(0);
            }
        }
        long long flow = 0;
        while (true) {
            std::vector<int> parent(n + 1, -1);
            parent[s] = -2;
            std::vector<std::tuple<int, int, int>> st;
            st.push_back({s, 0, 0});
            bool found = false;
            while (!st.empty()) {
                auto& [u, idx, dummy] = st.back();
                (void)dummy;
                if (u == t) {
                    found = true;
                    break;
                }
                if (idx < (int)g[u].size()) {
                    int eid = g[u][idx];
                    ++idx;
                    int v = to[eid];
                    if (cap[eid] > 0 && parent[v] == -1) {
                        parent[v] = eid;
                        st.push_back({v, 0, 0});
                    }
                } else {
                    st.pop_back();
                }
            }
            if (!found) break;
            long long add = std::numeric_limits<long long>::max();
            for (int v = t; v != s;) {
                int eid = parent[v];
                add = std::min(add, cap[eid]);
                v = to[eid ^ 1];
            }
            for (int v = t; v != s;) {
                int eid = parent[v];
                cap[eid] -= add;
                cap[eid ^ 1] += add;
                v = to[eid ^ 1];
            }
            flow += add;
        }
        return flow;
    }

    // 最大流 Dinic 版，O(V^2 E)；参数错误/负容量返回 -1
    long long dinic_max_flow(int s, int t) const {
        if (s < 1 || s > n || t < 1 || t > n || s == t) return -1;
        struct E {
            int to, rev;
            long long cap;
        };
        std::vector<std::vector<E>> g(n + 1);
        for (const auto& e : edges) {
            if (e.u == e.v) continue;
            long long w = weighted ? e.w : 1;
            if (w < 0) return -1;
            g[e.u].push_back({e.v, (int)g[e.v].size(), w});
            g[e.v].push_back({e.u, (int)g[e.u].size() - 1, 0});
            if (!directed) {
                g[e.v].push_back({e.u, (int)g[e.u].size(), w});
                g[e.u].push_back({e.v, (int)g[e.v].size() - 1, 0});
            }
        }
        long long flow = 0;
        std::vector<int> level(n + 1), it(n + 1);
        while (true) {
            std::fill(level.begin(), level.end(), -1);
            std::queue<int> q;
            level[s] = 0;
            q.push(s);
            while (!q.empty()) {
                int u = q.front();
                q.pop();
                for (const auto& e : g[u]) {
                    if (e.cap > 0 && level[e.to] < 0) {
                        level[e.to] = level[u] + 1;
                        q.push(e.to);
                    }
                }
            }
            if (level[t] < 0) break;
            std::fill(it.begin(), it.end(), 0);
            std::function<long long(int, long long)> dfs =
                [&](int u, long long f) -> long long {
                if (u == t) return f;
                for (int& i = it[u]; i < (int)g[u].size(); ++i) {
                    E& e = g[u][i];
                    if (e.cap <= 0 || level[e.to] != level[u] + 1) continue;
                    long long d = dfs(e.to, std::min(f, e.cap));
                    if (d > 0) {
                        e.cap -= d;
                        g[e.to][e.rev].cap += d;
                        return d;
                    }
                }
                return 0;
            };
            while (true) {
                long long f = dfs(s, std::numeric_limits<long long>::max());
                if (f <= 0) break;
                flow += f;
            }
        }
        return flow;
    }

private:
    std::vector<long long> bellman_ford(int s) const {
        const long long INF = std::numeric_limits<long long>::max() / 4;
        std::vector<long long> d(n + 1, INF);
        d[s] = 0;
        for (int it = 0; it < n - 1; ++it) {
            bool changed = false;
            for (const auto& e : edges) {
                long long w = weighted ? e.w : 1;
                if (d[e.u] == INF) continue;
                if (d[e.u] + w < d[e.v]) {
                    d[e.v] = d[e.u] + w;
                    changed = true;
                }
                if (!directed && d[e.v] != INF && d[e.v] + w < d[e.u]) {
                    d[e.u] = d[e.v] + w;
                    changed = true;
                }
            }
            if (!changed) break;
        }
        for (const auto& e : edges) {
            long long w = weighted ? e.w : 1;
            if (d[e.u] != INF && d[e.u] + w < d[e.v]) return {};
            if (!directed && d[e.v] != INF && d[e.v] + w < d[e.u]) return {};
        }
        for (int i = 1; i <= n; ++i) {
            if (d[i] == INF) d[i] = -1;
        }
        return d;
    }

    bool bipartite_color(std::vector<int>& color) const {
        color.assign(n + 1, -1);
        for (int s = 1; s <= n; ++s) {
            if (color[s] != -1) continue;
            std::queue<int> q;
            color[s] = 0;
            q.push(s);
            while (!q.empty()) {
                int u = q.front();
                q.pop();
                for (int eid : adj[u]) {
                    int v = other(eid, u);
                    if (color[v] == -1) {
                        color[v] = color[u] ^ 1;
                        q.push(v);
                    } else if (color[v] == color[u]) {
                        return false;
                    }
                }
            }
        }
        return true;
    }

    int hopcroft_karp(const std::vector<int>& color) const {
        std::vector<int> pair_l(n + 1, 0);
        hopcroft_karp_pairs(color, pair_l);
        int cnt = 0;
        for (int u = 1; u <= n; ++u) {
            if (pair_l[u]) ++cnt;
        }
        return cnt;
    }

    void hopcroft_karp_pairs(const std::vector<int>& color,
                             std::vector<int>& pair_l) const {
        std::vector<std::vector<int>> left_adj(n + 1);
        for (const auto& e : edges) {
            if (e.u == e.v) continue;
            int l = color[e.u] == 0 ? e.u : e.v;
            int r = color[e.u] == 0 ? e.v : e.u;
            left_adj[l].push_back(r);
        }
        for (auto& a : left_adj) {
            std::sort(a.begin(), a.end());
            a.erase(std::unique(a.begin(), a.end()), a.end());
        }
        std::vector<int> pair_r(n + 1, 0), dist(n + 1, 0);
        const int INF = std::numeric_limits<int>::max() / 4;
        std::function<bool()> bfs = [&]() {
            std::queue<int> q;
            bool found = false;
            for (int u = 1; u <= n; ++u) {
                if (color[u] != 0) continue;
                if (!pair_l[u]) {
                    dist[u] = 0;
                    q.push(u);
                } else {
                    dist[u] = INF;
                }
            }
            while (!q.empty()) {
                int u = q.front();
                q.pop();
                for (int v : left_adj[u]) {
                    if (!pair_r[v]) {
                        found = true;
                    } else if (dist[pair_r[v]] == INF) {
                        dist[pair_r[v]] = dist[u] + 1;
                        q.push(pair_r[v]);
                    }
                }
            }
            return found;
        };
        std::function<bool(int)> dfs = [&](int u) {
            for (int v : left_adj[u]) {
                if (!pair_r[v]) {
                    pair_l[u] = v;
                    pair_r[v] = u;
                    return true;
                }
                int nx = pair_r[v];
                if (dist[nx] == dist[u] + 1 && dfs(nx)) {
                    pair_l[u] = v;
                    pair_r[v] = u;
                    return true;
                }
            }
            dist[u] = INF;
            return false;
        };
        while (bfs()) {
            for (int u = 1; u <= n; ++u) {
                if (color[u] == 0 && !pair_l[u]) dfs(u);
            }
        }
    }

    int blossom() const {
        std::vector<int> match(n + 1, -1);
        blossom_match(match);
        int cnt = 0;
        for (int u = 1; u <= n; ++u) {
            if (match[u] != -1) ++cnt;
        }
        return cnt / 2;
    }

    void blossom_match(std::vector<int>& match) const {
        match.assign(n + 1, -1);
        std::vector<int> p(n + 1, -1), base(n + 1), used(n + 1, 0);
        std::vector<char> blossom(n + 1, 0);
        std::vector<int> path_mark(n + 1, 0);
        int path_stamp = 0;
        std::vector<std::vector<int>> g(n + 1);
        for (const auto& e : edges) {
            if (e.u == e.v) continue;
            g[e.u].push_back(e.v);
            g[e.v].push_back(e.u);
        }
        for (auto& a : g) {
            std::sort(a.begin(), a.end());
            a.erase(std::unique(a.begin(), a.end()), a.end());
        }

        auto lca = [&](int a, int b) {
            ++path_stamp;
            while (true) {
                a = base[a];
                path_mark[a] = path_stamp;
                if (match[a] == -1) break;
                a = p[match[a]];
            }
            while (true) {
                b = base[b];
                if (path_mark[b] == path_stamp) return b;
                b = p[match[b]];
            }
        };
        auto mark_path = [&](int v, int b, int children) {
            while (base[v] != b) {
                blossom[base[v]] = 1;
                blossom[base[match[v]]] = 1;
                p[v] = children;
                children = match[v];
                v = p[match[v]];
            }
        };

        std::vector<std::vector<int>> comps;
        std::vector<char> seen(n + 1, 0);
        for (int s = 1; s <= n; ++s) {
            if (seen[s]) continue;
            std::vector<int> comp;
            std::queue<int> q;
            q.push(s);
            seen[s] = 1;
            while (!q.empty()) {
                int u = q.front();
                q.pop();
                comp.push_back(u);
                for (int v : g[u]) {
                    if (!seen[v]) {
                        seen[v] = 1;
                        q.push(v);
                    }
                }
            }
            comps.push_back(comp);
        }
        for (auto& comp : comps) {
        for (int root : comp) {
            if (match[root] != -1) continue;
            for (int v : comp) {
                p[v] = -1;
                used[v] = 0;
                base[v] = v;
            }
            std::queue<int> q;
            q.push(root);
            used[root] = 1;
            int found = -1;
            while (!q.empty() && found == -1) {
                int v = q.front();
                q.pop();
                for (int to : g[v]) {
                    if (base[v] == base[to] || match[v] == to) continue;
                    if (to == root || (match[to] != -1 && p[match[to]] != -1)) {
                        int cb = lca(v, to);
                        for (int v : comp) blossom[v] = 0;
                        mark_path(v, cb, to);
                        mark_path(to, cb, v);
                        for (int i : comp) {
                            if (blossom[base[i]]) {
                                base[i] = cb;
                                if (!used[i]) {
                                    used[i] = 1;
                                    q.push(i);
                                }
                            }
                        }
                    } else if (p[to] == -1) {
                        p[to] = v;
                        if (match[to] == -1) {
                            found = to;
                            break;
                        }
                        int nx = match[to];
                        used[nx] = 1;
                        q.push(nx);
                    }
                }
            }
            if (found == -1) continue;
            int v = found;
            while (v != -1) {
                int pv = p[v];
                int ppv = pv == -1 ? -1 : match[pv];
                match[v] = pv;
                if (pv != -1) match[pv] = v;
                v = ppv;
            }
        }
        }
    }
};
