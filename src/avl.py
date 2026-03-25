class AVLNode:
    def __init__(self, key, job):
        # Each node stores a salary key and a list of jobs that share that key.
        # Using a list avoids creating separate nodes for duplicate salaries.
        self.key = key
        self.jobs = [job]
        self.left = None
        self.right = None
        self.height = 1


class AVLTree:
    def __init__(self):
        # Start with an empty tree.
        self.root = None

    def insert(self, key, job):
        # Public insert method. The actual work is handled recursively.
        self.root = self._insert(self.root, key, job)

    def _insert(self, node, key, job):
        # Standard BST-style insertion first.
        if node is None:
            return AVLNode(key, job)

        if key < node.key:
            node.left = self._insert(node.left, key, job)
        elif key > node.key:
            node.right = self._insert(node.right, key, job)
        else:
            # If the salary already exists, just group the job into the same node.
            node.jobs.append(job)
            return node

        # Update height after insertion.
        node.height = 1 + max(self._get_height(node.left), self._get_height(node.right))

        # Check balance factor to see whether rebalancing is needed.
        balance = self._get_balance(node)

        # Left Left case:
        # The new key went into the left subtree of the left child.
        if balance > 1 and key < node.left.key:
            return self._right_rotate(node)

        # Right Right case:
        # The new key went into the right subtree of the right child.
        if balance < -1 and key > node.right.key:
            return self._left_rotate(node)

        # Left Right case:
        # First rotate left on the child, then right on the current node.
        if balance > 1 and key > node.left.key:
            node.left = self._left_rotate(node.left)
            return self._right_rotate(node)

        # Right Left case:
        # First rotate right on the child, then left on the current node.
        if balance < -1 and key < node.right.key:
            node.right = self._right_rotate(node.right)
            return self._left_rotate(node)

        return node

    def _left_rotate(self, z):
        # Standard AVL left rotation.
        y = z.right
        T2 = y.left

        y.left = z
        z.right = T2

        # Heights must be updated after pointers change.
        z.height = 1 + max(self._get_height(z.left), self._get_height(z.right))
        y.height = 1 + max(self._get_height(y.left), self._get_height(y.right))

        return y

    def _right_rotate(self, z):
        # Standard AVL right rotation.
        y = z.left
        T3 = y.right

        y.right = z
        z.left = T3

        # Again, update heights after the rotation.
        z.height = 1 + max(self._get_height(z.left), self._get_height(z.right))
        y.height = 1 + max(self._get_height(y.left), self._get_height(y.right))

        return y

    def _get_height(self, node):
        # A missing node contributes height 0.
        return node.height if node else 0

    def _get_balance(self, node):
        # Balance factor = left height - right height.
        if not node:
            return 0
        return self._get_height(node.left) - self._get_height(node.right)

    def range_query(self, low, high):
        # Collect all jobs whose salary falls inside [low, high].
        result = []
        self._range_query(self.root, low, high, result)
        return result

    def _range_query(self, node, low, high, result):
        if node is None:
            return

        # Only go left if there is still a chance of finding valid keys there.
        if low < node.key:
            self._range_query(node.left, low, high, result)

        # If this node's key is in range, include all jobs stored here.
        if low <= node.key <= high:
            result.extend(node.jobs)

        # Only go right if larger valid keys may still exist.
        if node.key < high:
            self._range_query(node.right, low, high, result)

    def height(self):
        # Returns the height of the whole tree.
        return self._get_height(self.root)