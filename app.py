import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from PIL import Image
import io
import base64
import hashlib
import os

# Import custom modules
from database import DatabaseManager
from auth import AuthManager
from translations import get_translation, LANGUAGES
from utils import format_currency, calculate_distance, get_categories

# Initialize session state
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'user_role' not in st.session_state:
    st.session_state.user_role = None
if 'language' not in st.session_state:
    st.session_state.language = 'en'
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'home'

# Initialize managers
db_manager = DatabaseManager()
auth_manager = AuthManager(db_manager)

def main():
    st.set_page_config(
        page_title="HamroBazaar - Nepali Marketplace",
        page_icon="🛒",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Language selector in sidebar
    with st.sidebar:
        st.markdown("### Language / भाषा")
        language = st.selectbox(
            "Select Language",
            options=['en', 'ne'],
            format_func=lambda x: LANGUAGES[x],
            index=0 if st.session_state.language == 'en' else 1,
            key='lang_selector'
        )
        if language != st.session_state.language:
            st.session_state.language = language
            st.rerun()
    
    # Main app header
    st.title(get_translation("app_title", st.session_state.language))
    st.markdown(get_translation("app_subtitle", st.session_state.language))
    
    # Authentication check
    if st.session_state.user_id is None:
        show_auth_page()
    else:
        show_main_app()

def show_auth_page():
    """Display authentication page"""
    tab1, tab2 = st.tabs([
        get_translation("login", st.session_state.language),
        get_translation("register", st.session_state.language)
    ])
    
    with tab1:
        show_login_form()
    
    with tab2:
        show_register_form()

def show_login_form():
    """Display login form"""
    st.subheader(get_translation("login", st.session_state.language))
    
    with st.form("login_form"):
        email = st.text_input(get_translation("email", st.session_state.language))
        password = st.text_input(
            get_translation("password", st.session_state.language),
            type="password"
        )
        submit = st.form_submit_button(get_translation("login", st.session_state.language))
        
        if submit:
            if email and password:
                user = auth_manager.authenticate_user(email, password)
                if user:
                    st.session_state.user_id = user['id']
                    st.session_state.user_role = user['role']
                    st.success(get_translation("login_success", st.session_state.language))
                    st.rerun()
                else:
                    st.error(get_translation("login_error", st.session_state.language))
            else:
                st.error(get_translation("fill_all_fields", st.session_state.language))

def show_register_form():
    """Display registration form"""
    st.subheader(get_translation("register", st.session_state.language))
    
    with st.form("register_form"):
        name = st.text_input(get_translation("full_name", st.session_state.language))
        email = st.text_input(get_translation("email", st.session_state.language))
        phone = st.text_input(get_translation("phone", st.session_state.language))
        location = st.text_input(get_translation("location", st.session_state.language))
        password = st.text_input(
            get_translation("password", st.session_state.language),
            type="password"
        )
        confirm_password = st.text_input(
            get_translation("confirm_password", st.session_state.language),
            type="password"
        )
        submit = st.form_submit_button(get_translation("register", st.session_state.language))
        
        if submit:
            if all([name, email, phone, location, password, confirm_password]):
                if password == confirm_password:
                    if auth_manager.register_user(name, email, phone, location, password):
                        st.success(get_translation("register_success", st.session_state.language))
                    else:
                        st.error(get_translation("register_error", st.session_state.language))
                else:
                    st.error(get_translation("password_mismatch", st.session_state.language))
            else:
                st.error(get_translation("fill_all_fields", st.session_state.language))

def show_main_app():
    """Display main application interface"""
    # Sidebar navigation
    with st.sidebar:
        st.markdown(f"### {get_translation('welcome', st.session_state.language)}")
        user_info = db_manager.get_user_by_id(st.session_state.user_id)
        if user_info:
            st.write(f"👤 {user_info['name']}")
        else:
            st.write("👤 User")
        
        # Navigation menu
        pages = {
            'home': get_translation('home', st.session_state.language),
            'listings': get_translation('my_listings', st.session_state.language),
            'create_listing': get_translation('create_listing', st.session_state.language),
            'messages': get_translation('messages', st.session_state.language),
            'profile': get_translation('profile', st.session_state.language),
        }
        
        if st.session_state.user_role == 'admin':
            pages['admin'] = get_translation('admin_dashboard', st.session_state.language)
        
        selected_page = st.selectbox(
            get_translation('navigation', st.session_state.language),
            options=list(pages.keys()),
            format_func=lambda x: pages[x],
            index=list(pages.keys()).index(st.session_state.current_page) if st.session_state.current_page in pages else 0
        )
        
        if selected_page != st.session_state.current_page:
            st.session_state.current_page = selected_page
            st.rerun()
        
        # Logout button
        if st.button(get_translation("logout", st.session_state.language)):
            st.session_state.user_id = None
            st.session_state.user_role = None
            st.session_state.current_page = 'home'
            st.rerun()
    
    # Main content area
    if st.session_state.current_page == 'home':
        show_home_page()
    elif st.session_state.current_page == 'listings':
        show_my_listings()
    elif st.session_state.current_page == 'create_listing':
        show_create_listing()
    elif st.session_state.current_page == 'messages':
        show_messages()
    elif st.session_state.current_page == 'profile':
        show_profile()
    elif st.session_state.current_page == 'admin' and st.session_state.user_role == 'admin':
        show_admin_dashboard()

def show_home_page():
    """Display home page with listings"""
    st.header(get_translation("marketplace", st.session_state.language))
    
    # Search and filter section
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        search_query = st.text_input(
            get_translation("search_products", st.session_state.language),
            placeholder=get_translation("search_placeholder", st.session_state.language)
        )
    
    with col2:
        categories = get_categories(st.session_state.language)
        selected_category = st.selectbox(
            get_translation("category", st.session_state.language),
            options=['all'] + list(categories.keys()),
            format_func=lambda x: get_translation("all_categories", st.session_state.language) if x == 'all' else categories[x]
        )
    
    with col3:
        location_filter = st.text_input(get_translation("location", st.session_state.language))
    
    # Fetch and display listings
    listings = db_manager.get_listings(
        search_query=search_query if search_query else None,
        category=selected_category if selected_category != 'all' else None,
        location=location_filter if location_filter else None
    )
    
    if listings:
        # Display listings in grid
        cols_per_row = 3
        for i in range(0, len(listings), cols_per_row):
            cols = st.columns(cols_per_row)
            for j, listing in enumerate(listings[i:i+cols_per_row]):
                with cols[j]:
                    show_listing_card(listing)
    else:
        st.info(get_translation("no_listings_found", st.session_state.language))

def show_listing_card(listing):
    """Display individual listing card"""
    with st.container():
        st.markdown(f"### {listing['title']}")
        
        # Display image if available
        if listing['image_data']:
            try:
                image_data = base64.b64decode(listing['image_data'])
                image = Image.open(io.BytesIO(image_data))
                st.image(image, use_column_width=True)
            except:
                st.write("📷 " + get_translation("image_unavailable", st.session_state.language))
        
        st.write(f"💰 {format_currency(listing['price'], st.session_state.language)}")
        st.write(f"📍 {listing['location']}")
        st.write(f"👤 {listing['seller_name']}")
        
        if listing['barter_option']:
            st.write("🔄 " + get_translation("barter_available", st.session_state.language))
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button(get_translation("view_details", st.session_state.language), key=f"view_{listing['id']}"):
                show_listing_details(listing)
        with col2:
            if st.button(get_translation("contact_seller", st.session_state.language), key=f"contact_{listing['id']}"):
                start_conversation(listing['seller_id'], listing['id'])

def show_listing_details(listing):
    """Display detailed listing view"""
    st.subheader(listing['title'])
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if listing['image_data']:
            try:
                image_data = base64.b64decode(listing['image_data'])
                image = Image.open(io.BytesIO(image_data))
                st.image(image, use_column_width=True)
            except:
                st.write("📷 " + get_translation("image_unavailable", st.session_state.language))
        
        st.write(f"**{get_translation('description', st.session_state.language)}:**")
        st.write(listing['description'])
    
    with col2:
        st.write(f"**{get_translation('price', st.session_state.language)}:** {format_currency(listing['price'], st.session_state.language)}")
        st.write(f"**{get_translation('category', st.session_state.language)}:** {listing['category']}")
        st.write(f"**{get_translation('location', st.session_state.language)}:** {listing['location']}")
        st.write(f"**{get_translation('seller', st.session_state.language)}:** {listing['seller_name']}")
        st.write(f"**{get_translation('posted_date', st.session_state.language)}:** {listing['created_at']}")
        
        if listing['barter_option']:
            st.success(get_translation("barter_available", st.session_state.language))
        
        if st.button(get_translation("contact_seller", st.session_state.language)):
            start_conversation(listing['seller_id'], listing['id'])

def show_my_listings():
    """Display user's listings"""
    st.header(get_translation("my_listings", st.session_state.language))
    
    listings = db_manager.get_user_listings(st.session_state.user_id)
    
    if listings:
        for listing in listings:
            with st.expander(f"{listing['title']} - {format_currency(listing['price'], st.session_state.language)}"):
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.write(f"**{get_translation('description', st.session_state.language)}:** {listing['description']}")
                    st.write(f"**{get_translation('location', st.session_state.language)}:** {listing['location']}")
                
                with col2:
                    st.write(f"**{get_translation('category', st.session_state.language)}:** {listing['category']}")
                    st.write(f"**{get_translation('status', st.session_state.language)}:** {listing['status']}")
                
                with col3:
                    if st.button(get_translation("edit", st.session_state.language), key=f"edit_{listing['id']}"):
                        st.session_state.edit_listing_id = listing['id']
                        st.session_state.current_page = 'create_listing'
                        st.rerun()
                    
                    if st.button(get_translation("delete", st.session_state.language), key=f"delete_{listing['id']}"):
                        if db_manager.delete_listing(listing['id']):
                            st.success(get_translation("listing_deleted", st.session_state.language))
                            st.rerun()
    else:
        st.info(get_translation("no_listings", st.session_state.language))
        if st.button(get_translation("create_first_listing", st.session_state.language)):
            st.session_state.current_page = 'create_listing'
            st.rerun()

def show_create_listing():
    """Display listing creation/edit form"""
    edit_mode = 'edit_listing_id' in st.session_state
    
    if edit_mode:
        st.header(get_translation("edit_listing", st.session_state.language))
        listing = db_manager.get_listing_by_id(st.session_state.edit_listing_id)
        if not listing:
            listing = {}
    else:
        st.header(get_translation("create_listing", st.session_state.language))
        listing = {}
    
    with st.form("listing_form"):
        title = st.text_input(
            get_translation("title", st.session_state.language),
            value=listing.get('title', '')
        )
        
        description = st.text_area(
            get_translation("description", st.session_state.language),
            value=listing.get('description', ''),
            height=100
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            categories = get_categories(st.session_state.language)
            category = st.selectbox(
                get_translation("category", st.session_state.language),
                options=list(categories.keys()),
                format_func=lambda x: categories[x],
                index=list(categories.keys()).index(listing.get('category', list(categories.keys())[0])) if listing.get('category') in categories else 0
            )
            
            price = st.number_input(
                get_translation("price", st.session_state.language),
                min_value=0.0,
                value=float(listing.get('price', 0))
            )
        
        with col2:
            location = st.text_input(
                get_translation("location", st.session_state.language),
                value=listing.get('location', '')
            )
            
            barter_option = st.checkbox(
                get_translation("allow_barter", st.session_state.language),
                value=listing.get('barter_option', False)
            )
        
        # Image upload
        uploaded_file = st.file_uploader(
            get_translation("upload_image", st.session_state.language),
            type=['png', 'jpg', 'jpeg'],
            help=get_translation("image_help", st.session_state.language)
        )
        
        submit = st.form_submit_button(
            get_translation("update_listing", st.session_state.language) if edit_mode 
            else get_translation("create_listing", st.session_state.language)
        )
        
        if submit:
            if all([title, description, category, location]) and price >= 0:
                image_data = None
                if uploaded_file:
                    try:
                        image = Image.open(uploaded_file)
                        # Resize image for storage efficiency
                        image.thumbnail((800, 600), Image.Resampling.LANCZOS)
                        img_buffer = io.BytesIO()
                        image.save(img_buffer, format='JPEG', quality=85)
                        image_data = base64.b64encode(img_buffer.getvalue()).decode()
                    except Exception as e:
                        st.error(f"Error processing image: {str(e)}")
                        image_data = None
                
                if edit_mode:
                    success = db_manager.update_listing(
                        st.session_state.edit_listing_id,
                        title, description, price, category, location, barter_option, image_data
                    )
                    message = get_translation("listing_updated", st.session_state.language)
                else:
                    success = db_manager.create_listing(
                        st.session_state.user_id, title, description, price, 
                        category, location, barter_option, image_data
                    )
                    message = get_translation("listing_created", st.session_state.language)
                
                if success:
                    st.success(message)
                    if edit_mode:
                        del st.session_state.edit_listing_id
                    st.session_state.current_page = 'listings'
                    st.rerun()
                else:
                    st.error(get_translation("operation_failed", st.session_state.language))
            else:
                st.error(get_translation("fill_required_fields", st.session_state.language))

def show_messages():
    """Display messaging interface"""
    st.header(get_translation("messages", st.session_state.language))
    
    conversations = db_manager.get_user_conversations(st.session_state.user_id)
    
    if conversations:
        # Conversation selector
        selected_conversation = st.selectbox(
            get_translation("select_conversation", st.session_state.language),
            options=conversations,
            format_func=lambda x: f"{x['other_user_name']} - {x['listing_title']}"
        )
        
        if selected_conversation:
            show_conversation(selected_conversation)
    else:
        st.info(get_translation("no_conversations", st.session_state.language))

def show_conversation(conversation):
    """Display individual conversation"""
    st.subheader(f"{get_translation('conversation_with', st.session_state.language)} {conversation['other_user_name']}")
    st.write(f"**{get_translation('regarding', st.session_state.language)}:** {conversation['listing_title']}")
    
    # Messages display
    messages = db_manager.get_conversation_messages(conversation['id'])
    
    if messages:
        for message in messages:
            is_sender = message['sender_id'] == st.session_state.user_id
            
            with st.container():
                if is_sender:
                    st.markdown(f"**{get_translation('you', st.session_state.language)}** ({message['created_at']}):")
                    st.markdown(f"> {message['content']}")
                else:
                    st.markdown(f"**{message['sender_name']}** ({message['created_at']}):")
                    st.markdown(f"{message['content']}")
                st.markdown("---")
    
    # Send message form
    with st.form("send_message"):
        message_content = st.text_area(
            get_translation("type_message", st.session_state.language),
            height=100
        )
        send_button = st.form_submit_button(get_translation("send_message", st.session_state.language))
        
        if send_button and message_content.strip():
            if db_manager.send_message(conversation['id'], st.session_state.user_id, message_content.strip()):
                st.success(get_translation("message_sent", st.session_state.language))
                st.rerun()
            else:
                st.error(get_translation("message_failed", st.session_state.language))

def start_conversation(seller_id, listing_id):
    """Start a new conversation with seller"""
    if seller_id == st.session_state.user_id:
        st.warning(get_translation("cannot_message_self", st.session_state.language))
        return
    
    conversation_id = db_manager.create_conversation(st.session_state.user_id, seller_id, listing_id)
    if conversation_id:
        st.success(get_translation("conversation_started", st.session_state.language))
        st.session_state.current_page = 'messages'
        st.rerun()

def show_profile():
    """Display user profile"""
    st.header(get_translation("profile", st.session_state.language))
    
    user_info = db_manager.get_user_by_id(st.session_state.user_id)
    
    if not user_info:
        st.error("User information not found")
        return
    
    with st.form("profile_form"):
        name = st.text_input(
            get_translation("full_name", st.session_state.language),
            value=user_info['name']
        )
        email = st.text_input(
            get_translation("email", st.session_state.language),
            value=user_info['email'],
            disabled=True
        )
        phone = st.text_input(
            get_translation("phone", st.session_state.language),
            value=user_info['phone']
        )
        location = st.text_input(
            get_translation("location", st.session_state.language),
            value=user_info['location']
        )
        
        update_button = st.form_submit_button(get_translation("update_profile", st.session_state.language))
        
        if update_button:
            if db_manager.update_user_profile(st.session_state.user_id, name, phone, location):
                st.success(get_translation("profile_updated", st.session_state.language))
                st.rerun()
            else:
                st.error(get_translation("update_failed", st.session_state.language))
    
    # User statistics
    st.subheader(get_translation("statistics", st.session_state.language))
    
    stats = db_manager.get_user_statistics(st.session_state.user_id)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(get_translation("total_listings", st.session_state.language), stats['total_listings'])
    
    with col2:
        st.metric(get_translation("active_listings", st.session_state.language), stats['active_listings'])
    
    with col3:
        st.metric(get_translation("total_messages", st.session_state.language), stats['total_messages'])

def show_admin_dashboard():
    """Display admin dashboard"""
    st.header(get_translation("admin_dashboard", st.session_state.language))
    
    # Overview metrics
    metrics = db_manager.get_platform_metrics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(get_translation("total_users", st.session_state.language), metrics['total_users'])
    
    with col2:
        st.metric(get_translation("total_listings", st.session_state.language), metrics['total_listings'])
    
    with col3:
        st.metric(get_translation("active_listings", st.session_state.language), metrics['active_listings'])
    
    with col4:
        st.metric(get_translation("total_messages", st.session_state.language), metrics['total_messages'])
    
    # Charts
    st.subheader(get_translation("analytics", st.session_state.language))
    
    # User registration trend
    user_trend = db_manager.get_user_registration_trend()
    if user_trend:
        fig_users = px.line(
            user_trend,
            x='date',
            y='count',
            title=get_translation("user_registrations", st.session_state.language)
        )
        st.plotly_chart(fig_users, use_container_width=True)
    
    # Category distribution
    category_dist = db_manager.get_category_distribution()
    if category_dist:
        fig_categories = px.pie(
            category_dist,
            values='count',
            names='category',
            title=get_translation("listings_by_category", st.session_state.language)
        )
        st.plotly_chart(fig_categories, use_container_width=True)
    
    # Recent activity
    st.subheader(get_translation("recent_activity", st.session_state.language))
    
    recent_listings = db_manager.get_recent_listings(limit=10)
    if recent_listings:
        df = pd.DataFrame(recent_listings)
        st.dataframe(df[['title', 'seller_name', 'category', 'price', 'created_at']], use_container_width=True)

if __name__ == "__main__":
    main()
