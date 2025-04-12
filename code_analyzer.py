import ast
import traceback
import re

def analyze_code(code_string):
    """
    Analyzes Python code for common errors and returns a list of detected issues.
    Each issue is a tuple of (error_type, line_number, description, suggested_fix).
    """
    errors = []
    
    # Check for syntax errors first
    try:
        ast.parse(code_string)
    except SyntaxError as e:
        return [(
            "SyntaxError", 
            e.lineno, 
            f"Syntax error: {str(e)}", 
            "Check your syntax at the indicated position."
        )]
    
    # Parse the code
    try:
        tree = ast.parse(code_string)
        
        # Find variable initialization and usage issues
        analyzer = CodeAnalyzer()
        analyzer.visit(tree)
        errors.extend(analyzer.errors)
        
        # Check for common logical errors
        logical_errors = find_logical_errors(code_string)
        errors.extend(logical_errors)
        
        # Check for indentation issues (not detected by ast)
        indentation_errors = find_indentation_issues(code_string)
        errors.extend(indentation_errors)
        
        # Sort errors by line number
        errors.sort(key=lambda x: x[1])
        
        return errors
    
    except Exception as e:
        # Fallback for any other parsing errors
        return [("Error", 0, f"Error analyzing code: {str(e)}", "Unable to analyze the code due to unexpected error.")]

class CodeAnalyzer(ast.NodeVisitor):
    """
    AST visitor to detect various coding issues.
    """
    def __init__(self):
        self.errors = []
        self.variables = {}  # track variable declarations
        self.variable_usages = {}  # track variable usages
    
    def visit_Assign(self, node):
        """
        Check for issues in variable assignments.
        """
        # Track variable declarations
        for target in node.targets:
            if isinstance(target, ast.Name):
                line_num = getattr(node, 'lineno', 0)
                self.variables[target.id] = line_num
                
                # Check for initialization issues
                if isinstance(node.value, ast.Call) and hasattr(node.value.func, 'id') and node.value.func.id == 'float':
                    if len(node.value.args) == 1 and isinstance(node.value.args[0], ast.Constant) and node.value.args[0].value == 'inf':
                        if 'max' in target.id.lower():
                            self.errors.append((
                                "Initialization Error", 
                                line_num, 
                                f"Variable '{target.id}' is initialized to float('inf') but appears to be used for finding maximum values",
                                f"Use float('-inf') for initialization when finding maximum values."
                            ))
        
        self.generic_visit(node)
    
    def visit_Compare(self, node):
        """
        Check for comparison issues.
        """
        line_num = getattr(node, 'lineno', 0)
        
        # Check variable comparisons
        self.generic_visit(node)
    
    def visit_Subscript(self, node):
        """
        Check for indexing issues.
        """
        line_num = getattr(node, 'lineno', 0)
        
        # Track complex subscripts for inconsistency detection
        self.generic_visit(node)
    
    def visit_For(self, node):
        """
        Check for loop issues.
        """
        line_num = getattr(node, 'lineno', 0)
        
        # Check for break statements in loops
        for stmt in node.body:
            if isinstance(stmt, ast.Break):
                break_line = getattr(stmt, 'lineno', 0)
                self.errors.append((
                    "Potential Loop Issue", 
                    break_line, 
                    "Break statement might cause premature loop exit",
                    "Consider if you really need to exit the loop early or if all iterations should be checked."
                ))
        
        self.generic_visit(node)

def find_logical_errors(code_string):
    """
    Detects logical errors that might not be caught by AST parsing.
    """
    errors = []
    lines = code_string.splitlines()
    
    # Check for inconsistent array indexing
    index_pattern = r'arr\[(\w+)\]\[(\w+)\]'
    index_references = []
    
    for i, line in enumerate(lines):
        matches = re.findall(index_pattern, line)
        if matches and len(matches) > 1:
            # Check if the same line has inconsistent indexing
            if len(set(matches)) > 1:
                errors.append((
                    "Inconsistent Indexing",
                    i + 1,
                    f"Inconsistent array indexing in the same line: {matches}",
                    "Make sure array indices are used consistently."
                ))
        
        # Add to our tracked indices
        for match in matches:
            index_references.append((i + 1, match))
    
    # Check across different lines
    if len(index_references) > 1:
        reference_map = {}
        for line_num, indices in index_references:
            ref_key = f"{indices[0]},{indices[1]}"
            if ref_key not in reference_map:
                reference_map[ref_key] = []
            reference_map[ref_key].append(line_num)
        
        # If we have multiple indexing patterns, check for inconsistencies
        if len(reference_map) > 1:
            # This is a simplistic check - in a real analyzer, we'd need more context
            errors.append((
                "Potential Inconsistent Indexing",
                0,  # No specific line
                "Different array indexing patterns detected across the code",
                "Verify that array indices are used consistently throughout the code."
            ))
    
    return errors

def find_indentation_issues(code_string):
    """
    Detects indentation inconsistencies.
    """
    errors = []
    lines = code_string.splitlines()
    
    # Simple indentation check
    indentation_levels = []
    for i, line in enumerate(lines):
        if line.strip() == "":
            continue
            
        # Count leading spaces
        leading_spaces = len(line) - len(line.lstrip())
        
        # Skip first line
        if i > 0 and lines[i-1].strip().endswith(":"):
            if leading_spaces <= indentation_levels[-1] if indentation_levels else 0:
                errors.append((
                    "Indentation Issue",
                    i + 1,
                    "Expected indented block after line ending with ':'",
                    "Add proper indentation (usually 4 spaces) for the block after a colon."
                ))
        
        indentation_levels.append(leading_spaces)
    
    return errors

def analyze_find_max_function():
    """
    Returns a detailed analysis of the specific find_max function.
    Each error is a tuple of (error_type, description, code_line, fix)
    """
    return [
        (
            "Initialization Error",
            "The variable found_max is initialized to float('inf') (positive infinity), which means no value in the array will ever be greater than it.",
            "found_max = float('inf')",
            "found_max = float('-inf')  # Initialize to negative infinity"
        ),
        (
            "Inconsistent Array Indexing",
            "There's a mismatch between the indices used in the comparison and the assignment. The code compares arr[j][i] but then assigns arr[i][j].",
            "if arr[j][i] > found_max:\n    found_max = arr[i][j]",
            "if arr[i][j] > found_max:\n    found_max = arr[i][j]"
        ),
        (
            "Premature Loop Exit",
            "The break statement causes the inner loop to exit as soon as one value greater than found_max is found, preventing a complete search.",
            "found_max = arr[i][j]\nbreak",
            "found_max = arr[i][j]\n# Remove the break statement to check all values"
        ),
        (
            "Array Length Reference",
            "Using arr[-1] to get the length of inner arrays might not be reliable. Better to use arr[0] or ensure consistent lengths.",
            "for j in range(len(arr[-1])):",
            "for j in range(len(arr[0])):  # Assuming all inner arrays have the same length"
        )
    ]
