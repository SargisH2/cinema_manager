"""Pydantic schemas for request/response models.

This module defines Pydantic models for API request/response validation,
including schemas for Room, Movie, Schedule, Booking, and Admin entities.
"""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


# Room schemas
class RoomBase(BaseModel):
    """Base room schema with common attributes."""
    name: str
    color: str
    rows: int = 10
    seats_per_row: int = 8
    description: Optional[str] = None


class RoomCreate(RoomBase):
    """Schema for creating a new room."""
    pass


class RoomUpdate(BaseModel):
    """Schema for updating an existing room."""
    name: Optional[str] = None
    color: Optional[str] = None
    rows: Optional[int] = None
    seats_per_row: Optional[int] = None
    description: Optional[str] = None


class Room(RoomBase):
    """Complete room schema including ID."""
    id: int
    
    class Config:
        from_attributes = True


# Movie schemas
class MovieBase(BaseModel):
    """Base movie schema with common attributes."""
    title: str
    poster_url: Optional[str] = None
    description: Optional[str] = None
    duration_minutes: int = 120
    genre: Optional[str] = None
    director: Optional[str] = None
    release_year: Optional[int] = None


class MovieCreate(MovieBase):
    """Schema for creating a new movie."""
    pass


class MovieUpdate(BaseModel):
    """Schema for updating an existing movie."""
    title: Optional[str] = None
    poster_url: Optional[str] = None
    description: Optional[str] = None
    duration_minutes: Optional[int] = None
    genre: Optional[str] = None
    director: Optional[str] = None
    release_year: Optional[int] = None


class Movie(MovieBase):
    """Complete movie schema including ID."""
    id: int
    
    class Config:
        from_attributes = True


# Schedule schemas
class ScheduleBase(BaseModel):
    """Base schedule schema with common attributes."""
    room_id: int
    movie_id: int
    start_time: datetime
    price: int = 10


class ScheduleCreate(ScheduleBase):
    """Schema for creating a new schedule."""
    pass


class ScheduleUpdate(BaseModel):
    """Schema for updating an existing schedule."""
    room_id: Optional[int] = None
    movie_id: Optional[int] = None
    start_time: Optional[datetime] = None
    price: Optional[int] = None


class Schedule(ScheduleBase):
    """Complete schedule schema including ID and relationships."""
    id: int
    end_time: datetime
    room: Room
    movie: Movie
    
    class Config:
        from_attributes = True


# Booking schemas
class BookingBase(BaseModel):
    """Base booking schema with common attributes."""
    room_id: int
    movie_id: int
    schedule_id: int
    row_number: int
    seat_number: int
    customer_name: str
    customer_email: Optional[str] = None


class BookingCreate(BookingBase):
    """Schema for creating a new booking."""
    pass


class Booking(BookingBase):
    """Complete booking schema including ID and relationships."""
    id: int
    booking_time: datetime
    is_active: bool
    room: Room
    movie: Movie
    
    class Config:
        from_attributes = True


# Seat schemas
class SeatInfo(BaseModel):
    """Schema for seat information."""
    row: int
    seat: int
    is_booked: bool
    booking_id: Optional[int] = None


class RoomSeats(BaseModel):
    """Schema for room seat layout and availability."""
    room_id: int
    schedule_id: int
    seats: List[SeatInfo]


# Admin schemas
class AdminBase(BaseModel):
    """Base admin schema with common attributes."""
    username: str
    email: str


class AdminCreate(AdminBase):
    """Schema for creating a new admin."""
    password: str


class Admin(AdminBase):
    """Complete admin schema including ID."""
    id: int
    is_active: bool
    
    class Config:
        from_attributes = True


# Token schemas
class Token(BaseModel):
    """Schema for authentication token."""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Schema for token payload data."""
    username: Optional[str] = None
