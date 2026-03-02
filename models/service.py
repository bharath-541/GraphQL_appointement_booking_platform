"""Service model"""
from neomodel import (
    StructuredNode, 
    StringProperty, 
    IntegerProperty,
    FloatProperty,
    RelationshipFrom,
    RelationshipTo,
    UniqueIdProperty
)


class Service(StructuredNode):
    """Service node"""
    uid = UniqueIdProperty()
    name = StringProperty(required=True)
    description = StringProperty()
    duration_minutes = IntegerProperty(required=True)
    price = FloatProperty(required=True)
    
    # Relationships
    provider = RelationshipFrom('models.service_provider.ServiceProvider', 'OFFERS')
    appointments = RelationshipTo('models.appointment.Appointment', 'SCHEDULED_FOR')
