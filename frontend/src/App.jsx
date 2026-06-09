import { useState, useEffect, useCallback } from "react";
import "./App.css";

const API = "http://localhost:8000/api";

// ── Helpers ────────────────────────────────────────────────
const fetcher = (url) => fetch(url).then((r) => r.json());

function formatDate(dateStr) {
  if (!dateStr) return "";
  return new Date(dateStr).toLocaleDateString("en-US", { year: "numeric", month: "long" });
}

// ── Icons ──────────────────────────────────────────────────
const IconExternal = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
    <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>
    <polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/>
  </svg>
);
const IconClose = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
    <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
  </svg>
);
const IconSearch = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
    <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
  </svg>
);
const IconStar = () => (
  <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor">
    <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
  </svg>
);

// ── Project Card ───────────────────────────────────────────
function ProjectCard({ project, onClick }) {
  return (
    <div className="card" onClick={() => onClick(project)}>
      <div className="card-img-wrap">
        <img
          src={project.thumbnail}
          alt={project.title}
          loading="lazy"
          onError={(e) => { e.target.src = `https://images.unsplash.com/photo-1618005198919-d3d4b5a92ead?w=800`; }}
        />
        <div className="card-overlay">
          <span className="card-cta">View Project</span>
        </div>
        {project.is_featured && (
          <span className="badge-featured"><IconStar /> Featured</span>
        )}
      </div>
      <div className="card-body">
        {project.category && <span className="card-cat">{project.category}</span>}
        <h3 className="card-title">{project.title}</h3>
        {project.client_name && <p className="card-client">{project.client_name}</p>}
        {project.tags?.length > 0 && (
          <div className="card-tags">
            {project.tags.slice(0, 3).map((t) => (
              <span key={t.id} className="tag">{t.tag_name}</span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

// ── Project Modal ──────────────────────────────────────────
function ProjectModal({ projectId, onClose }) {
  const [project, setProject] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeImg, setActiveImg] = useState(0);

  useEffect(() => {
    setLoading(true);
    fetcher(`${API}/projects/${projectId}`)
      .then((d) => { setProject(d); setLoading(false); })
      .catch(() => setLoading(false));
  }, [projectId]);

  useEffect(() => {
    const handler = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [onClose]);

  if (loading) return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-box" onClick={(e) => e.stopPropagation()}>
        <div className="modal-loading">Loading…</div>
      </div>
    </div>
  );

  if (!project) return null;

  const allMedia = [
    { media_type: "image", media_url: project.thumbnail },
    ...(project.media || []),
  ];

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-box" onClick={(e) => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose}><IconClose /></button>

        <div className="modal-gallery">
          <div className="modal-main-img">
            <img src={allMedia[activeImg]?.media_url} alt={project.title} />
          </div>
          {allMedia.length > 1 && (
            <div className="modal-thumbs">
              {allMedia.map((m, i) => (
                <div
                  key={i}
                  className={`modal-thumb${i === activeImg ? " active" : ""}`}
                  onClick={() => setActiveImg(i)}
                >
                  <img src={m.media_url} alt="" />
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="modal-info">
          <div className="modal-meta">
            {project.category && <span className="card-cat">{project.category}</span>}
            {project.is_featured && <span className="badge-featured"><IconStar /> Featured</span>}
          </div>
          <h2 className="modal-title">{project.title}</h2>

          {project.description && (
            <p className="modal-desc">{project.description}</p>
          )}

          <div className="modal-details">
            {project.client_name && (
              <div className="detail-row">
                <span className="detail-label">Client</span>
                <span className="detail-value">{project.client_name}</span>
              </div>
            )}
            {project.project_date && (
              <div className="detail-row">
                <span className="detail-label">Date</span>
                <span className="detail-value">{formatDate(project.project_date)}</span>
              </div>
            )}
          </div>

          {project.tags?.length > 0 && (
            <div className="modal-tags">
              {project.tags.map((t) => (
                <span key={t.id} className="tag">{t.tag_name}</span>
              ))}
            </div>
          )}

          {project.project_link && (
            <a className="btn-primary" href={project.project_link} target="_blank" rel="noreferrer">
              Visit Project <IconExternal />
            </a>
          )}
        </div>
      </div>
    </div>
  );
}

// ── Hero Section ───────────────────────────────────────────
function Hero({ stats }) {
  return (
    <section className="hero">
      <div className="hero-bg">
        <div className="hero-orb hero-orb-1" />
        <div className="hero-orb hero-orb-2" />
      </div>
      <div className="hero-content">
        <span className="hero-eyebrow">Creative Portfolio</span>
        <h1 className="hero-title">
          Work that <em>speaks</em><br />for itself
        </h1>
        <p className="hero-sub">
          A curated collection of branding, design, and digital experiences
          built with intention.
        </p>
        {stats && (
          <div className="hero-stats">
            <div className="stat"><strong>{stats.total_projects}</strong><span>Projects</span></div>
            <div className="stat-div" />
            <div className="stat"><strong>{stats.categories}</strong><span>Categories</span></div>
            <div className="stat-div" />
            <div className="stat"><strong>{stats.featured}</strong><span>Featured</span></div>
          </div>
        )}
      </div>
      <div className="hero-scroll-hint">
        <span>Scroll to explore</span>
        <div className="scroll-line" />
      </div>
    </section>
  );
}

// ── Filter Bar ─────────────────────────────────────────────
function FilterBar({ categories, activeCategory, onCategory, search, onSearch, featured, onFeatured }) {
  return (
    <div className="filter-bar">
      <div className="filter-left">
        <button
          className={`filter-btn${activeCategory === null ? " active" : ""}`}
          onClick={() => onCategory(null)}
        >All</button>
        {categories.map((c) => (
          <button
            key={c.id}
            className={`filter-btn${activeCategory === c.id ? " active" : ""}`}
            onClick={() => onCategory(c.id)}
          >
            {c.name}
            <span className="filter-count">{c.project_count}</span>
          </button>
        ))}
        <button
          className={`filter-btn filter-btn-star${featured ? " active" : ""}`}
          onClick={() => onFeatured(!featured)}
        >
          <IconStar /> Featured
        </button>
      </div>
      <div className="search-wrap">
        <IconSearch />
        <input
          className="search-input"
          type="text"
          placeholder="Search projects…"
          value={search}
          onChange={(e) => onSearch(e.target.value)}
        />
      </div>
    </div>
  );
}

// ── Main App ───────────────────────────────────────────────
export default function App() {
  const [projects, setProjects] = useState([]);
  const [categories, setCategories] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [activeCategory, setActiveCategory] = useState(null);
  const [search, setSearch] = useState("");
  const [featured, setFeatured] = useState(false);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  const [selectedId, setSelectedId] = useState(null);

  // Load categories & stats once
  useEffect(() => {
    Promise.all([
      fetcher(`${API}/categories`),
      fetcher(`${API}/stats`),
    ]).then(([cats, s]) => {
      setCategories(cats);
      setStats(s);
    }).catch(() => {});
  }, []);

  // Load projects whenever filters change
  const loadProjects = useCallback(() => {
    setLoading(true);
    const params = new URLSearchParams({ page, limit: 12 });
    if (activeCategory) params.set("category_id", activeCategory);
    if (featured) params.set("featured", "true");
    if (search.trim()) params.set("search", search.trim());

    fetcher(`${API}/projects?${params}`)
      .then((res) => {
        setProjects(res.data || []);
        setTotalPages(res.pages || 1);
        setLoading(false);
        setError(null);
      })
      .catch(() => {
        setError("Unable to connect to the API. Make sure the backend is running on port 8000.");
        setLoading(false);
      });
  }, [activeCategory, featured, search, page]);

  useEffect(() => { loadProjects(); }, [loadProjects]);

  // Reset page when filters change
  useEffect(() => { setPage(1); }, [activeCategory, featured, search]);

  return (
    <div className="app">
      <nav className="nav">
        <span className="nav-logo">Portfolio<em>.</em></span>
        <div className="nav-links">
          <a href="#work">Work</a>
          <a href="#about">About</a>
          <a href="mailto:hello@portfolio.com" className="nav-contact">Contact</a>
        </div>
      </nav>

      <Hero stats={stats} />

      <main id="work" className="main">
        <FilterBar
          categories={categories}
          activeCategory={activeCategory}
          onCategory={setActiveCategory}
          search={search}
          onSearch={setSearch}
          featured={featured}
          onFeatured={setFeatured}
        />

        {error && (
          <div className="error-box">
            <strong>Connection Error</strong>
            <p>{error}</p>
          </div>
        )}

        {loading ? (
          <div className="grid">
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="card skeleton">
                <div className="skeleton-img" />
                <div className="card-body">
                  <div className="skeleton-line short" />
                  <div className="skeleton-line" />
                  <div className="skeleton-line mid" />
                </div>
              </div>
            ))}
          </div>
        ) : projects.length === 0 ? (
          <div className="empty-state">
            <p>No projects match your filters.</p>
            <button className="btn-ghost" onClick={() => { setActiveCategory(null); setSearch(""); setFeatured(false); }}>
              Clear filters
            </button>
          </div>
        ) : (
          <div className="grid">
            {projects.map((p) => (
              <ProjectCard key={p.id} project={p} onClick={(proj) => setSelectedId(proj.id)} />
            ))}
          </div>
        )}

        {totalPages > 1 && (
          <div className="pagination">
            <button className="btn-ghost" disabled={page === 1} onClick={() => setPage((p) => p - 1)}>← Prev</button>
            <span className="page-info">Page {page} of {totalPages}</span>
            <button className="btn-ghost" disabled={page === totalPages} onClick={() => setPage((p) => p + 1)}>Next →</button>
          </div>
        )}
      </main>

      <footer className="footer">
        <p>© {new Date().getFullYear()} Portfolio Designer. Built with React + FastAPI.</p>
      </footer>

      {selectedId && (
        <ProjectModal projectId={selectedId} onClose={() => setSelectedId(null)} />
      )}
    </div>
  );
}
