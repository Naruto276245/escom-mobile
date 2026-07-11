import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Run the application with PySide6
if __name__ == "__main__":
    # Override the import
    import builtins
    original_import = builtins.__import__
    
    def import_hook(name, *args, **kwargs):
        if name.startswith('PyQt6'):
            name = name.replace('PyQt6', 'PySide6')
        return original_import(name, *args, **kwargs)
    
    builtins.__import__ = import_hook
    
    from main import main
    main()