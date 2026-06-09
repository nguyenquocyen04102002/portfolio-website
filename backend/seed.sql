-- Seed data for PortfolioDesigner
-- Run after creating tables

INSERT INTO categories (name, description) VALUES
('Branding', 'Logo, visual identity, brand guidelines'),
('Web Design', 'Website UI/UX design and development'),
('Photography', 'Commercial and artistic photography'),
('Motion Graphics', 'Animation, video, and motion design'),
('Print', 'Posters, brochures, packaging design')
ON CONFLICT (name) DO NOTHING;

INSERT INTO tags (tag_name) VALUES
('React'), ('Figma'), ('Illustrator'), ('Photoshop'),
('After Effects'), ('3D'), ('Branding'), ('UI/UX'),
('Mobile'), ('E-commerce'), ('Logo'), ('Typography')
ON CONFLICT (tag_name) DO NOTHING;

INSERT INTO projects (title, category_id, thumbnail, description, client_name, project_link, is_featured, project_date) VALUES
(
  'Luminary Brand Identity',
  1,
  'https://images.unsplash.com/photo-1634942537034-2531766767d1?w=800',
  'Complete visual identity system for a luxury skincare brand. Includes logo, color palette, typography, packaging, and brand guidelines.',
  'Luminary Skincare', 'https://example.com', TRUE, '2024-11-01'
),
(
  'Nexus Portfolio Website',
  2,
  'https://images.unsplash.com/photo-1467232004584-a241de8bcf5d?w=800',
  'Modern portfolio website for a creative agency with smooth animations and dynamic project showcase.',
  'Nexus Creative Agency', 'https://example.com', TRUE, '2024-10-15'
),
(
  'Urban Lens Photography',
  3,
  'https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?w=800',
  'Street photography series capturing urban life across Southeast Asian cities.',
  'Self-initiated', NULL, FALSE, '2024-09-20'
),
(
  'Pulse Motion Reel',
  4,
  'https://images.unsplash.com/photo-1492691527719-9d1e07e534b4?w=800',
  'Title sequence and motion graphics package for a documentary series on technology.',
  'Pulse Media', 'https://example.com', TRUE, '2024-08-10'
),
(
  'Bloom Annual Report',
  5,
  'https://images.unsplash.com/photo-1586281380349-632531db7ed4?w=800',
  'Annual report design for a sustainable fashion brand featuring data visualization and editorial layout.',
  'Bloom Fashion', NULL, FALSE, '2024-07-05'
),
(
  'Zesty Food App UI',
  2,
  'https://images.unsplash.com/photo-1551650975-87deedd944c3?w=800',
  'Mobile app UI/UX for a food delivery startup. Includes onboarding, menu browsing, and checkout flows.',
  'Zesty Inc.', 'https://example.com', TRUE, '2024-06-18'
);

-- Tag associations
WITH p AS (SELECT id, title FROM projects),
     t AS (SELECT id, tag_name FROM tags)
INSERT INTO project_tags (project_id, tag_id)
SELECT p.id, t.id FROM p, t
WHERE
  (p.title = 'Luminary Brand Identity'  AND t.tag_name IN ('Illustrator','Branding','Logo','Typography'))
  OR (p.title = 'Nexus Portfolio Website' AND t.tag_name IN ('React','UI/UX','Figma'))
  OR (p.title = 'Pulse Motion Reel'      AND t.tag_name IN ('After Effects','Motion Graphics','3D'))
  OR (p.title = 'Zesty Food App UI'      AND t.tag_name IN ('Figma','UI/UX','Mobile','E-commerce'))
  OR (p.title = 'Bloom Annual Report'    AND t.tag_name IN ('Illustrator','Typography','Print'))
ON CONFLICT DO NOTHING;

-- Sample media
INSERT INTO project_media (project_id, media_type, media_url, display_order)
SELECT p.id, 'image', 'https://images.unsplash.com/photo-1634942537034-2531766767d1?w=1200', 1
FROM projects p WHERE p.title = 'Luminary Brand Identity';

INSERT INTO project_media (project_id, media_type, media_url, display_order)
SELECT p.id, 'image', 'https://images.unsplash.com/photo-1600508774634-4e11d34730e2?w=1200', 2
FROM projects p WHERE p.title = 'Luminary Brand Identity';
