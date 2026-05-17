import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import math
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

class GraphApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Лабораторна робота 1 - Варіант 8")
        self.geometry("1000x700")

        # Дані графа Варіант 8 (Орієнтований)
        self.nodes = ['x1', 'x2', 'x3', 'x4', 'x5', 'x6']
        self.edges_dir = [
            ('x1', 'x2', 8), ('x1', 'x3', 3), ('x1', 'x4', 1),
            ('x2', 'x4', 4), ('x2', 'x6', 3),
            ('x3', 'x2', 5), ('x3', 'x5', 6), ('x3', 'x6', 8),
            ('x4', 'x3', 10), ('x4', 'x5', 7),
            ('x5', 'x6', 2)
        ]

        # Дані графа Варіант 8 (Неорієнтований)
        self.edges_undir = [
            ('x1', 'x2', 3), ('x2', 'x3', 6), ('x3', 'x4', 7),
            ('x4', 'x5', 5), ('x5', 'x6', 4), ('x6', 'x1', 8),
            ('x1', 'x4', 2), ('x2', 'x5', 5), ('x6', 'x3', 8)
        ]

        # Змінні для зберігання результатів для звіту
        self.dijkstra_res = ""
        self.floyd_res = ""
        self.mst_res = ""

        self.create_widgets()

    def create_widgets(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Tabs
        self.tab_dijkstra = ttk.Frame(self.notebook)
        self.tab_floyd = ttk.Frame(self.notebook)
        self.tab_mst = ttk.Frame(self.notebook)
        self.tab_report = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_dijkstra, text="Алгоритм Дейкстри")
        self.notebook.add(self.tab_floyd, text="Алгоритм Флойда")
        self.notebook.add(self.tab_mst, text="Мінімальна мережа")
        self.notebook.add(self.tab_report, text="Генерація звіту")

        self.setup_dijkstra_tab()
        self.setup_floyd_tab()
        self.setup_mst_tab()
        self.setup_report_tab()

    def create_graph_view(self, parent_frame, G, pos, title, edge_labels, highlight_edges=None):
        fig, ax = plt.subplots(figsize=(5, 4))
        ax.set_title(title)

        # Малюємо вершини
        nx.draw_networkx_nodes(G, pos, ax=ax, node_color='lightblue', node_size=500)
        nx.draw_networkx_labels(G, pos, ax=ax)

        # Малюємо ребра
        if highlight_edges:
            normal_edges = [e for e in G.edges() if e not in highlight_edges and (e[1], e[0]) not in highlight_edges]
            nx.draw_networkx_edges(G, pos, ax=ax, edgelist=normal_edges, edge_color='gray', arrows=isinstance(G, nx.DiGraph))
            nx.draw_networkx_edges(G, pos, ax=ax, edgelist=highlight_edges, edge_color='red', width=2, arrows=isinstance(G, nx.DiGraph))
        else:
            nx.draw_networkx_edges(G, pos, ax=ax, edge_color='gray', arrows=isinstance(G, nx.DiGraph))

        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, ax=ax)

        canvas = FigureCanvasTkAgg(fig, master=parent_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    # ВЛАСНА РЕАЛІЗАЦІЯ АЛГОРИТМУ ДЕЙКСТРИ
    def custom_dijkstra(self, start_node):
        dist = {node: float('inf') for node in self.nodes}
        dist[start_node] = 0
        prev = {node: None for node in self.nodes}
        unvisited = list(self.nodes)

        while unvisited:
            # Знаходимо вершину з мінімальною відстанню серед невідвіданих
            current_node = min(unvisited, key=lambda node: dist[node])

            if dist[current_node] == float('inf'):
                break # Всі інші вершини недосяжні

            unvisited.remove(current_node)

            # Оновлюємо відстані до сусідів
            for u, v, weight in self.edges_dir:
                if u == current_node and v in unvisited:
                    alt = dist[current_node] + weight
                    if alt < dist[v]:
                        dist[v] = alt
                        prev[v] = current_node

        # Відновлюємо шляхи
        paths = {}
        for node in self.nodes:
            if dist[node] == float('inf'):
                paths[node] = []
            else:
                path = []
                curr = node
                while curr is not None:
                    path.insert(0, curr)
                    curr = prev[curr]
                paths[node] = path

        return dist, paths

    def setup_dijkstra_tab(self):
        left_frame = ttk.Frame(self.tab_dijkstra)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        ttk.Label(left_frame, text="Початкова вершина:").pack(anchor=tk.W)
        self.start_node_var = tk.StringVar(value='x1')
        cb = ttk.Combobox(left_frame, textvariable=self.start_node_var, values=self.nodes, state="readonly")
        cb.pack(fill=tk.X, pady=5)

        btn = ttk.Button(left_frame, text="Обчислити Дейкстру", command=self.run_dijkstra)
        btn.pack(fill=tk.X, pady=10)

        self.dijkstra_text = tk.Text(left_frame, width=40, height=25)
        self.dijkstra_text.pack(fill=tk.BOTH, expand=True)

        self.dijkstra_canvas_frame = ttk.Frame(self.tab_dijkstra)
        self.dijkstra_canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.run_dijkstra()

    def run_dijkstra(self):
        start = self.start_node_var.get()
        if not start: return

        # Використовуємо власну реалізацію
        lengths, paths = self.custom_dijkstra(start)

        G = nx.DiGraph()
        G.add_weighted_edges_from(self.edges_dir)
        pos = nx.spring_layout(G, seed=42)
        edge_labels = nx.get_edge_attributes(G, 'weight')

        self.dijkstra_text.delete('1.0', tk.END)
        for widget in self.dijkstra_canvas_frame.winfo_children():
            widget.destroy()

        try:
            res_str = f"Найкоротші шляхи від {start} (Дейкстра):\n\n"
            highlight_edges = []
            for target in self.nodes:
                if lengths[target] != float('inf'):
                    path = paths[target]
                    res_str += f"До {target}: {lengths[target]}\n"
                    res_str += f"Шлях: {' -> '.join(path)}\n\n"
                    for i in range(len(path)-1):
                        highlight_edges.append((path[i], path[i+1]))
                else:
                    res_str += f"До {target}: Шляху немає\n\n"

            self.dijkstra_res = res_str
            self.dijkstra_text.insert(tk.END, res_str)
            self.create_graph_view(self.dijkstra_canvas_frame, G, pos, "Алгоритм Дейкстри", edge_labels, highlight_edges)
        except Exception as e:
            messagebox.showerror("Помилка", str(e))

    # ВЛАСНА РЕАЛІЗАЦІЯ АЛГОРИТМУ ФЛОЙДА-ВОРШЕЛЛА
    def custom_floyd(self):
        # Ініціалізація матриці відстаней
        dist = {u: {v: float('inf') for v in self.nodes} for u in self.nodes}
        for u in self.nodes:
            dist[u][u] = 0

        for u, v, weight in self.edges_dir:
            dist[u][v] = weight

        # Основний цикл Флойда-Воршелла
        for k in self.nodes:
            for i in self.nodes:
                for j in self.nodes:
                    if dist[i][j] > dist[i][k] + dist[k][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]

        return dist

    def setup_floyd_tab(self):
        left_frame = ttk.Frame(self.tab_floyd)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        btn = ttk.Button(left_frame, text="Обчислити матрицю Флойда", command=self.run_floyd)
        btn.pack(fill=tk.X, pady=10)

        self.floyd_text = tk.Text(left_frame, width=40, height=25)
        self.floyd_text.pack(fill=tk.BOTH, expand=True)

        self.floyd_canvas_frame = ttk.Frame(self.tab_floyd)
        self.floyd_canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.run_floyd()

    def run_floyd(self):
        # Власна реалізація
        fw = self.custom_floyd()

        G = nx.DiGraph()
        G.add_weighted_edges_from(self.edges_dir)
        pos = nx.spring_layout(G, seed=42)
        edge_labels = nx.get_edge_attributes(G, 'weight')

        self.floyd_text.delete('1.0', tk.END)
        for widget in self.floyd_canvas_frame.winfo_children():
            widget.destroy()

        try:
            res_str = "Матриця найкоротших шляхів (Флойд-Воршелл):\n\n   "
            for n in self.nodes:
                res_str += f"{n:4}"
            res_str += "\n"

            for u in self.nodes:
                res_str += f"{u} "
                for v in self.nodes:
                    if fw[u][v] != float('inf'):
                        res_str += f"{int(fw[u][v]):4}"
                    else:
                        res_str += " inf"
                res_str += "\n"

            self.floyd_res = res_str
            self.floyd_text.insert(tk.END, res_str)
            self.create_graph_view(self.floyd_canvas_frame, G, pos, "Граф (Флойд)", edge_labels)
        except Exception as e:
            messagebox.showerror("Помилка", str(e))

    # ВЛАСНА РЕАЛІЗАЦІЯ АЛГОРИТМУ КРУСКАЛА
    def custom_kruskal(self):
        parent = {node: node for node in self.nodes}
        rank = {node: 0 for node in self.nodes}

        def find(node):
            if parent[node] != node:
                parent[node] = find(parent[node])
            return parent[node]

        def union(node1, node2):
            root1 = find(node1)
            root2 = find(node2)
            if root1 != root2:
                if rank[root1] > rank[root2]:
                    parent[root2] = root1
                else:
                    parent[root1] = root2
                    if rank[root1] == rank[root2]:
                        rank[root2] += 1

        mst_edges = []
        # Сортуємо ребра за вагою
        sorted_edges = sorted(self.edges_undir, key=lambda item: item[2])

        for u, v, weight in sorted_edges:
            if find(u) != find(v):
                union(u, v)
                mst_edges.append((u, v, weight))

        return mst_edges

    def setup_mst_tab(self):
        left_frame = ttk.Frame(self.tab_mst)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        btn = ttk.Button(left_frame, text="Знайти мінімальне кістякове дерево", command=self.run_mst)
        btn.pack(fill=tk.X, pady=10)

        self.mst_text = tk.Text(left_frame, width=40, height=25)
        self.mst_text.pack(fill=tk.BOTH, expand=True)

        self.mst_canvas_frame = ttk.Frame(self.tab_mst)
        self.mst_canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.run_mst()

    def run_mst(self):
        # Власна реалізація Крускала
        mst_edges = self.custom_kruskal()

        G = nx.Graph()
        G.add_weighted_edges_from(self.edges_undir)
        pos = nx.circular_layout(G)
        edge_labels = nx.get_edge_attributes(G, 'weight')

        self.mst_text.delete('1.0', tk.END)
        for widget in self.mst_canvas_frame.winfo_children():
            widget.destroy()

        try:
            total_weight = sum(weight for _, _, weight in mst_edges)

            res_str = "Мінімальне кістякове дерево (Крускал):\n\nРебра:\n"
            highlight_edges = []
            for u, v, weight in mst_edges:
                res_str += f"{u} - {v}: {weight}\n"
                highlight_edges.append((u, v))

            res_str += f"\nЗагальна вага (довжина мережі): {total_weight}"
            self.mst_res = res_str
            self.mst_text.insert(tk.END, res_str)

            self.create_graph_view(self.mst_canvas_frame, G, pos, "Мінімальна мережа", edge_labels, highlight_edges)
        except Exception as e:
            messagebox.showerror("Помилка", str(e))

    def setup_report_tab(self):
        frame = ttk.Frame(self.tab_report)
        frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

        ttk.Label(frame, text="Генерація звіту в форматі DOCX", font=('Helvetica', 14, 'bold')).pack(pady=10)
        ttk.Label(frame, text="Звіт буде згенеровано на основі поточних результатів алгоритмів,\nщо відображаються на інших вкладках.", justify=tk.CENTER).pack(pady=10)

        btn = ttk.Button(frame, text="Згенерувати Zvit.docx", command=self.generate_report)
        btn.pack(pady=20, ipadx=10, ipady=10)

        self.report_status = ttk.Label(frame, text="", foreground="green")
        self.report_status.pack(pady=10)

    def generate_report(self):
        try:
            doc = Document()

            sections = doc.sections
            for section in sections:
                section.top_margin = Cm(2.0)
                section.bottom_margin = Cm(2.0)
                section.left_margin = Cm(2.5)
                section.right_margin = Cm(1.5)

            style = doc.styles['Normal']
            font = style.font
            font.name = 'Times New Roman'
            font.size = Pt(14)
            paragraph_format = style.paragraph_format
            paragraph_format.line_spacing = 1.5
            paragraph_format.first_line_indent = Cm(1.25)
            paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

            def add_centered_paragraph(doc, text, bold=False):
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.first_line_indent = Cm(0)
                run = p.add_run(text)
                run.bold = bold
                return p

            add_centered_paragraph(doc, "МІНІСТЕРСТВО ОСВІТИ І НАУКИ УКРАЇНИ")
            add_centered_paragraph(doc, "НАЦІОНАЛЬНИЙ ТУРИСТИЧНИЙ УНІВЕРСИТЕТ (УМОВНО)")
            doc.add_paragraph("\n\n\n\n")
            add_centered_paragraph(doc, "ЗВІТ\nЗ лабораторної роботи №1\nз дисципліни: «Алгоритми та структури даних»", bold=True)
            add_centered_paragraph(doc, "Тема: «Пошук найкоротших шляхів у графах. Алгоритми Дейкстри та Флойда»")
            doc.add_paragraph("\n\n\n\n")

            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.first_line_indent = Cm(0)
            p.add_run("Виконав(ла): ст. гр. ПМ-22\nПІБ студента\nПеревірив: викладач").bold = False

            doc.add_page_break()

            doc.add_heading("МЕТА РОБОТИ", level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER
            doc.add_paragraph("Ознайомлення з методами розв’язання задач маршрутизації на графах. Набуття практичних навичок пошуку найкоротших шляхів за алгоритмами Дейкстри і Флойда та побудови мінімальної мережі (кістякового дерева).")

            doc.add_heading("ТЕОРЕТИЧНІ ВІДОМОСТІ", level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER
            doc.add_paragraph("Алгоритм Дейкстри — алгоритм на графах, винайдений нідерландським ученим Едсгером Дейкстрою в 1959 році. Знаходить найкоротший шлях від однієї вершини графа до всіх інших вершин. Працює лише для графів з ребрами невід'ємної ваги.")
            doc.add_paragraph("Алгоритм Флойда-Воршелла — динамічний алгоритм для знаходження найкоротших шляхів між усіма парами вершин у зваженому орієнтованому графі. Алгоритм використовує матрицю суміжності для поступового покращення шляху.")
            doc.add_paragraph("Мінімальне кістякове дерево (алгоритми Пріма або Крускала) — підмножина ребер зв'язного зваженого неорієнтованого графа, яка з'єднує всі вершини без утворення циклів, і при цьому загальна вага цих ребер є мінімальною.")

            doc.add_heading("ХІД РОБОТИ", level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER
            doc.add_paragraph("Завдання для варіанту №8:")
            doc.add_paragraph("1. Задано орієнтований зважений граф. Знайти найкоротші шляхи від початкової вершини (x1) до всіх інших за алгоритмом Дейкстри.")
            doc.add_paragraph("2. Знайти матрицю найкоротших шляхів між усіма парами вершин за алгоритмом Флойда.")
            doc.add_paragraph("3. Задано неорієнтований зважений граф. Знайти мінімальне кістякове дерево.")

            doc.add_paragraph("Програмна реалізація виконана мовою Python. Алгоритми реалізовано власноруч відповідно до теоретичних матеріалів. Для візуалізації використано бібліотеки tkinter та networkx/matplotlib.")

            doc.add_heading("РЕЗУЛЬТАТИ ВИКОНАННЯ", level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER

            doc.add_paragraph("1. Результат роботи алгоритму Дейкстри (динамічний вивід програми):", style='Normal')
            doc.add_paragraph(self.dijkstra_res if self.dijkstra_res else "Запустіть алгоритм Дейкстри в програмі.")

            doc.add_paragraph("2. Результат роботи алгоритму Флойда (динамічний вивід програми):", style='Normal')
            p = doc.add_paragraph(self.floyd_res if self.floyd_res else "Запустіть алгоритм Флойда в програмі.")
            p.style.font.name = 'Courier New' # Для збереження форматування матриці

            doc.add_paragraph("3. Результат побудови мінімальної мережі (динамічний вивід програми):", style='Normal')
            doc.add_paragraph(self.mst_res if self.mst_res else "Запустіть алгоритм побудови мінімальної мережі в програмі.")

            doc.add_heading("ВИСНОВКИ", level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER
            doc.add_paragraph("Під час виконання лабораторної роботи було досліджено алгоритми Дейкстри та Флойда для знаходження найкоротших шляхів у графі, а також алгоритм Крускала для пошуку мінімального кістякового дерева. Було розроблено програму мовою Python, яка за допомогою графічного інтерфейсу та засобів візуалізації демонструє роботу вказаних алгоритмів. Реалізація алгоритмів була виконана власноруч згідно з теоретичним матеріалом. Отримані результати підтверджують коректність роботи реалізованих алгоритмів для графа варіанту №8.")

            report_path = os.path.join(os.getcwd(), 'Zvit.docx')
            doc.save(report_path)
            self.report_status.config(text=f"Звіт успішно збережено: {report_path}")
            messagebox.showinfo("Успіх", f"Звіт успішно згенеровано!\n{report_path}")
        except Exception as e:
            messagebox.showerror("Помилка при генерації звіту", str(e))
            self.report_status.config(text="Помилка при генерації звіту.", foreground="red")


if __name__ == "__main__":
    app = GraphApp()
    app.mainloop()
