# ResQ - Intelligent Disaster Response System for Earthquakes 🌍🚨

## Overview
**ResQ** is an intelligent system designed to improve the response to natural disasters (especially earthquakes) by instantly and securely connecting affected individuals with emergency teams. The system transforms a smartphone into an effective rescue tool and provides educational content to enhance the ability of individuals and communities to confront disasters.

## Architecture

[![Architecture diagram of itshla/resq-backend](docs/architecture.png)](https://gitdiagram.com/itshla/resq-backend?utm_source=readme&utm_medium=picture)

## Key Features

### For Citizens

- **Emergency Maps**: Locate the nearest facilities (hospitals, shelters, police stations).
- **Submit Reports**: Submit local damage reports in real-time via WebSocket.
- **Safety Guides**: Earthquake preparedness guide, procedures during and after an earthquake, and first aid instructions.
- **Trusted Contacts Network**: Share status with trusted contacts.
- **Safety Confirmation**: Instant notification to confirm safety (Safe / Not Safe - SOS).

### For Emergency Teams

- **Real-time Alert Notifications**: Receive instant emergency reports via WebSocket connection.
- **Smart Alert System**: Classifies reports by priority (Critical, High, Moderate, Low).
- **Team Tracking**: View and update the status of field teams.
- **Smart Routing**: Displays the shortest routes to affected areas.


### Shared Features
- **Early Warning**: Direct integration with seismic monitoring networks.
- **Instant Notifications**: Earthquake alerts via USGS API and Firebase.
- **Location Tracking**: Automatically sends location coordinates.
- **Earthquake News** : Live earthquake data integration with USGS API

## Security & Privacy

### Password Policy
- Passwords must contain:
  - At least 8 characters
  - Uppercase and lowercase letters
  - Numbers and special symbols
  -  No spaces.
- Prevents reusing the last 5 passwords
- Locks password changes for 30 days after each update

###  Data Encryption
Uses the AES-GCM-SIV algorithm for encryption to encrypt sensitive data

### Activity Auditing
- Full logging of login and logout activities 
- Tracks and monitors user activities via IP address
- Detects and flags suspicious login attempts (failed login attempts)

###  Privacy Control
- Provides ability to submit reports **anonymously**
- Implements report validation by cross-referencing with other reports in the same geographical area
- Ensures user privacy while maintaining data reliability

## Database Architecture
- **PostgreSQL** : Default Authentication
- **MongoDB** : For Real-time Data
- **Redis** : Caching & Background Tasks

## Technologies & Tools
### Django & Django REST Framework

**Key Packages & Add-on**:
- **Django Channels** (WebSocket)
- **Django Celery** (Asynchronous Tasks)
- **django-db-connection-pool** (DB Connection Pooling)
- **Redis** (Celery Broker)
- **PostgreSQL & MongoDB** (Databases)

###  Cloud Services:
**Firebase Cloud Messaging** (FCM) for notifications

## License

This project is licensed under the [PolyForm Strict License 1.0.0](./LICENSE).

- Noncommercial use only.
- No redistribution, modifications or derivative works.
- For commercial use or any other permission, contact **HLa Nissani**.
