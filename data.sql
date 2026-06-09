-- Database: PortfolioDesigner

-- DROP DATABASE IF EXISTS "PortfolioDesigner";

CREATE DATABASE "PortfolioDesigner"
    WITH
    OWNER = postgres
    ENCODING = 'UTF8'
    LC_COLLATE = 'English_United States.1252'
    LC_CTYPE = 'English_United States.1252'
    LOCALE_PROVIDER = 'libc'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1
    IS_TEMPLATE = False;


CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);


CREATE TABLE projects (
    id SERIAL PRIMARY KEY,

    title VARCHAR(255) NOT NULL,

    category_id INT
    REFERENCES categories(id)
    ON DELETE SET NULL,

    thumbnail TEXT NOT NULL,

    description TEXT,

    client_name VARCHAR(255),

    project_link TEXT,

    is_featured BOOLEAN DEFAULT FALSE,

    project_date DATE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE project_media (
    id SERIAL PRIMARY KEY,

    project_id INT NOT NULL
    REFERENCES projects(id)
    ON DELETE CASCADE,

    media_type VARCHAR(20) NOT NULL
    CHECK (media_type IN ('image','video')),

    media_url TEXT NOT NULL,

    display_order INT DEFAULT 1
);


CREATE TABLE tags (
    id SERIAL PRIMARY KEY,
    tag_name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE project_tags (
    project_id INT
    REFERENCES projects(id)
    ON DELETE CASCADE,

    tag_id INT
    REFERENCES tags(id)
    ON DELETE CASCADE,

    PRIMARY KEY(project_id, tag_id)
);

SELECT
    p.id,
    p.title,
    c.name AS category,
    p.thumbnail,
    p.description,
    p.client_name,
    p.project_link,
    p.project_date
FROM projects p
LEFT JOIN categories c
ON p.category_id = c.id
ORDER BY p.project_date DESC;


INSERT INTO categories(name, description)
VALUES
('Logo Design','Thiết kế logo'),
('Branding','Nhận diện thương hiệu'),
('Poster','Thiết kế poster'),
('Packaging','Thiết kế bao bì'),
('UI/UX','Thiết kế giao diện');

INSERT INTO categories(name, description)
VALUES
('Logo Design','Thiết kế logo'),
('Branding','Nhận diện thương hiệu'),
('Poster','Thiết kế poster'),
('Packaging','Thiết kế bao bì'),
('UI/UX','Thiết kế giao diện')
ON CONFLICT (name) DO NOTHING;

INSERT INTO projects(
    title,
    category_id,
    thumbnail,
    description,
    client_name,
    project_link,
    is_featured,
    project_date
)
VALUES
(
    'Moon Coffee Branding',
    2,
    'https://portfolio.com/images/moon-thumb.jpg',
    'Thiết kế bộ nhận diện thương hiệu cho quán cà phê.',
    'Moon Coffee',
    'https://behance.net/moon-coffee',
    TRUE,
    '2026-05-15'
);


INSERT INTO project_media(
    project_id,
    media_type,
    media_url,
    display_order
)
VALUES
(1,'image','https://portfolio.com/images/moon-01.jpg',1),
(1,'image','https://portfolio.com/images/moon-02.jpg',2),
(1,'image','https://portfolio.com/images/moon-03.jpg',3),
(1,'video','https://portfolio.com/videos/moon-branding.mp4',4);


INSERT INTO tags(tag_name)
VALUES
('Adobe Illustrator'),
('Photoshop'),
('Brand Identity'),
('Typography');

INSERT INTO tags(tag_name)
VALUES
('Adobe Illustrator'),
('Photoshop'),
('Brand Identity'),
('Typography')
ON CONFLICT (tag_name) DO NOTHING;

SELECT * FROM tags;

SELECT * FROM categories;

SELECT * FROM projects;

SELECT * FROM project_media;

SELECT * FROM project_tags;