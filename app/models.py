"""SQLAlchemy database models.

This module defines the database models for the Cinema Manager application,
including Room, Movie, Schedule, Booking, and Admin entities.
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from .database import Base


class Room(Base):
    """Room model representing cinema screening rooms.
    
    Attributes:
        id: Primary key identifier.
        name: Unique room name.
        color: Color code for UI representation.
        rows: Number of rows in the room.
        seats_per_row: Number of seats per row.
        description: Optional room description.
        schedules: Relationship to scheduled screenings.
        bookings: Relationship to seat bookings.
    """
    __tablename__ = "rooms"
    
    id: int = Column(Integer, primary_key=True, index=True)
    name: str = Column(String, unique=True, index=True)
    color: str = Column(String)
    rows: int = Column(Integer, default=10)
    seats_per_row: int = Column(Integer, default=8)
    description: str = Column(Text, nullable=True)
    
    schedules = relationship("Schedule", back_populates="room")
    bookings = relationship("Booking", back_populates="room")


class Movie(Base):
    """Movie model representing films available for screening.
    
    Attributes:
        id: Primary key identifier.
        title: Movie title.
        poster_url: URL to movie poster image.
        description: Movie description.
        duration_minutes: Movie length in minutes.
        genre: Movie genre.
        director: Movie director.
        release_year: Year of release.
        schedules: Relationship to scheduled screenings.
        bookings: Relationship to seat bookings.
    """
    __tablename__ = "movies"
    
    id: int = Column(Integer, primary_key=True, index=True)
    title: str = Column(String, index=True)
    poster_url: str = Column(String, nullable=True)
    description: str = Column(Text, nullable=True)
    duration_minutes: int = Column(Integer, default=120)
    genre: str = Column(String, nullable=True)
    director: str = Column(String, nullable=True)
    release_year: int = Column(Integer, nullable=True)
    
    schedules = relationship("Schedule", back_populates="movie")
    bookings = relationship("Booking", back_populates="movie")


class Schedule(Base):
    """Schedule model representing movie screenings.
    
    Attributes:
        id: Primary key identifier.
        room_id: Foreign key to room.
        movie_id: Foreign key to movie.
        start_time: Screening start time.
        end_time: Screening end time.
        price: Ticket price in dollars.
        room: Relationship to room.
        movie: Relationship to movie.
        bookings: Relationship to seat bookings.
    """
    __tablename__ = "schedules"
    
    id: int = Column(Integer, primary_key=True, index=True)
    room_id: int = Column(Integer, ForeignKey("rooms.id"))
    movie_id: int = Column(Integer, ForeignKey("movies.id"))
    start_time: datetime = Column(DateTime)
    end_time: datetime = Column(DateTime)
    price: int = Column(Integer, default=10)  # Price in dollars
    
    room = relationship("Room", back_populates="schedules")
    movie = relationship("Movie", back_populates="schedules")
    bookings = relationship("Booking", back_populates="schedule")


class Booking(Base):
    """Booking model representing seat reservations.
    
    Attributes:
        id: Primary key identifier.
        room_id: Foreign key to room.
        movie_id: Foreign key to movie.
        schedule_id: Foreign key to schedule.
        row_number: Seat row number.
        seat_number: Seat number within the row.
        customer_name: Customer's name.
        customer_email: Customer's email address.
        booking_time: When the booking was made.
        is_active: Whether the booking is active.
        room: Relationship to room.
        movie: Relationship to movie.
        schedule: Relationship to schedule.
    """
    __tablename__ = "bookings"
    
    id: int = Column(Integer, primary_key=True, index=True)
    room_id: int = Column(Integer, ForeignKey("rooms.id"))
    movie_id: int = Column(Integer, ForeignKey("movies.id"))
    schedule_id: int = Column(Integer, ForeignKey("schedules.id"))
    row_number: int = Column(Integer)
    seat_number: int = Column(Integer)
    customer_name: str = Column(String)
    customer_email: str = Column(String, nullable=True)
    booking_time: datetime = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    is_active: bool = Column(Boolean, default=True)
    
    room = relationship("Room", back_populates="bookings")
    movie = relationship("Movie", back_populates="bookings")
    schedule = relationship("Schedule", back_populates="bookings")


class Admin(Base):
    """Admin model representing system administrators.
    
    Attributes:
        id: Primary key identifier.
        username: Unique admin username.
        email: Unique admin email address.
        hashed_password: Hashed password for authentication.
        is_active: Whether the admin account is active.
    """
    __tablename__ = "admins"
    
    id: int = Column(Integer, primary_key=True, index=True)
    username: str = Column(String, unique=True, index=True)
    email: str = Column(String, unique=True, index=True)
    hashed_password: str = Column(String)
    is_active: bool = Column(Boolean, default=True)
