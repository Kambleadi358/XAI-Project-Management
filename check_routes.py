import requests
import time

def check_routes():
    base_url = "http://127.0.0.1:5000"
    routes = ["/", "/login", "/register"]
    
    for route in routes:
        try:
            r = requests.get(base_url + route)
            print(f"Route {route}: Status {r.status_code}")
            if r.status_code == 200:
                print(f"Content snippet: {r.text[:100]}...")
        except Exception as e:
            print(f"Error checking {route}: {e}")

if __name__ == "__main__":
    # Wait for server to start
    time.sleep(5)
    check_routes()
