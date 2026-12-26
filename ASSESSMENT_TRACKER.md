# Cars Dealership assessment tracker

**23 of 28 tasks verified, covering 41 of 50 possible points.** The remaining nine points depend on a public deployment. Only the assessor can award points.

## Audit and verification

The initial fork at `6bf6c0a` included seed JSON, a VADER archive, partial React pages and a login view. Its Node startup deleted reviews. The registration component, Contact page, car migrations, most Django routes, full-stack container setup, Kubernetes resources and CI workflow were missing or incomplete.

The final local stack runs on Ubuntu through Docker Compose. Four services passed their health checks. Seven Django/Flask tests and the Node/MongoDB integration suite passed. The browser flow used a dedicated display and real browser chrome. Seven pages fit a 375-pixel viewport without page-level horizontal scrolling. An API and web restart retained the submitted review and account. All 13 Kubernetes resources passed strict schema checks. No cluster or cloud deployment has been tested.

| Task | Points | Requirement | Implementation | Test or check | Evidence | Blocker |
|---:|---:|---|---|---|---|---|
| 1 | 1 | Project name | Complete | Public file matches the checkout and opens with Cars Dealership | Public link verified | None |
| 2 | 1 | Django server | Complete | Django 5.2.20 started on port 8000 with zero system check issues | `django_server` captured | None |
| 3 | 3 | About Us | Complete | Public source matches. Browser loaded three portraits, roles, bios and email links | Public link verified | None |
| 4 | 2 | Contact Us | Complete | Public source matches. Browser verified the active link and loaded the image | Public link verified | None |
| 5 | 2 | Login | Complete | HTTP 200, driver_demo authenticated and the session endpoint confirmed it | `loginuser` captured | None |
| 6 | 2 | Logout | Complete | HTTP 200, same cookie jar, subsequent session anonymous | `logoutuser` captured | None |
| 7 | 1 | React registration | Complete | Public source matches. Browser registered a new account and Django rejected duplicates | Public link verified | None |
| 8 | 2 | Dealer reviews | Complete | HTTP 200, dealer 15 reviews and sentiment values verified | `getdealerreviews` captured | None |
| 9 | 2 | All dealerships | Complete | HTTP 200, IDs and names matched all 50 seeded dealerships | `getalldealers` captured | None |
| 10 | 2 | Dealer by ID | Complete | HTTP 200, dealer 15 returned Tempsoft Car Dealership | `getdealerbyid` captured | None |
| 11 | 2 | Dealers by state | Complete | HTTP 200, Kansas only, including Bytecard in Topeka | `getdealersbyState` captured | None |
| 12 | 2 | Admin login | Complete | Django admin displayed root, Car makes and Car models | `admin_login.png` captured | None |
| 13 | 1 | Admin logout | Complete | Django admin displayed the logged-out page | `admin_logout.png` captured | None |
| 14 | 2 | Car makes | Complete | HTTP 200, Audi, Kia, Mercedes, Nissan and Toyota | `getallcarmakes` captured | None |
| 15 | 2 | Associated models | Complete | Same response, 110 distinct make/model/year records matching the inventory | `getallcarmakes` captured | None |
| 16 | 2 | Sentiment | Complete | HTTP 200, Fantastic services returned positive through Django and Flask | `analyzereview` captured | None |
| 17 | 1 | Anonymous directory | Complete | 50 locations with no review action before authentication | `get_dealers.png` captured | None |
| 18 | 2 | Authenticated directory | Complete | driver_demo, Review Dealer column and /dealers address visible | `get_dealers_loggedin.png` captured | None |
| 19 | 2 | State filter | Complete | Kansas filter and Topeka result at /dealers?state=Kansas | `dealersbystate.png` captured | None |
| 20 | 1 | Dealer detail | Complete | Tempsoft, its address and customer reviews at /dealer/15 | `dealer_id_reviews.png` captured | None |
| 21 | 1 | Completed form | Complete | Audi A4, 2021, purchase date and review text before submission | `dealership_review_submission.png` captured | None |
| 22 | 2 | Added review | Complete | New review visible after reload and review count increased by one | `added_review.png` captured | None |
| 23 | 3 | GitHub Actions | Complete | GitHub reported success. Job and step results retrieved from the Actions API | `CICD` captured | None |
| 24 | 1 | Public URL | Deployment prepared | Requires a reachable public HTTPS application | Missing | Public hosting access |
| 25 | 2 | Public home page | Capture script ready | Requires the deployed landing page with the address bar | Missing | Public hosting access |
| 26 | 2 | Public session | Capture script ready | Requires login on the deployment with username visible | Missing | Public hosting access |
| 27 | 2 | Public detail | Capture script ready | Requires a deployed dealership and its reviews | Missing | Public hosting access |
| 28 | 2 | Public review | Capture script ready | Requires a newly submitted review on the deployed site | Missing | Public hosting access |

One verified [GitHub Actions run](https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/actions/runs/51940056636) covered commit `294cc73`. The local CICD file records the successful run and the individual steps returned by GitHub.

See [remaining actions](MANUAL_STEPS.md) for tasks 24–28. Keep credentials, cookie jars and the local environment files private.
