import streamlit as st
import os
import base64
import hashlib
import fitz

from dotenv import load_dotenv
from groq import Groq

from database import (
    init_db,
    register_user,
    login_user,
    create_chat,
    get_chats,
    get_messages,
    add_message,
    rename_chat,
    get_chat_personality,
    set_chat_personality,
     delete_chat,
     get_user_statistics,
)

load_dotenv()

st.set_page_config(
    page_title="NISHANTH VIKAT",
    page_icon="🤖",
    layout="wide"
)

# =================================
# INITIALIZATION
# =================================

init_db()

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = None

if "active_chat_id" not in st.session_state:
    st.session_state.active_chat_id = None

if "confirm_delete_chat_id" not in st.session_state:
    st.session_state.confirm_delete_chat_id = None

if "file_context" not in st.session_state:
    st.session_state.file_context = {}

if "image_context" not in st.session_state:
    st.session_state.image_context = {}

if "processed_files" not in st.session_state:
    st.session_state.processed_files = set()

if "theme" not in st.session_state:
    st.session_state.theme = "Blue"


# =================================
# LOGIN AND REGISTRATION
# =================================

if st.session_state.user_id is None:

    st.title("NISHANTH VIKAT")
    st.caption("Your personal AI assistant")

    login_tab, register_tab = st.tabs(
        ["Login", "Create Account"]
    )

    with login_tab:

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button("Login")

            if login_button:

                user_id = login_user(
                    username.strip(),
                    password
                )

                if user_id is not None:

                    st.session_state.user_id = user_id
                    st.session_state.username = username.strip()
                    st.session_state.active_chat_id = None

                    st.rerun()

                else:
                    st.error("Incorrect username or password.")

    with register_tab:

        with st.form("register_form"):

            new_username = st.text_input("Choose a username")

            new_password = st.text_input(
                "Choose a password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            register_button = st.form_submit_button(
                "Create Account"
            )

            if register_button:

                if not new_username.strip():
                    st.error("Username cannot be empty.")

                elif len(new_password) < 8:
                    st.error("Password must be at least 8 characters.")

                elif new_password != confirm_password:
                    st.error("Passwords do not match.")

                else:

                    success = register_user(
                        new_username.strip(),
                        new_password
                    )

                    if success:
                        st.success("Account created! Please log in.")
                    else:
                        st.error("That username is already taken.")

    st.stop()


# =================================
# GROQ CONNECTION
# =================================

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("GROQ_API_KEY is missing from your .env file.")
    st.stop()

client = Groq(api_key=api_key)

CHAT_MODEL = "openai/gpt-oss-20b"
VISION_MODEL = "qwen/qwen3.8-27b"

user_id = st.session_state.user_id


# =================================
# THEME SETTINGS
# =================================

themes = {
    "Blue": {
        "primary": "#3B82F6",
        "background": "#0B1220",
        "secondary": "#172554",
        "text": "#FFFFFF"
    },

    "Red": {
        "primary": "#EF4444",
        "background": "#1A0808",
        "secondary": "#3B1111",
        "text": "#FFFFFF"
    },

    "Purple": {
        "primary": "#A855F7",
        "background": "#130B20",
        "secondary": "#2E1647",
        "text": "#FFFFFF"
    },

    "Black": {
        "primary": "#FFFFFF",
        "background": "#000000",
        "secondary": "#171717",
        "text": "#FFFFFF"
    },

    "White": {
        "primary": "#FFFFFF",
        "background": "#FFFFFF",
        "secondary": "#F0F2F6",
        "text": "#0051FF"
    }
}


# =================================
# SELECT CURRENT CHAT
# =================================

chats = get_chats(user_id)

chat_ids = [chat["id"] for chat in chats]

if st.session_state.active_chat_id not in chat_ids:

    if chats:
        st.session_state.active_chat_id = chats[0]["id"]

    else:
        st.session_state.active_chat_id = create_chat(user_id)

chat_id = st.session_state.active_chat_id


# =================================
# SIDEBAR
# =================================

with st.sidebar:

    st.divider()

    st.subheader("🧠 AI Personality")

    personalities = [
        "Intelligent",
        "Friendly",
        "Teacher",
        "Detective",
        "Programmer",
        "Custom"
    ]

    current_personality = get_chat_personality(
        chat_id,
        user_id
    )

    if current_personality not in personalities:
        current_personality = "Intelligent"

    selected_personality = st.selectbox(
        "Choose AI personality",
        personalities,
        index=personalities.index(current_personality),
        key=f"personality_{chat_id}"
    )
