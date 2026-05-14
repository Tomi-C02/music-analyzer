import streamlit as st
import requests
from st_audiorec import st_audiorec

def call_lab(endpoint, audio_data):
    url = f"http://localhost:8080/{endpoint}/"
    files = {'uploaded_file': ('audio.wav', audio_data, 'audio/wav')}
    response = requests.post(url, files=files)
    return response.json()

st.title("Voice-Controlled Music Lab")

# Initialize the state so it remembers what it's doing
if "waiting_for_music" not in st.session_state:
    st.session_state.waiting_for_music = False

# Use your existing audio recorder component here
# (Assuming wav_audio_data comes from your recording component)
wav_audio_data = st_audiorec() 

if wav_audio_data is not None:
    if not st.session_state.waiting_for_music:
        # FLOW A: Command Mode
        with st.spinner("Processing Voice Command..."):
            res = call_lab('speech_to_text', wav_audio_data)
            command = res.get('text', '')
            
            if "record" in command:
                st.session_state.waiting_for_music = True
                st.success("Command Recognized: 'Record'. Please perform your music now!")
                st.info("The next recording you make will be analyzed for BPM and Key.")
            else:
                st.warning(f"Heard: '{command}'. Say 'Record' to start.")
    else:
        # FLOW B: Music Mode
        with st.spinner("Analyzing Guitar Performance..."):
            music_res = call_lab('process_music', wav_audio_data)
            if music_res.get('status') == 'success':
                col1, col2 = st.columns(2)
                col1.metric("Detected BPM", music_res['bpm'])
                col2.metric("Detected Key", music_res['key'])
                st.success("Analysis Complete!")
                # Reset state to listen for next command
                st.session_state.waiting_for_music = False 
            else:
                st.error("Could not analyze music. Try a shorter take.")

if st.button("Reset Lab"):
    st.session_state.waiting_for_music = False
    st.rerun()
