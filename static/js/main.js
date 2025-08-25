// Global variables
let currentSchedule = null;
let selectedSeats = [];

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    loadRooms();
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    // Close modal when clicking outside
    window.onclick = function(event) {
        if (event.target.classList.contains('modal')) {
            event.target.classList.remove('show');
        }
    };

    // Booking form submission
    document.getElementById('booking-form').addEventListener('submit', handleBookingSubmission);
}

// Modal functions
function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('show');
}

// Load and display rooms
async function loadRooms() {
    try {
        const response = await fetch('/api/rooms');
        const rooms = await response.json();
        displayRooms(rooms);
    } catch (error) {
        console.error('Error loading rooms:', error);
        showError('Failed to load rooms. Please try again.');
    }
}

function displayRooms(rooms) {
    const container = document.getElementById('rooms-container');
    container.innerHTML = '';
    
    if (rooms.length === 0) {
        container.innerHTML = `
            <div style="text-align: center; padding: 2rem; grid-column: 1 / -1;">
                <i class="fas fa-door-closed" style="font-size: 3rem; color: #7f8c8d; margin-bottom: 1rem;"></i>
                <h5>No rooms available</h5>
                <p style="color: #7f8c8d;">Please check back later!</p>
            </div>
        `;
        return;
    }
    
    rooms.forEach(room => {
        const roomCard = document.createElement('div');
        roomCard.className = 'room-card';
        roomCard.onclick = () => selectRoom(room.id);
        roomCard.innerHTML = `
            <div style="margin-bottom: 1rem;">
                <i class="fas fa-door-open" style="font-size: 3rem; color: ${room.color};"></i>
            </div>
            <h5>${room.name}</h5>
            <p style="color: #7f8c8d;">
                <i class="fas fa-chair"></i> ${room.rows} rows × ${room.seats_per_row} seats
            </p>
            <p>${room.description || 'Experience the magic of cinema'}</p>
            <button class="btn-custom">
                <i class="fas fa-ticket-alt"></i> View Movies
            </button>
        `;
        container.appendChild(roomCard);
    });
}

// Load and display schedules for a room
async function selectRoom(roomId) {
    try {
        const response = await fetch(`/api/rooms/${roomId}/schedules`);
        const schedules = await response.json();
        displaySchedules(schedules, roomId);
        document.getElementById('movieModal').classList.add('show');
    } catch (error) {
        console.error('Error loading schedules:', error);
        showError('Failed to load movie schedules. Please try again.');
    }
}

function displaySchedules(schedules, roomId) {
    const container = document.getElementById('schedules-container');
    container.innerHTML = '';
    
    if (schedules.length === 0) {
        container.innerHTML = `
            <div style="text-align: center; padding: 2rem;">
                <i class="fas fa-calendar-times" style="font-size: 3rem; color: #7f8c8d; margin-bottom: 1rem;"></i>
                <h5>No movies scheduled</h5>
                <p style="color: #7f8c8d;">Check back later for new movies!</p>
            </div>
        `;
        return;
    }
    
    schedules.forEach(schedule => {
        const scheduleCard = document.createElement('div');
        scheduleCard.className = 'movie-card';
        scheduleCard.onclick = () => selectSchedule(schedule);
        
        const startTime = new Date(schedule.start_time);
        const endTime = new Date(schedule.end_time);
        
        scheduleCard.innerHTML = `
            <div class="row">
                <div>
                    <img src="${schedule.movie.poster_url || 'https://via.placeholder.com/100x150?text=Movie'}" 
                         alt="${schedule.movie.title}">
                </div>
                <div>
                    <h5>${schedule.movie.title}</h5>
                    <p style="color: #7f8c8d;">
                        <i class="fas fa-clock"></i>
                        ${startTime.toLocaleDateString()} at ${startTime.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
                    </p>
                    <p>
                        <small style="color: #7f8c8d;">
                            <i class="fas fa-hourglass-half"></i> ${schedule.movie.duration_minutes} minutes
                            <span style="margin-left: 1rem;"><i class="fas fa-dollar-sign"></i> ${schedule.price}
                        </small>
                    </p>
                    <button class="btn-custom">
                        <i class="fas fa-chair"></i> Select Seats
                    </button>
                </div>
            </div>
        `;
        container.appendChild(scheduleCard);
    });
}

