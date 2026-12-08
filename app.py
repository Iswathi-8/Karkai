import streamlit as st
import anthropic
from pypdf import PdfReader

st.set_page_config(page_title="StudyBuddy", page_icon="📚", layout="wide")
MODEL = "claude-haiku-5-5"
OWNER = "iswathi.t7880@gmail.com"

# ---------- login (verified by Google, so nobody can just type the owner's email) ----------
if not st.user.is_logged_in:
    st.title("StudyBuddy")
    st.write("Turn your lectures into notes and practice tests.")
    st.button("Sign in with Google", on_click=st.login)
    st.stop()

email = (st.user.get("email") or "").lower()
premium = email == OWNER and st.user.get("email_verified") is True

s = st.session_state
for key, default in {"source": "", "notes": "", "test": "", "chat": []}.items():
    s.setdefault(key, default)

client = anthropic.Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])


def ask(prompt=None, system="You are a patient, accurate study tutor.", messages=None):
    try:
        reply = client.messages.create(
            model=MODEL, max_tokens=4000, system=system,
            messages=messages or [{"role": "user", "content": prompt}])
        return "".join(b.text for b in reply.content if b.type == "text")
    except anthropic.APIError as e:
        st.error(f"AI request failed: {e}")
        st.stop()


def read_file(f):
    if f.name.lower().endswith(".pdf"):
        return "\n".join(p.extract_text() or "" for p in PdfReader(f).pages)
    return f.read().decode("utf-8", errors="ignore")


with st.sidebar:
    st.write(f"Signed in as {email}")
    st.write("Plan: Premium (owner)" if premium else "Plan: Free")
    st.button("Sign out", on_click=st.logout)

st.title("StudyBuddy")
notes_tab, test_tab, buddy_tab, extra_tab = st.tabs(
    ["Notes", "Mock test", "AI buddy", "Premium tools"])

with notes_tab:
    f = st.file_uploader("Lecture PDF or video transcript (.txt)", type=["pdf", "txt"])
    styles = {"Simplified": "Write simplified notes in easy language."}
    if premium:
        styles["Detailed (text only)"] = "Write detailed notes without diagrams or mindmaps."
        styles["Detailed with visuals"] = ("Write detailed notes. Bold the important topics. "
                                           "Add text diagrams and a mindmap in code blocks.")
    style = st.selectbox("Note type", list(styles))
    if st.button("Create notes", disabled=f is None):
        text = read_file(f)[:60000]
        if not text.strip():
            st.warning("No text found. Scanned PDFs are not supported yet.")
        else:
            s.source = text
            with st.spinner("Writing notes..."):
                s.notes = ask(f"{styles[style]} Use only this material:\n\n{text}")
            s.test = ""
    if s.notes:
        s.notes = st.text_area("Edit your notes", s.notes, height=400)
        st.markdown(s.notes)
        if premium:
            st.download_button("Download notes", s.notes, "notes.md")

with test_tab:
    blueprint = st.text_area("Question paper blueprint (optional)",
                             placeholder="Part A: 5 x 2 marks, Part B: 2 x 10 marks")
    pyq = st.file_uploader("Previous year paper (optional)", type=["pdf", "txt"])
    if st.button("Create mock test", disabled=not s.notes):
        past = read_file(pyq)[:20000] if pyq else "Not provided"
        with st.spinner("Setting your paper..."):
            s.test = ask(f"Create a mock test from these notes. Follow the blueprint exactly if given. "
                         f"Use the past paper to judge style and frequent topics. Put the answer key "
                         f"after a line containing only ===.\nBlueprint: {blueprint or 'none'}\n"
                         f"Past paper: {past}\nNotes: {s.notes}")
    if s.test:
        questions, _, answers = s.test.partition("\n===")
        st.markdown(questions)
        with st.expander("Show answers"):
            st.markdown(answers or "No separate answer key. Create the test again.")
    elif not s.notes:
        st.info("Create notes first.")

with buddy_tab:
    for m in s.chat:
        st.chat_message(m["role"]).markdown(m["content"])
    if q := st.chat_input("Ask a doubt"):
        s.chat.append({"role": "user", "content": q})
        st.chat_message("user").markdown(q)
        system = f"You are a friendly study buddy. Explain simply. Student's notes:\n{s.notes or s.source[:20000]}"
        answer = ask(system=system, messages=s.chat[-10:])
        s.chat.append({"role": "assistant", "content": answer})
        st.chat_message("assistant").markdown(answer)

with extra_tab:
    if not premium:
        st.info("Flashcards, mindmaps, study planner and important questions are Premium features.")
    else:
        tool = st.selectbox("Tool", ["Flashcards", "Mindmap", "Study planner", "Important questions"])
        details = st.text_area("Exam timetable and portions (planner), or your major (questions)")
        if st.button("Generate"):
            tasks = {
                "Flashcards": f"Make 15 question and answer flashcards from:\n{s.notes}",
                "Mindmap": f"Make a text-tree mindmap in a code block from:\n{s.notes}",
                "Study planner": f"Make a day-by-day study plan for:\n{details}",
                "Important questions": f"List likely important questions for: {details}\nNotes:\n{s.notes}",
            }
            needs_notes = tool in ("Flashcards", "Mindmap")
            if (needs_notes and not s.notes) or (tool == "Study planner" and not details):
                st.warning("Add notes or exam details first.")
            else:
                result = ask(tasks[tool])
                st.markdown(result)
                st.download_button("Download", result, "study.md")
