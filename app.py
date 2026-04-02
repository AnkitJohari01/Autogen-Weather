import streamlit as st
import asyncio
from weather import get_weather_response

# Configure the Streamlit page
st.set_page_config(
    page_title="AI Weather Assistant",
    page_icon="🌤️",
    layout="centered"
)

st.title("🌤️ AI Weather Assistant")
st.markdown("Ask me about the weather in any city! I use an AutoGen assistant to fetch real-time data.")

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("E.g., What is the weather like in Tokyo?"):
    # Display user message in chat message container
    st.chat_message("user").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display assistant response with a spinner
    with st.chat_message("assistant"):
        with st.spinner("Checking the weather..."):
            try:
                # We need to run the async function in a new event loop
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                response = loop.run_until_complete(get_weather_response(prompt))
            except Exception as e:
                response = f"An error occurred: {e}"
        
        st.markdown(response)
        
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})
