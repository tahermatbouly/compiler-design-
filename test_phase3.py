from lexer import Lexer
from semantic_analyzer import SemanticAnalyzer
from interpreter import Interpreter

def test_phase3_example():
    code = "int x=0; int y=4; x=2*y;"
    print(f"Testing input: {code}")
    
    # Phase 1: Lexer
    lexer = Lexer(code)
    tokens, lex_errors = lexer.tokenize()
    if lex_errors:
        print("Lexer Errors:", lex_errors)
        return

    # Phase 2: Semantic Analyzer
    analyzer = SemanticAnalyzer(tokens)
    symbol_table, semantic_errors, warnings = analyzer.analyze()
    if semantic_errors:
        print("Semantic Errors:", semantic_errors)
        return

    # Phase 3: Memory Management (Interpreter)
    interpreter = Interpreter(tokens, symbol_table)
    memory, history, runtime_errors = interpreter.execute()
    
    if runtime_errors:
        print("Runtime Errors:", runtime_errors)

    print("\nMemory History (Updates):")
    for i, (var, val, line) in enumerate(history):
        print(f"  Step {i+1}: {var} = {val} (at Line {line})")

    print("\nFinal Memory State:")
    for var, val in memory.items():
        print(f"  {var} = {val}")

if __name__ == "__main__":
    test_phase3_example()
