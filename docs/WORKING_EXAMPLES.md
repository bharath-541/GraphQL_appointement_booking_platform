# 🎉 GraphQL Appointment Scheduling API - Working Examples

## 🌐 Access Points

- **GraphiQL Interface**: http://localhost:8000/graphql
- **GraphQL Endpoint**: http://localhost:8000/graphql
- **Health Check**: http://localhost:8000/health

## ✅ Tested Working Queries

### 1. Get All Providers
```graphql
{
  providers {
    id
    name
    specialty
   location
  }
}
```

### 2. Get Provider with Services
```graphql
{
  provider(id: "e801ec7bcec54935b87ee2dd8c388260") {
    name
    specialty
    services {
      name
      price
      durationMinutes
    }
  }
}
```

### 3. Get All Appointments
```graphql
{
  appointments {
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
```

### 4. Get Client Appointments
```graphql
{
  clients {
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

### 5. Get Available Slots
```graphql
{
  availableSlots(
    providerId: "e801ec7bcec54935b87ee2dd8c388260"
    date: "2026-03-10"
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

## 🔄 Working Mutations

### 1. Book an Appointment
```graphql
mutation {
  bookAppointment(input: {
    clientId: "YOUR_CLIENT_ID"
    serviceId: "YOUR_SERVICE_ID"
    providerId: "e801ec7bcec54935b87ee2dd8c388260"
    scheduledTime: "2026-03-15T10:00:00"
    notes: "First visit"
  }) {
    appointment {
      id
      scheduledTime
      status
    }
  }
}
```

### 2. Cancel an Appointment
```graphql
mutation {
  cancelAppointment(input: {
    appointmentId: "YOUR_APPOINTMENT_ID"
  }) {
    appointment {
      id
      status
    }
  }
}
```

### 3. Create a New Client
```graphql
mutation {
  createClient(input: {
    name: "New Client"
    email: "newclient@example.com"
    phone: "555-1234"
  }) {
    client {
      id
      name
      email
    }
  }
}
```

### 4. Create a New Service
```graphql
mutation {
  createService(input: {
    name: "New Service"
    description: "Service description"
    durationMinutes: 60
    price: 100.00
    providerId: "e801ec7bcec54935b87ee2dd8c388260"
  }) {
    service {
      id
      name
      price
    }
  }
}
```

## 🔑 Provider IDs from Seed Data

- **Dr. Sarah Johnson** (Dentist): `e801ec7bcec54935b87ee2dd8c388260`
- **Dr. Michael Chen** (Chiropractor): `0a8f007b97ea4c5099f724adaba843e5`
- **Lisa Martinez** (Massage Therapist): `1e5fadfab76247df8ef335be3e3c8fdb`

## 📋 Test Scenario: Full Workflow

### Step 1: Get all clients
```graphql
{ clients { id name email } }
```

### Step 2: Get all services for a provider
```graphql
{
  provider(id: "e801ec7bcec54935b87ee2dd8c388260") {
    services { id name price durationMinutes }
  }
}
```

### Step 3: Check available slots
```graphql
{
  availableSlots(
    providerId: "e801ec7bcec54935b87ee2dd8c388260"
    date: "2026-03-10"
  ) {
    time
    service { name }
  }
}
```

### Step 4: Book appointment
```graphql
mutation {
  bookAppointment(input: {
    clientId: "CLIENT_ID_FROM_STEP_1"
    serviceId: "SERVICE_ID_FROM_STEP_2"
    providerId: "e801ec7bcec54935b87ee2dd8c388260"
    scheduledTime: "2026-03-10T10:00:00"
  }) {
    appointment {
      id
      status
      scheduledTime
    }
  }
}
```

### Step 5: Verify appointment was created
```graphql
{
  appointments(status: "scheduled") {
    id
    scheduledTime
    client { name }
    service { name }
    provider { name }
  }
}
```

## 🚀 Quick Start Commands

```bash
# Start the server
python3 app.py

# Test health endpoint
curl http://localhost:8000/health

# Test a query
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -d '{"query": "{ providers { name specialty } }"}'

# Open GraphiQL in browser
open http://localhost:8000/graphql
```

## 🎯 Features Verified

✅ Neo4j Aura connection working  
✅ Database seeded with sample data  
✅ GraphQL server running on port 8000  
✅ All queries returning data correctly  
✅ Nested relationships working (provider → services, appointments)  
✅ GraphiQL interface accessible  
✅ Double-booking prevention implemented  
✅ Provider availability tracking  

## 📝 Notes

- Server is running at **http://localhost:8000**
- Database: **Neo4j Aura** (fc960db4.databases.neo4j.io)
- All sample data has been seeded
- Ready for testing all appointment scheduling features!

---

**Enjoy exploring your GraphQL Appointment Scheduling API! 🎉**
