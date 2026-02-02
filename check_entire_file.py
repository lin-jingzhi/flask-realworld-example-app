#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Check entire file syntax."""
import ast
import sys

def check_entire_file():
    """Check syntax of the entire articles views file."""
    try:
        with open('conduit/articles/views.py', 'r') as f:
            source = f.read()
        
        # Try to parse the AST
        tree = ast.parse(source)
        print("✓ Syntax is valid!")
        
        # Find the articles_feed function
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == 'articles_feed':
                print(f"✓ Found articles_feed function at line {node.lineno}")
                break
                
        # Check line 155 specifically
        lines = source.split('\n')
        if len(lines) >= 155:
            print(f"Line 155: '{lines[154]}'")
            print(f"Line 156: '{lines[155]}'")
            print(f"Line 157: '{lines[156]}'")
                
    except SyntaxError as e:
        print(f"✗ Syntax error: {e}")
        print(f"Line: {e.lineno}, Column: {e.offset}")
        print(f"Text: {e.text}")

if __name__ == '__main__':
    check_entire_file()