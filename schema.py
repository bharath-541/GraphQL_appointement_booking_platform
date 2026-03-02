"""GraphQL Schema - imports from modular structure"""
import graphene
from queries import Query, Mutations

# Schema
schema = graphene.Schema(query=Query, mutation=Mutations)
