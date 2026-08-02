from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
from collections import defaultdict, deque
import json

app = FastAPI()

# Add CORS middleware to allow the Frontend to connect to the Backend without security errors
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

# Changed to POST instead of GET because it's better to send data as POST
@app.post('/pipelines/parse')
def parse_pipeline(pipeline: str = Form(...)):
    try:
        # Parse the incoming JSON string into a dictionary
        data = json.loads(pipeline)
        nodes = data.get('nodes', [])
        edges = data.get('edges', [])
        
        num_nodes = len(nodes)
        num_edges = len(edges)
        
        # ---------------------------------------------------------
        # DAG (Directed Acyclic Graph) verification algorithm
        # using Kahn's Algorithm (Topological Sort)
        # ---------------------------------------------------------
        adj_list = defaultdict(list)
        in_degree = {node['id']: 0 for node in nodes}
        
        # Build the graph and calculate the in-degree for each node
        for edge in edges:
            source = edge.get('source')
            target = edge.get('target')
            
            if source in in_degree and target in in_degree:
                adj_list[source].append(target)
                in_degree[target] += 1
                
        # Start with nodes that have an in-degree of 0 (no incoming edges)
        queue = deque([node_id for node_id, degree in in_degree.items() if degree == 0])
        visited_count = 0
        
        while queue:
            current = queue.popleft()
            visited_count += 1
            
            for neighbor in adj_list[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
                    
        # If all nodes were visited, there is no cycle and it is a valid DAG
        is_dag = visited_count == num_nodes
        
        return {
            'num_nodes': num_nodes,
            'num_edges': num_edges,
            'is_dag': is_dag
        }
        
    except Exception as e:
        return {'error': str(e)}
