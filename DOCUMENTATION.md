# COMPILER DESIGN PROJECT - SPRING 2026
## DOCUMENTATION

---

### 1. 📄 COVER PAGE

**Project Title:** Compiler Design Project Spring 2026  
**Course Name:** [INSERT COURSE NAME HERE]  
**Instructor:** [INSERT INSTRUCTOR NAME HERE]  
**Submission Date:** September 5, 2026  

**Team Members:**
1. [NAME] - [STUDENT ID]
2. [NAME] - [STUDENT ID]
3. [NAME] - [STUDENT ID]

---

### 2. 📘 INTRODUCTION FOR EACH PHASE

#### Phase 1: Scanner (Lexical Analyzer)
The Scanner is the first phase of the compiler. Its primary responsibility is to read the source code as a stream of characters and group them into meaningful sequences called **Tokens**.

*   **Tokenization Process:** The scanner utilizes a `Lexer` class that iterates through the input string. It uses a `peek` and `advance` mechanism to look ahead at characters and consume them once they match a pattern.
*   **Supported Tokens:**
    *   **Keywords:** `int`, `float`, `string`, `double`, `bool`, `char`, `if`, `while`, `for`, `return`, etc.
    *   **Identifiers:** Variable and function names (alphanumeric, starting with a letter or underscore).
    *   **Literals:** Integer numbers, floating-point numbers, and double-quoted strings.
    *   **Operators:** `+`, `-`, `*`, `/`, `=`, `!`, `<`, `>`.
    *   **Double-Char Symbols:** Logical AND (`&&`) and Logical OR (`||`).
    *   **Brackets & Delimiters:** `(`, `)`, `{`, `}`, `,`, `:`, `;`.
*   **Lexical Errors:** The scanner identifies unexpected characters or unterminated strings and reports them with line and column numbers.

#### Phase 2: Semantic Analyzer
The Semantic Analyzer ensures that the program follows the rules of the language that the scanner and a parser (implicitly handled here via grammar traversal) cannot catch. It validates the "meaning" of the code.

*   **Symbol Table Management:** It maintains a symbol table to track variable declarations, including their types and initialization status.
*   **Validation Rules:**
    *   **Undeclared Variables:** Catches usage of variables before they are defined.
    *   **Redeclared Variables:** Prevents defining the same variable name twice in the same scope.
    *   **Type Compatibility:** Ensures that the right-hand side of an assignment is compatible with the variable's declared type (e.g., checking numeric vs. string assignments).
*   **Error Reporting:** It provides detailed semantic error messages and warnings (e.g., "Variable may be used before being initialized") to guide the developer.

#### Phase 3: Memory Management (Interpreter)
Phase 3 implements the execution logic and memory tracking. It transforms the validated tokens into actual program state changes.

*   **Memory Design:** Uses a Python dictionary (`memory`) as a variable store. This structure maps variable names to their current values in real-time.
*   **Expression Evaluation:** Implements a recursive-descent style evaluator for arithmetic and logical expressions. It respects operator precedence and retrieves current values from the memory store during evaluation.
*   **Type Casting:** Enforces strict data type rules during assignment. For example, if a `float` value is assigned to an `int` variable, the interpreter performs the necessary conversion.
*   **Real-time GUI Integration:** The interpreter maintains a `history` log of every memory update. This log is dynamically rendered in a dedicated "Memory" tab in the GUI, providing a step-by-step visual representation of how variables change as the code executes.

---

### 3. 📐 FORMATTING & SUBMISSION NOTES

*   **Implementation Language:** Python 3.x
*   **GUI Framework:** Tkinter (Modern Custom Styling)
*   **Academic Tone:** This project has been developed following standard compiler construction principles, emphasizing modularity and clear separation of concerns between phases.
*   **Code Structure:**
    *   `lexer.py`: Lexical analysis logic.
    *   `semantic_analyzer.py`: Semantic validation logic.
    *   `interpreter.py`: Execution and memory management.
    *   `gui.py`: Interactive user interface.
    *   `tokens.py`: Token data structure definition.

#### 📢 IMPORTANT SUBMISSION REMINDER
*   **Deadline:** 9/5/2026.
*   **Submission Platform:** Only **ONE** member of the team should submit the final project package (source code + documentation) on E-Learning.
*   **Package Contents:** Ensure all `.py` files and this documentation file are included in the final submission folder.

---
*End of Documentation*
