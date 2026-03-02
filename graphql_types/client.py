"""Client GraphQL type"""
from graphene import ObjectType, String, List


class ClientType(ObjectType):
    id = String()
    name = String()
    email = String()
    phone = String()
    appointments = List(lambda: __import__('graphql_types.appointment', fromlist=['AppointmentType']).AppointmentType)
    
    def resolve_appointments(root, info):
        from models import Client
        from graphql_types.appointment import AppointmentType
        from graphql_types.service import ServiceType
        from graphql_types.service_provider import ServiceProviderType
        
        client = Client.nodes.get_or_none(uid=root.id)
        if not client:
            return []
        appointments = client.appointments.all()
        
        result = []
        for appointment in appointments:
            service = appointment.service.single()
            provider = appointment.provider.single()
            
            result.append(AppointmentType(
                id=appointment.uid,
                scheduled_time=appointment.scheduled_time,
                status=appointment.status,
                notes=appointment.notes,
                created_at=appointment.created_at,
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
            ))
        return result
