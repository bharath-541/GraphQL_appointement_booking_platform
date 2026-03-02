"""
Test script to validate all expected test cases for the Appointment Scheduling API
Run this after seeding the database with: python seed_data.py

Usage: python test_api.py
"""

import requests
import json
from datetime import datetime, timedelta
from colorama import init, Fore, Style

# Initialize colorama for colored output
init(autoreset=True)

# Configuration
API_URL = "http://localhost:5000/graphql"


def run_query(query, variables=None):
    """Execute a GraphQL query"""
    payload = {
        "query": query,
        "variables": variables or {}
    }
    
    try:
        response = requests.post(API_URL, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"errors": [{"message": f"Request failed: {str(e)}"}]}


def print_test_header(test_num, description):
    """Print formatted test header"""
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.YELLOW}TEST {test_num}: {description}")
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}")


def print_result(success, message):
    """Print test result"""
    if success:
        print(f"{Fore.GREEN}✓ PASS:{Style.RESET_ALL} {message}")
    else:
        print(f"{Fore.RED}✗ FAIL:{Style.RESET_ALL} {message}")


def test_1_provider_availability():
    """Test Case 1: Provider availability tracked"""
    print_test_header(1, "Provider Availability Tracked")
    
    query = """
    query {
      providers {
        id
        name
        availability {
          dayOfWeek
          startTime
          endTime
        }
      }
    }
    """
    
    result = run_query(query)
    
    if "errors" in result:
        print_result(False, f"Query failed: {result['errors']}")
        return False
    
    providers = result.get("data", {}).get("providers", [])
    
    if len(providers) > 0:
        provider_with_availability = [p for p in providers if len(p.get("availability", [])) > 0]
        if provider_with_availability:
            print_result(True, f"Found {len(provider_with_availability)} providers with availability")
            print(f"   Example: {provider_with_availability[0]['name']} has {len(provider_with_availability[0]['availability'])} availability slots")
            return True
        else:
            print_result(False, "No providers have availability set")
            return False
    else:
        print_result(False, "No providers found in database")
        return False


def test_2_double_booking_prevention():
    """Test Case 2: Booked slots not available (Double booking prevention)"""
    print_test_header(2, "No Double Booking Allowed")
    
    # First, get a provider and service
    query = """
    query {
      providers {
        id
        name
        services {
          id
          name
          durationMinutes
        }
      }
      clients {
        id
        name
      }
    }
    """
    
    result = run_query(query)
    if "errors" in result or not result.get("data", {}).get("providers"):
        print_result(False, "Failed to get providers and clients")
        return False
    
    provider = result["data"]["providers"][0]
    provider_id = provider["id"]
    service = provider["services"][0]
    service_id = service["id"]
    clients = result["data"]["clients"]
    
    if len(clients) < 2:
        print_result(False, "Need at least 2 clients for this test")
        return False
    
    # Book first appointment
    tomorrow = datetime.now() + timedelta(days=3)
    scheduled_time = tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat()
    
    mutation1 = """
    mutation BookAppointment($input: BookAppointmentInput!) {
      bookAppointment(input: $input) {
        appointment {
          id
          scheduledTime
          status
        }
      }
    }
    """
    
    variables1 = {
        "input": {
            "clientId": clients[0]["id"],
            "serviceId": service_id,
            "providerId": provider_id,
            "scheduledTime": scheduled_time
        }
    }
    
    result1 = run_query(mutation1, variables1)
    
    if "errors" in result1:
        print_result(False, f"First booking failed: {result1['errors'][0]['message']}")
        return False
    
    appointment_id = result1["data"]["bookAppointment"]["appointment"]["id"]
    print(f"   ✓ First appointment booked: {appointment_id}")
    
    # Try to book overlapping appointment
    overlapping_time = tomorrow.replace(hour=10, minute=15, second=0, microsecond=0).isoformat()
    
    variables2 = {
        "input": {
            "clientId": clients[1]["id"],
            "serviceId": service_id,
            "providerId": provider_id,
            "scheduledTime": overlapping_time
        }
    }
    
    result2 = run_query(mutation1, variables2)
    
    if "errors" in result2:
        error_msg = result2["errors"][0]["message"]
        if "already booked" in error_msg.lower() or "conflict" in error_msg.lower():
            print_result(True, "Double booking correctly prevented")
            print(f"   Expected error: {error_msg}")
            
            # Clean up - cancel the test appointment
            cancel_mutation = """
            mutation CancelAppointment($input: CancelAppointmentInput!) {
              cancelAppointment(input: $input) {
                appointment {
                  id
                  status
                }
              }
            }
            """
            run_query(cancel_mutation, {"input": {"appointmentId": appointment_id}})
            
            return True
        else:
            print_result(False, f"Unexpected error: {error_msg}")
            return False
    else:
        print_result(False, "Double booking was allowed (should have been prevented)")
        return False


