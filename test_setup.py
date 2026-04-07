print("Testing Python setup...")
import sys
print(f"Python version: {sys.version}")
print(f"Python executable: {sys.executable}")

# Test core imports
try:
    import pydantic
    print(f"✓ Pydantic: {pydantic.__version__}")
except ImportError as e:
    print(f"✗ Pydantic: {e}")

try:
    import fastapi
    print(f"✓ FastAPI: {fastapi.__version__}")
except ImportError as e:
    print(f"✗ FastAPI: {e}")

try:
    import langchain
    print(f"✓ LangChain: {langchain.__version__}")
except ImportError as e:
    print(f"✗ LangChain: {e}")

print("\nCurrent directory:", sys.path[0])
