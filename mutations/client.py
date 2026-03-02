"""Client mutations"""
from graphene import Mutation, Field, String, InputObjectType
from graphql_types.client import ClientType
from models import Client


class CreateClientInput(InputObjectType):
    name = String(required=True)
    email = String(required=True)
    phone = String()


class CreateClient(Mutation):
    class Arguments:
        input = CreateClientInput(required=True)
    
    client = Field(ClientType)
    
    @staticmethod
    def mutate(root, info, input):
        client = Client(
            name=input.name,
            email=input.email,
            phone=input.phone if hasattr(input, 'phone') else None
        ).save()
        
        result = ClientType(
            id=client.uid,
            name=client.name,
            email=client.email,
            phone=client.phone
        )
        
        return CreateClient(client=result)
