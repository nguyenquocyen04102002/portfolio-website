from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional, List
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from pydantic import BaseModel
from datetime import date, datetime
import os

app = FastAPI(title="Portfolio Designer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── DB config ──────────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "port":     5432,
    "dbname":   "PortfolioDesigner",
    "user":     "postgres",
    "password": "Yen@04102002",
}

@contextmanager
def get_db():
    conn = psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

# ── Pydantic Models ────────────────────────────────────────
class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None

class ProjectCreate(BaseModel):
    title: str
    category_id: Optional[int] = None
    thumbnail: str
    description: Optional[str] = None
    client_name: Optional[str] = None
    project_link: Optional[str] = None
    is_featured: bool = False
    project_date: Optional[date] = None
    tag_ids: Optional[List[int]] = []

class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    category_id: Optional[int] = None
    thumbnail: Optional[str] = None
    description: Optional[str] = None
    client_name: Optional[str] = None
    project_link: Optional[str] = None
    is_featured: Optional[bool] = None
    project_date: Optional[date] = None
    tag_ids: Optional[List[int]] = None

class TagCreate(BaseModel):
    tag_name: str

class MediaCreate(BaseModel):
    project_id: int
    media_type: str
    media_url: str
    display_order: int = 1

# ── Categories ─────────────────────────────────────────────
@app.get("/api/categories")
def list_categories():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT c.*, COUNT(p.id) AS project_count
                FROM categories c
                LEFT JOIN projects p ON p.category_id = c.id
                GROUP BY c.id
                ORDER BY c.name
            """)
            return cur.fetchall()

@app.post("/api/categories", status_code=201)
def create_category(body: CategoryCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO categories (name, description) VALUES (%s, %s) RETURNING *",
                (body.name, body.description)
            )
            return cur.fetchone()

@app.delete("/api/categories/{category_id}", status_code=204)
def delete_category(category_id: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM categories WHERE id = %s RETURNING id", (category_id,))
            if not cur.fetchone():
                raise HTTPException(404, "Category not found")

# ── Tags ───────────────────────────────────────────────────
@app.get("/api/tags")
def list_tags():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT t.*, COUNT(pt.project_id) AS usage_count
                FROM tags t
                LEFT JOIN project_tags pt ON pt.tag_id = t.id
                GROUP BY t.id
                ORDER BY t.tag_name
            """)
            return cur.fetchall()

@app.post("/api/tags", status_code=201)
def create_tag(body: TagCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tags (tag_name) VALUES (%s) RETURNING *",
                (body.tag_name,)
            )
            return cur.fetchone()

# ── Projects ───────────────────────────────────────────────
@app.get("/api/projects")
def list_projects(
    category_id: Optional[int] = Query(None),
    tag_id:      Optional[int] = Query(None),
    featured:    Optional[bool] = Query(None),
    search:      Optional[str] = Query(None),
    page:        int = Query(1, ge=1),
    limit:       int = Query(12, ge=1, le=100),
):
    with get_db() as conn:
        with conn.cursor() as cur:
            conditions = []
            params: list = []

            if category_id:
                conditions.append("p.category_id = %s")
                params.append(category_id)
            if featured is not None:
                conditions.append("p.is_featured = %s")
                params.append(featured)
            if search:
                conditions.append("(p.title ILIKE %s OR p.description ILIKE %s OR p.client_name ILIKE %s)")
                params.extend([f"%{search}%"] * 3)
            if tag_id:
                conditions.append("EXISTS (SELECT 1 FROM project_tags pt WHERE pt.project_id = p.id AND pt.tag_id = %s)")
                params.append(tag_id)

            where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
            offset = (page - 1) * limit

            # total count
            cur.execute(f"SELECT COUNT(*) AS total FROM projects p {where}", params)
            total = cur.fetchone()["total"]

            # fetch page
            cur.execute(f"""
                SELECT
                    p.id, p.title, p.thumbnail, p.description,
                    p.client_name, p.project_link, p.is_featured,
                    p.project_date, p.created_at,
                    c.id AS category_id, c.name AS category,
                    COALESCE(
                        JSON_AGG(DISTINCT JSONB_BUILD_OBJECT('id', t.id, 'tag_name', t.tag_name))
                        FILTER (WHERE t.id IS NOT NULL), '[]'
                    ) AS tags
                FROM projects p
                LEFT JOIN categories c ON c.id = p.category_id
                LEFT JOIN project_tags pt ON pt.project_id = p.id
                LEFT JOIN tags t ON t.id = pt.tag_id
                {where}
                GROUP BY p.id, c.id
                ORDER BY p.project_date DESC NULLS LAST, p.created_at DESC
                LIMIT %s OFFSET %s
            """, params + [limit, offset])

            projects = cur.fetchall()

            return {
                "data": projects,
                "total": total,
                "page": page,
                "limit": limit,
                "pages": (total + limit - 1) // limit,
            }

