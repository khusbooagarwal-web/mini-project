CREATE TABLE users (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE media (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title TEXT NOT NULL,
    media_type TEXT NOT NULL
        CHECK (media_type IN ('movie', 'web_show', 'song')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE reviews (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    media_id BIGINT NOT NULL REFERENCES media(id),
    rating SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE favorites (
    user_id BIGINT NOT NULL REFERENCES users(id),
    media_id BIGINT NOT NULL REFERENCES media(id),
    PRIMARY KEY (user_id, media_id)
);

CREATE TABLE notifications (
    user_id BIGINT NOT NULL REFERENCES users(id),
    review_id BIGINT NOT NULL REFERENCES reviews(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    read_at TIMESTAMPTZ,
    PRIMARY KEY (user_id, review_id)
);

CREATE INDEX reviews_media_created_idx
    ON reviews (media_id, created_at DESC);

CREATE INDEX reviews_user_idx
    ON reviews (user_id);

CREATE INDEX notifications_unread_idx
    ON notifications (user_id, created_at)
    WHERE read_at IS NULL;