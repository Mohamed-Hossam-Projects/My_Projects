# Flight Reservation System

A desktop flight reservation application for creating, viewing, editing, and deleting flight bookings.

## Features

- Create a reservation
- View reservations in a table
- Edit an existing reservation
- Delete a reservation with confirmation
- Automatically create a local SQLite database
- Tkinter-based graphical interface

## Project Structure

```text
main_py.py              Application entry point
home_py.py              Home page
booking_py.py           Reservation form
reservations_py.py      Reservation table
edit_reservation_py.py  Reservation editor
database_py.py          SQLite database operations
flights.db              Local database
```

## Requirements

- Python 3.10 or newer
- Tkinter

Tkinter is included with standard Windows Python distributions.

## Run

From this directory:

```powershell
python main_py.py
```

The application creates `flights.db` automatically when it starts.

## Database

The `reservations` table stores:

- Passenger name
- Flight number
- Departure
- Destination
- Date
- Seat number
