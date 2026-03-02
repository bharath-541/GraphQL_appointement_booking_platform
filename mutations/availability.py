"""Availability mutations"""
from graphene import Mutation, Field, String, Int, InputObjectType
from graphql_types.availability import AvailabilityType
from models import ServiceProvider, Availability


class CreateAvailabilityInput(InputObjectType):
    provider_id = String(required=True)
    day_of_week = Int(required=True)
    start_time = String(required=True)
    end_time = String(required=True)


class CreateAvailability(Mutation):
    class Arguments:
        input = CreateAvailabilityInput(required=True)
    
    availability = Field(AvailabilityType)
    
    @staticmethod
    def mutate(root, info, input):
        provider = ServiceProvider.nodes.get_or_none(uid=input.provider_id)
        if not provider:
            raise Exception("Provider not found")
        
        # Validate day_of_week
        if not 0 <= input.day_of_week <= 6:
            raise Exception("day_of_week must be between 0 (Monday) and 6 (Sunday)")
        
        availability = Availability(
            day_of_week=input.day_of_week,
            start_time=input.start_time,
            end_time=input.end_time
        ).save()
        
        # Connect to provider
        provider.availability.connect(availability)
        
        result = AvailabilityType(
            id=availability.uid,
            day_of_week=availability.day_of_week,
            start_time=availability.start_time,
            end_time=availability.end_time
        )
        
        return CreateAvailability(availability=result)
