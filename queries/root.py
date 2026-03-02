"""Root Query and Mutation classes"""
from graphene import ObjectType, List, Field, String
from graphql_types import (
    ServiceProviderType,
    ServiceType,
    ClientType,
    AppointmentType,
    AvailableSlotType
)
from mutations import (
    BookAppointment,
    CancelAppointment,
    UpdateAppointmentStatus,
    CreateServiceProvider,
    CreateService,
    CreateClient,
    CreateAvailability
)
from models import ServiceProvider, Service, Client, Appointment
from datetime import datetime, timedelta
from neomodel import db


class Query(ObjectType):
    """Root Query"""
    # Provider queries
    provider = Field(ServiceProviderType, id=String(required=True))
    providers = List(ServiceProviderType)
    
    # Service queries
    service = Field(ServiceType, id=String(required=True))
    services = List(ServiceType, provider_id=String())
    
    # Client queries
    client = Field(ClientType, id=String(required=True))
    clients = List(ClientType)
    
    # Appointment queries
    appointment = Field(AppointmentType, id=String(required=True))
    appointments = List(AppointmentType, provider_id=String(), client_id=String(), status=String())
    
    # Availability queries
    available_slots = List(
        AvailableSlotType,
        provider_id=String(required=True),
        date=String(required=True)
    )
    
    @staticmethod
    def resolve_provider(root, info, id):
        provider = ServiceProvider.nodes.get_or_none(uid=id)
        if not provider:
            return None
        
        return ServiceProviderType(
            id=provider.uid,
            name=provider.name,
            email=provider.email,
            specialty=provider.specialty,
            location=provider.location
        )
    
    @staticmethod
    def resolve_providers(root, info):
        providers = ServiceProvider.nodes.all()
        return [ServiceProviderType(
            id=p.uid,
            name=p.name,
            email=p.email,
            specialty=p.specialty,
            location=p.location
        ) for p in providers]
    
    @staticmethod
    def resolve_service(root, info, id):
        service = Service.nodes.get_or_none(uid=id)
        if not service:
            return None
        
        return ServiceType(
            id=service.uid,
            name=service.name,
            description=service.description,
            duration_minutes=service.duration_minutes,
            price=service.price
        )
    
    @staticmethod
    def resolve_services(root, info, provider_id=None):
        if provider_id:
            provider = ServiceProvider.nodes.get_or_none(uid=provider_id)
            if not provider:
                return []
            services = provider.services.all()
        else:
            services = Service.nodes.all()
        
        return [ServiceType(
            id=s.uid,
            name=s.name,
            description=s.description,
            duration_minutes=s.duration_minutes,
            price=s.price
        ) for s in services]
    
    @staticmethod
    def resolve_client(root, info, id):
        client = Client.nodes.get_or_none(uid=id)
        if not client:
            return None
        
        return ClientType(
            id=client.uid,
            name=client.name,
            email=client.email,
            phone=client.phone
        )
    
    @staticmethod
    def resolve_clients(root, info):
        clients = Client.nodes.all()
        return [ClientType(
            id=c.uid,
            name=c.name,
            email=c.email,
            phone=c.phone
        ) for c in clients]
    
    @staticmethod
    def resolve_appointment(root, info, id):
        from graphql_types.service_provider import ServiceProviderType
        
        appointment = Appointment.nodes.get_or_none(uid=id)
        if not appointment:
            return None
        
        result = AppointmentType(
            id=appointment.uid,
            scheduled_time=appointment.scheduled_time,
            status=appointment.status,
            notes=appointment.notes,
            created_at=appointment.created_at
        )
        
        # Resolve relationships
        client = appointment.client.single()
        if client:
            result.client = ClientType(
                id=client.uid,
                name=client.name,
                email=client.email,
                phone=client.phone
            )
        
        service = appointment.service.single()
        if service:
            result.service = ServiceType(
                id=service.uid,
                name=service.name,
                description=service.description,
                duration_minutes=service.duration_minutes,
                price=service.price
            )
        
        provider = appointment.provider.single()
        if provider:
            result.provider = ServiceProviderType(
                id=provider.uid,
                name=provider.name,
                email=provider.email,
                specialty=provider.specialty,
                location=provider.location
            )
        
        return result
    
    @staticmethod
    def resolve_appointments(root, info, provider_id=None, client_id=None, status=None):
        from graphql_types.service_provider import ServiceProviderType
        
        query_parts = ["MATCH (a:Appointment)"]
        where_clauses = []
        params = {}
        
        if provider_id:
            query_parts.append("MATCH (p:ServiceProvider {uid: $provider_id})-[:HAS_APPOINTMENT]->(a)")
            params['provider_id'] = provider_id
        
        if client_id:
            query_parts.append("MATCH (c:Client {uid: $client_id})-[:BOOKED]->(a)")
            params['client_id'] = client_id
        
        if status:
            where_clauses.append("a.status = $status")
            params['status'] = status
        
        query = " ".join(query_parts)
        if where_clauses:
            query += " WHERE " + " AND ".join(where_clauses)
        query += " RETURN a"
        
        results, meta = db.cypher_query(query, params)
        
        appointments = []
        for record in results:
            appointment = Appointment.inflate(record[0])
            
            result = AppointmentType(
                id=appointment.uid,
                scheduled_time=appointment.scheduled_time,
                status=appointment.status,
                notes=appointment.notes,
                created_at=appointment.created_at
            )
            
            # Resolve relationships
            client = appointment.client.single()
            if client:
                result.client = ClientType(
                    id=client.uid,
                    name=client.name,
                    email=client.email,
                    phone=client.phone
                )
            
            service = appointment.service.single()
            if service:
                result.service = ServiceType(
                    id=service.uid,
                    name=service.name,
                    description=service.description,
                    duration_minutes=service.duration_minutes,
                    price=service.price
                )
            
            provider = appointment.provider.single()
            if provider:
                result.provider = ServiceProviderType(
                    id=provider.uid,
                    name=provider.name,
                    email=provider.email,
                    specialty=provider.specialty,
                    location=provider.location
                )
            
            appointments.append(result)
        
        return appointments
    
    @staticmethod
    def resolve_available_slots(root, info, provider_id, date):
        from mutations.appointment import check_appointment_conflict
        
        provider = ServiceProvider.nodes.get_or_none(uid=provider_id)
        if not provider:
            return []
        
        # Parse the date
        target_date = datetime.strptime(date, "%Y-%m-%d").date()
        day_of_week = target_date.weekday()
        
        # Get provider's availability for this day
        availabilities = [a for a in provider.availability.all() if a.day_of_week == day_of_week]
        
        if not availabilities:
            return []
        
        # Get provider's services
        services = provider.services.all()
        if not services:
            return []
        
        available_slots = []
        
        for availability in availabilities:
            # Parse time strings
            start_hour, start_min = map(int, availability.start_time.split(':'))
            end_hour, end_min = map(int, availability.end_time.split(':'))
            
            start_datetime = datetime.combine(target_date, datetime.min.time()).replace(
                hour=start_hour, minute=start_min
            )
            end_datetime = datetime.combine(target_date, datetime.min.time()).replace(
                hour=end_hour, minute=end_min
            )
            
            # Generate 30-minute slots (can be adjusted based on service duration)
            current_time = start_datetime
            slot_duration = 30  # minutes
            
            while current_time < end_datetime:
                # Check if this slot is available (no conflicts with existing appointments)
                is_available = True
                
                for service in services:
                    if check_appointment_conflict(provider_id, current_time, service.duration_minutes):
                        is_available = False
                        break
                
                if is_available:
                    # Add slot for each service
                    for service in services:
                        slot = AvailableSlotType(
                            time=current_time,
                            service=ServiceType(
                                id=service.uid,
                                name=service.name,
                                description=service.description,
                                duration_minutes=service.duration_minutes,
                                price=service.price
                            )
                        )
                        available_slots.append(slot)
                
                current_time += timedelta(minutes=slot_duration)
        
        return available_slots


class Mutations(ObjectType):
    """Root Mutations"""
    book_appointment = BookAppointment.Field()
    cancel_appointment = CancelAppointment.Field()
    update_appointment_status = UpdateAppointmentStatus.Field()
    create_service_provider = CreateServiceProvider.Field()
    create_service = CreateService.Field()
    create_client = CreateClient.Field()
    create_availability = CreateAvailability.Field()
