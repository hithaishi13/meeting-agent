import streamlit as st
import re

st.set_page_config(page_title="Meeting Agent", layout="wide")

st.markdown("<h1 style='text-align: center;'>🧠 Meeting → Action Agent</h1>", unsafe_allow_html=True)

st.markdown("### ✨ Turn meetings into actionable tasks instantly")

with st.container():
    st.markdown("### 📝 Enter Meeting Transcript")

    input_type = st.radio("Input Type", ["Manual Text", "Quick Example"])

    if input_type == "Quick Example":
        meeting_text = """Rahul will prepare the report by Friday.
Priya will fix login bugs by tomorrow.
We decided to launch next week."""
    else:
        meeting_text = st.text_area(
            "",
            height=250,
            placeholder="Paste your meeting notes here..."
        )
    
    if st.button("🔄 Clear"):
        st.session_state.clear()
        st.rerun()

def extract_tasks(text):
    tasks = []
    decisions = []

    sentences = text.split(".")

    for s in sentences:
        s = s.strip()

        # Detect decisions
        if "decided" in s.lower():
            decisions.append(s)

        # Detect tasks (very simple logic)
        match = re.match(r"(\w+) will (.+?) (?:by|on|within) (.+)", s, re.IGNORECASE)
        if match:
            owner = match.group(1)
            task = match.group(2)
            keyword = re.search(r"(by|on|within)", s, re.IGNORECASE).group()
            deadline = keyword + " " + match.group(3)

            tasks.append({
                "task": task,
                "owner": owner,
                "deadline": deadline
            })

    return decisions, tasks

def generate_followup(tasks):
    message = "Hi team,\n\nHere are the action items from today’s meeting:\n\n"

    for t in tasks:
        message += f"- {t['owner']} will {t['task']} by {t['deadline']}\n"

    message += "\nPlease make sure to complete them on time.\n\nThanks!"
    return message

if st.button("Generate Actions"):
    decisions, tasks = extract_tasks(meeting_text)
    st.session_state["tasks"] = tasks
    st.session_state["decisions"] = decisions

# 👇 ALWAYS SHOW DATA
tasks = st.session_state.get("tasks", [])
decisions = st.session_state.get("decisions", [])

if tasks:
    st.success(f"{len(tasks)} tasks identified")
    for i, t in enumerate(tasks):
        col1, col2 = st.columns([3,1])

        with col1:
            st.write(f"👉 {t['task']}")
            st.write(f"👤 Owner: {t['owner']}")
            st.write(f"⏰ Deadline: {t['deadline']}")

        with col2:
            status = st.selectbox(
                "Status",
                ["Pending", "In Progress", "Done"],
                key=f"status_{i}"
            )

        st.divider()
                # 📊 Progress tracking
    completed = sum(
        1 for i in range(len(tasks)) 
        if st.session_state.get(f"status_{i}") == "Done"
    )

    progress = completed / len(tasks) if tasks else 0

    st.markdown("### 📊 Progress")
    st.progress(progress)
    st.write(f"✅ {completed}/{len(tasks)} tasks completed")
        
else:
    st.write("No tasks found")
        
if tasks:
    st.markdown("### 📩 Follow-up Message")

    if st.button("Generate Follow-up", key="followup_btn"):
        msg = generate_followup(tasks)
        st.text_area("Message", msg, height=200)

        st.download_button(
                    label="📥 Download Message",
                    data=msg,
                    file_name="followup.txt",
                    mime="text/plain"
                )