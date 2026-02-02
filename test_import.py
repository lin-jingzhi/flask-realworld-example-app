#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test importing the articles views module."""
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from conduit.articles import views
    print("✓ Successfully imported articles.views")
except SyntaxError as e:
    print(f"✗ Syntax error: {e}")
    print(f"Line: {e.lineno}, Text: {e.text}")
except Exception as e:
    print(f"✗ Import error: {e}")
    import traceback
    traceback.print_exc()