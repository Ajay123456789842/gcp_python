gcloud 

1)gcloud config set project gcp-artifact-gke
set the project to our current working project

2)gcloud config get-value project
verify it

3)make sure billing is enabled to this project

4)gcloud services enable \
  artifactregistry.googleapis.com \
  container.googleapis.com \
  iam.googleapis.com \
  iamcredentials.googleapis.com \
  sts.googleapis.com \
  --project=gcp-artifact-gke
  enable all the required apis for this project

  5)gcloud artifacts repositories create flask-docker-repo \
  --repository-format=docker \
  --location=asia-south1 \
  --description="Flask Docker images" \
  --project=gcp-artifact-gke
  create a artifact registary to store all the docker images in registary 

  6)gcloud iam service-accounts create github-actions-deployer \
  --display-name="GitHub Actions Deployer" \
  --project=gcp-artifact-gke
  create a service account because with this we will grant permisiions for registary

  7)gcloud artifacts repositories add-iam-policy-binding flask-docker-repo \
  --location=asia-south1 \
  --project=gcp-artifact-gke \
  --member="serviceAccount:github-actions-deployer@gcp-artifact-gke.iam.gserviceaccount.com" \
  --role="roles/artifactregistry.writer"
  now grant permission for registary to upload images

  8)gcloud projects describe gcp-artifact-gke \
  --format="value(projectNumber)"
  this will get the project number which is used by worklaod identity federation(WIF) 757875136758

  9)gcloud iam workload-identity-pools create github-pool \
  --location=global \
  --display-name="GitHub Actions Pool" \
  --project=gcp-artifact-gke
  craeted a workload identity pool
  Think of the pool as a security gate where Google Cloud receives identity requests from GitHub.

10)gcloud iam workload-identity-pools providers create-oidc github-provider \
  --location=global \
  --workload-identity-pool=github-pool \
  --display-name="GitHub OIDC Provider" \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository,attribute.repository_owner=assertion.repository_owner" \
  --attribute-condition="assertion.repository == 'Ajay123456789842/gcp_python'" \
  --project=gcp-artifact-gke
  craeted github identity provider
  The provider tells Google Cloud:

"Trust GitHub Actions as an identity provider, but only accept requests from my specified GitHub repository."

11)gcloud iam service-accounts add-iam-policy-binding \
  github-actions-deployer@gcp-artifact-gke.iam.gserviceaccount.com \
  --project=gcp-artifact-gke \
  --role="roles/iam.workloadIdentityUser" \
  --member="principalSet://iam.googleapis.com/projects/757875136758/locations/global/workloadIdentityPools/github-pool/attribute.repository/Ajay123456789842/gcp_python"
  This connects the GitHub identity to our GCP robot account.
  1. GitHub requests temporary credentials.
2. Google verifies GitHub's identity.
3. Google checks whether the repository matches.
4. Google allows GitHub to impersonate github-actions-deployer.
5. That service account can upload images to Artifact Registry.

12)gcloud iam workload-identity-pools providers describe github-provider \
  --location=global \
  --workload-identity-pool=github-pool \
  --project=gcp-artifact-gke \
  --format="value(name)"
to get the github provider resource name

then we officially finished the sepets in cli
we will add
1)WIF provider name
2)WIF service account to github as secrets
3)project_id as a variable
