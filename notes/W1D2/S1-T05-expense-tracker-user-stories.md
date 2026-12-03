### CLI Expense Tracker

### 1. Add an Expense

**User Story:**  
As a user, I want to record an expense so that I can track my spending.

**Acceptance Criteria:**
- User can enter an amount, category, date, and description.
- Amount must be a positive number.
- Expense must be assigned a unique ID.
- Application confirms successful creation.

### 2. View Expenses

**User Story:**  
As a user, I want to view all recorded expenses so that I can monitor my spending.

**Acceptance Criteria:**
- User can view all recorded expenses.
- Each expense displays its ID, amount, category, date, and description.
- Expenses are displayed in descending date order.
- Application handles an empty expense list.

### 3. Update an Expense

**User Story:**  
As a user, I want to update an expense so that I can correct its details.

**Acceptance Criteria:**
- User can identify an expense using its ID.
- User can update the amount, category, date, and description.
- Updated values must pass validation.
- Application handles non-existent expense IDs.
- Application confirms successful updates.

### 4. Delete an Expense

**User Story:**  
As a user, I want to delete an expense so that I can remove unwanted records.

**Acceptance Criteria:**
- User can identify an expense using its ID.
- Application requests confirmation before deletion.
- Application deletes the expense only after confirmation.
- Application handles non-existent expense IDs.
- Application confirms successful deletion.

### 5. View Expense Summary

**User Story:**  
As a user, I want to view an expense summary so that I can understand my spending patterns.

**Acceptance Criteria:**
- Application displays total expenses.
- Application displays spending grouped by category.
- User can filter expenses by month.
- Application displays the total spending for the selected month.
- Application handles periods with no recorded expenses.