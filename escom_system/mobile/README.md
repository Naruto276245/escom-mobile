# ESCOM Mobile Application

A mobile version of the ESCOM Fault Reporting and Response System built with Kivy and KivyMD.

## Features

- **User Authentication**: Secure login system with role-based access (Admin, Technician, Customer)
- **Customer Dashboard**: Report electrical faults with detailed descriptions and locations
- **Technician Dashboard**: View assigned tasks, update status, and add completion notes
- **Admin Dashboard**: Manage all faults, view statistics, and assign technicians
- **Touch-Friendly UI**: Optimized for mobile devices with Material Design components
- **Cross-Platform**: Can be built for Android, iOS, and desktop

## System Requirements

- Python 3.8 or higher
- Kivy 2.2.0
- KivyMD 1.2.0
- For Android: Buildozer

## Installation

### Desktop Testing

**Note**: Kivy installation on Windows can be challenging due to dependency issues. For best results, use a Linux environment or proceed directly to Android build.

1. **Install dependencies** (Linux/Mac recommended):
```bash
cd escom_system
pip install -r requirements.txt
```

2. **Run the mobile app on desktop**:
```bash
python mobile/main.py
```

**Windows Alternative**: Use WSL (Windows Subsystem for Linux) or Docker for desktop testing.

### Android Build

1. **Install Buildozer**:
```bash
pip install buildozer
buildozer init
```

2. **Build APK**:
```bash
buildozer android debug
```

3. **Install on device**:
```bash
buildozer android deploy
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
mobile/
├── main.py              # Main application entry point
├── database.py          # Database initialization and queries
├── auth.py              # Authentication and session management
└── ui/
    ├── login.py         # Login screen
    ├── customer.py      # Customer dashboard
    ├── technician.py    # Technician dashboard
    └── admin.py         # Admin dashboard
```

## Key Differences from Desktop Version

- **UI Framework**: Uses Kivy/KivyMD instead of PyQt6
- **Touch-Optimized**: All components designed for touch interaction
- **Responsive Layouts**: Adapts to different screen sizes
- **Material Design**: Modern Material Design 3 components
- **Mobile-First**: Optimized for mobile usage patterns

## Troubleshooting

### Import Errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Buildozer Issues
If you encounter Buildozer issues, ensure you have:
- Android SDK installed
- Android NDK installed
- Java JDK installed
- Proper environment variables set

### Database Errors
If you encounter database errors, delete `escom_system.db` and restart the application. The database will be automatically recreated with seed data.

## Future Enhancements

- [ ] Push notifications for fault updates
- [ ] GPS integration for fault locations
- [ ] Camera integration for fault photos
- [ ] Offline mode support
- [ ] Real-time chat between technicians and customers
- [ ] Biometric authentication
