"""Mutations package"""
from .appointment import (
    BookAppointmentInput,
    BookAppointment,
    CancelAppointmentInput,
    CancelAppointment,
    UpdateAppointmentStatusInput,
    UpdateAppointmentStatus
)
from .service_provider import (
    CreateServiceProviderInput,
    CreateServiceProvider
)
from .service import (
    CreateServiceInput,
    CreateService
)
from .client import (
    CreateClientInput,
    CreateClient
)
from .availability import (
    CreateAvailabilityInput,
    CreateAvailability
)

__all__ = [
    'BookAppointmentInput',
    'BookAppointment',
    'CancelAppointmentInput',
    'CancelAppointment',
    'UpdateAppointmentStatusInput',
    'UpdateAppointmentStatus',
    'CreateServiceProviderInput',
    'CreateServiceProvider',
    'CreateServiceInput',
    'CreateService',
    'CreateClientInput',
    'CreateClient',
    'CreateAvailabilityInput',
    'CreateAvailability'
]
