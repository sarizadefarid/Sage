INSERT INTO users (telegram_id, username, first_name)
VALUES (123456789, 'test_user', 'Test')
RETURNING id;
SELECT
    id,
    telegram_id,
    username,
    first_name,
    created_at
FROM users;
