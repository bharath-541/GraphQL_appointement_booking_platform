"""Availability GraphQL types"""
from graphene import ObjectType, String, Int, DateTime, Field


class AvailabilityType(ObjectType):
    id = String()
    day_of_week = Int()
    start_time = String()
    end_time = String()
    provider = Field(lambda: __import__('graphql_types.service_provider', fromlist=['ServiceProviderType']).ServiceProviderType)


class AvailableSlotType(ObjectType):
    time = DateTime()
    service = Field(lambda: __import__('graphql_types.service', fromlist=['ServiceType']).ServiceType)
