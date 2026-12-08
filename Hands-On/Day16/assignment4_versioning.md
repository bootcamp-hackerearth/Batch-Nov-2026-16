# Assignment 4: Versioning and Breaking Changes

## 1. Classifying API Changes

| Change | Classification | Justification |
|---|---|---|
| (a) Adding an optional `publisher` field to the book response | NONBREAKING | Adding an optional field does not affect existing clients because they can continue using the fields they already know. |
| (b) Renaming `title` to `book_title` | BREAKING | Existing clients expecting the `title` field will stop working because the field name has changed. |
| (c) Adding a new GET `/api/v1/books/<id>/reviews` endpoint | NONBREAKING | Adding a new endpoint does not affect existing endpoints or clients using the current API. |
| (d) Changing `available` from a boolean to a string enum | BREAKING | Existing clients expecting a boolean value may fail because the data type and expected values have changed. |

## 2. Version 2 URLs and Deprecation Plans

The breaking changes will be introduced in API version 2 to avoid affecting existing clients.

### Change 1: Renaming `title` to `book_title`

**Classification:** BREAKING

**Version 2 URL:**

`/api/v2/books/<id>`

The v2 book response will use `book_title` instead of `title`.

**Deprecation Plan:**

The existing `/api/v1/` API will continue working with the original `title` field so that existing clients are not affected. We will announce the deprecation through API documentation, release notes, and developer notifications, and keep v1 available for at least 6 months before retirement.

### Change 2: Changing `available` from boolean to string enum

**Classification:** BREAKING

**Version 2 URL:**

`/api/v2/books/<id>`

The v2 API will return `available` as a string enum, such as `"available"` or `"unavailable"`, instead of `true` or `false`.

**Deprecation Plan:**

The existing `/api/v1/` API will continue returning `available` as a boolean so that current applications continue working. Developers will be informed about the change through API documentation, release notes, and email notifications, and v1 will remain available for at least 6 months before retirement.

## 3. Why Should the Flask REST API Start with /api/v1/?

The Flask REST API should start with `/api/v1/` even if there are no plans for a second version currently. Versioning makes it easier to introduce breaking changes in the future without affecting applications that depend on the existing API. It also allows developers to maintain older versions while new versions are being developed. Starting with versioning from the beginning makes the API easier to maintain, scale, and manage over time.

## 4. Conclusion

API versioning helps manage changes safely and prevents breaking existing applications. Nonbreaking changes can be introduced within the current version, while breaking changes should be introduced in a new version such as `/api/v2/` with a clear deprecation plan for the older version.