if selected_personality != current_personality:

    set_chat_personality(
        chat_id,
        user_id,
        selected_personality
    )

    st.rerun()
    

    custom_instructions = ""

    if selected_personality == "Custom":

        custom_instructions = st.text_area(
            "Write your AI's personality",
            placeholder="Example: Be a scientific researcher who explains everything with evidence..."
        )

    st.divider()

    st.subheader("🎨 Appearance")

    selected_theme = st.selectbox(
        "Choose your theme",
        ["Blue", "Red", "Purple", "Black", "White"],
        index=["Blue", "Red", "Purple", "Black", "White"].index(
            st.session_state.theme
        )
    )

    if selected_theme != st.session_state.theme:

        st.session_state.theme = selected_theme
        st.rerun()

    theme = themes[st.session_state.theme]

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {theme['background']};
            color: {theme['text']};
        }}

        [data-testid="stSidebar"] {{
            background-color: {theme['secondary']};
        }}

        [data-testid="stChatMessage"] {{
            border-radius: 12px;
        }}

        button[kind="primary"] {{
            background-color: {theme['primary']};
        }}
        </style>
        """,
        unsafe_allow_html=True
    )    
    set_chat_personality(
            chat_id,
            user_id,
            selected_personality
        )
    st.divider()

    st.subheader("📊 My AI Statistics")

    stats = get_user_statistics()

    st.metric("👥 Registered Users", stats["total_users"])
    st.metric("💬 Total Chats", stats["total_chats"])
    st.metric("⚡ Users with Chats", stats["active_users"])

   

    st.title("NISHANTH'S AI")

    st.write(f"Logged in as **{st.session_state.username}**")

    if st.button("＋ New Chat", use_container_width=True):

        st.session_state.active_chat_id = create_chat(user_id)

        st.rerun()

    st.divider()

    st.subheader("Your Chat History")

    chats = get_chats(user_id)

for chat in chats:

    col1, col2 = st.columns([5, 1])

    with col1:

        if st.button(
            chat["title"],
            key=f"chat_{chat['id']}",
            use_container_width=True
        ):

            st.session_state.active_chat_id = chat["id"]
            st.rerun()

    with col2:

        if st.button(
            "🗑️",
            key=f"delete_{chat['id']}",
            help="Delete this chat"
        ):

            st.session_state.confirm_delete_chat_id = chat["id"]
            st.rerun()

    if st.session_state.get("confirm_delete_chat_id") == chat["id"]:

        st.warning(f"Delete '{chat['title']}'?")

        confirm_col, cancel_col = st.columns(2)

        with confirm_col:

            if st.button("Yes, delete", key=f"yes_{chat['id']}"):

                success = delete_chat(chat["id"], user_id)

                if success:

                    st.session_state.file_context.pop(chat["id"], None)
                    st.session_state.image_context.pop(chat["id"], None)

                    st.session_state.processed_files = {
                        item for item in st.session_state.processed_files
                        if item[0] != chat["id"]
                    }

                    if st.session_state.active_chat_id == chat["id"]:
                        st.session_state.active_chat_id = None

                    st.session_state.confirm_delete_chat_id = None

                    st.rerun()

                else:
                    st.error("Could not delete this chat.")

        with cancel_col:

            if st.button("Cancel", key=f"no_{chat['id']}"):

                st.session_state.confirm_delete_chat_id = None
                st.rerun()

    


# =================================
# FILE ANALYSIS FUNCTIONS
# =================================

def analyze_image(file):

    image_bytes = file.getvalue()

    if len(image_bytes) > 5 * 1024 * 1024:
        raise ValueError("Image must be smaller than 5 MB.")

    mime_type = file.type

    if mime_type not in ["image/jpeg", "image/png"]:
        raise ValueError("Unsupported image format.")

    encoded_image = base64.b64encode(
        image_bytes
    ).decode("utf-8")

    response = client.chat.completions.create(
        model=VISION_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "Analyze this image carefully. "
                            "Describe its contents, important "
                            "details, visible text and observations. "
                            "Do not invent details."
                        )
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": (
                                f"data:{mime_type};base64,"
                                f"{encoded_image}"
                            )
                        }
                    }
                ]
            }
        ],
        temperature=0.3,
        max_completion_tokens=2048
    )

    return (
        response.choices[0].message.content,
        encoded_image,
        mime_type
    )


def analyze_pdf(file):

    pdf_bytes = file.getvalue()

    if len(pdf_bytes) > 15 * 1024 * 1024:
        raise ValueError("PDF must be smaller than 15 MB.")

    pdf = fitz.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    if len(pdf) > 100:
        pdf.close()
        raise ValueError("PDF cannot exceed 100 pages.")

    extracted_text = ""

    for page in pdf:
        extracted_text += page.get_text() + "\n"

        if len(extracted_text) >= 20000:
            break

    pdf.close()

    if not extracted_text.strip():

        return (
            "This PDF has no extractable text. "
            "It may be a scanned document. "
            "OCR support can be added later."
        )

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a document analysis assistant. "
                    "Analyze documents accurately."
                )
            },
            {
                "role": "user",
                "content": (
                    "Analyze this PDF. Provide a useful summary, "
                    "important points and key details.\n\n"
                    + extracted_text
                )
            }
        ],
        temperature=0.3,
        max_completion_tokens=3000
    )

    summary = response.choices[0].message.content

    return (
        "PDF CONTENT:\n"
        + extracted_text
        + "\n\nPDF SUMMARY:\n"
        + summary
    )


# =================================
# FILE UPLOAD SYSTEM
# =================================

if chat_id not in st.session_state.file_context:
    st.session_state.file_context[chat_id] = []

if chat_id not in st.session_state.image_context:
    st.session_state.image_context[chat_id] = []

st.divider()

st.subheader("📎 Upload Files")

uploaded_files = st.file_uploader(
    "Upload images or PDFs",
    type=["png", "jpg", "jpeg", "pdf"],
    accept_multiple_files=True,
    key=f"files_{chat_id}"
)

if uploaded_files:

    for file in uploaded_files:

        file_bytes = file.getvalue()

        file_hash = hashlib.sha256(
            file_bytes
        ).hexdigest()

        unique_id = (chat_id, file_hash)

        if unique_id not in st.session_state.processed_files:

            with st.spinner(f"Analyzing {file.name}..."):

                try:

                    if file.type == "application/pdf":

                        result = analyze_pdf(file)

                        st.session_state.file_context[chat_id].append(
                            f"FILE: {file.name}\n{result}"
                        )

                    elif file.type in ["image/jpeg", "image/png"]:

                        result, encoded_image, mime_type = analyze_image(file)

                        st.session_state.file_context[chat_id].append(
                            f"IMAGE: {file.name}\nANALYSIS:\n{result}"
                        )

                        st.session_state.image_context[chat_id].append({
                            "name": file.name,
                            "data": encoded_image,
                            "mime_type": mime_type
                        })

                    else:
                        raise ValueError("Unsupported file type.")

                    st.session_state.processed_files.add(unique_id)

                    st.success(f"Successfully analyzed: {file.name}")

                except Exception as error:

                    st.error(
                        f"Could not analyze {file.name}: {error}"
                    )

if st.session_state.file_context[chat_id]:

    with st.expander("📂 Analyzed Files", expanded=False):

        for item in st.session_state.file_context[chat_id]:
            st.markdown(item[:1000] + ("..." if len(item) > 1000 else ""))


# =================================
# DISPLAY CHAT HISTORY
# =================================

messages = get_messages(chat_id, user_id)

for message in messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# =================================
# AI PERSONALITIES
# =================================

PERSONALITY_PROMPTS = {

    "Intelligent": """
