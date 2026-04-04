import streamlit as st
import os
import sys

# Add the project root to sys.path so we can import backend components if needed
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the main app logic from frontend/app.py
# Since we want to use this as the entry point for Streamlit Cloud
from frontend.app import *