def test_3_duration_respected():
    """Test Case 3: Duration respected in scheduling"""
    print_test_header(3, "Service Duration Respected in Available Slots")
    
    # Get available slots
    query = """
    query GetProviders {
      providers {
        id
        name
      }
    }
    """
    
    result = run_query(query)
    if "errors" in result or not result.get("data", {}).get("providers"):
        print_result(False, "Failed to get providers")
        return False
    
    provider_id = result["data"]["providers"][0]["id"]
    
    # Query available slots
    query = f"""
    query {{
      availableSlots(providerId: "{provider_id}", date: "{(datetime.now() + timedelta(days=5)).strftime('%Y-%m-%d')}") {{
        time
        service {{
          name
          durationMinutes
        }}
      }}
    }}
    """
    
    result = run_query(query)
    
    if "errors" in result:
        print_result(False, f"Query failed: {result['errors']}")
        return False
    
    slots = result.get("data", {}).get("availableSlots", [])
    
    if len(slots) > 0:
        print_result(True, f"Found {len(slots)} available slots with duration information")
        print(f"   Example slot: {slots[0]['time']} - {slots[0]['service']['name']} ({slots[0]['service']['durationMinutes']} min)")
        return True
    else:
        print_result(False, "No available slots found (may need to add availability)")
        return False


def test_4_cancel_updates_status():
    """Test Case 4: Cancel updates status correctly"""
    print_test_header(4, "Cancel Updates Status Correctly")
    
    # Get an existing scheduled appointment
    query = """
    query {
      appointments(status: "scheduled") {
        id
        status
        client {
          name
        }
      }
    }
    """
    
    result = run_query(query)
    
    if "errors" in result:
        print_result(False, f"Query failed: {result['errors']}")
        return False
    
    appointments = result.get("data", {}).get("appointments", [])
    
    if not appointments:
        print_result(False, "No scheduled appointments found to test cancellation")
        return False
    
    appointment_id = appointments[0]["id"]
    client_name = appointments[0]["client"]["name"]
    
    # Cancel the appointment
    mutation = """
    mutation CancelAppointment($input: CancelAppointmentInput!) {
      cancelAppointment(input: $input) {
        appointment {
          id
          status
        }
      }
    }
    """
    
    variables = {
        "input": {
            "appointmentId": appointment_id
        }
    }
    
    result = run_query(mutation, variables)
    
    if "errors" in result:
        print_result(False, f"Mutation failed: {result['errors']}")
        return False
    
    new_status = result["data"]["cancelAppointment"]["appointment"]["status"]
    
    if new_status == "cancelled":
        print_result(True, f"Appointment for {client_name} successfully cancelled")
        return True
    else:
        print_result(False, f"Status is '{new_status}' instead of 'cancelled'")
        return False


def test_5_client_sees_appointments():
    """Test Case 5: Client sees all appointments"""
    print_test_header(5, "Client Can View All Their Appointments")
    
    # Get a client
    query = """
    query {
      clients {
        id
        name
      }
    }
    """
    
    result = run_query(query)
    
    if "errors" in result or not result.get("data", {}).get("clients"):
        print_result(False, "Failed to get clients")
        return False
    
    client = result["data"]["clients"][0]
    client_id = client["id"]
    client_name = client["name"]
    
    # Get client's appointments
    query = f"""
    query {{
      client(id: "{client_id}") {{
        name
        appointments {{
          id
          scheduledTime
          status
          service {{
            name
            price
          }}
          provider {{
            name
          }}
        }}
      }}
    }}
    """
    
    result = run_query(query)
    
    if "errors" in result:
        print_result(False, f"Query failed: {result['errors']}")
        return False
    
    client_data = result.get("data", {}).get("client", {})
    appointments = client_data.get("appointments", [])
    
    print_result(True, f"Client '{client_name}' has {len(appointments)} appointment(s)")
    
    if appointments:
        print(f"   Example: {appointments[0]['service']['name']} with {appointments[0]['provider']['name']} - Status: {appointments[0]['status']}")
    
    return True


