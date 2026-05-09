from tokens import Token

class Interpreter:
    """
    Phase 3: Memory Management & Expression Evaluation
    
    This class executes the code by traversing tokens, 
    evaluating expressions, and maintaining a 'memory' (variable store).
    """

    def __init__(self, tokens, symbol_table):
        self.tokens = tokens
        self.symbol_table = symbol_table  # From Phase 2 (types, etc.)
        self.pos = 0
        self.memory = {}           # Current state: var_name -> value
        self.history = []          # List of updates: (variable, value, line)
        self.errors = []

    # ------------------------------------------------------------------ helpers

    def _current(self):
        return self.tokens[self.pos]

    def _advance(self):
        token = self.tokens[self.pos]
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return token

    def _expect(self, token_type):
        if self._current().type == token_type:
            return self._advance()
        return None

    # ------------------------------------------------------------------ execution

    def execute(self):
        """Main entry point to execute the program and fill memory/history."""
        while self._current().type != 'EOF':
            self._execute_statement()
        return self.memory, self.history, self.errors

    def _execute_statement(self):
        tok = self._current()

        # Declaration: KEYWORD IDENTIFIER [= Expr] ;
        if tok.type == 'KEYWORD' and tok.value in ('int', 'float', 'string', 'double', 'bool', 'char'):
            self._execute_declaration()
        
        # Assignment: IDENTIFIER = Expr ;
        elif tok.type == 'IDENTIFIER':
            self._execute_assignment()
        
        else:
            self._advance()

    def _execute_declaration(self):
        type_tok = self._advance() # consume type
        var_type = type_tok.value
        
        var_tok = self._advance() # consume identifier
        var_name = var_tok.value

        # Initialize with default values based on type if not already in memory
        if var_name not in self.memory:
            self.memory[var_name] = self._get_default_value(var_type)

        if self._current().type == 'EQUAL':
            self._advance() # consume '='
            value = self._evaluate_expression()
            self.memory[var_name] = self._cast_value(value, var_type)
            self.history.append((var_name, self.memory[var_name], var_tok.line))
        
        # Skip semicolon
        if self._current().type == 'SEMICOLON':
            self._advance()

    def _execute_assignment(self):
        var_tok = self._advance() # consume identifier
        var_name = var_tok.value
        
        if self._current().type == 'EQUAL':
            self._advance() # consume '='
            value = self._evaluate_expression()
            
            # Get type from symbol table to ensure proper casting
            var_type = self.symbol_table.get(var_name, {}).get('type', 'int')
            self.memory[var_name] = self._cast_value(value, var_type)
            self.history.append((var_name, self.memory[var_name], var_tok.line))
            
        # Skip semicolon
        if self._current().type == 'SEMICOLON':
            self._advance()

    # ------------------------------------------------------------------ evaluation

    def _evaluate_expression(self):
        """
        Evaluates expressions with basic operator precedence (left-to-right for same level).
        Supports: +, -, *, /, &&, ||, <, >, ==, !=
        """
        result = self._evaluate_operand()

        while self._current().type in ('OPERATOR', 'AND', 'OR', 'LESS_THAN', 'GREATER_THAN', 'EQUAL', 'NOT'):
            op_tok = self._advance()
            
            # Handle potential '==' or '!=' if the lexer supports it
            # The current lexer uses 'EQUAL' for '=', so we'll treat it as assignment or comparison based on context
            # But here we are in an expression, so it's comparison if it's '=='
            
            rhs = self._evaluate_operand()
            
            if op_tok.type == 'OPERATOR':
                if op_tok.value == '+': result = result + rhs
                elif op_tok.value == '-': result = result - rhs
                elif op_tok.value == '*': result = result * rhs
                elif op_tok.value == '/':
                    if rhs == 0:
                        self.errors.append(f"Runtime Error [Line {op_tok.line}]: Division by zero")
                        result = 0
                    else: result = result / rhs
            elif op_tok.type == 'AND': result = bool(result) and bool(rhs)
            elif op_tok.type == 'OR': result = bool(result) or bool(rhs)
            elif op_tok.type == 'LESS_THAN': result = result < rhs
            elif op_tok.type == 'GREATER_THAN': result = result > rhs
            # Note: The lexer doesn't seem to have == yet, but we'll stick to what's available
        
        return result

    def _evaluate_operand(self):
        tok = self._advance()
        
        if tok.type == 'IDENTIFIER':
            return self.memory.get(tok.value, 0)
        elif tok.type == 'INTEGER_NUMBER':
            return int(tok.value)
        elif tok.type == 'FLOAT_NUMBER':
            return float(tok.value)
        elif tok.type == 'STRING':
            return tok.value
        elif tok.type == 'KEYWORD':
            if tok.value == 'true': return True
            if tok.value == 'false': return False
            return 0
        elif tok.type == 'OPEN_BRACKET':
            val = self._evaluate_expression()
            if self._current().type == 'CLOSE_BRACKET':
                self._advance()
            return val
        return 0

    # ------------------------------------------------------------------ utils

    def _get_default_value(self, var_type):
        if var_type in ('int', 'float', 'double'):
            return 0
        if var_type == 'bool':
            return False
        if var_type == 'string':
            return ""
        if var_type == 'char':
            return ''
        return None

    def _cast_value(self, value, var_type):
        """Enforces type constraints on memory values."""
        try:
            if var_type == 'int':
                return int(float(value))
            if var_type in ('float', 'double'):
                return float(value)
            if var_type == 'bool':
                return bool(value)
            if var_type == 'string':
                return str(value)
            return value
        except:
            return value
