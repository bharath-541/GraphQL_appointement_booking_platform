"""ServiceProvider model"""
from neomodel import (
    StructuredNode, 
    StringProperty, 
    RelationshipTo,
    UniqueIdProperty
)


class ServiceProvider(StructuredNode):
    """Service provider node"""
    uid = UniqueIdProperty()
    name = StringProperty(required=True)
    email = StringProperty(required=True, unique_index=True)
    specialty = StringProperty()
    location = StringProperty()
    
    # Relationships
    services = RelationshipTo('models.service.Service', 'OFFERS')
    appointments = RelationshipTo('models.appointment.Appointment', 'HAS_APPOINTMENT')
    availability = RelationshipTo('models.availability.Availability', 'HAS_AVAILABILITY')
