# Assignment 3: Designing a RESTful URL Scheme

## 1. RESTful URL Scheme for a Library System

The library system contains three main resources: Books, Members, and Loans.

All URLs use the `/api/v1/` version prefix.

| Method | URL | Purpose | Status Code |
|---|---|---|---|
| GET | `/api/v1/books` | Retrieve the list of all books | 200 OK |
| GET | `/api/v1/books/4` | Retrieve details of book with ID 4 | 200 OK |
| POST | `/api/v1/books` | Create a new book | 201 Created |
| PUT | `/api/v1/books/4` | Replace all details of book with ID 4 | 200 OK |
| DELETE | `/api/v1/books/4` | Delete book with ID 4 | 204 No Content |
| GET | `/api/v1/members` | Retrieve the list of all members | 200 OK |
| GET | `/api/v1/members/3` | Retrieve details of member with ID 3 | 200 OK |
| POST | `/api/v1/members` | Create a new member | 201 Created |
| PUT | `/api/v1/members/3` | Replace all details of member with ID 3 | 200 OK |
| DELETE | `/api/v1/members/3` | Delete member with ID 3 | 204 No Content |
| GET | `/api/v1/loans` | Retrieve the list of all loans | 200 OK |
| GET | `/api/v1/loans/10` | Retrieve details of loan with ID 10 | 200 OK |
| POST | `/api/v1/loans` | Create a new loan | 201 Created |
| PUT | `/api/v1/loans/10` | Replace all details of loan with ID 10 | 200 OK |
| DELETE | `/api/v1/loans/10` | Delete loan with ID 10 | 204 No Content |
| GET | `/api/v1/members/3/loans` | Retrieve all loans belonging to member 3 | 200 OK |
| GET | `/api/v1/members/3/loans/10` | Retrieve loan 10 belonging to member 3 | 200 OK |
| POST | `/api/v1/members/3/loans` | Create a new loan for member 3 | 201 Created |
| GET | `/api/v1/members/3/loans?status=active` | Retrieve active loans of member 3 | 200 OK |

## 2. Choice of Update Method: PUT

I have chosen PUT for updating books, members, and loans.

PUT replaces the complete resource with the new representation provided by the client. It is suitable when the client sends all the fields of the resource during an update.

If only selected fields need to be updated, PATCH would be more appropriate.

## 3. RESTful URL Design Principles

1. **Use nouns instead of verbs:** URLs represent resources such as books, members, and loans. HTTP methods describe the action.
2. **Use plural resource names:** Collection URLs use names like `/books`, `/members`, and `/loans`.
3. **Use HTTP methods correctly:** GET retrieves resources, POST creates resources, PUT replaces resources, and DELETE removes resources.
4. **Use resource IDs:** Individual resources are identified using IDs, such as `/books/4`.
5. **Use nested resources:** Related resources can be accessed through URLs such as `/members/3/loans`.
6. **Use API versioning:** Every URL starts with `/api/v1/` so future versions can be introduced without breaking existing clients.

## 4. Correcting the BAD URL Scheme

### 1. GET /getBooks

**Correct URL:** `GET /api/v1/books`

**Purpose:** Retrieve all books.

**Rule violated:** The original URL uses the verb `getBooks`, whereas REST URLs should use nouns and let the HTTP method describe the action.

### 2. POST /addNewBook

**Correct URL:** `POST /api/v1/books`

**Purpose:** Create a new book.

**Rule violated:** The original URL uses the verb `addNewBook` instead of representing the resource with a noun.

### 3. POST /removeBook?id=4

**Correct URL:** `DELETE /api/v1/books/4`

**Purpose:** Delete book with ID 4.

**Rule violated:** The original URL uses a POST request and a query parameter for deletion instead of using DELETE with the resource ID in the URL.

### 4. GET /book/4/getLoans

**Correct URL:** `GET /api/v1/books/4/loans`

**Purpose:** Retrieve loans associated with book 4.

**Rule violated:** The original URL uses the verb `getLoans` and does not follow the noun-based nested resource naming convention.

## 5. Conclusion

A RESTful URL scheme uses resource-based nouns, appropriate HTTP methods, resource identifiers, nested resources, and API versioning.

This design makes the library API consistent, understandable, and easier to maintain.