"""FastAPI application main module.

This module contains the main FastAPI application with all API endpoints
for the Cinema Manager system, including public and admin-only routes.
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List
import os

from . import crud, models, schemas, auth
from .database import engine, get_db

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Cinema Manager")

# Mount static files (create directory if it doesn't exist)
static_dir = "static"
if not os.path.exists(static_dir):
    os.makedirs(static_dir)
app.mount("/static", StaticFiles(directory=static_dir), name="static")


def create_default_admin() -> None:
    """Create default admin user on application startup."""
    db = next(get_db())
    admin = crud.get_admin_by_username(db, "admin")
    if not admin:
        admin_data = schemas.AdminCreate(
            username="admin",
            email="admin@cinema.com",
            password="admin123"
        )
        crud.create_admin(db, admin_data)
        print("Default admin user created: admin/admin123")


# Create default admin on startup
create_default_admin()


# Authentication endpoint
@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
) -> schemas.Token:
    """Authenticate admin user and return access token.
    
    Args:
        form_data: OAuth2 password form data containing username and password.
        db: Database session.
        
    Returns:
        schemas.Token: Access token for authenticated user.
        
    Raises:
        HTTPException: If authentication fails.
    """
    admin = auth.authenticate_admin(db, form_data.username, form_data.password)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": admin.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


# Serve static HTML files
@app.get("/")
async def root() -> FileResponse:
    """Serve the main application page.
    
    Returns:
        FileResponse: Static HTML file for the main application.
    """
    return FileResponse("static/index.html")


@app.get("/admin")
async def admin_panel() -> FileResponse:
    """Serve the admin panel page.
    
    Returns:
        FileResponse: Static HTML file for the admin panel.
    """
    return FileResponse("static/admin.html")


# API endpoints
@app.get("/api/rooms", response_model=List[schemas.Room])
def get_rooms(db: Session = Depends(get_db)) -> List[schemas.Room]:
    """Get all rooms.
    
    Args:
        db: Database session.
        
    Returns:
        List[schemas.Room]: List of all rooms.
    """
    return crud.get_rooms(db)


@app.get("/api/rooms/{room_id}", response_model=schemas.Room)
def get_room(room_id: int, db: Session = Depends(get_db)) -> schemas.Room:
    """Get a specific room by ID.
    
    Args:
        room_id: Room identifier.
        db: Database session.
        
    Returns:
        schemas.Room: Room information.
        
    Raises:
        HTTPException: If room is not found.
    """
    room = crud.get_room(db, room_id)
    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@app.get("/api/rooms/{room_id}/schedules", response_model=List[schemas.Schedule])
def get_room_schedules(room_id: int, db: Session = Depends(get_db)) -> List[schemas.Schedule]:
    """Get all schedules for a specific room.
    
    Args:
        room_id: Room identifier.
        db: Database session.
        
    Returns:
        List[schemas.Schedule]: List of schedules for the room.
    """
    schedules = crud.get_schedules_by_room(db, room_id)
    return schedules


@app.get("/api/schedules/{schedule_id}", response_model=schemas.Schedule)
def get_schedule(schedule_id: int, db: Session = Depends(get_db)) -> schemas.Schedule:
    """Get a specific schedule by ID.
    
    Args:
        schedule_id: Schedule identifier.
        db: Database session.
        
    Returns:
        schemas.Schedule: Schedule information.
        
    Raises:
        HTTPException: If schedule is not found.
    """
    schedule = crud.get_schedule(db, schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")
    return schedule


@app.get("/api/schedules", response_model=List[schemas.Schedule])
def get_schedules(db: Session = Depends(get_db)) -> List[schemas.Schedule]:
    """Get all schedules.
    
    Args:
        db: Database session.
        
    Returns:
        List[schemas.Schedule]: List of all schedules.
        
    Raises:
        HTTPException: If no schedules are found.
    """
    schedules = crud.get_schedules(db)
    if schedules is None:
        raise HTTPException(status_code=404, detail="Schedules not found")
    return schedules


@app.get("/api/schedules/{schedule_id}/seats", response_model=schemas.RoomSeats)
def get_schedule_seats(schedule_id: int, db: Session = Depends(get_db)) -> schemas.RoomSeats:
    """Get seat availability for a specific schedule.
    
    Args:
        schedule_id: Schedule identifier.
        db: Database session.
        
    Returns:
        schemas.RoomSeats: Seat availability information.
        
    Raises:
        HTTPException: If schedule or room is not found.
    """
    schedule = crud.get_schedule(db, schedule_id)
    if schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")
    
    seats = crud.get_room_seats(db, schedule.room_id, schedule_id)
    if seats is None:
        raise HTTPException(status_code=404, detail="Room not found")
    return seats


@app.post("/api/bookings", response_model=schemas.Booking)
def create_booking(booking: schemas.BookingCreate, db: Session = Depends(get_db)) -> schemas.Booking:
    """Create a new booking.
    
    Args:
        booking: Booking creation data.
        db: Database session.
        
    Returns:
        schemas.Booking: Created booking information.
        
    Raises:
        HTTPException: If booking creation fails.
    """
    try:
        return crud.create_booking(db, booking)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/movies", response_model=List[schemas.Movie])
def get_movies(db: Session = Depends(get_db)) -> List[schemas.Movie]:
    """Get all movies.
    
    Args:
        db: Database session.
        
    Returns:
        List[schemas.Movie]: List of all movies.
    """
    return crud.get_movies(db)


@app.get("/api/movies/{movie_id}", response_model=schemas.Movie)
def get_movie(movie_id: int, db: Session = Depends(get_db)) -> schemas.Movie:
    """Get a specific movie by ID.
    
    Args:
        movie_id: Movie identifier.
        db: Database session.
        
    Returns:
        schemas.Movie: Movie information.
        
    Raises:
        HTTPException: If movie is not found.
    """
    movie = crud.get_movie(db, movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


# Admin endpoints (authentication required)
@app.post("/api/admin/rooms", response_model=schemas.Room)
def create_room(
    room: schemas.RoomCreate,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> schemas.Room:
    """Create a new room (admin only).
    
    Args:
        room: Room creation data.
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        schemas.Room: Created room information.
    """
    return crud.create_room(db, room)


@app.put("/api/admin/rooms/{room_id}", response_model=schemas.Room)
def update_room(
    room_id: int,
    room: schemas.RoomUpdate,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> schemas.Room:
    """Update an existing room (admin only).
    
    Args:
        room_id: Room identifier.
        room: Room update data.
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        schemas.Room: Updated room information.
        
    Raises:
        HTTPException: If room is not found.
    """
    updated_room = crud.update_room(db, room_id, room)
    if updated_room is None:
        raise HTTPException(status_code=404, detail="Room not found")
    return updated_room


@app.delete("/api/admin/rooms/{room_id}")
def delete_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> dict:
    """Delete a room (admin only).
    
    Args:
        room_id: Room identifier.
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        dict: Success message.
        
    Raises:
        HTTPException: If room is not found.
    """
    success = crud.delete_room(db, room_id)
    if not success:
        raise HTTPException(status_code=404, detail="Room not found")
    return {"message": "Room deleted successfully"}


@app.post("/api/admin/movies", response_model=schemas.Movie)
def create_movie(
    movie: schemas.MovieCreate,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> schemas.Movie:
    """Create a new movie (admin only).
    
    Args:
        movie: Movie creation data.
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        schemas.Movie: Created movie information.
    """
    return crud.create_movie(db, movie)


@app.put("/api/admin/movies/{movie_id}", response_model=schemas.Movie)
def update_movie(
    movie_id: int,
    movie: schemas.MovieUpdate,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> schemas.Movie:
    """Update an existing movie (admin only).
    
    Args:
        movie_id: Movie identifier.
        movie: Movie update data.
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        schemas.Movie: Updated movie information.
        
    Raises:
        HTTPException: If movie is not found.
    """
    updated_movie = crud.update_movie(db, movie_id, movie)
    if updated_movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    return updated_movie


@app.delete("/api/admin/movies/{movie_id}")
def delete_movie(
    movie_id: int,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> dict:
    """Delete a movie (admin only).
    
    Args:
        movie_id: Movie identifier.
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        dict: Success message.
        
    Raises:
        HTTPException: If movie is not found.
    """
    success = crud.delete_movie(db, movie_id)
    if not success:
        raise HTTPException(status_code=404, detail="Movie not found")
    return {"message": "Movie deleted successfully"}


@app.post("/api/admin/schedules", response_model=schemas.Schedule)
def create_schedule(
    schedule: schemas.ScheduleCreate,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> schemas.Schedule:
    """Create a new schedule (admin only).
    
    Args:
        schedule: Schedule creation data.
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        schemas.Schedule: Created schedule information.
        
    Raises:
        HTTPException: If schedule creation fails.
    """
    try:
        return crud.create_schedule(db, schedule)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/admin/schedules/{schedule_id}", response_model=schemas.Schedule)
def update_schedule(
    schedule_id: int,
    schedule: schemas.ScheduleUpdate,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> schemas.Schedule:
    """Update an existing schedule (admin only).
    
    Args:
        schedule_id: Schedule identifier.
        schedule: Schedule update data.
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        schemas.Schedule: Updated schedule information.
        
    Raises:
        HTTPException: If schedule is not found.
    """
    updated_schedule = crud.update_schedule(db, schedule_id, schedule)
    if updated_schedule is None:
        raise HTTPException(status_code=404, detail="Schedule not found")
    return updated_schedule


@app.delete("/api/admin/schedules/{schedule_id}")
def delete_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> dict:
    """Delete a schedule (admin only).
    
    Args:
        schedule_id: Schedule identifier.
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        dict: Success message.
        
    Raises:
        HTTPException: If schedule is not found.
    """
    success = crud.delete_schedule(db, schedule_id)
    if not success:
        raise HTTPException(status_code=404, detail="Schedule not found")
    return {"message": "Schedule deleted successfully"}


@app.get("/api/admin/bookings", response_model=List[schemas.Booking])
def get_all_bookings(
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> List[schemas.Booking]:
    """Get all bookings (admin only).
    
    Args:
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        List[schemas.Booking]: List of all bookings.
    """
    return crud.get_bookings(db)


@app.put("/api/admin/bookings/{booking_id}/cancel", response_model=schemas.Booking)
def cancel_booking_admin(
    booking_id: int,
    db: Session = Depends(get_db),
    current_admin: models.Admin = Depends(auth.get_current_admin)
) -> schemas.Booking:
    """Cancel a booking (admin only).
    
    Args:
        booking_id: Booking identifier.
        db: Database session.
        current_admin: Current authenticated admin user.
        
    Returns:
        schemas.Booking: Cancelled booking information.
        
    Raises:
        HTTPException: If booking is not found.
    """
    booking = crud.cancel_booking(db, booking_id)
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking
