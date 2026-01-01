try:
    import graphiti_core
    print("graphiti-core is installed!")
    from graphiti_core import Graphiti
    print("Graphiti class is available.")
except ImportError as e:
    print(f"Error: {e}")
