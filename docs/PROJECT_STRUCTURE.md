# GraphQL Appointment Scheduling API - Modular Architecture

A production-ready GraphQL API for appointment scheduling with **Neo4j graph database** and **modular architecture**.

## 📁 Project Structure

```
project/
├── models/                     # Neo4j database models (neomodel)
│   ├── __init__.py
│   ├── service_provider.py
│   ├── service.py
│   ├── client.py
│   ├── appointment.py
│   └── availability.py
│
├── graphql_types/              # GraphQL type definitions
│   ├── __init__.py
│   ├── service_provider.py     # ServiceProviderType
│   ├── service.py              # ServiceType
│   ├── client.py               # ClientType
│   ├── appointment.py          # AppointmentType
│   └── availability.py         # AvailabilityType, AvailableSlotType
│
├── mutations/                  # GraphQL mutations
│   ├── __init__.py
│   ├── service_provider.py     # Create ServiceProvider
│   ├── service.py              # Create Service
│   ├── client.py               # Create Client
│   ├── appointment.py          # Book/Cancel/Update Appointment
│   └── availability.py         # Create Availability
│
├── queries/                    # GraphQL queries
│   ├── __init__.py
│   └── root.py                 # Root Query & Mutation classes
│
├── scripts/                    # Utility scripts
│   └── seed_data.py            # Sample data generator
│
├── tests/                      # Test suite
│   ├── test_api.py             # API integration tests
│   ├── test_connection.py      # Database connection tests
│   └── test_driver.py          # Neo4j driver tests
│
├── database.py                 # Neo4j connection management
├── config.py                   # Configuration from environment
├── schema.py                   # GraphQL schema assembly
├── app.py                      # Flask server entry point
├── .env                        # Environment variables (not in git)
├── .gitignore                  # Git ignore rules
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file:

```env
# Neo4j Configuration (Neo4j Aura or local)
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your-password
NEO4J_DATABASE=neo4j

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

### 3. Seed Database (Optional)

Populate with sample data:

```bash
python3 scripts/seed_data.py
```

### 4. Start Server

```bash
python3 app.py
```

Server will start on: http://localhost:8000

- **GraphQL Endpoint**: http://localhost:8000/graphql
- **GraphiQL IDE**: http://localhost:8000/graphql (in browser)
- **Health Check**: http://localhost:8000/health

## 📚 API Documentation

### Queries

#### Get All Providers
```graphql
{
  providers {
    id
    name
    email
    specialty
    location
  }
}
```

#### Get Provider with Services
```graphql
{
  provider(id: "provider-id-here") {
    name
    email
    services {
      id
      name
      description
      durationMinutes
      price
    }
    appointments {
      id
      scheduledTime
      status
    }
  }
}
```

#### Get Available Slots
```graphql
{
  availableSlots(providerId: "provider-id", date: "2024-03-15") {
    time
    service {
      name
      durationMinutes
      price
    }
  }
}
```

#### Get All Appointments
```graphql
{
  appointments {
    id
    scheduledTime
    status
    notes
    client {
      name
      email
    }
    service {
      name
      price
    }
    provider {
      name
      specialty
    }
  }
}
```

### Mutations

#### Create Service Provider
```graphql
mutation {
  createServiceProvider(input: {
    name: "Dr. John Doe"
    email: "john@example.com"
    specialty: "Dentistry"
    location: "New York"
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
    description: "Professional teeth cleaning"
    durationMinutes: 45
    price: 150.0
    providerId: "provider-id-here"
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
    name: "Jane Smith"
    email: "jane@example.com"
    phone: "+1234567890"
  }) {
    client {
      id
      name
      email
    }
  }
}
```

#### Book Appointment
```graphql
mutation {
  bookAppointment(input: {
    clientId: "client-id-here"
    serviceId: "service-id-here"
    providerId: "provider-id-here"
    scheduledTime: "2024-03-15T10:00:00"
    notes: "First visit"
  }) {
    appointment {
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
}
```

#### Cancel Appointment
```graphql
mutation {
  cancelAppointment(input: {
    appointmentId: "appointment-id-here"
  }) {
    appointment {
      id
      status
    }
  }
}
```

#### Create Availability
```graphql
mutation {
  createAvailability(input: {
    providerId: "provider-id-here"
    dayOfWeek: 1  # 0=Monday, 6=Sunday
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

## 🏗️ Architecture Benefits

### Modular Organization

1. **models/** - Database layer
   - Each entity in its own file
   - Clear separation of concerns
   - Easy to extend and maintain

2. **graphql_types/** - Presentation layer
   - GraphQL type definitions
   - Resolver methods for relationships
   - Independent of business logic

3. **mutations/** - Business logic
   - Input validation
   - Transaction handling
   - Error handling
   - Double-booking prevention

4. **queries/** - Query resolution
   - Data fetching logic
   - Filtering and pagination
   - Optimized Cypher queries

### Key Features

✅ **Double-Booking Prevention** - Automatic conflict detection  
✅ **Availability Management** - Provider schedule tracking  
✅ **Nested Relationships** - Efficient graph traversal  
✅ **Type Safety** - GraphQL schema validation  
✅ **Modular Design** - Easy to extend and test  
✅ **Neo4j Graph Database** - Relationship-first data model  

## 🔧 Technology Stack

- **Framework**: Flask 3.1.0
- **GraphQL**: Graphene 3.4.3
- **Database**: Neo4j (Aura or self-hosted)
- **ORM**: neomodel 6.0.1
- **Python**: 3.12+

## 💾 Database Models

### ServiceProvider
- Properties: name, email, specialty, location
- Relationships: services, appointments, availability

### Service
- Properties: name, description, duration_minutes, price
- Relationships: provider, appointments

### Client
- Properties: name, email, phone
- Relationships: appointments

### Appointment
- Properties: scheduled_time, status, notes, created_at
- Relationships: client, service, provider
- Status: scheduled, completed, cancelled, no_show

### Availability
- Properties: day_of_week, start_time, end_time
- Relationships: provider

## 🧪 Testing

Run health check:
```bash
curl http://localhost:8000/health
```

Test a simple query:
```bash
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -d '{"query": "{ providers { name email } }"}'
```

## 📝 Development

### Adding New Features

1. **New Model**: Create file in `models/` directory
2. **GraphQL Type**: Create type in `graphql_types/`
3. **Mutations**: Add mutations in `mutations/`
4. **Queries**: Add query resolvers in `queries/root.py`
5. **Update Schema**: Schema auto-assembles from modules

### Code Organization Guidelines

- Keep files small and focused (single responsibility)
- Use type hints for better IDE support
- Document complex resolver logic
- Handle errors gracefully with clear messages
- Use transactions for data modifications

## 🚨 Troubleshooting

### Import Errors
If you see "Import could not be resolved", ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Connection Issues
- Verify Neo4j instance is running
- Check credentials in `.env` file
- Ensure URL encoding for special characters in password
- For Neo4j Aura, use `neo4j+s://` protocol

### Port Already in Use
Kill existing process:
```bash
lsof -ti:8000 | xargs kill -9
```

## 📄 License

MIT License - feel free to use for your projects!

## 🤝 Contributing

Contributions welcome! Please follow the modular structure when adding new features.

---

**Built with ❤️ using GraphQL, Neo4j, and Python**
