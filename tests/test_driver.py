#!/usr/bin/env python
"""
Test Neo4j connection using the neo4j driver directly
"""

import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
from urllib.parse import quote_plus

load_dotenv()

NEO4J_URI = os.getenv('NEO4J_URI')
NEO4J_USERNAME = os.getenv('NEO4J_USERNAME')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD')

print("=" * 60)
print("Testing Neo4j Connection with Driver")
print("=" * 60)
print(f"\nURI: {NEO4J_URI}")
print(f"Username: {NEO4J_USERNAME}")
print(f"Password: {'*' * len(NEO4J_PASSWORD)}")

try:
    # Create driver instance
    driver = GraphDatabase.driver(
        NEO4J_URI,
        auth=(NEO4J_USERNAME, NEO4J_PASSWORD)
    )
    
    print("\n✅ Driver created, verifying connectivity...")
    
    # Verify connectivity
    driver.verify_connectivity()
    
    print("✅ Connection verified!")
    
    # Run a test query
    with driver.session() as session:
        result = session.run("RETURN 'Hello from Neo4j!' as message")
        record = result.single()
        print(f"✅ {record['message']}")
        
        # Get node count
        result = session.run("MATCH (n) RETURN count(n) as node_count")
        record = result.single()
        print(f"✅ Current node count: {record['node_count']}")
    
    driver.close()
    
    print("\n" + "=" * 60)
    print("✨ Neo4j connection is working perfectly!")
    print("=" * 60)
    print("\nNow let's configure neomodel...")
    
except Exception as e:
    print(f"\n❌ Connection failed!")
    print(f"Error: {e}")
    print(f"Error type: {type(e).__name__}")
    
    import traceback
    print("\nFull traceback:")
    traceback.print_exc()
