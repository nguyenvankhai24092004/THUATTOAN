import tkinter as tk
from tkinter import ttk
import random
import time
from data import EXPERIMENT_SET, CUSTOM_MAPS
from utils import distance, total_cost
from algorithms import split_procedure, extract_routes, clarke_wright, local_search_prins, two_opt

class DVRP_GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("HGA for DVRP - Christian Prins (2004)")
        self.root.geometry("1100x680")
        self.root.configure(bg="#F0F2F5")
        
        self.zoom, self.pan_x, self.pan_y = 4.5, 100, 80
        self.last_x, self.last_y = 0, 0
        self.population = []
        self.current_id = None
        self.baseline_cost = 0
        self.baseline_tour = []
        self.baseline_P = []
        self.n = self.W = self.L = 0
        self.q = self.c = self.d = None
        self.raw_nodes = []
        
        self.setup_ui()
        self.root.update()
        self.load_benchmark("P1")
    
    def setup_ui(self):
        self.sb = tk.Frame(self.root, bg="#1E293B", width=220)
        self.sb.pack(side=tk.LEFT, fill=tk.Y)
        self.sb.pack_propagate(False)
        
        tk.Label(self.sb, text="HGA - PRINS 2004", font=("Segoe UI", 11, "bold"), 
                 bg="#1E293B", fg="white").pack(pady=15)
        
        tk.Label(self.sb, text="Quần thể σ (K3)", bg="#1E293B", fg="#AAA").pack(anchor="w", padx=15)
        self.ent_pop = tk.Entry(self.sb, bg="#0F172A", fg="white")
        self.ent_pop.insert(0, "30")
        self.ent_pop.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        tk.Label(self.sb, text="Thế hệ α_max (K7)", bg="#1E293B", fg="#AAA").pack(anchor="w", padx=15)
        self.ent_gen = tk.Entry(self.sb, bg="#0F172A", fg="white")
        self.ent_gen.insert(0, "500")
        self.ent_gen.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        tk.Label(self.sb, text="Đột biến p_m (K5)", bg="#1E293B", fg="#AAA").pack(anchor="w", padx=15)
        self.ent_pm = tk.Entry(self.sb, bg="#0F172A", fg="white")
        self.ent_pm.insert(0, "0.2")
        self.ent_pm.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        tk.Label(self.sb, text="Δ (well-spaced)", bg="#1E293B", fg="#AAA").pack(anchor="w", padx=15)
        self.ent_delta = tk.Entry(self.sb, bg="#0F172A", fg="white")
        self.ent_delta.insert(0, "0.5")
        self.ent_delta.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        tk.Button(self.sb, text="CHẠY HGA", bg="#10B981", fg="white", 
                  font=("Segoe UI", 9, "bold"), command=self.run_hga).pack(fill=tk.X, padx=15, pady=15)
        
        self.lbl_info = tk.Label(self.sb, text="Ready", bg="#1E293B", fg="#888")
        self.lbl_info.pack(pady=10)
        
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.tab_viz = tk.Frame(self.tabs, bg="#F0F2F5")
        self.tabs.add(self.tab_viz, text="Trực quan hóa")
        
        self.tab_bench = tk.Frame(self.tabs, bg="#F0F2F5")
        self.tabs.add(self.tab_bench, text="Bảng kết quả")
        
        self.setup_tab_viz()
        self.setup_tab_bench()
    
    def setup_tab_viz(self):
        tool = tk.Frame(self.tab_viz, bg="#F0F2F5")
        tool.pack(fill=tk.X, pady=2)
        
        self.cb_pb = ttk.Combobox(tool, values=list(EXPERIMENT_SET.keys()), state="readonly", width=5)
        self.cb_pb.set("P1")
        self.cb_pb.pack(side=tk.LEFT, padx=10)
        
        tk.Button(tool, text="TẢI DỮ LIỆU", command=lambda: self.load_benchmark(self.cb_pb.get())).pack(side=tk.LEFT)
        
        self.lbl_stats = tk.Label(tool, text="", font=("Arial", 8, "italic"), bg="#F0F2F5")
        self.lbl_stats.pack(side=tk.RIGHT, padx=10)
        
        stat_f = tk.Frame(self.tab_viz, bg="white", height=40, highlightthickness=1, highlightbackground="#DDD")
        stat_f.pack(fill=tk.X, pady=5, padx=5)
        stat_f.pack_propagate(False)
        
        self.lbl_cost = tk.Label(stat_f, text="Cost: 0.00", font=("Segoe UI", 10, "bold"), fg="#6366F1", bg="white")
        self.lbl_cost.pack(side=tk.LEFT, padx=15)
        
        self.lbl_gap = tk.Label(stat_f, text="Cải thiện: 0.00%", font=("Segoe UI", 10, "bold"), fg="#F59E0B", bg="white")
        self.lbl_gap.pack(side=tk.RIGHT, padx=15)
        
        self.prog = ttk.Progressbar(self.tab_viz, length=100, mode='determinate')
        self.prog.pack(fill=tk.X, pady=2, padx=5)
        
        self.canv = tk.Canvas(self.tab_viz, bg="white", highlightthickness=1, highlightbackground="#EEE")
        self.canv.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.canv.bind("<Button-1>", lambda e: self.set_mouse(e))
        self.canv.bind("<B1-Motion>", self.pan)
        self.canv.bind("<MouseWheel>", self.zoom_map)
    
    def setup_tab_bench(self):
        container = tk.Frame(self.tab_bench, bg="white", padx=10, pady=10)
        container.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(container, text="BẢNG 1: THÔNG SỐ VÀ KẾT QUẢ TỐI ƯU (HGA)", 
                 font=("Segoe UI", 11, "bold"), bg="white", fg="#1E293B").pack(pady=(5, 10))
        
        cols1 = ("Pb", "n", "W", "L", "F(Pi1)", "Best GA", "Improve", "Time")
        self.tree = ttk.Treeview(container, columns=cols1, show='headings', height=5)
        for c in cols1:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=85, anchor="center")
        self.tree.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(container, text="BẢNG 2: SO SÁNH CHI PHÍ GIỮA CÁC THUẬT TOÁN", 
                 font=("Segoe UI", 11, "bold"), bg="white", fg="#1E293B").pack(pady=(5, 10))
        
        cols2 = ("Pb", "NN", "CW", "Pure GA", "HGA (Proposed)")
        self.tree_comp = ttk.Treeview(container, columns=cols2, show='headings', height=5)
        for c in cols2:
            self.tree_comp.heading(c, text=c)
            self.tree_comp.column(c, width=120, anchor="center")
        self.tree_comp.pack(fill=tk.X)
        
        for pid, d in EXPERIMENT_SET.items():
            L_str = d['L'] if d['L'] != float('inf') else "∞"
            self.tree.insert("", "end", values=(pid, d['n'], d['W'], L_str, "-", "-", "-", "Wait"))
            self.tree_comp.insert("", "end", values=(pid, "-", "-", "-", "-"))
    
    def set_mouse(self, e):
        self.last_x, self.last_y = e.x, e.y
    
    def pan(self, e):
        self.pan_x += e.x - self.last_x
        self.pan_y += e.y - self.last_y
        self.last_x, self.last_y = e.x, e.y
        self.draw()
    
    def zoom_map(self, e):
        self.zoom *= 1.1 if e.delta > 0 else 0.9
        self.draw()
    
    def load_benchmark(self, pid):
        conf = EXPERIMENT_SET[pid]
        map_d = CUSTOM_MAPS[conf['map']]
        self.n = conf['n']
        self.W = conf['W']
        self.L = conf['L']
        
        self.raw_nodes = [map_d['depot']] + [(n[0], n[1]) for n in map_d['nodes'][:self.n]]
        self.q = [0] + [n[2] for n in map_d['nodes'][:self.n]]
        self.d = [0] * (self.n + 1)
        
        self.c = [[distance(self.raw_nodes[i], self.raw_nodes[j]) for j in range(self.n+1)] for i in range(self.n+1)]
        
        tour = [0]
        unvisited = list(range(1, self.n+1))
        curr = 0
        while unvisited:
            nxt = min(unvisited, key=lambda x: self.c[curr][x])
            unvisited.remove(nxt)
            tour.append(nxt)
            curr = nxt
        
        V, P = split_procedure(self.n, self.W, self.L, self.q, self.c, self.d, tour)
        routes = extract_routes(self.n, tour, P)
        routes = [two_opt(r, self.c, self.d) for r in routes]
        self.baseline_cost = total_cost(routes, self.c, self.d)
        self.baseline_tour = [0]
        for r in routes:
            self.baseline_tour.extend(r)
        self.baseline_P = P
        
        self.current_id = pid
        self.lbl_stats.config(text=f"n={self.n}, W={self.W}, L={self.L}")
        
        self.canv.update()
        cw, ch = self.canv.winfo_width(), self.canv.winfo_height()
        if cw < 100:
            cw, ch = 800, 500
        xs = [p[0] for p in self.raw_nodes]
        ys = [p[1] for p in self.raw_nodes]
        min_x, max_x, min_y, max_y = min(xs), max(xs), min(ys), max(ys)
        rx, ry = max(1, max_x - min_x), max(1, max_y - min_y)
        self.zoom = min((cw - 160) / rx, (ch - 160) / ry)
        self.pan_x = (cw - (max_x + min_x) * self.zoom) / 2
        self.pan_y = (ch - (max_y + min_y) * self.zoom) / 2
        self.draw()
    
    def draw(self):
        self.canv.delete("all")
        if not hasattr(self, 'raw_nodes'):
            return
        
        def trans(p):
            return (p[0] * self.zoom + self.pan_x, p[1] * self.zoom + self.pan_y)
        
        sn = [trans(p) for p in self.raw_nodes]
        
        self.canv.create_rectangle(sn[0][0]-5, sn[0][1]-5, sn[0][0]+5, sn[0][1]+5, fill="#1E293B")
        
        for i in range(1, self.n+1):
            self.canv.create_oval(sn[i][0]-3, sn[i][1]-3, sn[i][0]+3, sn[i][1]+3, fill="white", outline="#6366F1")
        
        if self.population:
            best = min(self.population, key=lambda x: x['cost'])
            routes = extract_routes(self.n, best['S'], best['P'])
            colors = ['#6366F1', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899', '#06B6D4']
            for idx, r in enumerate(routes):
                pts = [sn[0]] + [sn[c] for c in r] + [sn[0]]
                for i in range(len(pts)-1):
                    self.canv.create_line(pts[i], pts[i+1], fill=colors[idx % len(colors)], width=2, arrow=tk.LAST)
            
            self.lbl_cost.config(text=f"Cost: {best['cost']:.2f}")
            if self.baseline_cost > 0:
                gap = ((self.baseline_cost - best['cost']) / self.baseline_cost) * 100
                self.lbl_gap.config(text=f"Cải thiện: {max(0, gap):.2f}%")
    
    def is_well_spaced(self, new_cost, delta):
        for p in self.population:
            if abs(p['cost'] - new_cost) < delta:
                return False
        return True
    
    def run_pure_ga(self, sigma, max_gen):
        pop = []
        while len(pop) < sigma:
            S = [0] + random.sample(range(1, self.n+1), self.n)
            V, P = split_procedure(self.n, self.W, self.L, self.q, self.c, self.d, S)
            pop.append({'S': S, 'cost': V[self.n], 'P': P})
        
        for gen in range(max_gen):
            p1 = min(random.sample(pop, 3), key=lambda x: x['cost'])['S']
            p2 = min(random.sample(pop, 3), key=lambda x: x['cost'])['S']
            a, b = sorted(random.sample(range(1, self.n+1), 2))
            child = [0] + [-1] * self.n
            child[a:b+1] = p1[a:b+1]
            p2_remain = [x for x in p2[1:] if x not in child]
            idx = 0
            for i in range(1, self.n+1):
                if child[i] == -1:
                    child[i] = p2_remain[idx]
                    idx += 1
            V, P = split_procedure(self.n, self.W, self.L, self.q, self.c, self.d, child)
            new_cost = V[self.n]
            worst_idx = max(range(len(pop)), key=lambda i: pop[i]['cost'])
            if new_cost < pop[worst_idx]['cost']:
                pop[worst_idx] = {'S': child, 'cost': new_cost, 'P': P}
        
        return min(p['cost'] for p in pop)
    
    def run_hga(self):
        try:
            sigma = int(self.ent_pop.get())
            alpha_max = int(self.ent_gen.get())
            pm = float(self.ent_pm.get())
            delta = float(self.ent_delta.get())
        except:
            return
        
        start_time = time.time()
        self.lbl_info.config(text="Đang chạy HGA...", fg="#F59E0B")
        self.root.update()
        
        self.population = [{'S': self.baseline_tour, 'cost': self.baseline_cost, 'P': self.baseline_P}]
        
        cw_routes = clarke_wright(self.n, self.W, self.L, self.q, self.c, self.d)
        cw_tour = [0]
        for r in cw_routes:
            cw_tour.extend(r)
        V_cw, P_cw = split_procedure(self.n, self.W, self.L, self.q, self.c, self.d, cw_tour)
        cw_cost = V_cw[self.n]
        if self.is_well_spaced(cw_cost, delta):
            self.population.append({'S': cw_tour, 'cost': cw_cost, 'P': P_cw})
        
        while len(self.population) < sigma:
            S = [0] + random.sample(range(1, self.n+1), self.n)
            V, P = split_procedure(self.n, self.W, self.L, self.q, self.c, self.d, S)
            if self.is_well_spaced(V[self.n], delta):
                self.population.append({'S': S, 'cost': V[self.n], 'P': P})
        
        self.population.sort(key=lambda x: x['cost'])
        
        cw_cost_final = cw_cost
        baseline_cost_final = self.baseline_cost
        pure_ga_cost = self.run_pure_ga(sigma, alpha_max)
        
        self.prog['maximum'] = alpha_max
        best_ever = self.population[0]['cost']
        no_improve = 0
        
        for gen in range(alpha_max):
            p1 = min(random.sample(self.population, 3), key=lambda x: x['cost'])['S']
            p2 = min(random.sample(self.population, 3), key=lambda x: x['cost'])['S']
            a, b = sorted(random.sample(range(1, self.n+1), 2))
            child = [0] + [-1] * self.n
            child[a:b+1] = p1[a:b+1]
            p2_remain = [x for x in p2[1:] if x not in child]
            idx = 0
            for i in range(1, self.n+1):
                if child[i] == -1:
                    child[i] = p2_remain[idx]
                    idx += 1
            
            if random.random() < pm:
                V, P = split_procedure(self.n, self.W, self.L, self.q, self.c, self.d, child)
                routes = extract_routes(self.n, child, P)
                routes = local_search_prins(self.n, self.W, self.L, self.q, self.c, self.d, routes)
                child = [0]
                for r in routes:
                    child.extend(r)
            
            V, P = split_procedure(self.n, self.W, self.L, self.q, self.c, self.d, child)
            new_cost = V[self.n]
            
            worst_idx = max(range(len(self.population)), key=lambda i: self.population[i]['cost'])
            if new_cost < self.population[worst_idx]['cost'] and self.is_well_spaced(new_cost, delta):
                self.population[worst_idx] = {'S': child, 'cost': new_cost, 'P': P}
                self.population.sort(key=lambda x: x['cost'])
                if new_cost < best_ever:
                    best_ever = new_cost
                    no_improve = 0
                else:
                    no_improve += 1
            else:
                no_improve += 1
            
            if gen % 20 == 0:
                self.prog['value'] = gen
                self.draw()
                self.root.update()
            
            if no_improve >= 100:
                break
        
        self.prog['value'] = alpha_max
        best = self.population[0]
        gap = ((baseline_cost_final - best['cost']) / baseline_cost_final) * 100
        
        for item in self.tree.get_children():
            if self.tree.item(item)['values'][0] == self.current_id:
                L_str = self.L if self.L != float('inf') else "∞"
                self.tree.item(item, values=(
                    self.current_id, self.n, self.W, L_str,
                    f"{baseline_cost_final:.2f}", f"{best['cost']:.2f}",
                    f"{max(0, gap):.2f}%", f"{time.time()-start_time:.1f}"
                ))
        
        for item in self.tree_comp.get_children():
            if self.tree_comp.item(item)['values'][0] == self.current_id:
                self.tree_comp.item(item, values=(
                    self.current_id, f"{baseline_cost_final:.2f}", f"{cw_cost_final:.2f}",
                    f"{pure_ga_cost:.2f}", f"{best['cost']:.2f}"
                ))
        
        self.lbl_info.config(text="Hoàn thành!", fg="#10B981")
        self.draw()
        self.root.update()

if __name__ == "__main__":
    root = tk.Tk()
    app = DVRP_GUI(root)
    root.mainloop()