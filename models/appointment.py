"""Appointment model"""
from neomodel import (
    StructuredNode, 
    StringProperty, 
    DateTimeProperty,
    RelationshipFrom,
    UniqueIdProperty
)


class Appointment(StructuredNode):
    """Appointment node"""
    uid = UniqueIdProperty()
    scheduled_time = DateTimeProperty(required=True)
    status = StringProperty(
        choices={
            'scheduled': 'Scheduled',
            'completed': 'Completed',
            'cancelled': 'Cancelled',
            'no_show': 'No Show'
        },
        default='scheduled'
    )
    notes = StringProperty()
    created_at = DateTimeProperty(default_now=True)
    
    # Relationships
    client = RelationshipFrom('models.client.Client', 'BOOKED')
    service = RelationshipFrom('models.service.Service', 'SCHEDULED_FOR')
    provider = RelationshipFrom('models.service_provider.ServiceProvider', 'HAS_APPOINTMENT')
