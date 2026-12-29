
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
**User Story:** As a food business owner, I want to list surplus food so that receivers can request it.

**Acceptance Criteria:**
- The owner can enter food name, quantity and available time.
- Required fields must be validated.
- The listing is visible to eligible users.

**Priority:** MVP

### FB-05: View food requests
**User Story:** As a food business owner, I want to view requests from receivers so that I can manage food donations.

**Acceptance Criteria:**
- The owner can see requests for their food listings.
- Each request displays its status.
- The owner can accept or reject a request.

**Priority:** MVP

### FB-06: View donation history
**User Story:** As a food business owner, I want to view my previous donations so that I can track my contributions.

**Acceptance Criteria:**
- The owner can view completed donations.
- Donation details include date, quantity and receiver.

**Priority:** Later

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
- The donor can enter event name, location and event date.
- Required fields are validated.

**Priority:** MVP

### ED-03: Create a food donation
**User Story:** As an event donor, I want to list surplus event food so that it can reach people who need it.

**Acceptance Criteria:**
- The donor can enter food description and quantity.
- The donor can provide availability details.
- The listing is saved successfully.

**Priority:** MVP

### ED-04: View donation requests
**User Story:** As an event donor, I want to view requests so that I can decide who receives the food.

**Acceptance Criteria:**
- The donor can view requests for their listing.
- Each request displays receiver and quantity details.
- The donor can accept or reject requests.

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

### RC-04: Request food
**User Story:** As a receiver, I want to request available food so that my organization can receive donations.

**Acceptance Criteria:**
- The receiver can select a food listing.
- The receiver can enter the required quantity.
- The requested quantity cannot exceed the available quantity.

**Priority:** MVP

### RC-05: Track request status
**User Story:** As a receiver, I want to track my requests so that I know whether they have been accepted.

**Acceptance Criteria:**
- The receiver can view submitted requests.
- Each request displays its current status.
- The status is updated when the donor responds.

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

### VL-03: View delivery tasks
**User Story:** As a volunteer, I want to view available delivery tasks so that I can choose tasks to complete.

**Acceptance Criteria:**
- The volunteer can view available tasks.
- Pickup and delivery areas are displayed.
- Task status is visible.

**Priority:** MVP

### VL-04: Accept a delivery task
**User Story:** As a volunteer, I want to accept a delivery task so that I can help transport donated food.

**Acceptance Criteria:**
- The volunteer can accept an available task.
- The task is assigned to the volunteer.
- An already assigned task cannot be accepted again.

**Priority:** MVP

### VL-05: Update delivery status
**User Story:** As a volunteer, I want to update delivery progress so that donors and receivers know the status.

**Acceptance Criteria:**
- The volunteer can mark a task as picked up.
- The volunteer can mark a task as delivered.
- Status changes are saved.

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
**User Story:** As an admin, I want to view platform activity so that I can monitor donations and requests.

**Acceptance Criteria:**
- The admin can view donation and request records.
- The admin can review their current statuses.

**Priority:** Later
