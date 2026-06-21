"""
Smart Product Search System - GUI Application
Interactive GUI for product search with BFS and A* algorithms
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import networkx as nx
from smart_product_search import (
    ProductSearchAgent, create_sample_products, Product
)
import time


class ProductSearchGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🛒 Smart Product Search & Ranking System - AI Agent")
        self.root.geometry("1600x900")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize the search system
        self.products, self.similarity_graph = create_sample_products()
        self.agent = ProductSearchAgent(self.products, self.similarity_graph)
        
        # Search history
        self.search_history = []
        self.current_bfs_result = None
        self.current_astar_result = None
        
        # Setup UI
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the main UI components"""
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=70)
        title_frame.pack(fill='x', pady=(0, 5))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="🛒 Smart Product Search & Ranking System",
            font=('Arial', 22, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(pady=15)
        
        # Main container
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Left Panel - Controls
        left_panel = tk.Frame(main_container, bg='white', width=450, relief='raised', borderwidth=2)
        left_panel.pack(side='left', fill='both', padx=(0, 5))
        left_panel.pack_propagate(False)
        
        # Right Panel - Visualization
        right_panel = tk.Frame(main_container, bg='white', relief='raised', borderwidth=2)
        right_panel.pack(side='right', fill='both', expand=True)
        
        self.setup_control_panel(left_panel)
        self.setup_visualization_panel(right_panel)
        
    def setup_control_panel(self, parent):
        """Setup the control panel with search parameters"""
        # Scrollable frame
        canvas = tk.Canvas(parent, bg='white')
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Title
        title = tk.Label(
            scrollable_frame,
            text="🎯 Search Configuration",
            font=('Arial', 16, 'bold'),
            bg='white',
            fg='#2c3e50'
        )
        title.pack(pady=15)
        
        # User Preferences Frame
        pref_frame = tk.LabelFrame(
            scrollable_frame,
            text="User Preferences (Goal State)",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        pref_frame.pack(fill='x', padx=10, pady=10)
        
        # Price preference
        tk.Label(pref_frame, text="💰 Ideal Price ($):", font=('Arial', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5)
        self.price_var = tk.StringVar(value='500')
        price_entry = tk.Entry(pref_frame, textvariable=self.price_var, font=('Arial', 10), width=15)
        price_entry.grid(row=0, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Rating preference
        tk.Label(pref_frame, text="⭐ Ideal Rating (0-5):", font=('Arial', 10), bg='white').grid(row=1, column=0, sticky='w', pady=5)
        self.rating_var = tk.StringVar(value='4.5')
        rating_entry = tk.Entry(pref_frame, textvariable=self.rating_var, font=('Arial', 10), width=15)
        rating_entry.grid(row=1, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Brand preference
        tk.Label(pref_frame, text="🏷️ Ideal Brand (0-10):", font=('Arial', 10), bg='white').grid(row=2, column=0, sticky='w', pady=5)
        self.brand_var = tk.StringVar(value='8.0')
        brand_entry = tk.Entry(pref_frame, textvariable=self.brand_var, font=('Arial', 10), width=15)
        brand_entry.grid(row=2, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Features preference
        tk.Label(pref_frame, text="✨ Ideal Features (0-10):", font=('Arial', 10), bg='white').grid(row=3, column=0, sticky='w', pady=5)
        self.features_var = tk.StringVar(value='8.5')
        features_entry = tk.Entry(pref_frame, textvariable=self.features_var, font=('Arial', 10), width=15)
        features_entry.grid(row=3, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        pref_frame.columnconfigure(1, weight=1)
        
        # Starting Product Frame
        start_frame = tk.LabelFrame(
            scrollable_frame,
            text="Starting Product",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        start_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(start_frame, text="🔍 Start from:", font=('Arial', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5)
        self.start_product_var = tk.StringVar(value='P2')
        product_ids = list(self.products.keys())
        product_names = [f"{pid}: {self.products[pid].name}" for pid in product_ids]
        start_combo = ttk.Combobox(
            start_frame,
            textvariable=self.start_product_var,
            values=product_ids,
            state='readonly',
            width=20
        )
        start_combo.grid(row=0, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Display product info
        self.product_info_label = tk.Label(
            start_frame,
            text="",
            font=('Arial', 9),
            bg='white',
            fg='#555',
            wraplength=350,
            justify='left'
        )
        self.product_info_label.grid(row=1, column=0, columnspan=2, sticky='w', pady=5)
        start_combo.bind('<<ComboboxSelected>>', self.update_product_info)
        self.update_product_info()
        
        start_frame.columnconfigure(1, weight=1)
        
        # Search Settings
        settings_frame = tk.LabelFrame(
            scrollable_frame,
            text="Search Settings",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=15,
            pady=15
        )
        settings_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(settings_frame, text="📊 Max Results:", font=('Arial', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5)
        self.max_results_var = tk.StringVar(value='5')
        results_spin = tk.Spinbox(settings_frame, from_=1, to=10, textvariable=self.max_results_var, font=('Arial', 10), width=13)
        results_spin.grid(row=0, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        settings_frame.columnconfigure(1, weight=1)
        
        # Search Buttons
        button_frame = tk.Frame(scrollable_frame, bg='white')
        button_frame.pack(fill='x', padx=10, pady=15)
        
        # Set Preferences Button
        set_pref_btn = tk.Button(
            button_frame,
            text="✅ Set Preferences",
            command=self.set_preferences,
            font=('Arial', 11, 'bold'),
            bg='#3498db',
            fg='white',
            padx=15,
            pady=8,
            relief='raised',
            cursor='hand2'
        )
        set_pref_btn.pack(fill='x', pady=5)
        
        # Run BFS Button
        bfs_btn = tk.Button(
            button_frame,
            text="🔵 Run BFS Search",
            command=self.run_bfs,
            font=('Arial', 11, 'bold'),
            bg='#3498db',
            fg='white',
            padx=15,
            pady=8,
            relief='raised',
            cursor='hand2'
        )
        bfs_btn.pack(fill='x', pady=5)
        
        # Run A* Button
        astar_btn = tk.Button(
            button_frame,
            text="🔴 Run A* Search",
            command=self.run_astar,
            font=('Arial', 11, 'bold'),
            bg='#e74c3c',
            fg='white',
            padx=15,
            pady=8,
            relief='raised',
            cursor='hand2'
        )
        astar_btn.pack(fill='x', pady=5)
        
        # Run Both Button
        both_btn = tk.Button(
            button_frame,
            text="⚡ Compare BFS vs A*",
            command=self.run_both,
            font=('Arial', 11, 'bold'),
            bg='#27ae60',
            fg='white',
            padx=15,
            pady=10,
            relief='raised',
            cursor='hand2'
        )
        both_btn.pack(fill='x', pady=5)
        
        # Clear Button
        clear_btn = tk.Button(
            button_frame,
            text="🗑️ Clear Results",
            command=self.clear_results,
            font=('Arial', 10),
            bg='#95a5a6',
            fg='white',
            padx=15,
            pady=6,
            relief='raised',
            cursor='hand2'
        )
        clear_btn.pack(fill='x', pady=5)
        
        # Results Frame
        results_frame = tk.LabelFrame(
            scrollable_frame,
            text="Search Results",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50',
            padx=10,
            pady=10
        )
        results_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.results_text = scrolledtext.ScrolledText(
            results_frame,
            width=50,
            height=20,
            font=('Courier', 9),
            bg='#ecf0f1',
            fg='#2c3e50',
            wrap='word'
        )
        self.results_text.pack(fill='both', expand=True)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def setup_visualization_panel(self, parent):
        """Setup the visualization panel"""
        # Notebook for tabs
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tab 1: Product Graph
        graph_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(graph_frame, text="📊 Product Network")
        
        self.graph_fig = Figure(figsize=(10, 8), dpi=100)
        self.graph_ax = self.graph_fig.add_subplot(111)
        self.graph_canvas = FigureCanvasTkAgg(self.graph_fig, graph_frame)
        self.graph_canvas.get_tk_widget().pack(fill='both', expand=True, padx=5, pady=5)
        
        # Tab 2: Comparison Chart
        comparison_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(comparison_frame, text="📈 Algorithm Comparison")
        
        self.comp_fig = Figure(figsize=(10, 8), dpi=100)
        self.comp_canvas = FigureCanvasTkAgg(self.comp_fig, comparison_frame)
        self.comp_canvas.get_tk_widget().pack(fill='both', expand=True, padx=5, pady=5)
        
        # Tab 3: Product Rankings
        ranking_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(ranking_frame, text="🏆 Product Rankings")
        
        self.rank_fig = Figure(figsize=(10, 8), dpi=100)
        self.rank_canvas = FigureCanvasTkAgg(self.rank_fig, ranking_frame)
        self.rank_canvas.get_tk_widget().pack(fill='both', expand=True, padx=5, pady=5)
        
        # Initial visualization
        self.visualize_product_network()
        
    def update_product_info(self, event=None):
        """Update product information display"""
        product_id = self.start_product_var.get()
        if product_id in self.products:
            product = self.products[product_id]
            info = f"📦 {product.name}\n💰 ${product.price} | ⭐{product.rating} | 🏷️{product.brand_score} | ✨{product.features_score}"
            self.product_info_label.config(text=info)
    
    def set_preferences(self):
        """Set user preferences in the agent"""
        try:
            price = float(self.price_var.get())
            rating = float(self.rating_var.get())
            brand = float(self.brand_var.get())
            features = float(self.features_var.get())
            
            self.agent.set_user_preferences(price, rating, brand, features)
            
            self.results_text.insert(tk.END, "\n" + "="*60 + "\n")
            self.results_text.insert(tk.END, "✅ PREFERENCES SET\n")
            self.results_text.insert(tk.END, "="*60 + "\n")
            self.results_text.insert(tk.END, f"💰 Ideal Price: ${price}\n")
            self.results_text.insert(tk.END, f"⭐ Ideal Rating: {rating}/5.0\n")
            self.results_text.insert(tk.END, f"🏷️ Ideal Brand: {brand}/10\n")
            self.results_text.insert(tk.END, f"✨ Ideal Features: {features}/10\n")
            self.results_text.insert(tk.END, "="*60 + "\n")
            self.results_text.see(tk.END)
            
            # Update visualization
            self.visualize_product_network()
            
            messagebox.showinfo("Success", "User preferences set successfully!")
            
        except ValueError as e:
            messagebox.showerror("Error", "Please enter valid numeric values for all preferences.")
    
    def run_bfs(self):
        """Run BFS search"""
        if not self.agent.user_preferences:
            messagebox.showwarning("Warning", "Please set user preferences first!")
            return
        
        try:
            start_product = self.start_product_var.get()
            max_results = int(self.max_results_var.get())
            
            self.results_text.insert(tk.END, "\n" + "🔵"*30 + "\n")
            self.results_text.insert(tk.END, "RUNNING BFS SEARCH...\n")
            self.results_text.insert(tk.END, "🔵"*30 + "\n")
            self.results_text.see(tk.END)
            self.root.update()
            
            result = self.agent.bfs_search(start_product, max_results)
            self.current_bfs_result = result
            
            self.display_search_results(result, "BFS")
            self.visualize_search_path(result, "BFS")
            
        except Exception as e:
            messagebox.showerror("Error", f"BFS search failed: {str(e)}")
    
    def run_astar(self):
        """Run A* search"""
        if not self.agent.user_preferences:
            messagebox.showwarning("Warning", "Please set user preferences first!")
            return
        
        try:
            start_product = self.start_product_var.get()
            max_results = int(self.max_results_var.get())
            
            self.results_text.insert(tk.END, "\n" + "🔴"*30 + "\n")
            self.results_text.insert(tk.END, "RUNNING A* SEARCH...\n")
            self.results_text.insert(tk.END, "🔴"*30 + "\n")
            self.results_text.see(tk.END)
            self.root.update()
            
            result = self.agent.astar_search(start_product, max_results)
            self.current_astar_result = result
            
            self.display_search_results(result, "A*")
            self.visualize_search_path(result, "A*")
            
        except Exception as e:
            messagebox.showerror("Error", f"A* search failed: {str(e)}")
    
    def run_both(self):
        """Run both BFS and A* and compare"""
        if not self.agent.user_preferences:
            messagebox.showwarning("Warning", "Please set user preferences first!")
            return
        
        try:
            start_product = self.start_product_var.get()
            max_results = int(self.max_results_var.get())
            
            self.results_text.insert(tk.END, "\n" + "⚡"*30 + "\n")
            self.results_text.insert(tk.END, "COMPARING BFS vs A*...\n")
            self.results_text.insert(tk.END, "⚡"*30 + "\n")
            self.results_text.see(tk.END)
            self.root.update()
            
            # Run BFS
            bfs_result = self.agent.bfs_search(start_product, max_results)
            self.current_bfs_result = bfs_result
            
            # Run A*
            astar_result = self.agent.astar_search(start_product, max_results)
            self.current_astar_result = astar_result
            
            # Display results
            self.display_search_results(bfs_result, "BFS")
            self.display_search_results(astar_result, "A*")
            
            # Display comparison
            self.display_comparison(bfs_result, astar_result)
            
            # Update visualizations
            self.visualize_comparison_chart()
            self.visualize_product_rankings()
            
            # Switch to comparison tab
            self.notebook.select(1)
            
        except Exception as e:
            messagebox.showerror("Error", f"Comparison failed: {str(e)}")
    
    def display_search_results(self, result, algorithm_name):
        """Display search results in text area"""
        self.results_text.insert(tk.END, f"\n{'='*60}\n")
        self.results_text.insert(tk.END, f"{algorithm_name} SEARCH RESULTS\n")
        self.results_text.insert(tk.END, f"{'='*60}\n")
        self.results_text.insert(tk.END, f"Nodes Expanded: {result['nodes_expanded']}\n")
        self.results_text.insert(tk.END, f"Execution Time: {result['execution_time']:.4f} ms\n")
        self.results_text.insert(tk.END, f"Products Found: {len(result['results'])}\n")
        self.results_text.insert(tk.END, f"{'='*60}\n\n")
        
        if result['results']:
            for i, item in enumerate(result['results'][:5], 1):
                product = item['product']
                score = item['similarity_score']
                self.results_text.insert(tk.END, f"{i}. {product.name}\n")
                self.results_text.insert(tk.END, f"   💰 ${product.price} | ⭐{product.rating} | 🏷️{product.brand_score} | ✨{product.features_score}\n")
                self.results_text.insert(tk.END, f"   📊 Match Score: {score:.2f}\n\n")
        else:
            self.results_text.insert(tk.END, "❌ No products found\n")
        
        self.results_text.see(tk.END)
    
    def display_comparison(self, bfs_result, astar_result):
        """Display algorithm comparison"""
        self.results_text.insert(tk.END, f"\n{'='*60}\n")
        self.results_text.insert(tk.END, "⚡ ALGORITHM COMPARISON\n")
        self.results_text.insert(tk.END, f"{'='*60}\n")
        
        speedup = bfs_result['execution_time'] / astar_result['execution_time'] if astar_result['execution_time'] > 0 else float('inf')
        efficiency = (1 - astar_result['nodes_expanded'] / bfs_result['nodes_expanded']) * 100 if bfs_result['nodes_expanded'] > 0 else 0
        
        self.results_text.insert(tk.END, f"⏱️  Speed: A* is {speedup:.2f}x faster\n")
        self.results_text.insert(tk.END, f"🧠 Efficiency: A* expanded {efficiency:.1f}% fewer nodes\n")
        self.results_text.insert(tk.END, f"🎯 Winner: A* Search\n")
        self.results_text.insert(tk.END, f"{'='*60}\n")
        
        self.results_text.see(tk.END)
    
    def clear_results(self):
        """Clear all results"""
        self.results_text.delete(1.0, tk.END)
        self.current_bfs_result = None
        self.current_astar_result = None
        self.visualize_product_network()
        
        # Clear comparison charts
        self.comp_fig.clear()
        self.comp_canvas.draw()
        self.rank_fig.clear()
        self.rank_canvas.draw()
    
    def visualize_product_network(self):
        """Visualize product similarity network"""
        self.graph_ax.clear()
        
        # Create NetworkX graph
        G = nx.Graph()
        for product_id in self.products:
            G.add_node(product_id)
        
        for node, neighbors in self.similarity_graph.items():
            for neighbor, weight in neighbors:
                G.add_edge(node, neighbor, weight=weight)
        
        # Layout
        pos = nx.spring_layout(G, k=1.5, iterations=50, seed=42)
        
        # Calculate node colors based on similarity if preferences are set
        if self.agent.user_preferences:
            similarities = [self.agent.calculate_similarity(self.products[node]) for node in G.nodes()]
            max_sim = max(similarities) if similarities else 1
            node_colors = [plt.cm.RdYlGn(1 - min(s/max_sim, 1)) for s in similarities]
        else:
            node_colors = ['#3498db'] * len(G.nodes())
        
        # Draw
        nx.draw(G, pos, ax=self.graph_ax,
               node_color=node_colors,
               node_size=500,
               with_labels=True,
               font_size=8,
               font_weight='bold',
               edge_color='#cccccc',
               width=1,
               alpha=0.8)
        
        title = "Product Similarity Network"
        if self.agent.user_preferences:
            title += "\n(Green = Best Match, Red = Poor Match)"
        self.graph_ax.set_title(title, fontsize=12, fontweight='bold', pad=10)
        self.graph_ax.axis('off')
        
        self.graph_canvas.draw()
    
    def visualize_search_path(self, result, algorithm_name):
        """Visualize search path on graph"""
        self.graph_ax.clear()
        
        # Create NetworkX graph
        G = nx.Graph()
        for product_id in self.products:
            G.add_node(product_id)
        
        for node, neighbors in self.similarity_graph.items():
            for neighbor, weight in neighbors:
                G.add_edge(node, neighbor, weight=weight)
        
        pos = nx.spring_layout(G, k=1.5, iterations=50, seed=42)
        
        # Base graph
        nx.draw(G, pos, ax=self.graph_ax,
               node_color='#ecf0f1',
               node_size=400,
               with_labels=True,
               font_size=7,
               edge_color='#eeeeee',
               width=1,
               alpha=0.5)
        
        # Highlight path
        if result['results']:
            path = result['results'][0]['path']
            color = '#3498db' if algorithm_name == 'BFS' else '#e74c3c'
            
            if len(path) > 1:
                path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)]
                nx.draw_networkx_edges(G, pos, edgelist=path_edges, ax=self.graph_ax,
                                     edge_color=color, width=4, arrows=True, arrowsize=20)
            
            # Highlight nodes
            nx.draw_networkx_nodes(G, pos, nodelist=path, ax=self.graph_ax,
                                  node_color=color, node_size=700, edgecolors='black', linewidths=2)
            
            # Mark start and goal
            nx.draw_networkx_nodes(G, pos, nodelist=[path[0]], ax=self.graph_ax,
                                  node_color='#2ecc71', node_size=800, edgecolors='darkgreen', linewidths=3)
            nx.draw_networkx_nodes(G, pos, nodelist=[path[-1]], ax=self.graph_ax,
                                  node_color='#f39c12', node_size=900, node_shape='*', edgecolors='darkorange', linewidths=3)
        
        self.graph_ax.set_title(f'{algorithm_name} Search Path', fontsize=12, fontweight='bold', pad=10)
        self.graph_ax.axis('off')
        
        self.graph_canvas.draw()
        self.notebook.select(0)
    
    def visualize_comparison_chart(self):
        """Visualize algorithm comparison chart"""
        if not self.current_bfs_result or not self.current_astar_result:
            return
        
        self.comp_fig.clear()
        
        # Create subplots
        ax1 = self.comp_fig.add_subplot(2, 2, 1)
        ax2 = self.comp_fig.add_subplot(2, 2, 2)
        ax3 = self.comp_fig.add_subplot(2, 2, 3)
        ax4 = self.comp_fig.add_subplot(2, 2, 4)
        
        algorithms = ['BFS', 'A*']
        colors = ['#3498db', '#e74c3c']
        
        # Execution time
        times = [self.current_bfs_result['execution_time'], self.current_astar_result['execution_time']]
        bars1 = ax1.bar(algorithms, times, color=colors, edgecolor='black', linewidth=2)
        ax1.set_ylabel('Time (ms)', fontweight='bold')
        ax1.set_title('Execution Time', fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)
        for i, bar in enumerate(bars1):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height, f'{times[i]:.3f}',
                    ha='center', va='bottom', fontweight='bold')
        
        # Nodes expanded
        nodes = [self.current_bfs_result['nodes_expanded'], self.current_astar_result['nodes_expanded']]
        bars2 = ax2.bar(algorithms, nodes, color=colors, edgecolor='black', linewidth=2)
        ax2.set_ylabel('Nodes', fontweight='bold')
        ax2.set_title('Nodes Expanded', fontweight='bold')
        ax2.grid(axis='y', alpha=0.3)
        for i, bar in enumerate(bars2):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height, f'{nodes[i]}',
                    ha='center', va='bottom', fontweight='bold')
        
        # Products visited
        visited = [self.current_bfs_result['visited_count'], self.current_astar_result['visited_count']]
        bars3 = ax3.bar(algorithms, visited, color=colors, edgecolor='black', linewidth=2)
        ax3.set_ylabel('Products', fontweight='bold')
        ax3.set_title('Products Visited', fontweight='bold')
        ax3.grid(axis='y', alpha=0.3)
        for i, bar in enumerate(bars3):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height, f'{visited[i]}',
                    ha='center', va='bottom', fontweight='bold')
        
        # Speedup
        speedup = times[0] / times[1] if times[1] > 0 else 1
        efficiency = (1 - nodes[1] / nodes[0]) * 100 if nodes[0] > 0 else 0
        
        ax4.text(0.5, 0.7, f'A* is {speedup:.2f}x faster', ha='center', fontsize=14, fontweight='bold', color='#27ae60')
        ax4.text(0.5, 0.5, f'A* expanded {efficiency:.1f}% fewer nodes', ha='center', fontsize=12, color='#2c3e50')
        ax4.text(0.5, 0.3, '🏆 Winner: A* Search', ha='center', fontsize=16, fontweight='bold', color='#e74c3c')
        ax4.set_xlim(0, 1)
        ax4.set_ylim(0, 1)
        ax4.axis('off')
        
        self.comp_fig.suptitle('Algorithm Performance Comparison', fontsize=14, fontweight='bold')
        self.comp_fig.tight_layout()
        self.comp_canvas.draw()
    
    def visualize_product_rankings(self):
        """Visualize product rankings"""
        if not self.current_bfs_result and not self.current_astar_result:
            return
        
        self.rank_fig.clear()
        
        if self.current_astar_result and self.current_astar_result['results']:
            result = self.current_astar_result
            ax = self.rank_fig.add_subplot(111)
            
            products_data = result['results'][:10]
            product_names = [item['product'].name[:25] for item in products_data]
            scores = [item['similarity_score'] for item in products_data]
            
            # Invert for visualization
            max_score = max(scores) if scores else 1
            inverted_scores = [max_score - s for s in scores]
            
            colors_list = plt.cm.RdYlGn([s/max_score for s in inverted_scores])
            
            y_pos = range(len(product_names))
            bars = ax.barh(y_pos, inverted_scores, color=colors_list, edgecolor='black', linewidth=1.5)
            
            ax.set_yticks(y_pos)
            ax.set_yticklabels(product_names, fontsize=9)
            ax.invert_yaxis()
            ax.set_xlabel('Match Score (Higher is Better)', fontweight='bold', fontsize=11)
            ax.set_title('Top Product Rankings by A*\n(Based on User Preferences)', 
                        fontweight='bold', fontsize=13, pad=15)
            ax.grid(axis='x', alpha=0.3)
            
            # Add value labels
            for i, (bar, score) in enumerate(zip(bars, scores)):
                width = bar.get_width()
                product = products_data[i]['product']
                label = f'${product.price} | ⭐{product.rating} | Score: {score:.2f}'
                ax.text(width * 1.02, bar.get_y() + bar.get_height()/2., label,
                       ha='left', va='center', fontsize=8, fontweight='bold')
            
            self.rank_fig.tight_layout()
            self.rank_canvas.draw()


def main():
    root = tk.Tk()
    app = ProductSearchGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
