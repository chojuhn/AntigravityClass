import random
import streamlit as st

# 페이지 설정
st.set_page_config(
    page_title="숫자 맞추기 게임 (Number Guessing Game)",
    page_icon="🎯",
    layout="centered"
)

# 세션 상태 초기화 함수
def init_game():
    if "target_number" not in st.session_state:
        st.session_state.target_number = random.randint(1, 100)
    if "attempts" not in st.session_state:
        st.session_state.attempts = 0
    if "game_over" not in st.session_state:
        st.session_state.game_over = False
    if "guess_history" not in st.session_state:
        st.session_state.guess_history = []
    if "min_possible" not in st.session_state:
        st.session_state.min_possible = 1
    if "max_possible" not in st.session_state:
        st.session_state.max_possible = 100
    if "best_score" not in st.session_state:
        st.session_state.best_score = None
    if "last_result" not in st.session_state:
        st.session_state.last_result = None

# 새 게임 리셋 함수
def reset_game():
    st.session_state.target_number = random.randint(1, 100)
    st.session_state.attempts = 0
    st.session_state.game_over = False
    st.session_state.guess_history = []
    st.session_state.min_possible = 1
    st.session_state.max_possible = 100
    st.session_state.last_result = None

init_game()

# 커스텀 스타일 정의
st.markdown("""
    <style>
    .stButton>button {
        font-weight: bold;
    }
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 8px;
        padding: 10px;
        border: 1px solid #e9ecef;
    }
    </style>
""", unsafe_allow_html=True)

# 헤더 영역
st.title("🎯 숫자 맞추기 게임")
st.markdown("1부터 100 사이의 숫자를 맞춰보세요! 최소 시도 횟수로 정답을 맞추는 것이 목표입니다.")

# 사이드바
with st.sidebar:
    st.header("⚙️ 게임 가이드 & 설정")
    st.markdown("""
    ### 📖 게임 규칙
    - **범위:** `1 ~ 100` 사이의 정수
    - **힌트:** 추측한 숫자에 대해 **UP** 📈 또는 **DOWN** 📉 힌트 제공
    - **범위 자가 축소:** 추측할 때마다 가능한 숫자의 범위가 자동 업데이트됩니다!
    """)
    st.divider()
    
    if st.session_state.best_score is not None:
        st.metric(label="🏆 최고 기록 (최소 시도)", value=f"{st.session_state.best_score}회")
    else:
        st.info("🏆 아직 완료된 게임 기록이 없습니다.")
        
    st.divider()
    if st.button("🔄 새 게임 시작", use_container_width=True):
        reset_game()
        st.rerun()

# 상단 메트릭 정보 카드
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="🔢 현재 시도 횟수", value=f"{st.session_state.attempts}회")
with col2:
    st.metric(label="💡 예상 숫자의 범위", value=f"{st.session_state.min_possible} ~ {st.session_state.max_possible}")
with col3:
    best_text = f"{st.session_state.best_score}회" if st.session_state.best_score is not None else "-"
    st.metric(label="🏆 세션 최고 기록", value=best_text)

st.write("")

# 게임 진행 화면
if not st.session_state.game_over:
    with st.form(key="guess_form", clear_on_submit=False):
        st.markdown(f"##### 1부터 100 사이의 숫자를 입력하세요:")
        
        guess_val = st.number_input(
            label="숫자 입력",
            min_value=1,
            max_value=100,
            step=1,
            label_visibility="collapsed"
        )
        
        submit_btn = st.form_submit_button(label="🎯 정답 확인하기", use_container_width=True, type="primary")

    if submit_btn:
        st.session_state.attempts += 1
        current_attempts = st.session_state.attempts
        
        if guess_val < st.session_state.target_number:
            st.session_state.min_possible = max(st.session_state.min_possible, guess_val + 1)
            st.session_state.last_result = ("UP", f"📈 **UP!** {guess_val}보다 큰 숫자입니다. (현재 시도: {current_attempts}회)")
            st.session_state.guess_history.append({
                "시도": f"{current_attempts}회",
                "입력값": guess_val,
                "결과": "UP 📈",
                "예상 범위": f"{st.session_state.min_possible} ~ {st.session_state.max_possible}"
            })
            st.rerun()
            
        elif guess_val > st.session_state.target_number:
            st.session_state.max_possible = min(st.session_state.max_possible, guess_val - 1)
            st.session_state.last_result = ("DOWN", f"📉 **DOWN!** {guess_val}보다 작은 숫자입니다. (현재 시도: {current_attempts}회)")
            st.session_state.guess_history.append({
                "시도": f"{current_attempts}회",
                "입력값": guess_val,
                "결과": "DOWN 📉",
                "예상 범위": f"{st.session_state.min_possible} ~ {st.session_state.max_possible}"
            })
            st.rerun()
            
        else:
            st.session_state.game_over = True
            st.session_state.last_result = ("CORRECT", f"🎉 **정답입니다!** {current_attempts}번 만에 맞추셨습니다! (정답: {st.session_state.target_number})")
            st.session_state.guess_history.append({
                "시도": f"{current_attempts}회",
                "입력값": guess_val,
                "결과": "정답! 🎉",
                "예상 범위": f"{guess_val}"
            })
            
            # 최고 기록 업데이트
            if st.session_state.best_score is None or current_attempts < st.session_state.best_score:
                st.session_state.best_score = current_attempts
                
            st.rerun()

# 힌트 및 메시지 알림
if st.session_state.last_result:
    res_type, msg = st.session_state.last_result
    if res_type == "UP":
        st.warning(msg)
    elif res_type == "DOWN":
        st.info(msg)
    elif res_type == "CORRECT":
        st.success(msg)
        st.balloons()

# 게임 완료 화면
if st.session_state.game_over:
    st.divider()
    st.subheader("🎊 게임 종료")
    st.markdown(f"""
    - 📌 **정답:** `{st.session_state.target_number}`
    - 🏆 **최종 시도 횟수:** `{st.session_state.attempts}회`
    """)
    if st.button("🎮 다시 도전하기", type="primary", use_container_width=True):
        reset_game()
        st.rerun()

# 추측 히스토리 테이블
if st.session_state.guess_history:
    st.divider()
    st.subheader("📜 제출 기록")
    # 최신 순서대로 표시
    st.dataframe(
        st.session_state.guess_history[::-1],
        use_container_width=True,
        hide_index=True
    )
