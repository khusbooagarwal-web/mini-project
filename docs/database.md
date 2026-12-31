# Database

The application uses PostgreSQL. Connection setup is read from `DATABASE_URL`,
with Redis settings loaded separately.

## Tables

### `users`

Stores application users.

- `id`: generated identity primary key
- `username`: unique, non-null display name
- `created_at`: creation timestamp

### `media`

Stores reviewable media.

- `id`: generated identity primary key
- `title`: non-null title
- `media_type`: `movie`, `web_show`, or `song`
- `created_at`: creation timestamp

### `reviews`

Stores a rating and optional comment for a user and media item.

- `id`: generated identity primary key
- `user_id`: foreign key to `users`
- `media_id`: foreign key to `media`
- `rating`: integer between 1 and 5
- `comment`: non-null text
- `created_at`: creation timestamp

### `favorites`

Associates users with media.

- Composite primary key: `(user_id, media_id)`
- Foreign keys enforce valid users and media

### `notifications`

Stores review alerts for users who favorited reviewed media.

- Composite primary key: `(user_id, review_id)`
- `read_at`: set when the unread alert is popped
- The reviewer is excluded when notifications are generated

## Constraints and indexes

The schema includes:

- Unique usernames
- A media type check constraint
- A review rating check constraint
- Foreign keys for reviews, favorites, and notifications
- An index for reviews ordered by media and creation time
- An index for reviews by user
- A partial index for unread notifications

## Apply the schema

```text
psql -d media_review_db -f schema.sql
```

## Typical relationships

```text
users ──< favorites >── media
users ──< reviews >── media
users ──< notifications >── reviews
```
