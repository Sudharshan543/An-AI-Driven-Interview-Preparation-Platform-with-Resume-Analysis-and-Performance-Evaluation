#!/usr/bin/env python3
"""
MySQL Database Setup Script for Interview App
Run this script to create the MySQL database and user table
"""

import pymysql
from pymysql import Error
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_database():
    """Create MySQL database and user table"""
    try:
        # Connect to MySQL server (without specifying database)
        connection = pymysql.connect(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', '')
        )
        
        if connection.open:
            cursor = connection.cursor()
            
            # Create database if it doesn't exist
            db_name = os.getenv('MYSQL_DATABASE', 'interview_app_users')
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            print(f"✅ Database '{db_name}' created or already exists")
            
            # Switch to the created database
            cursor.execute(f"USE {db_name}")
            
            # Create users table
            create_table_query = """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(80) UNIQUE NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                name VARCHAR(100) NOT NULL,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL,
                login_attempts INT DEFAULT 0,
                locked_until TIMESTAMP NULL,
                INDEX idx_email (email),
                INDEX idx_username (username)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
            
            cursor.execute(create_table_query)
            print("✅ Users table created or already exists")
            
            # Create a sample admin user (optional)
            admin_email = 'admin@example.com'
            admin_password = 'admin123'  # Change this in production!
            
            # Check if admin user already exists
            cursor.execute("SELECT id FROM users WHERE email = %s", (admin_email,))
            if not cursor.fetchone():
                import hashlib
                password_hash = hashlib.sha256(admin_password.encode()).hexdigest()  # Temporary hash
                
                cursor.execute("""
                    INSERT INTO users (username, email, password_hash, name) 
                    VALUES (%s, %s, %s, %s)
                """, ('admin', admin_email, password_hash, 'Admin User'))
                
                print(f"✅ Sample admin user created: {admin_email}")
            else:
                print("ℹ️  Admin user already exists")
            
            connection.commit()
            print("✅ Database setup completed successfully!")
            
    except Error as e:
        print(f"❌ Error setting up database: {e}")
        return False
        
    finally:
        if 'connection' in locals() and connection.open:
            cursor.close()
            connection.close()
            print("✅ MySQL connection closed")
    
    return True

def test_connection():
    """Test MySQL connection"""
    try:
        connection = pymysql.connect(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', ''),
            database=os.getenv('MYSQL_DATABASE', 'interview_app_users')
        )
        
        if connection.open:
            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE()")
            db_name = cursor.fetchone()[0]
            print(f"✅ Successfully connected to database: {db_name}")
            
            # Test table exists
            cursor.execute("SHOW TABLES LIKE 'users'")
            if cursor.fetchone():
                print("✅ Users table exists")
                cursor.execute("SELECT COUNT(*) FROM users")
                user_count = cursor.fetchone()[0]
                print(f"ℹ️  Current user count: {user_count}")
            else:
                print("❌ Users table does not exist")
            
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"❌ Connection test failed: {e}")
        return False

if __name__ == "__main__":
    print("🔧 MySQL Database Setup for Interview App")
    print("=" * 50)
    
    # Check environment variables
    required_vars = ['MYSQL_HOST', 'MYSQL_USER', 'MYSQL_DATABASE']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("Please set these in your .env file")
        exit(1)
    
    print(f"📍 Host: {os.getenv('MYSQL_HOST')}")
    print(f"👤 User: {os.getenv('MYSQL_USER')}")
    print(f"🗄️  Database: {os.getenv('MYSQL_DATABASE')}")
    print()
    
    # Create database and tables
    if create_database():
        print("\n🧪 Testing connection...")
        test_connection()
    else:
        print("\n❌ Setup failed. Please check your MySQL configuration.")
