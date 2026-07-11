# ESCOM Fault Reporting and Response System

A comprehensive PyQt6-based desktop application for managing electrical fault reporting and technician assignment.

## Features

- **User Authentication**: Secure login system with role-based access (Admin, Technician, Customer)
- **Customer Dashboard**: Report electrical faults with detailed descriptions and locations
- **Technician Dashboard**: View assigned tasks, update status, and add completion notes
- **Admin Dashboard**: Manage all faults, view statistics, and assign technicians
- **Database Management**: SQLite database with proper schema and relationships
- **Real-time Status Updates**: Color-coded status indicators for quick visualization
- **Error Handling**: Comprehensive error handling and user feedback

## System Requirements

- Python 3.8 or higher
- PyQt6 6.5.3+
- SQLite3 (included with Python)

## Installation

1. **Clone or extract the project**:
```bash
cd escom_system
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Initialize the database** (automatic on first run):
```bash
python src/database.py
```

## Running the Application

### Standard Execution
```bash
python run.py
```

### Direct Execution
```bash
python src/main.py
```

## Demo Credentials

The system comes pre-configured with demo accounts:

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Technician 1 | tech1 | tech123 |
| Technician 2 | tech2 | tech123 |
| Customer 1 | user1 | user123 |
| Customer 2 | user2 | user123 |

## Application Structure

```
escom_system/
├── src/
│   ├── main.py              # Main application entry point
│   ├── auth.py              # Authentication and session management
│   ├── database.py          # Database initialization and queries
│   └── ui/
│       ├── login.py         # Login window
│       ├── customer.py      # Customer dashboard
│       ├── technician.py    # Technician dashboard
│       └── admin.py         # Admin dashboard
├── run.py                   # Application launcher
├── requirements.txt         # Python dependencies
├── escom_system.db          # SQLite database
└── README.md                # This file
```

## Database Schema

### Users Table
- `id`: Primary key
- `username`: Unique username
- `password_hash`: SHA256 hashed password
- `role`: User role (Admin, Technician, Customer)
- `email`: User email
- `phone`: User phone number
- `created_at`: Account creation timestamp
- `is_active`: Account status

### Faults Table
- `id`: Primary key
- `reporter_id`: Foreign key to users
- `fault_type`: Type of fault (Power Outage, Fallen Pole, etc.)
- `description`: Detailed fault description
- `address`: Fault location address
- `location_lat`: Latitude (for future mapping)
- `location_long`: Longitude (for future mapping)
- `status`: Fault status (Pending, Assigned, In-Progress, Resolved)
- `priority`: Priority level (Low, Medium, High)
- `created_at`: Report creation timestamp
- `updated_at`: Last update timestamp

### Assignments Table
- `id`: Primary key
- `fault_id`: Foreign key to faults (unique)
- `technician_id`: Foreign key to users
- `assigned_at`: Assignment timestamp
- `completed_at`: Completion timestamp
- `technician_notes`: Notes from technician

### Technician Availability Table
- `id`: Primary key
- `technician_id`: Foreign key to users (unique)
- `is_available`: Availability status
- `current_load`: Number of assigned tasks
- `last_updated`: Last status update

## User Roles and Permissions

### Admin
- View all faults and system statistics
- Assign faults to technicians
- Monitor system activity
- Manage technician assignments

### Technician
- View assigned tasks
- Update task status (Assigned → In-Progress → Resolved)
- Add completion notes
- Track personal workload

### Customer
- Report new faults
- View personal fault reports
- Track fault status
- Receive notifications on updates

## Troubleshooting

### Database Errors
If you encounter database errors, delete `escom_system.db` and restart the application. The database will be automatically recreated with seed data.

### Import Errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### PyQt6 Issues
If you experience PyQt6 issues, try reinstalling:
```bash
pip uninstall PyQt6 -y
pip install PyQt6==6.5.3
```

## Recent Improvements (v2.0)

- **Fixed Qt Framework Consistency**: Standardized all modules to use PyQt6
- **Enhanced Error Handling**: Added try-catch blocks throughout the application
- **Improved UI/UX**: 
  - Added GroupBox containers for better organization
  - Color-coded status indicators
  - Better button styling with emojis
  - Improved spacing and layout
- **Better Logging**: Added console logging for debugging
- **Database Validation**: Enhanced error handling in database operations

## Future Enhancements

- [ ] Email notifications for fault updates
- [ ] GPS mapping integration for fault locations
- [ ] Mobile app for technicians
- [ ] Advanced reporting and analytics
- [ ] Automated technician assignment based on availability
- [ ] Priority-based fault queuing
- [ ] Real-time chat between technicians and customers

## Support

For issues or feature requests, please refer to the project documentation or contact the development team.

## License

This project is proprietary and confidential.
