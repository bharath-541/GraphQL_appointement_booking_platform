"""Appointment GraphQL type"""
from graphene import ObjectType, String, DateTime, Field


class AppointmentType(ObjectType):
    id = String()
    scheduled_time = DateTime()
    status = String()
    notes = String()
    created_at = DateTime()
    client = Field(lambda: __import__('graphql_types.client', fromlist=['ClientType']).ClientType)
    service = Field(lambda: __import__('graphql_types.service', fromlist=['ServiceType']).ServiceType)
    provider = Field(lambda: __import__('graphql_types.service_provider', fromlist=['ServiceProviderType']).ServiceProviderType)
