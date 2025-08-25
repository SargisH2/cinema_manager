// Global variables
let authToken = null;

// Initialize the admin panel
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    // Login form submission
    document.getElementById('login-form').addEventListener('submit', handleLogin);
    
    // Close modal when clicking outside
    window.onclick = function(event) {
        if (event.target.classList.contains('modal')) {
            event.target.classList.remove('show');
        }
    };
}

// Tab switching function
function showTab(tabName) {
    // Hide all tab panes
    const tabPanes = document.querySelectorAll('.tab-pane');
    tabPanes.forEach(pane => pane.classList.remove('active'));
    
    // Remove active class from all tab buttons
    const tabButtons = document.querySelectorAll('.nav-tabs button');
    tabButtons.forEach(button => button.classList.remove('active'));
    
    // Show selected tab pane
    document.getElementById(tabName).classList.add('active');
    
    // Add active class to clicked button
    event.target.classList.add('active');
}

// Modal functions
function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('show');
}

function showAddRoomModal() {
    document.getElementById('addRoomModal').classList.add('show');
}

function showAddMovieModal() {
    document.getElementById('addMovieModal').classList.add('show');
}

function showAddScheduleModal() {
    loadRooms();
    loadMovies();
    document.getElementById('addScheduleModal').classList.add('show');
}

// Login functionality
async function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    try {
        const response = await fetch('/token', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`
        });
        
        if (response.ok) {
            const data = await response.json();
            authToken = data.access_token;
            document.getElementById('login-section').style.display = 'none';
            document.getElementById('admin-dashboard').style.display = 'block';
            loadAdminData();
        } else {
            showError('Login failed. Please check your credentials.');
        }
    } catch (error) {
        console.error('Login error:', error);
        showError('Login failed. Please try again.');
    }
}

// Load all admin data
async function loadAdminData() {
    await Promise.all([
        loadRooms(),
        loadMovies(),
        loadSchedules(),
        loadBookings()
    ]);
}

// Rooms management
async function loadRooms() {
    try {
        const response = await fetch('/api/rooms');
        const rooms = await response.json();
        displayRoomsList(rooms);
        populateRoomSelect(rooms);
    } catch (error) {
        console.error('Error loading rooms:', error);
        showError('Failed to load rooms.');
    }
}

function displayRoomsList(rooms) {
    const container = document.getElementById('rooms-list');
    container.innerHTML = '';
    
    if (rooms.length === 0) {
        container.innerHTML = `
            <div style="text-align: center; padding: 2rem;">
                <i class="fas fa-door-closed" style="font-size: 3rem; color: #7f8c8d; margin-bottom: 1rem;"></i>
                <h5>No rooms available</h5>
                <p style="color: #7f8c8d;">Add your first room to get started!</p>
            </div>
        `;
        return;
    }
    
    rooms.forEach(room => {
        const roomCard = document.createElement('div');
        roomCard.className = 'card mb-3';
        roomCard.innerHTML = `
            <div class="card-body">
                <div class="row align-items-center">
                    <div class="col-md-8">
                        <h5 class="card-title">
                            <i class="fas fa-door-open me-2" style="color: ${room.color}"></i>${room.name}
                        </h5>
                        <p class="card-text text-muted">
                            ${room.rows} rows × ${room.seats_per_row} seats
                        </p>
                        <p class="card-text">${room.description || 'No description'}</p>
                    </div>
                    <div class="col-md-4 text-end">
                        <button class="btn btn-outline-primary btn-sm me-2" onclick="editRoom(${room.id})">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-outline-danger btn-sm" onclick="deleteRoom(${room.id})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
            </div>
        `;
        container.appendChild(roomCard);
    });
}

async function addRoom() {
    const formData = {
        name: document.getElementById('room-name').value,
        color: document.getElementById('room-color').value,
        rows: parseInt(document.getElementById('room-rows').value),
        seats_per_row: parseInt(document.getElementById('room-seats-per-row').value),
        description: document.getElementById('room-description').value
    };
    
    try {
        const response = await fetch('/api/admin/rooms', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify(formData)
        });
        
        if (response.ok) {
            closeModal('addRoomModal');
            document.getElementById('add-room-form').reset();
            loadRooms();
            showSuccess('Room added successfully!');
        } else {
            showError('Error adding room');
        }
    } catch (error) {
        console.error('Error adding room:', error);
        showError('Error adding room');
    }
}

async function deleteRoom(roomId) {
    if (!confirm('Are you sure you want to delete this room?')) return;
    
    try {
        const response = await fetch(`/api/admin/rooms/${roomId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            loadRooms();
            showSuccess('Room deleted successfully!');
        } else {
            showError('Error deleting room');
        }
    } catch (error) {
        console.error('Error deleting room:', error);
        showError('Error deleting room');
    }
}

