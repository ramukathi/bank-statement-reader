from pathlib import Path

def change(path, old, new):
    file = Path(path)
    code = file.read_text(encoding="utf-8")
    if new in code:
        print("Already done:", path)
    elif old in code:
        file.write_text(code.replace(old, new), encoding="utf-8")
        print("Updated:", path)
    else:
        print("NOT FOUND in", path, "->", old)

change("app.py", "state = st.session_state\n",
       "from utils.theme import apply_theme\napply_theme()\nstate = st.session_state\n")
change("utils/exporter.py", '"Corrected"', '"Cleaned_Statement"')
change("utils/preprocessor.py", "1500", "1600")