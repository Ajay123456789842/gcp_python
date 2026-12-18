import os

os.makedirs('logs',exist_ok=True)

with open('logs/app_log.txt','w') as f:
    f.write('Application created successfully')

print('Log file created successfully')   

filename=input('Enter the filename to check if it exists: ')
if os.path.exists(filename):
    print(f'The file {filename} exists.')
else:
    print(f'The file {filename} does not exist.')   

with open('logs/app_log.txt','r')   as f:
    content=f.read() 
print(content)


for root, dirs, files in os.walk(".github"):
    for file in files:
        print(os.path.join(root, file))


        cloudbuild-cloudru