// Movies management
async function loadMovies() {
    try {
        const response = await fetch('/api/movies');
        const movies = await response.json();
        displayMoviesList(movies);
        populateMovieSelect(movies);
    } catch (error) {
        console.error('Error loading movies:', error);
        showError('Failed to load movies.');
    }
}

function displayMoviesList(movies) {
    const container = document.getElementById('movies-list');
    container.innerHTML = '';
    
    if (movies.length === 0) {
        container.innerHTML = `
            <div style="text-align: center; padding: 2rem;">
                <i class="fas fa-film" style="font-size: 3rem; color: #7f8c8d; margin-bottom: 1rem;"></i>
                <h5>No movies available</h5>
                <p style="color: #7f8c8d;">Add your first movie to get started!</p>
            </div>
        `;
        return;
    }
    
    movies.forEach(movie => {
        const movieCard = document.createElement('div');
        movieCard.className = 'card mb-3';
        movieCard.innerHTML = `
            <div class="card-body">
                <div class="row align-items-center">
                    <div class="col-md-2">
                        <img src="${movie.poster_url || 'https://via.placeholder.com/80x120?text=Movie'}" 
                             class="img-fluid rounded" alt="${movie.title}">
                    </div>
                    <div class="col-md-8">
                        <h5 class="card-title">${movie.title}</h5>
                        <p class="card-text text-muted">
                            ${movie.genre || 'No genre'} • ${movie.duration_minutes} min
                        </p>
                        <p class="card-text">${movie.description || 'No description'}</p>
                    </div>
                    <div class="col-md-2 text-end">
                        <button class="btn btn-outline-primary btn-sm me-2" onclick="editMovie(${movie.id})">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-outline-danger btn-sm" onclick="deleteMovie(${movie.id})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
            </div>
        `;
        container.appendChild(movieCard);
    });
}

async function addMovie() {
    const formData = {
        title: document.getElementById('movie-title').value,
        poster_url: document.getElementById('movie-poster').value || null,
        description: document.getElementById('movie-description').value || null,
        duration_minutes: parseInt(document.getElementById('movie-duration').value),
        genre: document.getElementById('movie-genre').value || null,
        director: document.getElementById('movie-director').value || null,
        release_year: document.getElementById('movie-year').value ? parseInt(document.getElementById('movie-year').value) : null
    };
    
    try {
        const response = await fetch('/api/admin/movies', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify(formData)
        });
        
        if (response.ok) {
            closeModal('addMovieModal');
            document.getElementById('add-movie-form').reset();
            loadMovies();
            showSuccess('Movie added successfully!');
        } else {
            showError('Error adding movie');
        }
    } catch (error) {
        console.error('Error adding movie:', error);
        showError('Error adding movie');
    }
}

