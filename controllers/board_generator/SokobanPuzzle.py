import numpy as np
from copy import deepcopy
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm


class Actions():
    def __init__(self):
        self.up    = np.array([-1, 0])
        self.down  = np.array([1, 0])
        self.left  = np.array([0, -1])
        self.right = np.array([0, 1])
        
    def to_list(self):
        return [self.up, self.down, self.left, self.right]
    
    def action_to_string(self, action):
        """
        Convert a given action (vector) to a string representation.
        """
        if np.array_equal(action, np.array([-1, 0])):
            return 'up'
        elif np.array_equal(action, np.array([1, 0])):
            return 'down'
        elif np.array_equal(action, np.array([0, -1])):
            return 'left'
        elif np.array_equal(action, np.array([0, 1])):
            return 'right'
        else:
            raise ValueError("Invalid action: the action doesn't match any defined direction.")


class SokobanPuzzle():
    
    board_path = "D:\\USTHB\\M1\\S1\\RP\\Projet1\\maps\\map3.txt"
    
    
    def __init__(self, board=None, robot_position=None, id_board=None):
        
        self.board = deepcopy(board) if board is not None else self.read_board(path=self.board_path) 
        
        self.robot_position = deepcopy(robot_position) if robot_position is not None else self.find_robot_position()
        
        self.actions = Actions().to_list()
        
        # Initialize the 2-channel id_board
        if id_board is None:
            self.id_board = np.zeros((self.board.shape[0], self.board.shape[1], 3), dtype=int)
            self.assign_ids()
            self.mark_outside_spaces()
            self.assign_corner_deadlock()
            self.assign_line_deadlock()
        else:
            self.id_board = deepcopy(id_board)
    
    def is_deadlock(self):
        """ -3: corner_deadlock, -4: line_deadlock"""
        for i in range(1, self.board.shape[0] - 1):
            for j in range(1, self.board.shape[1] - 1):        
                if self.board[i,j] == 'B' and (self.id_board[i,j,1] == -3 or self.id_board[i,j,2] == -4):
                    return True 
        return False
    
    def assign_corner_deadlock(self):
        for i in range(1, self.board.shape[0] - 1):
            for j in range(1, self.board.shape[1] - 1):
                if (self.board[i, j] == ' ' or self.board[i, j] == 'R') and self.id_board[i, j, 1] != -2:  # Inside space
                    # Check if (i, j) is in a corner deadlock
                    if ((self.board[i-1, j] == 'O' and self.board[i, j+1] == 'O') or
                        (self.board[i, j+1] == 'O' and self.board[i+1, j] == 'O') or
                        (self.board[i+1, j] == 'O' and self.board[i, j-1] == 'O') or
                        (self.board[i, j-1] == 'O' and self.board[i-1, j] == 'O')):
                        self.id_board[i, j, 1] = -3  # Mark as deadlock position
                        
    def assign_line_deadlock(self):
        direction = Actions()
        for i in range(1, self.board.shape[0] - 1):
            for j in range(1, self.board.shape[1] - 1):
                if self.id_board[i, j, 1] == -3:
                    self.find_mark_line_deadlock(i, j, direction.up)
                    self.find_mark_line_deadlock(i, j, direction.down)
                    self.find_mark_line_deadlock(i, j, direction.left)
                    self.find_mark_line_deadlock(i, j, direction.right)
                
                
    def get_bounds(self, position1, position2):
        """Calculate the minimum and maximum row and column indices from two positions."""
        # Determine the minimum and maximum rows and columns based on the input positions
        row_min = min(position1[0], position2[0])
        row_max = max(position1[0], position2[0])
        col_min = min(position1[1], position2[1])
        col_max = max(position1[1], position2[1])
        return row_min, row_max, col_min, col_max

    def find_mark_line_deadlock(self, i, j, direction):
        """Check for deadlock conditions in the board based on box and wall positions."""
        position = np.array([i, j])  # Initialize the current position
        # Move in the specified direction until a wall or box is encountered
        while self.board[tuple(position)] not in ['O', 'S', '.', '*']:
            position += direction
        
        last_position = position - direction  # Determine the last valid position
        
        if self.id_board[tuple((*tuple(last_position), 1))] == -3:  # Check if the last position indicates a deadlock
            position = np.array([i, j])
            # Define corner positions to check for walls
            corner1_position = position + (np.array([1, 0]) if direction[0] == 0 else np.array([0, 1]))
            corner2_position = last_position + (np.array([1, 0]) if direction[0] == 0 else np.array([0, 1]))
            wall1 = self.get_possible_wall(corner1_position, corner2_position)
            
            corner1_position = position + (np.array([-1, 0]) if direction[0] == 0 else np.array([0, -1]))
            corner2_position = last_position + (np.array([-1, 0]) if direction[0] == 0 else np.array([0, -1]))
            wall2 = self.get_possible_wall(corner1_position, corner2_position)
            # Use get_bounds to get start and end indices for the wall assignment
            start_row, end_row, start_col, end_col = self.get_bounds(position, last_position)
            
            # Assign a value in the id_board if either wall condition is true
            if wall1 or wall2:
                self.id_board[start_row:end_row + 1, start_col:end_col + 1, 2] = -4
                
                
    def get_possible_wall(self, corner1_position, corner2_position):
        """Check for walls in the specified range defined by two corner positions."""
        # Use get_bounds to determine the range for checking walls
        row_min, row_max, col_min, col_max = self.get_bounds(corner1_position, corner2_position)
        # Check if all positions in the specified range contain walls
        wall_condition = np.all(self.board[row_min:row_max + 1, col_min:col_max + 1].ravel() == 'O')
        return wall_condition
    
    

    def mark_outside_spaces(self):
        """
        Marks all outside spaces (empty spaces on the outer boundary and connected to it)
        with `-2` in `id_board`, distinguishing them from inner spaces.
        """
        rows, cols = self.board.shape
        visited = np.zeros((rows, cols), dtype=bool)  # To track visited cells
        
        def flood_fill(x, y):
            """Recursive flood fill algorithm to mark outside spaces."""
            if (x < 0 or x >= rows or y < 0 or y >= cols):  # Out of bounds
                return
            if visited[x, y] or self.board[x, y] != ' ':  # Already visited or not an empty space
                return
            visited[x, y] = True
            self.id_board[x, y, 1] = -2  # Mark as outside space in id_board
            # Recurse for all four adjacent cells
            flood_fill(x - 1, y)
            flood_fill(x + 1, y)
            flood_fill(x, y - 1)
            flood_fill(x, y + 1)
        
        # Start flood fill from all border cells
        for i in range(rows):
            if self.board[i, 0] == ' ':
                flood_fill(i, 0)
            if self.board[i, cols - 1] == ' ':
                flood_fill(i, cols - 1)
        for j in range(cols):
            if self.board[0, j] == ' ':
                flood_fill(0, j)
            if self.board[rows - 1, j] == ' ':
                flood_fill(rows - 1, j)
        
        print("Outer spaces marked with -2 in id_board")
        
    def c(self):
        return 1 # action cost
        
    def h(self):
        
        return 2*self.nb_left_blocks() + (2/3)*self.calculate_min_manhattan_sum_B_S() + (1/3)*self.calculate_player_box_distances()
        

    def nb_left_blocks(self): 
        count = 0
        for row_index, row in enumerate(self.board):
            for col_index, cell in enumerate(row):
                if cell == 'B':  # Check if the current cell is the robot     
                    count += 1
        return count
    
    
    def manhattan_distance(self, pos1, pos2):
        """Calculate the Manhattan distance between two points."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


    def calculate_min_manhattan_sum_B_S(self):
        """Calculate the sum of minimum Manhattan distances between boxes and targets."""
        # Find positions of Boxes ('B') and Targets ('S'), including Box on Target ('*')
        boxes = []
        targets = []

        for i in range(self.board.shape[0]):  # Loop through rows
            for j in range(self.board.shape[1]):  # Loop through columns
                if self.board[i, j] == 'B':  # Box 
                    boxes.append((i, j))
                if self.board[i, j] == 'S' or self.board[i, j] == '.':  # Target or Player on Target
                    targets.append((i, j))

        # Calculate the sum of minimum Manhattan distances
        total_distance = 0
        for box in boxes:
            # Find the minimum Manhattan distance from this box to any target
            min_distance = min(self.manhattan_distance(box, target) for target in targets)
            total_distance += min_distance

        return total_distance
    

    def calculate_player_box_distances(self):
        """Calculate the sum of Manhattan distances between the player and all the boxes."""
        if self.robot_position is None:
            raise ValueError("Player not found on the board.")  # Safety check if player is missing

        boxes = []

        # Find the positions of the boxes
        for i in range(self.board.shape[0]):  # Loop through rows
            for j in range(self.board.shape[1]):  # Loop through columns
                if self.board[i, j] == 'B' or self.board[i, j] == '*':  # Box
                    boxes.append((i, j))

        # Calculate the sum of Manhattan distances between the player and all boxes
        total_distance = min(self.manhattan_distance(self.robot_position, box) for box in boxes)

        return total_distance
        

    def is_goal(self):
        """
        Check if the current board state is a goal state.
        The goal is reached when no boxes ('B') remain on the board.
        """
        # Loop through each row and column of the board to check for any 'B' (Box)
        for row in self.board:
            if 'B' in row:  # If any box is found, it's not a goal state
                return False
        return True
    
        
    def successor_function(self):
        """
        Generates a list of successor states by applying each action
        and checking if a valid new state can be generated.
        """
        successors = []
        # Iterate over possible actions and generate new states
        for action in self.actions:
            new_state = self.step_in_direction(direction=action)
            # If a valid new state is found, add it to the list
            if new_state is not None:
                successors.append((action, new_state))
        return successors
    
        
    def read_board(self, path):
        """Read the Sokoban map from a text file and convert it to a 2D NumPy array."""
        with open(path, 'r') as file:
            # Read lines from the file and strip newline characters
            lines = [line.rstrip('\n') for line in file.readlines()]
        # Convert each line into a list of characters
        board_list = [list(line) for line in lines]
        # Create a 2D NumPy array from the list of lists
        board_array = np.array(board_list, dtype=str)
        return board_array
    

    def find_robot_position(self):
        """Find the position of the robot ('R') in the board."""
        # Iterate over the board to find the robot's position
        for row_index, row in enumerate(self.board):
            for col_index, cell in enumerate(row):
                if cell == 'R' or cell == '.':  # Check if the current cell is the robot
                    return np.array([row_index, col_index], dtype=int)  # Return the row and column index
        return None  # Return None if the robot is not found
    
    
    def move_obj(self, new_state, pos1, pos2):
        id_ = new_state.id_board[tuple((*tuple(pos1),0))] 
        new_state.id_board[tuple((*tuple(pos2),0))] = id_ 
        new_state.id_board[tuple((*tuple(pos1),0))] = 0       
        
        
    def step_in_direction(self, direction):
        """
        Move the robot in the specified direction based on the current state of the board.
        
        Robot interactions with different grid elements:
        - '*' (Box on Target) or 'O' (Wall) --> No movement
        - 'S' (Target) --> Move the robot to the target
        - ' ' (Empty space) --> Move the robot to the empty space
        - 'B' (Box) --> Check the next position and possibly push the box
        - Handles case where the robot starts on a target square.
        """
        new_state = SokobanPuzzle(self.board, self.robot_position, self.id_board)
        # Track whether the robot is currently on a target square
        robot_on_target = new_state.board[tuple(new_state.robot_position)] == '.'
        next1_grid_position = new_state.robot_position + direction
        grid_content = new_state.board[tuple(next1_grid_position)]
        # Robot interactions with '*' (Box on Target) or 'O' (Wall)
        if grid_content in ['O']:
            return None
        # Robot moves to a target ('S')
        elif grid_content == 'S':
            # If the robot was on a target, leave a target behind
            new_state.board[tuple(new_state.robot_position)] = 'S' if robot_on_target else ' '  
            new_state.board[tuple(next1_grid_position)] = '.'  # Mark robot on target
            self.move_obj(new_state, new_state.robot_position, next1_grid_position)
            new_state.robot_position += direction              # Update robot position
        # Robot moves to an empty space (' ')
        elif grid_content == ' ':
            # If the robot was on a target, leave a target behind
            new_state.board[tuple(new_state.robot_position)] = 'S' if robot_on_target else ' '  
            new_state.board[tuple(next1_grid_position)] = 'R'  # Place robot in the new position
            self.move_obj(new_state, new_state.robot_position, next1_grid_position)
            new_state.robot_position += direction              # Update robot position
        # Robot interacts with a box ('B')
        elif grid_content == 'B':
            next2_grid_position = next1_grid_position + direction
            next_grid_content = new_state.board[tuple(next2_grid_position)]
            # Box encounters a wall ('O'), another box ('B'), or a box on target ('*') --> No movement
            if next_grid_content in ['O', 'B', '*']:
                return None
            # Box is pushed into an empty space (' ')
            elif next_grid_content == ' ':
                # If the robot was on a target, leave a target behind
                new_state.board[tuple(new_state.robot_position)] = 'S' if robot_on_target else ' '  
                new_state.board[tuple(next1_grid_position)] = 'R'  # Move robot to box's previous position
                new_state.board[tuple(next2_grid_position)] = 'B'  # Move the box to the next position
                self.move_obj(new_state, next1_grid_position, next2_grid_position)
                self.move_obj(new_state, new_state.robot_position, next1_grid_position)
                new_state.robot_position += direction              # Update robot position
            # Box is pushed onto a target ('S')
            elif next_grid_content == 'S':
                # If the robot was on a target, leave a target behind
                new_state.board[tuple(new_state.robot_position)] = 'S' if robot_on_target else ' '  
                new_state.board[tuple(next1_grid_position)] = 'R'  # Move robot to box's previous position
                new_state.board[tuple(next2_grid_position)] = '*'  # Place the box on the target
                self.move_obj(new_state, next1_grid_position, next2_grid_position)
                self.move_obj(new_state, new_state.robot_position, next1_grid_position)
                new_state.robot_position += direction              # Update robot position
            else:
                raise ValueError(f"Error: Invalid grid content '{next_grid_content}' in step_in_direction when moving the box.")
        # Robot interacts with a box ('*')
        elif grid_content == '*':
            next2_grid_position = next1_grid_position + direction
            next_grid_content = new_state.board[tuple(next2_grid_position)]
            # Box encounters a wall ('O'), another box ('B'), or a box on target ('*') --> No movement
            if next_grid_content in ['O', 'B', '*']:
                return None
            # Box is pushed into an empty space (' ')
            elif next_grid_content == ' ':
                # If the robot was on a target, leave a target behind
                new_state.board[tuple(new_state.robot_position)] = 'S' if robot_on_target else ' '  
                new_state.board[tuple(next1_grid_position)] = '.'  # Move robot to box's previous position
                new_state.board[tuple(next2_grid_position)] = 'B'  # Move the box to the next position
                self.move_obj(new_state, next1_grid_position, next2_grid_position)
                self.move_obj(new_state, new_state.robot_position, next1_grid_position)
                new_state.robot_position += direction              # Update robot position
            # Box is pushed onto a target ('S')
            elif next_grid_content == 'S':
                # If the robot was on a target, leave a target behind
                new_state.board[tuple(new_state.robot_position)] = 'S' if robot_on_target else ' '  
                new_state.board[tuple(next1_grid_position)] = '.'  # Move robot to box's previous position
                new_state.board[tuple(next2_grid_position)] = '*'  # Place the box on the target
                self.move_obj(new_state, next1_grid_position, next2_grid_position)
                self.move_obj(new_state, new_state.robot_position, next1_grid_position)
                new_state.robot_position += direction              # Update robot position
            else:
                raise ValueError(f"Error: Invalid grid content '{next_grid_content}' in step_in_direction when moving the box.")
        else:
            raise ValueError(f"Error: Invalid grid content '{grid_content}' in step_in_direction when moving the robot.")
    
        return new_state
    

    def assign_ids(self):
        """Assign unique IDs to each box, player, and target in the id_board."""
        object_id = 1
        for i in range(self.board.shape[0]):
            for j in range(self.board.shape[1]):
                if self.board[i, j] == 'B':  # Box
                    self.id_board[i, j, 0] = object_id  # Channel 0: Non-target objects
                    object_id += 1
                elif self.board[i, j] == 'R':  # Player
                    self.id_board[i, j, 0] = -1  # Player ID is -1
                elif self.board[i, j] == 'S':  # Target
                    self.id_board[i, j, 1] = object_id  # Channel 1: Target
                    object_id += 1
                elif self.board[i, j] == 'O':  # Wall
                    self.id_board[i, j, 1] = object_id  # Channel 1: 
                    object_id += 1


    def plot_board(self):
        """Plot the Sokoban board using matplotlib with consistent colors for each element."""
        # Define the color map with fixed colors for each type of element
        color_map = {
            'O': 'gray',       # Wall
            ' ': 'white',      # Empty space
            'B': 'brown',      # Box
            'S': 'green',      # Target
            'R': 'blue',       # Player
            '.': 'lightblue',  # Player on Target
            '*': 'purple'      # Box on Target
        }
        
        # Ensure each element in the board has its own color in the color map
        unique_elements = list(color_map.keys())
        
        # Map each board element to a unique index for plotting
        element_to_index = {element: idx for idx, element in enumerate(unique_elements)}
        numerical_board = np.vectorize(element_to_index.get)(self.board)
        
        # Create colormap based on unique colors in color_map
        colors = [color_map[element] for element in unique_elements]
        cmap = ListedColormap(colors)
        
        # Define normalization to map element indices to color map
        norm = BoundaryNorm(range(len(colors) + 1), cmap.N)
        
        # Plot the board
        plt.figure(figsize=(10, 10))
        plt.imshow(numerical_board, cmap=cmap, norm=norm, interpolation='nearest')
        plt.xticks([])  # Hide x-axis ticks
        plt.yticks([])  # Hide y-axis ticks
        plt.title("Sokoban Puzzle Map")
        
        # Create a colorbar with labels for each unique element
        cbar = plt.colorbar(ticks=np.arange(len(colors)), boundaries=np.arange(-0.5, len(colors)))
        cbar.ax.set_yticklabels([f'{key} ({color_map[key]})' for key in unique_elements])
        
        plt.show()



if __name__ == "__main__":

    state = SokobanPuzzle()
    
    id_board = state.id_board
    
    mapp = state.board
    
    pos = state.robot_position
    
    state.plot_board()
    
    s = state.step_in_direction(np.array([0, -1]))
    
    min_manhattan_sum = state.calculate_min_manhattan_sum_B_S()
    print(f"Sum of minimum Manhattan distances: {min_manhattan_sum}")
    
    
    player_box_distance_sum = state.calculate_player_box_distances()
    print(f"Sum of distances between player and boxes: {player_box_distance_sum}")





