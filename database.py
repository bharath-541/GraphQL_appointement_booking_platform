"""Database configuration and connection management for Neo4j"""
from neomodel import config as neomodel_config
from urllib.parse import quote_plus
from config import Config


def init_db():
    """Initialize Neo4j database connection with URL-encoded credentials"""
    if Config.NEO4J_USERNAME and Config.NEO4J_PASSWORD:
        # URL encode credentials to handle special characters
        encoded_username = quote_plus(Config.NEO4J_USERNAME)
        encoded_password = quote_plus(Config.NEO4J_PASSWORD)
        
        # Extract protocol and host from URI
        if "://" in Config.NEO4J_URI:
            protocol, host = Config.NEO4J_URI.split("://", 1)
            connection_url = f"{protocol}://{encoded_username}:{encoded_password}@{host}"
        else:
            connection_url = Config.NEO4J_URI
    else:
        connection_url = Config.NEO4J_URI
    
    neomodel_config.DATABASE_URL = connection_url
    return connection_url
