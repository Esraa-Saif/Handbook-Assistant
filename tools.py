"""Two simple tools the LLM can call: GPA calculator and safe arithmetic."""
import ast
import operator

GRADE_POINTS = {"A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7,
                "C+": 2.3, "C": 2.0, "C-": 1.7, "D": 1.0, "F": 0.0}

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg}


def calculate_gpa(courses: list) -> dict:
    total_credits = total_points = 0.0
    for c in courses:
        g = str(c["grade"]).upper().strip()
        if g not in GRADE_POINTS:
            return {"error": f"Unknown grade '{g}'. Valid: {', '.join(GRADE_POINTS)}"}
        total_credits += float(c["credits"])
        total_points += GRADE_POINTS[g] * float(c["credits"])
    if total_credits == 0:
        return {"error": "Total credits is zero."}
    return {"gpa": round(total_points / total_credits, 2), "total_credits": total_credits}


def calculate(expression: str) -> dict:
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError("Unsupported expression")
    try:
        return {"result": round(ev(ast.parse(expression, mode="eval").body), 4)}
    except Exception as e:
        return {"error": str(e)}


TOOL_SCHEMAS = [
    {"type": "function", "function": {
        "name": "calculate_gpa",
        "description": "Compute a GPA on the university 4.0 scale from a list of courses.",
        "parameters": {"type": "object", "properties": {"courses": {
            "type": "array", "items": {"type": "object", "properties": {
                "grade": {"type": "string", "description": "Letter grade, e.g. A-, B+"},
                "credits": {"type": "number"}}, "required": ["grade", "credits"]}}},
            "required": ["courses"]}}},
    {"type": "function", "function": {
        "name": "calculate",
        "description": "Evaluate an arithmetic expression, e.g. '80 - 80*0.10*3' for late penalties.",
        "parameters": {"type": "object", "properties": {"expression": {"type": "string"}},
                       "required": ["expression"]}}},
]


def run_tool(name: str, args: dict):
    if name == "calculate_gpa":
        return calculate_gpa(args["courses"])
    if name == "calculate":
        return calculate(args["expression"])
    return {"error": f"Unknown tool {name}"}
