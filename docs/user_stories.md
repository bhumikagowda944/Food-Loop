# FoodLoop – User Stories

This document describes the user stories and acceptance criteria for the five main roles in the FoodLoop platform.

Priority labels:
- **MVP:** Required for the first working version.
- **Later:** Can be implemented in a future release.

---

## 1. Food Business

### FB-01: Register an account

**User Story:** As a food business owner, I want to register an account so that I can use the FoodLoop platform.

**Acceptance Criteria:**
- The user can enter their name, email, phone number and password.
- The email address must be unique.
- Required fields must be validated.

**Priority:** MVP

### FB-02: Add organization details

**User Story:** As a food business owner, I want to add my organization details so that my business can be identified.

**Acceptance Criteria:**
- The user can enter the organization name, type, address, area and pincode.
- The pincode must contain exactly six digits.
- The organization is created with pending status.

**Priority:** MVP

### FB-03: Update organization details

**User Story:** As a food business owner, I want to update my organization information so that my details remain accurate.

**Acceptance Criteria:**
- The owner can edit permitted organization details.
- Invalid pincode values are rejected.
- Approved license details cannot be changed without admin approval.

**Priority:** MVP

### FB-04: List surplus food

**User Story:** As a food business owner, I want to list surplus food so that receivers can claim available donations.

**Acceptance Criteria:**
- The owner can enter food name, quantity and available time.
- Required fields must be validated.
- The listing is visible to eligible users.

**Priority:** MVP

### FB-05: Manage food claims

**User Story:** As a food business owner, I want to manage claims made against my surplus food listings so that I can monitor and coordinate food distribution.

**Acceptance Criteria:**
- The owner can view all claims made against their food listings.
- Each claim displays the receiver and claimed quantity.
- Claims are accepted immediately on a first-come, first-served basis.
- The owner can view the status of each claim.
- The owner can track the remaining available quantity after each claim.

**Priority:** MVP

### FB-06: View donation history

**User Story:** As a food business owner, I want to view my previous donations so that I can track my contributions.

**Acceptance Criteria:**
- The owner can view completed donations.
- Donation details include date, quantity and receiver.

**Priority:** Later

### FB-07: Enter daily sales

**User Story:** As a food business owner, I want to record my daily sales so that I can estimate the food required for preparation.

**Acceptance Criteria:**
- The owner can select a sales date, with today selected by default.
- The owner can enter the number of portions sold for each dish.
- Sales entries are saved against the selected date and dish.
- The owner can edit previously entered sales.
- Future sales dates are not allowed.
- Closed days are excluded from preparation averages.

**Priority:** MVP

### FB-08: View today's preparation plan

**User Story:** As a food business owner, I want to view and update today's preparation plan so that I can prepare the required quantities.

**Acceptance Criteria:**
- The system suggests preparation quantities using sales from the same weekday over the previous four weeks.
- Suggested quantities are rounded up to the next whole portion.
- Closed days are excluded from the calculation.
- The owner can view the previous sales used for the suggestion.
- The owner can enter preparation quantities manually when no previous sales are available.
- The owner can update the chosen preparation quantities before cooking.
- The owner can mark a preparation item as cooked.

**Priority:** MVP

### FB-09: Generate a purchase list

**User Story:** As a food business owner, I want to generate a purchase list so that I can buy the ingredients required for planned food preparation.

**Acceptance Criteria:**
- The owner can generate a purchase list covering 1 to 7 days.
- Required ingredient quantities are calculated from planned portions and recipe quantities.
- The system subtracts usable stock from the required quantities.
- Stock that is expired or expires before the required date is excluded.
- The quantity to buy cannot be negative.
- The owner can mark purchased ingredients as bought.
- Marking an ingredient as bought adds the actual purchase to kitchen stock.
- The purchase list can be printed or shared.

**Priority:** MVP

### FB-10: Manage stock and expiry

**User Story:** As a food business owner, I want to manage ingredient stock and expiry dates so that I can avoid shortages and food wastage.

**Acceptance Criteria:**
- The owner can record an ingredient, quantity, unit and purchase date.
- The system calculates the default expiry date using the ingredient's shelf life.
- The owner can view available, used, donated and expired stock.
- The system identifies ingredients nearing expiry.
- Stock reaching zero is marked as used.
- Stock used for cooking is deducted according to the preparation plan.
- The owner can choose to donate eligible expiring stock through a pre-filled donation form.

