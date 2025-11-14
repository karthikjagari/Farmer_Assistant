"""
Netlify Functions entrypoint for Farmer Assistance Platform.
Wraps the Flask WSGI app using serverless-wsgi so it can run on AWS Lambda.
"""
import os
import sys

from serverless_wsgi import handle_request

# Ensure the project root is on the Python path so we can import `app`
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(CURRENT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import app  # noqa: E402  (import after path manipulation)


def handler(event, context):
    """
    AWS Lambda handler expected by Netlify Functions.
    """
    # Ensure Flask knows we're running in production on Netlify
    os.environ.setdefault("FLASK_ENV", "production")
    os.environ.setdefault("NETLIFY", "1")
    return handle_request(app, event, context)


