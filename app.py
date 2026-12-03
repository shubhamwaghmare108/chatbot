import re

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from src.database import init_db, get_dashboard_stats, list_leads, list_activities
from src.leads import create_lead, update_lead_status
from src.chatbot import answer_question
from src.config import settings

TIME_ZONES = {
    "India (IST)": "Asia/Kolkata",
    "US Eastern (EST/EDT)": "America/New_York",
    "US Central (CST/CDT)": "America/Chicago",
    "US Mountain (MST/MDT)": "America/Denver",
    "US Pacific (PST/PDT)": "America/Los_Angeles",
    "UTC": "UTC",
}


def display_local_time(value, timezone_name):
    """Convert a UTC timestamp string from the database to the selected zone."""
    import pandas as pd

    if not value:
        return ""
    timestamp = pd.to_datetime(value, utc=True, errors="coerce")
    if pd.isna(timestamp):
        return value
    return timestamp.tz_convert(timezone_name).strftime("%Y-%m-%d %H:%M:%S %Z")

EMAIL_PATTERN = re.compile(r"^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$")
PHONE_PATTERN = re.compile(r"^\\d{10}$")

st.set_page_config(page_title="Codenixia AI Business Assistant", page_icon="🤖", layout="wide")
init_db()

st.markdown("""
<style>
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* Theme-aware, high-contrast Streamlit metric cards */
div[data-testid="stMetric"] {
    background: var(--secondary-background-color);
    border: 1px solid rgba(128, 128, 128, 0.28);
    border-radius: 12px;
    padding: 18px 20px;
    min-height: 112px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

div[data-testid="stMetricLabel"] p {
    color: var(--text-color) !important;
    opacity: 0.88 !important;
    font-size: 0.95rem !important;
    font-weight: 600 !important;
}

div[data-testid="stMetricValue"] {
    color: var(--text-color) !important;
    font-size: 2rem !important;
    font-weight: 750 !important;
}

div[data-testid="stMetricDelta"] {
    color: var(--text-color) !important;
}

/* Improve table readability in dark and light themes */
div[data-testid="stDataFrame"] {
    border: 1px solid rgba(128, 128, 128, 0.25);
    border-radius: 10px;
}

.small-muted {
    color: var(--text-color);
    opacity: 0.72;
    font-size: 0.9rem;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🤖 Business Assistant")
st.sidebar.caption("AI-powered lead generation platform")
page_options = ["AI Assistant", "Get in Touch", "Admin Dashboard", "About"]
requested_page = st.query_params.get("page")
if requested_page in page_options:
    # Sync deep links from chatbot messages with the sidebar navigation widget.
    st.session_state["main_navigation"] = requested_page
page = st.sidebar.radio("Navigate", page_options, key="main_navigation")
st.sidebar.divider()
st.sidebar.caption("Codenixia assessment project")

if page == "AI Assistant":
    st.title("AI Business Assistant")
    st.write("Ask questions about our courses, services, programs, or request a callback.")
    if not settings.gemini_api_key:
        st.info("Demo mode is active. Add GEMINI_API_KEY to your .env file to enable live Gemini responses.")
    if "messages" not in st.session_state:
        st.session_state.messages = [{"role":"assistant","content":"Hello! I'm your business assistant. How can I help you today?"}]
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    prompt = st.chat_input("Ask a question...")
    if prompt:
        st.session_state.messages.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = answer_question(prompt, st.session_state.messages[:-1])
                st.markdown(response)
        st.session_state.messages.append({"role":"assistant","content":response})

elif page == "Get in Touch":
    st.title("Let's connect")
    st.write("Share your details and our team can follow up with you.")
    with st.form("lead_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name = c1.text_input("Full name *")
        email = c2.text_input("Email address *",type="email")
        phone = c1.text_input("Phone number *", type="phone")
        organization = c2.text_input("Organization")
        interest = st.selectbox("What are you interested in?", ["AI / LLM", "Automation", "Python", "Data Science", "Internship", "Other"])
        message = st.text_area("Tell us what you are looking for")
        submitted = st.form_submit_button("Submit enquiry", type="primary")
    if submitted:
        if not name.strip():
            st.error("Please provide your full name.")
        elif not EMAIL_PATTERN.fullmatch(email.strip()):
            st.error("Please enter a valid email address, for example name@example.com.")
        elif not PHONE_PATTERN.fullmatch(phone.strip()):
            st.error("Please enter a valid 10-digit phone number.")
        else:
            lead_id = create_lead(name, email, phone, organization, interest, message, source="Website form")
            st.success(f"Thank you! Your enquiry has been recorded. Reference: #{lead_id}")

elif page == "Admin Dashboard":
    st.title("Admin Dashboard")
    password = st.sidebar.text_input("Admin password", type="password")
    if not settings.admin_password:
        st.warning("Set ADMIN_PASSWORD in your .env file before using the admin dashboard.")
    elif password != settings.admin_password:
        st.info("Enter the admin password in the sidebar to view lead information.")
    else:
        selected_timezone = st.selectbox(
            "Display timestamps in",
            options=list(TIME_ZONES.keys()),
            index=0,
            help="Choose the timezone used for dashboard timestamps and current-day lead count.",
        )
        timezone_name = TIME_ZONES[selected_timezone]

        stats = get_dashboard_stats()
        import pandas as pd
        from datetime import datetime
        from zoneinfo import ZoneInfo

        # Count leads by the calendar day in the administrator's selected timezone.
        dashboard_leads = list_leads()
        if dashboard_leads:
            dashboard_df = pd.DataFrame(dashboard_leads)
            dashboard_utc_times = pd.to_datetime(
                dashboard_df["created_at"], utc=True, errors="coerce"
            )
            dashboard_local_times = dashboard_utc_times.dt.tz_convert(timezone_name)
            today_in_selected_zone = datetime.now(
                ZoneInfo(timezone_name)
            ).date()
            current_day_leads = int(
                (dashboard_local_times.dt.date == today_in_selected_zone).sum()
            )
        else:
            current_day_leads = 0

        a,b,c,d,e = st.columns(5)
        a.metric("Total leads", stats["total"])
        b.metric("Today's leads", current_day_leads)
        c.metric("New leads", stats["new"])
        d.metric("Contacted", stats["contacted"])
        e.metric("Converted", stats["converted"])
        st.subheader("Lead pipeline")
        leads = dashboard_leads
        if leads:
            # Keep the original UTC timestamp for filtering and convert only for display.
            all_leads_df = pd.DataFrame(leads)
            utc_times = pd.to_datetime(all_leads_df["created_at"], utc=True, errors="coerce")
            local_times = utc_times.dt.tz_convert(timezone_name)
            all_leads_df["created_at"] = local_times.dt.strftime("%Y-%m-%d %H:%M:%S %Z")

            st.markdown("#### Filter leads")
            filter_date_col, filter_interest_col, filter_status_col = st.columns(3)

            valid_dates = local_times.dropna().dt.date
            if not valid_dates.empty:
                min_date, max_date = valid_dates.min(), valid_dates.max()
                date_range = filter_date_col.date_input(
                    "Created date range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                    help=f"Filter by lead creation date in {selected_timezone}.",
                    key="lead_date_filter",
                )
            else:
                date_range = ()

            interest_options = ["All"] + sorted(
                value for value in all_leads_df["interest"].dropna().unique().tolist()
                if value
            )
            status_options = ["All"] + sorted(
                value for value in all_leads_df["status"].dropna().unique().tolist()
                if value
            )
            selected_interest = filter_interest_col.selectbox(
                "Interest", interest_options, key="lead_interest_filter"
            )
            selected_status = filter_status_col.selectbox(
                "Lead status", status_options, key="lead_status_filter"
            )

            filtered_df = all_leads_df.copy()
            if len(date_range) == 2:
                start_date, end_date = date_range
                local_dates = local_times.dt.date
                filtered_df = filtered_df[
                    local_dates.between(start_date, end_date)
                ]
            if selected_interest != "All":
                filtered_df = filtered_df[
                    filtered_df["interest"] == selected_interest
                ]
            if selected_status != "All":
                filtered_df = filtered_df[
                    filtered_df["status"] == selected_status
                ]

            st.caption(f"Showing {len(filtered_df)} of {len(all_leads_df)} leads")
            filtered_df = filtered_df.rename(
                columns={"created_at": f"created_at ({selected_timezone})"}
            )
            # Pagination is applied after all filters so page counts reflect matching leads only.
            page_size_col, page_number_col = st.columns([1, 2])
            page_size = page_size_col.selectbox(
                "Rows per page",
                options=[10, 25, 50, 100],
                index=0,
                key="lead_page_size",
            )
            total_rows = len(filtered_df)
            total_pages = max(1, (total_rows + page_size - 1) // page_size)

            current_page = min(
                max(st.session_state.get("lead_current_page", 1), 1),
                total_pages,
            )
            st.session_state["lead_current_page"] = current_page

            current_page = page_number_col.number_input(
                "Page",
                min_value=1,
                max_value=total_pages,
                value=current_page,
                step=1,
                key="lead_current_page",
            )

            start_index = (current_page - 1) * page_size
            end_index = min(start_index + page_size, total_rows)
            page_df = filtered_df.iloc[start_index:end_index]

            st.caption(
                f"Showing {start_index + 1 if total_rows else 0}-"
                f"{end_index} of {total_rows} matching leads "
                f"· Page {current_page} of {total_pages}"
            )
            st.dataframe(page_df, use_container_width=True, hide_index=True)
            st.subheader("Update lead status")
            lead_search = st.text_input(
                "Search lead",
                placeholder="Search by name, email, phone number, or lead ID...",
                key="lead_status_search",
            ).strip().casefold()

            matching_leads = [
                lead for lead in leads
                if not lead_search
                or any(
                    lead_search in str(lead.get(field, "") or "").casefold()
                    for field in ("id", "name", "email", "phone")
                )
            ]

            if matching_leads:
                st.caption(
                    f"Found {len(matching_leads)} matching lead(s). "
                    "Select a lead below to update its status."
                )
                lead_options = {
                    f'#{lead["id"]} — {lead["name"]} ({lead["email"]})': lead["id"]
                    for lead in matching_leads
                }
                selected = st.selectbox(
                    "Select lead",
                    list(lead_options.keys()),
                    key="lead_status_selected",
                )
                new_status = st.selectbox(
                    "New status",
                    ["new", "contacted", "qualified", "converted", "closed"],
                    key="lead_new_status",
                )
                if st.button("Update status", type="primary"):
                    update_lead_status(lead_options[selected], new_status)
                    st.success("Lead status updated.")
                    st.rerun()
            else:
                st.warning("No leads match your search. Try a different name, email, phone number, or ID.")
        else:
            st.info("No leads have been submitted yet.")
        st.subheader("Recent activity")
        activities = list_activities(30)
        if activities:
            activity_df = pd.DataFrame(activities)
            activity_df["created_at"] = activity_df["created_at"].apply(
                lambda value: display_local_time(value, timezone_name)
            )
            activity_df = activity_df.rename(
                columns={"created_at": f"created_at ({selected_timezone})"}
            )
            st.dataframe(activity_df, use_container_width=True, hide_index=True)
        else:
            st.caption("No activity recorded yet.")

else:
    st.title("About this project")
    st.markdown("""
    **AI Business Assistant** is a small business automation application demonstrating:
    - AI-powered question answering using the Gemini API
    - Lead capture and structured persistence
    - Automated email notification when SMTP is configured
    - Lead pipeline and activity dashboard
    - Deployment-ready configuration
    """)
    st.caption("Built as a practical implementation of the Codenixia Round-1 assessment.")