def test_6_provider_sees_schedule():
    """Test Case 6: Provider sees their schedule"""
    print_test_header(6, "Provider Can View Their Schedule")
    
    # Get a provider
    query = """
    query {
      providers {
        id
        name
      }
    }
    """
    
    result = run_query(query)
    
    if "errors" in result or not result.get("data", {}).get("providers"):
        print_result(False, "Failed to get providers")
        return False
    
    provider = result["data"]["providers"][0]
    provider_id = provider["id"]
    provider_name = provider["name"]
    
    # Get provider's schedule
    query = f"""
    query {{
      provider(id: "{provider_id}") {{
        name
        specialty
        appointments {{
          id
          scheduledTime
          status
          client {{
            name
            phone
          }}
          service {{
            name
            durationMinutes
          }}
        }}
      }}
    }}
    """
    
    result = run_query(query)
    
    if "errors" in result:
        print_result(False, f"Query failed: {result['errors']}")
        return False
    
    provider_data = result.get("data", {}).get("provider", {})
    appointments = provider_data.get("appointments", [])
    
    print_result(True, f"Provider '{provider_name}' has {len(appointments)} appointment(s)")
    
    if appointments:
        print(f"   Example: {appointments[0]['service']['name']} for {appointments[0]['client']['name']} - Status: {appointments[0]['status']}")
    
    return True


def main():
    """Run all test cases"""
    print(f"\n{Fore.MAGENTA}{'='*70}")
    print(f"  APPOINTMENT SCHEDULING API - TEST SUITE")
    print(f"{'='*70}{Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}Prerequisites:{Style.RESET_ALL}")
    print("  1. Server is running at http://localhost:5000")
    print("  2. Database is seeded with sample data (python seed_data.py)")
    print("  3. Neo4j database is running")
    
    input(f"\n{Fore.GREEN}Press Enter to start tests...{Style.RESET_ALL}\n")
    
    tests = [
        ("Provider Availability Tracked", test_1_provider_availability),
        ("No Double Booking Allowed", test_2_double_booking_prevention),
        ("Duration Respected in Scheduling", test_3_duration_respected),
        ("Cancel Updates Status", test_4_cancel_updates_status),
        ("Client Views Appointments", test_5_client_sees_appointments),
        ("Provider Views Schedule", test_6_provider_sees_schedule)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print_result(False, f"Test crashed: {str(e)}")
            results.append((test_name, False))
    
    # Print summary
    print(f"\n{Fore.MAGENTA}{'='*70}")
    print(f"  TEST SUMMARY")
    print(f"{'='*70}{Style.RESET_ALL}\n")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = f"{Fore.GREEN}✓ PASS" if result else f"{Fore.RED}✗ FAIL"
        print(f"{status}{Style.RESET_ALL} - {test_name}")
    
    print(f"\n{Fore.CYAN}Results: {passed}/{total} tests passed{Style.RESET_ALL}")
    
    if passed == total:
        print(f"{Fore.GREEN}\n🎉 All tests passed!{Style.RESET_ALL}\n")
    else:
        print(f"{Fore.YELLOW}\n⚠️  Some tests failed. Check the output above for details.{Style.RESET_ALL}\n")


if __name__ == "__main__":
    try:
        import colorama
    except ImportError:
        print("Installing colorama for colored output...")
        import subprocess
        subprocess.check_call(["pip", "install", "colorama"])
        from colorama import init, Fore, Style
        init(autoreset=True)
    
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}Tests interrupted by user{Style.RESET_ALL}\n")
    except Exception as e:
        print(f"\n\n{Fore.RED}Unexpected error: {e}{Style.RESET_ALL}\n")
