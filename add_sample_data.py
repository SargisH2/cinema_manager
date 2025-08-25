#!/usr/bin/env python3
"""
Script to add sample data directly to the database.

This script bypasses the API and adds sample data directly to the SQLite database.
It creates default admin user, sample rooms, movies, and schedules for testing
and demonstration purposes.
"""

import sys
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Add the current directory to Python path so we can import from app
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from app.database import SessionLocal, engine
    from app.models import Base, Room, Movie, Schedule, Admin
    from app.auth import get_password_hash
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure you're running this script from the cinema_manager directory")
    sys.exit(1)


def create_sample_data() -> None:
    """Create sample data directly in the database.
    
    This function creates:
    - Default admin user (admin/admin123)
    - Sample rooms (Red Room, Blue Room, Green Room)
    - Sample movies (The Adventure, Ghost Hunters, etc.)
    - Sample schedules for the next two days
    """
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        print("Adding sample data to Cinema Manager...")
        
        # Create admin user
        admin = db.query(Admin).filter(Admin.username == "admin").first()
        if not admin:
            admin = Admin(
                username="admin",
                email="admin@cinema.com",
                hashed_password=get_password_hash("admin123"),
                is_active=True
            )
            db.add(admin)
            db.commit()
            print("Created admin user: admin/admin123")
        
        # Create sample rooms
        existing_rooms = db.query(Room).count()
        if existing_rooms == 0:
            rooms_data: List[Dict[str, Any]] = [
                {
                    "name": "Red Room",
                    "color": "#dc3545",
                    "rows": 10,
                    "seats_per_row": 8,
                    "description": "Premium room"
                },
                {
                    "name": "Blue Room",
                    "color": "#007bff",
                    "rows": 12,
                    "seats_per_row": 10,
                    "description": "3D Room"
                },
                {
                    "name": "Green Room",
                    "color": "#28a745",
                    "rows": 8,
                    "seats_per_row": 6,
                    "description": "Standard room"
                }
            ]
            
            for room_data in rooms_data:
                room = Room(**room_data)
                db.add(room)
                print(f"Created room: {room_data['name']}")
            
            db.commit()
        
        # Create sample movies
        existing_movies = db.query(Movie).count()
        if existing_movies == 0:
            movies_data: List[Dict[str, Any]] = [
                {
                    "title": "The Adventure",
                    "poster_url": "https://via.placeholder.com/300x450/ff6b6b/ffffff?text=Adventure",
                    "description": "An epic journey through uncharted territories",
                    "duration_minutes": 120,
                    "genre": "Adventure",
                    "director": "Alex Freeman",
                    "release_year": 2024
                },
                {
                    "title": "Ghost Hunters",
                    "poster_url": "https://via.placeholder.com/300x450/4ecdc4/ffffff?text=Mystery",
                    "description": "A thrilling mystery that will keep you guessing until the end",
                    "duration_minutes": 95,
                    "genre": "Mystery",
                    "director": "Jimmy Indian",
                    "release_year": 2024
                },
                {
                    "title": "The hatik of the nur",
                    "poster_url": "https://via.placeholder.com/300x450/ffe66d/000000?text=Comedy",
                    "description": "Laugh out loud comedy that will brighten your day",
                    "duration_minutes": 105,
                    "genre": "Comedy",
                    "director": "Sam Louis",
                    "release_year": 2024
                },
                {
                    "title": "Iron Man 4",
                    "poster_url": "https://via.placeholder.com/300x450/95e1d3/ffffff?text=Sci-Fi",
                    "description": "Journey to the stars in this groundbreaking science fiction film",
                    "duration_minutes": 135,
                    "genre": "Science Fiction",
                    "director": "Leo Messi",
                    "release_year": 2024
                }
            ]
            
            for movie_data in movies_data:
                movie = Movie(**movie_data)
                db.add(movie)
                print(f"Created movie: {movie_data['title']}")
            
            db.commit()
        
        # Create sample schedules
        existing_schedules = db.query(Schedule).count()
        if existing_schedules == 0:
            rooms = db.query(Room).all()
            movies = db.query(Movie).all()
            
            if rooms and movies:
                today = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
                tomorrow = today + timedelta(days=1)
                
                schedule_times: List[tuple[datetime, int]] = [
                    (today.replace(hour=12, minute=0), 0),  # 12:00 PM
                    (today.replace(hour=14, minute=0), 1),  # 2:00 PM
                    (today.replace(hour=16, minute=30), 2), # 4:30 PM
                    (today.replace(hour=19, minute=0), 3),  # 7:00 PM
                    (tomorrow.replace(hour=12, minute=0), 0),  # 12:00 PM
                    (tomorrow.replace(hour=14, minute=0), 1),  # 2:00 PM
                    (tomorrow.replace(hour=16, minute=30), 2), # 4:30 PM
                    (tomorrow.replace(hour=19, minute=0), 3),  # 7:00 PM
                ]
                
                for i, (start_time, movie_index) in enumerate(schedule_times):
                    if movie_index < len(movies) and i % len(rooms) < len(rooms):
                        movie = movies[movie_index]
                        room = rooms[i % len(rooms)]
                        end_time = start_time + timedelta(minutes=movie.duration_minutes)
                        
                        schedule = Schedule(
                            room_id=room.id,
                            movie_id=movie.id,
                            start_time=start_time,
                            end_time=end_time,
                            price=12 + (i % 3) * 2  # Varying prices
                        )
                        db.add(schedule)
                        print(f"Created schedule: {movie.title} in {room.name} at {start_time.strftime('%H:%M')}")
                
                db.commit()
        
        print()
        print("Sample data creation completed!")
        print("You can now visit http://localhost:8000 to see the cinema manager in action.")
        print("Admin panel: http://localhost:8000/admin (username: admin, password: admin123)")
        
    except Exception as e:
        print(f"Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    create_sample_data()
