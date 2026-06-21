"""
Smart Product Search and Ranking System
A Goal-Based Agent using BFS and A* search algorithms to find optimal products
"""

import heapq
import time
import math
from collections import deque
from typing import Dict, List, Tuple, Optional


class Product:
    """Represents a product with multiple attributes"""
    
    def __init__(self, product_id: str, name: str, price: float, rating: float, 
                 brand_score: float, features_score: float):
        self.id = product_id
        self.name = name
        self.price = price
        self.rating = rating  # 0-5 scale
        self.brand_score = brand_score  # 0-10 scale (brand reputation)
        self.features_score = features_score  # 0-10 scale (feature completeness)
    
    def __repr__(self):
        return f"{self.name} (${self.price}, {self.rating})"
    
    def to_vector(self):
        """Convert product attributes to normalized vector for similarity calculation"""
        return {
            'price': self.price,
            'rating': self.rating * 2,  # Scale to 0-10
            'brand': self.brand_score,
            'features': self.features_score
        }


class ProductSearchAgent:
    """Goal-Based Agent for intelligent product search and ranking"""
    
    def __init__(self, products: Dict[str, Product], similarity_graph: Dict[str, List[Tuple[str, float]]]):
        self.products = products
        self.similarity_graph = similarity_graph  # Adjacency list: {product_id: [(neighbor_id, similarity), ...]}
        self.user_preferences = None
        
    def set_user_preferences(self, ideal_price: float, ideal_rating: float, 
                            ideal_brand: float, ideal_features: float):
        """Set the goal state - user's ideal product attributes"""
        self.user_preferences = {
            'price': ideal_price,
            'rating': ideal_rating * 2,  # Scale to 0-10
            'brand': ideal_brand,
            'features': ideal_features
        }
    
    def calculate_similarity(self, product: Product) -> float:
        """
        Calculate Euclidean distance between product and user preferences
        Lower distance = higher similarity
        """
        if not self.user_preferences:
            return float('inf')
        
        product_vec = product.to_vector()
        
        # Euclidean distance with weighted attributes
        distance = math.sqrt(
            ((product_vec['price'] - self.user_preferences['price']) / 1000) ** 2 +  # Normalize price
            ((product_vec['rating'] - self.user_preferences['rating']) * 2) ** 2 +
            ((product_vec['brand'] - self.user_preferences['brand']) * 1.5) ** 2 +
            ((product_vec['features'] - self.user_preferences['features']) * 1.5) ** 2
        )
        
        return distance
    
    def is_goal_state(self, product: Product, threshold: float = 5.0) -> bool:
        """Check if product is close enough to user preferences"""
        similarity = self.calculate_similarity(product)
        return similarity <= threshold
    
    def bfs_search(self, start_product_id: str, max_results: int = 5) -> Dict:
        """
        Breadth-First Search - Uninformed search
        Explores all products level by level
        """
        if start_product_id not in self.products:
            return {'error': 'Start product not found'}
        
        start_time = time.time()
        queue = deque([(start_product_id, [start_product_id], 0)])
        visited = {start_product_id}
        nodes_expanded = 0
        goal_products = []
        
        while queue and len(goal_products) < max_results:
            current_id, path, cost = queue.popleft()
            current_product = self.products[current_id]
            nodes_expanded += 1
            
            # Check if current product meets goal
            if self.is_goal_state(current_product):
                similarity = self.calculate_similarity(current_product)
                goal_products.append({
                    'product': current_product,
                    'path': path,
                    'cost': cost,
                    'similarity_score': similarity
                })
            
            # Explore neighbors (similar products)
            if current_id in self.similarity_graph:
                for neighbor_id, edge_cost in self.similarity_graph[current_id]:
                    if neighbor_id not in visited:
                        visited.add(neighbor_id)
                        new_path = path + [neighbor_id]
                        new_cost = cost + edge_cost
                        queue.append((neighbor_id, new_path, new_cost))
        
        execution_time = (time.time() - start_time) * 1000  # ms
        
        # Sort by similarity score (lower is better)
        goal_products.sort(key=lambda x: x['similarity_score'])
        
        return {
            'algorithm': 'BFS',
            'results': goal_products[:max_results],
            'nodes_expanded': nodes_expanded,
            'execution_time': execution_time,
            'visited_count': len(visited)
        }
    
    def astar_search(self, start_product_id: str, max_results: int = 5) -> Dict:
        """
        A* Search - Informed search using heuristic
        Uses product similarity as heuristic to guide search
        """
        if start_product_id not in self.products:
            return {'error': 'Start product not found'}
        
        start_time = time.time()
        
        # Priority queue: (f_cost, g_cost, product_id, path)
        start_product = self.products[start_product_id]
        h_cost = self.calculate_similarity(start_product)
        heap = [(h_cost, 0, start_product_id, [start_product_id])]
        
        visited = set()
        nodes_expanded = 0
        goal_products = []
        
        while heap and len(goal_products) < max_results:
            f_cost, g_cost, current_id, path = heapq.heappop(heap)
            
            if current_id in visited:
                continue
            
            visited.add(current_id)
            current_product = self.products[current_id]
            nodes_expanded += 1
            
            # Check if current product meets goal
            if self.is_goal_state(current_product):
                similarity = self.calculate_similarity(current_product)
                goal_products.append({
                    'product': current_product,
                    'path': path,
                    'cost': g_cost,
                    'similarity_score': similarity
                })
                continue
            
            # Explore neighbors with heuristic guidance
            if current_id in self.similarity_graph:
                for neighbor_id, edge_cost in self.similarity_graph[current_id]:
                    if neighbor_id not in visited:
                        neighbor_product = self.products[neighbor_id]
                        new_g_cost = g_cost + edge_cost
                        h_cost = self.calculate_similarity(neighbor_product)
                        new_f_cost = new_g_cost + h_cost
                        new_path = path + [neighbor_id]
                        heapq.heappush(heap, (new_f_cost, new_g_cost, neighbor_id, new_path))
        
        execution_time = (time.time() - start_time) * 1000  # ms
        
        # Sort by similarity score (lower is better)
        goal_products.sort(key=lambda x: x['similarity_score'])
        
        return {
            'algorithm': 'A*',
            'results': goal_products[:max_results],
            'nodes_expanded': nodes_expanded,
            'execution_time': execution_time,
            'visited_count': len(visited)
        }


