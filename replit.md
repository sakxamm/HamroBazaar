# HamroBazaar - Nepali Marketplace

## Overview

HamroBazaar is a local marketplace application built for Nepal, featuring bilingual support (English and Nepali) for buying, selling, and bartering goods. The application is built using Streamlit as a web-based interface with SQLite for data persistence. It provides core marketplace functionality including user authentication, product listings, messaging capabilities, and administrative features. The platform emphasizes local commerce and includes unique features like barter options, which are culturally relevant to Nepali trading practices.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application with responsive layout
- **UI Components**: Wide layout with expandable sidebar navigation
- **Internationalization**: Complete bilingual support system with translation dictionaries
- **State Management**: Streamlit session state for user authentication and navigation
- **Visualization**: Plotly integration for charts and data visualization
- **Image Handling**: PIL (Python Imaging Library) for image processing and base64 encoding

### Backend Architecture
- **Application Layer**: Modular Python architecture with separated concerns
- **Database Layer**: SQLite with custom DatabaseManager class for connection pooling
- **Authentication**: Custom AuthManager with SHA-256 password hashing
- **Business Logic**: Utility functions for currency formatting, distance calculations, and category management

### Data Storage Solutions
- **Primary Database**: SQLite with tables for users, listings, messages, and ratings
- **Image Storage**: Base64 encoded images stored directly in database
- **Schema Design**: Relational model with foreign key relationships between users and their listings
- **Data Types**: Support for text, real numbers, boolean values, and timestamps

### Authentication and Authorization
- **Authentication Method**: Email and password-based system with password hashing
- **Validation**: Email format validation using regex patterns
- **Phone Validation**: Nepali-specific phone number format validation
- **Role-based Access**: User and admin role distinction
- **Session Management**: Streamlit session state for maintaining user context

### Core Features
- **Marketplace Functionality**: Product listing creation, browsing, and search
- **Barter System**: Support for non-monetary exchanges
- **Location-based Services**: Distance calculation using Haversine formula
- **Messaging System**: User-to-user communication capabilities
- **Administrative Tools**: Admin dashboard for user and listing management
- **Multilingual Support**: Complete translation system for English and Nepali

## External Dependencies

### Core Framework
- **Streamlit**: Web application framework for the entire user interface
- **SQLite3**: Built-in Python database engine for data persistence
- **Pandas**: Data manipulation and analysis for handling database queries
- **Plotly**: Interactive visualization library for charts and graphs

### Image and Media Processing
- **PIL (Pillow)**: Image processing and manipulation
- **Base64**: Image encoding for database storage
- **IO**: In-memory file handling for image operations

### Utility Libraries
- **Hashlib**: Password hashing and security functions
- **Datetime**: Date and time operations for timestamps
- **OS**: Operating system interface for file operations
- **Math**: Mathematical calculations for distance computations
- **Re**: Regular expressions for input validation

### Language and Localization
- **Custom Translation System**: Dictionary-based bilingual support without external translation services
- **Nepali Language Support**: Native character support and culturally appropriate formatting

### Future Integration Considerations
- **Payment Processing**: Designed to accommodate Nepali payment gateways
- **Cloud Storage**: Architecture supports migration from base64 to cloud-based image storage
- **Real-time Messaging**: Current structure can be extended with WebSocket support
- **Mobile Optimization**: Streamlit responsive design ready for mobile deployment