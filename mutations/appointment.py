"""Appointment mutations"""
from graphene import Mutation, Field, String, DateTime, InputObjectType
from graphql_types.appointment import AppointmentType
from graphql_types.client import ClientType
from graphql_types.service import ServiceType
from graphql_types.service_provider import ServiceProviderType
from models import Client, Service, ServiceProvider, Appointment
from datetime import datetime, timedelta
from neomodel import db


def check_appointment_conflict(provider_id, scheduled_time, service_duration, exclude_appointment_id=None):
    """Check if there's any conflicting appointment (double booking prevention)"""
    provider = ServiceProvider.nodes.get_or_none(uid=provider_id)
    if not provider:
        return False
    
    end_time = scheduled_time + timedelta(minutes=service_duration)
    
    # Get all scheduled appointments for this provider
    query = """
    MATCH (p:ServiceProvider {uid: $provider_id})-[:HAS_APPOINTMENT]->(a:Appointment)
    WHERE a.status = 'scheduled'
    RETURN a
    """
    
    params = {'provider_id': provider_id}
    results, meta = db.cypher_query(query, params)
    
    for record in results:
        appointment = Appointment.inflate(record[0])
        
        # Skip the current appointment if we're updating
        if exclude_appointment_id and appointment.uid == exclude_appointment_id:
            continue
        
        # Get the service duration for this appointment
        service = appointment.service.single()
        if service:
            appointment_end = appointment.scheduled_time + timedelta(minutes=service.duration_minutes)
            
            # Check for overlap
            if (scheduled_time < appointment_end and end_time > appointment.scheduled_time):
                return True  # Conflict found
    
    return False  # No conflict


def check_availability(provider_id, scheduled_time):
    """Check if the provider is available at the scheduled time"""
    day_of_week = scheduled_time.weekday()
    time_str = scheduled_time.strftime("%H:%M")
    
    provider = ServiceProvider.nodes.get_or_none(uid=provider_id)
    if not provider:
        return False
    
    # Check if provider has availability for this day
    availabilities = provider.availability.all()
    
    for avail in availabilities:
        if avail.day_of_week == day_of_week:
            if avail.start_time <= time_str <= avail.end_time:
                return True
    
    return False


class BookAppointmentInput(InputObjectType):
    client_id = String(required=True)
    service_id = String(required=True)
    provider_id = String(required=True)
    scheduled_time = DateTime(required=True)
    notes = String()


class BookAppointment(Mutation):
    class Arguments:
        input = BookAppointmentInput(required=True)
    
    appointment = Field(AppointmentType)
    
    @staticmethod
    def mutate(root, info, input):
        # Validate inputs
        client = Client.nodes.get_or_none(uid=input.client_id)
        if not client:
            raise Exception("Client not found")
        
        service = Service.nodes.get_or_none(uid=input.service_id)
        if not service:
            raise Exception("Service not found")
        
        provider = ServiceProvider.nodes.get_or_none(uid=input.provider_id)
        if not provider:
            raise Exception("Provider not found")
        
        # Convert scheduled_time to datetime if it's a string
        if isinstance(input.scheduled_time, str):
            scheduled_time = datetime.fromisoformat(input.scheduled_time.replace('Z', '+00:00'))
        else:
            scheduled_time = input.scheduled_time
        
        # Check provider availability
        if not check_availability(input.provider_id, scheduled_time):
            raise Exception("Provider is not available at this time")
        
        # Check for conflicts (double booking prevention)
        if check_appointment_conflict(input.provider_id, scheduled_time, service.duration_minutes):
            raise Exception("This time slot is already booked")
        
        # Create appointment
        appointment = Appointment(
            scheduled_time=scheduled_time,
            status='scheduled',
            notes=input.notes if hasattr(input, 'notes') else None
        ).save()
        
        # Create relationships
        client.appointments.connect(appointment)
        service.appointments.connect(appointment)
        provider.appointments.connect(appointment)
        
        # Build response
        result = AppointmentType(
            id=appointment.uid,
            scheduled_time=appointment.scheduled_time,
            status=appointment.status,
            notes=appointment.notes,
            created_at=appointment.created_at,
            client=ClientType(
                id=client.uid,
                name=client.name,
                email=client.email,
                phone=client.phone
            ),
            service=ServiceType(
                id=service.uid,
                name=service.name,
                description=service.description,
                duration_minutes=service.duration_minutes,
                price=service.price
            ),
            provider=ServiceProviderType(
                id=provider.uid,
                name=provider.name,
                email=provider.email,
                specialty=provider.specialty,
                location=provider.location
            )
        )
        
        return BookAppointment(appointment=result)


class CancelAppointmentInput(InputObjectType):
    appointment_id = String(required=True)


class CancelAppointment(Mutation):
    class Arguments:
        input = CancelAppointmentInput(required=True)
    
    appointment = Field(AppointmentType)
    
    @staticmethod
    def mutate(root, info, input):
        appointment = Appointment.nodes.get_or_none(uid=input.appointment_id)
        if not appointment:
            raise Exception("Appointment not found")
        
        appointment.status = 'cancelled'
        appointment.save()
        
        # Build response with relationships
        client = appointment.client.single()
        service = appointment.service.single()
        provider = appointment.provider.single()
        
        result = AppointmentType(
            id=appointment.uid,
            scheduled_time=appointment.scheduled_time,
            status=appointment.status,
            notes=appointment.notes,
            created_at=appointment.created_at,
            client=ClientType(
                id=client.uid,
                name=client.name,
                email=client.email,
                phone=client.phone
            ) if client else None,
            service=ServiceType(
                id=service.uid,
                name=service.name,
                description=service.description,
                duration_minutes=service.duration_minutes,
                price=service.price
            ) if service else None,
            provider=ServiceProviderType(
                id=provider.uid,
                name=provider.name,
                email=provider.email,
                specialty=provider.specialty,
                location=provider.location
            ) if provider else None
        )
        
        return CancelAppointment(appointment=result)


class UpdateAppointmentStatusInput(InputObjectType):
    appointment_id = String(required=True)
    status = String(required=True)


class UpdateAppointmentStatus(Mutation):
    class Arguments:
        input = UpdateAppointmentStatusInput(required=True)
    
    appointment = Field(AppointmentType)
    
    @staticmethod
    def mutate(root, info, input):
        appointment = Appointment.nodes.get_or_none(uid=input.appointment_id)
        if not appointment:
            raise Exception("Appointment not found")
        
        valid_statuses = ['scheduled', 'completed', 'cancelled', 'no_show']
        if input.status not in valid_statuses:
            raise Exception(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        
        appointment.status = input.status
        appointment.save()
        
        # Build response with relationships
        client = appointment.client.single()
        service = appointment.service.single()
        provider = appointment.provider.single()
        
        result = AppointmentType(
            id=appointment.uid,
            scheduled_time=appointment.scheduled_time,
            status=appointment.status,
            notes=appointment.notes,
            created_at=appointment.created_at,
            client=ClientType(
                id=client.uid,
                name=client.name,
                email=client.email,
                phone=client.phone
            ) if client else None,
            service=ServiceType(
                id=service.uid,
                name=service.name,
                description=service.description,
                duration_minutes=service.duration_minutes,
                price=service.price
            ) if service else None,
            provider=ServiceProviderType(
                id=provider.uid,
                name=provider.name,
                email=provider.email,
                specialty=provider.specialty,
                location=provider.location
            ) if provider else None
        )
        
        return UpdateAppointmentStatus(appointment=result)
