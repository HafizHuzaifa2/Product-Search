"""
Complete Demo with Visualization
Smart Product Search and Ranking System
"""

from smart_product_search import (
    ProductSearchAgent, create_sample_products, 
    compare_algorithms, display_results
)
from product_visualization import (
    visualize_product_graph, plot_algorithm_comparison,
    create_product_ranking_chart
)


def main():
    """Main demonstration with full visualization"""
    
    print("\n" + "🛒" * 40)
    print("SMART PRODUCT SEARCH AND RANKING SYSTEM")
    print("Complete Demo with Visualizations")
    print("🛒" * 40)
    
    # Create product catalog
    products, similarity_graph = create_sample_products()
    
    # Initialize agent
    agent = ProductSearchAgent(products, similarity_graph)
    
    # Set user preferences
    print("\n📋 USER PREFERENCES (Goal State):")
    print("-" * 40)
    ideal_price = 500
    ideal_rating = 4.5
    ideal_brand = 8.0
    ideal_features = 8.5
    
    print(f"💰 Ideal Price: ${ideal_price}")
    print(f"⭐ Ideal Rating: {ideal_rating}/5.0")
    print(f"🏷️  Ideal Brand Score: {ideal_brand}/10")
    print(f"✨ Ideal Features Score: {ideal_features}/10")
    print("-" * 40)
    
    agent.set_user_preferences(ideal_price, ideal_rating, ideal_brand, ideal_features)
    
    # Starting point
    start_product = 'P2'
    print(f"\n🔍 Starting search from: {products[start_product]}")
    
    # Run BFS search
    print("\n⏳ Running BFS (Breadth-First Search)...")
    bfs_result = agent.bfs_search(start_product, max_results=5)
    display_results(bfs_result, "BFS SEARCH RESULTS", products)
    
    # Run A* search
    print("\n⏳ Running A* Search...")
    astar_result = agent.astar_search(start_product, max_results=5)
    display_results(astar_result, "A* SEARCH RESULTS", products)
    
    # Compare algorithms
    compare_algorithms(bfs_result, astar_result)
    
    # Generate visualizations
    print("\n📊 Generating visualizations...")
    
    # Extract paths for visualization
    bfs_path = bfs_result['results'][0]['path'] if bfs_result['results'] else None
    astar_path = astar_result['results'][0]['path'] if astar_result['results'] else None
    
    # 1. Product Graph with Search Paths
    print("   1. Creating product similarity graph with search paths...")
    visualize_product_graph(
        products, similarity_graph, 
        agent.user_preferences, agent,
        bfs_path=bfs_path,
        astar_path=astar_path,
        save_file='product_graph_visualization.png'
    )
    
    # 2. Algorithm Performance Comparison
    print("   2. Creating algorithm performance comparison...")
    plot_algorithm_comparison(
        bfs_result, astar_result,
        save_file='algorithm_comparison.png'
    )
    
    # 3. BFS Product Rankings
    print("   3. Creating BFS product rankings...")
    create_product_ranking_chart(
        bfs_result, 'BFS',
        save_file='bfs_rankings.png'
    )
    
    # 4. A* Product Rankings
    print("   4. Creating A* product rankings...")
    create_product_ranking_chart(
        astar_result, 'A*',
        save_file='astar_rankings.png'
    )
    
    print("\n✅ All visualizations created successfully!")
    print("\n📁 Generated files:")
    print("   - product_graph_visualization.png")
    print("   - algorithm_comparison.png")
    print("   - bfs_rankings.png")
    print("   - astar_rankings.png")
    
    # Summary
    print("\n" + "="*80)
    print("PROJECT SUMMARY:")
    print("="*80)
    print("✓ Problem: Intelligent product search and ranking in e-commerce")
    print("✓ Agent Type: Goal-Based (Model-Based) Agent")
    print("✓ Algorithms: BFS (uninformed) vs A* (informed with heuristic)")
    print("✓ Heuristic: Euclidean distance in multi-attribute space")
    print("✓ Result: A* outperforms BFS in speed and efficiency")
    print("✓ Application: Real-world e-commerce recommendation systems")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