def create_sample_products() -> Tuple[Dict[str, Product], Dict[str, List[Tuple[str, float]]]]:
    """Create sample product catalog and similarity graph"""
    
    products = {
        'P1': Product('P1', 'Budget Smartphone', 199, 3.5, 6.0, 6.5),
        'P2': Product('P2', 'Mid-Range Phone A', 399, 4.2, 7.5, 8.0),
        'P3': Product('P3', 'Mid-Range Phone B', 449, 4.5, 7.8, 8.2),
        'P4': Product('P4', 'Premium Phone X', 799, 4.8, 9.0, 9.5),
        'P5': Product('P5', 'Flagship Phone Pro', 1199, 4.9, 9.5, 9.8),
        'P6': Product('P6', 'Budget Tablet', 249, 3.8, 6.5, 7.0),
        'P7': Product('P7', 'Mid-Range Tablet', 499, 4.3, 7.7, 8.3),
        'P8': Product('P8', 'Premium Tablet', 899, 4.7, 8.8, 9.2),
        'P9': Product('P9', 'Budget Laptop', 599, 4.0, 7.0, 7.5),
        'P10': Product('P10', 'Gaming Laptop', 1499, 4.6, 8.5, 9.0),
        'P11': Product('P11', 'Ultrabook Pro', 1799, 4.8, 9.2, 9.6),
        'P12': Product('P12', 'Basic Smartwatch', 149, 3.6, 6.2, 6.8),
        'P13': Product('P13', 'Fitness Tracker', 199, 4.1, 7.3, 7.8),
        'P14': Product('P14', 'Premium Smartwatch', 399, 4.5, 8.3, 8.7),
        'P15': Product('P15', 'Wireless Earbuds A', 79, 3.9, 6.8, 7.2),
        'P16': Product('P16', 'Wireless Earbuds Pro', 249, 4.6, 8.6, 8.9),
        'P17': Product('P17', 'Over-Ear Headphones', 299, 4.7, 8.8, 9.0),
        'P18': Product('P18', 'Gaming Headset', 149, 4.2, 7.5, 8.1),
        'P19': Product('P19', 'Bluetooth Speaker', 99, 4.0, 7.1, 7.6),
        'P20': Product('P20', 'Smart Home Hub', 129, 4.3, 7.9, 8.2),
    }
    
    # Similarity graph - products connected by similarity
    # Edge weight represents dissimilarity (lower = more similar)
    similarity_graph = {
        'P1': [('P2', 1.5), ('P6', 2.0), ('P12', 2.5)],
        'P2': [('P1', 1.5), ('P3', 1.0), ('P7', 2.0), ('P13', 2.5)],
        'P3': [('P2', 1.0), ('P4', 1.5), ('P7', 1.8)],
        'P4': [('P3', 1.5), ('P5', 1.2), ('P8', 2.0), ('P14', 2.5)],
        'P5': [('P4', 1.2), ('P11', 2.0), ('P16', 2.5)],
        'P6': [('P1', 2.0), ('P7', 1.5), ('P9', 2.5)],
        'P7': [('P2', 2.0), ('P3', 1.8), ('P6', 1.5), ('P8', 1.3)],
        'P8': [('P4', 2.0), ('P7', 1.3), ('P10', 2.5)],
        'P9': [('P6', 2.5), ('P10', 1.5), ('P11', 2.0)],
        'P10': [('P8', 2.5), ('P9', 1.5), ('P11', 1.2)],
        'P11': [('P5', 2.0), ('P10', 1.2)],
        'P12': [('P1', 2.5), ('P13', 1.5), ('P15', 2.0)],
        'P13': [('P2', 2.5), ('P12', 1.5), ('P14', 1.3)],
        'P14': [('P4', 2.5), ('P13', 1.3), ('P16', 1.8)],
        'P15': [('P12', 2.0), ('P16', 1.2), ('P18', 1.5)],
        'P16': [('P5', 2.5), ('P14', 1.8), ('P15', 1.2), ('P17', 1.0)],
        'P17': [('P16', 1.0), ('P18', 1.5)],
        'P18': [('P15', 1.5), ('P17', 1.5), ('P19', 1.8)],
        'P19': [('P18', 1.8), ('P20', 1.5)],
        'P20': [('P19', 1.5)],
    }
    
    return products, similarity_graph


