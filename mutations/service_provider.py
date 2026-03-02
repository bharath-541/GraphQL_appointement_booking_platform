"""ServiceProvider mutations"""
from graphene import Mutation, Field, String, InputObjectType
from graphql_types.service_provider import ServiceProviderType
from models import ServiceProvider


class CreateServiceProviderInput(InputObjectType):
    name = String(required=True)
    email = String(required=True)
    specialty = String()
    location = String()


class CreateServiceProvider(Mutation):
    class Arguments:
        input = CreateServiceProviderInput(required=True)
    
    provider = Field(ServiceProviderType)
    
    @staticmethod
    def mutate(root, info, input):
        provider = ServiceProvider(
            name=input.name,
            email=input.email,
            specialty=input.specialty if hasattr(input, 'specialty') else None,
            location=input.location if hasattr(input, 'location') else None
        ).save()
        
        result = ServiceProviderType(
            id=provider.uid,
            name=provider.name,
            email=provider.email,
            specialty=provider.specialty,
            location=provider.location
        )
        
        return CreateServiceProvider(provider=result)
