"""Дерево арифметичного виразу"""

from heapq import heapify, heappop, heappush
from itertools import count


PRIORITY = {"+": 1, "-": 1, "*": 2, "/": 2, "u+": 3, "u-": 3}


class TreeNode:
    def __init__(self, txt: str, *children):
        self.txt = txt
        self.children = children
        self.height = 1 + max((child.height for child in children), default=-1)

    @classmethod
    def from_tokens(cls, tokens: list):
        # Метод сортувальної станції з двома стеками
        nodes = []
        operators = []
        previous = "("
        for kind, txt, _ in tokens:
            if kind == "operand":
                nodes.append(cls(txt))
            elif kind == "(":
                operators.append(kind)
            elif kind == ")":
                while operators[-1] != "(":
                    cls._apply_operator(operators, nodes)
                operators.pop()
            elif kind in "+-" and previous == "(":
                operators.append("u" + kind)
            else:
                while operators and operators[-1] != "(":
                    if PRIORITY[operators[-1]] < PRIORITY[kind]:
                        break
                    cls._apply_operator(operators, nodes)
                operators.append(kind)
            previous = kind

        while operators:
            cls._apply_operator(operators, nodes)
        return nodes[0]

    @classmethod
    def _apply_operator(cls, operators: list, nodes: list):
        operator = operators.pop()
        right = nodes.pop()
        if operator == "u+":
            nodes.append(right)
        elif operator == "u-":
            nodes.append(cls("-", right))
        else:
            nodes.append(cls(operator, nodes.pop(), right))

    def to_expression(self, preserve_grouping: bool = True) -> str:
        parts = []
        pending = [(self, 0, True)]
        while pending:
            item = pending.pop()
            if isinstance(item, str):
                parts.append(item)
                continue

            node, min_priority, allow_sign = item
            if not node.children:
                parts.append(node.txt)
                continue

            unary = len(node.children) == 1
            priority = PRIORITY["u-" if unary else node.txt]
            if priority < min_priority or (unary and not allow_sign):
                parts.append("(")
                pending.append(")")
                allow_sign = True

            if unary:
                parts.append("-")
                pending.append((node.children[0], priority + 1, False))
            else:
                left, right = node.children
                right_priority = priority + (preserve_grouping or node.txt in "-/")
                pending.append((right, right_priority, False))
                pending.append(f" {node.txt} ")
                pending.append((left, priority, allow_sign))
        return "".join(parts)

    def _collect_terms(self, positive_operator: str, negative_operator: str) -> list:
        # Збираємо доданки зі знаками або множники чисельника й знаменника
        terms = []
        pending = [(self, True)]
        while pending:
            term, positive = pending.pop()
            # Частка у знаменнику лишається окремим піддеревом
            same_group = term.txt == positive_operator or (
                    term.txt == negative_operator and (positive or negative_operator == "-")
            )
            if len(term.children) == 2 and same_group:
                left, right = term.children
                right_positive = positive if term.txt == positive_operator else not positive
                pending.append((right, right_positive))
                pending.append((left, positive))
            else:
                terms.append((term, positive))
        return terms

    def parallel_tree(self):
        groups = []
        pending = [self]
        while pending:
            node = pending.pop()
            if not node.children:
                continue
            positive_operator, negative_operator = ("+", "-") if node.txt in "+-" else ("*", "/")
            if len(node.children) == 1:
                terms = [(node.children[0], True)]
            else:
                terms = node._collect_terms(positive_operator, negative_operator)
            groups.append((node, positive_operator, negative_operator, terms))
            pending.extend(term for term, _ in terms)

        optimized = {}
        for node, positive_operator, negative_operator, terms in reversed(groups):
            if len(node.children) == 1:
                child = node.children[0]
                optimized[node] = TreeNode(node.txt, optimized.get(child, child))
                continue

            order = count()
            queue = []
            for term, positive in terms:
                term = optimized.get(term, term)
                queue.append((term.height, positive, next(order), term))

            # Поєднуємо два найнижчі піддерева й починаємо з готових операндів
            heapify(queue)
            while len(queue) > 1:
                _, left_positive, _, left = heappop(queue)
                _, right_positive, _, right = heappop(queue)
                operator = positive_operator
                if left_positive != right_positive:
                    operator = negative_operator
                    if right_positive:
                        left, right = right, left

                # Прибираємо унарний мінус, якщо це зменшує кількість ярусів
                while (
                        operator in "+-"
                        and right.txt == "-"
                        and len(right.children) == 1
                        and right.height > left.height
                ):
                    operator = "-" if operator == "+" else "+"
                    right = right.children[0]
                combined = TreeNode(operator, left, right)
                positive = left_positive or right_positive
                heappush(queue, (combined.height, positive, next(order), combined))
            optimized[node] = queue[0][3]
        return optimized.get(self, self)

    def build_levels(self) -> list:
        # Висота вузла вказує перший ярус, на якому готові його операнди
        lvl_lst = [[] for _ in range(self.height)]
        pending = [self]
        while pending:
            node = pending.pop()
            if node.children:
                lvl_lst[node.height - 1].append(node)
                pending.extend(reversed(node.children))
        return lvl_lst

    def print_tree(self, lvl_lst: list):
        node_levels = {
            node: num for num, lvl in enumerate(lvl_lst, start=1) for node in lvl
        }
        pending = [(self, "", "")]
        while pending:
            node, prefix, branch = pending.pop()
            label = node.txt
            if node in node_levels:
                label += f" [ярус {node_levels[node]}]"
            print(f"{prefix}{branch}{label}")

            if branch == "├── ":
                prefix += "│   "
            elif branch:
                prefix += "    "
            for idx in range(len(node.children) - 1, -1, -1):
                branch = "└── " if idx == len(node.children) - 1 else "├── "
                pending.append((node.children[idx], prefix, branch))
