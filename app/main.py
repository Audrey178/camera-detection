"""
DEPRECATED: Use app/server.py instead
"""
import warnings
warnings.warn("app/main.py is deprecated. Use app/server.py instead.", DeprecationWarning)

from app.server import main

if __name__ == "__main__":
    main()
        