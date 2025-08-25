"""Database CRUD operations.

This module provides Create, Read, Update, Delete operations for all
database entities including rooms, movies, schedules, bookings, and admins.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import timedelta
from . import models, schemas
from .auth import get_password_hash


# Room CRUD operations
def get_rooms(db: Session, skip: int = 0, limit: int = 100) -> List[models.Room]:
    """Get a list of rooms with pagination.
    
    Args:
        db: Database session.
        skip: Number of records to skip.
        limit: Maximum number of records to return.
        
    Returns:
        List[models.Room]: List of room objects.
    """
    return db.query(models.Room).offset(skip).limit(limit).all()


def get_room(db: Session, room_id: int) -> Optional[models.Room]:
    """Get a single room by ID.
    
    Args:
        db: Database session.
        room_id: Room identifier.
        
    Returns:
        Optional[models.Room]: Room object if found, None otherwise.
    """
    return db.query(models.Room).filter(models.Room.id == room_id).first()


def create_room(db: Session, room: schemas.RoomCreate) -> models.Room:
    """Create a new room.
    
    Args:
        db: Database session.
        room: Room creation data.
        
    Returns:
        models.Room: Created room object.
    """
    db_room = models.Room(**room.model_dump())
    db.add(db_room)
    db.commit()
    db.refresh(db_room)
    return db_room


def update_room(db: Session, room_id: int, room: schemas.RoomUpdate) -> Optional[models.Room]:
    """Update an existing room.
    
    Args:
        db: Database session.
        room_id: Room identifier.
        room: Room update data.
        
    Returns:
        Optional[models.Room]: Updated room object if found, None otherwise.
    """
    db_room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if not db_room:
        return None
    
    update_data = room.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_room, field, value)
    
    db.commit()
    db.refresh(db_room)
    return db_room


def delete_room(db: Session, room_id: int) -> bool:
    """Delete a room.
    
    Args:
        db: Database session.
        room_id: Room identifier.
        
    Returns:
        bool: True if room was deleted, False if not found.
    """
    db_room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if db_room:
        db.delete(db_room)
        db.commit()
        return True
    return False


# Movie CRUD operations
def get_movies(db: Session, skip: int = 0, limit: int = 100) -> List[models.Movie]:
    """Get a list of movies with pagination.
    
    Args:
        db: Database session.
        skip: Number of records to skip.
        limit: Maximum number of records to return.
        
    Returns:
        List[models.Movie]: List of movie objects.
    """
    return db.query(models.Movie).offset(skip).limit(limit).all()


def get_movie(db: Session, movie_id: int) -> Optional[models.Movie]:
    """Get a single movie by ID.
    
    Args:
        db: Database session.
        movie_id: Movie identifier.
        
    Returns:
        Optional[models.Movie]: Movie object if found, None otherwise.
    """
    return db.query(models.Movie).filter(models.Movie.id == movie_id).first()


def create_movie(db: Session, movie: schemas.MovieCreate) -> models.Movie:
    """Create a new movie.
    
    Args:
        db: Database session.
        movie: Movie creation data.
        
    Returns:
        models.Movie: Created movie object.
    """
    db_movie = models.Movie(**movie.dict())
    db.add(db_movie)
    db.commit()
    db.refresh(db_movie)
    return db_movie


def update_movie(db: Session, movie_id: int, movie: schemas.MovieUpdate) -> Optional[models.Movie]:
    """Update an existing movie.
    
    Args:
        db: Database session.
        movie_id: Movie identifier.
        movie: Movie update data.
        
    Returns:
        Optional[models.Movie]: Updated movie object if found, None otherwise.
    """
    db_movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not db_movie:
        return None
    
    update_data = movie.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_movie, field, value)
    
    db.commit()
    db.refresh(db_movie)
    return db_movie


def delete_movie(db: Session, movie_id: int) -> bool:
    """Delete a movie.
    
    Args:
        db: Database session.
        movie_id: Movie identifier.
        
    Returns:
        bool: True if movie was deleted, False if not found.
    """
    db_movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if db_movie:
        db.delete(db_movie)
        db.commit()
        return True
    return False


# Schedule CRUD operations
def get_schedules(db: Session, skip: int = 0, limit: int = 100) -> List[models.Schedule]:
    """Get a list of schedules with pagination.
    
    Args:
        db: Database session.
        skip: Number of records to skip.
        limit: Maximum number of records to return.
        
    Returns:
        List[models.Schedule]: List of schedule objects.
    """
    return db.query(models.Schedule).offset(skip).limit(limit).all()


def get_schedules_by_room(db: Session, room_id: int) -> List[models.Schedule]:
    """Get all schedules for a specific room.
    
    Args:
        db: Database session.
        room_id: Room identifier.
        
    Returns:
        List[models.Schedule]: List of schedule objects for the room.
    """
    return db.query(models.Schedule).filter(models.Schedule.room_id == room_id).all()


def get_schedule(db: Session, schedule_id: int) -> Optional[models.Schedule]:
    """Get a single schedule by ID.
    
    Args:
        db: Database session.
        schedule_id: Schedule identifier.
        
    Returns:
        Optional[models.Schedule]: Schedule object if found, None otherwise.
    """
    return db.query(models.Schedule).filter(models.Schedule.id == schedule_id).first()


def create_schedule(db: Session, schedule: schemas.ScheduleCreate) -> models.Schedule:
    """Create a new schedule.
    
    Args:
        db: Database session.
        schedule: Schedule creation data.
        
    Returns:
        models.Schedule: Created schedule object.
        
    Raises:
        ValueError: If the specified movie is not found.
    """
    # Calculate end_time based on movie duration
    movie = get_movie(db, schedule.movie_id)
    if not movie:
        raise ValueError("Movie not found")
    
    end_time = schedule.start_time + timedelta(minutes=movie.duration_minutes)
    
    db_schedule = models.Schedule(
        **schedule.model_dump(),
        end_time=end_time
    )
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule


def update_schedule(db: Session, schedule_id: int, schedule: schemas.ScheduleUpdate) -> Optional[models.Schedule]:
    """Update an existing schedule.
    
    Args:
        db: Database session.
        schedule_id: Schedule identifier.
        schedule: Schedule update data.
        
    Returns:
        Optional[models.Schedule]: Updated schedule object if found, None otherwise.
    """
    db_schedule = db.query(models.Schedule).filter(models.Schedule.id == schedule_id).first()
    if not db_schedule:
        return None
    
    update_data = schedule.model_dump(exclude_unset=True)
    
    # Recalculate end_time if start_time or movie_id changed
    if 'start_time' in update_data or 'movie_id' in update_data:
        movie_id = update_data.get('movie_id', db_schedule.movie_id)
        start_time = update_data.get('start_time', db_schedule.start_time)
        movie = get_movie(db, movie_id)
        if movie:
            update_data['end_time'] = start_time + timedelta(minutes=movie.duration_minutes)
    
    for field, value in update_data.items():
        setattr(db_schedule, field, value)
    
    db.commit()
    db.refresh(db_schedule)
    return db_schedule


def delete_schedule(db: Session, schedule_id: int) -> bool:
    """Delete a schedule.
    
    Args:
        db: Database session.
        schedule_id: Schedule identifier.
        
    Returns:
        bool: True if schedule was deleted, False if not found.
    """
    db_schedule = db.query(models.Schedule).filter(models.Schedule.id == schedule_id).first()
    if db_schedule:
        db.delete(db_schedule)
        db.commit()
        return True
    return False


# Booking CRUD operations
def get_bookings(db: Session, skip: int = 0, limit: int = 100) -> List[models.Booking]:
    """Get a list of bookings with pagination.
    
    Args:
        db: Database session.
        skip: Number of records to skip.
        limit: Maximum number of records to return.
        
    Returns:
        List[models.Booking]: List of booking objects.
    """
    return db.query(models.Booking).offset(skip).limit(limit).all()


def get_bookings_by_schedule(db: Session, schedule_id: int) -> List[models.Booking]:
    """Get all bookings for a specific schedule.
    
    Args:
        db: Database session.
        schedule_id: Schedule identifier.
        
    Returns:
        List[models.Booking]: List of booking objects for the schedule.
    """
    return db.query(models.Booking).filter(models.Booking.schedule_id == schedule_id).all()


def get_booking(db: Session, booking_id: int) -> Optional[models.Booking]:
    """Get a single booking by ID.
    
    Args:
        db: Database session.
        booking_id: Booking identifier.
        
    Returns:
        Optional[models.Booking]: Booking object if found, None otherwise.
    """
    return db.query(models.Booking).filter(models.Booking.id == booking_id).first()


def create_booking(db: Session, booking: schemas.BookingCreate) -> models.Booking:
    """Create a new booking.
    
    Args:
        db: Database session.
        booking: Booking creation data.
        
    Returns:
        models.Booking: Created booking object.
        
    Raises:
        ValueError: If the seat is already booked.
    """
    # Check if seat is already booked
    existing_booking = db.query(models.Booking).filter(
        models.Booking.schedule_id == booking.schedule_id,
        models.Booking.row_number == booking.row_number,
        models.Booking.seat_number == booking.seat_number,
        models.Booking.is_active == True
    ).first()
    
    if existing_booking:
        raise ValueError("Seat is already booked")
    
    db_booking = models.Booking(**booking.dict())
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking


def cancel_booking(db: Session, booking_id: int) -> Optional[models.Booking]:
    """Cancel a booking by setting it as inactive.
    
    Args:
        db: Database session.
        booking_id: Booking identifier.
        
    Returns:
        Optional[models.Booking]: Updated booking object if found, None otherwise.
    """
    db_booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if db_booking:
        db_booking.is_active = False
        db.commit()
        db.refresh(db_booking)
        return db_booking
    return None


# Seat availability operations
def get_room_seats(db: Session, room_id: int, schedule_id: int) -> Optional[schemas.RoomSeats]:
    """Get seat availability for a specific room and schedule.
    
    Args:
        db: Database session.
        room_id: Room identifier.
        schedule_id: Schedule identifier.
        
    Returns:
        Optional[schemas.RoomSeats]: Room seats information if room found, None otherwise.
    """
    room = get_room(db, room_id)
    if not room:
        return None
    
    # Get all bookings for this schedule
    bookings = get_bookings_by_schedule(db, schedule_id)
    booked_seats = {(b.row_number, b.seat_number) for b in bookings if b.is_active}
    
    seats = []
    for row in range(1, room.rows + 1):
        for seat in range(1, room.seats_per_row + 1):
            is_booked = (row, seat) in booked_seats
            booking_id = None
            if is_booked:
                booking = next((b for b in bookings if b.row_number == row and b.seat_number == seat and b.is_active), None)
                booking_id = booking.id if booking else None
            
            seats.append(schemas.SeatInfo(
                row=row,
                seat=seat,
                is_booked=is_booked,
                booking_id=booking_id
            ))
    
    return schemas.RoomSeats(room_id=room_id, schedule_id=schedule_id, seats=seats)


# Admin CRUD operations
def get_admin_by_username(db: Session, username: str) -> Optional[models.Admin]:
    """Get an admin by username.
    
    Args:
        db: Database session.
        username: Admin username.
        
    Returns:
        Optional[models.Admin]: Admin object if found, None otherwise.
    """
    return db.query(models.Admin).filter(models.Admin.username == username).first()


def create_admin(db: Session, admin: schemas.AdminCreate) -> models.Admin:
    """Create a new admin user.
    
    Args:
        db: Database session.
        admin: Admin creation data.
        
    Returns:
        models.Admin: Created admin object.
    """
    hashed_password = get_password_hash(admin.password)
    db_admin = models.Admin(
        username=admin.username,
        email=admin.email,
        hashed_password=hashed_password
    )
    db.add(db_admin)
    db.commit()
    db.refresh(db_admin)
    return db_admin

