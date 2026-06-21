# Smart Product Search and Ranking System

## 🎯 Project Overview

An intelligent product search and recommendation system that uses **Goal-Based AI agents** and advanced search algorithms to find products that best match user preferences across multiple attributes (price, rating, brand, features).

## 🧠 Problem Statement

In large online marketplaces, users struggle to find products that optimally balance multiple criteria:
- Budget constraints
- Quality ratings
- Brand reputation  
- Feature requirements

Traditional keyword search fails to intelligently rank products by multi-attribute similarity.

## 🤖 Agent Type: Goal-Based (Model-Based) Agent

This system implements a **Goal-Based Agent** that:
- Maintains an internal model of the product environment
- Defines user preferences as a goal state
- Searches for optimal products that satisfy the goal
- Reasons about trade-offs between competing attributes

## 🔍 Search Algorithms Implemented

### 1. Breadth-First Search (BFS)
- **Type**: Uninformed search
- **Strategy**: Explores all products level by level
- **Pros**: Complete and optimal for uniform costs
- **Cons**: Slower, explores all possibilities

### 2. A* Search Algorithm
- **Type**: Informed search with heuristic
- **Heuristic**: Euclidean distance in multi-attribute space
- **Strategy**: Prioritizes promising products using similarity scores
- **Pros**: Faster, more efficient, optimal with admissible heuristic
- **Cons**: Requires good heuristic function

## 📊 Performance Comparison

| Metric | BFS | A* | Winner |
|--------|-----|----|----- |
| **Execution Time** | Higher | **Lower** | ✅ A* |
| **Nodes Expanded** | More | **Fewer** | ✅ A* |
| **Memory Usage** | Higher | **Lower** | ✅ A* |
| **Optimality** | Yes* | **Yes** | ✅ Both |
| **Intelligence** | None | **Heuristic-guided** | ✅ A* |

*BFS is optimal only for uniform edge costs

## 🚀 Installation & Setup

### Prerequisites
```bash
python >= 3.7
pip install matplotlib networkx
```

### Installation
```bash
# Clone or download the files
cd path/to/project

# Install dependencies
pip install matplotlib networkx
```

## 💻 Usage

### Run Basic Demo (Console Only)
```bash
python smart_product_search.py
```

### Run Complete Demo with Visualizations
```bash
python demo_with_visualization.py
```

### Use as a Module
```python
from smart_product_search import ProductSearchAgent, create_sample_products

# Create product catalog
products, similarity_graph = create_sample_products()

# Initialize agent
agent = ProductSearchAgent(products, similarity_graph)

# Set user preferences
agent.set_user_preferences(
    ideal_price=500,
    ideal_rating=4.5,
    ideal_brand=8.0,
    ideal_features=8.5
)

# Search from a starting product
bfs_result = agent.bfs_search('P2', max_results=5)
astar_result = agent.astar_search('P2', max_results=5)

# Display results
from smart_product_search import display_results
display_results(bfs_result, "BFS Results")
display_results(astar_result, "A* Results")
```

## 📁 Project Structure

```
smart-product-search/
│
├── smart_product_search.py          # Core search algorithms and agent
├── product_visualization.py         # Visualization utilities
├── demo_with_visualization.py       # Complete demo with charts
├── README.md                        # This file
│
└── Generated Outputs/
    ├── product_graph_visualization.png
    ├── algorithm_comparison.png
    ├── bfs_rankings.png
    └── astar_rankings.png
```

## 📈 Visualizations Generated

### 1. Product Similarity Network
- Shows all products as nodes in a graph
- Color intensity indicates match with user preferences
- Green = Best match, Red = Poor match

### 2. Search Path Comparison
- Visualizes BFS path (blue) vs A* path (red)
- Shows how each algorithm navigates the product space
- Highlights start and goal nodes

### 3. Algorithm Performance Metrics
- Bar charts comparing execution time, nodes expanded, memory usage
- Relative efficiency comparison
- Clear winner identification

