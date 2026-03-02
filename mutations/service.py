"""Service mutations"""
from graphene import Mutation, Field, String, Int, Float, InputObjectType
from graphql_types.service import ServiceType
from models import ServiceProvider, Service


class CreateServiceInput(InputObjectType):
    name = String(required=True)
    description = String()
    duration_minutes = Int(required=True)
    price = Float(required=True)
    provider_id = String(required=True)


class CreateService(Mutation):
    class Arguments:
        input = CreateServiceInput(required=True)
    
    service = Field(ServiceType)
    
    @staticmethod
    def mutate(root, info, input):
        provider = ServiceProvider.nodes.get_or_none(uid=input.provider_id)
        if not provider:
            raise Exception("Provider not found")
        
        service = Service(
            name=input.name,
            description=input.description if hasattr(input, 'description') else None,
            duration_minutes=input.duration_minutes,
            price=input.price
        ).save()
        
        # Connect to provider
        provider.services.connect(service)
        
        result = ServiceType(
            id=service.uid,
            name=service.name,
            description=service.description,
            duration_minutes=service.duration_minutes,
            price=service.price
        )
        
        return CreateService(service=result)
