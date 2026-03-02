#!/usr/bin/env python
"""
Seed data script for Appointment Scheduling System
Populates the database with sample providers, services, clients, and availability
"""

from neomodel import config as neomodel_config, db
from models import ServiceProvider, Service, Client, Appointment, Availability
from datetime import datetime, timedelta
from urllib.parse import quote_plus
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Neo4j connection
NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USERNAME = os.getenv('NEO4J_USERNAME', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', 'password')

# Build connection URL with credentials (URL-encoded)
if NEO4J_USERNAME and NEO4J_PASSWORD:
    # URL encode credentials to handle special characters
    encoded_username = quote_plus(NEO4J_USERNAME)
    encoded_password = quote_plus(NEO4J_PASSWORD)
    
    if "://" in NEO4J_URI:
        protocol, host = NEO4J_URI.split("://", 1)
        connection_url = f"{protocol}://{encoded_username}:{encoded_password}@{host}"
    else:
        connection_url = NEO4J_URI
else:
    connection_url = NEO4J_URI

neomodel_config.DATABASE_URL = connection_url


def clear_database():
    """Clear all nodes and relationships from the database"""
    print("🗑️  Clearing existing data...")
    db.cypher_query("MATCH (n) DETACH DELETE n")
    print("✅ Database cleared")


def create_providers_and_services():
    """Create sample service providers and their services"""
    print("\n👨‍⚕️ Creating service providers and services...")
    
    # Provider 1: Dr. Sarah Johnson (Dentist)
    provider1 = ServiceProvider(
        name="Dr. Sarah Johnson",
        email="sarah.johnson@dental.com",
        specialty="General Dentistry",
        location="123 Main St, New York, NY"
    ).save()
    
    service1_1 = Service(
        name="Dental Cleaning",
        description="Regular dental cleaning and checkup",
        duration_minutes=45,
        price=150.00
    ).save()
    provider1.services.connect(service1_1)
    
    service1_2 = Service(
        name="Teeth Whitening",
        description="Professional teeth whitening treatment",
        duration_minutes=60,
        price=300.00
    ).save()
    provider1.services.connect(service1_2)
    
    service1_3 = Service(
        name="Cavity Filling",
        description="Tooth cavity filling procedure",
        duration_minutes=90,
        price=250.00
    ).save()
    provider1.services.connect(service1_3)
    
    # Provider 2: Dr. Michael Chen (Chiropractor)
    provider2 = ServiceProvider(
        name="Dr. Michael Chen",
        email="michael.chen@chiro.com",
        specialty="Chiropractic Care",
        location="456 Oak Ave, Brooklyn, NY"
    ).save()
    
    service2_1 = Service(
        name="Initial Consultation",
        description="First-time consultation and assessment",
        duration_minutes=30,
        price=100.00
    ).save()
    provider2.services.connect(service2_1)
    
    service2_2 = Service(
        name="Spinal Adjustment",
        description="Chiropractic spinal adjustment treatment",
        duration_minutes=45,
        price=120.00
    ).save()
    provider2.services.connect(service2_2)
    
    # Provider 3: Lisa Martinez (Massage Therapist)
    provider3 = ServiceProvider(
        name="Lisa Martinez",
        email="lisa.martinez@spa.com",
        specialty="Massage Therapy",
        location="789 Wellness Blvd, Manhattan, NY"
    ).save()
    
    service3_1 = Service(
        name="Swedish Massage",
        description="Relaxing full-body Swedish massage",
        duration_minutes=60,
        price=90.00
    ).save()
    provider3.services.connect(service3_1)
    
    service3_2 = Service(
        name="Deep Tissue Massage",
        description="Therapeutic deep tissue massage",
        duration_minutes=90,
        price=130.00
    ).save()
    provider3.services.connect(service3_2)
    
    print(f"✅ Created 3 providers with 7 services")
    
    return [provider1, provider2, provider3]


def create_availability(providers):
    """Create availability schedules for providers"""
    print("\n📅 Creating provider availability...")
    
    # Provider 1: Monday-Friday, 9 AM - 5 PM
    for day in range(5):  # Monday to Friday
        avail = Availability(
            day_of_week=day,
            start_time="09:00",
            end_time="17:00"
        ).save()
        providers[0].availability.connect(avail)
    
    # Provider 2: Monday-Saturday, 8 AM - 6 PM
    for day in range(6):  # Monday to Saturday
        avail = Availability(
            day_of_week=day,
            start_time="08:00",
            end_time="18:00"
        ).save()
        providers[1].availability.connect(avail)
    
    # Provider 3: Tuesday-Sunday, 10 AM - 8 PM (closed Monday)
    for day in range(1, 7):  # Tuesday to Sunday
        avail = Availability(
            day_of_week=day,
            start_time="10:00",
            end_time="20:00"
        ).save()
        providers[2].availability.connect(avail)
    
    print("✅ Created availability schedules for all providers")


def create_clients():
    """Create sample clients"""
    print("\n👥 Creating clients...")
    
    client1 = Client(
        name="John Doe",
        email="john.doe@email.com",
        phone="555-0101"
    ).save()
    
    client2 = Client(
        name="Jane Smith",
        email="jane.smith@email.com",
        phone="555-0102"
    ).save()
    
    client3 = Client(
        name="Robert Williams",
        email="robert.williams@email.com",
        phone="555-0103"
    ).save()
    
    client4 = Client(
        name="Emily Brown",
        email="emily.brown@email.com",
        phone="555-0104"
    ).save()
    
    print("✅ Created 4 clients")
    
    return [client1, client2, client3, client4]


def create_appointments(providers, clients):
    """Create sample appointments"""
    print("\n📋 Creating appointments...")
    
    # Get services for each provider
    provider1_services = list(providers[0].services.all())
    provider2_services = list(providers[1].services.all())
    provider3_services = list(providers[2].services.all())
    
    # Appointment 1: Scheduled - John with Dr. Johnson (Dental Cleaning)
    tomorrow = datetime.now() + timedelta(days=1)
    tomorrow_10am = tomorrow.replace(hour=10, minute=0, second=0, microsecond=0)
    
    appt1 = Appointment(
        scheduled_time=tomorrow_10am,
        status='scheduled',
        notes='First time patient'
    ).save()
    clients[0].appointments.connect(appt1)
    provider1_services[0].appointments.connect(appt1)
    providers[0].appointments.connect(appt1)
    
    # Appointment 2: Scheduled - Jane with Dr. Chen (Spinal Adjustment)
    tomorrow_2pm = tomorrow.replace(hour=14, minute=0, second=0, microsecond=0)
    
    appt2 = Appointment(
        scheduled_time=tomorrow_2pm,
        status='scheduled',
        notes='Follow-up appointment'
    ).save()
    clients[1].appointments.connect(appt2)
    provider2_services[1].appointments.connect(appt2)
    providers[1].appointments.connect(appt2)
    
    # Appointment 3: Scheduled - Emily with Lisa (Swedish Massage)
    day_after = datetime.now() + timedelta(days=2)
    day_after_3pm = day_after.replace(hour=15, minute=0, second=0, microsecond=0)
    
    appt3 = Appointment(
        scheduled_time=day_after_3pm,
        status='scheduled'
    ).save()
    clients[3].appointments.connect(appt3)
    provider3_services[0].appointments.connect(appt3)
    providers[2].appointments.connect(appt3)
    
    # Appointment 4: Completed - Robert with Dr. Johnson (Teeth Whitening)
    yesterday = datetime.now() - timedelta(days=1)
    yesterday_11am = yesterday.replace(hour=11, minute=0, second=0, microsecond=0)
    
    appt4 = Appointment(
        scheduled_time=yesterday_11am,
        status='completed',
        notes='Patient satisfied with results'
    ).save()
    clients[2].appointments.connect(appt4)
    provider1_services[1].appointments.connect(appt4)
    providers[0].appointments.connect(appt4)
    
    # Appointment 5: Cancelled - Jane with Lisa (Deep Tissue Massage)
    last_week = datetime.now() - timedelta(days=7)
    last_week_4pm = last_week.replace(hour=16, minute=0, second=0, microsecond=0)
    
    appt5 = Appointment(
        scheduled_time=last_week_4pm,
        status='cancelled',
        notes='Client called to cancel due to illness'
    ).save()
    clients[1].appointments.connect(appt5)
    provider3_services[1].appointments.connect(appt5)
    providers[2].appointments.connect(appt5)
    
    print("✅ Created 5 appointments with various statuses")


def print_summary(providers):
    """Print summary of seeded data"""
    print("\n" + "="*60)
    print("📊 DATABASE SEED SUMMARY")
    print("="*60)
    
    print("\n🔑 Provider IDs (use these for testing):")
    for i, provider in enumerate(providers, 1):
        print(f"   {i}. {provider.name}: {provider.uid}")
    
    print("\n💡 Quick Test Queries:")
    print(f"""
    # Get all providers
    query {{
      providers {{
        id
        name
        specialty
        services {{
          name
          price
          durationMinutes
        }}
      }}
    }}
    
    # Get available slots for Dr. Sarah Johnson
    query {{
      availableSlots(providerId: "{providers[0].uid}", date: "{(datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')}") {{
        time
        service {{
          name
          price
        }}
      }}
    }}
    
    # Get all appointments
    query {{
      appointments {{
        id
        scheduledTime
        status
        client {{ name }}
        service {{ name }}
        provider {{ name }}
      }}
    }}
    """)
    
    print("\n✨ Database seeding completed successfully!")
    print(f"🌐 Access GraphiQL at: http://localhost:5000/graphql")
    print("="*60 + "\n")


def main():
    """Main seed function"""
    print("\n" + "="*60)
    print("🌱 SEEDING APPOINTMENT SCHEDULING DATABASE")
    print("="*60)
    
    try:
        # Test connection
        print("\n🔌 Testing database connection...")
        db.cypher_query("MATCH (n) RETURN count(n) LIMIT 1")
        print("✅ Connected to Neo4j")
        
        # Clear existing data
        clear_database()
        
        # Create data
        providers = create_providers_and_services()
        create_availability(providers)
        clients = create_clients()
        create_appointments(providers, clients)
        
        # Print summary
        print_summary(providers)
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
        print("\nMake sure Neo4j is running and credentials are correct.")
        print("Check your .env file or update NEO4J_* environment variables.")
        raise


if __name__ == "__main__":
    main()
