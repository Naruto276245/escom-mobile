# ESCOM Fault Reporting and Response System - MVP Architecture

## Overview
A desktop-based MVP for ESCOM to manage electricity fault reporting, technician dispatch, and status tracking.

## Technology Stack
- **Language**: Python 3
- **UI Framework**: PyQt6 (or PySide6) for a professional desktop experience.
- **Database**: SQLite (Local file-based database for MVP simplicity).
- **Styling**: QSS (Qt Style Sheets) for a modern look and feel.

## System Architecture
The application will follow a **Model-View-Controller (MVC)** pattern to ensure separation of concerns.

### 1. Database Schema (SQLite)
- **Users**: `id`, `username`, `password_hash`, `role` (Customer, Technician, Admin), `email`, `phone`.
- **Faults**: `id`, `reporter_id`, `type` (Outage, Fallen Pole, etc.), `description`, `location_lat`, `location_long`, `address`, `status` (Pending, Assigned, In-Progress, Resolved), `created_at`, `updated_at`.
- **Assignments**: `id`, `fault_id`, `technician_id`, `assigned_at`, `completed_at`, `technician_notes`.

### 2. User Interfaces
- **Login Screen**: Common entry point for all roles.
- **Customer Dashboard**:
    - Report a new fault (Form with type, description, and address).
    - View "My Reports" with real-time status updates.
- **Technician Dashboard**:
    - View assigned tasks.
    - Update task status (In-Progress, Resolved) and add notes.
- **Admin Dashboard**:
    - Overview of all reported faults.
    - Assign faults to available technicians.
    - Simple analytics (e.g., total resolved vs. pending).

## Directory Structure
```
escom_system/
├── assets/             # Icons and images
├── design/             # Documentation and mockups
├── src/
│   ├── main.py         # Entry point
│   ├── database.py     # DB connection and queries
│   ├── auth.py         # Login and session management
│   ├── ui/             # UI components (Views)
│   │   ├── login.py
│   │   ├── customer.py
│   │   ├── technician.py
│   │   └── admin.py
│   └── utils.py        # Helper functions
└── requirements.txt    # Dependencies
```

## Implementation Plan
1.  Initialize SQLite database with seed data.
2.  Implement `database.py` and `auth.py`.
3.  Create the main application window and login logic.
4.  Develop role-specific dashboards.
5.  Add styling and final integration.
