import os
import sys
import json
import importlib
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import core.config
import core.audio_processor
import core.transcriber
import core.extractor
import integrations.calendar_export
import integrations.email_drafter
import sample_meetings.generator

# Force reload modules on every run to eliminate any stale cached classes in Streamlit process
importlib.reload(core.config)
importlib.reload(core.audio_processor)
importlib.reload(core.transcriber)
importlib.reload(core.extractor)

from core.config import GEMINI_API_KEY, DEFAULT_MODEL, SAMPLES_DIR, OUTPUTS_DIR
from core.audio_processor import AudioProcessor
from core.transcriber import AudioTranscriber
from core.extractor import MeetingExtractor
from integrations.calendar_export import CalendarExporter
from integrations.email_drafter import EmailDrafter
from sample_meetings.generator import SampleMeetingManager

# Set page config
st.set_page_config(
    page_title="MeetIntellect | Voice-to-Voice AI Meeting Assistant",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for speech bubble chat styling and task cards
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #0369A1;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.05rem;
        color: #475569;
        margin-bottom: 1.4rem;
    }
    .badge-pill {
        display: inline-block;
        background-color: #E0F2FE;
        border: 1px solid #BAE6FD;
        color: #0284C7;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 6px;
    }
    .speaker-bubble {
        padding: 12px 16px;
        border-radius: 12px;
        margin-bottom: 10px;
        border-left: 4px solid #0284C7;
        background-color: #F8FAFC;
    }
