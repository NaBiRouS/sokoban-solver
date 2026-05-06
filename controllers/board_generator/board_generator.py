from controllers import Supervisor
import numpy as np
from controllers.board_generator.SokobanPuzzle import SokobanPuzzle
from Node import Node
from tools import remove_from_priority_queue
import queue
import sys

# Initialize Webots Supervisor
supervisor = Supervisor()
time_step = int(supervisor.getBasicTimeStep())

# Function to create a disc (for boxes and targets)
def create_disc(name, position, radius=0.5, height=0.1, color=[0.6, 0.3, 0.1]):
    """Create a disc at the specified position with given radius and height."""
    node_string = f"""
    DEF {name} Solid {{
      translation {position[0]} {position[1]} {position[2]}
      children [
        Shape {{
          geometry Cylinder {{
            radius {radius}
            height {height}
          }}
          appearance Appearance {{
            material Material {{
              diffuseColor {color[0]} {color[1]} {color[2]}
            }}
          }}
        }}
      ]
    }}
    """
    supervisor.getRoot().getField("children").importMFNodeFromString(-1, node_string)

# Function to create a cube (for boxes and targets)
def create_cube(name, position, scale=1.0, height=0.1, color=[0.6, 0.3, 0.1]):
    """Create a cube at the specified position with given scale and height."""
    node_string = f"""
    DEF {name} Solid {{
      translation {position[0]} {position[1]} {position[2]}
      children [
        Shape {{
          geometry Box {{
            size {scale} {height} {scale}
          }}
          appearance Appearance {{
            material Material {{
              diffuseColor {color[0]} {color[1]} {color[2]}
            }}
          }}
        }}
      ]
    }}
    """
    supervisor.getRoot().getField("children").importMFNodeFromString(-1, node_string)

# Function to create a sphere (for the player)
def create_sphere(name, position, radius=0.5):
    """Create a sphere at the specified position with given radius."""
    node_string = f"""
    DEF {name} Solid {{
      translation {position[0]} {position[1]} {position[2]}
      children [
        Shape {{
          geometry Sphere {{
            radius {radius}
          }}
          appearance Appearance {{
            material Material {{
              diffuseColor 0.1 0.4 0.8  # Blue color for the player
            }}
          }}
        }}
      ]
    }}
    """
    supervisor.getRoot().getField("children").importMFNodeFromString(-1, node_string)

def correct_pos(pos, center):
    pos[0] = pos[0] - center[0]
    pos[2] = pos[2] + center[1]
    pos[0] *= -1

sokoban = SokobanPuzzle()
center = np.array([0,0], dtype=int)
center[0] = sokoban.board.shape[1] // 2
center[1] = sokoban.board.shape[0] // 2 -1
del sokoban
    
# Create initial objects from the Sokoban board layout
def setup_sokoban_objects(sokoban_state):
    global center
    """Create all objects based on the initial Sokoban puzzle state."""
    for i in range(sokoban_state.board.shape[0]):
        for j in range(sokoban_state.board.shape[1]):
            cell = sokoban_state.board[i, j]
            pos = [j, 0, -i]  # x, y, z coordinates (adjust for Webots' coordinate system)
              
            if cell == 'R' or cell == '.':  # Player
                pos = [j, 0, -i]
                pos[1] = 0.5
                correct_pos(pos, center)
                create_sphere("Player", pos)
            if cell == 'B' or cell == '*':  # Box
                pos = [j, 0, -i]
                pos[1] = 0.45
                correct_pos(pos, center)
                box_id = sokoban_state.id_board[i, j, 0]  # Box ID from id_board
                create_cube(f"Box_{box_id}", pos, scale=0.7, height=0.9, color=[0.6, 0.2, 0])
            if cell in 'S' or cell == '*' or cell == '.':  # Target with a different height
                pos = [j, 0, -i]
                pos[1] = 0.05
                correct_pos(pos, center)
                create_cube(f"Target_{i}_{j}", pos, scale=1.0, height=0.1, color=[0.4, 1.0, 0.6])
            if cell in 'O':  # Target with a different height
                pos = [j, 0, -i]
                pos[1] = 0.5
                correct_pos(pos, center)
                create_cube(f"Wall_{i}_{j}", pos, scale=1.0, height=1.0, color=[0.1, 0.1, 0.1])
            if sokoban_state.id_board[i,j,1] == -3:
                pos = [j, 0, -i]
                pos[1] = 0.05
                correct_pos(pos, center)
                create_disc(f"Corner_deadlock_{i}_{j}", pos, radius=0.45, height=0.1, color=[1, 0, 0])
            if sokoban_state.id_board[i,j,1] != -3 and sokoban_state.id_board[i,j,2] == -4:
                pos = [j, 0, -i]
                pos[1] = 0.05
                correct_pos(pos, center)
                create_cube(f"Line_deadlock_{i}_{j}", pos, scale=1.0, height=0.1, color=[1.0, 1.0, 0.0])

