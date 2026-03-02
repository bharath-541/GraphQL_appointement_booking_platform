from flask import Flask, request, jsonify
from schema import schema
from config import Config
from database import init_db
from graphql import graphql_sync

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Configure Neo4j connection
init_db()


@app.route('/graphql', methods=['GET', 'POST'])
def graphql_server():
    """GraphQL endpoint with GraphiQL support"""
    
    # Handle GraphiQL interface (GET request)
    if request.method == 'GET':
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>GraphiQL - Appointment Scheduling API</title>
            <style>
                body { height: 100vh; margin: 0; overflow: hidden; }
                #graphiql { height: 100vh; }
            </style>
            <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/graphiql@3.0.10/graphiql.min.css" />
            <script crossorigin src="https://cdn.jsdelivr.net/npm/react@18.2.0/umd/react.production.min.js"></script>
            <script crossorigin src="https://cdn.jsdelivr.net/npm/react-dom@18.2.0/umd/react-dom.production.min.js"></script>
            <script crossorigin src="https://cdn.jsdelivr.net/npm/graphiql@3.0.10/graphiql.min.js"></script>
        </head>
        <body>
            <div id="graphiql"></div>
            <script>
                const root = ReactDOM.createRoot(document.getElementById('graphiql'));
                const fetcher = GraphiQL.createFetcher({
                    url: window.location.origin + '/graphql',
                });
                root.render(
                    React.createElement(GraphiQL, { 
                        fetcher: fetcher,
                        defaultQuery: `# Welcome to GraphiQL - Appointment Scheduling API
# 
# Try these queries:

# Get all providers
{
  providers {
    id
    name
    email
    specialty
  }
}

# Get provider with services
# {
#   provider(id: "PROVIDER_ID") {
#     name
#     specialty
#     services {
#       name
#       price
#       durationMinutes
#     }
#   }
# }

# Create a new client (mutation)
# mutation {
#   createClient(name: "John Doe", email: "john@test.com", phone: "555-1234") {
#     client {
#       id
#       name
#       email
#     }
#   }
# }
`
                    })
                );
            </script>
        </body>
        </html>
        '''
    
    # Handle GraphQL queries (POST request)
    data = request.get_json()
    query = data.get('query')
    variables = data.get('variables')
    operation_name = data.get('operationName')
    
    try:
        result = graphql_sync(
            schema.graphql_schema,  # Use graphql_schema property from Graphene
            query,
            variable_values=variables,
            operation_name=operation_name
        )
        
        response = {}
        if result.data:
            response['data'] = result.data
        if result.errors:
            response['errors'] = [{'message': str(error)} for error in result.errors]
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'errors': [{'message': str(e)}]
        }), 400


# Remove the old flask-graphql view registration
# app.add_url_rule(...)  # This is removed


@app.route('/')
def index():
    """Welcome page"""
    return """
    <h1>Appointment Scheduling GraphQL API</h1>
    <p>GraphQL endpoint is available at <a href="/graphql">/graphql</a></p>
    <p>GraphiQL interface (interactive GraphQL IDE) is available at <a href="/graphql">/graphql</a></p>
    
    <h2>Quick Start Examples:</h2>
    
    <h3>Queries:</h3>
    <pre>
# Get all providers
query {
  providers {
    id
    name
    email
    specialty
  }
}

# Get provider with services and appointments
query {
  provider(id: "YOUR_PROVIDER_ID") {
    name
    services {
      name
      price
      durationMinutes
    }
    appointments {
      scheduledTime
      status
      client {
        name
      }
    }
  }
}

# Get available slots
query {
  availableSlots(providerId: "YOUR_PROVIDER_ID", date: "2024-02-01") {
    time
    service {
      name
      price
    }
  }
}
    </pre>
    
    <h3>Mutations:</h3>
    <pre>
# Create a service provider
mutation {
  createServiceProvider(input: {
    name: "Dr. Smith"
    email: "smith@example.com"
    specialty: "Dentistry"
    location: "New York"
  }) {
    provider {
      id
      name
    }
  }
}

# Book an appointment
mutation {
  bookAppointment(input: {
    clientId: "YOUR_CLIENT_ID"
    serviceId: "YOUR_SERVICE_ID"
    providerId: "YOUR_PROVIDER_ID"
    scheduledTime: "2024-02-01T10:00:00"
  }) {
    appointment {
      id
      status
      scheduledTime
    }
  }
}
    </pre>
    """


@app.route('/health')
def health():
    """Health check endpoint"""
    from neomodel import db
    try:
        # Test database connection
        db.cypher_query("MATCH (n) RETURN count(n) LIMIT 1")
        return {'status': 'healthy', 'database': 'connected'}, 200
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)}, 500


if __name__ == '__main__':
    print(f"""
    ╔══════════════════════════════════════════════════════════════╗
    ║   Appointment Scheduling GraphQL API                         ║
    ╚══════════════════════════════════════════════════════════════╝
    
    Server running on: http://{Config.HOST}:{Config.PORT}
    GraphQL endpoint: http://{Config.HOST}:{Config.PORT}/graphql
    GraphiQL IDE: http://{Config.HOST}:{Config.PORT}/graphql
    Health check: http://{Config.HOST}:{Config.PORT}/health
    
    Press Ctrl+C to stop the server
    """)
    
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
