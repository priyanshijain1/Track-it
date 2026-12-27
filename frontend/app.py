from datetime import date, timedelta, datetime
import streamlit as st
from streamlit_calendar import calendar
from collections import defaultdict

from api import (
    APIError,
    register_user,
    login_user,
    get_current_user,
    get_habits,
    create_habit,
    update_habit,
    delete_habit,
    create_checkin,
    get_habit_details,
    get_dashboard_progress,
)


st.set_page_config(page_title="Track-it",page_icon="🎯",layout="wide")


if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None



def show_error(error):
    st.error(error.message)

#handles apis returning list or dict
def get_list(data, possible_keys=()):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in possible_keys:
            if isinstance(data.get(key), list):
                return data[key]

    return []


def load_habits():
    return get_list(
        get_habits(st.session_state.token),
        ("habits", "items", "results"),
    )


def load_all_checkins(habit_id, start_date, end_date):
    all_checkins = []
    skip = 0
    page_size = 10

    while True:
        details = get_habit_details(
            st.session_state.token,
            habit_id,
            start_date=start_date,
            end_date=end_date,
            skip=skip,
            limit=page_size,
        )

        checkins = get_list(
            details,
            ("check_ins",),
        )
        all_checkins.extend(checkins)
        if len(checkins) < page_size:
            break
        skip += page_size

    return all_checkins

def logout():
    st.session_state.token = None
    st.session_state.user = None
    st.rerun()




def authentication_page():
    st.title("🎯Track-it: Habit Tracker")
    st.caption("Build consistency, one day at a time.")

    login_tab, register_tab = st.tabs(["Login", "Create account"])

    with login_tab:
        st.subheader("Welcome back buddy!")
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input(
                "Password",
                type="password",
            )
            submitted = st.form_submit_button(
                "Login",
                use_container_width=True,
            )

            if submitted:
                if not email or not password:
                    st.warning("Enter your email and password.")
                else:
                    try:
                        token_data = login_user(email,password)
                        token = token_data["access_token"]
                        user = get_current_user(token)
                        st.session_state.token = token
                        st.session_state.user = user
                        st.success("Login successful!")
                        st.rerun()

                    except APIError as error:
                        show_error(error)

                    except (KeyError, TypeError):
                        st.error("Unexpected login response from the server")


    with register_tab:
        st.subheader("Create your account")
        with st.form("register_form"):
            name = st.text_input("Name")
            email = st.text_input("Email", key="register_email")
            password = st.text_input("Password",type="password",key="register_password")
            confirm_password = st.text_input("Confirm password",type="password")
            submitted = st.form_submit_button("Create account",use_container_width=True)

            if submitted:
                if not name or not email or not password:
                    st.warning("Please fill in all fields")

                elif password != confirm_password:
                    st.warning("Passwords do not match")

                elif len(password) < 8:
                    st.warning(
                        "Password must contain at least 8 characters"
                    )

                else:
                    try:
                        register_user(name,email,password)
                        st.success("Account created! Proceed to login")

                    except APIError as error:
                        show_error(error)





