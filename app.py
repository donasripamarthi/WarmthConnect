
import streamlit as st
import requests
import pandas as pd

# ==================================================
# CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="WarmthConnect | Winter Care Network",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000"
TIMEOUT = 20

ITEM_TYPES = [
    "blanket",
    "sweater",
    "winter_clothes",
    "other"
]

URGENCY_LEVELS = ["low", "medium", "high"]


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background-color: #F4F7FB;
    color: #17243B;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101B35 0%, #172B4D 100%);
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] .stRadio label {
    font-weight: 600;
}

[data-testid="stHeader"] {
    background: transparent;
}

.main .block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

.hero {
    background: linear-gradient(120deg, #101B35, #176B68);
    padding: 38px;
    border-radius: 22px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 8px 25px rgba(16, 27, 53, 0.12);
}

.hero h1 {
    color: white;
    font-size: 36px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #DCEBEF;
    font-size: 16px;
    margin-bottom: 0;
}

.section-heading {
    color: #142440;
    font-size: 23px;
    font-weight: 800;
    margin-top: 24px;
    margin-bottom: 15px;
}

.small-heading {
    color: #176B68;
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 1px;
    text-transform: uppercase;
}

.stat-card {
    background: white;
    border: 1px solid #E6EBF2;
    border-radius: 16px;
    padding: 23px;
    box-shadow: 0 4px 15px rgba(20, 36, 64, 0.04);
    min-height: 125px;
}

.stat-label {
    color: #728097;
    font-size: 14px;
    font-weight: 600;
}

.stat-value {
    color: #142440;
    font-size: 32px;
    font-weight: 800;
    margin-top: 8px;
}

.info-card {
    background: white;
    border: 1px solid #E6EBF2;
    border-radius: 17px;
    padding: 22px;
    min-height: 170px;
    box-shadow: 0 4px 15px rgba(20, 36, 64, 0.04);
}

.info-card h3 {
    color: #142440;
    font-size: 19px;
    font-weight: 800;
}

.info-card p {
    color: #65748B;
    font-size: 14px;
    line-height: 1.7;
}

.auth-panel {
    background: white;
    border: 1px solid #E5EBF2;
    border-radius: 22px;
    padding: 28px;
    box-shadow: 0 10px 35px rgba(20, 36, 64, 0.06);
}

.auth-hero {
    background: linear-gradient(145deg, #101B35, #176B68);
    border-radius: 22px;
    padding: 35px;
    color: white;
    min-height: 350px;
}

.auth-hero h1 {
    color: white;
    font-size: 34px;
    font-weight: 800;
}

.auth-hero p {
    color: #DCEBEF;
    line-height: 1.8;
}

div.stButton > button,
div.stFormSubmitButton > button {
    background: #176B68;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 11px 18px;
    font-weight: 700;
    transition: 0.2s;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: #10534F;
    color: white;
    border: none;
}

div[data-testid="stForm"] {
    background: white;
    padding: 20px;
    border: 1px solid #E6EBF2;
    border-radius: 16px;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #E6EBF2;
}

div[data-testid="stMetricLabel"] {
    color: #728097;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #142440;
    font-weight: 800;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 15px;
    border-color: #E6EBF2;
}

.stTabs [data-baseweb="tab"] {
    font-weight: 700;
}

.footer {
    text-align: center;
    padding: 25px;
    color: #8793A5;
    font-size: 12px;
}

/* Fix sidebar status messages */
[data-testid="stSidebar"] [data-testid="stAlert"] {
    background-color: #DDF7E9 !important;
    border: 1px solid #A7E7C2 !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"] p {
    color: #12643B !important;
    font-weight: 700 !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"] svg {
    fill: #12643B !important;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SESSION STATE
# ==================================================

defaults = {
    "auth_token": None,
    "logged_in_user": None,
    "donor_id": None,
    "volunteer_id": None,
    "ngo_id": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# API HELPERS
# ==================================================

def auth_headers():
    token = st.session_state.get("auth_token")

    if token:
        return {"Authorization": f"Bearer {token}"}

    return {}


def api_get(endpoint, params=None):
    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            params=params,
            headers=auth_headers(),
            timeout=TIMEOUT
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        st.error(f"Unable to retrieve data: {error}")
        return None


def api_post(endpoint, data=None):
    try:
        response = requests.post(
            f"{API_URL}{endpoint}",
            json=data,
            headers=auth_headers(),
            timeout=TIMEOUT
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        st.error(f"Request failed: {error}")

        if error.response is not None:
            st.error(error.response.text)

        return None


def api_put(endpoint, data=None):
    try:
        response = requests.put(
            f"{API_URL}{endpoint}",
            json=data,
            headers=auth_headers(),
            timeout=TIMEOUT
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        st.error(f"Update failed: {error}")

        if error.response is not None:
            st.error(error.response.text)

        return None


def api_upload_file(uploaded_file):
    try:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type
            )
        }

        response = requests.post(
            f"{API_URL}/uploads/",
            files=files,
            headers=auth_headers(),
            timeout=TIMEOUT
        )

        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        st.error(f"Photo upload failed: {error}")

        if error.response is not None:
            st.error(error.response.text)

        return None


def api_get_image_url(image_key):
    try:
        response = requests.get(
            f"{API_URL}/uploads/view",
            params={"key": image_key},
            headers=auth_headers(),
            timeout=TIMEOUT
        )

        response.raise_for_status()
        result = response.json()

        return result.get("url") or result.get("image_url")

    except requests.exceptions.RequestException:
        return None


def get_list(data):

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in ["items", "data", "results"]:
            if isinstance(data.get(key), list):
                return data[key]

    return []


def show_api_status():

    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        if response.ok:
            st.sidebar.success("● Backend Connected")
        else:
            st.sidebar.warning("Backend responding")

    except requests.exceptions.RequestException:
        st.sidebar.error("● Backend Offline")


def stat_card(label, value):
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">{label}</div>
            <div class="stat-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_title(title, subtitle=None):

    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )

    if subtitle:
        st.caption(subtitle)


# ==================================================
# AUTHENTICATION PAGE
# ==================================================

def authentication_page():

    st.markdown("""
    <div class="hero">
        <div class="small-heading">COMMUNITY CARE NETWORK</div>
        <h1> WarmthConnect</h1>
        <p>
        Bringing warmth, kindness and community support together.
        Connect donors, volunteers and NGOs to help people
        in need during winter.
        </p>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1.05, 1], gap="large")

    with left:

        st.markdown("""
        <div class="auth-hero">
            <div class="small-heading">OUR MISSION</div>
            <h1>Share warmth.<br>Spread hope.</h1>
            <p>
            Every blanket matters. Every donation makes a difference.
            Together, we can create a caring community where
            winter essentials reach the people who need them.
            </p>
            <br>
            <h3>One community. One purpose. More warmth.</h3>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        show_api_status()

    with right:

        st.markdown('<div class="auth-panel">', unsafe_allow_html=True)

        choice = st.radio(
            "Welcome",
            ["Login", "Create Account"],
            horizontal=True,
            label_visibility="collapsed"
        )

        if choice == "Login":

            st.markdown("### Welcome back!")
            st.caption("Sign in to continue to your dashboard.")

            with st.form("login_form"):

                email = st.text_input(
                    "Email address",
                    placeholder="Enter your email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password"
                )

                submitted = st.form_submit_button(
                    "Sign In →",
                    use_container_width=True
                )

            if submitted:

                if not email or not password:
                    st.warning("Please enter your email and password.")

                else:

                    result = api_post(
                        "/auth/login",
                        {
                            "email": email,
                            "password": password
                        }
                    )

                    if result and result.get("access_token"):

                        st.session_state.auth_token = result["access_token"]

                        user_result = api_get("/auth/me")

                        if user_result:

                            user = user_result.get("user", user_result)

                            st.session_state.logged_in_user = user

                            role = user.get("role")
                            user_id = user.get("user_id")

                            if role in ["donor", "volunteer", "ngo"] and user_id:
                                st.session_state[f"{role}_id"] = user_id

                            st.success("Welcome to WarmthConnect!")
                            st.rerun()

                        else:
                            st.session_state.auth_token = None
                            st.session_state.logged_in_user = None

                    else:
                        st.error("Invalid email or password.")

        else:

            st.markdown("### Join WarmthConnect")
            st.caption("Create your account and become part of the community.")

            with st.form("register_form"):

                name = st.text_input(
                    "Full Name",
                    placeholder="Your full name"
                )

                email = st.text_input(
                    "Email Address",
                    placeholder="Your email address"
                )

                password = st.text_input(
                    "Create Password",
                    type="password",
                    placeholder="Minimum 8 characters"
                )

                role = st.selectbox(
                    "Choose Your Role",
                    ["donor", "volunteer", "ngo"]
                )

                location = st.text_input(
                    "Location",
                    placeholder="City / Area"
                )

                organization_name = ""

                if role == "ngo":
                    organization_name = st.text_input(
                        "Organization Name"
                    )

                submitted = st.form_submit_button(
                    "Create My Account →",
                    use_container_width=True
                )

            if submitted:

                if not name or not email or not password or not location:
                    st.warning("Please complete all required fields.")

                elif len(password) < 8:
                    st.warning("Password must contain at least 8 characters.")

                else:

                    user_data = {
                        "name": name,
                        "email": email,
                        "password": password,
                        "role": role,
                        "location": location,
                        "organization_name": organization_name or None
                    }

                    result = api_post("/users", user_data)

                    if result:
                        st.success(
                            "Account created successfully! "
                            "Please switch to Login."
                        )

        st.markdown("</div>", unsafe_allow_html=True)


# ==================================================
# HOME DASHBOARD
# ==================================================

def home_dashboard():

    user = st.session_state.logged_in_user

    st.markdown(
        f"""
        <div class="hero">
            <div class="small-heading">YOUR COMMUNITY DASHBOARD</div>
            <h1>Welcome, {user.get('name', 'Friend')}!</h1>
            <p>
            Together, we can bring warmth to those who need it most.
            Thank you for being part of WarmthConnect.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    donations = get_list(api_get("/donations/"))
    requests_list = get_list(api_get("/requests/"))
    allocations = get_list(api_get("/allocations/"))

    col1, col2, col3 = st.columns(3)

    with col1:
        stat_card("TOTAL DONATIONS", len(donations))

    with col2:
        stat_card("BENEFICIARY REQUESTS", len(requests_list))

    with col3:
        stat_card("TOTAL ALLOCATIONS", len(allocations))

    st.write("")

    section_title(
        "How WarmthConnect Works",
        "Three important roles working together to spread warmth."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="info-card">
            <h3> Donors</h3>
            <p>
            Share blankets, sweaters and winter essentials.
            Register donations and upload photos to help
            NGOs coordinate collection.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="info-card">
            <h3> Volunteers</h3>
            <p>
            Register beneficiary requests for people who
            need winter essentials, including those without
            internet access.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="info-card">
            <h3> NGOs & Shelters</h3>
            <p>
            Find suitable donations, coordinate allocations
            and track the distribution of winter essentials.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    section_title("Our Purpose")

    st.info(
        "WarmthConnect helps communities coordinate winter donations "
        "and connect available essentials with beneficiary requests."
    )


# ==================================================
# DONOR DASHBOARD
# ==================================================

def donor_dashboard():

    user = st.session_state.logged_in_user
    donor_id = st.session_state.donor_id

    st.markdown(
        f"""
        <div class="hero">
            <div class="small-heading">DONOR PORTAL</div>
            <h1>Welcome, {user.get('name', 'Donor')}!</h1>
            <p>Your generosity can make someone's winter warmer.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    donations = get_list(api_get("/donations/"))

    my_donations = [
        donation for donation in donations
        if donation.get("donor_id") == donor_id
    ]

    total_items = sum(
        int(d.get("quantity", 0))
        for d in my_donations
    )

    c1, c2 = st.columns(2)

    with c1:
        stat_card("MY DONATIONS", len(my_donations))

    with c2:
        stat_card("ITEMS CONTRIBUTED", total_items)

    st.write("")

    section_title(
        "Register a Donation",
        "Tell us what you would like to contribute."
    )

    with st.form("donation_form"):

        c1, c2 = st.columns(2)

        with c1:

            item_type = st.selectbox(
                "Select Item",
                ITEM_TYPES
            )

            quantity = st.number_input(
                "Quantity",
                min_value=1,
                value=1,
                step=1
            )

        with c2:

            location = st.text_input(
                "Pickup Location",
                value=user.get("location", "")
            )

            uploaded_photo = st.file_uploader(
                "Donation Photo (Optional)",
                type=["jpg", "jpeg", "png"]
            )

        description = st.text_area(
            "Description",
            placeholder="Describe the items you are donating..."
        )

        submitted = st.form_submit_button(
            "Submit Donation →",
            use_container_width=True
        )

    if submitted:

        image_key = None

        if uploaded_photo:

            upload_result = api_upload_file(uploaded_photo)

            if upload_result:

                image_key = (
                    upload_result.get("image_key")
                    or upload_result.get("key")
                    or upload_result.get("s3_key")
                )

        if uploaded_photo and not image_key:

            st.warning(
                "Photo upload failed. Donation was not submitted."
            )

        elif not location.strip():

            st.warning("Please enter the donation location.")

        else:

            donation_data = {
                "donor_id": donor_id,
                "item_type": item_type,
                "quantity": int(quantity),
                "location": location,
                "description": description,
                "image_key": image_key
            }

            result = api_post(
                "/donations/",
                donation_data
            )

            if result:
                st.success("Your donation has been registered!")
                st.rerun()

    st.write("")

    section_title("My Donation History")

    if my_donations:

        for donation in my_donations:

            with st.container(border=True):

                c1, c2 = st.columns([3, 1])

                with c1:

                    st.markdown(
                        f"### {donation.get('item_type', 'Donation').replace('_', ' ').title()}"
                    )

                    st.write(
                        f"Quantity: **{donation.get('quantity', 0)}**"
                    )

                    st.write(
                        f"Location: {donation.get('location', 'N/A')}"
                    )

                    st.caption(
                        f"Status: {donation.get('status', 'Registered')}"
                    )

                with c2:

                    image_key = donation.get("image_key")

                    if image_key:

                        image_url = api_get_image_url(image_key)

                        if image_url:
                            st.image(image_url, width=130)

    else:
        st.info("Your donation history will appear here.")


# ==================================================
# VOLUNTEER DASHBOARD
# ==================================================

def volunteer_dashboard():

    user = st.session_state.logged_in_user
    volunteer_id = st.session_state.volunteer_id

    st.markdown(
        f"""
        <div class="hero">
            <div class="small-heading">VOLUNTEER PORTAL</div>
            <h1>Welcome, {user.get('name', 'Volunteer')}!</h1>
            <p>
            Your contribution helps connect people in need
            with essential winter support.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    requests_list = get_list(api_get("/requests/"))

    my_requests = [
        request for request in requests_list
        if request.get("volunteer_id") == volunteer_id
    ]

    col1, col2 = st.columns(2)

    with col1:
        stat_card("REGISTERED REQUESTS", len(my_requests))

    with col2:
        stat_card(
            "HIGH URGENCY REQUESTS",
            sum(
                1 for r in my_requests
                if r.get("urgency") == "high"
            )
        )

    st.write("")

    section_title(
        "Register Beneficiary Request",
        "Record the winter essentials required by a beneficiary."
    )

    st.info(
        "Volunteers can register requests on behalf of people "
        "who may not have smartphones or internet access."
    )

    with st.form("beneficiary_form"):

        c1, c2 = st.columns(2)

        with c1:

            item_type = st.selectbox(
                "Required Item",
                ITEM_TYPES
            )

            quantity = st.number_input(
                "Required Quantity",
                min_value=1,
                value=1,
                step=1
            )

            location = st.text_input(
                "Beneficiary Location",
                value=user.get("location", "")
            )

        with c2:

            urgency = st.selectbox(
                "Urgency Level",
                URGENCY_LEVELS
            )

            st.caption(
                "High urgency indicates a more immediate need."
            )

        description = st.text_area(
            "Additional Details",
            placeholder="Enter any additional information..."
        )

        submitted = st.form_submit_button(
            "Register Beneficiary Request →",
            use_container_width=True
        )

    if submitted:

        if not location.strip():
            st.warning("Please enter beneficiary location.")

        else:

            request_data = {
                "volunteer_id": volunteer_id,
                "item_type": item_type,
                "quantity": int(quantity),
                "location": location,
                "urgency": urgency,
                "description": description
            }

            result = api_post(
                "/requests/",
                request_data
            )

            if result:

                reference_id = (
                    result.get("request_id")
                    or result.get("reference_id")
                )

                st.success("Beneficiary request registered!")

                if reference_id:
                    st.info(f"Reference ID: {reference_id}")

                st.rerun()

    st.write("")

    section_title("My Beneficiary Requests")

    if my_requests:

        for request in my_requests:

            with st.container(border=True):

                st.markdown(
                    f"### {request.get('item_type', 'Request').replace('_', ' ').title()}"
                )

                c1, c2, c3 = st.columns(3)

                with c1:
                    st.write(f"**Quantity:** {request.get('quantity', 0)}")

                with c2:
                    st.write(f"**Location:** {request.get('location', 'N/A')}")

                with c3:
                    urgency = request.get("urgency", "medium").upper()

                    if urgency == "HIGH":
                        st.error(f"Urgency: {urgency}")
                    elif urgency == "MEDIUM":
                        st.warning(f"Urgency: {urgency}")
                    else:
                        st.success(f"Urgency: {urgency}")

                st.caption(
                    f"Status: {request.get('status', 'Pending')}"
                )

    else:
        st.info("Your registered requests will appear here.")


# ==================================================
# NGO DASHBOARD
# ==================================================

def ngo_dashboard():

    user = st.session_state.logged_in_user

    st.markdown(
        f"""
        <div class="hero">
            <div class="small-heading">NGO MANAGEMENT PORTAL</div>
            <h1>Welcome, {user.get('name', 'NGO Partner')}!</h1>
            <p>
            Coordinate donations, match beneficiary needs
            and manage winter distribution.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    donations = get_list(api_get("/donations/"))
    requests_list = get_list(api_get("/requests/"))
    allocations = get_list(api_get("/allocations/"))

    c1, c2, c3 = st.columns(3)

    with c1:
        stat_card("DONATIONS", len(donations))

    with c2:
        stat_card("BENEFICIARY REQUESTS", len(requests_list))

    with c3:
        stat_card("ALLOCATIONS", len(allocations))

    st.write("")

    # NGO TABS

    tab1, tab2, tab3, tab4 = st.tabs([
        "Overview",
        "Matching",
        "Allocations",
        "Distribution"
    ])

    # ----------------------------------------------
    # OVERVIEW
    # ----------------------------------------------

    with tab1:

        section_title("Beneficiary Requests")

        if requests_list:

            st.dataframe(
                pd.DataFrame(requests_list),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No beneficiary requests available.")

        section_title("Available Donations")

        if donations:

            for donation in donations:

                with st.container(border=True):

                    col1, col2 = st.columns([3, 1])

                    with col1:

                        st.markdown(
                            f"### {donation.get('item_type', 'Donation').replace('_', ' ').title()}"
                        )

                        st.write(
                            f"**Quantity:** {donation.get('quantity', 0)}"
                        )

                        st.write(
                            f"**Location:** {donation.get('location', 'N/A')}"
                        )

                        st.caption(
                            f"Status: {donation.get('status', 'Available')}"
                        )

                    with col2:

                        image_key = donation.get("image_key")

                        if image_key:

                            image_url = api_get_image_url(image_key)

                            if image_url:
                                st.image(image_url, width=130)

        else:
            st.info("No donations available.")

    # ----------------------------------------------
    # MATCHING
    # ----------------------------------------------

    with tab2:

        section_title(
            "Donation Matching",
            "Find donations that may fulfil beneficiary requests."
        )

        if requests_list:

            request_options = {
                (
                    f"{request.get('request_id', 'Unknown')} | "
                    f"{request.get('item_type', 'N/A')} | "
                    f"{request.get('location', 'N/A')}"
                ): request.get("request_id")
                for request in requests_list
                if request.get("request_id")
            }

            if request_options:

                selected_label = st.selectbox(
                    "Select Beneficiary Request",
                    list(request_options.keys())
                )

                selected_request_id = request_options[selected_label]

                if st.button(
                    "Find Matching Donations",
                    use_container_width=True
                ):

                    matches = api_get(
                        f"/matching/{selected_request_id}"
                    )

                    if matches is not None:

                        st.success("Matching results retrieved.")

                        st.json(matches)

                    else:
                        st.warning("No matching results available.")

            else:
                st.info("No valid request IDs available.")

        else:
            st.info("Register beneficiary requests first.")

    # ----------------------------------------------
    # ALLOCATIONS
    # ----------------------------------------------

    with tab3:

        section_title(
            "Create Donation Allocation",
            "Connect an available donation with a beneficiary request."
        )

        if donations and requests_list:

            donation_options = {
                (
                    f"{donation.get('donation_id', 'Unknown')} | "
                    f"{donation.get('item_type', 'N/A')} | "
                    f"Qty: {donation.get('quantity', 0)}"
                ): donation.get("donation_id")
                for donation in donations
                if donation.get("donation_id")
            }

            request_options = {
                (
                    f"{request.get('request_id', 'Unknown')} | "
                    f"{request.get('item_type', 'N/A')} | "
                    f"{request.get('location', 'N/A')}"
                ): request.get("request_id")
                for request in requests_list
                if request.get("request_id")
            }

            if donation_options and request_options:

                with st.form("allocation_form"):

                    selected_donation = st.selectbox(
                        "Choose Donation",
                        list(donation_options.keys())
                    )

                    selected_request = st.selectbox(
                        "Choose Beneficiary Request",
                        list(request_options.keys())
                    )

                    allocation_quantity = st.number_input(
                        "Allocation Quantity",
                        min_value=1,
                        value=1,
                        step=1
                    )

                    submitted = st.form_submit_button(
                        "Create Allocation",
                        use_container_width=True
                    )

                if submitted:

                    allocation_data = {
                        "donation_id": donation_options[selected_donation],
                        "request_id": request_options[selected_request],
                        "quantity": int(allocation_quantity)
                    }

                    result = api_post(
                        "/allocations/",
                        allocation_data
                    )

                    if result:
                        st.success("Allocation created successfully!")
                        st.rerun()

            else:
                st.warning("Valid donation and request IDs are required.")

        else:
            st.info(
                "Donations and beneficiary requests are required "
                "before creating an allocation."
            )

        section_title("Allocation History")

        if allocations:

            st.dataframe(
                pd.DataFrame(allocations),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No allocations recorded yet.")

    # ----------------------------------------------
    # DISTRIBUTION
    # ----------------------------------------------

    with tab4:

        section_title(
            "Distribution Management",
            "Update allocations after the items have been distributed."
        )

        if allocations:

            allocation_options = {
                (
                    f"{allocation.get('allocation_id', 'Unknown')} | "
                    f"Request: {allocation.get('request_id', 'N/A')} | "
                    f"Donation: {allocation.get('donation_id', 'N/A')}"
                ): allocation.get("allocation_id")
                for allocation in allocations
                if allocation.get("allocation_id")
            }

            if allocation_options:

                selected_allocation = st.selectbox(
                    "Select Allocation",
                    list(allocation_options.keys()),
                    key="distribution_allocation"
                )

                if st.button(
                    "Mark as Distributed",
                    use_container_width=True
                ):

                    allocation_id = allocation_options[selected_allocation]

                    result = api_put(
                        f"/allocations/{allocation_id}/distribute",
                        {}
                    )

                    if result:
                        st.success("Distribution marked as completed!")
                        st.rerun()

            else:
                st.info("No valid allocation IDs available.")

        else:
            st.info("No allocations available for distribution.")


# ==================================================
# MAIN APPLICATION
# ==================================================

def main():

    if not st.session_state.auth_token:

        authentication_page()
        st.stop()

    user = st.session_state.logged_in_user

    if not user:

        st.session_state.auth_token = None
        st.rerun()

    role = user.get("role")

    # SIDEBAR

    st.sidebar.markdown("""
    <div style="padding:15px 5px 22px 5px;">
        <div style="font-size:29px;font-weight:800;">
            ❄️ WarmthConnect
        </div>
        <div style="font-size:11px;color:#C5D2E3;">
            COMMUNITY CARE NETWORK
        </div>
    </div>
    """, unsafe_allow_html=True)

    show_api_status()

    st.sidebar.markdown("---")

    st.sidebar.markdown("### Account")

    st.sidebar.write(f"**{user.get('name', 'User')}**")

    st.sidebar.caption(role.upper())

    st.sidebar.caption(user.get("location", "Location not available"))

    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "MAIN MENU",
        ["Home", "My Dashboard"],
        label_visibility="visible"
    )

    st.sidebar.markdown("---")

    st.sidebar.markdown(
        "<div style='font-size:12px;color:#C5D2E3;'>"
        "Connecting kindness with community needs."
        "</div>",
        unsafe_allow_html=True
    )

    if st.sidebar.button(
        "Logout",
        use_container_width=True
    ):

        for key in [
            "auth_token",
            "logged_in_user",
            "donor_id",
            "volunteer_id",
            "ngo_id"
        ]:
            st.session_state[key] = None

        st.rerun()

    # PAGE CONTENT

    if page == "Home":

        home_dashboard()

    elif page == "My Dashboard":

        if role == "donor":
            donor_dashboard()

        elif role == "volunteer":
            volunteer_dashboard()

        elif role == "ngo":
            ngo_dashboard()

        else:
            st.error("Invalid user role.")

    st.markdown("""
    <div class="footer">
         WarmthConnect | Community-Assisted Winter Donation Platform
        <br>
        Connecting people. Sharing warmth. Spreading hope.
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
