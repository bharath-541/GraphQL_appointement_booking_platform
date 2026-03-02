# 📅 Appointment Scheduling GraphQL API

A production-ready GraphQL API for managing appointments, service providers, services, and clients. Built with **Python**, **Graphene**, **Flask**, and **Neo4j** graph database.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Graphene](https://img.shields.io/badge/Graphene-3.4+-purple.svg)](https://graphene-python.org/)
[![Neo4j](https://img.shields.io/badge/Neo4j-5.x-green.svg)](https://neo4j.com/)
[![Flask](https://img.shields.io/badge/Flask-3.1+-red.svg)](https://flask.palletsprojects.com/)

## �️ Clean Modular Architecture

This project uses a **production-ready folder structure**:

```
GraphQL/
├── models/              # Database layer
├── graphql_types/       # GraphQL types
├── mutations/           # Business logic
├── queries/             # Query resolvers
├── scripts/             # Utilities
├── tests/               # Test suite
├── docs/                # Documentation
├── database.py          # DB config
├── schema.py            # Schema
└── app.py               # Server
```

**Benefits**: Easy to navigate, test, and scale. See [docs/](docs/) for guides.

## �🌟 Features

- **Service Provider Management**: Create and manage service providers with specialties and locations
- **Service Catalog**: Define services with duration and pricing
- **Client Management**: Track clients and their appointment history
- **Intelligent Scheduling**: Book appointments with availability checking
- **⚠️ Double-Booking Prevention**: Automatic conflict detection to prevent overlapping appointments
- **Availability Tracking**: Manage provider schedules by day and time
- **Appointment Status**: Track appointments through their lifecycle (scheduled, completed, cancelled, no_show)
- **Available Slots Query**: Find open time slots for providers

## 🗂️ Database Models

### Nodes
- **ServiceProvider**: Providers offering services (id, name, email, specialty, location)
- **Service**: Services offered (id, name, description, duration_minutes, price)
- **Client**: Customers booking appointments (id, name, email, phone)
- **Appointment**: Scheduled appointments (id, scheduled_time, status, notes)
- **Availability**: Provider availability schedules (id, day_of_week, start_time, end_time)

### Relationships
- ServiceProvider → OFFERS → Service
- ServiceProvider → HAS_APPOINTMENT → Appointment
- ServiceProvider → HAS_AVAILABILITY → Availability
- Client → BOOKED → Appointment
- Service → SCHEDULED_FOR → Appointment

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Neo4j Database (4.x or 5.x)
- pip (Python package manager)

### 1. Install Neo4j

**Using Docker (Recommended):**
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/your_password \
  neo4j:latest
```

**Or download from:** https://neo4j.com/download/

Access Neo4j Browser at: http://localhost:7474

### 2. Clone and Setup

```bash
cd /Users/pernibharath/Desktop/GraphQL

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your Neo4j credentials
# NEO4J_URI=bolt://localhost:7687
# NEO4J_USERNAME=neo4j
# NEO4J_PASSWORD=your_password_here
```

### 4. Seed Database

```bash
python seed_data.py
```

This will populate the database with sample providers, services, clients, and appointments.

### 5. Run the Server

```bash
python app.py
```

Server will start at: **http://localhost:8000**

🌐 **GraphiQL IDE available at: http://localhost:8000/graphql**

✅ **Health Check: http://localhost:8000/health**

### 6. Test the API

Open http://localhost:8000/graphql in your browser to access the interactive GraphiQL interface.

**Quick Test Query:**
```graphql
{
  providers {
    id
    name
    email
    specialty
    services {
      name
      price
    }
  }
}
```

**Quick Test Mutation:**
```graphql
mutation {
  createClient(name: "John Doe", email: "john@test.com", phone: "555-1234") {
    client {
      id
      name
      email
    }
  }
}
```

## 📖 API Documentation

### Queries

#### Get All Providers

```graphql
query {
  providers {
    id
    name
    email
    specialty
    location
    services {
      name
      price
      durationMinutes
    }
  }
}
```

#### Get Provider with Appointments

```graphql
query {
  provider(id: "YOUR_PROVIDER_ID") {
    name
    specialty
    services {
      name
      price
      durationMinutes
    }
    appointments {
      scheduledTime
      status
      client {
        name
        email
      }
      service {
        name
      }
    }
  }
}
```

#### Get Client Appointments

```graphql
query {
  client(id: "YOUR_CLIENT_ID") {
    name
    email
    appointments {
      id
      scheduledTime
      status
      provider {
        name
        specialty
      }
      service {
        name
        price
        durationMinutes
      }
    }
  }
}
```

#### Get Available Slots

```graphql
query {
  availableSlots(
    providerId: "YOUR_PROVIDER_ID"
    date: "2024-02-01"
  ) {
    time
    service {
      name
      price
      durationMinutes
    }
  }
}
```

#### Get Appointments with Filters

```graphql
query {
  appointments(
    providerId: "YOUR_PROVIDER_ID"
    status: "scheduled"
  ) {
    id
    scheduledTime
    status
    client {
      name
    }
    service {
      name
    }
  }
}
```

### Mutations

#### Create Service Provider

```graphql
mutation {
  createServiceProvider(input: {
    name: "Dr. Sarah Johnson"
    email: "sarah@example.com"
    specialty: "Dentistry"
    location: "New York, NY"
  }) {
    provider {
      id
      name
      email
    }
  }
}
```

#### Create Service

```graphql
mutation {
  createService(input: {
    name: "Dental Cleaning"
    description: "Regular dental checkup and cleaning"
    durationMinutes: 45
    price: 150.00
    providerId: "YOUR_PROVIDER_ID"
  }) {
    service {
      id
      name
      price
    }
  }
}
```

#### Create Client

```graphql
mutation {
  createClient(input: {
    name: "John Doe"
    email: "john@example.com"
    phone: "555-0123"
  }) {
    client {
      id
      name
      email
    }
  }
}
```

#### Create Provider Availability

```graphql
mutation {
  createAvailability(input: {
    providerId: "YOUR_PROVIDER_ID"
    dayOfWeek: 1  # 0=Monday, 1=Tuesday, etc.
    startTime: "09:00"
    endTime: "17:00"
  }) {
    availability {
      id
      dayOfWeek
      startTime
      endTime
    }
  }
}
```

#### Book Appointment

**Important:** DateTime must include timezone: `+00:00` or `Z`

```graphql
mutation {
  bookAppointment(input: {
    clientId: "YOUR_CLIENT_ID"
    serviceId: "YOUR_SERVICE_ID"
    providerId: "YOUR_PROVIDER_ID"
    scheduledTime: "2026-03-10T14:00:00+00:00"
    notes: "First visit"
  }) {
    appointment {
      id
      scheduledTime
      status
      client {
        name
        email
      }
      service {
        name
        price
        durationMinutes
      }
      provider {
        name
        specialty
      }
    }
  }
}
```

#### Cancel Appointment

```graphql
mutation {
  cancelAppointment(input: {
    appointmentId: "YOUR_APPOINTMENT_ID"
  }) {
    appointment {
      id
      status
      scheduledTime
      client {
        name
      }
      service {
        name
      }
      provider {
        name
      }
    }
  }
}
```

#### Update Appointment Status

```graphql
mutation {
  updateAppointmentStatus(input: {
    appointmentId: "YOUR_APPOINTMENT_ID"
    status: "completed"  # scheduled | completed | cancelled | no_show
  }) {
    appointment {
      id
      status
    }
  }
}
```

## ✅ Testing

### Test Case 1: Provider Availability Tracking

```graphql
# Create availability
mutation {
  createAvailability(input: {
    providerId: "provider_id_here"
    dayOfWeek: 1  # Tuesday
    startTime: "09:00"
    endTime: "17:00"
  }) {
    availability {
      id
      dayOfWeek
      startTime
      endTime
    }
  }
}

# Verify by querying provider
query {
  provider(id: "provider_id_here") {
    name
    availability {
      dayOfWeek
      startTime
      endTime
    }
  }
}
```

### Test Case 2: No Double Booking

```graphql
# Book first appointment
mutation {
  bookAppointment(input: {
    clientId: "client_id"
    serviceId: "service_id"
    providerId: "provider_id"
    scheduledTime: "2024-02-06T10:00:00"
  }) {
    appointment {
      id
      status
    }
  }
}

# Try to book overlapping appointment (should fail)
mutation {
  bookAppointment(input: {
    clientId: "another_client_id"
    serviceId: "service_id"
    providerId: "provider_id"
    scheduledTime: "2024-02-06T10:15:00"  # Overlaps with first
  }) {
    appointment {
      id
    }
  }
}
# Expected: Error "This time slot is already booked"
```

### Test Case 3: Duration Respected

```graphql
# Check available slots (respects service duration)
query {
  availableSlots(
    providerId: "provider_id"
    date: "2024-02-06"
  ) {
    time
    service {
      name
      durationMinutes
    }
  }
}
```

### Test Case 4: Cancel Updates Status

```graphql
mutation {
  cancelAppointment(input: {
    appointmentId: "appointment_id"
  }) {
    appointment {
      id
      status  # Should be "cancelled"
    }
  }
}
```

### Test Case 5: Client Views All Appointments

```graphql
query {
  client(id: "client_id") {
    name
    appointments {
      scheduledTime
      status
      service {
        name
        price
      }
      provider {
        name
      }
    }
  }
}
```

### Test Case 6: Provider Views Schedule

```graphql
query {
  provider(id: "provider_id") {
    name
    appointments(scheduledTime: "2024-02-06") {
      scheduledTime
      status
      client {
        name
        phone
      }
      service {
        name
        durationMinutes
      }
    }
  }
}
```

## 🏗️ Project Structure

```
GraphQL/
├── models/                # Database layer (6 model files)
│   ├── service_provider.py
│   ├── service.py
│   ├── client.py
│   ├── appointment.py
│   ├── availability.py
│   └── __init__.py
├── graphql_types/         # GraphQL type definitions (6 files)
│   ├── service_provider.py
│   ├── service.py
│   ├── client.py
│   ├── appointment.py
│   ├── availability.py
│   └── __init__.py
├── mutations/             # Business logic (6 files)
│   ├── appointment.py     # BookAppointment, CancelAppointment
│   ├── service_provider.py
│   ├── service.py
│   ├── client.py
│   ├── availability.py
│   └── __init__.py
├── queries/               # Query resolvers
│   └── root.py            # Query and Mutations classes
├── scripts/               # Utilities
│   └── seed_data.py       # Database seeding
├── tests/                 # Test suite
│   ├── test_api.py
│   ├── test_connection.py
│   └── test_driver.py
├── docs/                  # Documentation (8 guides)
├── app.py                 # Flask application
├── config.py              # Configuration
├── database.py            # Neo4j connection
├── schema.py              # GraphQL schema assembly
├── requirements.txt       # Dependencies
└── README.md              # This file
```

## 🔧 Configuration

Environment variables (`.env`):

```bash
# Neo4j Configuration
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password

# Flask Configuration (optional)
DEBUG=True
HOST=0.0.0.0
PORT=8000
```

## 🔍 Key Features Explained

### Double-Booking Prevention

The system automatically prevents double-booking by:
1. Checking existing scheduled appointments
2. Calculating appointment end time (start + service duration)
3. Detecting time overlaps before confirming bookings
4. Returning an error if a conflict is detected

Implementation in [mutations/appointment.py](mutations/appointment.py)

### Availability Checking

Before booking:
1. System verifies provider has availability for the requested day
2. Checks if requested time falls within availability window
3. Ensures appointment respects service duration

### Status Lifecycle

Appointments progress through statuses:
- `scheduled` → Initial state when booked
- `completed` → Service was provided
- `cancelled` → Appointment was cancelled
- `no_show` → Client didn't attend

## 🐛 Troubleshooting

### Connection Error

```
Error: Could not connect to Neo4j
```

**Solution:** Ensure Neo4j is running and credentials in `.env` are correct.

```bash
# Check Neo4j status (Docker)
docker ps | grep neo4j

# Restart Neo4j
docker restart neo4j
```

### Import Errors

```
ModuleNotFoundError: No module named 'graphene'
```

**Solution:** Install dependencies

```bash
pip install -r requirements.txt
```

### Port Already in Use

```
OSError: [Errno 48] Address already in use
```

**Solution:** Change port in `.env` or kill process using port 8000

```bash
# Find and kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or change PORT in .env
PORT=8001
```

## 📚 Technologies Used

- **Python 3.8+** - Programming language
- **Graphene** - GraphQL framework for Python
- **Flask** - Web framework
- **Neo4j** - Graph database
- **Neomodel** - ORM for Neo4j
- **Flask-GraphQL** - GraphQL integration for Flask

## 🤝 Contributing

This is a demonstration project. Feel free to fork and enhance!

## 📝 License

MIT License - Feel free to use this project for learning and development.

## 🎯 Next Steps

Potential enhancements:
- [ ] Add authentication/authorization
- [ ] Implement recurring appointments
- [ ] Add email notifications
- [ ] Timezone support
- [ ] Payment processing integration
- [ ] Calendar integration (Google Calendar, etc.)
- [ ] SMS reminders
- [ ] Advanced filtering and search
- [ ] Provider reviews and ratings
- [ ] Multi-location support

---

**Built with ❤️ using Python, Graphene, and Neo4j**

For questions or issues, please check the troubleshooting section or review the code comments.