**Priority:** MVP

### FB-11: Manage recipes

**User Story:** As a food business owner, I want to manage dishes and their recipes so that the system can calculate the ingredients required for food preparation.

**Acceptance Criteria:**
- The owner can add and view dishes.
- The owner can add ingredients and quantities required per portion for each dish.
- The owner can update recipe information.
- The owner can deactivate dishes that are no longer offered.
- The owner can upload recipes using the supported CSV format.
- Valid CSV rows are saved, and invalid rows are reported.

**Priority:** MVP

### FB-12: Complete end-of-day checks

**User Story:** As a food business owner, I want to complete end-of-day checks so that I can manage leftover food and reduce food wastage.

**Acceptance Criteria:**
- The owner can review the number of portions prepared and sold for each dish.
- The system calculates remaining portions as prepared portions minus sold portions.
- The owner can choose to donate, record as waste, or keep the remaining food.
- Choosing donate opens a pre-filled food donation form.
- Choosing waste records the item, quantity, unit and reason in the waste log.
- Choosing keep does not create a donation or waste record.
- The owner can save the end-of-day checklist.

**Priority:** MVP

---

## 2. Event Donor

### ED-01: Register as an event donor

**User Story:** As an event donor, I want to create an account so that I can donate surplus food from events.

**Acceptance Criteria:**
- The donor can register using the required account details.
- The system validates required fields.
- Duplicate email addresses are rejected.

**Priority:** MVP

### ED-02: Add event details

**User Story:** As an event donor, I want to provide event details so that receivers understand where the surplus food comes from.

**Acceptance Criteria:**
- The donor can enter the event type, guest count and event end date and time.
- The event type must be selected from the available options.
- The guest count must be greater than zero.
- Required event details are validated.

**Priority:** MVP

### ED-03: Create a food donation

**User Story:** As an event donor, I want to list surplus event food so that it can reach people who need it.

**Acceptance Criteria:**
- The donor can enter food description and quantity.
- The donor can provide availability details.
- The listing is saved successfully.

**Priority:** MVP

### ED-04: Manage donation claims

**User Story:** As an event donor, I want to manage claims for my food donations so that I can monitor and coordinate food distribution.

**Acceptance Criteria:**
- The donor can view claims made against their food listings.
- Each claim displays the receiver and claimed quantity.
- Claims are accepted immediately on a first-come, first-served basis.
- The donor can view the status of each claim.
- The donor can track the remaining available quantity after each claim.

**Priority:** MVP

### ED-05: Update donation availability

**User Story:** As an event donor, I want to update food availability so that receivers see accurate information.

**Acceptance Criteria:**
- The donor can update available quantity.
- The donor can mark a listing as unavailable.
- Updated details are displayed to users.

**Priority:** MVP

### ED-06: View event donation history

**User Story:** As an event donor, I want to view my past event donations so that I can track my contributions.

**Acceptance Criteria:**
- The donor can view completed donations.
- Donation date and quantity are displayed.

**Priority:** Later

---

## 3. Receiver

### RC-01: Register as a receiver

**User Story:** As a receiver, I want to register an account so that I can access available food donations.

**Acceptance Criteria:**
- The receiver can enter required registration details.
- The system validates the submitted information.
- Duplicate email addresses are rejected.

**Priority:** MVP

### RC-02: Add receiver organization details

**User Story:** As a receiver, I want to add my organization details so that donors can identify my organization.

**Acceptance Criteria:**
- The receiver can enter organization name, type, address, area and pincode.
- Pincode must contain exactly six digits.
- The organization starts with pending status.

**Priority:** MVP

### RC-03: Browse available food

**User Story:** As a receiver, I want to browse available food donations so that I can find suitable food.

**Acceptance Criteria:**
- The receiver can view active food listings.
- Food quantity and availability are displayed.
- Unavailable listings are not shown as available.

**Priority:** MVP

### RC-04: Claim available food

**User Story:** As a receiver, I want to claim available food so that my organization can receive donations.

**Acceptance Criteria:**
- The receiver can select an available food listing and enter the required quantity.
- The claim is accepted immediately when sufficient food is available.
- Claims are processed on a first-come, first-served basis.
- The claimed quantity cannot exceed the remaining available quantity.
- The same receiver cannot claim the same donation more than once.

