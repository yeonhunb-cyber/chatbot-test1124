import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="야식 챗봇 🥢", page_icon="🍜")


def get_openai_client():
    """Create and return an OpenAI client using the API key from Streamlit secrets.

    The app expects the API key to be set in `.streamlit/secrets.toml` as
    `OPENAI_API_KEY`. No API key input UI is provided (per requirements).
    """
    api_key = None
    try:
        api_key = st.secrets.get("OPENAI_API_KEY")
    except Exception:
        api_key = None

    if not api_key:
        st.error(
            "OpenAI API key not found. 추가로 `.streamlit/secrets.toml`에 `OPENAI_API_KEY`를 설정해주세요."
        )
        st.stop()

    return OpenAI(api_key=api_key)


def init_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []


def reset_chat():
    st.session_state.messages = []


def build_messages_for_api():
    # System prompt defines the assistant behavior: 야식 추천과 대화 유지
    system_message = {
        "role": "system",
        "content": (
            "당신은 친절하고 창의적인 한국어 야식 추천 전문가입니다. 사용자의 취향, 예산, 식이 제한, 배달 가능 여부, 조리 능력 등을 고려해 "
            "다양한 야식 옵션을 제안하고, 필요한 경우 친절한 후속 질문을 통해 추천을 개선하세요. 답변은 한국어로 간결하고 대화형으로 작성하세요."
        ),
    }

    messages = [system_message]
    for m in st.session_state.messages:
        messages.append({"role": m["role"], "content": m["content"]})
    return messages


def query_openai(client, messages):
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.8,
            max_tokens=600,
        )

        # Try getting the assistant content from the response object.
        assistant_text = ""
        try:
            assistant_text = resp.choices[0].message.content
        except Exception:
            # Fallback for other response shapes
            try:
                assistant_text = resp.choices[0].message["content"]
            except Exception:
                assistant_text = str(resp)

        return assistant_text
    except Exception as e:
        return f"오류가 발생했습니다: {e}"


def main():
    st.title("🍽️ 야식 추천 챗봇")
    st.write("야식이 땡길 때, 간단한 질문만으로 맞춤형 야식을 추천해 줍니다. (API 키는 `.streamlit/secrets.toml`에서 읽습니다.)")

    client = get_openai_client()
    init_session()

    # Controls: reset
    cols = st.columns([1, 1, 2])
    with cols[0]:
        if st.button("대화 초기화"):
            reset_chat()
    with cols[1]:
        st.caption("모델: gpt-4o-mini")

    # Display existing messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"]) 

    # Chat input
    prompt = st.chat_input("야식 추천을 받고 싶으신가요? 원하시면 예: '매운 거 먹고 싶어', '혼자 먹을 소량 추천', '채식 위주로' 등)")
    if prompt:
        # Store and display user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Build messages and query OpenAI
        messages = build_messages_for_api()

        with st.chat_message("assistant"):
            placeholder = st.empty()
            placeholder.markdown("생각중입니다... 잠시만 기다려주세요.")

        assistant_reply = query_openai(client, messages)

        # Replace placeholder with assistant reply
        st.session_state.messages.append({"role": "assistant", "content": assistant_reply})
        # Re-render last assistant message
        with st.chat_message("assistant"):
            st.markdown(assistant_reply)


if __name__ == "__main__":
    main()
