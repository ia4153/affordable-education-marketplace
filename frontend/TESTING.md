# Frontend Test Checklist

Use this checklist to validate core Marketplace user flows. Run these steps after pulling the latest backend changes and starting the Flask server (`python run.py`).

## Authentication
- [ ] Sign up as a new student via `auth.html` and confirm redirect to `listings.html`.
- [ ] Sign in with the created credentials and verify a success message displays and subsequent signup/login actions show stored state (localStorage updated).

## Listings & Comparison
- [ ] Load `listings.html` and confirm teacher cards render (seed or test data required).
- [ ] Apply subject and city filters; verify results update accordingly.
- [ ] Apply fee and rating filters and confirm result count updates and cards reflect new ordering.
- [ ] Provide latitude/longitude plus radius values and confirm cards show distance (when teacher locations have coordinates).
- [ ] Click “View Profile” to confirm navigation to `profile.html` with the selected teacher details.

## Reviews & Inquiries
- [ ] On `profile.html`, submit a review as a signed-in student and confirm the review appears at the top of the list.
- [ ] Try submitting a review without being signed in and verify you are redirected to the sign-in page.
- [ ] Open the inquiry dialog, send a message, and confirm the dialog closes with the acknowledgement alert.

## Scholarship Finder
- [ ] Navigate to `scholarships.html`, submit filters, and confirm scholarship cards populate with correct details.
- [ ] Test with filters that should return no results to ensure the empty state message displays.

Document any deviations or UI bugs in the issue tracker before release.

