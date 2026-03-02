"""ServiceProvider GraphQL type"""
from graphene import ObjectType, String, List, Field


class ServiceProviderType(ObjectType):
    id = String()
    name = String()
    email = String()
    specialty = String()
    location = String()
    services = List(lambda: __import__('graphql_types.service', fromlist=['ServiceType']).ServiceType)
    appointments = List(
        lambda: __import__('graphql_types.appointment', fromlist=['AppointmentType']).AppointmentType, 
        scheduled_time=String()
    )
    availability = List(lambda: __import__('graphql_types.availability', fromlist=['AvailabilityType']).AvailabilityType)
    
    def resolve_services(root, info):
        from models import ServiceProvider
        from graphql_types.service import ServiceType
        
        provider = ServiceProvider.nodes.get_or_none(uid=root.id)
        if not provider:
            return []
        services = provider.services.all()
        return [ServiceType(
            id=s.uid,
            name=s.name,
            description=s.description,
            duration_minutes=s.duration_minutes,
            price=s.price
        ) for s in services]
    
    def resolve_appointments(root, info, scheduled_time=None):
        from models import ServiceProvider
        from graphql_types.appointment import AppointmentType
        from graphql_types.client import ClientType
        from graphql_types.service import ServiceType
        from datetime import datetime
        
        provider = ServiceProvider.nodes.get_or_none(uid=root.id)
        if not provider:
            return []
        appointments = provider.appointments.all()
        
        # Filter by date if provided
        if scheduled_time:
            target_date = datetime.strptime(scheduled_time, "%Y-%m-%d").date()
            appointments = [a for a in appointments if a.scheduled_time.date() == target_date]
        
        result = []
        for appointment in appointments:
            client = appointment.client.single()
            service = appointment.service.single()
            
            result.append(AppointmentType(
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
                ) if service else None
            ))
        return result
    
    def resolve_availability(root, info):
        from models import ServiceProvider
        from graphql_types.availability import AvailabilityType
        
        provider = ServiceProvider.nodes.get_or_none(uid=root.id)
        if not provider:
            return []
        avail_list = provider.availability.all()
        return [AvailabilityType(
            id=a.uid,
            day_of_week=a.day_of_week,
            start_time=a.start_time,
            end_time=a.end_time
        ) for a in avail_list]
