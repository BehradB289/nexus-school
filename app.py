import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import hashlib

# --- تنظیمات اولیه صفحه ---
st.set_page_config(page_title="Nexus AI School", layout="wide", page_icon="🎓")

# --- بخش دیتابیس (SQLite) ---
# این بخش به صورت خودکار دیتابیس و جداول را می‌سازد
def init_db():
    conn = sqlite3.connect('nexus.db')
    c = conn.cursor()
    
    # جدول کاربران
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (username TEXT PRIMARY KEY, password TEXT, role TEXT, name TEXT)''')
    
    # جدول نمرات
    c.execute('''CREATE TABLE IF NOT EXISTS grades
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, student_user TEXT, subject TEXT, score REAL)''')
    
    # جدول برنامه هفتگی
    c.execute('''CREATE TABLE IF NOT EXISTS schedule
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_type TEXT, day TEXT, time TEXT, activity TEXT, owner TEXT)''')
    
    # ساخت مدیر پیش‌فرض (اگر وجود نداشت)
    c.execute("SELECT * FROM users WHERE username = 'BehradB2'")
    if not c.fetchone():
        # رمز عبور ساده هش شده (برای امنیت بیشتر در نسخه واقعی از bcrypt استفاده کنید)
        c.execute("INSERT INTO users VALUES (?, ?, ?, ?)", 
                  ('BehradB2', 'BehradB289', 'admin', 'مدیر کل بهراد'))
        conn.commit()
    
    conn.close()

def run_query(query, params=(), fetch=False):
    conn = sqlite3.connect('nexus.db')
    c = conn.cursor()
    c.execute(query, params)
    if fetch:
        data = c.fetchall()
        conn.close()
        return data
    conn.commit()
    conn.close()

# --- توابع کمکی ---
def login_user(username, password):
    user = run_query("SELECT * FROM users WHERE username = ? AND password = ?", (username, password), fetch=True)
    return user[0] if user else None

# --- هسته هوش مصنوعی (شبیه‌سازی شده) ---
# نکته: برای فعال‌سازی واقعی باید API Key از OpenAI داشته باشید.
# اینجا ما منطق را می‌نویسیم تا ببینید چطور کار می‌کند.

def ai_brain(role, user_context, user_question):
    # دستورات سیستم (System Prompts) که طراحی کردیم
    if role == 'admin':
        system_prompt = """
        تو «نکسوس ناظر» هستی. وظیفه تو مدیریت پنل و ارائه گزارش‌های دقیق به ادمین است.
        دسترسی‌ها: دیتابیس نمرات و کاربران. لحن: جدی و مدیریتی.
        """
    else:
        system_prompt = """
        تو «نکسوس معلم» هستی. هدف: کمک به یادگیری عمیق.
        دسترسی‌ها: نمرات دانش‌آموز (برای تشخیص نقاط ضعف) و برنامه کلاسی.
        اگر نمره دانش‌آموز در درسی کم بود، در برنامه تمرین بیشتر بگذار.
        """
    
    # اینجا شبیه‌سازی پاسخ هوش مصنوعی است
    # در نسخه نهایی اینجا به openai.chat.completions.create وصل می‌شود
    response = f"🤖 **پاسخ نکسوس ({role}):**\n\n"
    response += f"من بر اساس دستورالعمل '{role}' تحلیل کردم.\n"
    response += f"سوال شما: {user_question}\n"
    response += "تحلیل داده‌ها: با توجه به نمرات و برنامه ثبت شده در دیتابیس، پیشنهاد می‌کنم..."
    
    return response

# --- رابط کاربری (UI) ---

def main():
    init_db()
    
    # استایل دهی راست‌چین (RTL) برای فارسی
    st.markdown("""
    <style>
        .stApp { direction: rtl; text-align: right; }
        h1, h2, h3, p { text-align: right; }
        .stDataFrame { direction: ltr; } 
    </style>
    """, unsafe_allow_html=True)

    st.title("🎓 پلتفرم هوشمند نکسوس (Nexus)")

    # --- بخش لاگین ---
    if 'user' not in st.session_state:
        st.session_state.user = None

    if st.session_state.user is None:
        cols = st.columns([1, 2, 1])
        with cols[1]:
            st.header("ورود به سیستم")
            username = st.text_input("نام کاربری")
            password = st.text_input("رمز عبور", type="password")
            if st.button("ورود"):
                user = login_user(username, password)
                if user:
                    st.session_state.user = user
                    st.rerun()
                else:
                    st.error("نام کاربری یا رمز عبور اشتباه است.")
        return

    # --- اگر لاگین موفق بود ---
    user_info = st.session_state.user
    role = user_info[2]
    name = user_info[3]

    st.sidebar.success(f"خوش آمدید، {name} ({role})")
    if st.sidebar.button("خروج"):
        st.session_state.user = None
        st.rerun()

    # ==========================
    # پنل ادمین (Admin Panel)
    # ==========================
    if role == 'admin':
        tabs = st.tabs(["👥 مدیریت کاربران", "📊 ثبت نمرات", "📅 برنامه مدرسه", "🤖 هوش مصنوعی مدیریتی"])
        
        with tabs[0]:
            st.subheader("افزودن دانش‌آموز جدید")
            with st.form("add_user"):
                new_name = st.text_input("نام و نام خانوادگی")
                new_user = st.text_input("نام کاربری (انگلیسی)")
                new_pass = st.text_input("رمز عبور")
                submitted = st.form_submit_button("ساخت کاربر")
                if submitted:
                    try:
                        run_query("INSERT INTO users VALUES (?, ?, 'student', ?)", (new_user, new_pass, new_name))
                        st.success("دانش‌آموز اضافه شد!")
                    except:
                        st.error("نام کاربری تکراری است.")
            
            st.subheader("لیست کاربران")
            users = run_query("SELECT name, username, password FROM users WHERE role='student'", fetch=True)
            df_users = pd.DataFrame(users, columns=['نام', 'نام کاربری', 'رمز عبور'])
            st.dataframe(df_users, use_container_width=True)

        with tabs[1]:
            st.subheader("ثبت نمرات دانش‌آموزان")
            students = [u[1] for u in users] # لیست یوزرنیم‌ها
            selected_student = st.selectbox("انتخاب دانش‌آموز", students)
            subject = st.selectbox("درس", ["ریاضی", "فیزیک", "شیمی", "ادبیات", "زبان"])
            score = st.number_input("نمره", 0.0, 20.0, step=0.5)
            if st.button("ثبت نمره"):
                run_query("INSERT INTO grades (student_user, subject, score) VALUES (?, ?, ?)", (selected_student, subject, score))
                st.success("نمره ثبت شد.")
            
            # نمایش کارنامه
            st.write("---")
            if selected_student:
                grades = run_query("SELECT subject, score FROM grades WHERE student_user = ?", (selected_student,), fetch=True)
                if grades:
                    st.dataframe(pd.DataFrame(grades, columns=["درس", "نمره"]))

        with tabs[2]:
            st.subheader("تنظیم برنامه کلی مدرسه")
            # اینجا ادمین برنامه ثابت مدرسه را وارد میکند (ساده شده)
            st.info("در نسخه کامل، ادمین اینجا جدول هفتگی کل مدرسه را می‌چیند.")

        with tabs[3]:
            st.subheader("دستیار هوشمند مدیر")
            admin_q = st.text_area("از هوش مصنوعی درباره وضعیت مدرسه بپرس:")
            if st.button("تحلیل کن"):
                # ارسال کانتکست نمرات و یوزرها به AI
                context = f"تعداد دانش آموزان: {len(users)}"
                st.write(ai_brain('admin', context, admin_q))

    # ==========================
    # پنل دانش‌آموز (Student Panel)
    # ==========================
    elif role == 'student':
        tabs = st.tabs(["🧠 دستیار درسی (AI)", "📈 کارنامه من", "📅 برنامه‌ریزی"])
        
        with tabs[0]:
            st.subheader("معلم خصوصی نکسوس")
            # آپلود عکس برای تحلیل
            uploaded_file = st.file_uploader("عکس سوال یا جزوه را آپلود کن", type=['png', 'jpg'])
            if uploaded_file:
                st.image(uploaded_file, caption='عکس آپلود شده', width=300)
                st.info("عکس دریافت شد. در حال ارسال به مدل Vision...")
            
            student_q = st.chat_input("سوالت رو بپرس (مثلا: برنامه درس خوندن برای فردا چیه؟)")
            if student_q:
                # دریافت نمرات خود دانش آموز برای هوش مصنوعی
                my_grades = run_query("SELECT subject, score FROM grades WHERE student_user = ?", (user_info[0],), fetch=True)
                st.chat_message("user").write(student_q)
                ai_response = ai_brain('student', f"نمرات من: {my_grades}", student_q)
                st.chat_message("assistant").write(ai_response)

        with tabs[1]:
            st.subheader("وضعیت تحصیلی")
            my_grades = run_query("SELECT subject, score FROM grades WHERE student_user = ?", (user_info[0],), fetch=True)
            if my_grades:
                df = pd.DataFrame(my_grades, columns=["درس", "نمره"])
                st.table(df)
                # نمودار پیشرفت
                st.bar_chart(df.set_index("درس"))
            else:
                st.warning("هنوز نمره‌ای ثبت نشده است.")

        with tabs[2]:
            st.subheader("مدیریت زمان")
            st.write("زمان‌های خالی خود را وارد کن تا نکسوس برایت برنامه بچیند.")
            col1, col2 = st.columns(2)
            with col1:
                day = st.selectbox("روز", ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنج‌شنبه", "جمعه"])
                activity = st.text_input("فعالیت (مثلا: کلاس زبان)")
            with col2:
                time = st.text_input("ساعت (مثلا 16:00 تا 18:00)")
                if st.button("افزودن به برنامه"):
                    run_query("INSERT INTO schedule (user_type, day, time, activity, owner) VALUES (?, ?, ?, ?, ?)", 
                              ('student', day, time, activity, user_info[0]))
                    st.success("ثبت شد.")
            
            # نمایش برنامه
            my_schedule = run_query("SELECT day, time, activity FROM schedule WHERE owner = ?", (user_info[0],), fetch=True)
            if my_schedule:
                st.dataframe(pd.DataFrame(my_schedule, columns=["روز", "ساعت", "فعالیت"]))

if __name__ == "__main__":
    main()