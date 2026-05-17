import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import math

# ==============================================================================
# Graph Data (Variant 8)
# ==============================================================================

# Graph A: Directed (for Dijkstra)
GRAPH_A_NODES = ['x1', 'x2', 'x3', 'x4', 'x5', 'x6']
GRAPH_A_EDGES = [
    ('x1', 'x2', 8), ('x1', 'x3', 3), ('x1', 'x4', 1),
    ('x2', 'x4', 4), ('x2', 'x5', 10), ('x2', 'x6', 3),
    ('x3', 'x2', 3), ('x3', 'x6', 8),
    ('x4', 'x3', 5), ('x4', 'x5', 7),
    ('x5', 'x3', 6), ('x5', 'x6', 2)
]

# Graph B: Undirected (for Floyd and MST)
GRAPH_B_NODES = ['x1', 'x2', 'x3', 'x4', 'x5', 'x6']
GRAPH_B_EDGES = [
    ('x1', 'x2', 3), ('x2', 'x3', 6), ('x3', 'x4', 7),
    ('x4', 'x5', 5), ('x5', 'x6', 4), ('x6', 'x1', 8),
    ('x1', 'x4', 2), ('x2', 'x5', 5), ('x6', 'x3', 8)
]

# ==============================================================================
# Algorithms (Manual implementations as per requirements)
# ==============================================================================

def dijkstra(nodes, edges, start_node):
    """
    Manual implementation of Dijkstra's algorithm.
    """
    distances = {node: float('inf') for node in nodes}
    distances[start_node] = 0
    predecessors = {node: None for node in nodes}
    unvisited = set(nodes)

    # Build adjacency list
    adj = {node: [] for node in nodes}
    for u, v, w in edges:
        adj[u].append((v, w))

    while unvisited:
        # Find the unvisited node with the smallest distance
        current_node = min(unvisited, key=lambda node: distances[node])

        if distances[current_node] == float('inf'):
            break # All remaining nodes are unreachable

        unvisited.remove(current_node)

        for neighbor, weight in adj[current_node]:
            if neighbor in unvisited:
                new_distance = distances[current_node] + weight
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    predecessors[neighbor] = current_node

    # Reconstruct paths
    paths = {}
    for target in nodes:
        if distances[target] == float('inf'):
            paths[target] = []
            continue
        path = []
        current = target
        while current is not None:
            path.insert(0, current)
            current = predecessors[current]
        paths[target] = path

    return distances, paths

def floyd_warshall(nodes, edges):
    """
    Manual implementation of Floyd-Warshall algorithm.
    """
    dist = {u: {v: float('inf') for v in nodes} for u in nodes}
    next_node = {u: {v: None for v in nodes} for u in nodes}

    for v in nodes:
        dist[v][v] = 0

    for u, v, w in edges:
        # Undirected graph
        dist[u][v] = w
        dist[v][u] = w
        next_node[u][v] = v
        next_node[v][u] = u

    for k in nodes:
        for i in nodes:
            for j in nodes:
                if dist[i][j] > dist[i][k] + dist[k][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
                    next_node[i][j] = next_node[i][k]

    return dist, next_node

def reconstruct_path_floyd(u, v, next_node):
    """
    Reconstruct path for Floyd-Warshall.
    """
    if next_node[u][v] is None:
        return []
    path = [u]
    while u != v:
        u = next_node[u][v]
        path.append(u)
    return path

def prim_mst(nodes, edges):
    """
    Manual implementation of Prim's algorithm for Minimum Spanning Tree.
    """
    adj = {node: [] for node in nodes}
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))

    if not nodes:
        return [], 0

    start_node = nodes[0]
    visited = {start_node}
    mst_edges = []
    total_weight = 0

    while len(visited) < len(nodes):
        min_edge = None
        min_weight = float('inf')

        for u in visited:
            for v, w in adj[u]:
                if v not in visited and w < min_weight:
                    min_weight = w
                    min_edge = (u, v, w)

        if min_edge:
            u, v, w = min_edge
            mst_edges.append(min_edge)
            visited.add(v)
            total_weight += w
        else:
            break

    return mst_edges, total_weight


# ==============================================================================
# GUI and Visualization
# ==============================================================================

class GraphApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Варіант 8 - Алгоритми на графах")
        self.geometry("1000x700")

        # Create Notebook (Tabs)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Initialize Tabs
        self.tab_dijkstra = ttk.Frame(self.notebook)
        self.tab_floyd = ttk.Frame(self.notebook)
        self.tab_mst = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_dijkstra, text="Дейкстра (Завдання а)")
        self.notebook.add(self.tab_floyd, text="Флойд-Воршелл (Завдання б)")
        self.notebook.add(self.tab_mst, text="Мінімальне дерево (Завдання в)")

        # Setup each tab
        self.setup_dijkstra_tab()
        self.setup_floyd_tab()
        self.setup_mst_tab()

    def setup_dijkstra_tab(self):
        left_frame = ttk.Frame(self.tab_dijkstra, width=300)
        left_frame.pack(side='left', fill='y', padx=10, pady=10)

        right_frame = ttk.Frame(self.tab_dijkstra)
        right_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)

        ttk.Label(left_frame, text="Алгоритм Дейкстри", font=("Arial", 14, "bold")).pack(pady=5)

        ttk.Label(left_frame, text="Початкова вершина:").pack(anchor='w', pady=(10, 0))
        self.start_node_var = tk.StringVar(value=GRAPH_A_NODES[0])
        self.start_node_combo = ttk.Combobox(left_frame, textvariable=self.start_node_var, values=GRAPH_A_NODES, state="readonly")
        self.start_node_combo.pack(fill='x', pady=5)

        btn_run = ttk.Button(left_frame, text="Обчислити", command=self.run_dijkstra)
        btn_run.pack(fill='x', pady=10)

        self.dijkstra_result = tk.Text(left_frame, height=20, width=40)
        self.dijkstra_result.pack(fill='both', expand=True, pady=10)

        # Draw Graph
        fig, ax = plt.subplots(figsize=(6, 5))
        G = nx.DiGraph()
        G.add_nodes_from(GRAPH_A_NODES)
        G.add_weighted_edges_from(GRAPH_A_EDGES)

        pos = nx.spring_layout(G, seed=42)

        nx.draw(G, pos, ax=ax, with_labels=True, node_color='lightblue', node_size=2000, font_size=12, font_weight='bold', arrows=True)
        labels = nx.get_edge_attributes(G, 'weight')
        nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, ax=ax)
        ax.set_title("Орієнтований граф (Варіант 8)")

        canvas = FigureCanvasTkAgg(fig, master=right_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)

    def run_dijkstra(self):
        start = self.start_node_var.get()
        distances, paths = dijkstra(GRAPH_A_NODES, GRAPH_A_EDGES, start)

        self.dijkstra_result.delete(1.0, tk.END)
        self.dijkstra_result.insert(tk.END, f"Шляхи від {start}:\n\n")

        for node in GRAPH_A_NODES:
            dist = distances[node]
            path = paths[node]
            if dist == float('inf'):
                self.dijkstra_result.insert(tk.END, f"До {node}: Недосяжно\n")
            else:
                p_str = " -> ".join(path)
                self.dijkstra_result.insert(tk.END, f"До {node}:\nШлях: {p_str}\nДовжина: {dist}\n\n")

    def setup_floyd_tab(self):
        left_frame = ttk.Frame(self.tab_floyd, width=300)
        left_frame.pack(side='left', fill='y', padx=10, pady=10)

        right_frame = ttk.Frame(self.tab_floyd)
        right_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)

        ttk.Label(left_frame, text="Алгоритм Флойда-Воршелла", font=("Arial", 14, "bold")).pack(pady=5)

        btn_run = ttk.Button(left_frame, text="Обчислити", command=self.run_floyd)
        btn_run.pack(fill='x', pady=10)

        self.floyd_result = tk.Text(left_frame, height=25, width=50)
        self.floyd_result.pack(fill='both', expand=True, pady=10)

        # Draw Graph
        fig, ax = plt.subplots(figsize=(6, 5))
        G = nx.Graph()
        G.add_nodes_from(GRAPH_B_NODES)
        G.add_weighted_edges_from(GRAPH_B_EDGES)

        pos = nx.spring_layout(G, seed=42)

        nx.draw(G, pos, ax=ax, with_labels=True, node_color='lightgreen', node_size=2000, font_size=12, font_weight='bold')
        labels = nx.get_edge_attributes(G, 'weight')
        nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, ax=ax)
        ax.set_title("Неорієнтований граф (Варіант 8)")

        canvas = FigureCanvasTkAgg(fig, master=right_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)

    def run_floyd(self):
        dist, next_node = floyd_warshall(GRAPH_B_NODES, GRAPH_B_EDGES)

        self.floyd_result.delete(1.0, tk.END)
        self.floyd_result.insert(tk.END, "Матриця найкоротших відстаней:\n\n")

        # Header
        self.floyd_result.insert(tk.END, "     " + "   ".join(f"{n:2}" for n in GRAPH_B_NODES) + "\n")
        self.floyd_result.insert(tk.END, "-" * 35 + "\n")

        # Rows
        for u in GRAPH_B_NODES:
            row_str = f"{u} | "
            for v in GRAPH_B_NODES:
                d = dist[u][v]
                if d == float('inf'):
                    row_str += "INF "
                else:
                    row_str += f"{d:2}  "
            self.floyd_result.insert(tk.END, row_str + "\n")

        self.floyd_result.insert(tk.END, "\nПриклад шляхів (від x1):\n")
        for v in GRAPH_B_NODES:
            if v != 'x1':
                path = reconstruct_path_floyd('x1', v, next_node)
                p_str = " -> ".join(path)
                self.floyd_result.insert(tk.END, f"x1 до {v}: {p_str} (вага: {dist['x1'][v]})\n")

    def setup_mst_tab(self):
        left_frame = ttk.Frame(self.tab_mst, width=300)
        left_frame.pack(side='left', fill='y', padx=10, pady=10)

        self.right_frame_mst = ttk.Frame(self.tab_mst)
        self.right_frame_mst.pack(side='right', fill='both', expand=True, padx=10, pady=10)

        ttk.Label(left_frame, text="Мінімальне кістякове дерево\n(Алгоритм Пріма)", font=("Arial", 14, "bold"), justify=tk.CENTER).pack(pady=5)

        btn_run = ttk.Button(left_frame, text="Побудувати MST", command=self.run_mst)
        btn_run.pack(fill='x', pady=10)

        self.mst_result = tk.Text(left_frame, height=20, width=40)
        self.mst_result.pack(fill='both', expand=True, pady=10)

        # Initial draw of Graph B
        self.draw_mst_graph([], 0)

    def draw_mst_graph(self, mst_edges, total_weight):
        # Clear previous drawing
        for widget in self.right_frame_mst.winfo_children():
            widget.destroy()

        fig, ax = plt.subplots(figsize=(6, 5))
        G = nx.Graph()
        G.add_nodes_from(GRAPH_B_NODES)
        G.add_weighted_edges_from(GRAPH_B_EDGES)

        pos = nx.spring_layout(G, seed=42)

        # Draw all edges lightly
        nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.2)
        nx.draw_networkx_nodes(G, pos, ax=ax, node_color='lightcoral', node_size=2000)
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=12, font_weight='bold')

        # Draw MST edges bold and red
        if mst_edges:
            mst_G = nx.Graph()
            mst_G.add_nodes_from(GRAPH_B_NODES)
            mst_G.add_weighted_edges_from(mst_edges)
            nx.draw_networkx_edges(mst_G, pos, ax=ax, edge_color='red', width=2.5)
            labels = nx.get_edge_attributes(mst_G, 'weight')
            nx.draw_networkx_edge_labels(mst_G, pos, edge_labels=labels, ax=ax, font_color='red')
            ax.set_title(f"Мережа мінімальної довжини (Вага: {total_weight})")
        else:
            labels = nx.get_edge_attributes(G, 'weight')
            nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, ax=ax)
            ax.set_title("Початковий граф")

        canvas = FigureCanvasTkAgg(fig, master=self.right_frame_mst)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)

    def run_mst(self):
        mst_edges, total_weight = prim_mst(GRAPH_B_NODES, GRAPH_B_EDGES)

        self.mst_result.delete(1.0, tk.END)
        self.mst_result.insert(tk.END, "Ребра мінімального дерева:\n\n")

        for u, v, w in mst_edges:
            self.mst_result.insert(tk.END, f"{u} - {v} : {w}\n")

        self.mst_result.insert(tk.END, f"\nЗагальна довжина: {total_weight}\n")

        # Redraw with MST
        self.draw_mst_graph(mst_edges, total_weight)


if __name__ == "__main__":
    app = GraphApp()
    app.mainloop()
