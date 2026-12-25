#!/usr/bin/env bash
# Run once in Google Cloud Shell in a dedicated project without billing.
set -euo pipefail
project=${1:?Specify your Google Cloud project ID}
number=$(gcloud projects describe "$project" --format='value(projectNumber)')
account="clay-reader@$project.iam.gserviceaccount.com"
pool="projects/$number/locations/global/workloadIdentityPools/clay-inbox"
gcloud services enable drive.googleapis.com iam.googleapis.com iamcredentials.googleapis.com sts.googleapis.com --project="$project"
gcloud iam service-accounts describe "$account" --project="$project" >/dev/null 2>&1 ||
  gcloud iam service-accounts create clay-reader --project="$project"
options=(--project="$project" --location=global)
gcloud iam workload-identity-pools describe clay-inbox "${options[@]}" >/dev/null 2>&1 ||
  gcloud iam workload-identity-pools create clay-inbox "${options[@]}"
options+=(--workload-identity-pool=clay-inbox)
condition="assertion.repository_id == '1506389845' && assertion.ref == 'refs/heads/main' && assertion.workflow_ref == 'krahd/clay-world/.github/workflows/inbox.yml@refs/heads/main' && assertion.event_name in ['schedule', 'workflow_dispatch']"
if gcloud iam workload-identity-pools providers describe github "${options[@]}" >/dev/null 2>&1; then
  operation=update-oidc
else
  operation=create-oidc
fi
gcloud iam workload-identity-pools providers "$operation" github "${options[@]}" \
  --issuer-uri=https://token.actions.githubusercontent.com \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository_id=assertion.repository_id" \
  --attribute-condition="$condition"
gcloud iam service-accounts add-iam-policy-binding "$account" --project="$project" \
  --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/$pool/attribute.repository_id/1506389845"
echo "CLAY_PROVIDER=$pool/providers/github"
echo "CLAY_READER=$account"