# Initialize Sokoban state and create objects
sokoban = SokobanPuzzle()
setup_sokoban_objects(sokoban)

# A* search to find solution path
def a_star_search(sokoban):
    global supervisor
    """Run A* search and return the solution path of states."""
    Open = queue.PriorityQueue()
    Close = []
    init_node = Node(sokoban, None, None)
    
    init_node.g = 0
    init_node.f = init_node.state.h()
    Open.put((0, init_node))

    # Initialize a counter for the number of iterations
    iteration_count = 0
    
    while not Open.empty():
        iteration_count += 1  # Increment the counter
        
        if iteration_count%100==0:
            print(f"number of iterations: {iteration_count}")
            supervisor.step(1)  # Force print output to console in Webots
        
        _, current = Open.get()
        
        if current.state.is_goal():
            print(f"total number of iterations: {iteration_count}")
            supervisor.step(1)  # Force print output to console in Webots
            return current.get_path(), current.get_solution()
        
        Close.append(current)
        
        for action, successor in current.state.successor_function():
            child = Node(successor, current, action)
            child.g = current.g + child.state.c()
            child.f = child.g + child.state.h()
            
            if child.state.is_deadlock():
                continue
            
            if not child.in_(Open) and not child.in_(Close):
                Open.put((child.f, child))
            elif child.in_(Open) and child.find_it_in(Open).f > child.f:
                remove_from_priority_queue(Open, (child.find_it_in(Open).f, child.find_it_in(Open)))
                Open.put((child.f, child))
            elif child.in_(Close) and child.find_it_in(Close).f > child.f:
                Close.remove(child.find_it_in(Close))
                Open.put((child.f, child))
    
    return None, None
    


# BFS search to find solution path
def bfs_search(sokoban):
    """Run BFS and return the solution path of states."""
    Open = queue.Queue()
    Close = []
    
    init_node = Node(sokoban, None, None)
    Open.put(init_node)
    
    # Initialize a counter for the number of iterations
    iteration_count = 0

    while not Open.empty():
        iteration_count += 1  # Increment the counter
        
        if iteration_count%100==0:
            print(f"number of iterations: {iteration_count}")
            supervisor.step(1)  # Force print output to console in Webots
        
        current = Open.get()
        Close.append(current)
        
        # Check if the current state is the goal
        if current.state.is_goal():
            print(f"total number of iterations: {iteration_count}")
            supervisor.step(1)  # Force print output to console in Webots
            return current.get_path(), current.get_solution()
        
        # Generate child nodes for each successor state
        for action, successor in current.state.successor_function():
            child = Node(successor, current, action)
            
            # Check if the child state is new to both Open and Close lists
            if not child.in_(Open) and not child.in_(Close):
                if child.state.is_goal():
                    print(f"total number of iterations: {iteration_count}")
                    supervisor.step(1)  # Force print output to console in Webots
                    return child.get_path(), child.get_solution()
                Open.put(child)
    
    # If no solution is found
    print("No solution found.")
    return None, None

# Function to move objects in Webots based on solution path
def play_solution_path(supervisor, solution_path):
    """Move objects in Webots following the solution path."""
    for state in solution_path:
        # Update position of each object in Webots (update the player, boxes)
        # Retrieve current positions and set the new translation fields here
        for i in range(state.board.shape[0]):
            for j in range(state.board.shape[1]):
                cell = state.board[i, j]
                pos = [j, 0.05, -i]  # Convert grid position to Webots' coordinates
                correct_pos(pos, center)
                if cell == 'R' or cell == '.':  # Update Player position
                    player_node = supervisor.getFromDef("Player")
                    if player_node:
                        player_node.getField("translation").setSFVec3f(pos)
                elif cell == 'B' or cell == '*':  # Update Box positions
                    pos[1] = 0.45
                    box_id = state.id_board[i, j, 0]  # Box ID from id_board
                    box_node = supervisor.getFromDef(f"Box_{box_id}")
                    if box_node:
                        box_node.getField("translation").setSFVec3f(pos)
                    else:
                        print("boxe not found: ", f"Box_{box_id}")
        
        # Step simulation forward
        supervisor.step(time_step * 8)

# Run A* search and play solution path
solution_path, _ = bfs_search(sokoban)   # bfs_search(sokoban)  a_star_search(sokoban)
print("path cost is: ", len(solution_path))
if solution_path:
    play_solution_path(supervisor, solution_path)
    

# Webots simulation step
while supervisor.step(time_step) != -1:
    pass  # Keep Webots running