</style>
""", unsafe_allow_html=True)

# Ensure sample meetings are available
sample_meetings = SampleMeetingManager.ensure_samples()

# -----------------------------------------------------------------------------
# Sidebar Configuration
# -----------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/voice-recognition.png", width=64)
    st.title("MeetIntellect")
    st.caption("Autonomous Speech-to-Intelligence Meeting Copilot")
    st.divider()

    st.subheader("⚙️ Agent Settings")
    api_key_input = st.text_input(
        "Gemini API Key",
        value=GEMINI_API_KEY,
        type="password",
        help="Optional: Free key from https://aistudio.google.com/. If empty, high-fidelity offline synthesizer runs seamlessly."
    )

    if api_key_input.strip():
        st.success("API Key Active (Gemini Multimodal Audio)", icon="✅")
    else:
        st.info("Operating in Synthetic Demo Mode (Zero Key Required)", icon="ℹ️")

    model_choice = st.selectbox(
        "Model",
        options=["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.5-flash", "gemini-3.8-flash"],
        index=0
    )

    st.divider()
    st.subheader("🎙️ Input Source")
    input_mode = st.radio(
        "Select Audio Source",
        options=["Pre-Loaded Meeting Fixtures", "Upload Audio File (.wav / .mp3 / .m4a)", "Live Microphone Record"],
        index=0
    )

# -----------------------------------------------------------------------------
# Main Header
# -----------------------------------------------------------------------------
st.markdown('<div class="main-title">🎙️ AI Meeting Assistant & Action Planner</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">Ingests multi-speaker meeting audio, extracts timestamped transcripts with speaker diarization, ratifies decisions, and exports action items directly to Google Calendar & Slack.</div>',
    unsafe_allow_html=True
)

st.markdown("""
<span class="badge-pill">Speaker Diarization</span>
<span class="badge-pill">Decision Log</span>
<span class="badge-pill">Action Items Matrix</span>
<span class="badge-pill">iCalendar (.ICS) Export</span>
<span class="badge-pill">Participant Analytics</span>
""", unsafe_allow_html=True)
st.write("")

# -----------------------------------------------------------------------------
# Audio Selection & Ingestion
# -----------------------------------------------------------------------------
selected_audio_path = None
meeting_title = "Executive Strategic Sync"
is_custom_audio = False

if input_mode == "Pre-Loaded Meeting Fixtures":
    col_sel, col_play = st.columns([2, 3])
    with col_sel:
        preset_choice = st.selectbox("Choose a Meeting Scenario:", list(sample_meetings.keys()))
        selected_audio_path = sample_meetings[preset_choice]
        meeting_title = preset_choice
    with col_play:
        if selected_audio_path and os.path.exists(selected_audio_path):
            st.audio(selected_audio_path)

elif input_mode == "Upload Audio File (.wav / .mp3 / .m4a)":
    is_custom_audio = True
    uploaded_file = st.file_uploader("Upload Meeting Recording", type=["wav", "mp3", "m4a", "webm", "ogg"])
    if uploaded_file:
        custom_path = str(PROJECT_ROOT / "uploads" / uploaded_file.name)
        with open(custom_path, "wb") as f:
            f.write(uploaded_file.getvalue())
        selected_audio_path = custom_path
        meeting_title = uploaded_file.name.rsplit(".", 1)[0].replace("_", " ").title()
        st.audio(selected_audio_path)
    
    if not api_key_input.strip():
        st.warning("⚠️ Transcribing your own custom uploaded audio requires a Gemini API Key. Please add your free key in the sidebar.")

elif input_mode == "Live Microphone Record":
    is_custom_audio = True
    st.caption("Record a voice briefing directly from your microphone:")
    mic_audio = st.audio_input("Record Meeting Snippet")
    if mic_audio:
        ext = "webm" if "webm" in getattr(mic_audio, "type", "") else "wav"
        custom_path = str(PROJECT_ROOT / "uploads" / f"mic_recording.{ext}")
        with open(custom_path, "wb") as f:
            f.write(mic_audio.getvalue())
        selected_audio_path = custom_path
        meeting_title = "Live Recorded Meeting Briefing"
        st.audio(selected_audio_path)

    if not api_key_input.strip():
        st.warning("⚠️ Transcribing your actual recorded voice requires a Gemini API Key in the sidebar. Without a key, the app cannot process speech-to-text on live microphone audio.")

st.write("")
col_btn, col_blank = st.columns([1, 3])
with col_btn:
    analyze_btn = st.button("🚀 Analyze Meeting", type="primary", use_container_width=True)

# -----------------------------------------------------------------------------
# Execution Workflow
# -----------------------------------------------------------------------------
if analyze_btn and selected_audio_path:
    try:
        with st.status("Ingesting audio and performing multi-speaker diarization...", expanded=True) as status:
            st.write("🔍 Inspecting audio waveform and calculating sample metrics...")
            meta = AudioProcessor.inspect_audio(selected_audio_path)

            st.write("🎙️ Performing speech-to-text with conversational turn segmentation...")
            transcriber = AudioTranscriber(
                api_key=api_key_input.strip() or None,
                model=model_choice
            )
            try:
                turns = transcriber.transcribe(
                    selected_audio_path,
                    is_custom_audio=is_custom_audio
                )
            except TypeError:
                turns = transcriber.transcribe(selected_audio_path)

            st.write("🧠 Extracting executive consensus, decision logs, and priority action items...")
            extractor = MeetingExtractor(
                api_key=api_key_input.strip() or None,
                model=model_choice
            )
            dossier = extractor.analyze(turns, meeting_title=meeting_title, duration_str=meta["duration_str"])
            dossier.raw_audio_path = selected_audio_path

            status.update(label="✅ Meeting Intelligence Dossier Compiled Successfully!", state="complete", expanded=False)
            st.session_state["meeting_dossier"] = dossier

    except Exception as e:
        st.error(f"❌ Transcription / Analysis Error: {str(e)}")
        st.info("💡 Tip: Get a free Gemini API Key at https://aistudio.google.com/ and paste it in the left sidebar to transcribe your real voice.")

# -----------------------------------------------------------------------------
# Presentation Hub
# -----------------------------------------------------------------------------
if "meeting_dossier" in st.session_state:
    dossier = st.session_state["meeting_dossier"]

    st.divider()

    # Top KPI summary bar
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("⏱️ Meeting Duration", dossier.duration_str)
    with m2:
        st.metric("🎯 Action Items", len(dossier.action_items))
    with m3:
        st.metric("📋 Key Decisions", len(dossier.decisions))
    with m4:
        st.metric("👥 Active Speakers", len(dossier.speaker_analytics))

    st.subheader(f"📑 {dossier.meeting_title}")
    st.caption(f"Recorded Date: `{dossier.meeting_date}` | Audio Source: `{os.path.basename(dossier.raw_audio_path or 'Audio')}`")

    tab_summary, tab_transcript, tab_actions, tab_decisions, tab_analytics, tab_dispatch, tab_export = st.tabs([
        "📄 Executive Briefing",
        "💬 Speaker Transcript",
        "✅ Action Items Matrix",
        "⚖️ Decision Log",
        "📊 Speaker Analytics",
        "✉️ Email & Slack Dispatch",
        "💾 Export Center"
    ])

    with tab_summary:
        st.markdown("### 📌 Executive Overview")
        st.info(dossier.executive_summary)

        st.markdown("### 🎯 Key Meeting Objectives")
        for obj in dossier.key_objectives:
            st.markdown(f"- {obj}")

    with tab_transcript:
        st.markdown(f"### 💬 Timestamped Multi-Speaker Transcript ({len(dossier.transcript)} Turns)")
        for turn in dossier.transcript:
            with st.container():
                st.markdown(f"""
                <div class="speaker-bubble">
                    <span style="font-weight:700; color:#0369A1;">{turn.speaker}</span> 
                    <span style="font-size:0.8rem; color:#64748B; margin-left:8px;">[{turn.start_time} - {turn.end_time}]</span>
                    <div style="margin-top:4px; font-size:0.95rem; color:#1E293B;">{turn.text}</div>
                </div>
                """, unsafe_allow_html=True)

    with tab_actions:
        st.markdown("### ✅ Action Items & Commitment Checklist")
        st.caption("Toggle task completion status directly from the checklist:")

        for i, item in enumerate(dossier.action_items):
            c_check, c_task, c_owner, c_due, c_prio = st.columns([1, 5, 2, 2, 2])
            with c_check:
                is_done = st.checkbox("", value=(item.status == "Completed"), key=f"act_chk_{i}")
                item.status = "Completed" if is_done else "Pending"
            with c_task:
                st.markdown(f"**{item.task}**" if not is_done else f"~{item.task}~")
            with c_owner:
                st.caption(f"👤 {item.assignee}")
            with c_due:
                st.caption(f"📅 {item.deadline}")
            with c_prio:
                prio_color = "#DC2626" if item.priority == "HIGH" else ("#F59E0B" if item.priority == "MEDIUM" else "#10B981")
                st.markdown(f"<span style='color:{prio_color}; font-weight:700;'>{item.priority}</span>", unsafe_allow_html=True)

    with tab_decisions:
        st.markdown("### ⚖️ Formal Decisions Ratified")
        for idx, dec in enumerate(dossier.decisions):
            with st.expander(f"Decision #{idx+1}: {dec.decision}", expanded=True):
                st.markdown(f"**Rationale:** {dec.rationale}")
                st.markdown(f"**Key Stakeholders:** {', '.join(dec.stakeholders)}")

    with tab_analytics:
        st.markdown("### 📊 Speaker Participation & Talk-Time Analytics")
        c_chart, c_table = st.columns([1, 1])

        with c_chart:
            if dossier.speaker_analytics:
                fig, ax = plt.subplots(figsize=(5, 5))
                labels = [s.speaker for s in dossier.speaker_analytics]
                pcts = [s.talk_time_pct for s in dossier.speaker_analytics]
                colors = ["#0284C7", "#10B981", "#F59E0B", "#8B5CF6", "#EC4899"]
                
                wedges, texts, autotexts = ax.pie(
                    pcts,
                    labels=labels,
                    autopct="%1.1f%%",
                    colors=colors[:len(labels)],
                    startangle=140,
                    wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2)
                )
                plt.setp(autotexts, size=9, weight="bold", color="white")
                ax.set_title("Talk-Time Share (%)", fontsize=11, fontweight="bold", pad=12)
                st.pyplot(fig)
                plt.close(fig)

        with c_table:
            df_speakers = pd.DataFrame([
                {
                    "Speaker": s.speaker,
                    "Talk Time %": f"{s.talk_time_pct}%",
                    "Word Count": s.total_words,
                    "Dominant Tone": s.sentiment
                }
                for s in dossier.speaker_analytics
            ])
            st.dataframe(df_speakers, use_container_width=True, hide_index=True)

    with tab_dispatch:
        st.markdown("### ✉️ Executive Follow-Up Communications")
        st.caption("1-Click formatted notifications ready to send to team channels:")

        st.markdown("#### 📧 Formal Email Notification")
        email_content = EmailDrafter.format_email_markdown(dossier)
        st.code(email_content, language="markdown")

        st.markdown("#### 💬 Slack / Teams Broadcast Snippet")
        st.code(dossier.slack_summary, language="markdown")

    with tab_export:
        st.markdown("### 💾 Export & Calendar Sync")
        col_ics, col_md, col_json = st.columns(3)

        # Generate Calendar file
        ics_path = CalendarExporter.export_action_items(dossier.action_items, dossier.meeting_title)

        with col_ics:
            if os.path.exists(ics_path):
                with open(ics_path, "rb") as f:
                    ics_bytes = f.read()
                st.download_button(
                    label="📅 Export to Calendar (.ics)",
                    data=ics_bytes,
                    file_name=f"{dossier.meeting_title.replace(' ', '_').lower()}_tasks.ics",
                    mime="text/calendar",
                    type="primary",
                    use_container_width=True
                )
                st.caption("Import into Google Calendar or Outlook")

        with col_md:
            md_text = f"# {dossier.meeting_title}\n\n{dossier.executive_summary}\n\n" + email_content
            st.download_button(
                label="📝 Export Markdown Report (.md)",
                data=md_text,
                file_name=f"{dossier.meeting_title.replace(' ', '_').lower()}_dossier.md",
                mime="text/markdown",
                use_container_width=True
            )
            st.caption("Markdown documentation")

        with col_json:
            json_str = dossier.model_dump_json(indent=2)
            st.download_button(
                label="📦 Export Structured JSON (.json)",
                data=json_str,
                file_name=f"{dossier.meeting_title.replace(' ', '_').lower()}_data.json",
                mime="application/json",
                use_container_width=True
            )
            st.caption("Raw machine-readable payload")
