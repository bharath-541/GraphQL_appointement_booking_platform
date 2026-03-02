#!/usr/bin/env python
"""
Quick test to verify Neo4j connection
"""

import os
from urllib.parse import quote_plus
from dotenv import load_dotenv
from neomodel import config as neomodel_config, db

# Load environment variables
load_dotenv()

NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USERNAME = os.getenv('NEO4J_USERNAME', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', 'password')

print("=" * 60)
print("Testing Neo4j Connection")
print("=" * 60)
print(f"\nURI: {NEO4J_URI}")
print(f"Username: {NEO4J_USERNAME}")
print(f"Password: {'*' * len(NEO4J_PASSWORD)}")

try:
    # Build connection URL with credentials (URL-encoded)
    if NEO4J_USERNAME and NEO4J_PASSWORD:
        # URL encode username and password to handle special characters
        encoded_username = quote_plus(NEO4J_USERNAME)
        encoded_password = quote_plus(NEO4J_PASSWORD)
        
        # Extract protocol and host from URI
        if "://" in NEO4J_URI:
            protocol, host = NEO4J_URI.split("://", 1)
            connection_url = f"{protocol}://{encoded_username}:{encoded_password}@{host}"
        else:
            connection_url = NEO4J_URI
    else:
        connection_url = NEO4J_URI
    
    # Configure neomodel using modern API
    neomodel_config.DATABASE_URL = connection_url
    
    print("\n✅ Connecting to database...")
    
    # Test query
    result, meta = db.cypher_query("RETURN 'Connection successful!' as message")
    message = result[0][0]
    
    print(f"✅ {message}")
    
    # Get database info
    result, meta = db.cypher_query("MATCH (n) RETURN count(n) as node_count")
    node_count = result[0][0]
    
    print(f"✅ Current node count: {node_count}")
    
    print("\n" + "=" * 60)
    print("✨ Neo4j connection is working!")
    print("=" * 60)
    print("\nYou can now run:")
    print("  python seed_data.py    # To populate database")
    print("  python app.py          # To start the GraphQL server")
    print()
    
except Exception as e:
    print(f"\n❌ Connection failed!")
    print(f"Error: {e}")
    print("\nTroubleshooting:")
    print("1. Check if .env file has correct credentials")
    print("2. Verify Neo4j database is running")
    print("3. Check network connectivity to Neo4j instance")
    print()
