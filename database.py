import sqlite3
import hashlib
import os
from datetime import datetime, timedelta
import pandas as pd

class DatabaseManager:
    def __init__(self, db_path="hamrobazaar.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT NOT NULL,
                location TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Listings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS listings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                seller_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                price REAL NOT NULL,
                category TEXT NOT NULL,
                location TEXT NOT NULL,
                barter_option BOOLEAN DEFAULT 0,
                image_data TEXT,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (seller_id) REFERENCES users (id)
            )
        ''')
        
        # Conversations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                buyer_id INTEGER NOT NULL,
                seller_id INTEGER NOT NULL,
                listing_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (buyer_id) REFERENCES users (id),
                FOREIGN KEY (seller_id) REFERENCES users (id),
                FOREIGN KEY (listing_id) REFERENCES listings (id)
            )
        ''')
        
        # Messages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                sender_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id) REFERENCES conversations (id),
                FOREIGN KEY (sender_id) REFERENCES users (id)
            )
        ''')
        
        # Ratings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ratings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rater_id INTEGER NOT NULL,
                rated_user_id INTEGER NOT NULL,
                listing_id INTEGER NOT NULL,
                rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
                review TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (rater_id) REFERENCES users (id),
                FOREIGN KEY (rated_user_id) REFERENCES users (id),
                FOREIGN KEY (listing_id) REFERENCES listings (id)
            )
        ''')
        
        conn.commit()
        
        # Create admin user if not exists
        cursor.execute("SELECT id FROM users WHERE email = 'admin@hamrobazaar.com'")
        if not cursor.fetchone():
            admin_password = hashlib.sha256("admin123".encode()).hexdigest()
            cursor.execute('''
                INSERT INTO users (name, email, phone, location, password_hash, role)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', ("Admin User", "admin@hamrobazaar.com", "+977-9800000000", "Kathmandu", admin_password, "admin"))
            conn.commit()
        
        conn.close()
    
    def get_user_by_email(self, email):
        """Get user by email"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    def create_user(self, name, email, phone, location, password_hash):
        """Create new user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO users (name, email, phone, location, password_hash)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, email, phone, location, password_hash))
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return user_id
        except sqlite3.IntegrityError:
            return None
    
    def update_user_profile(self, user_id, name, phone, location):
        """Update user profile"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users SET name = ?, phone = ?, location = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (name, phone, location, user_id))
            conn.commit()
            success = cursor.rowcount > 0
            conn.close()
            return success
        except:
            return False
    
    def get_listings(self, search_query=None, category=None, location=None, limit=50):
        """Get listings with optional filters"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT l.*, u.name as seller_name
            FROM listings l
            JOIN users u ON l.seller_id = u.id
            WHERE l.status = 'active'
        '''
        params = []
        
        if search_query:
            query += " AND (l.title LIKE ? OR l.description LIKE ?)"
            params.extend([f'%{search_query}%', f'%{search_query}%'])
        
        if category:
            query += " AND l.category = ?"
            params.append(category)
        
        if location:
            query += " AND l.location LIKE ?"
            params.append(f'%{location}%')
        
        query += " ORDER BY l.created_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        listings = cursor.fetchall()
        conn.close()
        return [dict(listing) for listing in listings]
    
    def get_listing_by_id(self, listing_id):
        """Get specific listing by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT l.*, u.name as seller_name
            FROM listings l
            JOIN users u ON l.seller_id = u.id
            WHERE l.id = ?
        ''', (listing_id,))
        listing = cursor.fetchone()
        conn.close()
        return dict(listing) if listing else None
    
    def get_user_listings(self, user_id):
        """Get listings created by user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM listings
            WHERE seller_id = ?
            ORDER BY created_at DESC
        ''', (user_id,))
        listings = cursor.fetchall()
        conn.close()
        return [dict(listing) for listing in listings]
    
    def create_listing(self, seller_id, title, description, price, category, location, barter_option, image_data):
        """Create new listing"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO listings (seller_id, title, description, price, category, location, barter_option, image_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (seller_id, title, description, price, category, location, barter_option, image_data))
            conn.commit()
            listing_id = cursor.lastrowid
            conn.close()
            return listing_id
        except:
            return None
    
    def update_listing(self, listing_id, title, description, price, category, location, barter_option, image_data):
        """Update existing listing"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if image_data:
                cursor.execute('''
                    UPDATE listings SET title = ?, description = ?, price = ?, category = ?, 
                                      location = ?, barter_option = ?, image_data = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (title, description, price, category, location, barter_option, image_data, listing_id))
            else:
                cursor.execute('''
                    UPDATE listings SET title = ?, description = ?, price = ?, category = ?, 
                                      location = ?, barter_option = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (title, description, price, category, location, barter_option, listing_id))
            
            conn.commit()
            success = cursor.rowcount > 0
            conn.close()
            return success
        except:
            return False
    
    def delete_listing(self, listing_id):
        """Delete listing"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM listings WHERE id = ?", (listing_id,))
            conn.commit()
            success = cursor.rowcount > 0
            conn.close()
            return success
        except:
            return False
    
    def get_user_conversations(self, user_id):
        """Get user's conversations"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.*, 
                   CASE 
                       WHEN c.buyer_id = ? THEN u_seller.name 
                       ELSE u_buyer.name 
                   END as other_user_name,
                   l.title as listing_title
            FROM conversations c
            JOIN users u_buyer ON c.buyer_id = u_buyer.id
            JOIN users u_seller ON c.seller_id = u_seller.id
            JOIN listings l ON c.listing_id = l.id
            WHERE c.buyer_id = ? OR c.seller_id = ?
            ORDER BY c.created_at DESC
        ''', (user_id, user_id, user_id))
        conversations = cursor.fetchall()
        conn.close()
        return [dict(conv) for conv in conversations]
    
    def create_conversation(self, buyer_id, seller_id, listing_id):
        """Create new conversation"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Check if conversation already exists
            cursor.execute('''
                SELECT id FROM conversations 
                WHERE buyer_id = ? AND seller_id = ? AND listing_id = ?
            ''', (buyer_id, seller_id, listing_id))
            
            existing = cursor.fetchone()
            if existing:
                conn.close()
                return existing[0]
            
            cursor.execute('''
                INSERT INTO conversations (buyer_id, seller_id, listing_id)
                VALUES (?, ?, ?)
            ''', (buyer_id, seller_id, listing_id))
            conn.commit()
            conversation_id = cursor.lastrowid
            conn.close()
            return conversation_id
        except:
            return None
    
    def get_conversation_messages(self, conversation_id):
        """Get messages for conversation"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT m.*, u.name as sender_name
            FROM messages m
            JOIN users u ON m.sender_id = u.id
            WHERE m.conversation_id = ?
            ORDER BY m.created_at ASC
        ''', (conversation_id,))
        messages = cursor.fetchall()
        conn.close()
        return [dict(msg) for msg in messages]
    
    def send_message(self, conversation_id, sender_id, content):
        """Send message in conversation"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO messages (conversation_id, sender_id, content)
                VALUES (?, ?, ?)
            ''', (conversation_id, sender_id, content))
            conn.commit()
            message_id = cursor.lastrowid
            conn.close()
            return message_id
        except:
            return None
    
    def get_user_statistics(self, user_id):
        """Get user statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total listings
        cursor.execute("SELECT COUNT(*) FROM listings WHERE seller_id = ?", (user_id,))
        total_listings = cursor.fetchone()[0]
        
        # Active listings
        cursor.execute("SELECT COUNT(*) FROM listings WHERE seller_id = ? AND status = 'active'", (user_id,))
        active_listings = cursor.fetchone()[0]
        
        # Total messages
        cursor.execute("SELECT COUNT(*) FROM messages WHERE sender_id = ?", (user_id,))
        total_messages = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_listings': total_listings,
            'active_listings': active_listings,
            'total_messages': total_messages
        }
    
    def get_platform_metrics(self):
        """Get platform-wide metrics for admin"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total users
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]
        
        # Total listings
        cursor.execute("SELECT COUNT(*) FROM listings")
        total_listings = cursor.fetchone()[0]
        
        # Active listings
        cursor.execute("SELECT COUNT(*) FROM listings WHERE status = 'active'")
        active_listings = cursor.fetchone()[0]
        
        # Total messages
        cursor.execute("SELECT COUNT(*) FROM messages")
        total_messages = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_users': total_users,
            'total_listings': total_listings,
            'active_listings': active_listings,
            'total_messages': total_messages
        }
    
    def get_user_registration_trend(self, days=30):
        """Get user registration trend for last N days"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DATE(created_at) as date, COUNT(*) as count
            FROM users
            WHERE created_at >= date('now', '-{} days')
            GROUP BY DATE(created_at)
            ORDER BY date
        '''.format(days))
        
        data = cursor.fetchall()
        conn.close()
        
        return [{'date': row[0], 'count': row[1]} for row in data]
    
    def get_category_distribution(self):
        """Get distribution of listings by category"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT category, COUNT(*) as count
            FROM listings
            WHERE status = 'active'
            GROUP BY category
            ORDER BY count DESC
        ''')
        
        data = cursor.fetchall()
        conn.close()
        
        return [{'category': row[0], 'count': row[1]} for row in data]
    
    def get_recent_listings(self, limit=10):
        """Get recent listings for admin dashboard"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT l.title, u.name as seller_name, l.category, l.price, l.created_at
            FROM listings l
            JOIN users u ON l.seller_id = u.id
            ORDER BY l.created_at DESC
            LIMIT ?
        ''', (limit,))
        
        listings = cursor.fetchall()
        conn.close()
        
        return [dict(listing) for listing in listings]
