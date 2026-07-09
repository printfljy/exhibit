import streamlit as st
import uuid
from PIL import Image
from io import BytesIO
from supabase import create_client

CATEGORIES = ["학습용", "과학 및 공학", "일상생활", "취미", "게임"]
BROWSE_TABS = CATEGORIES + ["좋아요"]
BUCKET_NAME = "app-images"

st.set_page_config(
    page_title="바이브 코딩 온라인 전시관",
    page_icon="🎨",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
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
.like-button > button {
    background-color: white;
    color: #777777;
    border: none;
    padding: 0;
    font-size: 0.9rem;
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


@st.cache_resource
def init_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


supabase = init_supabase()


if "page" not in st.session_state:
    st.session_state.page = "home"

if "liked_apps" not in st.session_state:
    st.session_state.liked_apps = set()


def load_apps():
    response = (
        supabase
        .table("apps")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )
    return response.data


def upload_image(uploaded_file):
    image = Image.open(uploaded_file).convert("RGB")

    width, height = image.size
    min_size = min(width, height)

    left = (width - min_size) // 2
    top = (height - min_size) // 2
    right = left + min_size
    bottom = top + min_size

    image = image.crop((left, top, right, bottom))
    image = image.resize((500, 500))

    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=85)
    image_bytes = buffer.getvalue()

    file_name = f"{uuid.uuid4()}.jpg"

    supabase.storage.from_(BUCKET_NAME).upload(
        file_name,
        image_bytes,
        {"content-type": "image/jpeg"}
    )

    return supabase.storage.from_(BUCKET_NAME).get_public_url(file_name)


def save_app(app_name, app_link, app_image, category, caption, creator):
    image_url = upload_image(app_image)

    new_app = {
        "name": app_name,
        "link": app_link,
        "image_url": image_url,
        "category": category,
        "caption": caption,
        "creator": creator,
        "likes": 0
    }

    supabase.table("apps").insert(new_app).execute()


def toggle_like(app):
    app_id = app["id"]
    current_likes = app.get("likes") or 0

    if app_id in st.session_state.liked_apps:
        st.session_state.liked_apps.remove(app_id)
        new_likes = max(current_likes - 1, 0)
    else:
        st.session_state.liked_apps.add(app_id)
        new_likes = current_likes + 1

    supabase.table("apps").update({"likes": new_likes}).eq("id", app_id).execute()
    st.rerun()


def sort_apps(apps, sort_option):
    if sort_option == "최신순":
        return sorted(apps, key=lambda x: x.get("created_at", ""), reverse=True)

    if sort_option == "오래된 순":
        return sorted(apps, key=lambda x: x.get("created_at", ""))

    if sort_option == "좋아요 순":
        return sorted(
            apps,
            key=lambda x: (x.get("likes") or 0, x.get("created_at", "")),
            reverse=True
        )

    return apps


def filter_apps(apps, keyword):
    keyword = keyword.strip().lower()

    if not keyword:
        return apps

    return [
        app for app in apps
        if keyword in app.get("name", "").lower()
        or keyword in app.get("creator", "").lower()
    ]


def home_button():
    if st.button("🏠 홈으로"):
        st.session_state.page = "home"
        st.rerun()


def show_home():
    st.markdown("<br><br>", unsafe_allow_html=True)

    st.markdown("""
    <h1 style='text-align:center;'>🎨 바이브 코딩 온라인 전시관</h1>
    <p style='text-align:center; font-size:1.2rem;'>
    내가 만든 웹앱을 소개하고, 친구들이 만든 멋진 웹앱도 구경해 보세요! 🚀
    </p>
    """, unsafe_allow_html=True)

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
                try:
                    save_app(app_name, app_link, app_image, category, caption, creator)
                    st.success("🎉 업로드가 완료되었습니다! 둘러보기에서 확인해 보세요.")
                except Exception as e:
                    st.error("업로드 중 문제가 발생했습니다.")
                    st.code(str(e))


def show_app_card(app, key_prefix):
    st.markdown("<div class='app-card'>", unsafe_allow_html=True)

    image_html = f"""
    <a href="{app['link']}" target="_blank">
        <img src="{app['image_url']}"
             style="
                width:100%;
                aspect-ratio:1/1;
                object-fit:cover;
                border-radius:12px;
             ">
    </a>
    """
    st.markdown(image_html, unsafe_allow_html=True)

    st.markdown(f"### {app['name']}")
    st.markdown(f"👤 **{app['creator']}**")
    st.markdown(f"<p class='caption-text'>{app['caption']}</p>", unsafe_allow_html=True)

    app_id = app["id"]
    likes = app.get("likes") or 0
    is_liked = app_id in st.session_state.liked_apps

    heart = "❤️" if is_liked else "♡"
    like_text = f"{heart} 좋아요 {likes}" if likes > 0 else f"{heart} 좋아요"

    if st.button(like_text, key=f"{key_prefix}_like_{app_id}"):
        toggle_like(app)

    st.markdown("</div>", unsafe_allow_html=True)


def show_browse():
    home_button()

    st.title("👀 웹앱 둘러보기")
    st.write("카테고리별로 친구들이 만든 웹앱을 구경해 보세요! 🌟")

    try:
        apps = load_apps()
    except Exception as e:
        st.error("데이터를 불러오는 중 문제가 발생했습니다.")
        st.code(str(e))
        return

    search_keyword = st.text_input(
        "🔍 검색",
        placeholder="앱 제목 또는 제작자 이름을 입력하세요. 예: 가위"
    )
    st.caption("제목이나 제작자 이름에 검색어가 포함되어 있으면 결과에 표시됩니다 😊")

    tabs = st.tabs(BROWSE_TABS)

    for i, tab_name in enumerate(BROWSE_TABS):
        with tabs[i]:
            sort_option = st.selectbox(
                "정렬",
                ["최신순", "오래된 순", "좋아요 순"],
                key=f"sort_{tab_name}"
            )

            if tab_name == "좋아요":
                tab_apps = [
                    app for app in apps
                    if app["id"] in st.session_state.liked_apps
                ]
            else:
                tab_apps = [
                    app for app in apps
                    if app["category"] == tab_name
                ]

            tab_apps = filter_apps(tab_apps, search_keyword)
            tab_apps = sort_apps(tab_apps, sort_option)

            if not tab_apps:
                if tab_name == "좋아요":
                    st.info("아직 좋아요를 누른 앱이 없어요. 마음에 드는 앱에 좋아요를 눌러 보세요! ❤️")
                else:
                    st.info("조건에 맞는 웹앱이 아직 없어요 😊")
            else:
                for row_start in range(0, len(tab_apps), 5):
                    cols = st.columns(5)

                    for col, app in zip(cols, tab_apps[row_start:row_start + 5]):
                        with col:
                            show_app_card(app, key_prefix=tab_name)


if st.session_state.page == "home":
    show_home()
elif st.session_state.page == "upload":
    show_upload()
elif st.session_state.page == "browse":
    show_browse()