// Load and display seats for a schedule
async function selectSchedule(schedule) {
    currentSchedule = schedule;
    try {
        const response = await fetch(`/api/schedules/${schedule.id}/seats`);
        const seatsData = await response.json();
        displaySeats(seatsData);
        document.getElementById('movieModal').classList.remove('show');
        document.getElementById('seatModal').classList.add('show');
    } catch (error) {
        console.error('Error loading seats:', error);
        showError('Failed to load seat information. Please try again.');
    }
}

function displaySeats(seatsData) {
    const container = document.getElementById('seats-container');
    container.innerHTML = '';
    
    // Group seats by row
    const seatsByRow = {};
    seatsData.seats.forEach(seat => {
        if (!seatsByRow[seat.row]) {
            seatsByRow[seat.row] = [];
        }
        seatsByRow[seat.row].push(seat);
    });
    
    // Display seats
    Object.keys(seatsByRow).sort((a, b) => parseInt(a) - parseInt(b)).forEach(row => {
        const rowDiv = document.createElement('div');
        rowDiv.className = 'seat-row';
        rowDiv.innerHTML = `<span class="seat-row-label">Row ${row}:</span>`;
        
        seatsByRow[row].sort((a, b) => a.seat - b.seat).forEach(seat => {
            const seatDiv = document.createElement('span');
            seatDiv.className = `seat ${seat.is_booked ? 'booked' : 'available'}`;
            seatDiv.textContent = seat.seat;
            seatDiv.onclick = () => toggleSeat(seat, seatDiv);
            rowDiv.appendChild(seatDiv);
        });
        
        container.appendChild(rowDiv);
    });
    
    updateBookingDetails();
}

// Toggle seat selection
function toggleSeat(seat, seatElement) {
    if (seat.is_booked) return;
    
    const seatKey = `${seat.row}-${seat.seat}`;
    const index = selectedSeats.findIndex(s => `${s.row}-${s.seat}` === seatKey);
    
    if (index > -1) {
        selectedSeats.splice(index, 1);
        seatElement.classList.remove('selected');
    } else {
        selectedSeats.push(seat);
        seatElement.classList.add('selected');
    }
    
    updateBookingDetails();
}

// Update booking details display
function updateBookingDetails() {
    const detailsContainer = document.getElementById('booking-details');
    const totalPrice = selectedSeats.length * currentSchedule.price;
    
    detailsContainer.innerHTML = `
        <h6>${currentSchedule.movie.title}</h6>
        <p class="text-muted mb-2">
            <i class="fas fa-clock me-1"></i>
            ${new Date(currentSchedule.start_time).toLocaleString()}
        </p>
        <p class="mb-2">
            <strong>Selected Seats:</strong> ${selectedSeats.length}
        </p>
        <p class="mb-2">
            <strong>Total Price:</strong> $${totalPrice}
        </p>
    `;
}

// Handle booking form submission
async function handleBookingSubmission(e) {
    e.preventDefault();
    
    if (selectedSeats.length === 0) {
        showError('Please select at least one seat.');
        return;
    }
    
    const customerName = document.getElementById('customer-name').value;
    const customerEmail = document.getElementById('customer-email').value;
    
    if (!customerName.trim()) {
        showError('Please enter your name.');
        return;
    }
    
    try {
        // Create bookings for all selected seats
        const bookingPromises = selectedSeats.map(seat => 
            fetch('/api/bookings', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    room_id: currentSchedule.room_id,
                    movie_id: currentSchedule.movie_id,
                    schedule_id: currentSchedule.id,
                    row_number: seat.row,
                    seat_number: seat.seat,
                    customer_name: customerName,
                    customer_email: customerEmail
                })
            })
        );
        
        await Promise.all(bookingPromises);
        
        showSuccess('Booking successful! Your seats have been reserved.');
        document.getElementById('seatModal').classList.remove('show');
        
        // Reset form and selections
        selectedSeats = [];
        document.getElementById('booking-form').reset();
        
    } catch (error) {
        console.error('Error creating booking:', error);
        showError('Error creating booking. Please try again.');
    }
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
