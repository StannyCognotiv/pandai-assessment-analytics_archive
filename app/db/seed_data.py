from models import User
from db_conn import session
from datetime import date

def seed_database():
    if session.query(User).count() == 0:
        print("Seeding initial data...")
        
        # Insert seed data
        users = [
            User(name="Alice", date=date(2025, 3, 12), description="First user."),
            User(name="Bob", date=date(2025, 3, 13), description="Second user."),
        ]
        
        session.add_all(users)
        session.commit()
        print("Database seeded successfully!")
    else:
        print("Database already has data. Skipping seeding.")
    
    session.close()

if __name__ == "__main__":
    seed_database()