async function deleteMovie(movieId) {
    if (!confirm('Are you sure you want to delete this movie?')) return;
    
    try {
        const response = await fetch(`/api/admin/movies/${movieId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            loadMovies();
            showSuccess('Movie deleted successfully!');
        } else {
            showError('Error deleting movie');
        }
    } catch (error) {
        console.error('Error deleting movie:', error);
        showError('Error deleting movie');
    }
}

// Schedules management
async function loadSchedules() {
    try {
        const response = await fetch('/api/schedules');
        const schedules = await response.json();
        displaySchedulesList(schedules);
    } catch (error) {
        console.error('Error loading schedules:', error);
        showError('Failed to load schedules.');
    }
}

function displaySchedulesList(schedules) {
    const container = document.getElementById('schedules-list');
    container.innerHTML = '';
    
    if (schedules.length === 0) {
        container.innerHTML = `
            <div style="text-align: center; padding: 2rem;">
                <i class="fas fa-calendar-times" style="font-size: 3rem; color: #7f8c8d; margin-bottom: 1rem;"></i>
                <h5>No schedules available</h5>
                <p style="color: #7f8c8d;">Add your first schedule to get started!</p>
            </div>
        `;
        return;
    }
    
    schedules.forEach(schedule => {
        const startTime = new Date(schedule.start_time);
        const endTime = new Date(schedule.end_time);
        
        const scheduleCard = document.createElement('div');
        scheduleCard.className = 'card mb-3';
        scheduleCard.innerHTML = `
            <div class="card-body">
                <div class="row align-items-center">
                    <div class="col-md-8">
                        <h5 class="card-title">${schedule.movie.title}</h5>
                        <p class="card-text text-muted">
                            <i class="fas fa-door-open me-1"></i>${schedule.room.name} •
                            <i class="fas fa-clock me-1"></i>${startTime.toLocaleString()} •
                            <i class="fas fa-dollar-sign me-1"></i>${schedule.price}
                        </p>
                    </div>
                    <div class="col-md-4 text-end">
                        <button class="btn btn-outline-primary btn-sm me-2" onclick="editSchedule(${schedule.id})">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-outline-danger btn-sm" onclick="deleteSchedule(${schedule.id})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
            </div>
        `;
        container.appendChild(scheduleCard);
    });
}

async function addSchedule() {
    const formData = {
        room_id: parseInt(document.getElementById('schedule-room').value),
        movie_id: parseInt(document.getElementById('schedule-movie').value),
        start_time: document.getElementById('schedule-start-time').value,
        price: parseInt(document.getElementById('schedule-price').value)
    };
    
    try {
        const response = await fetch('/api/admin/schedules', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify(formData)
        });
        
        if (response.ok) {
            closeModal('addScheduleModal');
            document.getElementById('add-schedule-form').reset();
            loadSchedules();
            showSuccess('Schedule added successfully!');
        } else {
            showError('Error adding schedule');
        }
    } catch (error) {
        console.error('Error adding schedule:', error);
        showError('Error adding schedule');
    }
}

async function deleteSchedule(scheduleId) {
    if (!confirm('Are you sure you want to delete this schedule?')) return;
    
    try {
        const response = await fetch(`/api/admin/schedules/${scheduleId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            loadSchedules();
            showSuccess('Schedule deleted successfully!');
        } else {
            showError('Error deleting schedule');
        }
    } catch (error) {
        console.error('Error deleting schedule:', error);
        showError('Error deleting schedule');
    }
}

// Bookings management
async function loadBookings() {
    try {
        const response = await fetch('/api/admin/bookings', {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        const bookings = await response.json();
        displayBookingsList(bookings);
    } catch (error) {
        console.error('Error loading bookings:', error);
        showError('Failed to load bookings.');
    }
}

function displayBookingsList(bookings) {
    const container = document.getElementById('bookings-list');
    container.innerHTML = '';
    
    if (bookings.length === 0) {
        container.innerHTML = `
            <div style="text-align: center; padding: 2rem;">
                <i class="fas fa-ticket-alt" style="font-size: 3rem; color: #7f8c8d; margin-bottom: 1rem;"></i>
                <h5>No bookings available</h5>
                <p style="color: #7f8c8d;">Bookings will appear here when customers make reservations.</p>
            </div>
        `;
        return;
    }
    
    bookings.forEach(booking => {
        const bookingTime = new Date(booking.booking_time);
        
        const bookingCard = document.createElement('div');
        bookingCard.className = 'card mb-3';
        bookingCard.innerHTML = `
            <div class="card-body">
                <div class="row align-items-center">
                    <div class="col-md-8">
                        <h5 class="card-title">${booking.movie.title}</h5>
                        <p class="card-text text-muted">
                            <i class="fas fa-user me-1"></i>${booking.customer_name} •
                            <i class="fas fa-door-open me-1"></i>${booking.room.name} •
                            <i class="fas fa-chair me-1"></i>Row ${booking.row_number}, Seat ${booking.seat_number} •
                            <i class="fas fa-clock me-1"></i>${bookingTime.toLocaleString()}
                        </p>
                    </div>
                    <div class="col-md-4 text-end">
                        <span class="badge ${booking.is_active ? 'bg-success' : 'bg-secondary'} me-2">
                            ${booking.is_active ? 'Active' : 'Cancelled'}
                        </span>
                        ${booking.is_active ? 
                            `<button class="btn btn-outline-warning btn-sm" onclick="cancelBooking(${booking.id})">
                                <i class="fas fa-times"></i>
                            </button>` : ''
                        }
                    </div>
                </div>
            </div>
        `;
        container.appendChild(bookingCard);
    });
}

async function cancelBooking(bookingId) {
    if (!confirm('Are you sure you want to cancel this booking?')) return;
    
    try {
        const response = await fetch(`/api/admin/bookings/${bookingId}/cancel`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            loadBookings();
            showSuccess('Booking cancelled successfully!');
        } else {
            showError('Error cancelling booking');
        }
    } catch (error) {
        console.error('Error cancelling booking:', error);
        showError('Error cancelling booking');
    }
}

// Helper functions
function populateRoomSelect(rooms) {
    const select = document.getElementById('schedule-room');
    select.innerHTML = '<option value="">Select a room</option>';
    rooms.forEach(room => {
        select.innerHTML += `<option value="${room.id}">${room.name}</option>`;
    });
}

function populateMovieSelect(movies) {
    const select = document.getElementById('schedule-movie');
    select.innerHTML = '<option value="">Select a movie</option>';
    movies.forEach(movie => {
        select.innerHTML += `<option value="${movie.id}">${movie.title}</option>`;
    });
}

// Utility functions for showing messages
function showError(message) {
    // You can implement a proper notification system here
    alert(message);
}

function showSuccess(message) {
    // You can implement a proper notification system here
    alert(message);
}

// Placeholder functions for edit operations (to be implemented)
function editRoom(roomId) {
    showError('Edit functionality not implemented yet.');
}

function editMovie(movieId) {
    showError('Edit functionality not implemented yet.');
}

function editSchedule(scheduleId) {
    showError('Edit functionality not implemented yet.');
}
