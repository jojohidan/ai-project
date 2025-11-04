import sqlite3
import hashlib
from datetime import datetime
import os

class Database:
    def __init__(self, db_name="loma.db"):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Table des utilisateurs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table des maisons
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS houses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                quartier TEXT NOT NULL,
                nature TEXT NOT NULL,
                bedrooms INTEGER,
                bathrooms INTEGER,
                surface REAL,
                image_path TEXT,
                available BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (owner_id) REFERENCES users (id)
            )
        ''')
        
        # Table des messages
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER NOT NULL,
                receiver_id INTEGER NOT NULL,
                house_id INTEGER,
                message TEXT NOT NULL,
                read BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (sender_id) REFERENCES users (id),
                FOREIGN KEY (receiver_id) REFERENCES users (id),
                FOREIGN KEY (house_id) REFERENCES houses (id)
            )
        ''')
        
        # Table des notifications
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                read BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Ajouter des données de test
        self.add_sample_data()
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username, email, password, phone=""):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            hashed_password = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, email, password, phone)
                VALUES (?, ?, ?, ?)
            ''', (username, email, hashed_password, phone))
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return True, user_id
        except sqlite3.IntegrityError:
            conn.close()
            return False, "Nom d'utilisateur ou email déjà utilisé"
    
    def login_user(self, username, password):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        hashed_password = self.hash_password(password)
        cursor.execute('''
            SELECT id, username, email FROM users
            WHERE username = ? AND password = ?
        ''', (username, hashed_password))
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return True, {"id": user[0], "username": user[1], "email": user[2]}
        return False, "Nom d'utilisateur ou mot de passe incorrect"
    
    def add_house(self, owner_id, title, description, price, quartier, nature, bedrooms=1, bathrooms=1, surface=50):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO houses (owner_id, title, description, price, quartier, nature, bedrooms, bathrooms, surface)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (owner_id, title, description, price, quartier, nature, bedrooms, bathrooms, surface))
        
        conn.commit()
        house_id = cursor.lastrowid
        conn.close()
        return house_id
    
    def search_houses(self, min_price=0, max_price=999999999, quartier="", nature=""):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT h.*, u.username, u.phone, u.email
            FROM houses h
            JOIN users u ON h.owner_id = u.id
            WHERE h.available = 1 AND h.price >= ? AND h.price <= ?
        '''
        params = [min_price, max_price]
        
        if quartier and quartier != "Tous":
            query += " AND h.quartier = ?"
            params.append(quartier)
        
        if nature and nature != "Tous":
            query += " AND h.nature = ?"
            params.append(nature)
        
        query += " ORDER BY h.created_at DESC"
        
        cursor.execute(query, params)
        houses = cursor.fetchall()
        conn.close()
        
        return houses
    
    def get_house_by_id(self, house_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT h.*, u.username, u.phone, u.email, u.id as owner_user_id
            FROM houses h
            JOIN users u ON h.owner_id = u.id
            WHERE h.id = ?
        ''', (house_id,))
        
        house = cursor.fetchone()
        conn.close()
        return house
    
    def send_message(self, sender_id, receiver_id, house_id, message):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO messages (sender_id, receiver_id, house_id, message)
            VALUES (?, ?, ?, ?)
        ''', (sender_id, receiver_id, house_id, message))
        
        # Créer une notification
        cursor.execute('''
            INSERT INTO notifications (user_id, message)
            VALUES (?, ?)
        ''', (receiver_id, f"Nouveau message concernant une propriété"))
        
        conn.commit()
        conn.close()
    
    def get_messages(self, user1_id, user2_id, house_id=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if house_id:
            cursor.execute('''
                SELECT m.*, u.username as sender_name
                FROM messages m
                JOIN users u ON m.sender_id = u.id
                WHERE ((m.sender_id = ? AND m.receiver_id = ?) OR (m.sender_id = ? AND m.receiver_id = ?))
                AND m.house_id = ?
                ORDER BY m.created_at ASC
            ''', (user1_id, user2_id, user2_id, user1_id, house_id))
        else:
            cursor.execute('''
                SELECT m.*, u.username as sender_name
                FROM messages m
                JOIN users u ON m.sender_id = u.id
                WHERE (m.sender_id = ? AND m.receiver_id = ?) OR (m.sender_id = ? AND m.receiver_id = ?)
                ORDER BY m.created_at ASC
            ''', (user1_id, user2_id, user2_id, user1_id))
        
        messages = cursor.fetchall()
        
        # Marquer les messages comme lus
        cursor.execute('''
            UPDATE messages SET read = 1
            WHERE receiver_id = ? AND sender_id = ?
        ''', (user1_id, user2_id))
        
        conn.commit()
        conn.close()
        
        return messages
    
    def get_unread_message_count(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) FROM messages
            WHERE receiver_id = ? AND read = 0
        ''', (user_id,))
        
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def get_unread_notifications(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM notifications
            WHERE user_id = ? AND read = 0
            ORDER BY created_at DESC
        ''', (user_id,))
        
        notifications = cursor.fetchall()
        conn.close()
        return notifications
    
    def mark_notifications_read(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE notifications SET read = 1
            WHERE user_id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()
    
    def get_conversations(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT 
                CASE 
                    WHEN m.sender_id = ? THEN m.receiver_id 
                    ELSE m.sender_id 
                END as other_user_id,
                u.username,
                h.title as house_title,
                m.house_id,
                MAX(m.created_at) as last_message_time
            FROM messages m
            JOIN users u ON (CASE WHEN m.sender_id = ? THEN m.receiver_id ELSE m.sender_id END) = u.id
            LEFT JOIN houses h ON m.house_id = h.id
            WHERE m.sender_id = ? OR m.receiver_id = ?
            GROUP BY other_user_id, m.house_id
            ORDER BY last_message_time DESC
        ''', (user_id, user_id, user_id, user_id))
        
        conversations = cursor.fetchall()
        conn.close()
        return conversations
    
    def add_sample_data(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Vérifier si des données existent déjà
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return
        
        # Ajouter des utilisateurs de test
        users = [
            ("proprietaire1", "prop1@loma.com", self.hash_password("password123"), "0601020304"),
            ("proprietaire2", "prop2@loma.com", self.hash_password("password123"), "0605060708"),
            ("locataire1", "loc1@loma.com", self.hash_password("password123"), "0609101112"),
        ]
        
        cursor.executemany('''
            INSERT INTO users (username, email, password, phone)
            VALUES (?, ?, ?, ?)
        ''', users)
        
        # Ajouter des maisons de test
        houses = [
            (1, "Villa moderne avec piscine", "Magnifique villa de 200m² avec piscine, jardin et garage", 1500, "Plateau", "Location", 4, 3, 200),
            (1, "Appartement centre-ville", "Bel appartement de 80m² en plein centre-ville, proche de toutes commodités", 600, "Centre-ville", "Location", 2, 1, 80),
            (2, "Maison familiale spacieuse", "Grande maison de 150m² avec jardin, idéale pour famille", 900, "Cocody", "Location", 3, 2, 150),
            (2, "Studio meublé", "Studio de 35m² entièrement meublé et équipé", 300, "Marcory", "Location", 1, 1, 35),
            (1, "Duplex de luxe", "Superbe duplex de 180m² avec terrasse panoramique", 1800, "Riviera", "Location", 4, 3, 180),
            (2, "Appartement 3 pièces", "Appartement lumineux de 90m² avec balcon", 700, "Yopougon", "Location", 3, 2, 90),
        ]
        
        cursor.executemany('''
            INSERT INTO houses (owner_id, title, description, price, quartier, nature, bedrooms, bathrooms, surface)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', houses)
        
        conn.commit()
        conn.close()
