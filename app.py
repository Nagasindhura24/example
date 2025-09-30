import streamlit as st
import psycopg2
import hashlib
from datetime import datetime
import cv2
import numpy as np
# Removed: import base64 (not needed for URL method)

# ---------------- Background Image Configuration ----------------
# New: Updated to a soft, abstract, watercolor-style background that is easier on the eyes
# and complements the "Toonify" artistic theme.
BACKGROUND_IMAGE_URL = "https://img.freepik.com/free-vector/bright-gradient-background-geometric-colorful_361591-3785.jpg"

def set_background_image(image_url):
    """Sets a background image using CSS from a URL."""
    # Ensure there is a URL to prevent invalid CSS
    if image_url:
        # Use the standard CSS url() syntax
        image_style = f'url("{image_url}")'
    else:
        # Fallback to a light blue color if no valid URL is provided
        image_style = "#E7E7F3" 
        
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: {image_style};
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed; /* Keeps image still when scrolling */
        }}
        
        /* Targets the main content blocks and sets them to transparent to show the full image */
        .main .block-container {{
            background-color: transparent; 
            border-radius: 10px;
            padding: 2rem;
            margin: 1rem auto; /* Center the content block */
        }}
        
        /* Set header/sidebar elements to fully transparent */
        .stApp > header, .stApp > div:first-child > div:nth-child(2) {{ 
             background-color: transparent; 
        }}
        
        /* Custom CSS for Cover Page Titles */
        .cover-title {{
            font-size: 50px;
            font-weight: 800;
            color: #4A90E2; /* Streamlit-like Blue */
            text-align: center;
            margin-top: 50px;
            margin-bottom: 20px;
        }}
        .cover-subtitle {{
            font-size: 20px;
            color: #555555;
            text-align: center;
            margin-bottom: 50px;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# Apply the background style immediately
set_background_image(BACKGROUND_IMAGE_URL)


# ---------------- Page Config ----------------
st.set_page_config(page_title="Toonify", page_icon="🎨", layout="centered")

# ---------------- Hide Streamlit menu and footer ----------------
st.markdown(
    """
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------- Database Helpers ----------------
def get_db_connection():
    """Establish a connection to the PostgreSQL database."""
    # NOTE: Remember to configure your PostgreSQL database with the correct host, dbname, user, password, and port.
    try:
        # The password here is a placeholder and should be updated to your actual password.
        return psycopg2.connect(
            host="localhost",
            dbname="toonify",
            user="postgres",
            password="postgres", 
            port=5000,
        )
    except psycopg2.OperationalError as e:
        st.error(f"Database connection failed: {e}")
        return None

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(fname, lname, email, birthdate, phone, password):
    """Insert a new user record into the users table."""
    conn = get_db_connection()
    if conn is None:
        raise Exception("Database connection failed during user creation.")
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO users (email, first_name, last_name, birthdate, phone, password)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (email, fname, lname, birthdate, phone, hash_password(password)),
    )
    conn.commit()
    cur.close()
    conn.close()

def check_user(email, password):
    """Return True if credentials are correct."""
    conn = get_db_connection()
    if conn is None:
        return False
    cur = conn.cursor()
    cur.execute("SELECT password FROM users WHERE email=%s", (email,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row and row[0] == hash_password(password)

# ---------------- Cartoonify Helper ----------------
def cartoonify_image(image):
    """Applies a cartoon effect using OpenCV's median blur, adaptive thresholding, and bilateral filtering."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    # Get image edges (lines)
    edges = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9
    )
    # Smooth and simplify colors
    color = cv2.bilateralFilter(image, 9, 250, 250)
    # Combine colors with lines
    return cv2.bitwise_and(color, color, mask=edges)

# ---------------- Session Defaults ----------------
PAGES = ["✨ Welcome", "🆕 Sign Up", "🔑 Login", "🖼️ Generate"] 

# 'TargetPage' is the new state variable controlled by the code (buttons)
if "TargetPage" not in st.session_state:
    st.session_state.TargetPage = "✨ Welcome" # Default to Welcome Page
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_email" not in st.session_state:
    st.session_state.user_email = "Guest"


# ---------------- Sidebar Navigation ----------------
# Use TargetPage to set the initial index and sync the radio button
try:
    current_page_index = PAGES.index(st.session_state.TargetPage)
except ValueError:
    # Fallback in case TargetPage is an old, invalid value
    st.session_state.TargetPage = "✨ Welcome"
    current_page_index = 0

selected_page = st.sidebar.radio(
    "Navigate",
    PAGES,
    index=current_page_index,
    key="Navigate_Widget",
)

# Synchronize the TargetPage with the radio button's current selection
st.session_state.TargetPage = selected_page


# ================== WELCOME/COVER PAGE ==================
if st.session_state.TargetPage == "✨ Welcome":
    
    st.markdown('<p class="cover-title">🎨 Welcome to Toonify! 🚀</p>', unsafe_allow_html=True)
    st.markdown('<p class="cover-subtitle">Your AI-Powered Image Transformation Tool.<br>Turn your photos into stunning cartoons instantly.</p>', unsafe_allow_html=True)
    
    st.header("Get Started")

    col_w1, col_w2, col_w3 = st.columns([1, 2, 1])

    with col_w2:
        st.subheader("Ready to Create?")
        
        # Button 1: Login
        if st.button("🔑 Login to Continue", use_container_width=True):
            st.session_state.TargetPage = "🔑 Login"
            st.rerun()

        st.markdown("<p style='text-align: center;'>— OR —</p>", unsafe_allow_html=True)
        
        # Button 2: Sign Up
        if st.button("🆕 Create a New Account", use_container_width=True):
            st.session_state.TargetPage = "🆕 Sign Up"
            st.rerun()


# ================== SIGN UP PAGE ==================
elif st.session_state.TargetPage == "🆕 Sign Up":
    st.title("🆕 Create Your Toonify Account")

    # --- START: Form for data collection ---
    with st.form("signup_form"):
        col1, col2 = st.columns(2)
        with col1:
            fname = st.text_input("First Name")
            email = st.text_input("Email")
            phone = st.text_input("Phone Number")
        with col2:
            lname = st.text_input("Last Name")
            birthdate = st.date_input(
                "Birthdate",
                min_value=datetime(1900, 1, 1),
            )
        pwd = st.text_input("Password", type="password")
        pwd_confirm = st.text_input("Confirm Password", type="password")
        
        # The form submission button must be inside the form
        submitted = st.form_submit_button("Sign Up")
    # --- END: Form for data collection ---

    # --- START: Corrected Login Button (OUTSIDE THE FORM) ---
    st.markdown("---")
    st.subheader("Already have an account?")
    if st.button("🔑 Login here"): # Corrected logic: single button for navigation
        st.session_state.TargetPage = "🔑 Login"
        st.rerun()
    # --- END: Corrected Login Button ---
    
    if submitted:
        if not all([fname, lname, email, phone, pwd, pwd_confirm, birthdate]):
            st.error("Please fill out all fields.")
        elif pwd != pwd_confirm:
            st.error("Passwords do not match.")
        else:
            try:
                create_user(
                    fname,
                    lname,
                    email,
                    birthdate.strftime("%Y-%m-%d"),
                    phone,
                    pwd,
                )
                st.success("✅ Account created! Redirecting to Login...")
                st.session_state.TargetPage = "🔑 Login" 
                st.rerun() 
            except psycopg2.IntegrityError as e:
                # Assuming email is unique in the database
                if "duplicate key value" in str(e):
                    st.error("This email is already registered.")
                else:
                    st.error(f"Database error: {e}")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

# ================== LOGIN PAGE ==================
elif st.session_state.TargetPage == "🔑 Login":
    st.title("🔑 Login to Toonify")

    if st.session_state.logged_in:
        st.success(f"Logged in as {st.session_state.user_email}")
        if st.button("🖼️ Go to Image Upload"):
            st.session_state.TargetPage = "🖼️ Generate" 
            st.rerun() 
        if st.button("Logout"):
            # Clear all session state on logout
            st.session_state.logged_in = False
            st.session_state.user_email = "Guest"
            st.session_state.TargetPage = "✨ Welcome" 
            st.rerun() 
    else:
        email = st.text_input("Email")
        pwd = st.text_input("Password", type="password")
        if st.button("Login"):
            if check_user(email, pwd):
                st.session_state.logged_in = True
                st.session_state.user_email = email
                st.success("🎉 Login successful!")
                st.session_state.TargetPage = "🖼️ Generate" 
                st.rerun() 
            else:
                st.error("Invalid email or password.")

# ================== GENERATE PAGE ==================
elif st.session_state.TargetPage == "🖼️ Generate":
    st.title("🖼️ Generate Cartoon Image")

    if not st.session_state.logged_in:
        st.warning("⚠️ Please login first.")
        if st.button("Go to Login"):
            st.session_state.TargetPage = "🔑 Login" 
            st.rerun() 
    else:
        st.subheader(f"Welcome, {st.session_state.user_email}!")
        uploaded_file = st.file_uploader(
            "Upload an image (jpg, png)", type=["jpg", "jpeg", "png"]
        )
        if uploaded_file:
            # Read file into numpy array (OpenCV compatible format)
            file_bytes = np.frombuffer(uploaded_file.read(), np.uint8)
            img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

            # Display original image (convert BGR to RGB for correct Streamlit display)
            st.image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB),
                     caption="Original Image", width=300)

            # Process image
            with st.spinner('Cartoonifying your image...'):
                cartoon_img = cartoonify_image(img)
            
            # Display cartoon image
            st.image(cv2.cvtColor(cartoon_img, cv2.COLOR_BGR2RGB),
                     caption="Cartoon Image", width=300)

            # Prepare image for download
            # cv2.imencode returns a tuple (status, buffer). We need the buffer.
            # Then convert to bytes for the download button.
            _, buffer = cv2.imencode(".png", cartoon_img)
            
            st.download_button(
                "Download Cartoon Image",
                data=buffer.tobytes(),
                file_name="cartoon_image.png",
                mime="image/png",
            )