@app.get("/api/projects/featured")
def featured_projects():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    p.id, p.title, p.thumbnail, p.description,
                    p.client_name, p.project_link, p.is_featured, p.project_date,
                    c.name AS category,
                    COALESCE(
                        JSON_AGG(DISTINCT JSONB_BUILD_OBJECT('id', t.id, 'tag_name', t.tag_name))
                        FILTER (WHERE t.id IS NOT NULL), '[]'
                    ) AS tags
                FROM projects p
                LEFT JOIN categories c ON c.id = p.category_id
                LEFT JOIN project_tags pt ON pt.project_id = p.id
                LEFT JOIN tags t ON t.id = pt.tag_id
                WHERE p.is_featured = TRUE
                GROUP BY p.id, c.id
                ORDER BY p.project_date DESC NULLS LAST
                LIMIT 6
            """)
            return cur.fetchall()

@app.get("/api/projects/{project_id}")
def get_project(project_id: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    p.id, p.title, p.thumbnail, p.description,
                    p.client_name, p.project_link, p.is_featured, p.project_date, p.created_at,
                    c.id AS category_id, c.name AS category,
                    COALESCE(
                        JSON_AGG(DISTINCT JSONB_BUILD_OBJECT('id', t.id, 'tag_name', t.tag_name))
                        FILTER (WHERE t.id IS NOT NULL), '[]'
                    ) AS tags
                FROM projects p
                LEFT JOIN categories c ON c.id = p.category_id
                LEFT JOIN project_tags pt ON pt.project_id = p.id
                LEFT JOIN tags t ON t.id = pt.tag_id
                WHERE p.id = %s
                GROUP BY p.id, c.id
            """, (project_id,))
            project = cur.fetchone()
            if not project:
                raise HTTPException(404, "Project not found")

            # media
            cur.execute("""
                SELECT id, media_type, media_url, display_order
                FROM project_media
                WHERE project_id = %s
                ORDER BY display_order
            """, (project_id,))
            media = cur.fetchall()

            return {**dict(project), "media": media}

@app.post("/api/projects", status_code=201)
def create_project(body: ProjectCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO projects (title, category_id, thumbnail, description,
                    client_name, project_link, is_featured, project_date)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id
            """, (body.title, body.category_id, body.thumbnail, body.description,
                  body.client_name, body.project_link, body.is_featured, body.project_date))
            project_id = cur.fetchone()["id"]

            if body.tag_ids:
                for tag_id in body.tag_ids:
                    cur.execute(
                        "INSERT INTO project_tags (project_id, tag_id) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                        (project_id, tag_id)
                    )
            return {"id": project_id, "message": "Project created"}

@app.put("/api/projects/{project_id}")
def update_project(project_id: int, body: ProjectUpdate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM projects WHERE id = %s", (project_id,))
            if not cur.fetchone():
                raise HTTPException(404, "Project not found")

            updates = {}
            for field in ["title","category_id","thumbnail","description",
                          "client_name","project_link","is_featured","project_date"]:
                val = getattr(body, field)
                if val is not None:
                    updates[field] = val

            if updates:
                set_clause = ", ".join(f"{k}=%s" for k in updates)
                set_clause += ", updated_at=CURRENT_TIMESTAMP"
                cur.execute(
                    f"UPDATE projects SET {set_clause} WHERE id = %s",
                    list(updates.values()) + [project_id]
                )

            if body.tag_ids is not None:
                cur.execute("DELETE FROM project_tags WHERE project_id = %s", (project_id,))
                for tag_id in body.tag_ids:
                    cur.execute(
                        "INSERT INTO project_tags (project_id, tag_id) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                        (project_id, tag_id)
                    )
            return {"message": "Project updated"}

@app.delete("/api/projects/{project_id}", status_code=204)
def delete_project(project_id: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM projects WHERE id = %s RETURNING id", (project_id,))
            if not cur.fetchone():
                raise HTTPException(404, "Project not found")

# ── Media ──────────────────────────────────────────────────
@app.post("/api/media", status_code=201)
def add_media(body: MediaCreate):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO project_media (project_id, media_type, media_url, display_order)
                VALUES (%s,%s,%s,%s) RETURNING *
            """, (body.project_id, body.media_type, body.media_url, body.display_order))
            return cur.fetchone()

@app.delete("/api/media/{media_id}", status_code=204)
def delete_media(media_id: int):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM project_media WHERE id = %s RETURNING id", (media_id,))
            if not cur.fetchone():
                raise HTTPException(404, "Media not found")

# ── Stats ──────────────────────────────────────────────────
@app.get("/api/stats")
def get_stats():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total FROM projects")
            total = cur.fetchone()["total"]
            cur.execute("SELECT COUNT(*) AS featured FROM projects WHERE is_featured=TRUE")
            featured = cur.fetchone()["featured"]
            cur.execute("SELECT COUNT(*) AS cats FROM categories")
            cats = cur.fetchone()["cats"]
            cur.execute("SELECT COUNT(*) AS tags FROM tags")
            tags = cur.fetchone()["tags"]
            return {"total_projects": total, "featured": featured,
                    "categories": cats, "tags": tags}

@app.get("/health")
def health():
    return {"status": "ok"}