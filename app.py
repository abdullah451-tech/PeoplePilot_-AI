import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from search_engine import search_hr_documents
from tools.ticket_manager import (
    create_ticket,
    get_ticket,
    escalate_ticket,
    get_escalation
)


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="PeoplePilot AI",
    page_icon="🤖",
    layout="wide"
)



# =====================================================
# 1A. PEOPLEPILOT VISUAL THEME
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --pp-bg: #080d1c;
    --pp-panel: #111a32;
    --pp-panel-2: #172342;
    --pp-border: rgba(139, 157, 255, .18);
    --pp-purple: #7657f6;
    --pp-blue: #55b8ff;
    --pp-text: #f4f6ff;
    --pp-muted: #aab5d1;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background:
      radial-gradient(circle at 78% 4%, rgba(81, 76, 190, .18), transparent 28%),
      linear-gradient(135deg, #080d1c 0%, #0b1225 52%, #090e1d 100%);
    color: var(--pp-text);
}
[data-testid="stHeader"] {
    background: rgba(8, 13, 28, .82);
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101831 0%, #0c1429 100%);
    border-right: 1px solid var(--pp-border);
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #f4f6ff;
    letter-spacing: -.02em;
}
h1, h2, h3 {
    letter-spacing: -.035em;
    color: #f7f8ff;
}
p, label, .stCaption {
    color: var(--pp-muted);
}
div[data-testid="stForm"],
div[data-testid="stChatMessage"] {
    background: rgba(19, 29, 55, .72);
    border: 1px solid var(--pp-border);
    border-radius: 16px;
    padding: 14px;
}
.stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] {
    background: #111c37 !important;
    border: 1px solid rgba(145, 163, 255, .24) !important;
    border-radius: 10px !important;
    color: #f5f7ff !important;
}
.stButton button, .stFormSubmitButton button {
    background: linear-gradient(100deg, #6549ed, #397bdc);
    color: white;
    border: 0;
    border-radius: 10px;
    font-weight: 700;
    min-height: 2.7rem;
    transition: transform .15s ease, filter .15s ease;
}
.stButton button:hover, .stFormSubmitButton button:hover {
    filter: brightness(1.12);
    transform: translateY(-1px);
    color: white;
}
div[data-testid="stChatInput"] textarea {
    background: #121d38;
    border: 1px solid rgba(145, 163, 255, .28);
    border-radius: 14px;
}
hr {
    border-color: rgba(145, 163, 255, .16);
}
.pp-hero {
    position: relative;
    overflow: hidden;
    padding: 30px 32px;
    border: 1px solid rgba(132, 146, 255, .30);
    border-radius: 22px;
    background:
      radial-gradient(circle at 88% 22%, rgba(112, 86, 255, .30), transparent 28%),
      linear-gradient(115deg, #172451 0%, #171d49 52%, #111a36 100%);
    box-shadow: 0 18px 55px rgba(0,0,0,.22);
    margin: 4px 0 22px 0;
}
.pp-eyebrow {
    color: #9fcaff;
    font-size: .78rem;
    font-weight: 800;
    letter-spacing: .13em;
    text-transform: uppercase;
    margin-bottom: 10px;
}
.pp-hero h1 {
    font-size: clamp(1.8rem, 3vw, 2.65rem);
    line-height: 1.12;
    margin: 0 0 10px 0;
    color: #fff;
}
.pp-hero h1 span {
    background: linear-gradient(90deg, #8d7bff, #65c9ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.pp-hero p {
    font-size: 1.02rem;
    line-height: 1.6;
    max-width: 720px;
    margin: 0;
    color: #d0d9f4;
}
.pp-chip {
    display: inline-block;
    margin-top: 18px;
    margin-right: 8px;
    padding: 7px 12px;
    border: 1px solid rgba(177, 190, 255, .25);
    border-radius: 999px;
    background: rgba(255,255,255,.07);
    color: #e8edff;
    font-size: .78rem;
    font-weight: 600;
}
.pp-section-label {
    color: #aebbe0;
    font-size: .78rem;
    font-weight: 800;
    letter-spacing: .12em;
    text-transform: uppercase;
    margin: 4px 0 12px 2px;
}
.pp-feature {
    height: 100%;
    min-height: 116px;
    padding: 17px 18px;
    border: 1px solid var(--pp-border);
    border-radius: 16px;
    background: linear-gradient(145deg, rgba(24,37,70,.92), rgba(15,24,47,.92));
}
.pp-feature .icon {
    font-size: 1.35rem;
    margin-bottom: 8px;
}
.pp-feature strong {
    display: block;
    color: #f5f7ff;
    font-size: .98rem;
    margin-bottom: 4px;
}
.pp-feature small {
    color: #aab6d4;
    line-height: 1.45;
}
[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(24,37,70,.92), rgba(15,24,47,.92));
    border: 1px solid var(--pp-border);
    border-radius: 15px;
    padding: 14px 16px;
}
[data-testid="stAlert"] {
    border-radius: 12px;
}
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)



# =====================================================
# 2. LOAD GROQ API KEY
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Groq API key not found. Check your .env file.")
    st.stop()

client = Groq(api_key=api_key)


# =====================================================
# 3. SESSION STATE
# =====================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# =====================================================
# 4. HEADER / DASHBOARD HERO
# =====================================================

st.markdown("""
<div class="pp-hero">
  <div class="pp-eyebrow">YOUR WORKPLACE, SIMPLIFIED</div>
  <h1>Welcome to <span>PeoplePilot AI</span> 👋</h1>
  <p>Your AI-powered HR policy and employee support assistant.
  Get answers from your HR documents, submit support tickets,
  and follow up on requests — all in one place.</p>
  <div>
    <span class="pp-chip">✦ Document-grounded HR answers</span>
    <span class="pp-chip">＋ Employee support tickets</span>
    <span class="pp-chip">↗ HR escalation tracking</span>
  </div>
</div>
<div class="pp-section-label">YOUR HR SUPPORT WORKSPACE</div>
""", unsafe_allow_html=True)

feature_cols = st.columns(3)
feature_cards = [
    ("💬", "Ask the HR Assistant", "Get clear answers based on the available HR policy documents."),
    ("🎫", "Raise & track tickets", "Submit an employee support request and check its status."),
    ("🚨", "Escalate when needed", "Send an existing ticket for urgent HR attention and track it.")
]
for col, (icon, title, description) in zip(feature_cols, feature_cards):
    with col:
        st.markdown(
            f'<div class="pp-feature"><div class="icon">{icon}</div>'
            f'<strong>{title}</strong><small>{description}</small></div>',
            unsafe_allow_html=True
        )

st.divider()


# =====================================================
# 5. SIDEBAR
# =====================================================

with st.sidebar:

    st.header("🎫 HR Support")

    # -------------------------------------------------
    # CREATE HR TICKET
    # -------------------------------------------------

    st.subheader("Submit an HR Ticket")

    with st.form("ticket_form"):

        employee_name = st.text_input("Employee Name")

        employee_email = st.text_input("Employee Email")

        category = st.selectbox(
            "Issue Category",
            [
                "Leave Issue",
                "Payroll",
                "Attendance",
                "Onboarding",
                "Workplace Issue",
                "Benefits",
                "Other"
            ]
        )

        description = st.text_area(
            "Describe your issue",
            placeholder="Explain how HR can help you..."
        )

        submit_ticket = st.form_submit_button(
            "Submit HR Ticket",
            use_container_width=True
        )

    if submit_ticket:

        if not employee_name.strip():
            st.error("Please enter your name.")

        elif not employee_email.strip() or "@" not in employee_email:
            st.error("Please enter a valid email address.")

        elif not description.strip():
            st.error("Please describe your issue.")

        else:
            try:
                ticket = create_ticket(
                    employee_name.strip(),
                    employee_email.strip(),
                    category,
                    description.strip()
                )

                st.success("Ticket created successfully!")

                st.write("Your Ticket ID:")

                st.code(ticket["ticket_id"])

                st.info("Save this ID to track your ticket.")

            except Exception as error:
                st.error("Unable to create your ticket.")
                st.exception(error)

    st.divider()

    # -------------------------------------------------
    # TRACK HR TICKET
    # -------------------------------------------------

    st.subheader("🔎 Track Your Ticket")

    with st.form("track_ticket_form"):

        ticket_id_input = st.text_input(
            "Enter your ticket ID",
            placeholder="PP-XXXXXXXX"
        )

        check_ticket = st.form_submit_button(
            "Check Ticket Status",
            use_container_width=True
        )

    if check_ticket:

        if not ticket_id_input.strip():
            st.warning("Please enter a ticket ID.")

        else:
            try:
                ticket_details = get_ticket(
                    ticket_id_input.strip()
                )

                if ticket_details:

                    st.success("Ticket found!")

                    st.write(
                        "**Ticket ID:**",
                        ticket_details.get("ticket_id", "N/A")
                    )

                    st.write(
                        "**Employee:**",
                        ticket_details.get("employee_name", "N/A")
                    )

                    st.write(
                        "**Category:**",
                        ticket_details.get("category", "N/A")
                    )

                    st.write(
                        "**Status:**",
                        ticket_details.get("status", "N/A")
                    )

                    st.write(
                        "**Description:**",
                        ticket_details.get("description", "N/A")
                    )

                else:
                    st.warning("No ticket found with that ID.")

            except Exception as error:
                st.error("Unable to retrieve ticket.")
                st.exception(error)

    st.divider()

    # -------------------------------------------------
    # ESCALATE TICKET
    # -------------------------------------------------

    st.subheader("🚨 Escalate to HR")

    with st.form("escalation_form"):

        escalation_ticket_id = st.text_input(
            "Enter Ticket ID for escalation"
        )

        escalation_reason = st.text_area(
            "Reason for escalation",
            placeholder="Explain why urgent HR assistance is needed..."
        )

        submit_escalation = st.form_submit_button(
            "Escalate Ticket",
            use_container_width=True
        )

    if submit_escalation:

        if not escalation_ticket_id.strip():
            st.warning("Please enter a ticket ID.")

        elif not escalation_reason.strip():
            st.warning("Please enter an escalation reason.")

        else:
            try:
                ticket_details = get_ticket(
                    escalation_ticket_id.strip()
                )

                if ticket_details:

                    escalation = escalate_ticket(
                        ticket_details["ticket_id"],
                        escalation_reason.strip()
                    )

                    if escalation:

                        st.success("Ticket escalated successfully!")

                        st.write(
                            "**Escalation ID:**",
                            escalation.get("escalation_id", "N/A")
                        )

                        st.write(
                            "**Status:**",
                            escalation.get("status", "Pending HR Review")
                        )

                    else:
                        st.warning("Unable to escalate this ticket.")

                else:
                    st.warning("No ticket found with that ID.")

            except Exception as error:
                st.error("Unable to escalate ticket.")
                st.exception(error)

    st.divider()

    # -------------------------------------------------
    # TRACK ESCALATION
    # -------------------------------------------------

    st.subheader("📋 Track Escalation")

    with st.form("track_escalation_form"):

        escalation_lookup_id = st.text_input(
            "Enter ticket ID to check escalation"
        )

        check_escalation = st.form_submit_button(
            "Check Escalation",
            use_container_width=True
        )

    if check_escalation:

        if not escalation_lookup_id.strip():
            st.warning("Please enter a ticket ID.")

        else:
            try:
                escalation = get_escalation(
                    escalation_lookup_id.strip()
                )

                if escalation:

                    st.success("Escalation found!")

                    st.write(
                        "**Escalation ID:**",
                        escalation.get("escalation_id", "N/A")
                    )

                    st.write(
                        "**Ticket ID:**",
                        escalation.get("ticket_id", "N/A")
                    )

                    st.write(
                        "**Reason:**",
                        escalation.get("reason", "N/A")
                    )

                    st.write(
                        "**Status:**",
                        escalation.get("status", "N/A")
                    )

                    st.write(
                        "**Escalated At:**",
                        escalation.get("escalated_at", "N/A")
                    )

                else:
                    st.warning("No escalation found for this ticket.")

            except Exception as error:
                st.error("Unable to retrieve escalation.")
                st.exception(error)


# =====================================================
# 6. CHAT INTERFACE
# =====================================================

st.subheader("💬 Ask PeoplePilot AI")

st.caption(
    "Ask questions about leave, attendance, onboarding "
    "and other company HR policies."
)


# Display previous conversation

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# =====================================================
# 7. GENERATE HR ANSWER
# =====================================================

def ask_peoplepilot(question):

    results = search_hr_documents(question, top_k=3)

    if not results:
        return (
            "I could not find relevant information in the "
            "current HR policy documents. Please contact "
            "the HR team for confirmation."
        )

    context = "\n\n".join(
        result["text"] for result in results
    )

    prompt = f"""
You are PeoplePilot AI, an intelligent HR workplace assistant.

Answer employee questions using ONLY the HR policy context
provided below.

IMPORTANT RULES:

1. Do not invent company policies, benefits, or rules.
2. Do not make assumptions when information is missing.
3. If the answer is not covered by the documents, clearly
   say that the information is not available in the current
   HR policy documents.
4. Never claim an employee's request has been approved.
5. Explain policy information in simple, professional English.
6. If information is unavailable, advise the employee to
   contact the HR team for confirmation.
7. Distinguish between policy requirements and suggestions.
8. Do not present general suggestions as official company policy.

HR POLICY CONTEXT:

{context}

EMPLOYEE QUESTION:

{question}

Provide a clear and helpful answer.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


# =====================================================
# 8. CHAT INPUT AND RESPONSE
# =====================================================

question = st.chat_input("Ask your HR question...")

if question:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("PeoplePilot AI is thinking..."):

            try:

                answer = ask_peoplepilot(question)

                st.markdown(answer)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

            except Exception as error:

                st.error(
                    "Something went wrong while generating "
                    "your HR response."
                )

                st.exception(error)


# =====================================================
# 9. FOOTER
# =====================================================

st.divider()

st.caption(
    "PeoplePilot AI | Intelligent HR Support Assistant"
)