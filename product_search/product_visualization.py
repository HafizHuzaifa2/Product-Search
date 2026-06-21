"""
Visualization Module for Smart Product Search System
Creates interactive visualizations of product similarity graph and search paths
"""

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.patches import FancyBboxPatch
import matplotlib.patches as mpatches


def visualize_product_graph(products, similarity_graph, user_preferences, agent, 
                            bfs_path=None, astar_path=None, save_file=None):
    """
    Create visualization of product similarity graph with search paths
    
    Args:
        products: Dictionary of Product objects
        similarity_graph: Adjacency list of product similarities
        user_preferences: User's ideal product attributes
        agent: ProductSearchAgent instance
        bfs_path: BFS search path (list of product IDs)
        astar_path: A* search path (list of product IDs)
        save_file: Optional filename to save the visualization
    """
    
    # Create NetworkX graph
    G = nx.Graph()
    
    # Add nodes
    for product_id, product in products.items():
        G.add_node(product_id, 
                  name=product.name,
                  price=product.price,
                  rating=product.rating,
                  similarity=agent.calculate_similarity(product))
    
    # Add edges
    for node, neighbors in similarity_graph.items():
        for neighbor, weight in neighbors:
            G.add_edge(node, neighbor, weight=weight)
    
    # Create figure
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 10))
    
    # Layout
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    
    # Calculate node colors based on similarity to user preferences
    similarities = [G.nodes[node]['similarity'] for node in G.nodes()]
    max_sim = max(similarities) if similarities else 1
    
    # Node colors - gradient from green (best match) to red (worst match)
    node_colors = []
    for node in G.nodes():
        similarity = G.nodes[node]['similarity']
        # Normalize to 0-1 range, inverted (lower similarity = better = greener)
        normalized = 1 - min(similarity / max_sim, 1) if max_sim > 0 else 0
        node_colors.append(plt.cm.RdYlGn(normalized))
    
    # --- GRAPH 1: Product Similarity Network ---
    ax1.set_title('Product Similarity Network\n(Color intensity = Match with user preferences)', 
                 fontsize=16, fontweight='bold', pad=20)
    
    # Draw edges
    nx.draw_networkx_edges(G, pos, ax=ax1, edge_color='#cccccc', width=1, alpha=0.5)
    
    # Draw nodes
    node_sizes = [600 + (1 - G.nodes[node]['similarity']/max_sim) * 400 
                  for node in G.nodes()]
    nx.draw_networkx_nodes(G, pos, ax=ax1, 
                          node_color=node_colors,
                          node_size=node_sizes,
                          edgecolors='black',
                          linewidths=2)
    
    # Draw labels
    labels = {node: f"{data['name'][:12]}\n${data['price']}" 
             for node, data in G.nodes(data=True)}
    nx.draw_networkx_labels(G, pos, labels, ax=ax1, font_size=7, font_weight='bold')
    
    # Legend for Graph 1
    legend_elements = [
        mpatches.Patch(color=plt.cm.RdYlGn(0.9), label='Best Match'),
        mpatches.Patch(color=plt.cm.RdYlGn(0.5), label='Medium Match'),
        mpatches.Patch(color=plt.cm.RdYlGn(0.1), label='Poor Match')
    ]
    ax1.legend(handles=legend_elements, loc='upper right', fontsize=10)
    ax1.axis('off')
    
    # --- GRAPH 2: Search Path Comparison ---
    ax2.set_title('BFS vs A* Search Path Comparison\n(BFS=Blue, A*=Red)', 
                 fontsize=16, fontweight='bold', pad=20)
    
    # Draw base graph
    nx.draw_networkx_edges(G, pos, ax=ax2, edge_color='#eeeeee', width=1, alpha=0.3)
    
    # Highlight BFS path
    if bfs_path and len(bfs_path) > 1:
        bfs_edges = [(bfs_path[i], bfs_path[i+1]) for i in range(len(bfs_path)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=bfs_edges, ax=ax2,
                              edge_color='#3498db', width=4, alpha=0.7,
                              arrows=True, arrowsize=20, arrowstyle='->')
        # Highlight BFS nodes
        nx.draw_networkx_nodes(G, pos, nodelist=bfs_path, ax=ax2,
                              node_color='#3498db', node_size=700,
                              edgecolors='darkblue', linewidths=3)
    
    # Highlight A* path
    if astar_path and len(astar_path) > 1:
        astar_edges = [(astar_path[i], astar_path[i+1]) for i in range(len(astar_path)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=astar_edges, ax=ax2,
                              edge_color='#e74c3c', width=4, alpha=0.8,
                              arrows=True, arrowsize=20, arrowstyle='->')
        # Highlight A* nodes
        nx.draw_networkx_nodes(G, pos, nodelist=astar_path, ax=ax2,
                              node_color='#e74c3c', node_size=700,
                              edgecolors='darkred', linewidths=3)
    
    # Draw all other nodes
    other_nodes = [n for n in G.nodes() 
                   if (not bfs_path or n not in bfs_path) and 
                      (not astar_path or n not in astar_path)]
    nx.draw_networkx_nodes(G, pos, nodelist=other_nodes, ax=ax2,
                          node_color='#ecf0f1', node_size=400,
                          edgecolors='gray', linewidths=1, alpha=0.6)
    
    # Draw labels
    nx.draw_networkx_labels(G, pos, labels, ax=ax2, font_size=7, font_weight='bold')
    
    # Mark start and goal
    if bfs_path:
        nx.draw_networkx_nodes(G, pos, nodelist=[bfs_path[0]], ax=ax2,
                              node_color='#2ecc71', node_size=800,
                              edgecolors='darkgreen', linewidths=4, label='Start')
    if astar_path:
        goal_node = astar_path[-1]
        nx.draw_networkx_nodes(G, pos, nodelist=[goal_node], ax=ax2,
                              node_color='#f39c12', node_size=900,
                              edgecolors='darkorange', linewidths=4,
                              node_shape='*', label='Goal')
    
    # Legend for Graph 2
    legend_elements2 = [
        mpatches.Patch(color='#2ecc71', label='Start Product'),
        mpatches.Patch(color='#3498db', label='BFS Path'),
        mpatches.Patch(color='#e74c3c', label='A* Path'),
        mpatches.Patch(color='#f39c12', label='Goal Product')
    ]
    ax2.legend(handles=legend_elements2, loc='upper right', fontsize=10)
    ax2.axis('off')
    
    plt.tight_layout()
    
    if save_file:
        plt.savefig(save_file, dpi=300, bbox_inches='tight')
        print(f"✅ Visualization saved to: {save_file}")
    
    plt.show()


def plot_algorithm_comparison(bfs_result, astar_result, save_file=None):
    """
    Create bar charts comparing BFS and A* performance metrics
    """
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Algorithm Performance Comparison: BFS vs A*', 
                fontsize=16, fontweight='bold')
    
    algorithms = ['BFS', 'A*']
    colors = ['#3498db', '#e74c3c']
    
    # 1. Execution Time
    execution_times = [bfs_result['execution_time'], astar_result['execution_time']]
    bars1 = ax1.bar(algorithms, execution_times, color=colors, edgecolor='black', linewidth=2)
    ax1.set_ylabel('Time (milliseconds)', fontweight='bold')
    ax1.set_title('Execution Time (Lower is Better)', fontweight='bold')
    ax1.grid(axis='y', alpha=0.3)
    for i, bar in enumerate(bars1):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{execution_times[i]:.3f}ms',
                ha='center', va='bottom', fontweight='bold')
    
    # 2. Nodes Expanded
    nodes_expanded = [bfs_result['nodes_expanded'], astar_result['nodes_expanded']]
    bars2 = ax2.bar(algorithms, nodes_expanded, color=colors, edgecolor='black', linewidth=2)
    ax2.set_ylabel('Number of Nodes', fontweight='bold')
    ax2.set_title('Nodes Expanded (Lower is Better)', fontweight='bold')
    ax2.grid(axis='y', alpha=0.3)
    for i, bar in enumerate(bars2):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{nodes_expanded[i]}',
                ha='center', va='bottom', fontweight='bold')
    
    # 3. Products Visited
    visited_count = [bfs_result['visited_count'], astar_result['visited_count']]
    bars3 = ax3.bar(algorithms, visited_count, color=colors, edgecolor='black', linewidth=2)
    ax3.set_ylabel('Number of Products', fontweight='bold')
    ax3.set_title('Products Visited (Lower is Better)', fontweight='bold')
    ax3.grid(axis='y', alpha=0.3)
    for i, bar in enumerate(bars3):
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height,
                f'{visited_count[i]}',
                ha='center', va='bottom', fontweight='bold')
    
    # 4. Efficiency Comparison
    efficiency_metrics = ['Speed\n(Time)', 'Memory\n(Nodes)', 'Exploration\n(Visited)']
    bfs_norm = [1.0, 1.0, 1.0]  # Baseline
    astar_improvement = [
        bfs_result['execution_time'] / astar_result['execution_time'] if astar_result['execution_time'] > 0 else 1,
        bfs_result['nodes_expanded'] / astar_result['nodes_expanded'] if astar_result['nodes_expanded'] > 0 else 1,
        bfs_result['visited_count'] / astar_result['visited_count'] if astar_result['visited_count'] > 0 else 1
    ]
    
    x = range(len(efficiency_metrics))
    width = 0.35
    bars_bfs = ax4.bar([i - width/2 for i in x], bfs_norm, width, 
                       label='BFS', color=colors[0], edgecolor='black', linewidth=2)
    bars_astar = ax4.bar([i + width/2 for i in x], 
                         [1/val if val > 0 else 0 for val in astar_improvement], width,
                         label='A*', color=colors[1], edgecolor='black', linewidth=2)
    
    ax4.set_ylabel('Relative Performance (BFS = 1.0)', fontweight='bold')
    ax4.set_title('Relative Efficiency (Lower is Better)', fontweight='bold')
    ax4.set_xticks(x)
    ax4.set_xticklabels(efficiency_metrics)
    ax4.legend()
    ax4.grid(axis='y', alpha=0.3)
    ax4.axhline(y=1.0, color='black', linestyle='--', linewidth=1, alpha=0.5)
    
    plt.tight_layout()
    
    if save_file:
        plt.savefig(save_file, dpi=300, bbox_inches='tight')
        print(f"✅ Comparison chart saved to: {save_file}")
    
    plt.show()


