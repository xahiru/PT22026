BEGIN;

CREATE TABLE tasks (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title varchar(100) NOT NULL CHECK (btrim(title) <> ''),
    details varchar(500) NOT NULL DEFAULT '',
    status text NOT NULL DEFAULT 'todo' CHECK (status IN ('todo', 'doing', 'done')),
    priority text NOT NULL DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
    due_date date
);

-- PostgreSQL runs this file once when it creates the data volume.
INSERT INTO tasks (title, details, status, priority, due_date) VALUES
  ('Write project summaries', 'Include the problem, my role and one outcome for each project.', 'todo', 'high', CURRENT_DATE + 1),
  ('Connect the contact form', 'Send a test message and verify the reply address.', 'todo', 'medium', CURRENT_DATE + 3),
  ('Check mobile navigation', 'Test the menu at 360 px and 768 px.', 'todo', 'low', CURRENT_DATE + 5),
  ('Design the homepage', 'Pair the introduction with a selection of recent work.', 'doing', 'high', CURRENT_DATE),
  ('Optimize project images', 'Export WebP versions and add descriptive alt text.', 'doing', 'medium', CURRENT_DATE + 2),
  ('Set up the repository', 'Add a README and a separate branch for the redesign.', 'done', 'low', CURRENT_DATE - 2),
  ('Choose a color palette', 'Check text contrast on light and dark backgrounds.', 'done', 'medium', CURRENT_DATE - 1);

COMMIT;
