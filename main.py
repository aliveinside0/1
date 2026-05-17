import math
import tkinter as tk
from tkinter import ttk, messagebox

# Варіант 8 - Алгоритми на графах (Дейкстра, Флойд, Краскал)

# --- Граф А: Орієнтований граф для алгоритмів Дейкстри та Флойда ---
graph_a = {
    'x1': {'x2': 8, 'x3': 3, 'x4': 1},
    'x2': {'x4': 5, 'x6': 3},
    'x3': {'x2': 3, 'x5': 6, 'x6': 8},
    'x4': {'x2': 4, 'x3': 10, 'x5': 7},
    'x5': {},
    'x6': {'x5': 2}
}
nodes_a = ['x1', 'x2', 'x3', 'x4', 'x5', 'x6']

# Координати вершин для відмальовки Графа А (приблизні, для візуалізації)
coords_a = {
    'x1': (50, 150),
    'x2': (200, 50),
    'x3': (250, 150),
    'x4': (180, 250),
    'x5': (350, 250),
    'x6': (400, 100)
}

# --- Граф Б: Неорієнтований граф для алгоритму Краскала (Мінімальне кістякове дерево) ---
graph_b_edges = [
    # Периметр
    ('x1', 'x2', 3),
    ('x2', 'x3', 6),
    ('x3', 'x4', 7),
    ('x4', 'x5', 5),
    ('x5', 'x6', 4),
    ('x6', 'x1', 8),
    # Діагоналі
    ('x1', 'x4', 2),
    ('x2', 'x5', 8),
    ('x3', 'x6', 5)
]
graph_b_nodes = ['x1', 'x2', 'x3', 'x4', 'x5', 'x6']

# Координати вершин для Графа Б (правильний шестикутник)
def get_hexagon_coords(center_x, center_y, radius):
    coords = {}
    for i, node in enumerate(['x2', 'x3', 'x4', 'x5', 'x6', 'x1']):
        angle_deg = 60 * i - 90 # Починаємо згори
        angle_rad = math.radians(angle_deg)
        x = center_x + radius * math.cos(angle_rad)
        y = center_y + radius * math.sin(angle_rad)
        coords[node] = (x, y)
    return coords

coords_b = get_hexagon_coords(250, 200, 120)


# --- Алгоритм Дейкстри ---
def dijkstra(graph, start_node):
    distances = {node: float('infinity') for node in nodes_a}
    distances[start_node] = 0
    predecessors = {node: None for node in nodes_a}
    unvisited = list(nodes_a)

    while unvisited:
        current_node = min(unvisited, key=lambda node: distances[node])
        if distances[current_node] == float('infinity'):
            break
        unvisited.remove(current_node)

        for neighbor, weight in graph.get(current_node, {}).items():
            if neighbor in unvisited:
                new_distance = distances[current_node] + weight
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    predecessors[neighbor] = current_node

    return distances, predecessors

def get_dijkstra_path(predecessors, start_node, end_node):
    path = []
    current = end_node
    while current is not None:
        path.insert(0, current)
        if current == start_node:
            break
        current = predecessors[current]
    if not path or path[0] != start_node:
        return []
    return path


# --- Алгоритм Флойда ---
def floyd_warshall(graph, nodes):
    n = len(nodes)
    node_to_idx = {node: i for i, node in enumerate(nodes)}
    idx_to_node = {i: node for i, node in enumerate(nodes)}

    D = [[float('infinity')] * n for _ in range(n)]
    S = [[None] * n for _ in range(n)]

    for i in range(n):
        D[i][i] = 0
        for j in range(n):
            if i != j:
                S[i][j] = j

    for u in nodes:
        u_idx = node_to_idx[u]
        for v, weight in graph.get(u, {}).items():
            v_idx = node_to_idx[v]
            D[u_idx][v_idx] = weight

    for k in range(n):
        for i in range(n):
            for j in range(n):
                if D[i][k] + D[k][j] < D[i][j]:
                    D[i][j] = D[i][k] + D[k][j]
                    S[i][j] = S[i][k]

    return D, S, node_to_idx, idx_to_node

