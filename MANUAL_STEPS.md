# Remaining assessment actions

## Tasks 24–28 require a public deployment

1. Check whether the live Coursera form allows a non-IBM public URL. Choose an account you control and review any potential charges. No hosting provider has been connected or purchased.
2. Follow [the deployment instructions](DEPLOYMENT.md) for personal IBM Code Engine, an existing Kubernetes cluster, or Railway with an external MongoDB database. The IBM script requires a selected personal project and an authorized MongoDB URI. Supply credentials only in the provider's own tools.
3. Once the deployed app is publicly reachable, run the following from the project root on the local Ubuntu machine. Use the assigned public URL including `https://`.

```bash
read -rp 'Public HTTPS base URL: ' PUBLIC_URL
./scripts/capture_screenshots.sh "$PUBLIC_URL"
```

The script creates a demo account and a real review on the deployed application. It saves the URL and four browser screenshots after successful checks. If browser automation is unavailable, keep the live address bar visible and capture these pages manually.

| Task | Action on your public domain | Save under `assessment_evidence/` |
|---:|---|---|
| 24 | Verify the public home page and dealer directory from a signed-out browser. Save the full working URL. | `deploymentURL` |
| 25 | Open `/` before login with the welcome image and View Dealerships link. | `screenshots/deployed_landingpage.png` |
| 26 | Register at `/register`, sign out, log in at `/login` and show your username and Review Dealer at `/dealers`. | `screenshots/deployed_loggedin.png` |
| 27 | Open `/dealer/15` with Tempsoft's details and reviews. | `screenshots/deployed_dealer_detail.png` |
| 28 | Submit a review at `/postreview/15`, reload `/dealer/15` and show the new review. | `screenshots/deployed_add_review.png` |

## Submit to Coursera

Use [the submission guide](SUBMISSION_GUIDE.md) in task order. Upload the local evidence and the four GitHub links. Keep the public application available until grading finishes.
