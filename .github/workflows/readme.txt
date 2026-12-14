Command	What it does
gcloud auth login	Logs your personal Google account into local gcloud
gcloud config set project ...	Selects your GCP project
gcloud iam service-accounts create ...	Creates the robot's identity
gcloud iam workload-identity-pools create ...	Creates the external identity pool
gcloud iam workload-identity-pools providers create-oidc ...	Configures GitHub as a trusted identity provider
gcloud iam service-accounts add-iam-policy-binding ...	Allows the approved GitHub identity to impersonate the Service Account
gcloud projects add-iam-policy-binding ... or repository IAM binding	Grants resource permissions to an identity





You write Python Flask code → Push it to GitHub → GitHub Actions builds a Docker image → Pushes that image into Google Artifact Registry.

Our YAML file is simply a set of instructions telling GitHub Actions what to do and in what order.

1. What is a YAML file?
YAML is a human-readable format used to write configuration and instructions.

For example:

name: My First Workflow

This gives our workflow a name.

Think of YAML as a recipe:

First, collect ingredients.

Next, prepare them.

Finally, serve the food.

Similarly, GitHub Actions follows the steps in our YAML file.

2. Our complete YAML file
Let's break it into small pieces.

3. Understand each section
Here is the YAML we are using:


name: Build and Push Docker Image to Artifact Registry

on:
  push:
    branches:
      - main

permissions:
  contents: read
  id-token: write

env:
  PROJECT_ID: ${{ vars.GCP_PROJECT_ID }}
  REGION: asia-south1
  REPOSITORY: flask-docker-repo
  IMAGE_NAME: flask-api

jobs:
  build-and-push:
    name: Build and Push
    runs-on: ubuntu-latest

    steps:
      - name: Checkout source code
        uses: actions/checkout@v4

      - name: Authenticate to Google Cloud
        uses: google-github-actions/auth@v2
        with:
          workload_identity_provider: ${{ secrets.WIF_PROVIDER }}
          service_account: ${{ secrets.WIF_SERVICE_ACCOUNT }}

      - name: Setup Google Cloud CLI
        uses: google-github-actions/setup-gcloud@v2

      - name: Configure Docker
        run: |
          gcloud auth configure-docker \
            ${{ env.REGION }}-docker.pkg.dev --quiet

      - name: Build Docker image
        run: |
          docker build -t $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:$GITHUB_SHA .

      - name: Tag Docker image
        run: |
          docker tag \
            $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:$GITHUB_SHA \
            $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:latest

      - name: Push Docker image
        run: |
          docker push \
            $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:$GITHUB_SHA

          docker push \
            $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:latest

A. Workflow name
name: Build and Push Docker Image to Artifact Registry

This is simply the name of our pipeline.

When you open GitHub → Actions, this name appears in the workflow list.

Imagine a school timetable. This is the name of the activity.

B. When should the workflow run?
on:
  push:
    branches:
      - main

Let's understand it:

on: When should something happen?

push: When code is pushed to GitHub.

branches: Which branch should trigger it?

main: Only when code is pushed to the main branch.

Example:

Developer action

Workflow runs?

Push to main

Yes

Push to development

No

Push to feature/login

No

Imagine a doorbell. The workflow is the bell, and pushing code to main is pressing it.

C. Permissions
permissions:
  contents: read
  id-token: write

This is very important.

We are giving GitHub Actions two permissions.

Permission

Meaning

contents: read

Allows GitHub Actions to read your repository code.

id-token: write

Allows GitHub Actions to request an OIDC identity token.

Remember our previous discussion about Workload Identity Federation?

id-token: write allows GitHub to request the identity token that Google Cloud verifies.

Without this permission, the authentication step cannot obtain the GitHub OIDC token.

D. Environment variables
env:
  PROJECT_ID: ${{ vars.GCP_PROJECT_ID }}
  REGION: asia-south1
  REPOSITORY: flask-docker-repo
  IMAGE_NAME: flask-api

Imagine you have a school address that you need to write on several letters.

Instead of writing the complete address every time, you save it once and reuse it.

That's what environment variables do.

Variable

Value

Meaning

PROJECT_ID

docker-registary

Your GCP project

REGION

asia-south1

Where Artifact Registry is located

REPOSITORY

flask-docker-repo

Artifact Registry repository

IMAGE_NAME

flask-api

Name of your Docker image

What is this?

${{ vars.GCP_PROJECT_ID }}

It tells GitHub:

"Get the value of the repository variable named GCP_PROJECT_ID."

We configured that variable in GitHub Settings.

There are two important syntaxes in this YAML:

${{ ... }} = GitHub Actions expression.

$PROJECT_ID = environment variable used by the Linux shell.

Don't confuse these two.

E. Jobs
jobs:
  build-and-push:
    name: Build and Push
    runs-on: ubuntu-latest

Think of a company.

A company has employees who perform different jobs.

GitHub Actions also has jobs.

Here:

jobs: Defines the work to perform.

build-and-push: Our job's internal ID.

name: The display name.

runs-on: Where the job executes.

What is ubuntu-latest?

It means GitHub provides us with a temporary Ubuntu Linux computer.


Very important:

You don't need to create a GCP VM for this pipeline.

GitHub gives you the computer to execute the workflow.

F. Steps
steps:

