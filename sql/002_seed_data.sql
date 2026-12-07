INSERT INTO games (name, active)
VALUES
    ('Game A', 1),
    ('Game B', 0),
    ('Book of Gold', 1),
    ('Lucky Seven', 1)
ON CONFLICT(name) DO NOTHING;