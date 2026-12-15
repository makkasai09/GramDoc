"""
wsgi.py - Production WSGI entrypoint for Render / Railway / Gunicorn.
"""

from app import create_app

app = create_app()