A job contains multiple steps.

Think about making tea:

Take water.

Boil water.

Add tea powder.

Add milk.

Serve.

Similarly, our pipeline performs tasks one after another.

Let's understand each step.

4. Step-by-step explanation
Step 1: Checkout source code
- name: Checkout source code
  uses: actions/checkout@v4

What does checkout mean?

Imagine your Flask application is stored in GitHub.

But the GitHub runner is a new computer. It doesn't automatically have your code.

So this action downloads your repository into the runner.

For example:

GitHub repository
      |
      | checkout
      v
GitHub Ubuntu runner
      |
      ├── app.py
      ├── requirements.txt
      └── Dockerfile
What is uses?

It means we are using an existing reusable action created by GitHub or another publisher.

actions/checkout@v4 means use version 4 of the checkout action.

Step 2: Authenticate to Google Cloud
- name: Authenticate to Google Cloud
  uses: google-github-actions/auth@v2
  with:
    workload_identity_provider: ${{ secrets.WIF_PROVIDER }}
    service_account: ${{ secrets.WIF_SERVICE_ACCOUNT }}

This is the bridge between GitHub and GCP.

Remember our robot employee?

We created:

github-actions-deployer@docker-registary.iam.gserviceaccount.com
And we created the Workload Identity Provider.

This step uses both.

YAML field

What it means

auth@v2

Google authentication action

with

Configuration passed to the action

workload_identity_provider

Identifies the trusted Google provider

service_account

The Google identity we want to impersonate

Where are these values stored?

GitHub → Settings → Secrets and variables → Actions → Secrets.

Why secrets?

Because we don't want to hardcode sensitive configuration into the workflow file.

Remember: WIF uses a short-lived token. We are not storing a permanent Service Account JSON key.

Step 3: Setup Google Cloud CLI
- name: Setup Google Cloud CLI
  uses: google-github-actions/setup-gcloud@v2

What is this doing?

It installs and configures the Google Cloud CLI (gcloud) on the GitHub runner.

Earlier, you used gcloud on your Mac.

Now we need the same command-line tool on the GitHub runner.

Why?

Because the next step uses:

gcloud auth configure-docker

Step 4: Configure Docker
- name: Configure Docker
  run: |
    gcloud auth configure-docker \
      asia-south1-docker.pkg.dev --quiet

Let's understand this carefully.

What is run?

It tells GitHub Actions:

"Execute this Linux terminal command."

What does this command do?

gcloud auth configure-docker

It configures Docker to use Google Cloud authentication when communicating with the specified registry.

What is this?

asia-south1-docker.pkg.dev
This is your Artifact Registry Docker endpoint.

What does --quiet mean?

Don't ask interactive confirmation questions. Run automatically.

Important: This command does not create an Artifact Registry repository. It only configures Docker authentication.

Step 5: Build Docker image
- name: Build Docker image
  run: |
    docker build -t $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:$GITHUB_SHA .

This is where Docker enters the picture.

Imagine your Flask application contains:

app.py
requirements.txt
Dockerfile
Docker reads the Dockerfile and packages your application into an image.

What is docker build?

It creates the Docker image.

What is -t?

It assigns a name and tag to the image.

Let's break the image name:

asia-south1-docker.pkg.dev/
    docker-registary/
    flask-docker-repo/
    flask-api:
    GITHUB_SHA
Part

Meaning

asia-south1-docker.pkg.dev

Artifact Registry address

docker-registary

GCP project ID

flask-docker-repo

Repository

flask-api

Image name

GITHUB_SHA

Unique Git commit identifier

What is the final dot (.)?

This is very important!

docker build .

The dot means:

"Use the current directory as the Docker build context."

That directory contains your Dockerfile and application files.

Step 6: Tag Docker image
- name: Tag Docker image
  run: |
    docker tag \
      $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:$GITHUB_SHA \
      $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:latest

Imagine you have a book.

The book has a unique serial number, but you also want to call it "latest edition."

That's exactly what we're doing.

We give the same Docker image another tag:

Commit SHA: identifies a specific build.

latest: convenient name for the most recently tagged build.

Tagging doesn't build another image. It gives the existing image another name.

Step 7: Push Docker image
- name: Push Docker image
  run: |
    docker push \
      $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:$GITHUB_SHA

    docker push \
      $REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:latest

Finally!

We are sending the Docker image from the GitHub runner to Google Artifact Registry.

Imagine this:

GitHub Ubuntu runner

Docker image built here

docker push

Google Artifact Registry

Docker image stored here

Once the push succeeds, you can see the image in:

GCP Console → Artifact Registry → flask-docker-repo → flask-api.

5. The entire YAML in simple English
Order

YAML step

What it tells GitHub

1

on: push

Start when code is pushed to main

2

permissions

Allow reading code and requesting an identity token

3

env

Save project and image details

4

runs-on

Give me an Ubuntu computer

5

checkout

Download my application

6

auth

Connect securely to Google Cloud

7

setup-gcloud

Install Google Cloud CLI

8

configure-docker

Configure Docker authentication

9

docker build

Create the Docker image

10

docker tag

Give the image another tag

11

docker push

Upload the image to Artifact Registry

Important Our current YAML builds and publishes the image. It does not deploy the application to a VM, GKE or Cloud Run. That would be another pipeline step.