def compare_algorithms(bfs_result: Dict, astar_result: Dict):
    """Compare performance of BFS and A* algorithms"""
    print("ALGORITHM COMPARISON - BFS vs A*")
    
    comparison = {
        'Metric': ['Execution Time (ms)', 'Nodes Expanded', 'Products Visited', 'Results Found'],
        'BFS': [
            f"{bfs_result['execution_time']:.4f}",
            bfs_result['nodes_expanded'],
            bfs_result['visited_count'],
            len(bfs_result['results'])
        ],
        'A*': [
            f"{astar_result['execution_time']:.4f}",
            astar_result['nodes_expanded'],
            astar_result['visited_count'],
            len(astar_result['results'])
        ]
    }
    
    # Print comparison table
    print(f"\n{'Metric':<25} {'BFS':<20} {'A*':<20} {'Winner':<15}")
    
    for i, metric in enumerate(comparison['Metric']):
        bfs_val = comparison['BFS'][i]
        astar_val = comparison['A*'][i]
        
        # Determine winner (lower is better for time and nodes)
        if metric in ['Execution Time (ms)', 'Nodes Expanded', 'Products Visited']:
            bfs_num = float(bfs_val) if isinstance(bfs_val, str) else bfs_val
            astar_num = float(astar_val) if isinstance(astar_val, str) else astar_val
            winner = 'A*' if astar_num < bfs_num else 'BFS' if bfs_num < astar_num else 'Tie'
        else:
            winner = '-'
        
        print(f"{metric:<25} {str(bfs_val):<20} {str(astar_val):<20} {winner:<15}")
    
    print("PERFORMANCE ANALYSIS:")

    
    speedup = bfs_result['execution_time'] / astar_result['execution_time'] if astar_result['execution_time'] > 0 else float('inf')
    efficiency = (1 - astar_result['nodes_expanded'] / bfs_result['nodes_expanded']) * 100 if bfs_result['nodes_expanded'] > 0 else 0
    
    print(f"A* is {speedup:.2f}x faster than BFS")
    print(f"A* expanded {efficiency:.1f}% fewer nodes")
    print(f"A* is more efficient due to heuristic-guided search")
    print(f"BFS explores all possibilities; A* prioritizes promising products")