def dashboard_page():
    st.title("Dashboard")
    st.caption("Your consistency, at a glance.")

    token = st.session_state.token
    today = date.today()


    try:
        progress = get_dashboard_progress(token)
        habits = load_habits()


        st.subheader("Your overview")

        if isinstance(progress, dict):
            preferred_keys = [
                "total_habits",
                "active_habits",
                "completed_today",
                "completed_days",
                "current_streak",
                "best_streak",
                "completion_rate",
            ]

            metrics = []
            for key in preferred_keys:
                value = progress.get(key)
                if isinstance(value, (int, float)):
                    metrics.append((key, value))

            if metrics:
                columns = st.columns(min(len(metrics), 4))
                for index, (key, value) in enumerate(metrics):
                    column = columns[index % len(columns)]
                    label = key.replace("_", " ").title()
                    if "rate" in key or "percent" in key:
                        column.metric(label, f"{value:.1f}%")
                    else:
                        column.metric(label, value)

        st.divider()
        colors = [
            "#4FAAF9",
            "#FCF929",
            "#26BC8A",
            "#EDA137",
            "#A477D5",
            "#E56B83",
            "#297CA8",
            "#9B873E",
            "#CC67C9",
        ]

        sorted_habits = sorted(
            habits,
            key=lambda habit: habit["id"],
        )

        habit_colors = {
            habit["id"]: colors[index % len(colors)]
            for index, habit in enumerate(sorted_habits)
        }

        st.subheader("Your habit calendar")
        if habits:
            legend_columns = st.columns(3)

            for index, habit in enumerate(sorted_habits):
                color = habit_colors[habit["id"]]

                with legend_columns[index % 3]:
                    st.markdown(
                        f"""
                        <div style="
                            display:flex;
                            align-items:center;
                            gap:8px;
                            margin-bottom:10px;
                        ">
                            <div style="
                                width:12px;
                                height:12px;
                                background:{color};
                                border-radius:3px;
                                flex-shrink:0;
                            "></div>
                            <span>{habit["name"]}</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        else:
            st.info("Create your first habit to start tracking!")



        calendar_events = []

        for habit in sorted_habits:
            habit_id = habit["id"]

            raw_start_date = habit.get("start_date")

            if raw_start_date:
                habit_start = date.fromisoformat(
                    raw_start_date[:10]
                )
            else:
                habit_start = today

            try:
                checkins = load_all_checkins(
                    habit_id,
                    habit_start,
                    today,
                )

                for checkin in checkins:
                    if checkin.get("completed") is not True:
                        continue

                    raw_log_date = checkin.get("log_date")

                    if not raw_log_date:
                        continue

                    log_date = str(raw_log_date)[:10]

                    calendar_events.append({
                        "id": f"{habit_id}_{log_date}",
                        "title": habit["name"],
                        "start": log_date,
                        "allDay": True,
                        "backgroundColor": habit_colors[habit_id],
                        "borderColor": habit_colors[habit_id],
                        "textColor": "#FFFFFF",
                    })

            except APIError as error:
                st.warning(
                    f"Could not load {habit['name']}: {error.message}"
                )


        left_column, right_column = st.columns(
            [1.7, 1],
            gap="large",
        )


        with left_column:
            st.subheader("Your Habit Calendar")
            if "selected_calendar_date" not in st.session_state:
                st.session_state.selected_calendar_date = (
                    today.isoformat()
                )

            calendar_result = calendar(
                events=calendar_events,
                options={
                    "initialView": "dayGridMonth",
                    "initialDate": today.isoformat(),
                    "headerToolbar": {
                        "left": "prev,next today",
                        "center": "title",
                        "right": "",
                    },
                    "height": 480,
                    "selectable": True,
                    "dayMaxEvents": True,
                    "displayEventTime": False,
                    "eventDisplay": "block",
                },
                callbacks=["dateClick", "eventClick"],
                key="habit_calendar",
            )


            # st.write("Calendar callback:", calendar_result)


            if calendar_result:
                callback_type = calendar_result.get("callback")

                if callback_type == "dateClick":
                    clicked = calendar_result.get("dateClick", {})
                    clicked_date = clicked.get("date", "")

                    if clicked_date:
                        clicked_datetime = datetime.fromisoformat(clicked_date.replace("Z", "+00:00"))
                        local_datetime = clicked_datetime + timedelta(hours=5, minutes=30)
                        st.session_state.selected_calendar_date = local_datetime.date().isoformat()

                elif callback_type == "eventClick":
                    clicked = calendar_result.get("eventClick", {})
                    event = clicked.get("event", {})
                    clicked_date = event.get("start", "")

                    if clicked_date:
                        clicked_datetime = datetime.fromisoformat(clicked_date.replace("Z", "+00:00"))
                        local_datetime = clicked_datetime + timedelta(hours=5, minutes=30)
                        st.session_state.selected_calendar_date = local_datetime.date().isoformat()

            selected_date = st.session_state.selected_calendar_date
            st.divider()
            st.subheader(f"Completed habits on {selected_date}")

            completed_events = [
                event
                for event in calendar_events
                if event["start"] == selected_date
            ]

            if completed_events:
                for event in completed_events:
                    st.markdown(
                        f"""
                        <div style="
                            display:flex;
                            align-items:center;
                            gap:10px;
                            margin:8px 0;
                        ">
                            <div style="
                                width:12px;
                                height:12px;
                                background:{event["backgroundColor"]};
                                border-radius:3px;
                            "></div>
                            <span>{event["title"]} ✓</span>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No habits were completed on this date.")



        with right_column:
            st.subheader("Your Consistency")
            habit_progress = progress.get("habits", [])
            with st.container(height=650, border=True):

                if habit_progress:

                    for habit in habit_progress:

                        with st.container(border=True):

                            st.markdown(f"### {habit['name']}")

                            if not habit["is_active"]:
                                st.caption("Paused")

                            col1, col2 = st.columns(2)

                            col1.metric(
                                "Current streak 🔥",
                                f"{habit['current_streak']} days",
                            )

                            col2.metric(
                                "Best streak 🏆",
                                f"{habit['best_streak']} days",
                            )

                            st.metric(
                                "Completion rate",
                                f"{habit['completion_rate']:.1f}%",
                            )

                            st.progress(
                                min(
                                    habit["completion_rate"] / 100,
                                    1.0,
                                )
                            )

                            st.caption(
                                f"{habit['completed_days']} completed out of "
                                f"{habit['elapsed_days']} days"
                            )

                else:
                    st.info("Create a habit to see your consistency!")

    except APIError as error:
        show_error(error)



def is_completed_today(token, habit_id):
    today = date.today()

    details = get_habit_details(
        token,
        habit_id,
        start_date=today,
        end_date=today,
        skip=0,
        limit=10,
    )
    check_ins = get_list(details, ("check_ins",))
    return any(
        item.get("completed") is True
        for item in check_ins
    )


def habits_page():
    st.title("My Habits")
    st.caption("Create and manage your daily habits.")
    token = st.session_state.token

    with st.expander("Create a new habit", expanded=False):
        with st.form("create_habit_form"):
            name = st.text_input(
                "Habit name",
                placeholder="e.g. Read for 30 minutes",
            )

            description = st.text_area(
                "Description (optional)",
                placeholder="Add a short description...",
            )

            submitted = st.form_submit_button(
                "Create habit",
                use_container_width=True,
            )

            if submitted:
                if not name.strip():
                    st.warning("Habit name cannot be empty")
                else:
                    try:
                        create_habit(token, name.strip(),description.strip())

                        st.success("Habit created successfully!")
                        st.rerun()

                    except APIError as error:
                        show_error(error)

    st.divider()


    try:
        habits = load_habits()

    except APIError as error:
        show_error(error)
        return

    if not habits:
        st.info(
            "You haven't created any habits yet :) "
            "Create your first habit above!"
        )
        return


    for habit in habits:
        habit_id = habit["id"]
        habit_name = habit["name"]
        description = habit.get("description") or ""
        is_active = habit.get("is_active", True)

        with st.container(border=True):
            left, right = st.columns([4, 1])
            with left:
                st.subheader(habit_name)
                if description:
                    st.caption(description)
                status_text = "Active" if is_active else "Paused"
                st.caption(f"Status: {status_text}")

            with right:
                if is_active:
                    today = date.today()

                    try:
                        today_details = get_habit_details(
                            token,
                            habit_id,
                            start_date=today,
                            end_date=today,
                            skip=0,
                            limit=10,
                        )

                        today_checkins = get_list(
                            today_details,
                            ("check_ins",),
                        )

                        completed_today = any(
                            str(item.get("log_date", ""))[:10] == today.isoformat()
                            and item.get("completed") is True
                            for item in today_checkins
                        )

                        if completed_today:
                            st.success("Completed today! See you tomorrow :)")

                        elif st.button(
                            "Mark complete",
                            key=f"checkin_{habit_id}",
                            use_container_width=True,
                        ):
                            create_checkin(
                                token,
                                habit_id,
                                today,
                                True,
                            )

                            st.rerun()

                    except APIError as error:
                        show_error(error)

                else:
                    st.caption("Habit is paused")


           
            #edit habit details
            with st.expander("Edit habit"):
                with st.form(f"edit_form_{habit_id}"):
                    new_name = st.text_input(
                        "Name",
                        value=habit_name,
                        key=f"name_{habit_id}",
                    )

                    new_description = st.text_area(
                        "Description",
                        value=description,
                        key=f"description_{habit_id}",
                    )

                    save = st.form_submit_button("Save changes")

                    if save:
                        if not new_name.strip():
                            st.warning("Name cannot be empty.")

                        else:
                            try:
                                update_habit(
                                    token,
                                    habit_id,
                                    {
                                        "name": new_name.strip(),
                                        "description": (
                                            new_description.strip() or None
                                        ),
                                    },
                                )

                                st.success("Habit updated!")
                                st.rerun()

                            except APIError as error:
                                show_error(error)

            

            action_label = (
                "Pause habit" if is_active else "Resume habit"
            )

            if st.button(action_label,key=f"toggle_{habit_id}"):
                try:
                    update_habit(
                        token,
                        habit_id,
                        {"is_active": not is_active},
                    )

                    st.success("Habit status updated!")
                    st.rerun()

                except APIError as error:
                    show_error(error)


            if st.button(
                "Delete habit",
                key=f"delete_{habit_id}",
                type="secondary",
            ):

                try:
                    delete_habit(token, habit_id)

                    st.success("Habit deleted!")
                    st.rerun()

                except APIError as error:
                    show_error(error)




def history_page():
    st.title("Habit History")
    st.caption("Review your check-ins and past progress")

    token = st.session_state.token

    try:
        habits = load_habits()

    except APIError as error:
        show_error(error)
        return

    if not habits:
        st.info("Create a habit first to view its history")
        return


    habit_options = {
        f"{habit['name']}": habit["id"]
        for habit in habits
    }

    selected_name = st.selectbox(
        "Select a habit",
        list(habit_options.keys()),
    )

    habit_id = habit_options[selected_name]



    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "From",
            value=date.today() - timedelta(days=30),
            key="history_start",
        )

    with col2:
        end_date = st.date_input(
            "To",
            value=date.today(),
            key="history_end",
        )

    if start_date > end_date:
        st.warning("Start date cannot be after end date")
        return


    page_number = st.number_input(
        "Page",
        min_value=1,
        value=1,
        step=1,
    )

    page_size = 10
    skip = (int(page_number) - 1) * page_size



    try:
        details = get_habit_details(
            token,
            habit_id,
            start_date=start_date,
            end_date=end_date,
            skip=skip,
            limit=page_size,
        )

        check_ins = get_list(
            details,
            ("check_ins",),
        )

        if not check_ins:
            st.info("No check-ins found for this date range")
            return

        history_rows = []

        for item in check_ins:
            history_rows.append({
                "Date": item.get("log_date"),
                "Completed": (
                    "✅ Yes" if item.get("completed") else "❌ No"
                ),
            })

        st.dataframe(
            history_rows,
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            f"Showing up to {page_size} records. "
            "Use the page number to view older records"
        )

    except APIError as error:
        show_error(error)



def account_page():

    st.title("Account")
    user = st.session_state.user or {}
    st.write(f"**Name:** {user.get('name', 'Unknown')}")
    st.write(f"**Email:** {user.get('email', 'Unknown')}")
    st.write(f"**User ID:** {user.get('id', 'Unknown')}")

    st.divider()

    if st.button("Logout", type="primary"):
        logout()



def main():
    if not st.session_state.token:
        authentication_page()
        return

    try:
        if not st.session_state.user:
            st.session_state.user = get_current_user(
                st.session_state.token
            )

    except APIError:
        st.session_state.token = None
        st.session_state.user = None
        st.warning("Your session has expired, Please log in again")
        st.rerun()
        return

    user = st.session_state.user or {}



    st.sidebar.title("🎯 Track-it")

    st.sidebar.caption(
        f"Welcome, {user.get('name', 'User')}"
    )

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "My Habits",
            "History",
            "Account",
        ],
    )

    st.sidebar.divider()
    st.sidebar.caption("Stay consistent, Keep growing!")


    if page == "Dashboard":
        dashboard_page()

    elif page == "My Habits":
        habits_page()

    elif page == "History":
        history_page()

    elif page == "Account":
        account_page()


if __name__ == "__main__":
    main()
