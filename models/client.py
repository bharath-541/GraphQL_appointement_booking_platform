"""Client model"""
from neomodel import (
    StructuredNode, 
    StringProperty, 
    RelationshipTo,
    UniqueIdProperty
)


class Client(StructuredNode):
    """Client node"""
    uid = UniqueIdProperty()
    name = StringProperty(required=True)
    email = StringProperty(required=True, unique_index=True)
    phone = StringProperty()
    
    # Relationships
    appointments = RelationshipTo('models.appointment.Appointment', 'BOOKED')
