from tokens import Token


class SemanticAnalyzer:
    """
    Phase 2: Semantic Analyzer

    Validates the grammar:
        Statement  →  Variable = Expr ;
        Expr       →  Operand ( Operator Operand )*
        Operand    →  Variable | Number

    Checks:
        - Undeclared variables (used before declaration)
        - Redeclared variables (duplicate declarations)
        - Type mismatches in assignments and expressions
    """

    # Types that are numeric-compatible with each other
    NUMERIC_TYPES = {'int', 'float', 'double'}

    def __init__(self, tokens):
        # Filter out EOF for easier iteration; keep it as the sentinel
        self.tokens = tokens
        self.pos = 0
        self.symbol_table = {}   # name → {type, line, column, initialized}
        self.errors = []
        self.warnings = []

    # ------------------------------------------------------------------ helpers

    def _current(self):
        return self.tokens[self.pos]

    def _peek(self, offset=1):
        idx = self.pos + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1]   # EOF

    def _advance(self):
        token = self.tokens[self.pos]
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return token

    def _skip_to_semicolon(self):
        while self._current().type not in ('SEMICOLON', 'EOF'):
            self._advance()
        if self._current().type == 'SEMICOLON':
            self._advance()

    def _expect_semicolon(self):
        if self._current().type == 'SEMICOLON':
            self._advance()
        else:
            tok = self._current()
            self.errors.append(
                f"Semantic Error [Line {tok.line}, Col {tok.column}]: "
                f"Expected ';' but found '{tok.value}'"
            )

    def _are_compatible(self, type1, type2):
        """True if two types can participate in the same expression."""
        if type1 is None or type2 is None:
            return True   # already reported an error upstream
        if type1 == type2:
            return True
        if type1 in self.NUMERIC_TYPES and type2 in self.NUMERIC_TYPES:
            return True
        return False

    # ------------------------------------------------------------------ public

    def analyze(self):
        """Run semantic analysis. Returns (symbol_table, errors, warnings)."""
        while self._current().type != 'EOF':
            self._analyze_statement()
        return self.symbol_table, self.errors, self.warnings

    # ------------------------------------------------------------------ grammar rules

    def _analyze_statement(self):
        tok = self._current()

        # Declaration:  KEYWORD  IDENTIFIER  [ = Expr ]  ;
        if tok.type == 'KEYWORD' and tok.value in ('int', 'float', 'string',
                                                    'double', 'bool', 'char'):
            self._analyze_declaration()

        # Assignment:   IDENTIFIER  =  Expr  ;
        elif tok.type == 'IDENTIFIER':
            self._analyze_assignment()

        else:
            self.errors.append(
                f"Semantic Error [Line {tok.line}, Col {tok.column}]: "
                f"Unexpected token '{tok.value}'"
            )
            self._advance()

    def _analyze_declaration(self):
        type_tok = self._advance()        # consume type keyword
        var_type = type_tok.value

        if self._current().type != 'IDENTIFIER':
            self.errors.append(
                f"Semantic Error [Line {type_tok.line}, Col {type_tok.column}]: "
                f"Expected variable name after type '{var_type}'"
            )
            self._skip_to_semicolon()
            return

        var_tok = self._advance()         # consume identifier
        var_name = var_tok.value

        # ---- redeclaration check ----
        if var_name in self.symbol_table:
            prev = self.symbol_table[var_name]
            self.errors.append(
                f"Semantic Error [Line {var_tok.line}, Col {var_tok.column}]: "
                f"Variable '{var_name}' already declared "
                f"(first declared at Line {prev['line']}, Col {prev['column']})"
            )
        else:
            self.symbol_table[var_name] = {
                'type': var_type,
                'line': var_tok.line,
                'column': var_tok.column,
                'initialized': False
            }

        # Optional initializer:  = Expr
        if self._current().type == 'EQUAL':
            self._advance()               # consume '='
            rhs_type = self._analyze_expression()
            declared_type = self.symbol_table.get(var_name, {}).get('type')
            if declared_type and rhs_type and not self._are_compatible(declared_type, rhs_type):
                self.errors.append(
                    f"Semantic Error [Line {var_tok.line}]: "
                    f"Type mismatch — cannot assign '{rhs_type}' to '{var_name}' (type '{declared_type}')"
                )
            if var_name in self.symbol_table:
                self.symbol_table[var_name]['initialized'] = True

        self._expect_semicolon()

    def _analyze_assignment(self):
        var_tok = self._advance()         # consume identifier
        var_name = var_tok.value

        # ---- undeclared variable check (LHS) ----
        if var_name not in self.symbol_table:
            self.errors.append(
                f"Semantic Error [Line {var_tok.line}, Col {var_tok.column}]: "
                f"Variable '{var_name}' used before declaration"
            )

        if self._current().type != 'EQUAL':
            self.errors.append(
                f"Semantic Error [Line {self._current().line}, Col {self._current().column}]: "
                f"Expected '=' after '{var_name}'"
            )
            self._skip_to_semicolon()
            return

        self._advance()                   # consume '='

        declared_type = self.symbol_table.get(var_name, {}).get('type')
        rhs_type = self._analyze_expression()

        # ---- type mismatch check ----
        if declared_type and rhs_type and not self._are_compatible(declared_type, rhs_type):
            self.errors.append(
                f"Semantic Error [Line {var_tok.line}]: "
                f"Type mismatch — cannot assign '{rhs_type}' to '{var_name}' (type '{declared_type}')"
            )

        if var_name in self.symbol_table:
            self.symbol_table[var_name]['initialized'] = True

        self._expect_semicolon()

    def _analyze_expression(self):
        """
        Expr → Operand ( Operator Operand )*
        Returns the inferred type of the expression, or None on error.
        """
        expr_type = self._analyze_operand()

        while self._current().type == 'OPERATOR':
            op_tok = self._advance()      # consume operator
            rhs_type = self._analyze_operand()

            if not self._are_compatible(expr_type, rhs_type):
                self.errors.append(
                    f"Semantic Error [Line {op_tok.line}, Col {op_tok.column}]: "
                    f"Type mismatch between '{expr_type}' and '{rhs_type}' "
                    f"around operator '{op_tok.value}'"
                )

            # Widen: if either side is float/double, result is float/double
            if expr_type in self.NUMERIC_TYPES and rhs_type in self.NUMERIC_TYPES:
                if 'double' in (expr_type, rhs_type):
                    expr_type = 'double'
                elif 'float' in (expr_type, rhs_type):
                    expr_type = 'float'

        return expr_type

    def _analyze_operand(self):
        """Returns the type of a single operand, or None on error."""
        tok = self._current()

        if tok.type == 'IDENTIFIER':
            self._advance()
            var_name = tok.value
            if var_name not in self.symbol_table:
                self.errors.append(
                    f"Semantic Error [Line {tok.line}, Col {tok.column}]: "
                    f"Variable '{var_name}' used before declaration"
                )
                return None
            entry = self.symbol_table[var_name]
            if not entry['initialized']:
                self.warnings.append(
                    f"Warning [Line {tok.line}, Col {tok.column}]: "
                    f"Variable '{var_name}' may be used before being initialized"
                )
            return entry['type']

        elif tok.type == 'INTEGER_NUMBER':
            self._advance()
            return 'int'

        elif tok.type == 'FLOAT_NUMBER':
            self._advance()
            return 'float'

        elif tok.type == 'STRING':
            self._advance()
            return 'string'

        else:
            self.errors.append(
                f"Semantic Error [Line {tok.line}, Col {tok.column}]: "
                f"Expected a variable or number, got '{tok.value}'"
            )
            return None
