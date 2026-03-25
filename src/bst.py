class BSTNode:
    def __init__(self, key, job):
        # Each node is keyed by salary.
        # I keep a list because multiple jobs can end up with the same salary.
        self.key = key
        self.jobs = [job]
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        # Tree starts empty.
        self.root = None

    def insert(self, key, job):
        # Public insert method. It just updates the root after recursion.
        self.root = self._insert(self.root, key, job)

    def _insert(self, node, key, job):
        # Standard BST insertion.
        if node is None:
            return BSTNode(key, job)

        if key < node.key:
            node.left = self._insert(node.left, key, job)
        elif key > node.key:
            node.right = self._insert(node.right, key, job)
        else:
            # If another job has the same salary, store it in the same node
            # instead of creating a duplicate key in the tree.
            node.jobs.append(job)

        return node

    def range_query(self, low, high):
        # Return all jobs whose salary falls between low and high.
        result = []
        self._range_query(self.root, low, high, result)
        return result

    def _range_query(self, node, low, high, result):
        if node is None:
            return

        # Only explore the left subtree if it might still contain values in range.
        if low < node.key:
            self._range_query(node.left, low, high, result)

        # If the current node is inside the range, include every job stored here.
        if low <= node.key <= high:
            result.extend(node.jobs)

        # Only explore the right subtree if larger valid values may exist there.
        if node.key < high:
            self._range_query(node.right, low, high, result)

    def height(self):
        # Public helper to get the total height of the tree.
        return self._height(self.root)

    def _height(self, node):
        if node is None:
            return 0

        # Height is 1 plus the taller of the two subtrees.
        return 1 + max(self._height(node.left), self._height(node.right))