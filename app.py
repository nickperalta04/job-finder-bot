"""
Job Finder Bot - Gradio Interface
Entry point for the application.
"""

import gradio as gr
from agent import JobFinderAgent
import json
import os
from datetime import datetime

# Initialize the agent
agent = JobFinderAgent()

def chat(message, history):
    """Process a chat message and return the response."""
    try:
        response = agent.run(message, history)
    except Exception as e:
        response = f"Sorry, I ran into an error: {str(e)}. Please try again."
    
    # Log conversation
    log_conversation(message, response)
    
    return response

def log_conversation(user_msg, bot_msg):
    """Save conversation turns to a JSONL log file."""
    os.makedirs("logs", exist_ok=True)
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "user": user_msg,
        "assistant": bot_msg
    }
    with open("logs/conversations.jsonl", "a") as f:
        f.write(json.dumps(log_entry) + "\n")

# --- Gradio UI ---
with gr.Blocks(
    css="""
    /* ── Root & background ── */
    body, .gradio-container {
        background: #0a0f1e !important;
        color: #e2e8f0 !important;
    }
    .gradio-container { max-width: 900px !important; margin: 0 auto; padding: 20px; }

    /* ── Header ── */
    .header-box {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f2044 100%);
        border: 1px solid #1e40af44;
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 20px;
        position: relative;
        overflow: hidden;
    }
    .header-box::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 300px;
        height: 300px;
        background: radial-gradient(circle, #3b82f620 0%, transparent 70%);
        pointer-events: none;
    }
    .header-title {
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #60a5fa, #a78bfa, #60a5fa);
        background-size: 200%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: shimmer 3s infinite;
        margin: 0 0 6px 0;
        letter-spacing: -0.5px;
    }
    @keyframes shimmer { 0%,100% { background-position: 0% } 50% { background-position: 100% } }
    .header-sub {
        color: #94a3b8;
        font-size: 0.95rem;
        margin: 0;
    }
    .badge-row { display: flex; gap: 8px; margin-top: 14px; flex-wrap: wrap; }
    .badge {
        background: #1e40af22;
        border: 1px solid #3b82f640;
        color: #93c5fd;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.3px;
    }

    /* ── Chatbot ── */
    .chatbot-wrap .wrap { background: #0f172a !important; border: 1px solid #1e293b !important; border-radius: 14px !important; }
    .message.user { background: #1e3a5f !important; border-radius: 12px 12px 4px 12px !important; }
    .message.bot  { background: #1e293b !important; border-radius: 12px 12px 12px 4px !important; }
    .message { padding: 12px 16px !important; font-size: 0.93rem !important; line-height: 1.6 !important; }

    /* ── Input row ── */
    .input-row { display: flex; gap: 10px; align-items: flex-end; }
    .input-row textarea {
        background: #1e293b !important;
        border: 1px solid #334155 !important;
        color: #e2e8f0 !important;
        border-radius: 12px !important;
        font-size: 0.93rem !important;
        resize: none !important;
    }
    .input-row textarea:focus { border-color: #3b82f6 !important; box-shadow: 0 0 0 3px #3b82f620 !important; }
    button#send-btn {
        background: linear-gradient(135deg, #2563eb, #1d4ed8) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 22px !important;
        font-weight: 600 !important;
        cursor: pointer !important;
        transition: all 0.2s !important;
    }
    button#send-btn:hover { background: linear-gradient(135deg, #3b82f6, #2563eb) !important; transform: translateY(-1px); }

    /* ── Sidebar cards ── */
    .sidebar-card {
        background: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 14px;
    }
    .sidebar-card h4 { color: #60a5fa; font-size: 0.8rem; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; margin: 0 0 10px 0; }
    .sidebar-card p, .sidebar-card li { color: #94a3b8; font-size: 0.82rem; line-height: 1.6; }
    .sidebar-card ul { padding-left: 16px; margin: 0; }
    .example-btn { width: 100%; margin-bottom: 6px !important; font-size: 0.8rem !important; }
    .status-dot { display: inline-block; width: 7px; height: 7px; background: #22c55e; border-radius: 50%; margin-right: 6px; animation: pulse 2s infinite; }
    @keyframes pulse { 0%,100% { opacity: 1 } 50% { opacity: 0.4 } }

    /* ── File upload ── */
    .upload-area { border: 2px dashed #334155 !important; border-radius: 12px !important; background: #0f172a !important; color: #64748b !important; }
    .upload-area:hover { border-color: #3b82f6 !important; }

    /* ── Clear btn ── */
    button#clear-btn {
        background: transparent !important;
        border: 1px solid #334155 !important;
        color: #64748b !important;
        border-radius: 10px !important;
        font-size: 0.8rem !important;
    }
    button#clear-btn:hover { border-color: #ef4444 !important; color: #ef4444 !important; }
    """,
    title="Job Finder Bot"
) as demo:

    # ── Header ──
    gr.HTML("""
    <div class="header-box">
        <h1 class="header-title">🔭 Job Finder Bot</h1>
        <p class="header-sub">Your AI-powered job search assistant — powered by Gemini + LangChain</p>
        <div class="badge-row">
            <span class="badge">🔍 Live Job Search</span>
            <span class="badge">📄 Resume Analysis</span>
            <span class="badge">🎯 Criteria Matching</span>
            <span class="badge">💾 Session Logging</span>
        </div>
    </div>
    """)

    with gr.Row():
        # ── Main chat column ──
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(
                label="",
                height=500,
                show_label=False,
                elem_classes=["chatbot-wrap"],
                avatar_images=(None, "https://api.dicebear.com/7.x/bottts/svg?seed=jobbot"),
            )
            with gr.Row(elem_classes=["input-row"]):
                msg = gr.Textbox(
                    placeholder='e.g. "Find me entry-level data analyst jobs in Seattle" ...',
                    show_label=False,
                    lines=1,
                    max_lines=4,
                    scale=5,
                )
                send_btn = gr.Button("Send ➤", elem_id="send-btn", scale=1)

            clear_btn = gr.Button("🗑 Clear conversation", elem_id="clear-btn", size="sm")

        # ── Sidebar ──
        with gr.Column(scale=1):
            gr.HTML('<div class="sidebar-card"><h4>⚡ Status</h4><p><span class="status-dot"></span>Bot is online</p></div>')

            gr.HTML("""
            <div class="sidebar-card">
                <h4>🧭 Try asking</h4>
                <ul>
                    <li>Find remote software jobs</li>
                    <li>Search data analyst roles in Austin</li>
                    <li>Does my resume match this job?</li>
                    <li>Show jobs paying $60k+</li>
                    <li>Find entry-level sales positions</li>
                    <li>Update my criteria</li>
                </ul>
            </div>
            """)

            resume_file = gr.File(
                label="📄 Upload Resume (PDF)",
                file_types=[".pdf"],
                elem_classes=["upload-area"],
            )

            gr.HTML("""
            <div class="sidebar-card">
                <h4>🛠 Tools available</h4>
                <ul>
                    <li>Job Search (Adzuna API)</li>
                    <li>Resume RAG (your PDF)</li>
                    <li>Criteria Filter</li>
                    <li>Job Saver (CSV log)</li>
                </ul>
            </div>
            """)

    # ── Wire up events ──
    def respond(user_message, history):
        history = history or []
        history.append((user_message, None))
        response = chat(user_message, history[:-1])
        history[-1] = (user_message, response)
        return "", history

    def load_resume(file):
        if file is None:
            return
        agent.load_resume(file.name)

    msg.submit(respond, [msg, chatbot], [msg, chatbot])
    send_btn.click(respond, [msg, chatbot], [msg, chatbot])
    clear_btn.click(lambda: ([], ""), outputs=[chatbot, msg])
    resume_file.change(load_resume, inputs=[resume_file])

if __name__ == "__main__":
    demo.launch(
    share=False,
    show_error=True,
    theme=gr.themes.Base(
        primary_hue="blue",
        secondary_hue="slate",
        neutral_hue="slate",
        font=gr.themes.GoogleFont("Inter"),
    )
)
