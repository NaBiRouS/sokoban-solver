import numpy as np


class Node():
    def __init__(self, state, parent, action):
        self.state = state
        self.parent = parent
        self.action = action
        
        self.g = 0
        self.f = 0

    def get_path(self):
        path = []
        current_node = self
        while current_node != None:
            path.append(current_node.state)
            current_node = current_node.parent
        path.reverse()
        return path

    def get_solution(self):
        solution = []
        current_node = self
        while current_node.parent != None:
            solution.append(current_node.action)
            current_node = current_node.parent
        solution.reverse()
        return solution
        
    def in_2(self, collection):
        # Handle if collection is a priority queue
        if hasattr(collection, 'queue'):  # PriorityQueue in Python uses a 'queue' attribute
            for _, node in collection.queue:
                if np.array_equal(self.state.board, node.state.board):
                    return True
        # Handle if collection is a list
        else:
            for node in collection:
                if np.array_equal(self.state.board, node.state.board):
                    return True
        return False
        
    def in_(self, collection):
        # Handle if collection is a priority queue
        if hasattr(collection, 'queue'):  # PriorityQueue or Queue in Python both use a 'queue' attribute
            for item in collection.queue:
                # PriorityQueue items are tuples; Queue items are direct Node instances
                node = item[1] if isinstance(item, tuple) else item
                if np.array_equal(self.state.board, node.state.board):
                    return True
        # Handle if collection is a list
        else:
            for node in collection:
                if np.array_equal(self.state.board, node.state.board):
                    return True
        return False
    
    def find_it_in2(self, collection):
        # Handle if collection is a priority queue
        if hasattr(collection, 'queue'):  # PriorityQueue in Python uses a 'queue' attribute
            for _, node in collection.queue:
                if np.array_equal(self.state.board, node.state.board):
                    return node
        # Handle if collection is a list
        else:
            for node in collection:
                if np.array_equal(self.state.board, node.state.board):
                    return node
    
    def find_it_in(self, collection):
        # Handle if collection is a priority queue or a queue
        if hasattr(collection, 'queue'):  # Both PriorityQueue and Queue use 'queue' attribute
            for item in collection.queue:
                # PriorityQueue items are tuples; Queue items are direct Node instances
                node = item[1] if isinstance(item, tuple) else item
                if np.array_equal(self.state.board, node.state.board):
                    return node
        # Handle if collection is a list
        else:
            for node in collection:
                if np.array_equal(self.state.board, node.state.board):
                    return node
        return None  # Return None if not found
    

    def __lt__(self, other):
        """Override less than method to compare nodes based on f value."""
        return self.f < other.f

        
        





























