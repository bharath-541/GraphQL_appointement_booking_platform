"""Availability model"""
from neomodel import (
    StructuredNode, 
    StringProperty, 
    IntegerProperty,
    RelationshipFrom,
    UniqueIdProperty
)


class Availability(StructuredNode):
    """Provider availability by day and time"""
    uid = UniqueIdProperty()
    day_of_week = IntegerProperty(
        required=True,
        choices={
            0: 'Monday',
            1: 'Tuesday',
            2: 'Wednesday',
            3: 'Thursday',
            4: 'Friday',
            5: 'Saturday',
            6: 'Sunday'
        }
    )
    start_time = StringProperty(required=True)  # Format: "HH:MM"
    end_time = StringProperty(required=True)    # Format: "HH:MM"
    
    # Relationships
    provider = RelationshipFrom('models.service_provider.ServiceProvider', 'HAS_AVAILABILITY')
