import streamlit as st

CSS = """<style>
:root, html, body, .stApp {color-scheme: light !important}
.stApp, [data-testid="stHeader"] {background:#F8FAFC !important; color:#334155}
[data-testid="stForm"], [data-testid="stPopoverBody"], [data-testid="stExpander"]
  {background:#FFFFFF !important; border-color:#E2E8F0 !important}
.bar {background:#EEF2FF !important; color:#1E1B4B !important; border:1px solid #E2E8F0}
.bar span {background:#4F46E5 !important; color:#FFFFFF}
.kpi {border-top:4px solid}
.kpi::before {display:inline-block; border-radius:20px; padding:2px 8px; margin-right:6px}
[data-testid="stColumn"]:nth-of-type(1) .kpi {border-top-color:#2563EB}
[data-testid="stColumn"]:nth-of-type(1) .kpi::before {content:"📄"; background:#EFF6FF}
[data-testid="stColumn"]:nth-of-type(2) .kpi {border-top-color:#D97706}
[data-testid="stColumn"]:nth-of-type(2) .kpi::before {content:"⚠️"; background:#FFFBEB}
[data-testid="stColumn"]:nth-of-type(3) .kpi {border-top-color:#059669}
[data-testid="stColumn"]:nth-of-type(3) .kpi::before {content:"✅"; background:#ECFDF5}
[data-testid="stColumn"]:nth-of-type(4) .kpi {border-top-color:#0D9488}
[data-testid="stColumn"]:nth-of-type(4) .kpi::before {content:"⬇️"; background:#F0FDFA}
[data-testid="stColumn"]:nth-of-type(5) .kpi {border-top-color:#E11D48}
[data-testid="stColumn"]:nth-of-type(5) .kpi::before {content:"⬆️"; background:#FFF1F2}
.head {background:#F1F5F9 !important; color:#334155 !important}
.st-key-grid > div:nth-child(odd) .cell, .st-key-grid > div:nth-child(odd) button
  {background:#FFFFFF}
.st-key-grid > div:nth-child(even) .cell, .st-key-grid > div:nth-child(even) button
  {background:#FAFBFD}
.st-key-grid [class*="st-key-pend_"] button {background:#FEF9C3 !important}
.st-key-grid [class*="st-key-ok_"] button {background:#DCFCE7 !important}
.st-key-grid [class*="st-key-del_"] button {background:#FFF1F2 !important}
</style>"""

def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)