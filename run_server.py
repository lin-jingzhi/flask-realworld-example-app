#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Simple server startup script."""
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from conduit.app import create_app
from conduit.settings import DevConfig

if __name__ == '__main__':
    app = create_app(DevConfig)
    app.run(host='0.0.0.0', port=5000, debug=True)