def get_floyd_path(S, u_idx, v_idx):
    if S[u_idx][v_idx] is None:
        return []
    path = [u_idx]
    while u_idx != v_idx:
        u_idx = S[u_idx][v_idx]
        if u_idx is None:
            return []
        path.append(u_idx)
    return path


# --- Алгоритм Краскала ---
class UnionFind:
    def __init__(self, nodes):
        self.parent = {node: node for node in nodes}
        self.rank = {node: 0 for node in nodes}

    def find(self, item):
        if self.parent[item] != item:
            self.parent[item] = self.find(self.parent[item])
        return self.parent[item]

    def union(self, set1, set2):
        root1 = self.find(set1)
        root2 = self.find(set2)

        if root1 != root2:
            if self.rank[root1] > self.rank[root2]:
                self.parent[root2] = root1
            elif self.rank[root1] < self.rank[root2]:
                self.parent[root1] = root2
            else:
                self.parent[root2] = root1
                self.rank[root1] += 1
            return True
        return False

def kruskal(nodes, edges):
    mst = []
    total_weight = 0
    sorted_edges = sorted(edges, key=lambda item: item[2])
    uf = UnionFind(nodes)

    for u, v, weight in sorted_edges:
        if uf.union(u, v):
            mst.append((u, v, weight))
            total_weight += weight
            if len(mst) == len(nodes) - 1:
                break

    return mst, total_weight


