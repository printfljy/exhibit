import streamlit as st
import json
import os
import base64
from PIL import Image
from io import BytesIO

DATA_FILE = "apps.json"
CATEGORIES = ["학습용", "과학 및 공학", "일상생활", "취미", "게임"]

st.set_page_config(
    page_title="바이브 코딩 온라인 전시관",
    page_icon="🎨",
    layout="wide"
)

st.markdown("""
<style>
body, .stApp {
    background-color: white;
    color: black;
}

h1, h2, h3, p, label, div {
    color: black;
}

.stButton > button {
    background-color: #d8c7ff;
    color: black;
    border: none;
    border-radius: 12px;
    padding: 0.6rem 1.2rem;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #c3a9ff;
    color: black;
}

.app-card {
    border: 1px solid #eeeeee;
    border-radius: 16px;
    padding: 12px;
    margin-bottom: 20px;
    box-shadow: 0 3px 10px rgba(0,0,0,0.08);
    text-align: center;
}

.caption-text {
    font-size: 0.85rem;
    color: #555555;
}
</style>
""", unsafe_allow_html=True)


def load_apps():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_apps(apps):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(apps, f, ensure_ascii=False, indent=2)


def image_to_base64(uploaded_file):
    image = Image.open(uploaded_file).convert("RGB")
    image = image.resize((500, 500))

    buffer = BytesIO()
    image.save(buffer, format="JPEG")
    img_bytes = buffer.getvalue()

    return base64.b64encode(img_bytes).decode()


def show_home():
    st.markdown("<br><br>", unsafe_allow_html=True)

    st.markdown(
        """
        <h1 style='text-align:center;'>🎨 바이브 코딩 온라인 전시관</h1>
        <p style='text-align:center; font-size:1.2rem;'>
        내가 만든 웹앱을 소개하고, 친구들이 만든 멋진 웹앱도 구경해 보세요! 🚀
        </p>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])

    with col2:
        if st.button("📤 업로드하기", use_container_width=True):
            st.session_state.page = "upload"
            st.rerun()

    with col4:
        if st.button("👀 둘러보기", use_container_width=True):
            st.session_state.page = "browse"
            st.rerun()


def home_button():
    if st.button("🏠 홈으로"):
        st.session_state.page = "home"
        st.rerun()


def show_upload():
    home_button()

    st.title("📤 웹앱 업로드하기")
    st.write("내가 만든 웹앱을 전시관에 등록해 보세요! 친구들이 구경할 수 있어요 😊")

    with st.form("upload_form"):
        app_name = st.text_input("앱 이름 입력")
        st.caption("✨ 내가 만든 웹앱의 이름을 입력하세요.")

        app_link = st.text_input("링크 입력")
        st.caption("🔗 Streamlit으로 배포한 웹앱 링크를 입력하세요.")

        app_image = st.file_uploader("대표 사진 첨부", type=["png", "jpg", "jpeg"])
        st.caption("🖼️ 웹앱을 대표하는 사진을 첨부하세요. 자동으로 정사각형으로 맞춰집니다.")

        category = st.selectbox("카테고리 선택", CATEGORIES)
        st.caption("📁 내 웹앱에 가장 잘 어울리는 카테고리를 골라 주세요.")

        caption = st.text_area("캡션 입력")
        st.caption("💬 내가 만든 앱에 대한 간단한 설명을 입력하세요.")

        creator = st.text_input("제작자 입력")
        st.caption("👩‍💻 제작자 이름 또는 팀 이름을 입력하세요.")

        submitted = st.form_submit_button("업로드 완료!")

        if submitted:
            if not app_name or not app_link or not app_image or not caption or not creator:
                st.error("⚠️ 모든 항목을 입력해 주세요!")
            else:
                apps = load_apps()

                new_app = {
                    "name": app_name,
                    "link": app_link,
                    "image": image_to_base64(app_image),
                    "category": category,
                    "caption": caption,
                    "creator": creator
                }

                apps.append(new_app)
                save_apps(apps)

                st.success("🎉 업로드가 완료되었습니다!")


def show_browse():
    home_button()

    st.title("👀 웹앱 둘러보기")
    st.write("카테고리별로 친구들이 만든 웹앱을 구경해 보세요! 🌟")

    apps = load_apps()

    tabs = st.tabs(CATEGORIES)

    for i, category in enumerate(CATEGORIES):
        with tabs[i]:
            category_apps = [app for app in apps if app["category"] == category]

            if not category_apps:
                st.info("아직 이 카테고리에 등록된 웹앱이 없어요. 첫 번째로 업로드해 보세요! 😊")
            else:
                for row_start in range(0, len(category_apps), 5):
                    cols = st.columns(5)

                    for col, app in zip(cols, category_apps[row_start:row_start + 5]):
                        with col:
                            st.markdown("<div class='app-card'>", unsafe_allow_html=True)

                            image_html = f"""
                            <a href="{app['link']}" target="_blank">
                                <img src="data:image/jpeg;base64,{app['image']}"
                                     style="width:100%; border-radius:12px;">
                            </a>
                            """
                            st.markdown(image_html, unsafe_allow_html=True)

                            st.markdown(f"### {app['name']}")
                            st.markdown(f"👤 **{app['creator']}**")
                            st.markdown(
                                f"<p class='caption-text'>{app['caption']}</p>",
                                unsafe_allow_html=True
                            )

                            st.markdown("</div>", unsafe_allow_html=True)


if "page" not in st.session_state:
    st.session_state.page = "home"

if st.session_state.page == "home":
    show_home()
elif st.session_state.page == "upload":
    show_upload()
elif st.session_state.page == "browse":
    show_browse()