def create_product_ranking_chart(results, algorithm_name, save_file=None):
    """Create horizontal bar chart showing product rankings"""
    
    if not results or not results['results']:
        print(f"No results to visualize for {algorithm_name}")
        return
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    products_data = results['results'][:10]  # Top 10
    product_names = [item['product'].name for item in products_data]
    similarity_scores = [item['similarity_score'] for item in products_data]
    
    # Invert scores for better visualization (higher bar = better match)
    max_score = max(similarity_scores) if similarity_scores else 1
    inverted_scores = [max_score - score for score in similarity_scores]
    
    # Create color gradient
    colors = plt.cm.RdYlGn([score/max_score for score in inverted_scores])
    
    y_pos = range(len(product_names))
    bars = ax.barh(y_pos, inverted_scores, color=colors, edgecolor='black', linewidth=1.5)
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(product_names, fontsize=10)
    ax.invert_yaxis()
    ax.set_xlabel('Match Score (Higher is Better)', fontweight='bold', fontsize=12)
    ax.set_title(f'Top Product Rankings - {algorithm_name}\n(Based on User Preferences)', 
                fontweight='bold', fontsize=14, pad=15)
    ax.grid(axis='x', alpha=0.3)
    
    # Add value labels
    for i, (bar, score) in enumerate(zip(bars, similarity_scores)):
        width = bar.get_width()
        product = products_data[i]['product']
        label = f'${product.price} | ⭐{product.rating} | Score: {score:.2f}'
        ax.text(width, bar.get_y() + bar.get_height()/2., label,
               ha='left', va='center', fontsize=9, fontweight='bold',
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    plt.tight_layout()
    
    if save_file:
        plt.savefig(save_file, dpi=300, bbox_inches='tight')
        print(f"✅ Ranking chart saved to: {save_file}")
    
    plt.show()


if __name__ == "__main__":
    print("This is a visualization module. Run smart_product_search.py for the main demo.")
    print("Or run demo_with_visualization.py to see visualizations.")
