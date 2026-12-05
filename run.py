"""Start the screen translator:  .venv\Scripts\python run.py"""
from st.config import ROOT  # noqa: F401  (sets model cache folders on D: before any model library loads)
from st.app import main

if __name__ == "__main__":
    main()