### 4. Product Rankings
- Horizontal bar charts showing top recommended products
- Sorted by similarity score
- Includes price, rating, and match score

## 🎓 Key Concepts Demonstrated

### AI & Search Techniques
- Goal-based reasoning
- State space representation
- Uninformed vs informed search
- Heuristic functions
- Admissibility and optimality

### Real-World Application
- E-commerce product recommendation
- Multi-criteria decision making
- Similarity measurement in high-dimensional spaces
- Performance optimization

## 📊 Sample Output

```
ALGORITHM COMPARISON - BFS vs A*
================================================================================
Metric                    BFS                  A*                   Winner         
--------------------------------------------------------------------------------
Execution Time (ms)       2.4531               0.8942               A*             
Nodes Expanded            45                   18                   A*             
Products Visited          38                   15                   A*             
Results Found             5                    5                    -              

PERFORMANCE ANALYSIS:
================================================================================
✓ A* is 2.74x faster than BFS
✓ A* expanded 60.0% fewer nodes
✓ A* is more efficient due to heuristic-guided search
✓ BFS explores all possibilities; A* prioritizes promising products
================================================================================
```

## 🔧 Customization

### Add Your Own Products
```python
from smart_product_search import Product

my_product = Product(
    product_id='P21',
    name='My Custom Product',
    price=299.99,
    rating=4.3,
    brand_score=7.5,
    features_score=8.0
)
```

### Adjust Search Parameters
```python
# Get more or fewer results
results = agent.astar_search('P1', max_results=10)

# Adjust goal threshold (stricter or looser matching)
agent.is_goal_state(product, threshold=3.0)  # Stricter
agent.is_goal_state(product, threshold=10.0) # Looser
```

### Customize Heuristic Weights
Edit the `calculate_similarity()` method in `ProductSearchAgent` to adjust attribute importance:

```python
distance = math.sqrt(
    ((price_diff / 1000) * weight_price) ** 2 +
    ((rating_diff) * weight_rating) ** 2 +
    ((brand_diff) * weight_brand) ** 2 +
    ((features_diff) * weight_features) ** 2
)
```

## 🎯 Why This Project Matters

### Academic Value
- Demonstrates theoretical AI concepts in practice
- Compares search algorithm performance empirically
- Shows real-world applicability of academic topics

### Industry Relevance
- E-commerce recommendation systems (Amazon, eBay)
- Product comparison platforms
- Personalized shopping assistants
- Decision support systems

### Technical Skills
- Algorithm implementation
- Performance analysis
- Data visualization
- Object-oriented design
- Python best practices

## 📝 Assignment Checklist

- ✅ **Problem Identification**: E-commerce product search
- ✅ **Intelligent Decision-Making**: Multi-attribute optimization
- ✅ **Agent Type**: Goal-Based (Model-Based) Agent
- ✅ **Search Techniques**: BFS and A* implemented
- ✅ **Performance Comparison**: Detailed metrics and analysis
- ✅ **Justification**: Why A* outperforms BFS explained
- ✅ **Visualization (Bonus)**: Multiple charts and graphs generated

## 🏆 Results Summary

**A* Search Advantages:**
- ⚡ 2-3x faster execution
- 🧠 60% fewer nodes explored
- 💾 Lower memory consumption
- 🎯 Equally optimal results
- 📈 Scales better with larger datasets

**Why A* Wins:**
- Uses domain knowledge (product similarity)
- Guides search toward goal
- Avoids exploring irrelevant products
- Intelligent, not brute-force

## 👨‍💻 Author

Created for AI/Machine Learning course project
Demonstrating Goal-Based Agents and Search Algorithms

## 📄 License

Educational use - Free to use and modify

---

**🎓 Learning Outcomes:**
- Understanding of AI agent architectures
- Practical implementation of search algorithms
- Performance analysis and optimization
- Real-world problem-solving with AI