**Priority:** MVP

### RC-05: Track food claims

**User Story:** As a receiver, I want to track my food claims so that I know the status of my claimed donations.

**Acceptance Criteria:**
- The receiver can view their submitted claims.
- Each claim displays its current status.
- A claim's status starts as **accepted**.
- The receiver can view the claimed food details and quantity.

**Priority:** MVP

### RC-06: Manage food acceptance

**User Story:** As a receiver, I want to update whether my organization accepts food so that donors know our availability.

**Acceptance Criteria:**
- The receiver can enable or disable food acceptance.
- The updated status is saved.
- Donors can see the current acceptance status.

**Priority:** MVP

---

## 4. Volunteer

### VL-01: Register as a volunteer

**User Story:** As a volunteer, I want to register an account so that I can help with food collection and delivery.

**Acceptance Criteria:**
- The volunteer can submit required registration details.
- Required fields are validated.
- Duplicate email addresses are rejected.

**Priority:** MVP

### VL-02: Add volunteer profile

**User Story:** As a volunteer, I want to provide my profile details so that the platform can understand my availability.

**Acceptance Criteria:**
- The volunteer can enter relevant profile information.
- The volunteer can update permitted details.

**Priority:** MVP

### VL-03: View available pickup tasks

**User Story:** As a volunteer, I want to view available food pickup tasks so that I can choose deliveries to complete.

**Acceptance Criteria:**
- The volunteer can view available pickup tasks.
- Pickup and delivery locations are displayed.
- Food details and task status are visible.

**Priority:** MVP

### VL-04: Accept a pickup task

**User Story:** As a volunteer, I want to accept an available pickup task so that I can collect and deliver donated food.

**Acceptance Criteria:**
- The volunteer can accept an available pickup task.
- The task is assigned to the volunteer.
- An already assigned task cannot be accepted again.

**Priority:** MVP

### VL-05: Verify food pickup and update delivery status

**User Story:** As a volunteer, I want to verify the food at pickup and update delivery progress so that the food is handed over safely.

**Acceptance Criteria:**
- The volunteer can enter the handover code to verify the pickup.
- The volunteer can upload a photo of the packed food.
- The volunteer confirms that the food is properly packed and sealed.
- The volunteer checks the food temperature and hygiene condition.
- The volunteer confirms that the food quantity matches the donation details.
- The volunteer can mark the task as picked up and delivered after the required checks.

**Priority:** MVP

### VL-06: View completed tasks

**User Story:** As a volunteer, I want to view completed tasks so that I can track my contribution.

**Acceptance Criteria:**
- The volunteer can view completed deliveries.
- Each task displays its completion date.

**Priority:** Later

---

## 5. Admin

### AD-01: Access admin dashboard

**User Story:** As an admin, I want to access an admin dashboard so that I can manage the platform.

**Acceptance Criteria:**
- Only authorized admins can access the dashboard.
- Unauthorized users are denied access.

**Priority:** MVP

### AD-02: View registered users

**User Story:** As an admin, I want to view registered users so that I can monitor platform accounts.

**Acceptance Criteria:**
- The admin can view registered users.
- User role and account status are displayed.

**Priority:** MVP

### AD-03: Manage organizations

**User Story:** As an admin, I want to review organizations so that only approved organizations can use restricted platform features.

**Acceptance Criteria:**
- The admin can view pending organizations.
- The admin can approve or reject an organization.
- The organization status is updated.

**Priority:** MVP

### AD-04: Review organization details

**User Story:** As an admin, I want to review organization information so that I can verify submitted details.

**Acceptance Criteria:**
- The admin can view organization details.
- The admin can review license information.
- Changes to approval status are recorded.

**Priority:** MVP

### AD-05: Manage food listings

**User Story:** As an admin, I want to monitor food listings so that inappropriate or invalid listings can be handled.

**Acceptance Criteria:**
- The admin can view food listings.
- The admin can identify unavailable or invalid listings.
- The admin can take permitted moderation action.

**Priority:** MVP

### AD-06: View platform activity

**User Story:** As an admin, I want to view platform activity so that I can monitor donations and claims.

**Acceptance Criteria:**
- The admin can view donation and claim records.
- The admin can review their current statuses.

**Priority:** Later