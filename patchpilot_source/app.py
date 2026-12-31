import os, json, re, difflib
import streamlit as st
from openai import OpenAI
st.set_page_config(page_title="PatchPilot", page_icon="🛠️", layout="wide")
st.title("🛠️ PatchPilot")
st.caption("A test-first coding agent: understand a bug, propose a patch, and verify it safely.")
with st.sidebar:
    st.subheader("Model configuration")
    api_key=st.text_input("Nebius API key",value=os.getenv("NEBIUS_API_KEY",""),type="password")
    base_url=st.text_input("Token Factory API URL",value=os.getenv("NEBIUS_BASE_URL","https://api.tokenfactory.nebius.com/v1"))
    model=st.text_input("Model",value=os.getenv("NEBIUS_MODEL","nvidia/nemotron-3-super-120b-a12b"))
    st.caption("NVIDIA Nemotron via Nebius Token Factory")
samples={"Python: off-by-one":"def average(nums):\n    return sum(nums) / (len(nums) - 1)\n\nprint(average([2, 4, 6]))", "Python: broken lookup":"def find_user(users, user_id):\n    for user in users:\n        if user['id'] = user_id:\n            return user\n    return None", "JavaScript: null access":"function displayName(user) {\n  return user.profile.name.toUpperCase();\n}\nconsole.log(displayName(null));"}
a,b=st.columns(2)
with a: task=st.text_area("What should the code do?","Fix the bug while preserving intended behavior. Add a concise explanation and relevant tests.",height=90)
with b:
    choice=st.selectbox("Load an example",["Custom"]+list(samples))
    lang_options=["python","javascript","typescript","java","cpp","html","css","sql"]
    language=st.selectbox("Source language",lang_options,index=1 if choice.startswith("JavaScript") else 0)
code=st.text_area("Code to inspect",samples.get(choice,"def add(a, b):\n    return a - b"),height=250)
run=st.button("Analyze, patch & test",type="primary",use_container_width=True)
SYSTEM="You are PatchPilot, a cautious senior engineer. Respond ONLY valid JSON with keys summary, findings (array), fixed_code (complete replacement), tests (array of objects name/code/expected; Python unittest-compatible where appropriate), test_command. Never claim tests ran. Preserve behavior and avoid unrelated changes. For non-Python set tests to []."
def parse(s):
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", (s or "").strip(), flags=re.I)
    try:
        result = json.loads(s)
    except json.JSONDecodeError as exc:
        match = re.search(r"\{.*\}", s, re.S)
        if not match:
            raise ValueError("The model did not return valid JSON.") from exc
        result = json.loads(match.group(0))
    if not isinstance(result, dict):
        raise ValueError("The model response must be a JSON object.")
    if not isinstance(result.get("fixed_code"), str):
        raise ValueError("The model response is missing fixed_code.")
    if not isinstance(result.get("findings", []), list) or not isinstance(result.get("tests", []), list):
        raise ValueError("The model returned invalid findings or tests.")
    return result
if run:
    if not api_key: st.error("Add a Nebius API key in the sidebar or set NEBIUS_API_KEY.")
    elif not code.strip(): st.warning("Paste code first.")
    else:
        try:
            c=OpenAI(api_key=api_key,base_url=base_url)
            with st.spinner("Nemotron is reviewing the code…"):
                r=c.chat.completions.create(model=model,temperature=.2,messages=[{"role":"system","content":SYSTEM},{"role":"user","content":f"Request:\n{task}\nSource language: {language}\n\nSource code:\n{code}"}])
            st.session_state.result=parse(r.choices[0].message.content); st.session_state.original=code; st.session_state.language=language
        except Exception as e: st.error(f"Request failed: {e}")
if "result" in st.session_state:
    d=st.session_state.result; st.divider(); st.subheader("Agent review"); st.write(d.get("summary",""))
    for x in d.get("findings",[]): st.markdown("- "+x)
    original=st.session_state.original; fixed=d.get("fixed_code",""); language=st.session_state.get("language","python")
    t1,t2,t3=st.tabs(["Patch","Tests","Diff"])
    with t1:
        st.code(fixed,language=language); st.download_button("Download patched code",fixed,file_name="patched_code."+{"python":"py","javascript":"js","typescript":"ts","java":"java","cpp":"cpp","html":"html","css":"css","sql":"sql"}.get(language,"txt"))
    with t2:
        tests=d.get("tests",[])
        if tests:
            for x in tests:
                st.markdown(f"**{x.get('name','Test')}** — expected: `{x.get('expected','')}`"); st.code(x.get("code",""),language=language)
        else: st.info("No executable tests generated for this language.")
        st.caption("Suggested command: "+d.get("test_command","Review and run tests in your own environment."))
        st.warning("For safety, generated code is never executed in this app. Review and test it in your own sandbox.")
    with t3:
        st.code("\n".join(difflib.unified_diff(original.splitlines(),fixed.splitlines(),fromfile="before",tofile="after",lineterm="")) or "No textual changes",language="diff")
st.divider(); st.caption("Model output can be wrong. Review every patch; this app does not execute generated code.")
