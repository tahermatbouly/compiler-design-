from tokens import Token
import re

class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens = []
        self.errors = []
        
        # Reserved Words
        self.RESERVED_WORDS = {
            'int': 'KEYWORD',
            'float': 'KEYWORD',
            'string': 'KEYWORD',
            'double': 'KEYWORD',
            'bool': 'KEYWORD',
            'char': 'KEYWORD',
            'for': 'KEYWORD',
            'while': 'KEYWORD',
            'if': 'KEYWORD',
            'do': 'KEYWORD',
            'return': 'KEYWORD',
            'break': 'KEYWORD',
            'continue': 'KEYWORD',
            'end': 'KEYWORD'
        }
        
        # Operators and Symbols
        self.SINGLE_CHAR_SYMBOLS = {
            '+': 'OPERATOR',
            '-': 'OPERATOR',
            '/': 'OPERATOR',
            '*': 'OPERATOR',
            '(': 'OPEN_BRACKET',
            ')': 'CLOSE_BRACKET',
            '{': 'OPEN_CURLY',
            '}': 'CLOSE_CURLY',
            ',': 'COMMA',
            ':': 'COLON',
            ';': 'SEMICOLON',
            '<': 'LESS_THAN',
            '>': 'GREATER_THAN',
            '=': 'EQUAL',
            '!': 'NOT'
        }
        
        self.DOUBLE_CHAR_SYMBOLS = {
            '&&': 'AND',
            '||': 'OR'
        }
    
    def peek(self, offset=0):
        pos = self.pos + offset
        if pos < len(self.text):
            return self.text[pos]
        return None
    
    def advance(self):
        if self.pos < len(self.text):
            char = self.text[self.pos]
            self.pos += 1
            if char == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            return char
        return None
    
    def skip_whitespace(self):
        while self.peek() and self.peek() in ' \t\n\r':
            self.advance()
    
    def read_identifier(self):
        start_col = self.column
        result = ''
        while self.peek() and (self.peek().isalnum() or self.peek() == '_'):
            result += self.advance()
        
        # Check if it's a reserved word
        if result in self.RESERVED_WORDS:
            return Token(self.RESERVED_WORDS[result], result, self.line, start_col)
        else:
            return Token('IDENTIFIER', result, self.line, start_col)
    
    def read_number(self):
        start_col = self.column
        result = ''
        while self.peek() and self.peek().isdigit():
            result += self.advance()
        
        # Check for decimal point
        if self.peek() == '.':
            result += self.advance()
            while self.peek() and self.peek().isdigit():
                result += self.advance()
            return Token('FLOAT_NUMBER', result, self.line, start_col)
        
        return Token('INTEGER_NUMBER', result, self.line, start_col)
    
    def read_string(self):
        start_col = self.column
        result = ''
        self.advance()  # Skip opening quote
        while self.peek() and self.peek() != '"':
            result += self.advance()
        
        if not self.peek():
            self.errors.append(f"Unterminated string at line {self.line}")
            return Token('ERROR', result, self.line, start_col)
        
        self.advance()  # Skip closing quote
        return Token('STRING', result, self.line, start_col)
    
    def tokenize(self):
        while self.pos < len(self.text):
            self.skip_whitespace()
            
            if self.pos >= len(self.text):
                break
            
            char = self.peek()
            start_col = self.column
            
            # Identifiers and Keywords
            if char.isalpha() or char == '_':
                self.tokens.append(self.read_identifier())
            
            # Numbers
            elif char.isdigit():
                self.tokens.append(self.read_number())
            
            # Strings
            elif char == '"':
                self.tokens.append(self.read_string())
            
            # Double character symbols
            elif self.peek(0) and self.peek(1):
                two_chars = char + self.peek(1)
                if two_chars in self.DOUBLE_CHAR_SYMBOLS:
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(
                        self.DOUBLE_CHAR_SYMBOLS[two_chars],
                        two_chars,
                        self.line,
                        start_col
                    ))
                elif char in self.SINGLE_CHAR_SYMBOLS:
                    self.advance()
                    self.tokens.append(Token(
                        self.SINGLE_CHAR_SYMBOLS[char],
                        char,
                        self.line,
                        start_col
                    ))
                else:
                    self.errors.append(f"Unexpected character '{char}' at line {self.line}")
                    self.advance()
            else:
                if char in self.SINGLE_CHAR_SYMBOLS:
                    self.advance()
                    self.tokens.append(Token(
                        self.SINGLE_CHAR_SYMBOLS[char],
                        char,
                        self.line,
                        start_col
                    ))
                else:
                    self.errors.append(f"Unexpected character '{char}' at line {self.line}")
                    self.advance()
        
        self.tokens.append(Token('EOF', '', self.line, self.column))
        return self.tokens, self.errors