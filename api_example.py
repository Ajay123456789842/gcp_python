import requests

url ="https://jsonplaceholder.typicode.com/users"

def get_data_from_api(url):
    response = requests.get(url,timeout=10)
    if response.status_code == 200:
       data=response.json()
       for user in data:
           print("Name:",user['name'])
           print("Email:",user['email'])
        
    else:
        print("Failed to fetch data from the API.")

get_data_from_api(url)