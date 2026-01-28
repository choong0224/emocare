import base64
import os
import time
from io import BytesIO
from typing import Optional, Tuple

import cv2
import requests
import streamlit as st
from PIL import Image


BACKEND_DEFAULT = os.getenv("BACKEND_URL", "http://localhost:5000")
FRAME_DELAY_SEC = 0.03
CHAT_SLA_SEC = 2.0
EMOTION_SLA_SEC = 1.5


@st.cache_resource
def get_capture(camera_id: int = 0) -> cv2.VideoCapture:
    return cv2.VideoCapture(camera_id)


def release_capture(camera_id: int) -> None:
    try:
        cap = get_capture(camera_id)
        if cap:
            cap.release()
    finally:
        get_capture.clear()


def encode_frame_b64(frame) -> Optional[str]:
    ok, buffer = cv2.imencode(".jpg", frame)
    if not ok:
        return None
    return base64.b64encode(buffer).decode("utf-8")


def image_to_b64(image: Image.Image) -> Optional[str]:
    buffer = BytesIO()
    image.save(buffer, format="JPEG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


@st.cache_resource
def get_requests_session() -> requests.Session:
    return requests.Session()


def post_face_emotion(backend_url: str, image_b64: str) -> Tuple[dict, float]:
    start_time = time.perf_counter()
    try:
        response = get_requests_session().post(
            f"{backend_url}/api/emotion/face",
            json={"image": image_b64},
            timeout=5,
        )
        if not response.ok:
            return {"error": f"HTTP {response.status_code}"}, (time.perf_counter() - start_time)
        return response.json(), (time.perf_counter() - start_time)
    except Exception as exc:
        return {"error": str(exc)}, (time.perf_counter() - start_time)


def post_chat(backend_url: str, message: str, face_b64: Optional[str]) -> Tuple[dict, float]:
    start_time = time.perf_counter()
    payload = {"message": message}
    if face_b64:
        payload["face_image"] = face_b64
    try:
        response = get_requests_session().post(
            f"{backend_url}/api/chat",
            json=payload,
            timeout=10,
        )
        if not response.ok:
            return {"error": f"HTTP {response.status_code}"}, (time.perf_counter() - start_time)
        return response.json(), (time.perf_counter() - start_time)
    except Exception as exc:
        return {"error": str(exc)}, (time.perf_counter() - start_time)


def post_speech_to_text(backend_url: str, audio_bytes: bytes, max_seconds: int = 3) -> Tuple[dict, float]:
    start_time = time.perf_counter()
    payload = {
        "audio_base64": base64.b64encode(audio_bytes).decode("utf-8"),
        "max_seconds": max_seconds,
    }
    try:
        response = get_requests_session().post(
            f"{backend_url}/api/speech/stt",
            json=payload,
            timeout=10,
        )
        if not response.ok:
            return {"error": f"HTTP {response.status_code}"}, (time.perf_counter() - start_time)
        return response.json(), (time.perf_counter() - start_time)
    except Exception as exc:
        return {"error": str(exc)}, (time.perf_counter() - start_time)


def post_text_to_speech(backend_url: str, text: str) -> Tuple[dict, float]:
    start_time = time.perf_counter()
    payload = {"text": text}
    try:
        response = get_requests_session().post(
            f"{backend_url}/api/speech/tts",
            json=payload,
            timeout=10,
        )
        if not response.ok:
            return {"error": f"HTTP {response.status_code}"}, (time.perf_counter() - start_time)
        return response.json(), (time.perf_counter() - start_time)
    except Exception as exc:
        return {"error": str(exc)}, (time.perf_counter() - start_time)


def _emotion_emoji(emotion: Optional[str]) -> str:
    mapping = {
        "happy": "🙂",
        "sad": "😢",
        "angry": "😠",
        "fear": "😨",
        "surprise": "😲",
        "disgust": "🤢",
        "neutral": "😐",
    }
    return mapping.get((emotion or "").lower(), "")


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        .app-header {
            padding: 0.75rem 1rem;
            border: 1px solid #e6e6e6;
            border-radius: 8px;
            background: #fafafa;
        }
        .app-title {
            font-size: 1.6rem;
            font-weight: 700;
            margin: 0;
        }
        .app-subtitle {
            color: #6b7280;
            font-size: 0.95rem;
            margin: 0.2rem 0 0 0;
        }
        .section-title {
            font-size: 1.05rem;
            font-weight: 600;
            margin-top: 1rem;
        }
        .subtle {
            color: #6b7280;
            font-size: 0.9rem;
        }
        .status-dot {
            height: 10px;
            width: 10px;
            border-radius: 50%;
            display: inline-block;
            margin-right: 6px;
        }
        .status-ok { background: #16a34a; }
        .status-warn { background: #f59e0b; }
        .status-off { background: #9ca3af; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_state() -> None:
    defaults = {
        "streaming": True,
        "latest_emotion": None,
        "latest_confidence": None,
        "face_detected": False,
        "latest_error": None,
        "last_analysis_ts": 0.0,
        "last_change_ts": None,
        "latest_frame_b64": None,
        "backend_url": BACKEND_DEFAULT,
        "camera_id": 0,
        "analysis_interval": 1.0,
        "last_face_ts": None,
        "last_no_face_ts": None,
        "consent_camera": False,
        "last_emotion_latency": None,
        "last_emotion_processing_ms": None,
        "last_chat_latency": None,
        "last_chat_processing_ms": None,
        "message_text": "",
        "voice_feedback": True,
        "last_voice_latency": None,
        "last_voice_processing_ms": None,
        "use_browser_camera": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_live_camera(container) -> None:
    with container:
        st.markdown("<div class='section-title'>Live Camera</div>", unsafe_allow_html=True)
        if not st.session_state.consent_camera:
            st.info("Camera analysis is disabled until consent is given in Settings.")
            return
        st.checkbox(
            "Use browser camera (recommended for cloud deployment)",
            key="use_browser_camera",
        )
        status_col, controls = st.columns([1, 3])
        with status_col:
            st.markdown("**Real-time Detection**")
            if st.session_state.streaming:
                st.markdown(
                    "<span class='status-dot status-ok'></span>Active",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    "<span class='status-dot status-off'></span>Paused",
                    unsafe_allow_html=True,
                )
        controls = controls.columns([1, 1, 2])
        with controls[0]:
            if st.button("Start", use_container_width=True):
                if st.session_state.consent_camera:
                    st.session_state.streaming = True
                    st.session_state.latest_error = None
                else:
                    st.session_state.latest_error = "Consent required to start camera."
        with controls[1]:
            if st.button("Stop", use_container_width=True):
                st.session_state.streaming = False
                release_capture(st.session_state.camera_id)

        cam_col, info_col = st.columns([2, 1])
        frame_slot = cam_col.empty()
        info_box = info_col.container()

    if st.session_state.streaming and not st.session_state.use_browser_camera:
        cap = get_capture(st.session_state.camera_id)
        if not cap or not cap.isOpened():
            st.session_state.latest_error = "Camera not accessible."
            st.session_state.streaming = False
            return

        ret, frame = cap.read()
        if not ret or frame is None:
            st.session_state.latest_error = "Failed to read camera frame."
        else:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_slot.image(frame_rgb, channels="RGB", use_container_width=True)

            now = time.time()
            if now - st.session_state.last_analysis_ts >= st.session_state.analysis_interval:
                b64 = encode_frame_b64(frame)
                if b64:
                    st.session_state.latest_frame_b64 = b64
                    result, latency_sec = post_face_emotion(st.session_state.backend_url, b64)
                    if result.get("success"):
                        emotion = result.get("emotion")
                        confidence = result.get("confidence")
                        face_detected = result.get("face_detected", False)

                        if emotion and emotion != st.session_state.latest_emotion:
                            st.session_state.last_change_ts = time.strftime("%H:%M:%S")

                        st.session_state.latest_emotion = emotion
                        st.session_state.latest_confidence = confidence
                        st.session_state.face_detected = face_detected
                        st.session_state.latest_error = None
                        st.session_state.last_emotion_latency = latency_sec
                        st.session_state.last_emotion_processing_ms = result.get("processing_ms")
                        now_str = time.strftime("%H:%M:%S")
                        if face_detected:
                            st.session_state.last_face_ts = now_str
                        else:
                            st.session_state.last_no_face_ts = now_str
                    else:
                        st.session_state.latest_error = result.get("error", "Emotion API error")
                        st.session_state.last_emotion_latency = latency_sec

                st.session_state.last_analysis_ts = now

        with info_box:
            st.markdown("**Emotion Status**")
            emotion_label = st.session_state.latest_emotion or "Unavailable"
            emotion_indicator = _emotion_emoji(st.session_state.latest_emotion)
            row1 = st.columns(2)
            row1[0].metric("Current Emotion", emotion_label)
            row1[1].metric(
                "Confidence",
                f"{st.session_state.latest_confidence:.2f}"
                if st.session_state.latest_confidence is not None
                else "—",
            )
            if emotion_indicator:
                st.caption(f"Indicator: {emotion_indicator}")

            row2 = st.columns(2)
            row2[0].metric("Face Detected", "Yes" if st.session_state.face_detected else "No")
            row2[1].metric("Last Change", st.session_state.last_change_ts or "—")

            if st.session_state.streaming and not st.session_state.face_detected:
                st.warning("No face detected. Check lighting or camera angle.")

            if st.session_state.latest_error:
                st.error(st.session_state.latest_error)

            st.markdown("**Performance**")
            row3 = st.columns(2)
            row3[0].metric(
                "Emotion Latency",
                f"{st.session_state.last_emotion_latency * 1000:.0f} ms"
                if st.session_state.last_emotion_latency is not None
                else "—",
            )
            row3[1].metric(
                "Server Processing",
                f"{st.session_state.last_emotion_processing_ms} ms"
                if st.session_state.last_emotion_processing_ms is not None
                else "—",
            )
            if (
                st.session_state.last_emotion_latency is not None
                and st.session_state.last_emotion_latency > EMOTION_SLA_SEC
            ):
                st.warning("Emotion detection exceeded 1.5s target.")
            st.caption(f"Update Interval: {st.session_state.analysis_interval:.1f}s")

    if st.session_state.streaming and not st.session_state.use_browser_camera:
        time.sleep(FRAME_DELAY_SEC)
        st.experimental_rerun()

    if st.session_state.streaming and st.session_state.use_browser_camera:
        snapshot = st.camera_input("Capture a frame for emotion analysis")
        if snapshot is not None:
            try:
                image = Image.open(snapshot)
                b64 = image_to_b64(image)
                if b64:
                    st.session_state.latest_frame_b64 = b64
                    result, latency_sec = post_face_emotion(
                        st.session_state.backend_url,
                        b64,
                    )
                    st.session_state.last_emotion_latency = latency_sec
                    st.session_state.last_emotion_processing_ms = result.get("processing_ms")
                    if result.get("success"):
                        st.session_state.latest_emotion = result.get("emotion")
                        st.session_state.latest_confidence = result.get("confidence")
                        st.session_state.face_detected = result.get("face_detected", False)
                        st.session_state.latest_error = None
                        now_str = time.strftime("%H:%M:%S")
                        if st.session_state.face_detected:
                            st.session_state.last_face_ts = now_str
                        else:
                            st.session_state.last_no_face_ts = now_str
                    else:
                        st.session_state.latest_error = result.get("error", "Emotion API error")
            except Exception as exc:
                st.session_state.latest_error = f"Camera capture failed: {exc}"


def render_chat_page() -> None:
    st.header("Chat")
    st.caption("Response target: <= 2 seconds.")
    st.markdown("**Message Input**")
    message = st.text_area(
        "Message",
        placeholder="Type your message...",
        key="message_text",
    )
    input_cols = st.columns([2, 1])
    with input_cols[0]:
        use_face = st.checkbox("Attach latest camera frame", value=True)
    with input_cols[1]:
        st.checkbox("Voice feedback (TTS)", key="voice_feedback")

    st.markdown("**Voice Input**")
    audio_bytes = None
    if hasattr(st, "audio_input"):
        audio_data = st.audio_input("Record (max 3s)")
        if audio_data is not None:
            audio_bytes = audio_data.read()
    else:
        audio_file = st.file_uploader("Upload audio (WAV/MP3)", type=["wav", "mp3"])
        if audio_file is not None:
            audio_bytes = audio_file.read()

    if audio_bytes:
        st.audio(audio_bytes)
        if st.button("Transcribe Voice", use_container_width=True):
            result, latency_sec = post_speech_to_text(st.session_state.backend_url, audio_bytes, max_seconds=3)
            st.session_state.last_voice_latency = latency_sec
            st.session_state.last_voice_processing_ms = result.get("processing_ms")
            if result.get("success"):
                st.session_state.message_text = result.get("text", "")
                st.success("Voice transcribed. You can edit the text before sending.")
            else:
                st.error(result.get("error", "Speech-to-text error"))
            if st.session_state.last_voice_latency is not None:
                st.caption(f"STT latency: {st.session_state.last_voice_latency * 1000:.0f} ms")
            if st.session_state.last_voice_processing_ms is not None:
                st.caption(f"Server processing: {st.session_state.last_voice_processing_ms} ms")

    if st.button("Send", use_container_width=True):
        if not message.strip():
            st.warning("Please enter a message.")
            return
        face_b64 = st.session_state.latest_frame_b64 if use_face else None
        result, latency_sec = post_chat(st.session_state.backend_url, message, face_b64)
        st.session_state.last_chat_latency = latency_sec
        st.session_state.last_chat_processing_ms = result.get("processing_ms")
        if result.get("success"):
            st.markdown("**Assistant Response**")
            reply_text = result.get("reply")
            st.success(reply_text)
            analysis = result.get("emotion_analysis", {})
            if analysis:
                st.json(analysis)
                emotion = analysis.get("combined_emotion")
                if emotion:
                    st.write(f"Emotion: {emotion} {_emotion_emoji(emotion)}")
            if st.session_state.voice_feedback and reply_text:
                tts_result, tts_latency = post_text_to_speech(
                    st.session_state.backend_url,
                    reply_text,
                )
                if tts_result.get("success") and tts_result.get("audio_data"):
                    audio_data = base64.b64decode(tts_result["audio_data"])
                    st.audio(audio_data, format=tts_result.get("content_type", "audio/mp3"))
                else:
                    st.error(tts_result.get("error", "TTS failed"))
                if tts_result.get("processing_ms") is not None:
                    st.caption(f"TTS processing: {tts_result.get('processing_ms')} ms")
                st.caption(f"TTS latency: {tts_latency * 1000:.0f} ms")
            if latency_sec > CHAT_SLA_SEC:
                st.warning("Chat response exceeded 2s target.")
        else:
            st.error(result.get("error", "Chat API error"))
        if st.session_state.last_chat_latency is not None:
            st.caption(f"Chat latency: {st.session_state.last_chat_latency * 1000:.0f} ms")
        if st.session_state.last_chat_processing_ms is not None:
            st.caption(f"Server processing: {st.session_state.last_chat_processing_ms} ms")


def render_emotion_page() -> None:
    st.header("Emotion Monitor")
    st.write("Live emotion updates based on the camera stream.")
    st.json(
        {
            "emotion": st.session_state.latest_emotion,
            "confidence": st.session_state.latest_confidence,
            "face_detected": st.session_state.face_detected,
            "last_change_time": st.session_state.last_change_ts,
            "last_face_time": st.session_state.last_face_ts,
            "last_no_face_time": st.session_state.last_no_face_ts,
        }
    )


def render_settings_page() -> None:
    st.header("Settings")
    st.markdown("**Privacy and Consent**")
    st.session_state.consent_camera = st.checkbox(
        "I consent to use camera for emotion analysis (data not stored).",
        value=st.session_state.consent_camera,
    )
    if not st.session_state.consent_camera and st.session_state.streaming:
        st.session_state.streaming = False
        release_capture(st.session_state.camera_id)
    st.markdown("**Connection**")
    st.session_state.backend_url = st.text_input(
        "Backend URL",
        value=st.session_state.backend_url,
    )
    st.markdown("**Camera**")
    st.session_state.camera_id = st.number_input(
        "Camera ID",
        min_value=0,
        max_value=4,
        value=int(st.session_state.camera_id),
        step=1,
    )
    st.markdown("**Performance**")
    st.session_state.analysis_interval = st.slider(
        "Emotion update interval (seconds)",
        min_value=0.2,
        max_value=3.0,
        value=float(st.session_state.analysis_interval),
        step=0.1,
    )


def main() -> None:
    st.set_page_config(page_title="EmoCare", layout="wide")
    init_state()
    apply_theme()

    st.markdown(
        """
        <div class="app-header">
            <div class="app-title">EmoCare</div>
            <div class="app-subtitle">Emotional-Aware Chatbot</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='subtle'>Real-time camera and emotion tracking across all pages.</div>",
        unsafe_allow_html=True,
    )

    camera_slot = st.container()
    st.divider()

    with st.sidebar:
        st.header("Navigation")
        page = st.radio(
            "Page",
            ["Chat", "Emotion Monitor", "Settings"],
            index=0,
        )
        st.divider()
        st.subheader("System Status")
        st.write("Camera:", "Active" if st.session_state.streaming else "Paused")
        st.write("Face Detected:", "Yes" if st.session_state.face_detected else "No")
        if st.session_state.latest_emotion:
            st.write("Emotion:", st.session_state.latest_emotion)
        st.divider()
        st.subheader("Privacy")
        st.caption("Camera frames are used for live analysis only and are not stored.")

    if page == "Chat":
        render_chat_page()
    elif page == "Emotion Monitor":
        render_emotion_page()
    else:
        render_settings_page()

    render_live_camera(camera_slot)


if __name__ == "__main__":
    main()