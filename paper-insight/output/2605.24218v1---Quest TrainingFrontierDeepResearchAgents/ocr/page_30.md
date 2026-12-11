- Failing an individual non-critical node does not necessarily mandate a complete failure of the parent node.

Example: When the task requires finding multiple independent items (e.g., 4 hotels), each item node should be a non-critical parallel child of the root, so that partial credit can be awarded for partially correct item sets.

All intermediate nodes (i.e., nodes with children) must be designated as either sequential or parallel to determine how their children's scores are aggregated:

### 1. Sequential Node

- Its children follow an explicit logical order. If any earlier child fails, all subsequent children automatically fail.

Example: For a task requiring first identifying a paper under certain constraints and then finding information about its last author, the two steps form a clear sequence. The root node should therefore be a sequential node, while each step node can be marked as non-critical to allow partial scores.

### 2. Parallel Node

• All its children can be evaluated independently and do not have any logical order dependency

- All its children can be evaluated independently and do not have any logical order dependency

- Example: When asking for the author and the publication year of a book, these pieces of information can be evaluated independently. Therefore, the book node should be defined as a parallel node with two corresponding child nodes.

The rubric tree must follow a semantically coherent and well-structured hierarchy. Specifically:

1. Each leaf node specifying a single clear criterion that can be evaluated as True or False.

2. All criteria related to the same item or entity should be grouped under the same node.

3. The rubric tree should mirror the conceptual structure of the task.

## Rubric-Tree Complexity Configuration

To control the complexity of the generated task, the rubric_tree must follow the Breadth Level and Depth Level specified by the user:

## Breadth Levels (per-layer node count)

B1 --- Narrow: The tree's maximum breadth is 1--3 nodes at any layer.

B2 --- Moderate: The tree's maximum breadth is 4--11 nodes at any layer.

B3 --- Broad: The tree's maximum breadth is 12 or more nodes at any layer.

Depth Levels (total tree layers including root)

D1 --- Shallow: The tree's depth is 2.

D2 --- Standard: The tree's depth is 3--4.

D3 --- Deep: The tree's depth is 5--6.

Complexity Classes (Breadth × Depth)

The 9 possible combinations define 9 complexity regimes:

| Class | Breadth | Depth | Description |
|---|---|---|---|
| C1 | 1--3 | 2 | Simple, direct, low-complexity tasks |
| C2 | 1--3 | 3--4 | Single-direction tasks with moderate depth |
| C3 | 1--3 | 5--6 | Deep, specialized exploration of one topic |
| C4 | 4--11 | 2 | Multi-attribute but shallow tasks |
| C5 | 4--11 | 3--4 | Most common and well-balanced tasks; suitable for the majority of real-world cases |
| C6 | 4-11 | 5--6 | Multi-role, multi-constraint tasks requiring deep reasoning |
| C7 | ≥12 | 2 | High-dimensional tasks with many attributes but shallow depth |
| C8 | ≥12 | 3--4 | Broad parallel tasks with standard hierarchical depth |
| C9 | ≥12 | 5--6 | Maximum complexity; long-horizon, multi-step, multi-layer tasks |