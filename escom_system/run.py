import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Run the application
if __name__ == "__main__":
    from main import main
    main()