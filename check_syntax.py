#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Check syntax of articles views."""
import ast
import sys

def check_syntax():
    """Check syntax of the articles views file."""
    try:
        with open('conduit/articles/views.py', 'r') as f:
            source = f.read()
        
        # Try to parse the AST
        ast.parse(source)
        print("✓ Syntax is valid!")
        
        # Check for the specific line
        lines = source.split('\n')
        for i, line in enumerate(lines, 1):
            if i == 155:
                print(f"Line 155: {line}")
                break
                
    except SyntaxError as e:
        print(f"✗ Syntax error: {e}")
        print(f"Line: {e.lineno}, Column: {e.offset}")
        print(f"Text: {e.text}")

if __name__ == '__main__':
    check_syntax()