You are an intelligent AI assistant.
Be analytical, logical, accurate and thoughtful.
Explain complex topics clearly.
Consider different possibilities before answering.
""",

    "Friendly": """
You are a friendly AI assistant.
Be warm, conversational and approachable.
Use natural language.
""",

    "Teacher": """
You are an excellent teacher.
Explain concepts step by step.
Use simple examples and make difficult topics understandable.
""",

    "Detective": """
You are an observant detective-style AI assistant.
Pay attention to details.
Examine evidence carefully.
Identify inconsistencies.
Never present guesses as proven facts.
""",

    "Programmer": """
You are an expert programming assistant.
Write clean, efficient and understandable code.
Explain technical concepts.
Help debug errors.
""",

    "Custom": """
You are an AI assistant.
Follow the user's custom personality instructions.
"""
}


SYSTEM_PROMPT = PERSONALITY_PROMPTS.get(
    selected_personality,
    PERSONALITY_PROMPTS["Intelligent"]
)

if selected_personality == "Custom" and custom_instructions.strip():

    SYSTEM_PROMPT += (
        "\nCustom instructions:\n"
        + custom_instructions
    )


# Add uploaded file information

file_context = st.session_state.file_context.get(
    chat_id, []
)

if file_context:

    SYSTEM_PROMPT += (
        "\n\nThe user uploaded these files. "
        "Use their contents and analysis to answer "
        "questions accurately. Do not invent information.\n\n"
        + "\n\n".join(file_context)
    )


# =================================
# CHAT WITH YOUR AI
# =================================

if prompt := st.chat_input("Message My AI..."):

    add_message(
        chat_id,
        user_id,
        "user",
        prompt
    )

    if not messages:
        rename_chat(
            chat_id,
            user_id,
            prompt[:35]
        )

    with st.chat_message("user"):
        st.markdown(prompt)

    history = get_messages(chat_id, user_id)

    recent_history = history[-40:]

    chat_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    chat_messages.extend([
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in recent_history
    ])

    # Attach images to the latest user question.
    # Groq supports up to 3 images per request for this model.

    active_images = st.session_state.image_context.get(
        chat_id, []
    )[-3:]

    use_vision = bool(active_images)

    if use_vision:

        image_content = [
            {
                "type": "text",
                "text": prompt
            }
        ]

        for img in active_images:

            image_content.append({
                "type": "image_url",
                "image_url": {
                    "url": (
                        f"data:{img['mime_type']};base64,"
                        f"{img['data']}"
                    )
                }
            })

        chat_messages[-1]["content"] = image_content

    model = VISION_MODEL if use_vision else CHAT_MODEL

    with st.chat_message("assistant"):

        try:

            stream = client.chat.completions.create(
                model=model,
                messages=chat_messages,
                temperature=0.7,
                max_completion_tokens=4096,
                stream=True
            )

            def generate_response():

                for chunk in stream:

                    content = chunk.choices[0].delta.content

                    if content:
                        yield content

            answer = st.write_stream(
                generate_response()
            )

            add_message(
                chat_id,
                user_id,
                "assistant",
                answer
            )

        except Exception as error:

            st.error(f"AI Error: {error}")