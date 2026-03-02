# Migration Guide: Monolithic → Modular

This guide explains how the code was reorganized from monolithic files to modular structure.

## File Mapping

### models.py → models/
```
OLD: models.py (100 lines)

NEW:
├── models/__init__.py             # Exports all models
├── models/service_provider.py     # ServiceProvider class
├── models/service.py              # Service class
├── models/client.py               # Client class
├── models/appointment.py          # Appointment class
└── models/availability.py         # Availability class
```

**Import Changes:**
```python
# OLD
from models import ServiceProvider, Service

# NEW (Same!)
from models import ServiceProvider, Service
# Works because of models/__init__.py
```

### schema.py → graphql_types/ + queries/
```
OLD: schema.py (360 lines)
- ServiceProviderType
- ServiceType
- ClientType
- AppointmentType
- AvailabilityType
- AvailableSlotType
- Input types
- Mutation classes
- Query class

NEW:
├── graphql_types/
│   ├── service_provider.py        # ServiceProviderType
│   ├── service.py                 # ServiceType
│   ├── client.py                  # ClientType
│   ├── appointment.py             # AppointmentType
│   └── availability.py            # AvailabilityType, AvailableSlotType
│
├── mutations/
│   ├── appointment.py             # Input types + Mutations
│   ├── service_provider.py        # Input types + Mutations
│   ├── service.py                 # Input types + Mutations
│   ├── client.py                  # Input types + Mutations
│   └── availability.py            # Input types + Mutations
│
├── queries/
│   └── root.py                    # Query and Mutations classes
│
└── schema.py                      # Schema assembly (5 lines)
```

**Import Changes:**
```python
# OLD
from schema import schema, ServiceProviderType

# NEW - Schema
from schema import schema  # Same!

# NEW - Types
from graphql_types import ServiceProviderType
```

### resolvers.py → mutations/ + queries/
```
OLD: resolvers.py (553 lines)
- Helper functions
- Query resolvers (get_provider, get_all_providers, etc.)
- Mutation resolvers (book_appointment, cancel_appointment, etc.)

NEW:
├── mutations/
│   ├── appointment.py             # Booking logic + helpers
│   ├── service_provider.py        # Create provider
│   ├── service.py                 # Create service
│   ├── client.py                  # Create client
│   └── availability.py            # Create availability
│
└── queries/
    └── root.py                    # All query resolvers
```

**Import Changes:**
```python
# OLD
from resolvers import book_appointment, get_provider

# NEW - Mutations
from mutations.appointment import BookAppointment

# NEW - Queries (usually internal to queries/root.py)
# Query resolvers are now methods in Query class
```

### New Files

#### database.py
Connection management extracted from app.py:
```python
from database import init_db

# Initialize connection
init_db()
```

## Code Examples

### Before: Adding a New Feature

**Task**: Add "rating" field to appointments

**Steps:**
1. Open `models.py`, find Appointment class (~line 60)
2. Add field `rating = FloatProperty()`
3. Open `schema.py`, find AppointmentType (~line 130)
4. Add field `rating = Float()`
5. Open `resolvers.py`, find get_appointment (~line 180)
6. Update resolver to include rating
7. Open `resolvers.py`, find book_appointment (~line 350)
8. Update mutation if needed

**Problems:**
- Multiple large files
- Easy to miss locations
- Scroll fatigue
- Risk of touching unrelated code

### After: Adding a New Feature

**Task**: Add "rating" field to appointments

**Steps:**
1. Open `models/appointment.py` (30 lines)
2. Add field `rating = FloatProperty()`
3. Open `graphql_types/appointment.py` (15 lines)
4. Add field `rating = Float()`
5. Done! (Mutations inherit from type)

**Benefits:**
- Small, focused files
- Clear what needs updating
- No scrolling
- Safe changes

## Import Pattern Changes

### Models
```python
# OLD and NEW (same)
from models import ServiceProvider, Service, Client, Appointment, Availability
```

### GraphQL Types
```python
# OLD
from schema import ServiceProviderType, ServiceType

# NEW
from graphql_types import ServiceProviderType, ServiceType
```

### Mutations
```python
# OLD
from schema import BookAppointment, CreateServiceProvider

# NEW
from mutations import BookAppointment, CreateServiceProvider
```

### Schema
```python
# OLD and NEW (same)
from schema import schema
```

## Testing Updates

### Before
```python
# Test everything together
from schema import schema, BookAppointment
from models import Appointment
from resolvers import check_appointment_conflict

# All in global namespace
```

### After
```python
# Test specific components
from mutations.appointment import BookAppointment, check_appointment_conflict
from models import Appointment
from graphql_types import AppointmentType

# Clear boundaries
```

## Backward Compatibility

The modular structure maintains compatibility:

```python
# These still work!
from models import ServiceProvider  ✅
from schema import schema           ✅

# Only type imports change location
from schema import ServiceProviderType      ❌
from graphql_types import ServiceProviderType  ✅
```

## Migration Checklist

If you have existing code using the old structure:

- [ ] Update type imports: `schema` → `graphql_types`
- [ ] Update mutation imports: `schema` → `mutations`
- [ ] Model imports unchanged
- [ ] Schema import unchanged
- [ ] Update your own resolver files if any
- [ ] Run tests to verify functionality

## Common Issues

### Issue: "Cannot import ServiceProviderType"
```python
# Wrong
from types import ServiceProviderType

# Correct
from graphql_types import ServiceProviderType
```

Note: `types` is a Python built-in module, so we use `graphql_types`

### Issue: "No module named 'models.appointment'"
Solution: Ensure `__init__.py` exists in `models/` directory

### Issue: Circular imports
Solution: Use lazy imports with lambda in GraphQL fields:
```python
provider = Field(lambda: __import__('graphql_types.service_provider', 
                 fromlist=['ServiceProviderType']).ServiceProviderType)
```

## Benefits Summary

| Aspect | Before | After |
|--------|--------|-------|
| Lines per file | 100-550 | 15-80 |
| Time to locate code | 5-10 min | 30 sec |
| Merge conflicts | High | Low |
| Test isolation | Difficult | Easy |
| Onboarding time | Days | Hours |
| Scalability | Limited | Excellent |

## Next Steps

1. Read [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for full structure
2. Read [ARCHITECTURE_BENEFITS.md](ARCHITECTURE_BENEFITS.md) for detailed benefits
3. Look at `models/` directory for examples
4. Try adding a new feature following the pattern

---

**Old code is backed up in `old_structure/` directory**