def display_results(result: Dict, title: str, products_dict=None):
    """Display search results in a formatted way"""
  
    print(f"{title}")
    print(f"Algorithm: {result['algorithm']}")
    print(f"Nodes Expanded: {result['nodes_expanded']}")
    print(f"Execution Time: {result['execution_time']:.4f} ms")
    print(f"Products Found: {len(result['results'])}")
    
    if result['results']:
        print("TOP RECOMMENDED PRODUCTS:")
        print(f"{'Rank':<6} {'Product':<30} {'Price':<10} {'Rating':<8} {'Brand':<8} {'Features':<10} {'Score':<10}")
        
        for i, item in enumerate(result['results'], 1):
            product = item['product']
            score = item['similarity_score']
            
            print(f"{i:<6} {product.name:<30} ${product.price:<9.2f} "
                  f"{product.rating:<7.1f} {product.brand_score:<8.1f} "
                  f"{product.features_score:<10.1f} {score:<10.2f}")
            
            if len(item['path']) > 1 and products_dict:
                path_names = []
                for p in item['path'][:4]:
                    if p in products_dict:
                        path_names.append(products_dict[p].name[:15])
                if path_names:
                    path_str = ' → '.join(path_names)
                    if len(item['path']) > 4:
                        path_str += '...'
                    print(f"       Path: {path_str}")
            print()
    else:
        print("No products found matching your preferences.")
    
    


def main():
    """Main demonstration of Smart Product Search System"""
    
    
    print("SMART PRODUCT SEARCH AND RANKING SYSTEM")
    print("Goal-Based Agent with BFS and A* Search")
    
    
    # Create product catalog
    global products
    products, similarity_graph = create_sample_products()
    
    # Initialize agent
    agent = ProductSearchAgent(products, similarity_graph)
    
    # Set user preferences (Goal State)
    print("\n USER PREFERENCES (Goal State):")
    ideal_price = 500
    ideal_rating = 4.5
    ideal_brand = 8.0
    ideal_features = 8.5
    
    print(f" Ideal Price: ${ideal_price}")
    print(f" Ideal Rating: {ideal_rating}/5.0")
    print(f"  Ideal Brand Score: {ideal_brand}/10")
    print(f" Ideal Features Score: {ideal_features}/10")
    
    agent.set_user_preferences(ideal_price, ideal_rating, ideal_brand, ideal_features)
    
    # Starting point - a random product the user is browsing
    start_product = 'P2'  # Mid-Range Phone A
    print(f"\n Starting search from: {products[start_product]}")
    
    # Run BFS search
    print("\n Running BFS (Breadth-First Search)")
    bfs_result = agent.bfs_search(start_product, max_results=5)
    display_results(bfs_result, "BFS SEARCH RESULTS - Uninformed Search", products)
    
    # Run A* search
    print("\n Running A* Search (Heuristic-Guided)...")
    astar_result = agent.astar_search(start_product, max_results=5)
    display_results(astar_result, "A* SEARCH RESULTS - Informed Search", products)
    
    # Compare algorithms
    compare_algorithms(bfs_result, astar_result)
    
    # Summary and insights
    print("KEY INSIGHTS:")
    print("Goal-Based Agent: Maintains model of products and user preferences")
    print("BFS: Explores all products systematically (uninformed search)")
    print("A*: Uses similarity heuristic to find best matches faster (informed search)")
    print("A* is optimal when heuristic is admissible (never overestimates)")
    print("Real-world application: E-commerce product recommendation systems")


if __name__ == "__main__":
    main()