# --- GUI ---
class GraphApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Варіант 8 - Алгоритми на графах")
        self.geometry("900x600")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.tab_dijkstra = ttk.Frame(self.notebook)
        self.tab_floyd = ttk.Frame(self.notebook)
        self.tab_kruskal = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_dijkstra, text="Дейкстра (Граф А)")
        self.notebook.add(self.tab_floyd, text="Флойд (Граф А)")
        self.notebook.add(self.tab_kruskal, text="Краскал/МКД (Граф Б)")

        self.setup_dijkstra_tab()
        self.setup_floyd_tab()
        self.setup_kruskal_tab()

    def draw_directed_graph(self, canvas, highlight_path=None):
        canvas.delete("all")
        node_radius = 15

        # Малюємо ребра
        for u, edges in graph_a.items():
            for v, weight in edges.items():
                x1, y1 = coords_a[u]
                x2, y2 = coords_a[v]

                # Колір за замовчуванням
                color = "black"
                width = 1

                # Підсвічування шляху
                if highlight_path:
                    for i in range(len(highlight_path) - 1):
                        if highlight_path[i] == u and highlight_path[i+1] == v:
                            color = "red"
                            width = 2
                            break

                # Малювання стрілки
                canvas.create_line(x1, y1, x2, y2, arrow=tk.LAST, fill=color, width=width, tags="edge")

                # Вага
                mid_x = (x1 + x2) / 2
                mid_y = (y1 + y2) / 2
                canvas.create_text(mid_x, mid_y - 10, text=str(weight), fill="blue", font=("Arial", 10, "bold"))

        # Малюємо вершини
        for node, (x, y) in coords_a.items():
            canvas.create_oval(x - node_radius, y - node_radius, x + node_radius, y + node_radius, fill="white", outline="black")
            canvas.create_text(x, y, text=node, font=("Arial", 10, "bold"))

    def draw_undirected_graph(self, canvas, mst_edges=None):
        canvas.delete("all")
        node_radius = 15

        for u, v, weight in graph_b_edges:
            x1, y1 = coords_b[u]
            x2, y2 = coords_b[v]

            color = "gray"
            width = 1

            if mst_edges and ((u, v, weight) in mst_edges or (v, u, weight) in mst_edges):
                color = "green"
                width = 3

            canvas.create_line(x1, y1, x2, y2, fill=color, width=width)

            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            canvas.create_text(mid_x, mid_y - 10, text=str(weight), fill="blue", font=("Arial", 10, "bold"))

        for node, (x, y) in coords_b.items():
            canvas.create_oval(x - node_radius, y - node_radius, x + node_radius, y + node_radius, fill="white", outline="black")
            canvas.create_text(x, y, text=node, font=("Arial", 10, "bold"))

    def setup_dijkstra_tab(self):
        left_frame = ttk.Frame(self.tab_dijkstra)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right_frame = ttk.Frame(self.tab_dijkstra, width=300)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)

        self.canvas_d = tk.Canvas(left_frame, bg="white")
        self.canvas_d.pack(fill=tk.BOTH, expand=True)
        self.draw_directed_graph(self.canvas_d)

        ttk.Label(right_frame, text="Алгоритм Дейкстри", font=("Arial", 14, "bold")).pack(pady=10)

        control_frame = ttk.Frame(right_frame)
        control_frame.pack(fill=tk.X, pady=5)

        ttk.Label(control_frame, text="Початкова вершина:").pack(side=tk.LEFT)
        self.dijkstra_start_var = tk.StringVar(value='x1')
        cb_start = ttk.Combobox(control_frame, textvariable=self.dijkstra_start_var, values=nodes_a, state="readonly", width=5)
        cb_start.pack(side=tk.LEFT, padx=5)

        ttk.Button(right_frame, text="Виконати", command=self.run_dijkstra).pack(pady=10)

        self.dijkstra_text = tk.Text(right_frame, height=20, width=35)
        self.dijkstra_text.pack(pady=5)

        ttk.Label(right_frame, text="Виділити шлях до:").pack()
        self.dijkstra_end_var = tk.StringVar(value='x6')
        cb_end = ttk.Combobox(right_frame, textvariable=self.dijkstra_end_var, values=nodes_a, state="readonly", width=5)
        cb_end.pack(pady=5)
        ttk.Button(right_frame, text="Показати на графі", command=self.show_dijkstra_path).pack(pady=5)

        self.current_d_pred = None
        self.current_d_start = None

    def run_dijkstra(self):
        start = self.dijkstra_start_var.get()
        if not start:
            messagebox.showerror("Помилка", "Оберіть початкову вершину.")
            return

        distances, predecessors = dijkstra(graph_a, start)
        self.current_d_pred = predecessors
        self.current_d_start = start

        self.dijkstra_text.delete(1.0, tk.END)
        self.dijkstra_text.insert(tk.END, f"Найкоротші шляхи від {start}:\n")
        self.dijkstra_text.insert(tk.END, "-"*30 + "\n")

        for node in nodes_a:
            if distances[node] == float('infinity'):
                res = f"До {node}: Недосяжно\n"
            else:
                path = get_dijkstra_path(predecessors, start, node)
                path_str = " -> ".join(path)
                res = f"До {node}: Відстань = {distances[node]}\nШлях: {path_str}\n"
            self.dijkstra_text.insert(tk.END, res + "\n")

        self.draw_directed_graph(self.canvas_d)

    def show_dijkstra_path(self):
        if not self.current_d_pred:
            messagebox.showinfo("Увага", "Спочатку виконайте алгоритм Дейкстри.")
            return
        end = self.dijkstra_end_var.get()
        path = get_dijkstra_path(self.current_d_pred, self.current_d_start, end)
        self.draw_directed_graph(self.canvas_d, highlight_path=path)

    def setup_floyd_tab(self):
        top_frame = ttk.Frame(self.tab_floyd)
        top_frame.pack(fill=tk.BOTH, expand=True)

        self.canvas_f = tk.Canvas(top_frame, bg="white", height=300)
        self.canvas_f.pack(fill=tk.BOTH, expand=True)
        self.draw_directed_graph(self.canvas_f)

        bottom_frame = ttk.Frame(self.tab_floyd)
        bottom_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        controls = ttk.Frame(bottom_frame)
        controls.pack(fill=tk.X)
        ttk.Label(controls, text="Алгоритм Флойда", font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        ttk.Button(controls, text="Виконати та показати матриці", command=self.run_floyd).pack(side=tk.LEFT, padx=20)

        path_controls = ttk.Frame(bottom_frame)
        path_controls.pack(fill=tk.X, pady=5)
        ttk.Label(path_controls, text="Шлях з:").pack(side=tk.LEFT)
        self.f_start_var = tk.StringVar(value='x1')
        ttk.Combobox(path_controls, textvariable=self.f_start_var, values=nodes_a, state="readonly", width=5).pack(side=tk.LEFT, padx=5)
        ttk.Label(path_controls, text="до:").pack(side=tk.LEFT)
        self.f_end_var = tk.StringVar(value='x5')
        ttk.Combobox(path_controls, textvariable=self.f_end_var, values=nodes_a, state="readonly", width=5).pack(side=tk.LEFT, padx=5)
        ttk.Button(path_controls, text="Показати шлях", command=self.show_floyd_path).pack(side=tk.LEFT, padx=10)

        text_frame = ttk.Frame(bottom_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.floyd_text = tk.Text(text_frame, height=10)
        self.floyd_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(text_frame, command=self.floyd_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.floyd_text.config(yscrollcommand=scrollbar.set)

        self.floyd_S = None
        self.floyd_n2i = None
        self.floyd_i2n = None

    def run_floyd(self):
        D, S, n2i, i2n = floyd_warshall(graph_a, nodes_a)
        self.floyd_S = S
        self.floyd_n2i = n2i
        self.floyd_i2n = i2n

        self.floyd_text.delete(1.0, tk.END)
        self.floyd_text.insert(tk.END, "Матриця найкоротших відстаней (D):\n")

        # Header
        self.floyd_text.insert(tk.END, "     " + "  ".join(f"{n:>3}" for n in nodes_a) + "\n")
        for i, row in enumerate(D):
            row_str = "  ".join(f"{('∞' if val == float('infinity') else val):>3}" for val in row)
            self.floyd_text.insert(tk.END, f"{nodes_a[i]:>3} [{row_str}]\n")

        self.floyd_text.insert(tk.END, "\nМатриця послідовностей (S):\n")
        self.floyd_text.insert(tk.END, "     " + "  ".join(f"{n:>3}" for n in nodes_a) + "\n")
        for i, row in enumerate(S):
            row_str = "  ".join(f"{(i2n[val] if val is not None else '-'):>3}" for val in row)
            self.floyd_text.insert(tk.END, f"{nodes_a[i]:>3} [{row_str}]\n")

    def show_floyd_path(self):
        if not self.floyd_S:
            messagebox.showinfo("Увага", "Спочатку виконайте алгоритм Флойда.")
            return

        start = self.f_start_var.get()
        end = self.f_end_var.get()

        start_idx = self.floyd_n2i[start]
        end_idx = self.floyd_n2i[end]

        path_idx = get_floyd_path(self.floyd_S, start_idx, end_idx)
        if not path_idx:
            messagebox.showinfo("Результат", "Шляху не існує.")
            self.draw_directed_graph(self.canvas_f)
            return

        path_nodes = [self.floyd_i2n[i] for i in path_idx]
        self.draw_directed_graph(self.canvas_f, highlight_path=path_nodes)
        messagebox.showinfo("Шлях знайдено", f"Шлях: {' -> '.join(path_nodes)}")


    def setup_kruskal_tab(self):
        left_frame = ttk.Frame(self.tab_kruskal)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right_frame = ttk.Frame(self.tab_kruskal, width=300)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)

        self.canvas_k = tk.Canvas(left_frame, bg="white")
        self.canvas_k.pack(fill=tk.BOTH, expand=True)
        self.draw_undirected_graph(self.canvas_k)

        ttk.Label(right_frame, text="Алгоритм Краскала\n(Мінімальне кістякове дерево)", font=("Arial", 12, "bold"), justify=tk.CENTER).pack(pady=10)

        ttk.Button(right_frame, text="Побудувати МКД", command=self.run_kruskal).pack(pady=10)
        ttk.Button(right_frame, text="Скинути", command=lambda: self.draw_undirected_graph(self.canvas_k)).pack(pady=5)

        self.kruskal_text = tk.Text(right_frame, height=20, width=35)
        self.kruskal_text.pack(pady=10)

    def run_kruskal(self):
        mst_edges, total_weight = kruskal(graph_b_nodes, graph_b_edges)

        self.draw_undirected_graph(self.canvas_k, mst_edges=mst_edges)

        self.kruskal_text.delete(1.0, tk.END)
        self.kruskal_text.insert(tk.END, "Ребра Мінімального Кістякового Дерева:\n\n")
        for u, v, w in mst_edges:
            self.kruskal_text.insert(tk.END, f"({u} - {v}): вага {w}\n")
        self.kruskal_text.insert(tk.END, f"\nЗагальна вага: {total_weight}\n")


if __name__ == "__main__":
    app = GraphApp()
    app.mainloop()
