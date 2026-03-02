"""Service GraphQL type"""
from graphene import ObjectType, String, Int, Float, Field


class ServiceType(ObjectType):
    id = String()
    name = String()
    description = String()
    duration_minutes = Int()
    price = Float()
    provider = Field(lambda: __import__('graphql_types.service_provider', fromlist=['ServiceProviderType']).ServiceProviderType)
