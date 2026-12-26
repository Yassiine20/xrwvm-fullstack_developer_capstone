# Cars Dealership submission guide

Use the public links below for tasks 1, 3, 4 and 7. For all other completed tasks, upload the indicated file from the local checkout. For text fields, paste the complete contents of the named file. The evidence folder is excluded from Git. Tasks 14 and 15 share the same response and split the four points equally for tracking.

| Task | Points | Requirement | Answer or file to submit | Verification and blockers |
|---:|---:|---|---|---|
| 1 | 1 | Project name | [https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/blob/main/README.md](https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/blob/main/README.md) | Verified. Public file matches the checkout and opens with Cars Dealership. |
| 2 | 1 | Django server | `assessment_evidence/django_server` | Verified. Django 5.2.20 started on port 8000 with zero system check issues. |
| 3 | 3 | About Us | [https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/blob/main/server/frontend/static/About.html](https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/blob/main/server/frontend/static/About.html) | Verified. Public source matches. Browser loaded three portraits, roles, bios and email links. |
| 4 | 2 | Contact Us | [https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/blob/main/server/frontend/static/Contact.html](https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/blob/main/server/frontend/static/Contact.html) | Verified. Public source matches. Browser verified the active link and loaded the image. |
| 5 | 2 | Login | `assessment_evidence/loginuser` | Verified. HTTP 200, driver_demo authenticated and the session endpoint confirmed it. |
| 6 | 2 | Logout | `assessment_evidence/logoutuser` | Verified. HTTP 200, same cookie jar, subsequent session anonymous. |
| 7 | 1 | React registration | [https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/blob/main/server/frontend/src/components/Register/Register.jsx](https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/blob/main/server/frontend/src/components/Register/Register.jsx) | Verified. Public source matches. Browser registered a new account and Django rejected duplicates. |
| 8 | 2 | Dealer reviews | `assessment_evidence/getdealerreviews` | Verified. HTTP 200, dealer 15 reviews and sentiment values verified. |
| 9 | 2 | All dealerships | `assessment_evidence/getalldealers` | Verified. HTTP 200, IDs and names matched all 50 seeded dealerships. |
| 10 | 2 | Dealer by ID | `assessment_evidence/getdealerbyid` | Verified. HTTP 200, dealer 15 returned Tempsoft Car Dealership. |
| 11 | 2 | Dealers by state | `assessment_evidence/getdealersbyState` | Verified. HTTP 200, Kansas only, including Bytecard in Topeka. |
| 12 | 2 | Admin login | `assessment_evidence/screenshots/admin_login.png` | Verified. Django admin displayed root, Car makes and Car models. |
| 13 | 1 | Admin logout | `assessment_evidence/screenshots/admin_logout.png` | Verified. Django admin displayed the logged-out page. |
| 14 | 2 | Car makes | `assessment_evidence/getallcarmakes` | Verified. HTTP 200, Audi, Kia, Mercedes, Nissan and Toyota. |
| 15 | 2 | Associated models | `assessment_evidence/getallcarmakes` | Verified. Same response, 110 distinct make/model/year records matching the inventory. |
| 16 | 2 | Sentiment | `assessment_evidence/analyzereview` | Verified. HTTP 200, Fantastic services returned positive through Django and Flask. |
| 17 | 1 | Anonymous directory | `assessment_evidence/screenshots/get_dealers.png` | Verified. 50 locations with no review action before authentication. |
| 18 | 2 | Authenticated directory | `assessment_evidence/screenshots/get_dealers_loggedin.png` | Verified. driver_demo, Review Dealer column and /dealers address visible. |
| 19 | 2 | State filter | `assessment_evidence/screenshots/dealersbystate.png` | Verified. Kansas filter and Topeka result at /dealers?state=Kansas. |
| 20 | 1 | Dealer detail | `assessment_evidence/screenshots/dealer_id_reviews.png` | Verified. Tempsoft, its address and customer reviews at /dealer/15. |
| 21 | 1 | Completed form | `assessment_evidence/screenshots/dealership_review_submission.png` | Verified. Audi A4, 2021, purchase date and review text before submission. |
| 22 | 2 | Added review | `assessment_evidence/screenshots/added_review.png` | Verified. New review visible after reload and review count increased by one. |
| 23 | 3 | GitHub Actions | `assessment_evidence/CICD` | Verified. GitHub reported success. Job and step results retrieved from the Actions API. |
| 24 | 1 | Public URL | Pending — `assessment_evidence/deploymentURL` | Pending. Requires a reachable public HTTPS application. |
| 25 | 2 | Public home page | Pending — `assessment_evidence/screenshots/deployed_landingpage.png` | Pending. Requires the deployed landing page with the address bar. |
| 26 | 2 | Public session | Pending — `assessment_evidence/screenshots/deployed_loggedin.png` | Pending. Requires login on the deployment with username visible. |
| 27 | 2 | Public detail | Pending — `assessment_evidence/screenshots/deployed_dealer_detail.png` | Pending. Requires a deployed dealership and its reviews. |
| 28 | 2 | Public review | Pending — `assessment_evidence/screenshots/deployed_add_review.png` | Pending. Requires a newly submitted review on the deployed site. |

One verified [GitHub Actions run](https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/actions/runs/51940056636) covered commit `294cc73`. The local CICD file records the successful run and the individual steps returned by GitHub.

See [remaining actions](MANUAL_STEPS.md) for tasks 24–28. Keep credentials, cookie jars and the local environment files private.
