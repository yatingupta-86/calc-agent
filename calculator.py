"""
Safe arithmetic calculator using Python's AST module.
Supports: +, -, *, /, ** (power), unary minus, and parentheses.
No use of eval() — only safe AST node types are allowed.
"""

import ast
import operator as op

ALLOWED_OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
    ast.Mod: op.mod,
    ast.FloorDiv: op.floordiv,
}


def _eval_node(node: ast.AST) -> float:
    """Recursively evaluate a safe arithmetic AST node."""
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    elif isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    elif isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in ALLOWED_OPS:
            raise ValueError(f"Unsupported operator: {op_type.__name__}")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if op_type is ast.Div and right == 0:
            raise ZeroDivisionError("Division by zero")
        return ALLOWED_OPS[op_type](left, right)
    elif isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in ALLOWED_OPS:
            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
        return ALLOWED_OPS[op_type](_eval_node(node.operand))
    else:
        raise ValueError(f"Unsupported expression type: {type(node).__name__}")


def calculate(expression: str) -> str:
    """
    Evaluate an arithmetic expression and return the result as a string.

    Args:
        expression: A string like "2 + 3", "10 / 4", "(3 + 5) * 2"

    Returns:
        The result as a string, or an error message prefixed with "Error:".
    """
    try:
        tree = ast.parse(expression.strip(), mode="eval")
        result = _eval_node(tree)
        # Return integer representation when result is a whole number
        if result == int(result):
            return str(int(result))
        return str(round(result, 10))
    except ZeroDivisionError as e:
        return f"Error: {e}"
    except SyntaxError:
        return f"Error: Invalid expression '{expression}'"
    except ValueError as e:
        return f"Error: {e}"


# Tool schema (provider-independent definition)
CALCULATOR_TOOL = {
    "name": "calculate",
    "description": (
        "Evaluate an arithmetic expression and return the numeric result. "
        "Supports +, -, *, /, ** (power), % (modulo), // (floor division), "
        "and parentheses for grouping. Examples: '2 + 3', '10 / 4', '(3 + 5) * 2'."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "The arithmetic expression to evaluate, e.g. '2 + 3' or '(10 - 4) * 2'.",
            }
        },
        "required": ["expression"],
    },
}
